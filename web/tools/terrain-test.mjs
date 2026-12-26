// 地形測試：高度場要符合實測、物件要站在地面上、車與人走得過去。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { terrain, H, rest } from '../src/terrain.js';
import { SOLID, ZONES, FLOORS, active, floorZ, inside, clampOrbit } from '../src/bounds.js';
import { Path, ROUTES } from '../src/traffic/network.js';
const read = f => JSON.parse(readFileSync(new URL('../public/models/' + f, import.meta.url))), test = (name, f) => console.log('✓', name, f() ?? '');
const cfg = read('scene.json'), specs = read('vehicles.json').models; terrain.set(read('terrain.json')); FLOORS.push(...cfg.floors);

test('四個方向的高程與內政部 DTM 一致', () => {
  // 以校門口路心為 0；由 blender/terrain_data.json 的 20 m 網格讀出，容許 0.4 m（網格本身與跨年度版本的差異）
  const real = { 往正修: [[40, -18.6, -.2], [80, -18.6, -.2], [120, -18.6, -.7], [160, -18.6, -1.1], [220, -18.6, -.2]], 往大埤路: [[0, -60, -.7], [0, -100, -.7], [0, -140, -.8], [0, -177, -.4]], 往東: [[-40, -18.6, .7], [-80, -18.6, 1.2], [-120, -18.6, 1.1], [-160, -18.6, -.6], [-220, -18.6, -1.7]], 校內: [[-4, 26, 2.8], [-4, 46, 5.1], [-4, 90, 5.1]] };
  const out = Object.entries(real).map(([k, L]) => { const d = L.map(([x, y, z]) => H(x, y) - z), worst = d.reduce((a, b) => Math.abs(b) > Math.abs(a) ? b : a); assert(Math.abs(worst) < .4, `${k} 差 ${worst.toFixed(2)} m：${d.map(v => v.toFixed(2))}`); return `${k} ${Math.abs(worst).toFixed(2)}`; }); return '最大誤差 ' + out.join('、') + ' m';
});

test('公車路線平順：坡度、俯仰變化與輪胎離地', () => {
  let grade = 0, jerk = 0, gap = 0; const { wheels } = specs.bus;
  for (const r of Object.values(ROUTES)) { const p = new Path(r); let last = null; for (let s = 0; s < p.length; s += .5) { const a = p.at(s); if (Math.abs(a.x) > 290) { last = null; continue; } const g = rest(a.x, a.y, a.h, wheels); grade = Math.max(grade, Math.abs(Math.tan(g.pitch))); if (last !== null) jerk = Math.max(jerk, Math.abs(g.pitch - last)); last = g.pitch; gap = Math.max(gap, ...g.wheel.map(Math.abs)); } }
  assert(grade < .06, `坡度 ${grade}`); assert(jerk < .012, `每 0.5 m 俯仰變化 ${jerk}`); assert(gap < .08, `輪胎偏離 ${gap}`); return `最大坡度 ${(grade * 100).toFixed(1)}%、輪胎與車身平面最多差 ${(gap * 100).toFixed(1)} cm`;
});

test('停放車輛停在合理的坡面上', () => {
  let worst = 0; for (const [m, x, y, h] of cfg.parked) { const g = rest(x, y, h, specs[m].wheels); worst = Math.max(worst, Math.hypot(Math.tan(g.pitch), Math.tan(g.roll))); assert(Math.max(...g.wheel.map(Math.abs)) < .06, `${m} (${x}, ${y})`); } assert(worst < .12, `坡度 ${worst}`); return `${cfg.parked.length} 輛，最大坡度 ${(worst * 100).toFixed(1)}%`;
});

test('樹木、路燈、電線桿的根部在地面上', () => {
  let n = 0; for (const [k, L] of Object.entries(cfg.instances)) if (/^(Rain|Terminalia|Palm|LampPost|StreetLamp|GardenLamp|Pole|BankPole|SignalMast|PedPole|Plumeria|Hoop)/.test(k)) for (const [x, y, z] of L) { n++; const d = z - H(x, y); assert(d > -.45 && d < 1.3, `${k} (${x}, ${y}) 離地 ${d.toFixed(2)}`); }
  for (const [x, y, z] of [...cfg.lamps, ...cfg.poles]) assert(Math.abs(z - H(x, y)) < .01); return `${n} 個`;
});

test('電線兩端都接在桿子或牆上的接線盒，沒有浮空的線', () => {
  // 桿子以實際擺放的實例為準，不看 lib_wires.py 自己的座標；牆上的端點要貼著 supports 登記的接線盒，且盒子離建築外牆不超過 0.4 m
  const posts = ['Pole', 'BankPole', 'StreetLamp', 'SignalMast'].flatMap(k => (cfg.instances[k] ?? []).map(q => [q[0], q[1], k])), bad = []; let n = 0;
  for (const w of cfg.wires) for (const [who, q] of [[w.a, w.p[0]], [w.b, w.p.at(-1)]]) { n++; const wall = cfg.supports[who]; assert(wall, who); if (wall.length === 3) { if (Math.hypot(q[0] - wall[0], q[1] - wall[1], q[2] - wall[2]) > .35) bad.push([who, q]); continue; }
    const d = Math.min(...posts.map(([x, y, k]) => { const r = Math.hypot(q[0] - x, q[1] - y); return k === 'Pole' && q[2] - H(x, y) > 8 ? Math.max(0, r - .62) : r; })), h = q[2] - H(q[0], q[1]); if (d > .16 || h < 4 || h > 8.9) bad.push([who, q, +d.toFixed(2), +h.toFixed(2)]); }
  assert(cfg.wires.length > 60 && !bad.length, `${bad.length} 端沒接上：${JSON.stringify(bad.slice(0, 8))}`);
  // 橫越車道的線要高於車頂（公車 3.5 m）
  let low = 99; for (const w of cfg.wires) for (const [x, y, z] of w.p) if (y > -27 && y < -11) low = Math.min(low, z - H(x, y)); assert(low > 4.5, `最低 ${low}`); return `${cfg.wires.length} 條、${n} 端，車道上方最低 ${low.toFixed(1)} m`;
});

test('校門水平、門前鋪面緩下到馬路', () => {
  for (let x = -18; x <= 13; x += 1) for (const y of [-.4, 1.3, 3.6]) assert(Math.abs(H(x, y) - terrain.gate) < .06, `(${x}, ${y}) ${H(x, y)}`);
  let g = 0; for (let y = -10.4; y < -1; y += .5) g = Math.max(g, Math.abs(H(0, y + .5) - H(0, y)) / .5); assert(g < .12, `門前坡度 ${g}`); return `校門地坪 +${terrain.gate} m，門前坡度 ${(g * 100).toFixed(0)}%`;
});

test('步行範圍內，陡坎都有牆或建築擋住', () => {
  // 擋土牆、花台、校舍 (bounds.js)，加上街道物件 (scene.json)
  const h = (x, y) => y > 215 ? Math.max(floorZ(x, y), H(x, y)) : x > 6 && x < 13 && y > 53 && y < 68.6 ? Math.max(floorZ(x, y, 6), H(x, y)) : H(x, y), walls = [...SOLID, ...cfg.solids], solid = (x, y) => walls.some(([a, b, c, d]) => x > a - .3 && x < b + .3 && y > c - .3 && y < d + .3), bad = [];      // 後門擋土牆後方的草帶、圖書資訊大樓前坡道貼牆的柏油 (floors) 蓋住地形落差，腳下高度與步行程式同樣取較高者
  for (const [a, b, c, d] of ZONES) for (let x = a; x < b; x += .5) for (let y = c; y < d; y += .5) for (const [u, v] of [[.5, 0], [0, .5]]) if (inside(x + u, y + v) && !solid(x, y) && !solid(x + u, y + v) && Math.abs(h(x + u, y + v) - h(x, y)) > .5) bad.push([x, y, +(h(x + u, y + v) - h(x, y)).toFixed(2)]);
  assert.equal(bad.length, 0, `${bad.length} 處：${JSON.stringify(bad.slice(0, 12))}`);
});

test('校園內走得到：活動中心與國中部教室室內、舞台、球場、教學大樓架空層、跑道與國中部天橋下', () => {
  // 沿路線每 5 cm 檢查一次：在開放範圍內、不碰障礙物、每步高差不超過一階
  const walls = [...SOLID, ...cfg.solids], z = (x, y, foot) => Math.max(floorZ(x, y, foot), H(x, y)), routes = { 門廊到舞台: [[-12.5, 42.5], [-29.5, 42.5], [-29.5, 36.5], [-47.5, 36.5], [-47.5, 41], [-59, 41], [-59, 33.8], [-63.5, 33.8]], 坡道: [[-20.6, 56.4], [-20.6, 48.2], [-20.6, 46]], 球場到跑道: [[-3, 62], [-8.2, 68], [-8.2, 104], [-25, 109], [-25, 190]], 架空層到庭園: [[8.2, 89], [15, 89], [46, 89], [46, 92.2], [66, 92.2]], 地圖牆: [[24.8, 89], [24.8, 82.6], [33.5, 82.6]], 學務處門廳: [[32.6, 89], [32.6, 95.4], [31.78, 95.6], [31.78, 101.2], [29.8, 102], [29.8, 104]], 大樓梯到二樓走廊: [[15, 103.2], [25, 103.2], [25, 102.2], [29.6, 102.6], [31.4, 102.6], [31.5, 105.4]], 大樓梯座階: [[15, 99.8], [28.9, 99.6], [29.6, 97.2]], 二樓北端: [[15, 103.2], [25, 103.2], [25, 102.2], [29.6, 102.2], [29.6, 95.8], [29.9, 91.2]], 學務處旁樓梯到二樓: [[31.9, 97.6], [31.9, 102.5], [29.7, 104.6], [29.7, 106.1], [26.4, 106.1], [25.5, 106.25], [25.5, 107.3], [29.9, 107.3], [29.95, 105.4], [31.5, 105.4], [31.5, 100]], 無障礙坡道到通道: [[31.78, 98.1], [33.4, 98.0], [40.2, 98.0], [43, 98.0], [43, 118]], 環形座椅: [[35.9, 89], [35.9, 95.3], [36.5, 95.72], [40.4, 95.8], [45.4, 95.4], [45.4, 89]], 坡道低路: [[7.3, 76], [7.1, 64], [6.8, 57], [5.2, 52.5], [5.2, 47]], 坡道到大樓平台: [[8, 48], [9.8, 53.5], [11, 62], [14, 65], [18.2, 66.2], [18.2, 70], [17, 79], [17.5, 88]], 老榕樹旁到車棚: [[4, 27.8], [8, 32], [10.5, 36.4], [14, 36.4], [17.9, 36.2], [17.9, 30], [17.9, 36.2], [13, 37.8], [13, 41], [24, 40.4], [51, 40.4]], 無障礙坡道到國中部走廊: [[8, 27.8], [14, 27.8], [19.6, 27.8], [30, 27.9]], 車道到國中部教室: [[8, 24], [17, 25.9], [32.6, 25.9], [32.6, 28], [34.36, 28], [34.36, 30.1], [33.6, 30.1], [33.6, 33.28], [27.85, 33.28]], 步道到天橋下: [[10, 54], [52, 54], [60, 54], [60, 56.5], [76, 56.5]], 北棟西段教室: [[70.5, 24.5], [72.2, 24.5], [72.2, 28], [78.83, 28], [78.83, 30.1], [78.1, 30.1], [78.1, 33.28], [72.4, 33.28]], 南棟東段教室: [[21, 54.9], [21, 60.8], [29.28, 60.8], [29.28, 62.86], [28.58, 62.86], [28.58, 66.55], [23.05, 66.55]], 南棟中段教室: [[60, 54], [60, 60.9], [67.5, 60.9], [67.5, 62.86], [66.7, 62.86], [66.7, 66.55], [60.3, 66.55]], 南棟西段教室: [[76, 56.5], [79.5, 57.4], [79.5, 60.9], [86.4, 60.9], [86.4, 62.86], [85.6, 62.86], [85.6, 66.55], [79.3, 66.55]] }, out = [];
  for (const [k, P] of Object.entries(routes)) { let n = 0, foot = z(...P[0]); for (let i = 1; i < P.length; i++) { const [a, b] = P[i - 1], [c, d] = P[i], m = Math.ceil(Math.hypot(c - a, d - b) / .05); for (let j = 0; j < m; j++, n++) { const f = t => [a + (c - a) * t / m, b + (d - b) * t / m], [x, y] = f(j), [u, v] = f(j + 1), hit = walls.find(w => { const [p, q, r, s] = w; return x > p - .3 && x < q + .3 && y > r - .3 && y < s + .3 && active(w, foot); }), h = z(u, v, foot); assert(inside(x, y), `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 不在開放範圍`); assert(!hit, `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 被 ${hit} 擋住`); assert(Math.abs(h - foot) < .45, `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 高差 ${(h - foot).toFixed(2)}`); foot = h; } } if (/二樓/.test(k)) assert(foot > 10, `${k} 沒有走到二樓：${foot.toFixed(2)}`); out.push(`${k} ${(n * .05).toFixed(0)} m`); } return out.join('、');
});

test('環繞鏡頭不會鑽進地面', () => {
  for (const [x, y] of [[0, 60], [-60, 70], [60, 100], [0, -18], [30, -35], [-55, 40]]) { const cam = { x, y: -5, z: -y }, t = { x, y: -5, z: -y }; clampOrbit(cam, t, H); assert(cam.y >= H(cam.x, -cam.z) + .39 && t.y >= H(t.x, -t.z) - .01); }
});

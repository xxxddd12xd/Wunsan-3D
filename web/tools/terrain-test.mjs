// 地形測試：高度場要符合實測、物件要站在地面上、車與人走得過去。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { terrain, H, rest } from '../src/terrain.js';
import { SOLID, ZONES, FLOORS, floorZ, inside, clampOrbit } from '../src/bounds.js';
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
  let n = 0; for (const [k, L] of Object.entries(cfg.instances)) if (/^(Rain|Terminalia|Palm|LampPost|StreetLamp|GardenLamp|Pole|SignalMast|Hoop)/.test(k)) for (const [x, y, z] of L) { n++; const d = z - H(x, y); assert(d > -.45 && d < 1.3, `${k} (${x}, ${y}) 離地 ${d.toFixed(2)}`); }
  for (const [x, y, z] of [...cfg.lamps, ...cfg.poles]) assert(Math.abs(z - H(x, y)) < .01); return `${n} 個`;
});

test('校門水平、門前鋪面緩下到馬路', () => {
  for (let x = -18; x <= 13; x += 1) for (const y of [-.4, 1.3, 3.6]) assert(Math.abs(H(x, y) - terrain.gate) < .06, `(${x}, ${y}) ${H(x, y)}`);
  let g = 0; for (let y = -10.4; y < -1; y += .5) g = Math.max(g, Math.abs(H(0, y + .5) - H(0, y)) / .5); assert(g < .12, `門前坡度 ${g}`); return `校門地坪 +${terrain.gate} m，門前坡度 ${(g * 100).toFixed(0)}%`;
});

test('步行範圍內，陡坎都有牆或建築擋住', () => {
  // 擋土牆、花台、校舍 (bounds.js)，加上街道物件 (scene.json)
  const walls = [...SOLID, ...cfg.solids], solid = (x, y) => walls.some(([a, b, c, d]) => x > a - .3 && x < b + .3 && y > c - .3 && y < d + .3), bad = [];
  for (const [a, b, c, d] of ZONES) for (let x = a; x < b; x += .5) for (let y = c; y < d; y += .5) for (const [u, v] of [[.5, 0], [0, .5]]) if (inside(x + u, y + v) && !solid(x, y) && !solid(x + u, y + v) && Math.abs(H(x + u, y + v) - H(x, y)) > .5) bad.push([x, y, +(H(x + u, y + v) - H(x, y)).toFixed(2)]);
  assert.equal(bad.length, 0, `${bad.length} 處：${JSON.stringify(bad.slice(0, 12))}`);
});

test('校園內走得到：活動中心室內、舞台、球場、教學大樓架空層與跑道', () => {
  // 沿路線每 5 cm 檢查一次：在開放範圍內、不碰障礙物、每步高差不超過一階
  const walls = [...SOLID, ...cfg.solids], z = (x, y) => Math.max(floorZ(x, y), H(x, y)), routes = { 門廊到舞台: [[-9, 42.5], [-26, 42.5], [-26, 36.5], [-44, 36.5], [-44, 41], [-55.5, 41], [-55.5, 33.8], [-60, 33.8]], 坡道: [[-17.1, 56.4], [-17.1, 48.2], [-17.1, 46]], 球場到跑道: [[-3, 62], [-8.2, 68], [-8.2, 104], [-25, 109], [-25, 190]], 架空層: [[8.2, 90], [15, 90], [48, 90]] }, out = [];
  for (const [k, P] of Object.entries(routes)) { let n = 0; for (let i = 1; i < P.length; i++) { const [a, b] = P[i - 1], [c, d] = P[i], m = Math.ceil(Math.hypot(c - a, d - b) / .05); for (let j = 0; j < m; j++, n++) { const f = t => [a + (c - a) * t / m, b + (d - b) * t / m], [x, y] = f(j), [u, v] = f(j + 1), hit = walls.find(([p, q, r, s]) => x > p - .3 && x < q + .3 && y > r - .3 && y < s + .3); assert(inside(x, y), `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 不在開放範圍`); assert(!hit, `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 被 ${hit} 擋住`); assert(Math.abs(z(u, v) - z(x, y)) < .45, `${k}：(${x.toFixed(1)}, ${y.toFixed(1)}) 高差 ${(z(u, v) - z(x, y)).toFixed(2)}`); } } out.push(`${k} ${(n * .05).toFixed(0)} m`); } return out.join('、');
});

test('環繞鏡頭不會鑽進地面', () => {
  for (const [x, y] of [[0, 60], [-60, 70], [60, 100], [0, -18], [30, -35], [-55, 40]]) { const cam = { x, y: -5, z: -y }, t = { x, y: -5, z: -y }; clampOrbit(cam, t, H); assert(cam.y >= H(cam.x, -cam.z) + .39 && t.y >= H(t.x, -t.z) - .01); }
});

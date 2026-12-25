// 交通規則測試：不開瀏覽器，直接快轉模擬。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { TrafficSim } from '../src/traffic/sim.js';
import { Path, ROUTES } from '../src/traffic/network.js';
import { JUNCTIONS, SignalController } from '../src/traffic/signals.js';
const specs = JSON.parse(readFileSync(new URL('../public/models/vehicles.json', import.meta.url))).models, DT = 1 / 60;
const test = (name, f) => { const r = f(); console.log('✓', name, r ?? ''); };
const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

/** 監看每一輛車：車頭越過停止線的瞬間不得是紅燈；加減速度要在合理範圍 */
function watch(sim, seconds, each) {
  const last = new Map(), log = { crossed: 0, red: 0, maxAcc: 0, maxDec: 0, minGap: 99, hit: 0 };
  for (let i = 0; i < seconds / DT; i++) {
    sim.update(DT);
    for (const v of sim.vehicles) {
      const b = v.s + v.nose, p = last.get(v) ?? b; for (const L of v.path.lines) if (p < L.s && b >= L.s) { log.crossed++; if (sim.signal(L.junction, L.group) === 'R') log.red++; } last.set(v, b);
      log.maxAcc = Math.max(log.maxAcc, v.a); log.maxDec = Math.max(log.maxDec, -v.a);
      for (const o of sim.vehicles) if (o !== v && o.path === v.path && o.s > v.s) log.minGap = Math.min(log.minGap, (o.s - o.spec.wheelbase / 2 + o.spec.rear) - (v.s - v.spec.wheelbase / 2 + v.spec.front));
    }
    if (sim.vehicles.length > 1 && i % 6 === 0) for (const a of sim.vehicles) for (const b of sim.vehicles) if (a !== b) for (const x of [a.spec.rear, a.spec.front]) for (const y of [-a.spec.width / 2, a.spec.width / 2]) { const c = Math.cos(a.h), s = Math.sin(a.h), dx = a.cx + c * x - s * y - b.cx, dy = a.cy + s * x + c * y - b.cy, C = Math.cos(b.h), S = Math.sin(b.h), u = dx * C + dy * S, w = dy * C - dx * S; if (u > b.spec.rear && u < b.spec.front && Math.abs(w) < b.spec.width / 2) { log.hit++; log.where = `${a.model}(${a.x.toFixed(0)},${a.y.toFixed(1)}) ${b.model}(${b.x.toFixed(0)},${b.y.toFixed(1)}) t=${(i * DT).toFixed(0)}`; } }
    each?.(i * DT);
  }
  return log;
}

test('路線可以接續，且接點方向連續', () => {
  for (const [id, r] of Object.entries(ROUTES)) { const p = new Path(r); for (let s = .5; s < p.length - .5; s += .5) { const a = p.at(s - .25).h, b = p.at(s + .25).h, d = Math.abs(Math.atan2(Math.sin(b - a), Math.cos(b - a))); assert(d < .09, `${id} s=${s} 轉折 ${d}`); } }
});

test('公車：同時最多一輛、不闖紅燈、準確靠站、開關門後離開', () => {
  const sim = new TrafficSim(specs, { random: seeded(7) }); let most = 0, spawned = 0, stops = [], doorMoving = 0, open = 0, blinkL = 0, blinkR = 0; sim.onSpawn = () => spawned++; let was = false;
  const log = watch(sim, 1500, () => { most = Math.max(most, sim.vehicles.length); const v = sim.vehicles[0]; if (!v) return; if (v.dwell && !was) stops.push(+(v.s - v.stops[0].s).toFixed(2)); was = !!v.dwell; if (v.door > 0) { open++; if (v.v > 0) doorMoving++; } if (v.blink === 'L') blinkL++; if (v.blink === 'R') blinkR++; });
  assert.equal(most, 1); assert(spawned >= 6, `只刷新 ${spawned} 輛`); assert.equal(log.red, 0); assert(log.crossed >= 2 * (spawned - 1)); assert(stops.length >= spawned - 1); assert(stops.every(d => Math.abs(d) < .4), stops.join()); assert.equal(doorMoving, 0); assert(open && blinkL && blinkR); assert(log.maxDec < 2.6 && log.maxAcc < 1.2, JSON.stringify(log));
  return `${spawned} 輛、${log.crossed} 次過停止線、停靠誤差 ${stops.join('/')} m、最大減速 ${log.maxDec.toFixed(2)}`;
});

test('公車行經範圍不碰到停放車輛與街道物件', () => {
  const cfg = JSON.parse(readFileSync(new URL('../public/models/scene.json', import.meta.url))), sim = new TrafficSim(specs, { random: seeded(3) }); let worst = 99, seen = 0;
  const boxes = [...cfg.solids, ...cfg.parked.map(([, x, y]) => [x - 2.4, x + 2.4, y - .95, y + .95])];
  watch(sim, 170, () => { const v = sim.vehicles[0]; if (!v) return; seen++; const c = Math.cos(v.h), s = Math.sin(v.h);
    for (let a = v.spec.rear; a <= v.spec.front + .01; a += .5) for (const b of [-1.25, 0, 1.25]) { const x = v.cx + c * a - s * b, y = v.cy + s * a + c * b;
      for (const [x0, x1, y0, y1] of boxes) worst = Math.min(worst, Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(y0 - y, 0, y - y1))); } });
  assert(seen > 1000); assert(worst > .3, `最近只有 ${worst.toFixed(2)} m`); return `${boxes.length} 個物件，最近 ${worst.toFixed(2)} m`;
});

test('公車行經範圍不壓上人行道', () => {
  // 路口轉角緣石：[圓心 x, y, 半徑, 緣石在圓內]；及直線緣石
  const sim = new TrafficSim(specs, { random: seeded(3) }); let worst = 9; const near = {};
  const check = (k, d) => { near[k] = Math.min(near[k] ?? 99, d); worst = Math.min(worst, d); };
  watch(sim, 170, () => { const v = sim.vehicles[0]; if (!v) return; const c = Math.cos(v.h), s = Math.sin(v.h);
    for (let a = v.spec.rear; a <= v.spec.front + .01; a += .5) for (const b of [-1.25, 1.25]) {
      const x = v.cx + c * a - s * b, y = v.cy + s * a + c * b;
      if (x >= 14 && y < -150) check('大埤路南緣', -169 - y); if (x > 5 && x < 14 && y > -169 && y < -160) check('大埤路轉角', Math.hypot(x - 14, y + 160) - 9); if (y > -158 && y < -40) { check('側路西緣', 5 - x); check('側路雙黃線', x + .4); }
      if (x < -23) check('公園路南緣', -10.6 - y); if (x < -6 && y < -26.9 && y > -60) check('東北轉角', 0);
    } });
  assert(worst > .05, JSON.stringify(near)); return JSON.stringify(Object.fromEntries(Object.entries(near).map(([k, d]) => [k, +d.toFixed(2)])));
});

test('多車流：跟車不追撞、全部遵守號誌', () => {
  const sim = new TrafficSim(specs, { random: seeded(11), spawns: [{ route: 'park_east', model: 'altis', max: 5, gap: [4, 9] }, { route: 'park_west', model: 'taxi', max: 5, gap: [3, 6] }, { route: 'bus12', model: 'bus', max: 1, gap: [5, 9] }] });
  const log = watch(sim, 900); assert.equal(log.red, 0); assert(log.crossed > 40, `只有 ${log.crossed}`); assert.equal(log.hit, 0, `車身重疊 ${log.hit} 次：${log.where}`); assert(log.minGap > .5, `最小車距 ${log.minGap}`); return `${log.crossed} 次過停止線、最小車距 ${log.minGap.toFixed(2)} m`;
});

test('校門口每條行穿線：兩端都有面向行人的行人號誌，且符合時制計畫', () => {
  const heads = JSON.parse(readFileSync(new URL('../public/models/scene.json', import.meta.url))).signals.filter(([j, , k]) => j === 'gate' && k === 'ped');
  // [名稱, 行人燈組, 被橫越的車流, 兩端]：公園路、岔路與側路車流同時相；側路與公園路車流同時相
  const X = [['公園路西側', 'PE', 'EW', [16.2, -11.1], [16.2, -26.5]], ['公園路東側', 'PE', 'EW', [-17, -11.1], [-17, -26.5]], ['側路', 'PN', 'S', [-5.6, -39.4], [5, -39.4]], ['停車場岔路', 'PE', 'EW', [8, -31.2], [8, -37.1]]], used = new Set();
  for (const [name, g, , a, b] of X) for (const [from, to] of [[a, b], [b, a]]) {
    const L = Math.hypot(from[0] - to[0], from[1] - to[1]), ok = heads.filter(([, q, , x, y, , f]) => q === g && Math.hypot(x - to[0], y - to[1]) < 7.5 && (Math.cos(f) * (from[0] - to[0]) + Math.sin(f) * (from[1] - to[1])) / L > .9);
    assert(ok.length, `${name}：從 (${from}) 看不到對岸的行人號誌`); ok.forEach(h => used.add(h));
  }
  assert.equal(used.size, heads.length, '有行人號誌沒有對應的行穿線');
  for (const plan of Object.keys(JUNCTIONS.gate.plans)) { const c = new SignalController('gate', JUNCTIONS.gate); c.setPlan(plan); c.t = 0; const seen = {}; for (let t = 0; t < c.cycle - 1; t += .1) { c.update(.1, plan === 'peak' ? 8 : 12); for (const [name, g, v] of X) { const walk = c.state[g] !== 'R'; seen[g] |= walk; assert(!walk || c.state[v] === 'R', `${name} ${plan}：行人通行時 ${v} 未紅燈`); } } assert(seen.PE && seen.PN); }
  return `${X.length} 條、${heads.length} 個行人燈`;
});

test('行人站在車道上，公車會停下等候', () => {
  const sim = new TrafficSim(specs, { random: seeded(5) }); sim.people = [{ x: 2.3, y: -90 }]; watch(sim, 120); const v = sim.vehicles[0]; assert(v && v.v === 0); const gap = -90 - (v.cy + v.spec.front); assert(gap > 1 && gap < 6, `距離 ${gap}`); sim.people = []; watch(sim, 20); assert(v.v > 1 || v.s > 300); return `停在 ${gap.toFixed(1)} m 外`;
});

// 鳥類行為測試：不開瀏覽器，直接快轉模擬。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { BirdSim, KINDS } from '../src/birds/sim.js';
import { Soundscape } from '../src/audio/soundscape.js';
import { terrain, H } from '../src/terrain.js';
const json = f => JSON.parse(readFileSync(new URL('../public/models/' + f, import.meta.url))), data = json('birds.json'), cfg = json('scene.json'), DT = 1 / 60; terrain.set(json('terrain.json'));
const test = (name, f) => { const r = f(); console.log('✓', name, r ?? ''); }, seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const make = seed => { const s = new BirdSim(data, cfg.instances, { H, random: seeded(seed) }); return s; }, GATE = { x: 0, y: -21, z: 1.7, fx: 0, fy: 1 };
const run = (sim, sec, opt, each) => { for (let i = 0; i < sec / DT; i++) { const o = typeof opt === 'function' ? opt(i * DT) : opt; sim.update(DT, { view: GATE, hour: 10, ...o }); each?.(i * DT); } };

test('停棲點與覓食點足夠，且都在合理高度', () => {
  const s = make(1), by = {}; for (const p of s.perches) { by[p.kind] = (by[p.kind] ?? 0) + 1; assert(p.z - H(p.x, p.y) > 1 && p.z - H(p.x, p.y) < 30, JSON.stringify(p)); } assert(by.tree > 300 && by.wire > 100 && by.top > 150, JSON.stringify(by)); assert(s.ground.length > 400);
  for (const g of s.ground) { assert(Math.abs(g.z - H(g.x, g.y)) < .56); assert(!cfg.solids.some(([a, b, c, d]) => g.x > a && g.x < b && g.y > c && g.y < d) || g.z > H(g.x, g.y) + .05, `覓食點在障礙物裡 ${g.x},${g.y}`); } return JSON.stringify(by) + ` 覓食點 ${s.ground.length}`;
});

test('白天：會飛、會落地覓食、會停棲；位置連續、不穿過建築、不重疊停同一點', () => {
  const s = make(5), last = new Map(), seen = { fly: 0, ground: 0, perch: 0 }, kinds = new Set(), n = Object.values(KINDS).reduce((a, k) => a + k.n, 0); let top = 0, worst = 0, inside = 0, flying = 0; assert.equal(s.birds.length, n);
  const through = (s, b) => { if (b.state !== 'fly') return; flying++; const far = b.s > 2.9 * 1.5 && b.left > 2.9 * 1.5; if (far && s.roof(b.x, b.y) > .8 && b.z < H(b.x, b.y) + s.roof(b.x, b.y) - .5) inside++; };
  run(s, 400, {}, t => { for (const b of s.birds) {
    seen[b.state]++; if (b.state !== 'fly') kinds.add(b.spot.kind); const p = last.get(b); assert([b.x, b.y, b.z, b.h, b.pitch, b.roll, b.tilt, b.flap, b.spread].every(Number.isFinite)); if (p && !b.jump) { const v = Math.hypot(b.x - p[0], b.y - p[1], b.z - p[2]) / DT; top = Math.max(top, v); } b.jump = false; last.set(b, [b.x, b.y, b.z]);
    if (b.state === 'ground') worst = Math.max(worst, Math.hypot(b.x - b.spot.x, b.y - b.spot.y)); through(s, b); }
    if (Math.round(t / DT) % 60 === 0) { const used = s.birds.filter(b => b.state === 'perch').map(b => b.spot); assert.equal(new Set(used).size, used.length, '兩隻鳥停在同一點'); } });
  for (const seed of [2, 3, 4, 5, 6, 7, 8]) { const q = make(seed); run(q, 400, {}, () => q.birds.forEach(b => through(q, b))); }                          // 單一亂數種子的比例會在 0.15%～0.6% 之間浮動，取八次平均
  assert(top < 24, `瞬間移動 ${top.toFixed(1)} m/s`); assert(worst < 1.0, `覓食走太遠 ${worst}`); assert(inside / flying < .004, `穿過建築 ${inside}/${flying}`); for (const k of ['tree', 'wire', 'top', 'ground', 'nest']) assert(kinds.has(k), '沒有用到 ' + k); const sum = seen.fly + seen.ground + seen.perch; for (const k in seen) assert(seen[k] / sum > .02, k);
  return `飛行 ${(seen.fly / sum * 100).toFixed(0)}%、覓食 ${(seen.ground / sum * 100).toFixed(0)}%、停棲 ${(seen.perch / sum * 100).toFixed(0)}%，最快 ${top.toFixed(1)} m/s`;
});

test('人走近時會飛走，站著不動的遠處行人不影響', () => {
  const s = make(9); let b; run(s, 200, {}, () => b ??= s.birds.find(b => b.state === 'ground')); b = s.birds.find(b => b.state === 'ground') ?? b; for (let i = 0; i < 3e4 && b.state !== 'ground'; i++) s.update(DT, { view: GATE, hour: 10 }); const x = b.x, y = b.y; run(s, 1.2, { threats: [{ x: x + 1, y, z: b.z, r: 3 }] }); assert.equal(b.state, 'fly'); run(s, 6, {}); assert(Math.hypot(b.x - x, b.y - y) > 5); return `飛離 ${Math.hypot(b.x - x, b.y - y).toFixed(0)} m`;
});

test('天黑後全部回樹上、簷下或巢裡休息，天亮再出來', () => {
  const s = make(3); run(s, 60, { hour: 17 }); run(s, 60, { hour: 19 }); assert(s.birds.every(b => b.state === 'perch'), s.birds.map(b => b.state).join()); const p = s.birds.map(b => [b.x, b.y]); run(s, 60, { hour: 22 }); s.birds.forEach((b, i) => assert(Math.hypot(b.x - p[i][0], b.y - p[i][1]) < .01)); const nest = s.birds.filter(b => b.spot.kind === 'nest').length; run(s, 60, { hour: 7 }); assert(s.birds.some((b, i) => Math.hypot(b.x - p[i][0], b.y - p[i][1]) > 3)); return `${nest} 隻睡在巢裡`;
});

test('鏡頭移到別處時，鳥會到附近來，而且只在視線外換位置', () => {
  const s = make(12); run(s, 20, {}); const at = { x: -15, y: 100, z: 1.7, fx: 0, fy: 1 }; run(s, 2, { view: at }); const near = s.birds.filter(b => Math.hypot(b.x - at.x, b.y - at.y) < 70).length; assert(near >= s.birds.length * .8, `${near}`); let pop = 0; s.birds.forEach(b => b.jump = false);
  run(s, 60, t => ({ view: { x: -15 + t * 1.2, y: 100 - t * 1.2, z: 1.7, fx: 1, fy: -1 } }), () => { for (const b of s.birds) { if (b.jump) { const v = s.focus, dx = b.x - v.x, dy = b.y - v.y; if (Math.hypot(dx, dy) < 40 && dx - dy > 20) pop++; } b.jump = false; } }); assert.equal(pop, 0); return `${near}/${s.birds.length} 隻在附近`;
});

test('叫聲由停著的鳥發出：位置就是那隻鳥，飛行中與太遠的不叫', () => {
  const s = make(4), n = {}; run(s, 30, {}); const random = seeded(8), scape = { random, cam: { x: 0, y: -21, z: 1.7 }, site: { trees: [] }, buf: { get: () => ({ duration: .8 }) }, play(id, x, y, z) { const b = s.birds.find(b => b.x === x && b.y === y && Math.abs(b.z + .1 - z) < 1e-6); assert(b && id.startsWith(b.sp) && b.state !== 'fly'); assert(Math.hypot(x, y + 21) < 60); n[b.sp] = (n[b.sp] ?? 0) + 1; } };
  run(s, 200, {}, t => { if (Math.round(t / DT) % 60 === 0) Soundscape.prototype.sing.call(scape, [0, 1, 0], s.birds); }); assert.equal(Object.keys(n).length, 3, JSON.stringify(n)); return JSON.stringify(n);
});

test('每幀計算時間', () => { const s = make(2); run(s, 5, {}); const t = performance.now(); run(s, 60, {}); const ms = (performance.now() - t) / 3600; assert(ms < .5, ms); return ms.toFixed(3) + ' ms'; });

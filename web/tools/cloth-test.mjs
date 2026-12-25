// 布料測試：不發散、不拉長、不穿桿穿牆、會隨陣風擺動，且成本夠低。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ClothSim, Cloth } from '../src/cloth/sim.js';
import { gust } from '../src/audio/soundscape.js';
const cfg = JSON.parse(readFileSync(new URL('../public/models/scene.json', import.meta.url))), test = (name, f) => console.log('✓', name, f() ?? '');
const DT = 1 / 60, far = (c, i) => { const k = i * 3; return Math.hypot(...[0, 1, 2].map(a => c.p[k + a] - c.o[a] - c.r[a] * c.w * (i % (c.nx + 1)) / c.nx - c.d[a] * c.h * Math.floor(i / (c.nx + 1)) / c.ny)); };
const run = (c, sec, each, wind = 1) => { for (let i = 0; i < sec / DT; i++) { c.run(DT, i * DT, wind); each?.(i * DT); } }, pick = k => new Cloth(cfg.cloths.find(d => d.kind === k)), kinds = [...new Set(cfg.cloths.map(d => d.kind))];

test('每一種旗子在風中 20 秒：形狀正常、固定點不動', () => kinds.map(k => {
  const c = pick(k); let stretch = 0, move = 0, wall = 0, pole = 9;
  run(c, 20, () => {
    for (const [a, b, l, soft] of c.links) if (!soft) stretch = Math.max(stretch, Math.hypot(...[0, 1, 2].map(i => c.p[a * 3 + i] - c.p[b * 3 + i])) / l - 1);
    for (let i = 0; i < c.n; i++) { const d = far(c, i); if (!c.im[i]) assert(d < 1e-9, '固定點跑掉'); move = Math.max(move, d); if (c.pole) pole = Math.min(pole, Math.hypot(c.p[i * 3] - c.pole[0], c.p[i * 3 + 1] - c.pole[1]) - c.pole[2]); if (c.back !== undefined) wall = Math.min(wall, [0, 1, 2].reduce((s, a) => s + (c.p[i * 3 + a] - c.o[a]) * c.face[a], c.back)); }
  });
  assert(Number.isFinite(move) && move < .8, `${k} 位移 ${move}`); assert(stretch < .05, `${k} 拉長 ${(stretch * 100).toFixed(1)}%`); assert(wall > -.004, `${k} 穿牆 ${wall}`); assert(pole > -.004, `${k} 穿桿 ${pole}`); return `${k} 最大擺幅 ${(move * 100).toFixed(0)} cm、拉長 ${(stretch * 100).toFixed(1)}%`;
}).join('；'));

test('路燈旗與植物同一陣風：風大時偏得多，無風時垂直靜止', () => {
  const c = pick('lamp'), g = [], d = []; run(c, 60, t => { if (t < 2) return; let s = 0; for (let i = 0; i < c.n; i++) s += (c.p[i * 3] - c.o[0]) * .876 + (c.p[i * 3 + 1] - c.o[1]) * -.482; g.push(gust(t, c.at[0], -c.at[1])); d.push(s / c.n); });
  const lag = Array.from({ length: 60 }, (_, k) => k).map(k => { const a = g.slice(0, g.length - k), b = d.slice(k), m = L => L.reduce((x, y) => x + y) / L.length, ma = m(a), mb = m(b); let xy = 0, xx = 0, yy = 0; a.forEach((v, i) => { xy += (v - ma) * (b[i] - mb); xx += (v - ma) ** 2; yy += (b[i] - mb) ** 2; }); return [xy / Math.sqrt(xx * yy), k / 60]; }).sort((a, b) => b[0] - a[0])[0];
  assert(lag[0] > .6, `與陣風的相關只有 ${lag[0].toFixed(2)}`); const s = pick('lamp'); run(s, 12, null, 0); const sp = Math.max(...s.v.map(Math.abs)); assert(sp < .02, `無風時仍以 ${sp.toFixed(3)} m/s 晃動`); return `相關 ${lag[0].toFixed(2)}，落後 ${lag[1].toFixed(2)} 秒`;
});

test('掉幀 (10 fps) 也不發散；全部旗子同時計算的成本', () => {
  const s = new ClothSim(cfg.cloths), [x, y, z] = s.cloths[0].at, eye = { x, y: y - 6, z, fx: 0, fy: 1, fz: 0 }; for (let i = 0; i < 100; i++) s.update(.1, i * .1, eye); assert(s.cloths.every(c => c.p.every(Number.isFinite))); assert(s.cloths.some(c => c.moved), '附近的旗子沒有在動'); assert(s.cloths.some(c => !c.moved), '遠處的旗子不該計算');
  const a = s.cloths.map(d => new Cloth(d)); for (const c of a) run(c, .5); const t0 = performance.now(); for (const c of a) run(c, 2); const ms = (performance.now() - t0) / 120; assert(ms < 15, `每幀 ${ms.toFixed(2)} ms`); return `${a.length} 面，每幀 ${ms.toFixed(2)} ms`;
});

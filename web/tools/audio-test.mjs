// 音效測試：不開瀏覽器，檢查引擎轉速、事件時機與合成波形。用法: npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { TrafficSim } from '../src/traffic/sim.js';
import { VehicleVoice, ENGINES } from '../src/audio/drive.js';
import { makeSynth } from '../src/audio/synth.js';
const specs = JSON.parse(readFileSync(new URL('../public/models/vehicles.json', import.meta.url))).models, DT = 1 / 40;
const test = (name, f) => console.log('✓', name, f() ?? '');
const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

test('公車走完一趟：轉速合理、會換檔、事件次數正確', () => {
  const sim = new TrafficSim(specs, { random: seeded(7) }), n = {}; let voice, trips = 0, lo = 1e9, hi = 0, top = 0, shifts = 0, gear = 0, idle = 0;
  sim.onSpawn = v => { voice = new VehicleVoice(v); gear = voice.gear; }; sim.onRemove = () => { trips++; voice = null; };
  while (trips < 3) {
    sim.update(DT); if (!voice) continue; const v = voice.v, ev = voice.update(DT); for (const e of ev) n[e] = (n[e] ?? 0) + 1;
    if (ev.includes('beep')) assert(v.v > 0 || v.dwell?.leaving, '靜止上下客時不該鳴叫'); if (ev.some(e => e.startsWith('door'))) assert.equal(v.v, 0);
    lo = Math.min(lo, voice.rpm); hi = Math.max(hi, voice.rpm); top = Math.max(top, voice.gear); if (voice.gear !== gear) { shifts++; gear = voice.gear; } if (v.wait > 0 && v.v === 0) idle = voice.rpm;
  }
  assert(lo >= ENGINES.bus.idle - 1 && hi < 2000, `${lo}~${hi}`); assert(top >= 2 && top <= 4, `最高 ${top + 1} 檔`); assert(shifts / trips >= 6 && shifts / trips < 24, `換檔 ${shifts}`); assert(Math.abs(idle - ENGINES.bus.idle) < 250);
  assert.equal(n.doorOpen, 3); assert.equal(n.doorClose, 3); assert.equal(n.doorEnd, 6); assert.equal(n.stop, n.go); assert(n.tick >= n.tock && n.beep > 10 && n.beep < n.tick);
  return `${Math.round(lo)}~${Math.round(hi)} rpm、最高 ${top + 1} 檔、每趟換檔 ${(shifts / trips).toFixed(1)} 次、${JSON.stringify(n)}`;
});

test('合成波形：不爆音、無直流偏移、循環頭尾相接', () => {
  let count = 0; for (const [name, make] of Object.entries(makeSynth(32000))) {
    const { ch, loop } = make(); count++; for (const x of ch) {
      let peak = 0, sum = 0, step = 0; for (let i = 0; i < x.length; i++) { assert(Number.isFinite(x[i]), name); peak = Math.max(peak, Math.abs(x[i])); sum += x[i]; if (i) step = Math.max(step, Math.abs(x[i] - x[i - 1])); }
      assert(peak > .05 && peak <= 1.0001 , `${name} 峰值 ${peak}`); assert(Math.abs(sum / x.length) < .02, `${name} 直流`); if (loop) assert(Math.abs(x[0] - x.at(-1)) <= step, `${name} 接縫`);
    }
  } return `${count} 個聲音`;
});

test('程式用到的聲音都存在，錄音檔與循環範圍正確', () => {
  const dir = new URL('../public/audio/', import.meta.url), rec = JSON.parse(readFileSync(new URL('index.json', dir))), all = new Set([...Object.keys(makeSynth(32000)), ...Object.keys(rec)]), src = readFileSync(new URL('../src/audio/soundscape.js', import.meta.url), 'utf8');
  for (const [k, { file, loop }] of Object.entries(rec)) { assert(readFileSync(new URL(file, dir)).length > 5000, file); if (loop) assert(loop[0] > .05 && loop[1] - loop[0] > 4, k); }
  const used = [...src.matchAll(/(?:play|loop|bed)\((?:m\.d > 0 \? )?'(\w+)'(?: : '(\w+)')?/g)].flatMap(m => m.slice(1)).filter(Boolean); for (const e of Object.values(ENGINES)) for (const r of e.layers) used.push(...e.recorded ? [e.loop + r] : [e.loop + 'Pulse' + r, e.loop + 'Tick' + r]);
  for (const n of used) assert(all.has(n), `缺少 ${n}`); return `錄音 ${Object.keys(rec).length} 個、引用 ${new Set(used).size} 個`;
});

// 音效試聽頁（npm run sounds）：單獨播放每個聲音，或離線算出場景混音。調整音量改 src/audio/soundscape.js 的 MIX
import { loadSounds } from '../src/audio/index.js';
import { Soundscape } from '../src/audio/soundscape.js';
import { ENGINES } from '../src/audio/drive.js';
import { TrafficSim } from '../src/traffic/sim.js';
const $ = id => document.getElementById(id), json = u => fetch(u).then(r => r.json()), SR = 48000;
const NAMES = {
  車輛: { ...Object.fromEntries(ENGINES.bus.layers.map(r => ['bus' + r, `公車引擎 ${r} 轉`])), cabin: '車內行駛', ...Object.fromEntries(Object.entries({ car: '轎車' }).flatMap(([k, n]) => ENGINES[k].layers.flatMap(r => [[`${ENGINES[k].loop}Pulse${r}`, `${n}引擎 ${r} 轉（燃爆）`], [`${ENGINES[k].loop}Tick${r}`, `${n}引擎 ${r} 轉（敲擊）`]]))), beep: '轉彎警示音', tick: '方向燈 滴', tock: '方向燈 答', airShort: '氣壓煞車（短）', airLong: '氣壓煞車（長）', doorAir: '車門氣動', doorThunk: '車門到位' },
  校門: { motor: '馬達', drag: '伸縮門拖動', rollers: '伸縮門滾輪', clank: '金屬碰撞', doorOpen: '側門打開', doorSwing: '側門關上（移動）', doorShut: '側門關上（撞擊）', aircon: '冷氣室外機', bell: '上課鐘' }, 行人: { step0: '腳步 1', step1: '腳步 2', step2: '腳步 3' },
  環境: { city: '城市底噪', traffic: '遠處車流', trees: '風吹樹葉', night: '夜間蟲鳴', kids: '校園人聲', pink: '風與胎噪的原料' },
  鳥: Object.fromEntries([['bulbul', '白頭翁'], ['sparrow', '麻雀'], ['whiteeye', '綠繡眼'], ['dove', '珠頸斑鳩'], ['barbet', '五色鳥']].flatMap(([k, n]) => [0, 1, 2, 3, 4].map(i => [k + i, `${n} ${i + 1}`]))),
};
const LOOPS = /Pulse|Tick|motor|rollers|pink/;
// 場景：t0 = 交通先快轉幾秒，act(t, s) 每一步可改變狀態
const front = { x: .1, y: -21, z: 1.75, h: Math.PI / 2 };
export const SCENES = {
  早晨正門: { hour: 6.5, sec: 30, t0: 0, cam: front }, 公車進站: { hour: 9.5, sec: 50, t0: 40, cam: { x: -14, y: -7.5, z: 1.65, h: -Math.PI / 2 } }, 跟隨公車: { hour: 9.5, sec: 60, t0: 26, follow: true, cam: front }, 午休校內: { hour: 12.5, sec: 25, t0: 0, cam: { x: -1.2, y: 14, z: 1.65, h: Math.PI / 2 } }, 夜晚: { hour: 20, sec: 25, t0: 0, cam: front }, 空拍: { hour: 12, sec: 20, t0: 40, cam: { x: -4, y: 14, z: 150, h: 1.5 } },
  校門機械與步行: { hour: 9.5, sec: 24, t0: 0, cam: { x: 0, y: -5, z: 1.65, h: Math.PI / 2 }, act: (t, s) => { const e = (a, d) => { const u = Math.min(1, Math.max(0, (t - a) / d)); return u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2; }; s.gate.span = 5.2 + 3.8 * e(1, 3.3); s.boom = -Math.PI / 2 * e(6, 2); s.doors.side.a = 1.4 * (e(9.5, 1.6) - e(12.5, 1.6)); s.walking = t > 15.5; if (s.walking) s.cam.x = -(t - 15.5) * (t > 20 ? 5 : 3); } },
  上課鐘: { hour: 9.5, sec: 22, t0: 0, cam: front, start: scape => scape.ring() },
};
let site, specs, buf;
/** 離線算出一段場景混音，回傳立體聲 AudioBuffer */
export async function render(name, opt = {}) {
  const S = { ...SCENES[name], ...opt }, ctx = new OfflineAudioContext(2, S.sec * SR, SR); let seed = 12345; const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const scape = new Soundscape(ctx, buf, site, { random }), sim = new TrafficSim(specs, { random: () => .5 }); sim.update(0); for (let t = 0; t < S.t0; t += .1) sim.update(.1, S.hour); scape.master.gain.value = .98;
  const s = { cam: { ...S.cam }, hour: S.hour, vehicles: sim.vehicles, gate: { x: 4.62, y: 1.3, span: 5.2 }, boom: 0, doors: { side: { x0: -14.3, x1: -11.3, y: 1.9, a: 0 } }, walking: false, follow: !!S.follow }, up = { x: 0, y: 1, z: 0 }, step = 1280;
  const tick = i => { const t = i * step / SR, dt = step / SR; sim.update(dt, S.hour); S.act?.(t, s); const v = sim.vehicles[0]; if (S.follow && v) Object.assign(s.cam, { x: v.cx + Math.cos(v.h + .27) * 14, y: v.cy + Math.sin(v.h + .27) * 14, z: 2.7, h: v.h + .27 + Math.PI }); const c = s.cam; scape.update(dt, { ...s, t, pos: { x: c.x, y: c.z, z: -c.y }, dir: { x: Math.cos(c.h), y: 0, z: -Math.sin(c.h) }, up }); if (!i) S.start?.(scape); };
  tick(0); for (let i = 1; i * step < S.sec * SR; i++) ctx.suspend(i * step / SR).then(() => { tick(i); ctx.resume(); });
  return ctx.startRendering();
}
export function wav(b) {
  const L = b.getChannelData(0), R = b.getChannelData(1), v = new DataView(new ArrayBuffer(44 + L.length * 4)), str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, 'RIFF'); v.setUint32(4, 36 + L.length * 4, true); str(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true); v.setUint32(24, b.sampleRate, true); v.setUint32(28, b.sampleRate * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); str(36, 'data'); v.setUint32(40, L.length * 4, true);
  const q = x => Math.max(-1, Math.min(1, x)) * 32767; for (let i = 0; i < L.length; i++) { v.setInt16(44 + i * 4, q(L[i]), true); v.setInt16(46 + i * 4, q(R[i]), true); } return new Blob([v], { type: 'audio/wav' });
}

const [cfg, veh] = await Promise.all([json('/models/scene.json'), json('/models/vehicles.json')]); specs = veh.models;
site = { trees: Object.entries(cfg.instances).filter(([n]) => /^(Rain|Terminalia)/.test(n)).flatMap(([, l]) => l.map(i => [i[0], i[1]])), walls: [[-104, -20, -150, -84], [17, 114, 26, 43], ...cfg.solids].filter(([a, b, c, d]) => Math.min(b - a, d - c) > 6).map(s => [...s, 14]), aircons: cfg.instances.Aircon.map(a => a.slice(0, 3)) };
buf = await loadSounds(new OfflineAudioContext(1, 1, SR), '/audio/'); $('msg').textContent = '點一下播放；循環的聲音再點一次停止。';
let ctx; const live = new Map();
for (const [group, items] of Object.entries(NAMES)) {
  const h = document.createElement('h2'), box = document.createElement('div'); h.textContent = group; $('list').append(h, box);
  for (const [k, label] of Object.entries(items)) { const b = document.createElement('button'); b.textContent = label; box.append(b); b.onclick = () => { ctx ??= new AudioContext(); if (live.has(k)) { live.get(k).stop(); return; } const s = ctx.createBufferSource(), g = ctx.createGain(); g.gain.value = .6; s.buffer = buf.get(k); const r = buf.get(k).region; s.loop = !!r || LOOPS.test(k); if (r) [s.loopStart, s.loopEnd] = r; s.connect(g).connect(ctx.destination); s.start(0, r?.[0] ?? 0); live.set(k, s); b.setAttribute('aria-pressed', true); s.onended = () => { live.delete(k); b.setAttribute('aria-pressed', false); }; }; }
}
for (const name of Object.keys(SCENES)) { const b = document.createElement('button'); b.textContent = name; $('scenes').append(b); b.onclick = async () => { b.disabled = true; $('msg').textContent = `計算「${name}」中…`; const p = $('player'); URL.revokeObjectURL(p.src); p.src = URL.createObjectURL(wav(await render(name))); p.hidden = false; p.play(); $('msg').textContent = `播放「${name}」`; b.disabled = false; }; }
window.__sound = { render, wav, SCENES };

// 混音與 3D 定位：把場景狀態變成聲音。只讀狀態、不改場景；也能用 OfflineAudioContext 離線算圖（見 tools/sound.js）
// 座標參數一律是 Blender 平面 (x, y, z)，送進 Web Audio 前才轉成 Three 的 Y-up
import { VehicleVoice } from './drive.js';
import { terrain, H } from '../terrain.js';
const { sin, cos, min, max, hypot, abs } = Math, clamp = (x, a = 0, b = 1) => min(b, max(a, x)), ramp = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const TICK = 1 / 40;

// 音量平衡集中在這裡，試聽後要調大小聲改這張表即可
export const MIX = {
  engine: 1, tyre: .4, beep: .1, relay: .1, air: .5, busDoor: .5, cabin: .5,
  gate: .55, boom: .4, door: .9, step: .2, bell: .4,
  city: .4, trees: .42, traffic: .5, wind: .16, night: .3, kids: .7, birds: .3, aircon: .5, reverb: .5,
};
// 鳥種：出現比重、活動時段權重 [清晨, 白天, 傍晚]、音量、棲息高度
const BIRDS = [['bulbul', 3, [1, .6, .8], 1, 6], ['sparrow', 4, [.8, 1, 1], .6, 3.5], ['dove', 1.2, [.8, .7, .7], .8, 8]];
const PA = [[-30, 9.2, 12], [30, 25.6, 12]];                              // 校園廣播喇叭
const YARD = [[-2, 64, 2, 1], [-34, 26, 6, .5]];                          // 學生聲音的位置：校園中央、教室大樓。最後一項是音量比例

/** 與 materials.js 的 wind() 相同的陣風公式，樹葉聲和畫面上的擺動同步 */
export const gust = (t, x, z) => sin(t * .75 + x * .11 + z * .09) * .6 + sin(t * 1.7 + x * .27 - z * .2) * .3 + .25;

export class Soundscape {
  /** buf：名稱 → AudioBuffer。site：{ trees: [[x, y]], walls: [[x0, x1, y0, y1, 高]], aircons: [[x, y, z]] } */
  constructor(ctx, buf, site, { hrtf = true, random = Math.random } = {}) {
    Object.assign(this, { ctx, buf, site, random, model: hrtf ? 'HRTF' : 'equalpower', cam: { x: 0, y: 0, z: 2, h: 2 }, cars: new Map(), move: {}, acc: 0, bird: 1, duck: 1, ride: 0, walked: 0, foot: 0, last: 0, bellEnd: 0 });
    const lim = this.limiter = ctx.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 6; lim.ratio.value = 12; lim.attack.value = .003; lim.release.value = .2;
    this.master = this.gain(0, lim); lim.connect(ctx.destination); this.out = this.gain(1, this.master);
    const rv = ctx.createConvolver(); rv.buffer = buf.get('space'); this.send = this.gain(1, rv); rv.connect(this.gain(MIX.reverb, this.master)); this.beds(); this.machines();
  }
  // ---------- 小工具 ----------
  gain(v, to) { const g = this.ctx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; }
  filter(type, f, Q, to, dB = 0) { const n = this.ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = Q; n.gain.value = dB; if (to) n.connect(to); return n; }
  pan(p, to) { const n = this.ctx.createStereoPanner(); n.pan.value = p; n.connect(to); return n; }
  source(name, to, { loop = false, rate = 1, at = 0, offset = 0 } = {}) { const s = this.ctx.createBufferSource(); const b = s.buffer = this.buf.get(name); s.loop = loop; if (loop && b.region) [s.loopStart, s.loopEnd] = b.region; s.playbackRate.value = rate; s.connect(to); s.start(at, offset); return s; }
  loop(name, to) { const b = this.buf.get(name), [a, z] = b.region ?? [0, b.duration]; return this.source(name, to, { loop: true, offset: a + this.random() * (z - a) }); }
  set(p, v, tau = .04) { if (abs((p.last ?? NaN) - v) <= abs(v) * 1e-3) return; p.last = v; p.setTargetAtTime(v, this.ctx.currentTime, tau); }

  /** 空間中的發聲點：距離衰減、空氣吸收高頻、建築遮擋。ref = 維持原音量的距離 (公尺) */
  spot(x, y, z, { ref = 4, roll = 1, solid = true, send = .15 } = {}) {
    const c = this.ctx, pan = c.createPanner(), air = this.filter('lowpass', 2e4, .5, pan), input = this.gain(1, air), wet = this.gain(send, this.send); pan.panningModel = this.model; pan.distanceModel = 'inverse'; pan.refDistance = ref; pan.rolloffFactor = roll; pan.connect(this.out); air.connect(wet);
    const o = { input, pan, air, wet, solid, ref, roll, sendLevel: send, x, y, z }; pan.positionX.value = x; pan.positionY.value = z; pan.positionZ.value = -y; this.hear(o, true); return o;
  }
  place(o, x, y, z) { o.x = x; o.y = y; o.z = z; this.set(o.pan.positionX, x, .02); this.set(o.pan.positionY, z, .02); this.set(o.pan.positionZ, -y, .02); }
  hear(o, now) {
    const d = hypot(o.x - this.cam.x, o.y - this.cam.y, o.z - this.cam.z), hid = o.solid && this.hidden(o), f = clamp(2e4 / (1 + (d / 45) ** 1.3) * (hid ? .12 : 1), 200, 2e4), g = hid ? .5 : 1, w = o.sendLevel * o.ref / (o.ref + o.roll * max(0, d - o.ref)) * (hid ? 1.6 : 1);
    if (now) { o.air.frequency.value = f; o.input.gain.value = g; o.wet.gain.value = w; } else { this.set(o.air.frequency, f, .15); this.set(o.input.gain, g, .15); this.set(o.wet.gain, w, .15); } o.d = d; return d;
  }
  /** 相機與發聲點的連線是否穿過建築 */
  hidden({ x, y, z }) {
    const c = this.cam, d = [x - c.x, y - c.y, z - c.z], p = [c.x, c.y, c.z];
    return this.site.walls.some(([x0, x1, y0, y1, h]) => { let a = 0, b = 1; for (const [i, lo, hi] of [[0, x0, x1], [1, y0, y1], [2, -8, h]]) { if (abs(d[i]) < 1e-6) { if (p[i] < lo || p[i] > hi) return false; continue; } const u = (lo - p[i]) / d[i], v = (hi - p[i]) / d[i]; a = max(a, min(u, v)); b = min(b, max(u, v)); } return b - a > .004; });
  }
  /** 在某處播放一次，播完自動清除 */
  play(name, x, y, z, g, { rate = 1, delay = 0, vary = 0, ...opt } = {}) {
    const o = this.spot(x, y, z, opt); if (o.ref / (o.ref + o.roll * max(0, o.d - o.ref)) * g < .0008) return this.drop(o);
    const s = this.source(name, this.gain(g, o.input), { rate: rate * (1 + (this.random() - .5) * vary), at: this.ctx.currentTime + delay }); s.onended = () => this.drop(o); return s;
  }
  drop(o) { o.input.disconnect(); o.air.disconnect(); o.wet.disconnect(); o.pan.disconnect(); }

  // ---------- 環境 ----------
  // 頻段分工（在 tools/sfx.py 切好）：traffic 450 Hz 以下、city 100-2000 Hz、trees 1 kHz 以上；人聲、鳥、引擎才有空間
  beds() {
    const bed = name => { const g = this.gain(0, this.out); this.loop(name, g); return g; }; this.city = bed('city'); this.trees = bed('trees'); this.night = bed('night');
    this.wind = [-.75, .75].map((p, i) => { const g = this.gain(0, this.pan(p, this.out)), f = this.filter('bandpass', 300, .7 + i * .15, g); this.loop('pink', f); return { g, f, i }; });
    const far = this.traffic = this.spot(0, -173, 2 + H(0, -173), { ref: 60, roll: .6, solid: false, send: .02 }); far.g = this.gain(0, far.input); this.loop('traffic', far.g);
    this.kids = YARD.map(([x, y, z, k]) => { const o = this.spot(x, y, z + H(x, y), { ref: 16, send: .3 }); o.k = k; o.g = this.gain(0, o.input); this.loop('kids', o.g); return o; });
    this.cabinTone = this.filter('lowpass', 900, .5, this.cabin = this.gain(0, this.out)); this.cabinSrc = this.loop('cabin', this.cabinTone);
    this.aircons = this.site.aircons.slice(0, 3).map(() => { const o = this.spot(0, 0, -50, { ref: 1.8, solid: false, send: .02 }); o.g = this.gain(0, o.input); o.wait = 0; this.loop('aircon', o.g); return o; });
  }
  ambience(dt, { t, hour, follow, vehicles, birds }) {
    const c = this.cam, high = ramp(8, 90, c.h), day = ramp(5, 7, hour) * (1 - ramp(18.5, 21, hour) * .55 - ramp(21.5, 24, hour) * .45), rush = max(0, 1 - abs(hour - 8) / 1.5, 1 - abs(hour - 17.5) / 1.8);
    // 公車靠近時環境聲退後一點；跟隨公車時以車內聲為主
    let bus = 0; for (const [v, o] of this.cars) bus = max(bus, clamp(9 / o.E.d) * (.35 + .65 * clamp(v.v / 5))); const riding = follow && vehicles.length ? 1 : 0; this.ride += (riding - this.ride) * min(1, dt / .5); this.duck += ((1 - .35 * bus) * (1 - .45 * this.ride) - this.duck) * min(1, dt / .4); const k0 = this.duck;
    this.set(this.city.gain, MIX.city * k0 * (.5 + .35 * day + .3 * rush) * (1 + high * .4), .4);
    this.place(this.traffic, clamp(c.x, -90, 170), -173, 2 + H(c.x, -173)); this.hear(this.traffic); this.set(this.traffic.g.gain, MIX.traffic * k0 * (.45 + .3 * day + .45 * rush) * (.8 + .2 * sin(t * .23) + .14 * sin(t * .61 + 1)), .4);
    let near = 0; for (const [x, y] of this.site.trees) near += 1 / (1 + ((x - c.x) ** 2 + (y - c.y) ** 2 + max(0, c.h - 7) ** 2) / 60);
    const wood = near / (near + 1.2), w = clamp(gust(t, c.x, -c.y) * .8 + .1); this.set(this.trees.gain, MIX.trees * k0 * wood * (.25 + .9 * w ** 1.5), .2);
    for (const { g, f, i } of this.wind) { const k = clamp(gust(t - i * .5, c.x + i * 6, -c.y) * .8 + .1); this.set(g.gain, MIX.wind * k0 * (.1 + .5 * k * k) * (1 + high * 2.5), .25); this.set(f.frequency, 240 + 420 * k + high * 200, .25); }
    const night = max(ramp(18, 19.2, hour), 1 - ramp(5.2, 6, hour)); this.set(this.night.gain, MIX.night * k0 * night * (.45 + .55 * wood) * (1 - high * .85), .5);
    const busy = max(ramp(6.8, 7.3, hour) * (1 - ramp(7.9, 8.2, hour)), ramp(11.8, 12.1, hour) * (1 - ramp(12.9, 13.2, hour)), ramp(15.8, 16.1, hour) * (1 - ramp(17.2, 17.9, hour))), school = max(busy, .3 * ramp(7, 7.5, hour) * (1 - ramp(16.8, 17.8, hour)));      // 上學、午休、放學較熱鬧
    for (const o of this.kids) { this.hear(o); this.set(o.g.gain, MIX.kids * o.k * school * k0, .6); }
    this.cool(dt); if (this.ride > .001 || this.cabin.gain.last) { const v = max(0, ...vehicles.map(v => v.v)) / 12.5; this.set(this.cabin.gain, MIX.cabin * this.ride * (.12 + .88 * clamp(v) ** .8), .15); this.set(this.cabinTone.frequency, 500 + 3800 * v, .15); this.set(this.cabinSrc.playbackRate, .86 + .2 * v, .15); }

    const dawn = ramp(5, 5.5, hour) * (1 - ramp(7, 9, hour)), dusk = ramp(16, 17, hour) * (1 - ramp(17.8, 18.4, hour)), noon = ramp(6.5, 8.5, hour) * (1 - ramp(16.5, 18, hour)), live = dawn + noon * .42 + dusk * .7;
    if (live > .02 && (this.bird -= dt * live) <= 0) { this.bird = .5 + this.random() ** 2 * 3.2; this.sing([dawn, noon, dusk], birds); }
  }
  /** 冷氣室外機：聲音掛在離相機最近的三台上，換位置時先淡出再搬過去 */
  cool(dt) {
    const c = this.cam, d = ([x, y, z]) => (x - c.x) ** 2 + (y - c.y) ** 2 + (z - c.z) ** 2, near = [...this.site.aircons].sort((a, b) => d(a) - d(b)).slice(0, this.aircons.length), free = near.filter(u => !this.aircons.some(o => o.unit === u));
    for (const o of this.aircons) {
      if (near.includes(o.unit)) o.wait = .3; else { this.set(o.g.gain, 0, .06); if ((o.wait -= dt) <= 0 && free.length) { o.unit = free.shift(); this.place(o, ...o.unit); o.wait = .3; this.set(o.g.gain, MIX.aircon, .2); } }
      this.hear(o);
    }
  }
  /** birds：場景裡的鳥，由停著的那一隻發聲；沒有提供時（試聽頁）改從附近的樹發聲 */
  sing(when, birds) {
    const c = this.cam, r = this.random;
    if (birds) {
      const w = birds.map(b => { const d = hypot(b.x - c.x, b.y - c.y, b.z - c.z), k = BIRDS.find(k => k[0] === b.sp); return b.state === 'fly' || b.sing > 0 || d < 2 || d > 60 ? 0 : k[1] / birds.filter(o => o.sp === b.sp).length * k[2].reduce((s, a, i) => s + a * when[i], 0) * (b.state === 'ground' ? .5 : 1); }), sum = w.reduce((a, b) => a + b, 0); if (!sum) return;
      let q = r() * sum, i = 0; while (i < w.length - 1 && (q -= w[i]) > 0) i++; const b = birds[i], id = b.sp + Math.floor(r() * 5), long = this.buf.get(id).duration, rate = .96 + r() * .08; b.sing = 0;
      for (let k = b.sp === 'dove' ? 1 : 1 + Math.floor(r() * 3); k--;) { this.play(id, b.x, b.y, b.z + .1, MIX.birds * BIRDS.find(k => k[0] === b.sp)[3] * (.6 + r() * .4), { ref: 7, delay: b.sing, rate, send: .3 }); b.sing += long + (k ? .4 + r() * 1.4 : 0); } return;
    }
    const trees = this.site.trees.filter(([x, y]) => { const d = hypot(x - c.x, y - c.y); return d > 4 && d < 60; }); if (!trees.length) return;
    const w = BIRDS.map(([, k, act]) => k * act.reduce((s, a, i) => s + a * when[i], 0)); let q = r() * w.reduce((a, b) => a + b), i = 0; while (i < w.length - 1 && (q -= w[i]) > 0) i++;
    const [name, , , g, z] = BIRDS[i], [x, y] = trees[Math.floor(r() * trees.length)], times = name === 'dove' ? 1 : 1 + Math.floor(r() * 3), id = name + Math.floor(r() * 5), rate = .96 + r() * .08;
    for (let k = 0, d = 0; k < times; k++) { this.play(id, x + r() * 3 - 1.5, y + r() * 3 - 1.5, H(x, y) + z * (.8 + r() * .4), MIX.birds * g * (.6 + r() * .4), { ref: 7, delay: d, rate, send: .3 }); d += this.buf.get(id).duration + .4 + r() * 1.4; }
  }

  // ---------- 校門機械與步行 ----------
  machines() {
    const make = (x, y, z, ...names) => { const o = this.spot(x, y, z, { ref: 3 }); o.parts = names.map(n => { const g = this.gain(0, o.input); return { g, s: this.loop(n, g) }; }); return o; };
    this.gate = make(0, 1.3, .3 + terrain.gate, 'motor', 'rollers', 'drag'); this.boom = make(-4.6, -.48, 1 + terrain.gate, 'motor');
  }
  /** 由數值變化判斷動作的開始、結束與速度，不需要呼叫端通知 */
  track(key, v, dt) { const m = this.move[key] ??= { v, on: false, still: 0 }, d = v - m.v; m.v = v; m.speed = abs(d) / dt; const on = abs(d) > 1e-5; m.still = on ? 0 : m.still + dt; const was = m.on; m.on = on || (was && m.still < .1); return { speed: m.speed, start: m.on && !was, end: was && !m.on, on: m.on, d }; }
  gates(dt, { gate, boom, doors }) {
    const z = terrain.gate, at = [gate.x - gate.span * .5, gate.y, .4 + z], g = this.track('gate', gate.span, dt), G = this.gate; this.place(G, gate.x - gate.span * .75, gate.y, .4 + z); this.hear(G); const v = clamp(g.speed / 2.4, 0, 1.4);
    this.set(G.parts[0].g.gain, g.on ? MIX.gate * (.12 + .12 * v) : 0, .05); this.set(G.parts[0].s.playbackRate, .55 + .5 * v, .06); this.set(G.parts[1].g.gain, MIX.gate * .6 * v ** .8, .05); this.set(G.parts[1].s.playbackRate, .75 + .35 * v, .06); this.set(G.parts[2].g.gain, MIX.gate * 4 * v ** .7, .06); this.set(G.parts[2].s.playbackRate, .85 + .3 * v, .08);      // 錄音只有低沉的拖動聲，滾輪的金屬細節由合成補上
    if (g.start) this.play('clank', ...at, MIX.gate * .35, { rate: 1.25, vary: .1 }); if (g.end) this.play('clank', gate.x - gate.span, gate.y, .5 + z, MIX.gate * .9, { vary: .1 });
    const b = this.track('boom', boom, dt), B = this.boom; this.hear(B); this.set(B.parts[0].g.gain, b.on ? MIX.boom * .45 : 0, .04); this.set(B.parts[0].s.playbackRate, 1.05 + clamp(b.speed / 2.2) * .55, .05); if (b.end) this.play('doorThunk', -4.6, -.48, 1 + z, MIX.boom * .7, { rate: 1.2 });
    for (const [id, d] of Object.entries(doors)) {
      const m = this.track(id, d.a, dt), p = [(d.x0 + d.x1) / 2, d.y, 1.1 + z], opt = { ref: 3.5, vary: .06 }; if (m.start) this.play(m.d > 0 ? 'doorOpen' : 'doorSwing', ...p, MIX.door, opt);
      if (d.a <= .03 && d.a - m.d > .03) this.play('doorShut', ...p, MIX.door, opt);                       // 關到底的瞬間撞上門框
    }
  }
  steps(walking, dx, dy, dt) {
    const d = hypot(dx, dy), v = d / dt; if (!walking || v < .4 || v > 12) { this.walked = min(this.walked, .5); return; } this.walked += d;
    const stride = .55 + .21 * v; if (this.walked > stride) { this.walked = 0; this.foot ^= 1; const k = this.last = (this.last + 1 + Math.floor(this.random() * 4)) % 6; this.source('step' + k, this.gain(MIX.step * (.75 + v * .06) * (.85 + this.random() * .3), this.pan(this.foot ? .13 : -.13, this.out)), { rate: .94 + this.random() * .12 }); }
  }
  /** 上課鐘。正在響就忽略 */
  ring() { const now = this.ctx.currentTime; if (now < this.bellEnd) return; this.bellEnd = now + 19; for (const [x, y, up] of PA) { const z = up + H(x, y); this.play('bell', x, y, z, MIX.bell, { ref: 22, solid: false, send: .35, delay: hypot(x - this.cam.x, y - this.cam.y, z - this.cam.z) / 343 }); } }

  // ---------- 車輛 ----------
  addCar(v) {
    const big = v.model === 'bus', voice = new VehicleVoice(v), level = this.gain(0), z = H(v.cx, v.cy), E = this.spot(v.cx, v.cy, 1 + z, { ref: big ? 6 : 3.5 }), T = this.spot(v.cx, v.cy, .3 + z, { ref: big ? 5 : 4 }), kind = voice.e.loop; level.connect(E.input);
    const tone = this.filter('lowpass', 900, .6, level), body = (big ? [[120, .8, 0], [420, .7, 0]] : [[110, 1, 6], [225, 1.1, 4]]).map(([f, Q, dB]) => this.filter('peaking', f, Q, null, dB)); body[0].connect(body[1]).connect(tone);                          // 車體共鳴固定不動，只有燃爆頻率隨轉速改變
    const pg = this.gain(0, body[0]), tg = this.gain(0, level), fg = this.gain(0, level), ff = this.filter('lowpass', 500, .5, this.filter('highpass', 70, .6, fg)), osc = this.ctx.createOscillator(), wg = this.gain(0, level); osc.frequency.value = 2600; osc.connect(wg); osc.start();
    const yg = this.gain(0, T.input), yf = this.filter('bandpass', 700, .45, yg), layers = voice.e.layers.map(rpm => { const parts = voice.e.recorded ? [[kind, pg]] : [[kind + 'Pulse', pg], [kind + 'Tick', tg]], g = parts.map(([, to]) => this.gain(0, to)); return { rpm, g, s: parts.map(([n], i) => this.loop(n + rpm, g[i])) }; });
    const c = { voice, level, E, T, big, pg, tg, fg, ff, osc, wg, yg, yf, tone, body, layers, boost: 0, src: [osc, ...layers.flatMap(l => l.s), this.loop('pink', ff), this.loop('white', yf)] }; this.set(level.gain, MIX.engine * (big ? 1 : .4), .4); this.cars.set(v, c); return c;
  }
  dropCar(v) { const c = this.cars.get(v), t = this.ctx.currentTime; this.cars.delete(v); c.level.gain.setTargetAtTime(0, t, .15); c.yg.gain.setTargetAtTime(0, t, .15); c.src.forEach(s => s.stop(t + 1)); c.src[0].onended = () => { this.drop(c.E); this.drop(c.T); }; }
  car(v, dt, follow) {
    const c = this.cars.get(v) ?? this.addCar(v), { voice, E, T, big } = c, ev = voice.update(dt), C = cos(v.h), S = sin(v.h), at = (f, side = 0) => [v.cx + C * f - S * side, v.cy + S * f + C * side], e = at(big ? v.spec.rear + 1 : v.spec.front - .8), k = voice.rpm / voice.e.max, L = voice.load, z = H(v.cx, v.cy);
    this.place(E, ...e, .9 + z); this.place(T, v.cx, v.cy, .3 + z); const d = max(1, this.hear(E)); this.hear(T);
    const vr = follow ? 0 : v.v * (C * (e[0] - this.cam.x) + S * (e[1] - this.cam.y)) / d, dop = 343 / (343 + vr);                                                                                           // 都卜勒：接近時升高、遠離時降低
    c.layers.forEach((l, i) => {                                                                          // 只有相鄰兩段轉速有聲音，變速幅度小，共鳴音高才穩定
      const lo = c.layers[i - 1]?.rpm, hi = c.layers[i + 1]?.rpm, r = voice.rpm, w = r < l.rpm ? lo ? clamp(Math.log(r / lo) / Math.log(l.rpm / lo)) : 1 : hi ? clamp(Math.log(hi / r) / Math.log(hi / l.rpm)) : 1;
      for (const g of l.g) this.set(g.gain, sin(w * Math.PI / 2), .05); for (const s of l.s) this.set(s.playbackRate, r / l.rpm * dop, .04);
    });
    // 怠速只聽錄音；加速時（負載 L）變大聲、變厚、變亮，並帶出風扇與渦輪；鬆油門滑行時收斂
    if (big) { this.set(c.pg.gain, .62 + .6 * L + .12 * k, .1); this.set(c.tone.frequency, 2400 + 5200 * L + 1500 * k, .1); c.body.forEach((b, i) => this.set(b.gain, (i ? 4.5 : 3.5) * L, .12)); this.set(c.fg.gain, .5 * max(0, k - .26) * (.5 + .9 * L), .12); this.set(c.ff.frequency, 320 + 700 * k, .1); }
    else { this.set(c.pg.gain, .55 + .5 * L + .2 * k, .08); this.set(c.tone.frequency, 900 + 1900 * L + 500 * k, .06); this.set(c.tg.gain, .11 + .14 * L + .06 * k, .05); this.set(c.fg.gain, .25 * k * k, .1); this.set(c.ff.frequency, 500 + 900 * k, .1); }
    c.boost += (L * k - c.boost) * min(1, dt / .5); this.set(c.wg.gain, big ? .02 * c.boost ** 1.5 : 0, .08); this.set(c.osc.frequency, (2400 + 4200 * c.boost) * dop, .08); this.set(c.level.gain, MIX.engine * (big ? 1 - .35 * this.ride : .4), .3);
    this.set(c.yg.gain, MIX.tyre * (v.v / 12.5) ** 1.6 * (big ? 1 : .6), .06); this.set(c.yf.frequency, 420 + 48 * v.v, .1);
    const m = [v.cx, v.cy, 1.2 + z];
    for (const n of ev) {
      if (n === 'tick' || n === 'tock') this.play(n, ...m, MIX.relay, { ref: 1.8, send: 0 }); else if (n === 'beep') { if (big) for (const f of [v.spec.front - .5, v.spec.rear + .5]) this.play('beep', ...at(f), 1 + z, MIX.beep, { ref: 4 }); }
      else if (!big) continue; else if (n === 'stop') { this.play('airShort', ...at(2.9), .5 + z, MIX.air * .5, { vary: .1 }); this.play('airLong', ...at(-2.9), .5 + z, MIX.air * .75, { delay: .55, vary: .1 }); } else if (n === 'go') this.play('airShort', ...at(-2.9), .5 + z, MIX.air * .8, { rate: .9, vary: .1 });
      else for (const p of v.spec.doors.filter((_, i) => i % 2 === 0)) { const q = at(p.x, p.y); if (n === 'doorEnd') this.play('doorThunk', ...q, 1.3 + z, MIX.busDoor * .8, { vary: .12 }); else this.play('doorAir', ...q, 1.8 + z, MIX.busDoor * .55, { rate: n === 'doorOpen' ? 1 : 1.12, vary: .06 }); }
    }
  }

  // ---------- 每幀 ----------
  /** s：{ pos, dir, up (Three 座標), t, hour, vehicles, gate: { x, y, span }, boom, doors, walking, follow } */
  update(dt, s) {
    this.acc += dt; if (this.acc < TICK) return; dt = min(this.acc, .25); this.acc = 0;
    const L = this.ctx.listener, x = s.pos.x, y = -s.pos.z, dx = x - this.cam.x, dy = y - this.cam.y; this.cam = { x, y, z: s.pos.y, h: s.pos.y - H(x, y) };
    if (L.positionX) { [['positionX', s.pos.x], ['positionY', s.pos.y], ['positionZ', s.pos.z], ['forwardX', s.dir.x], ['forwardY', s.dir.y], ['forwardZ', s.dir.z], ['upX', s.up.x], ['upY', s.up.y], ['upZ', s.up.z]].forEach(([k, v]) => this.set(L[k], v, .02)); }
    else { L.setPosition(s.pos.x, s.pos.y, s.pos.z); L.setOrientation(s.dir.x, s.dir.y, s.dir.z, s.up.x, s.up.y, s.up.z); }                                                                          // Firefox
    for (const v of this.cars.keys()) if (!s.vehicles.includes(v)) this.dropCar(v); for (const v of s.vehicles) this.car(v, dt, s.follow);
    this.ambience(dt, s); this.gates(dt, s); this.steps(s.walking, dx, dy, dt);
  }
}

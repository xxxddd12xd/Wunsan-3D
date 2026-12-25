// 波形合成：沒有錄音可用的音效在這裡用程式算出來（錄音的部分見 tools/sfx.py）。純函式，瀏覽器在 Worker 執行，Node 也能跑
// 每個聲音回傳 { ch: [Float32Array, ...], loop }。loop 的聲音頭尾相接無縫
// 要換成錄音：把 SOUNDS 裡對應的項目拿掉，在 tools/sfx.py 輸出同名檔案即可
import { ENGINES } from './drive.js';
const TAU = Math.PI * 2, { sin, exp, abs, max, min, floor, round } = Math;
const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const env = (u, a = .1, r = .3) => u <= 0 || u >= 1 ? 0 : min(1, u / a, (1 - u) / r) ** 2 * (3 - 2 * min(1, u / a, (1 - u) / r));      // 平滑起落
const curve = (pts, u) => { let i = 1; while (i < pts.length - 1 && pts[i][0] < u) i++; const [a, x] = pts[i - 1], [b, y] = pts[i], k = max(0, min(1, (u - a) / (b - a))); return x + (y - x) * k * k * (3 - 2 * k); };

/** 雙二階濾波。loop = 先空跑一圈取得穩態，濾完仍然首尾相接 */
function filt(x, sr, type, f, Q = .707, loop = false) {
  const w = TAU * min(f, sr * .45) / sr, c = Math.cos(w), al = sin(w) / (2 * Q), a0 = 1 + al, a1 = -2 * c / a0, a2 = (1 - al) / a0;
  const [b0, b1, b2] = (type === 'lp' ? [(1 - c) / 2, 1 - c, (1 - c) / 2] : type === 'hp' ? [(1 + c) / 2, -1 - c, (1 + c) / 2] : [al, 0, -al]).map(b => b / a0), y = new Float32Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let p = loop ? 0 : 1; p < 2; p++) for (let i = 0; i < x.length; i++) { const v = b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; }
  return y;
}
const rms = x => Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length), peak = x => x.reduce((m, v) => max(m, abs(v)), 1e-9);
const scale = (x, k) => { for (let i = 0; i < x.length; i++) x[i] *= k; return x; };
const mix = (...l) => { const o = new Float32Array(max(...l.map(([x]) => x.length))); for (const [x, g] of l) for (let i = 0; i < x.length; i++) o[i] += x[i] * g; return o; };
const level = (x, to = .12) => { scale(x, to / max(rms(x), 1e-9)); const p = peak(x); return p > .98 ? scale(x, .98 / p) : x; };               // 循環音：統一有效值
const shot = (x, to = .8) => scale(x, to / peak(x));                                                                              // 單發音：統一峰值

export function makeSynth(sr) {
  const N = s => round(s * sr), noise = (s, seed) => { const r = rng(seed), x = new Float32Array(N(s)); for (let i = 0; i < x.length; i++) x[i] = r() * 2 - 1; return x; };
  const pink = (s, seed) => { const w = noise(s, seed); return mix([filt(w, sr, 'lp', 90, .6, true), 6], [filt(w, sr, 'lp', 500, .5, true), 1.6], [filt(w, sr, 'lp', 3000, .5, true), .5], [w, .12]); };
  const shape = (x, f) => { for (let i = 0; i < x.length; i++) x[i] *= f(i / sr, i / x.length); return x; };
  /** 在 x 的時間 t 加入一段聲音，超出尾端就繞回開頭 */
  const add = (x, t, d, f, wrap = true) => { const i0 = round(t * sr), n = N(d); for (let i = 0; i < n; i++) { let j = i0 + i; if (j >= x.length) { if (!wrap) break; j %= x.length; } x[j] += f(i / sr, i / n); } };
  const ring = (x, t, f, tau, g, wrap) => add(x, t, tau * 6, s => sin(TAU * f * s) * exp(-s / tau) * g, wrap);                       // 金屬／箱體共振
  const thud = (d, f0, f1, tau, grit, seed) => { const n = filt(noise(d, seed), sr, 'lp', 1400), x = new Float32Array(N(d)); let p = 0; for (let i = 0; i < x.length; i++) { const t = i / sr; p += TAU * (f1 + (f0 - f1) * exp(-t / .02)) / sr; x[i] = (sin(p) * exp(-t / tau) + n[i] * grit * exp(-t / (tau * .5))) * min(1, t / .001); } return x; };
  const air = (d, lo, hi, a, tau, seed) => { const x = filt(filt(noise(d, seed), sr, 'hp', lo), sr, 'lp', hi); return shape(x, (t, u) => min(1, t / a) * exp(-t / tau) * min(1, (1 - u) * 12)); };

  /**
   * 引擎在某個固定轉速下的聲音，回傳 [低頻燃爆, 機械敲擊]。每個轉速各自合成，車體共鳴的音高才不會跟著轉速跑
   * uneven 各缸強弱差異（越大越「隆隆」、越小越像單一音調）、tau 排氣脈衝長度、burn 燃燒噪音 [低, 高, 衰減, 量]、knock 缸體共振頻率
   */
  function engine({ cyl, uneven, tau, burn, knock, seed }, rpm) {
    const r = rng(seed * 97 + rpm), own = rng(seed + 5), D = 120 / rpm, cycles = round(2.6 / D), pulse = new Float32Array(N(cycles * D)), tick = new Float32Array(pulse.length);
    const g = Array.from({ length: cyl }, () => 1 + (own() - .5) * 2 * uneven), lag = g.map(() => (own() - .5) * uneven * .012), [lo, hi, fall, much] = burn;
    const n = filt(noise(1, seed + 1), sr, 'hp', 800), b = level(filt(filt(noise(1, seed + 2), sr, 'hp', lo), sr, 'lp', hi), .3);
    for (let c = 0; c < cycles; c++) for (let k = 0; k < cyl; k++) {
      const t = max(0, (c + k / cyl) * D + lag[k] + r() * .003 * uneven), a = g[k] * (1 + (r() - .5) * uneven), e = .35 + r() * 1.3, o = floor(r() * sr * .8), q = floor(r() * sr * .8);
      add(pulse, t, tau * 9, s => (exp(-s / tau) - exp(-s / (tau * .3))) * a); add(pulse, t, fall * 6, s => b[o + round(s * sr)] * min(1, s / .002) * exp(-s / fall) * much * e);
      add(tick, t + r() * .0015, .02, s => n[q + round(s * sr)] * min(1, s / .0004) * exp(-s / .003) * e * .8); for (const f of knock) ring(tick, t + r() * .002, f * (.96 + r() * .08), .0035, .3 * e * (.4 + r()));
    }
    return [level(filt(pulse, sr, 'hp', 18, .7, true), .2), level(filt(tick, sr, 'lp', 5200, .6, true), .08)];
  }
  const TYPES = { petrol: { cyl: 4, uneven: .12, tau: .003, burn: [200, 1100, .006, .35], knock: [1500, 2600], seed: 23 } };

  /** 鳥鳴：notes = [{ t, d, f: [[u, Hz], ...], g, h: [倍音], am: [Hz, 深度], fm: [Hz, 深度] }] */
  function call(notes) {
    const x = new Float32Array(N(max(...notes.map(n => n.t + n.d)) + .02));
    for (const { t, d, f, g = 1, h = [], am, fm } of notes) { let p = 0; add(x, t, d, (s, u) => { p += TAU * curve(f, u) * (fm ? 1 + fm[1] * sin(TAU * fm[0] * s) : 1) / sr; let v = sin(p); h.forEach((k, i) => v += k * sin(p * (i + 2))); return v * g * env(u, .16, .45) * (am ? 1 - am[1] * (.5 + .5 * sin(TAU * am[0] * s)) : 1); }, false); }
    return shot(x);
  }
  const BIRDS = {
    // 白頭翁：響亮圓潤的三到五音節
    bulbul: r => { let t = 0; const k = .92 + r() * .2, form = [[[0, 1900], [.4, 2650], [1, 2250]], [[0, 2900], [.5, 2500], [1, 1900]], [[0, 2050], [.6, 2450], [1, 2850]], [[0, 2700], [.3, 3050], [1, 2100]]], first = floor(r() * 4); return call(Array.from({ length: 3 + floor(r() * 3) }, (_, i) => { const d = .09 + r() * .08, n = { t, d, f: form[(first + i * (r() < .5 ? 1 : 2)) % 4].map(([u, f]) => [u, f * k * (.97 + r() * .06)]), g: .7 + r() * .3, h: [.22, .09], fm: [70, .012] }; t += d + .035 + r() * .05; return n; })); },
    // 麻雀：短促的啾聲
    sparrow: r => { let t = 0; const k = .9 + r() * .22; return call(Array.from({ length: 1 + floor(r() * 5) }, () => { const d = .055 + r() * .04, n = { t, d, f: [[0, 3300 * k], [.35, (4700 + r() * 500) * k], [1, 2900 * k]], g: .6 + r() * .4, h: [.3, .12] }; t += d + .14 + r() * .26; return n; })); },
    // 綠繡眼：細而高的連續鳴叫
    whiteeye: r => { let t = 0; const k = .92 + r() * .15; return call(Array.from({ length: 4 + floor(r() * 6) }, () => { const d = .07 + r() * .07, a = (3900 + r() * 1100) * k, n = { t, d, f: [[0, a], [.5, a * (1.05 + r() * .15)], [1, a * (.85 + r() * .1)]], g: .5 + r() * .5, h: [.12], am: [115, .4] }; t += d + .03 + r() * .06; return n; })); },
    // 珠頸斑鳩：低沉的「咕咕—咕」
    dove: r => { const k = .94 + r() * .12, n = (t, d, a, b, g, am) => ({ t, d, f: [[0, a * k], [.4, b * k], [1, a * .95 * k]], g, h: [.14, .04], am }); return call([0, 1.75, 3.5].slice(0, 1 + floor(r() * 3)).flatMap(o => [n(o, .2, 470, 540, .6), n(o + .27, .22, 490, 560, .75), n(o + .58, .55, 520, 590, 1, [27, .55])])); },
    // 五色鳥：敲木魚般的連續單音
    barbet: r => { let t = 0; const f = 930 + r() * 130; return call(Array.from({ length: 9 + floor(r() * 10) }, (_, i) => { const n = { t, d: .075, f: [[0, f * .94], [.3, f], [1, f * .97]], g: min(1, .4 + i * .15), h: [.1, .05] }; t += i % 5 === 4 ? .2 : .118; return n; })); },
  };

  const SOUNDS = {
    // ----- 車輛 -----
    ...Object.fromEntries(Object.values(ENGINES).filter(e => !e.recorded).flatMap(({ loop: k, layers }) => layers.flatMap(rpm => { let e; const get = i => () => ({ ch: [(e ??= engine(TYPES[k], rpm))[i]], loop: true }); return [[`${k}Pulse${rpm}`, get(0)], [`${k}Tick${rpm}`, get(1)]]; }))),
    pink: () => ({ ch: [level(pink(7, 31), .16)], loop: true }), white: () => ({ ch: [level(noise(5, 37), .16)], loop: true }),
    beep: () => { const x = new Float32Array(N(.26)); add(x, 0, .26, (t, u) => (sin(TAU * 1040 * t) + .32 * sin(TAU * 2080 * t) + .22 * sin(TAU * 3120 * t)) * env(u, .04, .1), false); return { ch: [shot(x)] }; },
    tick: () => { const x = new Float32Array(N(.05)); ring(x, 0, 2700, .0035, 1, false); ring(x, 0, 1250, .005, .7, false); return { ch: [shot(x)] }; },
    tock: () => { const x = new Float32Array(N(.05)); ring(x, 0, 2050, .0035, 1, false); ring(x, 0, 900, .006, .8, false); return { ch: [shot(x)] }; },
    airLong: () => ({ ch: [shot(mix([air(1.1, 1500, 9500, .006, .2, 41), 1], [thud(.2, 160, 90, .03, .4, 42), .12]))] }), airShort: () => ({ ch: [shot(air(.4, 2200, 10500, .004, .075, 43))] }),
    doorAir: () => ({ ch: [shot(mix([air(1.5, 900, 6000, .05, .6, 44), 1], [shape(filt(noise(1.5, 45), sr, 'bp', 420, 3), (t, u) => env(u, .2, .4)), .9]))] }),
    doorThunk: () => { const x = thud(.4, 190, 88, .055, .8, 46); ring(x, .004, 640, .02, .25, false); ring(x, .045, 410, .03, .22, false); return { ch: [shot(x)] }; },

    // ----- 校門機械 -----
    motor: () => { const x = new Float32Array(N(2)); add(x, 0, 2, t => .6 * sin(TAU * 120 * t) + .3 * sin(TAU * 240 * t) + .22 * sin(TAU * 720 * t + .8 * sin(TAU * 30 * t)) + .12 * sin(TAU * 1440 * t + 1.1 * sin(TAU * 30 * t)) + .06 * sin(TAU * 2160 * t)); return { ch: [level(mix([x, 1], [filt(noise(2, 51), sr, 'bp', 900, 1, true), .5]))], loop: true }; },
    rollers: () => { const r = rng(53), x = new Float32Array(N(3)); for (let i = 0; i < 95; i++) { const t = r() * 3, g = .25 + r() ** 3; for (const f of [1150, 1870, 2930, 4310]) ring(x, t, f * (.9 + r() * .2), .004 + r() * .012, g * (.4 + r() * .6)); } return { ch: [level(mix([x, .3], [filt(noise(3, 54), sr, 'bp', 260, .8, true), 1.4], [filt(noise(3, 55), sr, 'bp', 1700, .7, true), .25]), .11)], loop: true }; },
    clank: () => { const x = thud(.7, 170, 95, .05, .7, 56); for (const [f, tau, g] of [[523, .09, .3], [1187, .12, .28], [1931, .07, .2], [3010, .05, .14]]) ring(x, .002, f, tau, g, false); return { ch: [shot(x)] }; },

    // ----- 步行與鐘聲 -----
    ...Object.fromEntries([0, 1, 2, 3, 4, 5].map(i => ['step' + i, () => { const r = rng(61 + i * 7), n = filt(filt(noise(.24, 62 + i * 7), sr, 'hp', 500), sr, 'lp', 4200 + r() * 1500), x = thud(.24, 150 + r() * 40, 78, .022, .5, 63 + i * 7), lag = .07 + r() * .03; shape(n, t => exp(-t / .012) * .5 + (t > lag ? exp(-(t - lag) / .028) * min(1, (t - lag) / .006) * .42 : 0)); return { ch: [shot(mix([x, .8], [n, 1.6]), .6 + r() * .2)] }; }])),
    // 上課鐘：西敏寺鐘聲十六音，經校園擴音喇叭播出
    bell: () => {
      const note = { G: 392, C: 523.25, D: 587.33, E: 659.26 }, x = new Float32Array(N(19)); let t = .05;
      for (const bar of ['ECDG', 'CDEC', 'EDCG', 'GDEC']) { [...bar].forEach((k, i) => { const f = note[k]; for (const [m, g, tau] of [[1, 1, 1.5], [2, .55, 1], [3, .22, .6], [4.2, .2, .4], [5.43, .1, .22], [.5, .18, 1.6]]) add(x, t, min(5, tau * 5), s => sin(TAU * f * m * s) * exp(-s / tau) * min(1, s / .003) * g, false); t += i === 3 ? 1.5 : .72; }); t += .45; }
      for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * .75); return { ch: [shot(shape(filt(filt(x, sr, 'hp', 330), sr, 'lp', 3600), (_, u) => min(1, (1 - u) * 12)))] };
    },

    // ----- 環境 -----
    ...Object.fromEntries(Object.entries(BIRDS).flatMap(([k, f], j) => [0, 1, 2, 3, 4].map(i => [`${k}${i}`, () => { const r = rng(1009 + j * 131 + i * 17); r(); r(); return { ch: [f(r)] }; }]))),
    // 戶外殘響：幾個牆面反射加上短尾音
    space: () => ({ ch: [95, 96].map(s => { const r = rng(s), x = shape(filt(noise(1.5, s), sr, 'lp', 3200), t => exp(-t / .26) * min(1, t / .03) * .3); for (let i = 0; i < 9; i++) { const t = .018 + r() * .17; x[N(t)] += (r() - .5) * 2 * exp(-t / .1) * 3; } return shot(filt(x, sr, 'hp', 180)); }) }),
  };
  return SOUNDS;
}

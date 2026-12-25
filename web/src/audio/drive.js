// 車輛聲音的行為層：由車速、加速度推算引擎轉速與檔位，並把車輛狀態的變化轉成聲音事件
// 不依賴 Web Audio，可在 Node 執行（見 tools/audio-test.mjs）
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

// layers 各有一段聲音的轉速，播放時在相鄰兩段之間淡化。recorded：用錄音（tools/sfx.py 產生 bus560 等檔），否則由 synth.js 合成
// ratios 各檔總減速比（變速箱 × 終傳）、up 升檔轉速 [輕油門, 全油門]、down 降檔轉速、stall 起步時液力變矩器打滑的轉速、shift 換檔秒數、lag 轉速反應時間
export const ENGINES = {
  bus: { loop: 'bus', recorded: true, layers: [560, 760, 1000, 1300], idle: 560, max: 2100, ratios: [18.8, 10, 7.6, 5.4, 4.05, 3.5], up: [1100, 1420], down: 700, stall: 900, shift: .8, lag: .3 },
  car: { loop: 'petrol', layers: [900, 1700, 3200], idle: 720, max: 5500, ratios: [14.5, 8.2, 5.4, 4, 3.1, 2.6], up: [1900, 3300], down: 1150, stall: 1700, shift: .3, lag: .11 },
};

export class VehicleVoice {
  /** v：traffic/vehicle.js 的 Vehicle */
  constructor(v) {
    this.v = v; this.e = ENGINES[v.model] ?? ENGINES.car; this.gear = 0; this.shifting = 0; this.load = 0; this.rpm = this.e.idle;
    while (this.gear < this.e.ratios.length - 1 && this.coupled(this.gear) > this.e.up[0]) this.gear++; this.rpm = Math.max(this.e.idle, this.coupled(this.gear)); this.was = this.look();
  }
  coupled(g) { return this.v.v / this.v.spec.radius * 30 / Math.PI * this.e.ratios[g]; }                // 完全咬合時的引擎轉速
  look() { const { v } = this, l = v.lamp; return { lamp: !!(l.left || l.right), moving: v.v > 0, door: v.door }; }

  /** 推進並回傳這一步發生的事件 */
  update(dt) {
    const { v, e } = this, { k } = v, pull = Math.min(k.accel, k.power / Math.max(v.v, 1));
    const want = v.v === 0 ? .06 : v.a < -.12 ? 0 : clamp((v.a + .12 + v.v * v.v * .0012) / pull, 0, 1);  // 維持車速也需要一點油門
    if (this.shifting > 0) this.shifting -= dt;
    else {
      const r = this.coupled(this.gear), up = e.up[0] + (e.up[1] - e.up[0]) * this.load;
      if (r > up && this.gear < e.ratios.length - 1 && this.coupled(this.gear + 1) > e.down * 1.1) { this.gear++; this.shifting = e.shift; }
      else if (r < e.down && this.gear > 0) { this.gear--; this.shifting = e.shift * .6; }
    }
    const load = this.shifting > 0 ? want * .25 : want; this.load += (load - this.load) * Math.min(1, dt / .14);
    const slip = this.gear === 0 ? e.idle + (e.stall - e.idle) * this.load : e.idle, to = clamp(Math.max(slip, this.coupled(this.gear)), e.idle, e.max);
    this.rpm += (to - this.rpm) * Math.min(1, dt / e.lag);
    return this.events();
  }

  events() {
    const a = this.was, b = this.was = this.look(), { v } = this, out = [];
    if (b.lamp !== a.lamp) { out.push(b.lamp ? 'tick' : 'tock'); if (b.lamp && (b.moving || v.dwell?.leaving)) out.push('beep'); }      // 靠站上下客時只閃燈不鳴叫
    if (a.moving && !b.moving) out.push('stop'); if (!a.moving && b.moving) out.push('go');
    if (a.door === 0 && b.door > 0) out.push('doorOpen'); if (a.door === 1 && b.door < 1) out.push('doorClose');
    if ((a.door < 1 && b.door === 1) || (a.door > 0 && b.door === 0)) out.push('doorEnd');
    return out;
  }
}

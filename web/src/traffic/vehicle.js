// 車輛物理（遊戲常用的簡化版）：
//   縱向：駕駛決定目標加速度，受引擎出力、煞車力與急動度 (jerk) 限制；跟車用 IDM
//   橫向：前軸沿路徑走，後軸被軸距拖著跑（自行車模型），因此轉彎會有內輪差，前輪轉角由兩者夾角得出
//   車身：俯仰、側傾各一組彈簧阻尼，煞車點頭、過彎外傾
export const CLASSES = {
  bus: { accel: 1.05, power: 7.5, brake: 1.15, maxBrake: 4.5, lat: 1.5, jerk: 1.6, headway: 1.6, gap: 2.5, pitch: .010, roll: .020, freq: 1.15, damp: .32, hold: 1.1 },
  car: { accel: 2.0, power: 18, brake: 1.9, maxBrake: 7, lat: 2.4, jerk: 3.0, headway: 1.3, gap: 2.0, pitch: .012, roll: .016, freq: 1.6, damp: .35, hold: .6 },
};
const BLINK_HZ = 1.4, SIGNAL_AHEAD = 38, LOOK = 90, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

export class Vehicle {
  /** spec：vehicles.json 的車輛尺寸 (length, width, front, rear, wheelbase, radius, doors) */
  constructor(model, spec, path, { s = 0, v = 0 } = {}) {
    Object.assign(this, { model, spec, path, s: s + spec.wheelbase, v, a: 0, yawRate: 0, steer: 0, spin: 0, door: 0, dwell: null, wait: 0, braking: false, brakeLight: 0, blink: null, blinkT: 0, done: false, reason: '' });
    this.k = CLASSES[model] ?? CLASSES.car; this.nose = spec.front - spec.wheelbase / 2;                 // 前軸到車頭
    const p = path.at(this.s); this.x = p.x; this.y = p.y; this.h = p.h; this.pitch = { x: 0, v: 0 }; this.roll = { x: 0, v: 0 }; this.stops = path.stops.map(q => ({ ...q })); this.committed = new Set();
  }
  get cx() { return this.x - Math.cos(this.h) * this.spec.wheelbase / 2; }                              // 車身原點：前後軸中點
  get cy() { return this.y - Math.sin(this.h) * this.spec.wheelbase / 2; }

  /** world：{ signal(junction, group) -> 'G'|'Y'|'R', ahead(vehicle, range) -> { gap, v } | null, clear(vehicle, 範圍) -> 是否淨空 } */
  update(dt, world) {
    const { k, path } = this, bumper = this.s + this.nose; let target = this.cruise(), req = 0; this.reason = '';
    const limit = (d, vt, why) => { const b = (this.v * this.v - vt * vt) / (2 * Math.max(d, .04)); if (b > req) { req = b; this.reason = why; } };

    for (const c of path.curves) if (c.s0 > this.s && c.s0 - this.s < LOOK) limit(c.s0 - this.s, Math.sqrt(k.lat * c.r), 'curve');                          // 入彎前減速
    for (const L of path.lanes) if (L.s0 > this.s && L.s0 - this.s < LOOK) limit(L.s0 - this.s, L.limit, 'limit');

    let hold = false;                                                                                      // 必須停住不動
    for (const L of path.lines) {                                                                          // 號誌
      const d = L.s - .5 - bumper; if (d < -.8 || d > LOOK) continue; const st = world.signal(L.junction, L.group);
      if (st === 'G') { this.committed.delete(L); continue; }
      if (this.committed.has(L)) continue;
      if (st === 'Y' && this.v > 1 && this.v * this.v / (2 * Math.max(d, .01)) > k.maxBrake * .6) { this.committed.add(L); continue; }                      // 黃燈且已煞不住：通過
      limit(d, 0, 'signal'); if (d < .35) hold = true;
    }
    const stop = this.stops[0];                                                                            // 站牌
    if (stop) { const d = stop.s - this.s; if (d < LOOK) { limit(d, 0, 'stop'); if (d < .25) hold = true; } }

    let acc = Math.min(k.accel, k.power / Math.max(this.v, 1)); acc *= this.v < target ? 1 - (this.v / target) ** 4 : clamp((target - this.v) / .8, -1.2, 0) / acc;
    this.braking = req > k.brake * .92 || (this.braking && req > k.brake * .35);
    if (this.braking) acc = -Math.min(req, k.maxBrake); else if (req > k.brake * .6) acc = Math.min(acc, -.15);                                             // 接近煞車點先鬆油門
    const lead = world.ahead(this, 14 + this.v * 3.5);                                                     // 跟車與行人
    if (lead) { const want = k.gap + Math.max(0, this.v * k.headway + this.v * (this.v - lead.v) / (2 * Math.sqrt(k.accel * k.brake))), g = Math.max(lead.gap, .1); const idm = k.accel * (1 - (this.v / target) ** 4 - (want / g) ** 2); if (idm < acc) { acc = Math.max(idm, -k.maxBrake); this.reason = 'lead'; } if (lead.gap < k.gap && this.v < .2) hold = true; }

    if (this.v < .12 && (hold || this.dwell)) { this.v = this.a = 0; this.wait = k.hold; }                 // 停妥，之後要重新起步須經過反應時間
    else if (this.v === 0 && (this.wait -= dt) > 0) this.a = 0;
    else { const j = acc < this.a ? Math.max(4, -acc * 3) : k.jerk; this.a += clamp(acc - this.a, -j * dt, (this.a < 0 ? 5 : j) * dt); this.v = Math.max(0, this.v + this.a * dt); if (hold && this.v < .3) this.v = Math.max(0, this.v - 1.2 * dt); }

    this.atStop(dt, stop, world); this.move(dt); this.lights(dt); this.body(dt);
    if (this.s >= path.length - .01) this.done = true;
  }

  cruise() { const c = this.path.curves.find(c => this.s > c.s0 - .5 && this.s - this.spec.wheelbase < c.s1); return Math.min(this.path.lane(this.s).limit, c ? Math.sqrt(this.k.lat * c.r) : 99); }

  /** 靠站：停妥 → 開門 → 上下客 → 關門 → 打左燈、等車道淨空 → 起步 */
  atStop(dt, stop, world) {
    if (stop && !this.dwell && this.v === 0 && Math.abs(stop.s - this.s) < .5) this.dwell = { t: 0, end: stop.dwell };
    if (!this.dwell) return;
    const t = this.dwell.t += dt, e = this.dwell.end; this.door = clamp((t - .8) / 1.4, 0, 1) * clamp((e - t) / 1.4, 0, 1); this.dwell.leaving = t > e;
    const next = this.path.lanes[this.path.lanes.indexOf(this.path.lane(this.s)) + 1];
    if (t > e + 2.2 && (!next?.yield || world.clear(this, next.yield))) { this.dwell = null; this.stops.shift(); this.wait = 0; }
  }

  move(dt) {
    const ds = this.v * dt, L = this.spec.wheelbase, rx = this.x - Math.cos(this.h) * L, ry = this.y - Math.sin(this.h) * L; this.s += ds;
    const p = this.path.at(this.s), h = Math.atan2(p.y - ry, p.x - rx), dh = wrap(h - this.h); this.x = p.x; this.y = p.y; this.h = h;
    this.yawRate += ((dt > 0 ? dh / dt : 0) - this.yawRate) * Math.min(1, dt * 12); this.steer = wrap(p.h - h); this.spin = (this.spin + ds / this.spec.radius) % (Math.PI * 2);
  }

  /** 阿克曼轉向：內側輪轉得比外側多。side = 輪子的 y（左正） */
  wheelSteer(side) { const t = Math.tan(this.steer), L = this.spec.wheelbase; return Math.atan(L * t / (L - side * t)); }

  lights(dt) {
    const press = this.a < -.3 || this.v === 0; this.brakeLight = press ? .18 : Math.max(0, this.brakeLight - dt);                                          // 延遲熄滅，避免閃爍
    let b = null; const cur = this.path.lane(this.s), i = this.path.lanes.indexOf(cur), next = this.path.lanes[i + 1], left = cur.s1 - this.s;
    if (this.dwell) b = this.dwell.leaving ? 'L' : 'R'; else { b = cur.blink ?? null; if (next && left < (cur.blink ? 5 : SIGNAL_AHEAD) && !(this.stops[0] && this.stops[0].s > this.s && this.stops[0].s < cur.s1)) b = next.blink ?? b; }
    if (b !== this.blink) { this.blink = b; this.blinkT = 0; } this.blinkT += dt;
  }
  get lamp() { const on = this.blink && this.blinkT * BLINK_HZ % 1 < .5; return { brake: this.brakeLight > 0 ? 1 : 0, left: on && this.blink === 'L' ? 1 : 0, right: on && this.blink === 'R' ? 1 : 0 }; }

  body(dt) {
    const { freq, damp, pitch, roll } = this.k, w = freq * Math.PI * 2; for (const [q, to] of [[this.pitch, -this.a * pitch], [this.roll, this.v * this.yawRate * roll]]) { q.v += (w * w * (to - q.x) - 2 * damp * w * q.v) * dt; q.x += q.v * dt; }
  }
}

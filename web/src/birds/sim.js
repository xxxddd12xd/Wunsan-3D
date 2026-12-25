// 鳥的行為：成群移動、覓食、停棲、飛行、受驚、夜間歸巢。不依賴 three.js，可在 Node 執行（見 tools/birds-test.mjs）
// 座標為 Blender 平面 (+X 西、+Y 南、Z 上)，公尺。停棲點、覓食點、建築高度圖來自 models/birds.json
const { sin, cos, min, max, hypot, atan2, abs, PI, exp, floor } = Math, TAU = PI * 2, clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), wrap = a => atan2(sin(a), cos(a));

/** n 隻數、flock 每群幾隻、speed 巡航速度 (m/s)、flap 每秒拍翅（真實約 1.5 倍，60 fps 下會看成閃爍）、bound 拍幾秒就收翅滑一下、shy 人走多近會飛走、ground 覓食時落地的機率；perch 各種停棲點的偏好 */
export const KINDS = {
  bulbul: { n: 8, flock: 2, speed: 8, flap: 9, bound: [.55, .16], shy: 4.5, ground: .22, perch: { tree: 1, wire: .8, top: .35 }, stay: [16, 46] },
  sparrow: { n: 16, flock: 4, speed: 8.5, flap: 11, bound: [.40, .14], shy: 3.6, ground: .72, perch: { tree: .55, wire: .8, top: 1 }, stay: [14, 40] },
  dove: { n: 6, flock: 2, speed: 10, flap: 6, bound: null, shy: 3.0, ground: .60, perch: { tree: .7, wire: 1, top: .8 }, stay: [25, 70] },
};
export const DAY = [5.4, 18.3];                                         // 這段時間以外回巢休息
const FAR = 95, REACH = [7, 42], FLIGHT_N = 24;                          // 離鏡頭超過 FAR 就看不見，換到鏡頭附近繼續；REACH 是平常離注視點的距離

/** 三次貝茲曲線，附弧長表 */
class Flight {
  constructor(a, b, lift, rnd) {
    const dx = b.x - a.x, dy = b.y - a.y, d = hypot(dx, dy), side = (rnd() - .5) * d * .22, nx = -dy / (d || 1) * side, ny = dx / (d || 1) * side, top = max(a.z, b.z) + lift;
    this.p = [[a.x, a.y, a.z], [a.x + dx * .22 + nx, a.y + dy * .22 + ny, mix(a.z, top, .95)], [b.x - dx * .24 + nx, b.y - dy * .24 + ny, mix(b.z, top, .85)], [b.x, b.y, b.z]]; this.len = [0]; let q = this.p[0];
    for (let i = 1; i <= FLIGHT_N; i++) { const r = this.at(i / FLIGHT_N); this.len.push(this.len[i - 1] + hypot(r[0] - q[0], r[1] - q[1], r[2] - q[2])); q = r; } this.length = this.len[FLIGHT_N];
  }
  at(t) { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t, [p, q, r, s] = this.p; return [0, 1, 2].map(i => a * p[i] + b * q[i] + c * r[i] + d * s[i]); }
  /** 走了 s 公尺時的位置與前進方向 */
  along(s) { s = clamp(s, 0, this.length); let i = 1; while (i < FLIGHT_N && this.len[i] < s) i++; const t = (i - 1 + (s - this.len[i - 1]) / max(1e-6, this.len[i] - this.len[i - 1])) / FLIGHT_N, p = this.at(t), e = .004, a = this.at(max(0, t - e)), b = this.at(min(1, t + e)), v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = hypot(...v) || 1; return { p, v: v.map(c => c / l) }; }
}

export class BirdSim {
  /** data：birds.json；instances：scene.json 的 instances（樹的位置）；H(x, y)：地面高度 */
  constructor(data, instances, { H = () => 0, random = Math.random, kinds = KINDS } = {}) {
    this.H = H; this.random = random; this.kinds = kinds; this.data = data; this.time = 0; this.focus = null; this.perches = []; this.birds = []; this.flocks = [];
    const inMap = (x, y) => x > -78 && x < 106 && y > -44 && y < 120;
    for (const [n, L] of Object.entries(data.trees)) for (const [x, y, z, a, sx, sy, sz] of instances[n] ?? []) if (inMap(x, y)) for (const [px, py, pz, h] of L) this.perches.push({ kind: 'tree', x: x + sx * (px * cos(a) - py * sin(a)), y: y + sy * (px * sin(a) + py * cos(a)), z: z + sz * pz, h: h + a, both: true });
    for (const [x, y, z, h] of data.tops) this.perches.push({ kind: 'top', x, y, z, h });
    for (const w of data.wires) for (let i = 1; i < w.length - 1; i++) { const [a, b, c] = [w[i - 1], w[i], w[i + 1]]; if (inMap(b[0], b[1])) for (const t of [0, .33, .66]) this.perches.push({ kind: 'wire', x: mix(b[0], c[0], t), y: mix(b[1], c[1], t), z: mix(b[2], c[2], t), h: atan2(c[1] - a[1], c[0] - a[0]) + PI / 2, both: true }); }
    this.perches = this.perches.filter(p => p.z - H(p.x, p.y) > 1.5);       // 種在陡坡上的樹，靠坡的枝條離地太近
    this.nests = data.nests.map(([sp, x, y, z, h, s]) => ({ kind: 'nest', sp, x, y, z: z + { bulbul: .022, dove: .030, sparrow: .040 }[sp] * s, h: sp === 'sparrow' ? h : h + .6, sit: sp !== 'sparrow', tree: s === .9 || sp === 'bulbul' }));      // 麻雀的巢塞在瓦溝，成鳥站在草團上
    this.ground = data.ground.map(([x, y, z, gx, gy, soft]) => ({ kind: 'ground', x, y, z, gx, gy, soft }));
    for (const [sp, k] of Object.entries(kinds)) for (let i = 0; i < k.n; i++) {
      if (i % k.flock === 0) this.flocks.push({ sp, k, t: 0, area: null, mode: 'perch', members: [] });
      const f = this.flocks.at(-1), b = { sp, k, m: data.species[sp], flock: f, x: 0, y: 0, z: -50, h: random() * TAU, state: 'perch', spot: null, fly: 0, spread: 0, crouch: 0, flap: 0, phase: random() * TAU, pitch: 0, roll: 0, tilt: 0, yaw: 0, yawTo: 0, nod: 0, nodTo: 0, look: random(), act: null, wait: 0, sing: 0, delay: -1, next: null, v: 0, scale: .95 + random() * .1 }; f.members.push(b); this.birds.push(b);
    }
  }
  r(a, b) { return a + (b - a) * this.random(); }
  /** 建築高度（離地）；地形高低另計，差距遠小於安全餘裕 */
  roof(x, y) { const m = this.data.hmap, r = m.rows[floor((y - m.y) / m.d)]; return r?.[floor((x - m.x) / m.d)] ?? 0; }

  // ---------- 選地點 ----------
  ok(p, b) { return !p.by || p.by === b; }
  pick(list, want, score, tries = 60) { let best = null, s = -1e9; for (let i = 0; i < tries; i++) { const p = list[floor(this.random() * list.length)]; if (!want(p)) continue; const q = score(p) + this.random() * .6; if (q > s) { s = q; best = p; } } return best; }
  /** 在 c 附近 r 公尺內找停棲點 */
  perchNear(b, c, r) { const w = b.k.perch; return this.pick(this.perches, p => this.ok(p, b) && hypot(p.x - c.x, p.y - c.y) < r, p => (w[p.kind] ?? 0) * 1.4 - hypot(p.x - c.x, p.y - c.y) / r, 260); }
  groundNear(c, r) { return this.pick(this.ground, p => hypot(p.x - c.x, p.y - c.y) < r && !this.scared(p, 1.5), p => p.soft * .5 - hypot(p.x - c.x, p.y - c.y) / r, 160); }
  scared(p, k = 1) { return this.threats.some(t => hypot(t.x - p.x, t.y - p.y, (t.z ?? p.z) - p.z) < t.r * k); }

  /** 飛行路線：由低到高試幾種弧度，不穿過建築；都不行就回傳 null */
  route(a, b) {
    const d = hypot(b.x - a.x, b.y - a.y); for (let lift = clamp(d * .10, .25, 3), k = 0; k < 6; k++, lift = lift * 1.7 + .8) {
      const f = new Flight(a, b, lift, this.random); let clear = true;
      for (let i = 1; i < 32 && clear; i++) { const p = f.at(i / 32); if (hypot(p[0] - a.x, p[1] - a.y) < 2.9 || hypot(p[0] - b.x, p[1] - b.y) < 2.9) continue; const top = this.roof(p[0], p[1]); if (top > .8 && p[2] < this.H(p[0], p[1]) + top + .6) clear = false; }
      if (clear) return f;
    } return null;
  }

  // ---------- 群 ----------
  night(hour) { return hour < DAY[0] || hour > DAY[1]; }
  /** 決定整群接下來去哪裡、做什麼 */
  plan(f, away) {
    const c = this.focus, k = f.k, a = this.random() * TAU, d = this.r(...REACH) * (away ? .7 : 1); let area = away ? { x: away.x + cos(away.a) * this.r(12, 24), y: away.y + sin(away.a) * this.r(12, 24) } : { x: c.x + cos(a) * d, y: c.y + sin(a) * d };
    f.mode = this.dark ? 'roost' : !away && this.random() < k.ground ? 'forage' : 'perch'; let spot = f.mode === 'forage' ? this.groundNear(area, 22) : this.perchNear(f.members[0], area, 24);
    if (!spot) { f.mode = this.dark ? 'roost' : 'perch'; spot = this.perchNear(f.members[0], area, 45); } if (spot) area = spot;
    const nest = !away && (this.dark || this.random() < .25) ? this.nests.find(n => n.sp === f.sp && !n.by && hypot(n.x - c.x, n.y - c.y) < 48 && !this.scared(n, 1.4)) : null;
    f.area = { x: area.x, y: area.y }; f.t = this.dark ? 1e9 : this.r(...k.stay); f.members.forEach((b, i) => { b.delay = away ? this.r(.02, .35) : this.r(0, .9) * i; b.next = nest && i === 0 ? nest : null; });
  }
  /** 個別成員出發：到群的活動點附近找自己的位置 */
  depart(b) {
    const f = b.flock; for (let i = 0; i < 5; i++) {
      const p = (i === 0 && b.next && this.ok(b.next, b) ? b.next : null) ?? (f.mode === 'forage' ? this.groundNear(f.area, 3.5 + i * 3) : this.perchNear(b, f.area, 6 + i * 6)); if (!p) continue;
      const to = p.kind === 'ground' ? this.step(p, this.r(-1, 1) * .45, this.r(-1, 1) * .45) : p; if (hypot(to.x - b.x, to.y - b.y, to.z - b.z) < .35) return; if (this.go(b, p, to)) return;
    }
  }
  step(p, dx, dy) { return { x: p.x + dx, y: p.y + dy, z: p.z + p.gx * dx + p.gy * dy }; }
  go(b, spot, to) { const path = this.route(b, to); if (!path) return false; this.leave(b); if (spot.kind !== 'ground') spot.by = b; Object.assign(b, { spot, path, s: 0, state: 'fly', act: null, sing: 0, next: null, bt: this.r(0, .3), glide: false }); return true; }
  leave(b) { if (b.spot?.by === b) b.spot.by = null; }
  land(b) { const p = b.spot; b.state = p.kind === 'ground' ? 'ground' : 'perch'; b.path = null; b.v = 0; b.wait = this.r(.3, 1); b.act = null; if (p.kind !== 'ground') { b.x = p.x; b.y = p.y; b.z = p.z; } }
  /** 直接放到某處（開場、鏡頭跳到遠處時） */
  put(b, spot) { this.leave(b); if (spot.kind !== 'ground') spot.by = b; const p = spot.kind === 'ground' ? this.step(spot, this.r(-.45, .45), this.r(-.45, .45)) : spot; Object.assign(b, { spot, x: p.x, y: p.y, z: p.z, path: null, fly: 0, spread: 0, pitch: 0, roll: 0, flap: 0, delay: -1, act: null, sing: 0, h: this.facing(b, spot), jump: true }); b.state = spot.kind === 'ground' ? 'ground' : 'perch'; b.wait = this.r(.2, 2); }
  facing(b, p) { return p.h === undefined ? this.random() * TAU : p.both && abs(wrap(p.h - b.h)) > PI / 2 ? p.h + PI : p.h; }

  /** view = { x, y, z 鏡頭位置, fx, fy 視線水平方向 }；threats = [{ x, y, z?, r }]，r 內的鳥會飛走 */
  update(dt, { view, hour = 12, threats = [] }) {
    this.time += dt; this.threats = threats; const dark = this.night(hour), turned = dark !== this.dark; this.dark = dark;
    const l = hypot(view.fx, view.fy) || 1, look = { x: clamp(view.x + view.fx / l * 14, -70, 100), y: clamp(view.y + view.fy / l * 14, -38, 114) }, jumped = !this.focus || hypot(look.x - this.focus.x, look.y - this.focus.y) > 40; this.focus = look;
    for (const f of this.flocks) {
      const b = f.members[0], d = f.area ? hypot(f.area.x - view.x, f.area.y - view.y) : 1e9;
      if (jumped ? d > 40 : d > FAR && f.members.every(b => hypot(b.x - view.x, b.y - view.y) > FAR)) {      // 看不見時移到鏡頭附近；鏡頭沒有跳動時只放在視線之外
        for (let i = 0; i < 6; i++) { this.plan(f); const s = f.area, q = hypot(s.x - view.x, s.y - view.y); if (jumped || (q > 22 && (view.fx * (s.x - view.x) + view.fy * (s.y - view.y)) / l / q < .2)) { f.members.forEach(b => { const p = b.next ?? (f.mode === 'forage' ? this.groundNear(f.area, 5) : null) ?? this.perchNear(b, f.area, 14) ?? this.perchNear(b, f.area, 60); if (p) this.put(b, p); }); break; } }
        f.t = min(f.t, this.r(4, 22)); f.members.forEach(b => { b.delay = -1; b.next = null; }); continue;
      }
      if (turned || (f.t -= dt) <= 0) { if (turned) f.t = 0; if (turned && !f.turnT) f.turnT = this.r(0, dark ? 12 : 8) + .01; }
      if (f.turnT ? (f.turnT -= dt) <= 0 : f.t <= 0) { f.turnT = 0; this.plan(f); }
    }
    for (const b of this.birds) this.live(b, dt);
  }

  live(b, dt) {
    if (b.spot === null) return; const near = b.state !== 'fly' && this.threats.find(t => hypot(t.x - b.x, t.y - b.y, (t.z ?? b.z) - b.z) < t.r * (b.k.shy / 3.6) * (b.spot.kind === 'nest' ? .5 : 1));
    if (near && b.delay < 0) { this.plan(b.flock, { x: b.x, y: b.y, a: atan2(b.y - near.y, b.x - near.x) + this.r(-.5, .5) }); b.delay = 0; b.flock.t = this.r(6, 14); }
    if (this.dark && b.state === 'ground' && b.delay < 0 && b.flock.mode === 'roost') b.delay = this.r(1, 4);      // 天黑時正在飛、或一時找不到通路的，落地後再試，不留在地上過夜
    if (b.delay >= 0 && (b.delay -= dt) < 0 && b.state !== 'fly') { if (b.sing > 0 && !near) b.delay = b.sing + .1; else { b.delay = -1; this.depart(b); } }
    b.sing = max(0, b.sing - dt); b.prevFlap = b.flap;
    if (b.state === 'fly') this.flying(b, dt); else { this.idle(b, dt); }
    const k = (r) => 1 - exp(-dt * r); b.yaw += wrap(b.yawTo - b.yaw) * k(16); b.nod += (b.nodTo + (b.sing > 0 ? .30 : 0) - b.nod) * k(14);
    b.fly += ((b.state === 'fly' && b.left > .25 ? 1 : 0) - b.fly) * k(b.state === 'fly' ? 16 : 11); if (b.fly < .004) b.fly = 0;
    b.spread += ((b.state === 'fly' ? b.glide ? .0 : 1 : 0) - b.spread) * k(b.state === 'fly' ? 26 : 13); if (b.spread < .004) b.spread = 0;
    b.crouch += ((b.state === 'fly' ? b.left > .5 && b.s > .3 ? 1 : 0 : b.spot.sit ? 1 : 0) - b.crouch) * k(10);              // 收腳：飛行時、孵巢時
  }
  flying(b, dt) {
    const f = b.path, L = f.length, k = b.k, go = max(.12, b.s / L), cruise = k.speed * clamp(L / 9, .45, 1), v = cruise * min(1, .35 + b.s / 2.2) * min(1, .28 + (L - b.s) / 3.2); b.v += (v - b.v) * (1 - exp(-dt * 9)); b.s += max(1.2, b.v) * dt; b.left = L - b.s;
    if (b.s >= L) { this.land(b); return; }
    const { p, v: d } = f.along(b.s), h0 = b.h, flare = 1 - clamp((L - b.s) / 1.6); b.x = p[0]; b.y = p[1]; b.z = p[2]; const want = flare > .45 && b.spot.h !== undefined ? this.facing(b, b.spot) : hypot(d[0], d[1]) > .08 ? atan2(d[1], d[0]) : b.h, turn = wrap(want - h0); b.h = h0 + clamp(turn, -dt * 9, dt * 9);
    const climb = atan2(d[2], hypot(d[0], d[1])), level = -(b.m.axis - .10); b.pitch += (level + clamp(climb, -.9, 1.1) * .65 + flare * (b.m.axis + .35) - b.pitch) * (1 - exp(-dt * 14)); b.roll += (clamp(-turn / max(dt, .004) * .10, -.75, .75) - b.roll) * (1 - exp(-dt * 8));
    if (k.bound && go > .2 && b.left > 3) { b.bt -= dt; if (b.bt <= 0) { b.glide = !b.glide; b.bt = b.glide ? k.bound[1] : k.bound[0] * this.r(.7, 1.3); } } else b.glide = false;
    const soar = !k.bound && climb < -.12 && b.left > 2.5 && b.left < 14, rate = k.flap * (flare > .1 || b.s < 1.5 ? 1.25 : 1), amp = soar ? 0 : flare > .1 || b.s < 1.5 ? 1.15 : .85; b.phase = (b.phase + dt * rate * TAU) % TAU; b.amp = mix(b.amp ?? amp, amp, 1 - exp(-dt * 8)); b.flap = sin(b.phase) * b.amp + .16 + (1 - b.amp) * .12; b.tilt *= exp(-dt * 12); b.yawTo = 0; b.nodTo = -climb * .3;
  }

  // ---------- 停著的時候 ----------
  idle(b, dt) {
    const K = 1 - exp(-dt * 12); b.pitch += -b.pitch * K; b.roll += -b.roll * K; b.flap += (.2 - b.flap) * K; if (b.spot.h !== undefined && !b.act) b.h += wrap(this.facing(b, b.spot) - b.h) * (1 - exp(-dt * 7));
    if (this.dark && b.state === 'perch' && b.delay < 0) { b.yawTo = 2.3 * (b.phase > PI ? 1 : -1); b.nodTo = -.25; b.tilt += (-.10 - b.tilt) * K; return; }      // 睡覺：頭轉到背後
    if (b.act) { if (this.act(b, dt)) b.act = null; } else if ((b.wait -= dt) <= 0) this.choose(b);
    if (!b.act || b.act.type !== 'peck') { b.tilt += (0 - b.tilt) * K; if ((b.look -= dt) <= 0) { b.look = this.r(.25, b.sp === 'dove' ? 2.2 : 1.5); b.yawTo = this.r(-1.15, 1.15); b.nodTo = this.r(-.22, .16); } }
  }
  choose(b) {
    const q = this.random(), dove = b.sp === 'dove';
    if (b.state === 'ground') {
      if (q < .46) b.act = { type: 'peck', t: 0, n: 1 + floor(this.r(0, 3.4)), dur: dove ? .42 : .30 };
      else if (q < .92) {
        const p = b.spot, dx = b.x - p.x, dy = b.y - p.y, out = hypot(dx, dy) > .5; let a = out ? atan2(-dy, -dx) + this.r(-.5, .5) : b.h + this.r(-1.3, 1.3), L = dove ? this.r(.15, .5) : this.r(.10, .20); if (out) L = min(L, .3);
        for (const o of b.flock.members) if (o !== b && o.state === 'ground' && hypot(o.x - b.x - cos(a) * L, o.y - b.y - sin(a) * L) < b.m.length * .8) a += 1.8;
        if (hypot(dx + cos(a) * L, dy + sin(a) * L) > .9) b.act = { type: 'peck', t: 0, n: 1, dur: dove ? .42 : .30 };      // 閃開同伴時若會走出覓食範圍，就留在原地
        else b.act = { type: dove ? 'walk' : 'hop', t: 0, dur: dove ? L / .22 : .17, a, x: b.x, y: b.y, L, n: dove ? 1 : 1 + floor(this.r(0, 3)) };
      } b.wait = this.r(.15, dove ? 1.4 : .8);
    } else { if (q < .30 && b.spot.both) b.act = { type: 'turn', t: 0, dur: .22, h: b.h }; else if (q < .5) b.act = { type: 'bob', t: 0, dur: .5 }; b.wait = this.r(1.2, 5); }
  }
  /** 進行一個動作，做完回傳 true */
  act(b, dt) {
    const a = b.act; a.t += dt; const u = min(1, a.t / a.dur), K = 1 - exp(-dt * 22);
    if (a.type === 'peck') { const down = -(b.m.axis * .55 + (b.sp === 'dove' ? .62 : .50)), s = sin(u * PI) ** .7; b.tilt += (down * mix(.55, 1, s) - b.tilt) * K; b.nodTo = -.55 * s; b.yawTo = 0; if (u >= 1) { if (--a.n > 0) { a.t = 0; return false; } b.nodTo = 0; return true; } return false; }
    if (a.type === 'turn') { b.h = a.h + PI * ease(u); b.lift = sin(u * PI) * .03; if (u >= 1) { b.lift = 0; b.h = wrap(b.h); return true; } return false; }
    if (a.type === 'bob') { b.tilt = sin(u * TAU) * .14 * (1 - u); return u >= 1; }
    const turn = wrap(a.a - b.h); if (abs(turn) > .05 && a.type === 'walk') { b.h += clamp(turn, -dt * 5, dt * 5); a.t -= dt; return false; } b.h += turn * K;
    const p = this.step(b.spot, a.x + cos(a.a) * a.L * u - b.spot.x, a.y + sin(a.a) * a.L * u - b.spot.y); b.x = p.x; b.y = p.y; b.z = p.z; if (a.type === 'hop') b.lift = sin(u * PI) * .028; else { b.nodTo = sin(a.t * 17) * .22; b.yawTo = 0; }
    if (u >= 1) { b.lift = 0; b.nodTo = 0; if (--a.n > 0 && hypot(b.x - b.spot.x, b.y - b.spot.y) < .55) { a.t = 0; a.x = b.x; a.y = b.y; return false; } return true; } return false;
  }
}

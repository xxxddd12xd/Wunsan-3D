// 交通模擬：號控 + 車輛 + 刷新。不依賴 three.js，可在 Node 執行（見 tools/traffic-test.mjs）
import { JUNCTIONS, SignalController } from './signals.js';
import { ROUTES, SPAWNS, Path } from './network.js';
import { Vehicle } from './vehicle.js';
const STEP = 1 / 60;

export class TrafficSim {
  /** specs：vehicles.json 的 models */
  constructor(specs, { spawns = SPAWNS, random = Math.random } = {}) {
    this.specs = specs; this.random = random; this.junctions = Object.fromEntries(Object.entries(JUNCTIONS).map(([id, d]) => [id, new SignalController(id, d)])); this.paths = {}; this.vehicles = []; this.people = [];
    this.spawns = spawns.map(r => ({ ...r, live: 0, t: r.delay ?? 1 })); this.onSpawn = this.onRemove = () => {}; for (const j of Object.values(this.junctions)) j.update(0, 12);
  }
  path(route) { return this.paths[route] ??= new Path(ROUTES[route]); }
  signal(j, g) { return this.junctions[j].state[g]; }

  spawn(model, route, opt = {}) { const v = new Vehicle(model, this.specs[model], this.path(route), opt); v.route = route; this.vehicles.push(v); this.onSpawn(v); return v; }
  remove(v) { this.vehicles.splice(this.vehicles.indexOf(v), 1); if (v.rule) { v.rule.live--; this.rest(v.rule); } this.onRemove(v); }
  rest(r) { const [a, b] = r.gap; r.t = a + (b - a) * this.random(); }

  update(dt, hour = 12) { const n = Math.max(1, Math.ceil(dt / STEP - 1e-6)); for (let i = 0; i < n; i++) this.step(dt / n, hour); }
  step(dt, hour) {
    for (const j of Object.values(this.junctions)) j.update(dt, hour);
    for (const r of this.spawns) if (r.live < r.max && (r.t -= dt) <= 0) { const v = this.spawn(r.model, r.route, { v: 8 }); v.rule = r; r.live++; this.rest(r); }
    for (const v of this.vehicles) v.update(dt, this); for (const v of this.vehicles.filter(v => v.done)) this.remove(v);
  }

  /** 沿自己的路徑往前掃，回傳最近障礙的距離與它沿路徑方向的速度。其他車以一串圓近似，行人為單一圓 */
  ahead(me, range) {
    const obs = []; const near = (x, y, r) => Math.hypot(x - me.x, y - me.y) < range + r + 8;
    for (const o of this.vehicles) { if (o === me || !near(o.cx, o.cy, o.spec.length)) continue; const c = Math.cos(o.h), s = Math.sin(o.h), w = o.spec.width / 2; for (let q = o.spec.rear + w; q < o.spec.front - w * .2; q += w * 1.2) obs.push([o.cx + c * q, o.cy + s * q, w, o.v * c, o.v * s]); }
    for (const p of this.people) if (near(p.x, p.y, 1)) obs.push([p.x, p.y, .45, 0, 0]);
    if (!obs.length) return null; const s0 = me.s + me.nose, hw = me.spec.width / 2 + .25, p = {};
    for (let d = 0; d < range; d += .5) { me.path.at(s0 + d, p); if (s0 + d > me.path.length) return null; for (const [x, y, r, vx, vy] of obs) if ((x - p.x) ** 2 + (y - p.y) ** 2 < (hw + r) ** 2 && (x - p.x) * Math.cos(p.h) + (y - p.y) * Math.sin(p.h) > -r) return { gap: Math.max(0, d - .3), v: Math.max(0, vx * Math.cos(p.h) + vy * Math.sin(p.h)) }; }
    return null;
  }

  clear(me, [[x0, x1], [y0, y1]]) { return !this.vehicles.some(o => o !== me && [o.spec.front, 0, o.spec.rear].some(q => { const x = o.cx + Math.cos(o.h) * q, y = o.cy + Math.sin(o.h) * q; return x > x0 && x < x1 && y > y0 && y < y1; })); }

  /** 點 (x, y) 半徑 r 是否碰到任何車（供步行模式碰撞用） */
  hits(x, y, r) { return this.vehicles.some(o => { const dx = x - o.cx, dy = y - o.cy, c = Math.cos(o.h), s = Math.sin(o.h), a = dx * c + dy * s, b = dy * c - dx * s; return a > o.spec.rear - r && a < o.spec.front + r && Math.abs(b) < o.spec.width / 2 + r; }); }
}

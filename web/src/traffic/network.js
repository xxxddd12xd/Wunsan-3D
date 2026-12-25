// 路網資料：車道、停止線、站牌、行車路線。座標為 Blender 平面 (+X 西、+Y 南)，單位公尺；台灣靠右行駛
//
// 車道 lane：pts = [x, y, 轉角半徑?]，相鄰車道首尾相接。
//   limit 速限 (m/s)、blink 行經時的方向燈、line 該車道終點的停止線 { at: [路口, 燈組], x 或 y }、stop 站牌、yield 離站駛入前須淨空的範圍 [[x0, x1], [y0, y1]]
// 路線 route：車道 id 的序列。新增車流 = 新增 route，再到 SPAWNS 加一筆。

const KMH = 1 / 3.6;

export const LANES = {
  // 橘12：大埤路東行 → 右轉 → 長庚兩棟大樓之間南下 → 左轉公園路 → 靠站 → 東行離開
  dapi_e: { pts: [[235, -173], [20, -173]], limit: 42 * KMH, line: { at: ['dapi', 'EW'], x: 18.8 } },
  dapi_right: { pts: [[20, -173], [2.3, -173, 12], [2.3, -157]], limit: 25 * KMH, blink: 'R' },
  street_s: { pts: [[2.3, -157], [2.3, -36]], limit: 36 * KMH, line: { at: ['gate', 'S'], y: -42.55 } },
  gate_left: { pts: [[2.3, -36], [2.3, -12.5, 15], [-14, -12.5]], limit: 25 * KMH, blink: 'L' },
  bus_bay: { pts: [[-14, -12.5], [-27, -12.5]], limit: 20 * KMH, blink: 'R', stop: { name: '文山高中', x: -25.85, dwell: 11 } },
  bay_merge: { pts: [[-27, -12.5], [-32, -12.5, 30], [-47, -16.6, 30], [-52, -16.6]], limit: 30 * KMH, blink: 'L', yield: [[-50, 14], [-18.4, -14.9]] },
  park_e_out: { pts: [[-52, -16.6], [-285, -16.6]], limit: 45 * KMH },
  // 公園路直行，供日後一般車流使用
  park_e: { pts: [[240, -16.6], [20.5, -16.6]], limit: 45 * KMH, line: { at: ['gate', 'EW'], x: 19.5 } },
  park_e_thru: { pts: [[20.5, -16.6], [-52, -16.6]], limit: 45 * KMH },
  park_w: { pts: [[-285, -20.5], [-20.5, -20.5]], limit: 45 * KMH, line: { at: ['gate', 'EW'], x: -19.5 } },
  park_w_thru: { pts: [[-20.5, -20.5], [240, -20.5]], limit: 45 * KMH },
};

export const ROUTES = {
  bus12: ['dapi_e', 'dapi_right', 'street_s', 'gate_left', 'bus_bay', 'bay_merge', 'park_e_out'],
  park_east: ['park_e', 'park_e_thru', 'park_e_out'],
  park_west: ['park_w', 'park_w_thru'],
};

// 刷新規則：max 同時存在數量、gap 前一輛出現或離開後隔多久再出現 (秒)
export const SPAWNS = [{ route: 'bus12', model: 'bus', max: 1, gap: [12, 20] }];

/** 把一串車道接成一條可用弧長取樣的路徑：直線加圓弧 */
export class Path {
  constructor(ids) {
    this.lanes = []; this.x = []; this.y = []; this.s = []; let s = 0;
    const add = (x, y) => { const n = this.x.length; if (n) { const d = Math.hypot(x - this.x[n - 1], y - this.y[n - 1]); if (d < 1e-6) return; s += d; } this.x.push(x); this.y.push(y); this.s.push(s); };
    for (const id of ids) {
      const L = LANES[id], P = L.pts, s0 = s; add(P[0][0], P[0][1]);
      for (let i = 1; i < P.length; i++) {
        const [x, y, r] = P[i]; if (!r) { add(x, y); continue; }
        const [ax, ay] = P[i - 1], [bx, by] = P[i + 1], la = Math.hypot(ax - x, ay - y), lb = Math.hypot(bx - x, by - y), ux = (ax - x) / la, uy = (ay - y) / la, vx = (bx - x) / lb, vy = (by - y) / lb;
        const half = Math.acos(Math.max(-1, Math.min(1, ux * vx + uy * vy))) / 2, t = r / Math.tan(half), k = r / Math.sin(half), mx = ux + vx, my = uy + vy, ml = Math.hypot(mx, my), cx = x + mx / ml * k, cy = y + my / ml * k;
        if (t > la + 1e-6 || t > lb + 1e-6) throw Error(`車道 ${id} 的轉角半徑 ${r} 太大`);
        const a0 = Math.atan2(y + uy * t - cy, x + ux * t - cx); let da = Math.atan2(y + vy * t - cy, x + vx * t - cx) - a0; da = Math.atan2(Math.sin(da), Math.cos(da)); const n = Math.max(2, Math.ceil(Math.abs(da) * r / .4));
        for (let j = 0; j <= n; j++) add(cx + r * Math.cos(a0 + da * j / n), cy + r * Math.sin(a0 + da * j / n));
        const s1 = s; (this.curves ??= []).push({ s0: s1 - Math.abs(da) * r, s1, r });
      }
      this.lanes.push({ id, ...L, s0, s1: s });
    }
    this.curves ??= []; this.length = s;
    // 停止線與站牌換算成弧長（線與車道方向垂直，直接投影）
    const on = (L, p) => { const a = this.at(L.s0), dx = Math.cos(a.h), dy = Math.sin(a.h); return L.s0 + ((p.x ?? a.x) - a.x) * dx + ((p.y ?? a.y) - a.y) * dy; };
    this.lines = this.lanes.filter(L => L.line).map(L => ({ junction: L.line.at[0], group: L.line.at[1], s: on({ s0: L.s1 }, L.line) }));
    this.stops = this.lanes.filter(L => L.stop).map(L => ({ ...L.stop, s: on(L, L.stop) }));
  }
  at(s, o = {}) {
    s = Math.max(0, Math.min(this.length, s)); let a = 0, b = this.s.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (this.s[m] <= s) a = m; else b = m; }
    const k = (s - this.s[a]) / (this.s[b] - this.s[a]), dx = this.x[b] - this.x[a], dy = this.y[b] - this.y[a]; o.x = this.x[a] + dx * k; o.y = this.y[a] + dy * k; o.h = Math.atan2(dy, dx); return o;
  }
  lane(s) { return this.lanes.find(L => s < L.s1) ?? this.lanes.at(-1); }
}

// 布料模擬：質點＋距離約束 (XPBD)，受重力與風壓。不依賴 three.js，座標同 Blender（z 向上，公尺）。
// 布的位置、固定方式由 blender/lib_street.py 的 cloth() 寫進 scene.json 的 cloths；風和 materials.js 的 wind() 用同一個陣風公式，旗子才會和樹一起動
import { gust } from '../audio/soundscape.js';
const { sin, cos, min, max, hypot, abs, sqrt, ceil } = Math;
const STEP = 1 / 240, G = 9.81, RHO = .22, NEAR = 55;                  // RHO：每平方公尺公斤數；NEAR：超過這個距離就停在原地不算
const WX = .876, WY = -.482;                                            // 風向：與植物擺動的方向 (three 的 1, 0, .55) 相同

export class Cloth {
  /** def：{ o 左上角, r 向右, d 向下 (單位向量), w, h, nx, ny, pin: 'top'|'sides', wind 風力倍率, slack 布比固定點之間多出的比例, hem 下緣桿重 kg, tie: [兩端綁點, 繩長], pole: [x, y, 半徑], back: 背後有牆，只能往前 (公尺) } */
  constructor(def) {
    Object.assign(this, { wind: 1, slack: 0, hem: 0 }, def); const { o, r, d, w, h, nx, ny } = this, W = nx + 1, n = this.n = W * (ny + 1);
    this.face = [r[2] * d[1] - r[1] * d[2], r[0] * d[2] - r[2] * d[0], r[1] * d[0] - r[0] * d[1]];                                      // 正面朝向 = d × r
    this.p = new Float64Array(n * 3); this.q = new Float64Array(n * 3); this.v = new Float64Array(n * 3); this.normal = new Float64Array(n * 3); this.push = new Float64Array(n * 3); this.im = new Float64Array(n); this.at = o.map((c, k) => c + r[k] * w / 2 + d[k] * h / 2);
    const cell = w * h / n * RHO, belly = i => this.slack ? sin(i / nx * Math.PI) * .01 : 0;                                               // 稍微鼓起，鬆弛的布才有方向可以鼓
    for (let j = 0, i3 = 0; j <= ny; j++) for (let i = 0; i <= nx; i++, i3 += 3) {
      for (let k = 0; k < 3; k++) this.p[i3 + k] = o[k] + r[k] * w * i / nx + d[k] * h * j / ny + this.face[k] * belly(i);
      const held = this.pin === 'top' ? j === 0 : (i === 0 || i === nx) && j % 4 === 0; this.im[i3 / 3] = held ? 0 : 1 / (cell + (j === ny ? this.hem / W : 0));
    }
    const C = this.links = [], id = (i, j) => j * W + i, dx = w / nx * (1 + this.slack), dy = h / ny, link = (a, b, l, soft) => (this.im[a] || this.im[b]) && C.push([a, b, l, soft]);
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      if (i < nx) link(id(i, j), id(i + 1, j), dx, 0); if (j < ny) link(id(i, j), id(i, j + 1), dy, 0);
      if (i < nx && j < ny) { link(id(i, j), id(i + 1, j + 1), hypot(dx, dy), 2e-4); link(id(i + 1, j), id(i, j + 1), hypot(dx, dy), 2e-4); }      // 斜向：布可以稍微歪斜
      if (i < nx - 1) link(id(i, j), id(i + 2, j), dx * 2, 3e-2); if (j < ny - 1) link(id(i, j), id(i, j + 2), dy * 2, 3e-2);                       // 抗彎：軟，才會起皺
    }
    if (this.hem) for (let i = 1; i <= nx; i++) for (const e of [0, nx]) if (abs(i - e) > 1) link(id(e, ny), id(i, ny), dx * abs(i - e), 0);          // 下緣穿桿，保持筆直
    C.sort((a, b) => (b[3] > 0) - (a[3] > 0)); this.stiff = C.findIndex(c => !c[3]);                                                          // 軟的排前面：每步只解一次，硬的才重複解
    this.la = Int32Array.from(C, c => c[0] * 3); this.lb = Int32Array.from(C, c => c[1] * 3); this.wa = Float64Array.from(C, c => this.im[c[0]]); this.wb = Float64Array.from(C, c => this.im[c[1]]); this.len = Float64Array.from(C, c => c[2]); this.soft = Float64Array.from(C, c => c[3]);
    this.normals();
  }
  normals() {
    const { nx, ny, p, normal: N } = this, W = nx + 1; let k = 0;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++, k += 3) {
      const l = (j * W + max(0, i - 1)) * 3, r = (j * W + min(nx, i + 1)) * 3, u = (max(0, j - 1) * W + i) * 3, d = (min(ny, j + 1) * W + i) * 3;
      const ax = p[d] - p[u], ay = p[d + 1] - p[u + 1], az = p[d + 2] - p[u + 2], bx = p[r] - p[l], by = p[r + 1] - p[l + 1], bz = p[r + 2] - p[l + 2];
      const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, s = 1 / (sqrt(x * x + y * y + z * z) || 1); N[k] = x * s; N[k + 1] = y * s; N[k + 2] = z * s;
    }
  }
  /** 各質點的風速：整面一致的陣風，加上順風而下的小亂流（布面波紋的來源） */
  blow(t, k) {
    const [x, y] = this.at, g = gust(t, x, -y), s = max(.25, 1.1 + g * 2.7) * this.wind * k, a = .30 * sin(t * .9 + x) + .16 * sin(t * 2.3 + y), c = cos(a), e = sin(a), ux = WX * c - WY * e, uy = WX * e + WY * c, { p, push } = this;
    for (let i = 0; i < p.length; i += 3) { const d = p[i] * WX + p[i + 1] * WY, z = p[i + 2], f = s * (1 + .32 * sin(t * 6.1 - d * 7 + z * 2.3) + .22 * sin(t * 9.7 - d * 11 - z * 5.1)), side = s * .45 * sin(t * 4.6 - d * 5 + z * 3.4); push[i] = ux * f - uy * side; push[i + 1] = uy * f + ux * side; push[i + 2] = s * .18 * sin(t * 3.7 + z * 4); }
  }
  step(h) {
    const { p, q, v, im: w, normal: N, push, n, nx, ny } = this, drag = .6 * this.w * this.h / n * h; this.normals();
    for (let i = 0, k = 0; i < n; i++, k += 3) {
      q[k] = p[k]; q[k + 1] = p[k + 1]; q[k + 2] = p[k + 2]; if (!w[i]) continue;
      const vn = (push[k] - v[k]) * N[k] + (push[k + 1] - v[k + 1]) * N[k + 1] + (push[k + 2] - v[k + 2]) * N[k + 2], f = vn * min(drag * abs(vn) * w[i], .5), damp = 1 - .5 * h;
      v[k] = v[k] * damp + N[k] * f; v[k + 1] = v[k + 1] * damp + N[k + 1] * f; v[k + 2] = v[k + 2] * damp + N[k + 2] * f - G * h; p[k] += v[k] * h; p[k + 1] += v[k + 1] * h; p[k + 2] += v[k + 2] * h;
    }
    const { la, lb, wa, wb, len, soft } = this, m = la.length, ih2 = 1 / (h * h);
    for (let it = 0, its = this.pin === 'sides' ? 5 : 3; it < its; it++) {                                                               // 多解幾次並來回交替，綁點與桿子附近才不會拉長
      const from = it ? this.stiff : 0, by = it & 1 ? -1 : 1;
      for (let c = by > 0 ? from : m - 1; c >= from && c < m; c += by) {
        const A = la[c], B = lb[c], u = wa[c], o = wb[c], x = p[B] - p[A], y = p[B + 1] - p[A + 1], z = p[B + 2] - p[A + 2], d = sqrt(x * x + y * y + z * z), s = (d - len[c]) / (d * (u + o + soft[c] * ih2)), i = u * s, j = o * s;
        p[A] += x * i; p[A + 1] += y * i; p[A + 2] += z * i; p[B] -= x * j; p[B + 1] -= y * j; p[B + 2] -= z * j;
      }
      if (this.tie) for (const [e, c] of [[0, 0], [nx, 1]]) this.leash(ny * (nx + 1) + e, this.tie[c], 0, this.tie[2]);
    }
    if (this.tie) for (let i = nx + 1; i < n - nx - 1; i++) this.leash(i, p, (n - nx - 1 + i % (nx + 1)) * 3, this.h * (ny - ((i / (nx + 1)) | 0)) / ny * 1.004);      // 下緣被綁住時，往下也不能拉長
    if (this.pin === 'top') for (let i = nx + 1; i < n; i++) this.leash(i, p, (i % (nx + 1)) * 3, this.h * ((i / (nx + 1)) | 0) / ny * 1.004);      // 布不會被拉長：每點離固定點不超過布長
    if (this.pole) { const [x, y, r] = this.pole; for (let k = 0; k < p.length; k += 3) { const dx = p[k] - x, dy = p[k + 1] - y, d = hypot(dx, dy); if (d < r && d > 0) { p[k] = x + dx / d * r; p[k + 1] = y + dy / d * r; } } }
    if (this.back !== undefined) { const { o, face: f, back } = this; for (let k = 0; k < p.length; k += 3) { const s = (p[k] - o[0]) * f[0] + (p[k + 1] - o[1]) * f[1] + (p[k + 2] - o[2]) * f[2] + back; if (s < 0) { p[k] -= f[0] * s; p[k + 1] -= f[1] * s; p[k + 2] -= f[2] * s; } } }
    for (let i = 0, k = 0; i < n; i++, k += 3) if (w[i]) { v[k] = (p[k] - q[k]) / h; v[k + 1] = (p[k + 1] - q[k + 1]) / h; v[k + 2] = (p[k + 2] - q[k + 2]) / h; } else { p[k] = q[k]; p[k + 1] = q[k + 1]; p[k + 2] = q[k + 2]; }
  }
  leash(i, P, a, l) { const p = this.p, k = i * 3, x = p[k] - P[a], y = p[k + 1] - P[a + 1], z = p[k + 2] - P[a + 2], d = sqrt(x * x + y * y + z * z); if (d > l) { const s = l / d; p[k] = P[a] + x * s; p[k + 1] = P[a + 1] + y * s; p[k + 2] = P[a + 2] + z * s; } }
  run(dt, t, wind) { const n = min(24, ceil(dt / STEP - 1e-6)); this.blow(t, wind); for (let i = 0; i < n; i++) this.step(dt / n); }
}

export class ClothSim {
  constructor(defs) { this.cloths = defs.map(d => new Cloth(d)); }
  /** eye：相機 (x, y, z) 與視線 (fx, fy, fz)。遠處與鏡頭後方的布不計算；moved 供顯示端判斷要不要重傳 */
  update(dt, t, eye, wind = 1) {
    for (const c of this.cloths) {
      const x = c.at[0] - eye.x, y = c.at[1] - eye.y, z = c.at[2] - eye.z; c.moved = dt > 0 && hypot(x, y, z) < (c.back === undefined ? NEAR : NEAR / 2) && x * eye.fx + y * eye.fy + z * eye.fz > -2; if (!c.moved) continue;
      if (!c.warm) { c.warm = true; for (let i = 30; i > 0; i--) c.run(1 / 30, t - i / 30, wind); }                                          // 第一次看到時已經在飄
      c.run(dt, t, wind);
    }
  }
}

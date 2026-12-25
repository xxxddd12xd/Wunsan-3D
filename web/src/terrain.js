// 地形高度場。資料由 blender/2_build_scene.py 輸出 (models/terrain.json)，網格與內插方式和 blender/lib_terrain.py 完全相同，
// 所以車輪、腳步、物件都會剛好落在畫面中的地面上。座標為 Blender 平面 (+X 西、+Y 南)，高度以校門口路心為 0
let D = { xs: [-1, 1], ys: [-1, 1], z: [[0, 0], [0, 0]], gate: 0, base: 0 };
export const terrain = { set(d) { D = d; }, get gate() { return D.gate; }, get base() { return D.base; } };
const cell = (L, v) => { let a = 0, b = L.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (L[m] <= v) a = m; else b = m; } return a; };

/** 地面高度（不含人行道等鋪面厚度） */
export function H(x, y) {
  const { xs, ys, z } = D; x = Math.min(xs.at(-1), Math.max(xs[0], x)); y = Math.min(ys.at(-1), Math.max(ys[0], y));
  const i = cell(xs, x), j = cell(ys, y), u = (x - xs[i]) / (xs[i + 1] - xs[i]), v = (y - ys[j]) / (ys[j + 1] - ys[j]), a = z[j][i], b = z[j][i + 1], c = z[j + 1][i], d = z[j + 1][i + 1];
  return v <= u ? a + u * (b - a) + v * (d - b) : a + v * (c - a) + u * (d - c);
}

/** 四輪車輛停在地面上的姿態：原點高度、俯仰（車頭向上為正）、側傾（左側向上為正），以及每輪與該平面的高差 */
export function rest(x, y, h, wheels) {
  const C = Math.cos(h), S = Math.sin(h), z = wheels.map(([a, b]) => H(x + C * a - S * b, y + S * a + C * b)), n = wheels.length, mean = f => wheels.reduce((s, w, i) => s + f(w, z[i]), 0) / n;
  const mx = mean(w => w[0]), my = mean(w => w[1]), mz = mean((w, q) => q), px = mean((w, q) => (w[0] - mx) * (q - mz)) / mean(w => (w[0] - mx) ** 2), py = mean((w, q) => (w[1] - my) * (q - mz)) / mean(w => (w[1] - my) ** 2), z0 = mz - px * mx - py * my;
  return { z: z0, pitch: Math.atan(px), roll: Math.atan(py), wheel: wheels.map(([a, b], i) => z[i] - z0 - px * a - py * b) };
}

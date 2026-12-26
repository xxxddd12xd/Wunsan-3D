// 活動範圍：場景以學校為主，超出範圍的長庚、正修、大埤路只有外觀模型。座標為 Blender 平面 (+X 西、+Y 南)，單位公尺
// 要開放新區域：先把該處模型做到能近看，再加一塊 ZONES，並視需要放寬 VIEW
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

/** 可步行的範圍 [x0, x1, y0, y1]，彼此相接；聯集以外不能進入 */
export const ZONES = [
  [-56, 64, -39.2, -2.9],                                             // 校門前公園路、兩側人行道、停車場岔路
  [-18, 9.6, -44, -39.2],                                           // 長庚院區道路路口：行穿線、兩側轉角人行道、矮牆缺口內的樹林
  [-78, 108, -3.1, 122],                                              // 校園
  [-61.6, 9.9, 121, 224.6], [-52, 6, 224.6, 230], [-41.4, 1.5, 230, 240],     // 田徑場
  [9.9, 13.4, 224.6, 227.3], [2.6, 11, 226.6, 232], [-3, 9.2, 232, 238], [-8, 5.6, 238, 243], [-30, -.5, 243.4, 247.2],    // 小門外的巷道（小門關著，由自由模式飛過去）
  [4, 22.6, 121.5, 224.6], [20, 41.5, 143.8, 183.6],                    // 圖書資訊大樓前到高年級大樓的柏油路、圓塔樓前廣場與門廊
  [-80, -56, -39.2, -10.4], [-66, -56, -10.5, -3.3],                  // 公園路往東：宿舍、YouBike 站，到學校後門為止
];
export const inside = (x, y) => ZONES.some(([a, b, c, d]) => x >= a && x <= b && y >= c && y <= d);

/** 高於地面、走得上去的地坪（scene.json 的 floors）：[x0, x1, y0, y1, 起點高, 終點高, 坡向 0=沿x 1=沿y, 上層]。上層為 1 的地坪（圖書資訊大樓的樓梯與二樓）只有腳的高度 foot 差不到一階時才算，在樓下走不會被抬上去 */
export const FLOORS = [];
export function floorZ(x, y, foot = -1e3) { let z = -1e3; for (const [a, b, c, d, p, q, ax, up] of FLOORS) if (x >= a && x <= b && y >= c && y <= d) { const h = p + (q - p) * (ax ? (y - c) / (d - c) : (x - a) / (b - a)); if (!up || h < foot + .45) z = Math.max(z, h); } return z; }
/** 障礙物 [x0, x1, y0, y1, 下緣高, 上緣高] 在腳的高度 foot 是否有作用；沒寫高度的一律有 */
export const active = (s, foot) => s.length < 6 || foot > s[4] - .1 && foot < s[5];
/** 學生活動中心外框：牆面另由 scene.json 的 solids 擋人，這裡供聲音遮蔽使用 */
export const GYM = [-71.5, -21.5, 27, 58];

// 障礙物 [x0,x1,y0,y1,(下緣高,上緣高)]（Blender 平面座標）
export const SOLID = [[4.35, 6.95, 0, 2.6], [-11.2, -4.8, -.4, 4.8], [-4.8, -4.4, -.5, 0], [9.95, 10.37, .4, 2.3], [13.37, 13.79, .4, 2.3], [-17.96, -17.54, 1.7, 3.5], [-14.54, -14.12, 1.7, 3.5], [-11.12, -10.7, 1.7, 3.5],
  [14.2, 23.6, -3.4, 2.7], [23.5, 200, -3.4, -2.9], [-28, -18.5, -2.7, 4.0], [-47.4, -23.4, 4.5, 15.2], [-44, -23.6, -31, -30.4], [-214, -118, -31, -30.4]];      // 街道物件 (scene.json 的 solids) 與停放車輛在載入時加入

/** 走到邊界時的提示；不在邊界附近則回傳 null */
export function edgeName(x, y) {
  if (y > 222) return x > 9 && y > 226 || y > 240 ? '校外巷道，前方未開放' : '操場後方小門平時上鎖';
  if (y > -2.9) return '校園邊界，前方未開放';
  if (y < -38) return '長庚醫院院區未開放';
  return x > 0 ? '公園路往正修科技大學方向未開放' : x < -70 ? '學校後門以東未開放' : '前方未開放';
}

/** 自由模式：可飛越整個場景，只擋住地面與模型外圍；碰到外圍時回傳 true */
export const FLY = [-290, 240, -240, 330], FLY_TOP = 200;
export function clampFly(cam, ground = () => 0) {
  const { x, z } = cam; cam.x = clamp(x, FLY[0], FLY[1]); cam.z = clamp(z, -FLY[3], -FLY[2]);
  const g = ground(cam.x, -cam.z); cam.y = clamp(cam.y, g + .4, FLY_TOP); return cam.x !== x || cam.z !== z;
}

/** 環繞鏡頭：注視點留在 VIEW 內；鏡頭貼地時不能離開太遠，越高可退得越遠（鳥瞰、空拍）。ground：該處地面高度 */
export const VIEW = [-80, 205, -112, 262], CEILING = 170;
export function clampOrbit(cam, target, ground = () => 0) {
  target.x = clamp(target.x, VIEW[0], VIEW[1]); target.z = clamp(target.z, -VIEW[3], -VIEW[2]); const g = ground(target.x, -target.z); target.y = clamp(target.y, g, g + 24);
  cam.y = Math.min(cam.y, CEILING); const m = Math.max(0, cam.y - ground(cam.x, -cam.z) - 8) * .8;
  cam.x = clamp(cam.x, VIEW[0] - m, VIEW[1] + m); cam.z = clamp(cam.z, -VIEW[3] - m, 186 + m);
  cam.y = Math.max(cam.y, ground(cam.x, -cam.z) + .4);
}

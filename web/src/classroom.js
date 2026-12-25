// 國中部教室室內：採光與玻璃。教室的排列來自 scene.json 的 classrooms（blender/lib_class.py 的 place_block），窗的位置同 lib_class.py 的 WS、WN
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, cameraPosition, dot, float, int, max, mix, normalWorld, positionWorld, smoothstep, uniform, uniformArray, vec3, vec4, renderGroup } from 'three/tsl';

const MAX = 8, g = v => uniform(v).setGroup(renderGroup), list = () => Array.from({ length: MAX }, () => new THREE.Vector4(0, -99, 0, 0)), at = list(), dim = list();
const uAt = uniformArray(at, 'vec4').setGroup(renderGroup), uDim = uniformArray(dim, 'vec4').setGroup(renderGroup), count = uniform(0, 'int').setGroup(renderGroup), lo = g(new THREE.Vector3(1, 1, 1)), hi = g(new THREE.Vector3()), size = g(new THREE.Vector3(8.09, 3.34, 8.5)), FH = g(3.5);
/** 各間教室的範圍（Blender 座標），與目前看得到的部分：1 = 室內，2 = 桌椅 */
const rooms = []; export let roomsSeen = new Uint8Array(0);
/** 讀入 scene.json 的 classrooms：{ size: [長, 進深, 高], floor: 樓層高, blocks: [[x, y, 地坪高, 間數, 層數, 長, 進深], ...] }，Blender 座標。一個 block 是等距排列的一排教室，照明因此只要算格子，不必逐間比對 */
export function initClassrooms(c) {
  if (!c?.blocks?.length) return; if (c.blocks.length > MAX) throw Error('教室排數超過上限'); size.value.set(c.size[0], c.size[2], c.size[1]); FH.value = c.floor; const b = new THREE.Box3();
  c.blocks.forEach(([x, y, z, n, nf, L, W], i) => {
    at[i].set(x, z, -y, n); dim[i].set(L, W, nf, 0); b.expandByPoint(new THREE.Vector3(x, z, -y)); b.expandByPoint(new THREE.Vector3(x + n * L, z + nf * c.floor, -y - W));
    for (let f = 0; f < nf; f++) for (let k = 0; k < n; k++) rooms.push({ x0: x + k * L, x1: x + (k + 1) * L, y0: y, y1: y + W, z: z + f * c.floor, f });
  });
  count.value = c.blocks.length; lo.value.copy(b.min).subScalar(.1); hi.value.copy(b.max).addScalar(.1); roomsSeen = new Uint8Array(rooms.length).fill(3);      // 地板與天花貼在外框邊界上，留一點餘裕才算在室內
}
/** three 座標所在的教室編號，不在教室裡則為 -1 */
export const roomAt = (x, h, z) => rooms.findIndex(r => x > r.x0 - .1 && x < r.x1 - .1 && -z > r.y0 - .1 && -z < r.y1 - .1 && h > r.z - .1 && h < r.z + 3.4);
/** 從 eye（three 座標）看得到哪幾間教室的裡面。室內只有南北兩面有開口，所以只有站在該側牆外、視線又不被樓板或欄板擋住時才需要畫；判斷一律從寬 */
export function lookIntoRooms({ x, y: h, z }) {
  const y = -z;
  rooms.forEach((r, i) => {
    const dz = h - r.z, dx = Math.max(r.x0 - x, x - r.x1, 0), north = r.y0 - y, d = Math.max(north, y - r.y1); let see = 0;
    if (d <= 0) see = dx === 0 && dz > -.2 && dz < 3.5 ? 3 : 0;                                   // 在校舍裡：只看得到自己這一間
    else if (dx < 12 * d + 1) {
      if (north > 0) see = d < 2.4 ? dz > -.3 && dz < 3.5 : dz - .9 < .85 * d && (r.f === 0 || dz > 2.6 - .75 * d);         // 走廊側：上有樓板與瓦簷，二樓以上還有欄板
      else see = true;
      see = see ? r.f === 0 && north > 0 || dz > .85 ? 3 : 1 : 0;                                  // 眼睛低於窗台時看不到桌椅；一樓走廊側有開著的門
    }
    roomsSeen[i] = see;
  });
}
/** 教室內的局部座標（x 往黑板、y 離地、z 離走廊牆；換算成標準大小的教室），w = 1 表示在室內。先用整體外框擋掉場景其餘的像素 */
const local = Fn(() => {
  const p = positionWorld, r = vec4(0).toVar();
  If(p.greaterThan(lo).all().and(p.lessThan(hi).all()), () => { Loop(count, ({ i }) => {
    const a = uAt.element(int(i)), d = uDim.element(int(i)), u = p.x.sub(a.x).div(d.x).toVar(), v = p.y.sub(a.y).add(.05).div(FH).toVar(), w = a.z.sub(p.z).div(d.y).toVar();
    If(u.greaterThan(0).and(u.lessThan(a.w)).and(v.greaterThan(0)).and(v.lessThan(d.z)).and(w.greaterThan(0)).and(w.lessThan(1)), () => {
      const q = vec3(u.fract().mul(size.x), v.fract().mul(FH).sub(.05), w.mul(size.z)).toVar();
      If(q.x.greaterThan(.1).and(q.x.lessThan(size.x.sub(.1))).and(q.y.lessThan(size.y.add(.02))).and(q.z.greaterThan(.17)).and(q.z.lessThan(size.z.sub(.17))), () => { r.assign(vec4(q, 1)); });
    });
  }); });
  return r;
});
export const insideClass = () => local().w.greaterThan(.5);
/** 室內照度：南面兩扇窗（前半被綠窗簾遮住）、走廊側兩扇窗與開著的前門，加上牆面反彈；夜間開日光燈 */
export const classLight = Fn(([n0, night]) => {
  const q = local().toVar(), sum = vec3(0).toVar();
  If(q.w.greaterThan(.5), () => {
    const p = q.xyz, n = vec3(n0.x, n0.y, n0.z.negate()), day = night.oneMinus(), L = size.x, W = size.z;
    // 窗：由窗中心照過來，離窗越斜越弱
    const win = (x, y, z, s, k, c) => { const v = vec3(x, y, z).sub(p).toVar(), d = v.length().max(.35).toVar(), u = v.div(d), face = u.z.mul(s).max(0).mul(.75).add(.25); return c.mul(dot(n, u).mul(.70).add(.30).max(0).mul(face).mul(k).div(d.mul(d).mul(.16).add(1))); };
    const sky = vec3(.92, .98, 1.04), green = vec3(.30, .92, .62);
    sum.addAssign(win(L.mul(.25), 1.85, W.sub(.1), 1, 1.75, sky)); sum.addAssign(win(L.mul(.75), 2.45, W.sub(.1), 1, .46, sky)); sum.addAssign(win(L.mul(.75), 1.5, W.sub(.2), 1, .40, green));
    sum.addAssign(win(L.mul(.33), 1.8, float(.1), -1, .72, sky)); sum.addAssign(win(L.mul(.70), 1.7, float(.1), -1, .82, sky));
    const up = n.y.mul(.5).add(.5), corner = smoothstep(0, .55, q.x.sub(.1).min(L.sub(q.x).sub(.1))).mul(.22).add(.78).mul(smoothstep(0, .5, q.z.sub(.17).min(W.sub(q.z).sub(.17))).mul(.18).add(.82)).mul(smoothstep(0, .45, q.y).mul(.22).add(.78));      // 牆角、踢腳較暗
    sum.addAssign(vec3(.98, 1, .95).mul(mix(.30, .24, up))); sum.mulAssign(corner.mul(day).mul(1.55));
    const lamp = mix(.30, 1, up).mul(smoothstep(3.34, 2.6, q.y).mul(.35).add(.65)); sum.addAssign(vec3(.94, 1, .97).mul(lamp).mul(corner).mul(night).mul(.62));
  });
  return sum;
});
/** 薄玻璃：反射比例依 Fresnel（兩個表面），其餘直接透過。用金屬度 1 的白色材質乘上反射比例，等於把環境反射疊在後方景物上，不需要複製畫面做折射 */
export function glassMaterial(ao) {
  const m = new THREE.MeshStandardNodeMaterial({ transparent: true, depthWrite: false, roughness: .04, metalness: 1, side: THREE.DoubleSide }), v = cameraPosition.sub(positionWorld).normalize(), c = max(dot(v, normalWorld).abs(), .02), f = c.oneMinus().pow(5).mul(.86).add(.08);
  m.name = 'glass_clear'; m.aoNode = ao; return { m, color: vec3(.94, 1, .985), alpha: f };
}

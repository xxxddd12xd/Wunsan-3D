// 把 BirdSim 的狀態畫出來：每種鳥一個 LodSet（一次繪製），動作在著色器裡完成（materials.js 的 makeBird）
import * as THREE from 'three/webgpu';
import { LodSet, sets } from '../lod.js';
import { gust } from '../audio/soundscape.js';
const m = new THREE.Matrix4(), t = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), one = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3(), s = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0), sstep = THREE.MathUtils.smoothstep;
/** 樹枝隨風擺動的位移，與 materials.js 的 wind() 相同 */
const sway = (time, x, y, z) => { const h = sstep(y, .2, 14); return h * h * .16 * gust(time, x, z); };

export class BirdView {
  /** 必須在 LodSet.build() 之前建立 */
  constructor(sim) {
    this.sim = sim; const ao = new THREE.Group(); ao.add(new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ name: 'bird_ao' }))); this.ao = new LodSet('BirdAO'); this.ao.addLod(0, ao);
    this.items = sim.birds.map(b => ({ b, it: sets.get('Bird_' + b.sp).alloc(true, [0, 0, 0]), ao: this.ao.alloc(true, [0, 0, 0]) }));
    for (const [sp, x, y, z, h, k] of sim.data.nests) sets.get('Nest_' + sp).add(new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), h), new THREE.Vector3(k, k, k))).seed = k === .9 || sp === 'bulbul' ? .75 : .25;      // seed > .5：架在樹上，跟著樹擺動
  }
  /** sun：指向太陽的單位向量；light：陽光強弱 0~1 */
  update(time, sun, light) {
    for (const { b, it, ao } of this.items) {
      const { hip, center, length: L } = b.m, f = b.fly, px = hip[0] + (center[0] - hip[0]) * f, py = hip[2] + (center[2] - hip[2]) * f, k = b.scale; let x = b.x, y = b.z + (b.lift ?? 0) - (1 - f) * b.crouch * hip[2] * .72, z = -b.y;
      if (b.spot && (b.spot.kind === 'tree' || b.spot.tree) && b.state !== 'fly') { const w = sway(time, x, y, z); x += w; z += w * .55; }
      m.makeTranslation(x, y, z).multiply(t.makeRotationY(b.h)).multiply(t.makeTranslation(px * k, py * k, 0)).multiply(t.makeRotationFromEuler(e.set(b.roll, 0, b.pitch, 'ZXY'))).scale(s.set(k, k, k)).multiply(t.makeTranslation(-px, -py, 0));
      if (b.jump) { it.fresh = ao.fresh = true; b.jump = false; }
      it.tint[0] = b.prevFlap ?? b.flap; it.tint[1] = b.tilt; it.tint[2] = b.crouch; it.state[0] = b.spread; it.state[1] = b.flap; it.state[2] = b.yaw; it.state[3] = b.nod; const set = sets.get('Bird_' + b.sp); set.place(it, m);
      // 腳下的影子：貼在立足面上，朝背光方向拉長
      const on = b.spot && (b.spot.kind === 'ground' || b.spot.kind === 'top') && b.state !== 'fly'; if (!on) { if (!ao.off) this.ao.free(ao); continue; } if (ao.off) { ao.off = false; ao.fresh = true; ao.lod = -1; ao.seen = false; }
      const reach = Math.min(1.6, light * Math.hypot(sun.x, sun.z) / Math.max(.2, sun.y)) * center[2], a = Math.atan2(sun.z, -sun.x), len = L * .62 + reach; v.set(b.x + Math.cos(a) * reach * .5, b.z + .004, -b.y - Math.sin(a) * reach * .5); q.setFromAxisAngle(s.set(0, 1, 0), a);
      if (b.spot.gx !== undefined) { const p = b.spot; v.y = p.z + p.gx * (v.x - p.x) + p.gy * (-v.z - p.y) + .004; q.premultiply(new THREE.Quaternion().setFromUnitVectors(s.set(0, 1, 0), X.set(-p.gx, 1, p.gy).normalize())); }
      ao.tint[0] = .30 + .32 * light; m.compose(v, q, s.set(len, 1, L * .42)); this.ao.place(ao, m);
    }
  }
}

// 把交通模擬畫出來：車輛由車身、車輪、車門葉片等 LodSet 實例組成；號誌燈泡是一組 InstancedMesh
import * as THREE from 'three/webgpu';
import { sets } from '../lod.js';
import { signalMaterial } from '../materials.js';
import { rest } from '../terrain.js';
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), ONE = new THREE.Vector3(1, 1, 1);
const _p = new THREE.Vector3(), _s = new THREE.Vector3(), _q = new THREE.Quaternion(), _r = new THREE.Quaternion(), _m = new THREE.Matrix4(), _n = new THREE.Matrix4(), PIVOT = .55;

/** 一輛車的外觀。停放車輛 dynamic=false，只需 pose 一次；行駛車輛每幀 pose */
export class VehicleView {
  constructor(model, info, { tint = [1, 1, 1], dynamic = false } = {}) {
    this.spec = info.models[model]; this.scale = this.spec.radius / info.wheelRadius[this.spec.wheel]; const get = n => { const set = sets.get(n); return { set, it: set.alloc(dynamic, tint) }; };
    this.body = get('Veh_' + model); this.ao = get('VehAO'); this.wheels = this.spec.wheels.map(([x, y]) => ({ ...get(this.spec.wheel), x, y })); this.doors = (this.spec.doors ?? []).map(d => ({ ...get(d.leaf), ...d }));
  }
  get parts() { return [this.body, this.ao, ...this.wheels, ...this.doors]; }

  /** x, y, h 為 Blender 平面座標與航向，高度與坡度由地形決定；其餘為車輛動態 */
  pose({ x, y, h, pitch = 0, roll = 0, spin = 0, steer = null, door = 0, lamp = null, head = 0 }) {
    const put = (o, m) => o.set.place(o.it, m), state = lamp ? [lamp.brake, lamp.left, lamp.right, head] : null; const g = rest(x, y, h, this.spec.wheels);
    _q.setFromAxisAngle(Y, h).multiply(_r.setFromAxisAngle(Z, g.pitch)).multiply(_r.setFromAxisAngle(X, g.roll)); const base = _n.compose(_p.set(x, g.z + .004, -y), _q, ONE);      // 車身座標：x 向前、y 向上、z 向右
    put(this.ao, _m.compose(_p.set((this.spec.front + this.spec.rear) / 2, .026, 0), _q.identity(), _s.set(this.spec.length + .5, 1, this.spec.width + .5)).premultiply(base));
    for (const [i, w] of this.wheels.entries()) {                                       // 車輪貼地，不隨車身俯仰
      const front = w.x > 0, right = w.y < 0; _q.setFromAxisAngle(Y, front && steer ? steer(w.y) : 0).multiply(_r.setFromAxisAngle(Z, -spin)); if (right) _q.multiply(_r.setFromAxisAngle(Y, Math.PI));
      put(w, _m.compose(_p.set(w.x, this.spec.radius + g.wheel[i], -w.y), _q, _s.setScalar(this.scale)).premultiply(base));
    }
    _q.setFromAxisAngle(Z, -pitch).multiply(_r.setFromAxisAngle(X, roll)); _p.set(0, PIVOT, 0).sub(_s.set(0, PIVOT, 0).applyQuaternion(_q)); base.multiply(_m.compose(_p, _q, ONE));
    put(this.body, base); if (state) this.body.it.state = state;
    for (const d of this.doors) put(d, _m.compose(_p.set(d.x, 0, -d.y), _q.setFromAxisAngle(Y, d.a + d.s * door * 1.45), ONE).premultiply(base));
  }
  dispose() { for (const p of this.parts) p.set.free(p.it); }
}

/** 號誌燈泡。list：scene.json 的 signals [路口, 燈組, 種類, x, y, z, 朝向] */
export class SignalView {
  constructor(scene, list) {
    this.lens = []; const col = { R: [1, .012, .004], Y: [1, .36, .004], G: [.004, .85, .30] };
    for (const [junction, group, kind, x, y, z, rz] of list) for (const [c, dy, dz] of kind === 'veh' ? [['R', -.5, 0], ['Y', 0, 0], ['G', .5, 0]] : [['R', 0, .17], ['G', 0, -.17]]) this.lens.push({ junction, group, c, ped: kind === 'ped', m: new THREE.Matrix4().makeRotationY(rz).setPosition(x, z, -y).multiply(_m.makeTranslation(.106, dz, -dy)).multiply(new THREE.Matrix4().makeRotationY(Math.PI / 2)), col: col[c] });
    const n = this.lens.length, g = new THREE.PlaneGeometry(.29, .29); this.on = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('aCol', new THREE.InstancedBufferAttribute(new Float32Array(this.lens.flatMap(l => l.col)), 3)); g.setAttribute('aOn', this.on);
    this.lens.forEach((l, i) => this.on.setY(i, l.ped ? l.c === 'R' ? 1 : 2 : 0));                      // 0 圓燈、1 紅色站立人形、2 綠色行走人形
    const im = new THREE.InstancedMesh(g, signalMaterial(), n); this.lens.forEach((l, i) => im.setMatrixAt(i, l.m)); im.frustumCulled = false; im.name = 'signals'; scene.add(im);
  }
  update(sim, time) {
    let dirty = false; this.lens.forEach((l, i) => { const s = sim.signal(l.junction, l.group), v = s === l.c || (s === 'GF' && l.c === 'G' && time * 1.6 % 1 < .5) ? 1 : 0; if (this.on.getX(i) !== v) { this.on.setX(i, v); dirty = true; } }); if (dirty) this.on.needsUpdate = true;
  }
}

// LOD 系統：每種物件一個 LodSet。每次相機移動時逐實例做視錐剔除 + 距離選級，再寫進各級的 InstancedMesh
import * as THREE from 'three/webgpu';
import { material, shadowMaterial } from './materials.js';

// [L0 上限, L1 上限, 完全剔除]，單位公尺 (以 fov 52 度為準，距離算到包圍盒)
const DIST = { Rain: [13, 60], Terminalia: [14, 58], Shrub: [9, 34, 150], Grass: [7, 16, 42], Litter: [6, 14, 34], Palm: [14, 45], Cone: [6, 20, 110], Car: [10, 32], Aircon: [8, 26, 85], Manhole: [5, 14, 60], UtilBox: [8, 24, 120], TrafficLight: [14, 45], Pole: [14, 50], LampPost: [12, 38], Hoop: [12, 40, 160], Block: [8, 40, 150],
  GuardHouse: [22, 65], Pillar: [26, 75], PillarText: [20, 55], SideGate: [15, 48], Building_Main: [24, 85], Building_West: [30, 95], Building_Gym: [30, 90], Campus_Back: [40, 120], PosterWall: [14, 50], Garage: [30, 90], Hospital: [20, 75], Wires: [25, 70], Shelter: [12, 45], SG_Arch: [9, 26], SG_Brace: [9, 200], GateLeaf: [9, 28] };
const NOCAST = /^(Ground|Skyline|Decals|Litter|Manhole|SG_Rail)/, NEARONLY = /^(Grass|Wires|PillarText|Shelter|Cone|SG_|GateLeaf|Boom|Barrier)/;
const conf = n => DIST[n] ?? DIST[Object.keys(DIST).sort((a, b) => b.length - a.length).find(k => n.startsWith(k))] ?? null;
const FADE = .32, _m = new THREE.Matrix4(), _b = new THREE.Box3();
export const sets = new Map(), stat = { tris: 0, full: 0, calls: 0, shown: 0, total: 0 };

export class LodSet {
  constructor(name) { this.name = name; this.items = []; this.lods = []; this.dist = conf(name); this.box = new THREE.Box3(); this.dirty = true; this.shadow = []; sets.set(name, this); }
  add(m = new THREE.Matrix4()) { const it = { m, box: new THREE.Box3(), lod: -1, prev: -1, t: 1, seen: false, seed: Math.random() }; this.items.push(it); return it; }
  setMatrix(i, m) { const it = this.items[i]; it.m.copy(m); it.box.copy(this.box).applyMatrix4(m); this.dirty = true; }
  addLod(l, node) {                                                  // node：GLB 節點 (含反量化矩陣)
    node.updateWorldMatrix(true, true); const parts = []; let tris = 0;
    node.traverse(o => { if (o.isMesh) { parts.push({ g: o.geometry, m: o.matrixWorld.clone(), mat: o.material.name }); tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; } });
    this.lods[l] = { parts, tris, meshes: [], n: 0 }; if (this.box.isEmpty()) { for (const p of parts) { p.g.computeBoundingBox(); this.box.union(_b.copy(p.g.boundingBox).applyMatrix4(p.m)); } }
  }
  build(scene, l, shadows) {
    const L = this.lods[l], n = this.items.length; if (!L || L.meshes.length || !n) return;
    L.matrix = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16).setUsage(THREE.DynamicDrawUsage); L.fade = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); L.local = L.parts[0].m;
    for (const p of L.parts) {
      const g = new THREE.BufferGeometry(); g.index = p.g.index; for (const k in p.g.attributes) if (k !== 'uv1') g.setAttribute(k, p.g.attributes[k]); g.setAttribute('aFade', L.fade);
      const im = new THREE.InstancedMesh(g, material(p.mat), n); im.instanceMatrix = L.matrix; im.count = 0; im.visible = false; im.frustumCulled = false; im.receiveShadow = true; im.castShadow = false; im.matrixAutoUpdate = false; if (p.mat === 'glass') im.renderOrder = 2; if (p.mat === 'decals') im.renderOrder = 1; im.name = `${this.name}_L${l}_${p.mat}`; scene.add(im); L.meshes.push(im);
    }
    for (const it of this.items) it.box.copy(this.box).applyMatrix4(it.m); this.dirty = true;
  }
  // 陰影代理：圖層 1 = 近距串接 (最高可用級)，圖層 2 = 全區串接 (L1)；與畫面上的剔除/LOD 無關，因此陰影圖可以快取
  buildShadow(scene, layer, l, region) {
    for (const s of this.shadow.filter(s => s.layer === layer)) { for (const m of s.meshes) { m.removeFromParent(); m.dispose(); } } this.shadow = this.shadow.filter(s => s.layer !== layer);
    if (NOCAST.test(this.name) || (layer === 2 && NEARONLY.test(this.name))) return; while (l < 3 && !this.lods[l]) l++; const L = this.lods[l] ?? this.lods[0]; if (!L) return;
    const pick = this.items.filter(it => it.box.intersectsBox(region)); if (!pick.length) return; const at = new THREE.InstancedBufferAttribute(new Float32Array(pick.length * 16), 16), meshes = [];
    for (const p of L.parts) { if (/^(glass|decals|led|banner|sign|nosmoke|posters)/.test(p.mat)) continue; const g = new THREE.BufferGeometry(); g.index = p.g.index; g.setAttribute('position', p.g.attributes.position); if (p.mat.startsWith('leaf_')) g.setAttribute('uv', p.g.attributes.uv);
      const im = new THREE.InstancedMesh(g, shadowMaterial(p.mat), pick.length); im.instanceMatrix = at; im.layers.set(layer); im.castShadow = true; im.frustumCulled = false; im.matrixAutoUpdate = false; im.name = `shadow${layer}_${this.name}`; scene.add(im); meshes.push(im); }
    this.shadow.push({ layer, meshes, pick, at, local: L.parts[0].m }); this.syncShadow();
  }
  syncShadow() { for (const s of this.shadow) { s.pick.forEach((it, i) => _m.multiplyMatrices(it.m, s.local).toArray(s.at.array, i * 16)); s.at.needsUpdate = true; } }
  choose(d, cur, k) { const D = this.dist; if (!D) return 0; if (D[2] && d > D[2] * k * (cur >= 0 ? 1.05 : 1)) return -1; const h = q => cur >= 0 && cur <= q ? 1.08 : .94; return d < D[0] * k * h(0) ? 0 : d < D[1] * k * h(1) ? 1 : 2; }
  avail(l) { if (l < 0) return -1; for (let i = l; i < 3; i++) if (this.lods[i]?.meshes.length) return i; for (let i = l; i >= 0; i--) if (this.lods[i]?.meshes.length) return i; return -1; }
  update(eye, frustum, k, dt, instant) {
    let fading = false; for (const L of this.lods) if (L) L.n = 0;
    const put = (l, it, f) => { const L = this.lods[l]; _m.multiplyMatrices(it.m, L.local).toArray(L.matrix.array, L.n * 16); L.fade.setXYZ(L.n++, f, this.dist ? l : 3, it.seed); };
    for (const it of this.items) {
      const see = frustum.intersectsBox(it.box), want = this.avail(this.choose(it.box.distanceToPoint(eye), it.lod, k));
      if (want !== it.lod) { it.prev = it.lod; it.lod = want; it.t = instant || !it.seen || !see ? 1 : 0; }
      if (it.t < 1) { it.t = Math.min(1, it.t + dt / FADE); fading ||= it.t < 1; } it.seen = see; if (!see) continue;
      if (it.lod >= 0) { put(it.lod, it, Math.max(.001, it.t)); stat.shown++; } if (it.t < 1 && it.prev >= 0 && this.lods[it.prev]?.meshes.length) put(it.prev, it, 1 + it.t);
      stat.full += (this.lods[0] ?? this.lods[1])?.tris ?? 0;
    }
    stat.total += this.items.length;
    for (const L of this.lods) { if (!L?.meshes.length) continue; for (const m of L.meshes) { m.count = L.n; m.visible = L.n > 0; } if (L.n) { for (const [a, s] of [[L.matrix, 16], [L.fade, 3]]) { a.clearUpdateRanges(); a.addUpdateRange(0, L.n * s); a.needsUpdate = true; } stat.tris += L.tris * L.n; stat.calls += L.meshes.length; } }
    this.dirty = false; return fading;
  }
}
const fr = new THREE.Frustum(), vp = new THREE.Matrix4(), last = new THREE.Matrix4(); let busy = true;
export function updateLods(camera, bias, dt, instant) {
  camera.updateMatrixWorld(); vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const moved = !vp.equals(last); if (!moved && !busy && !instant) { let any = false; for (const s of sets.values()) any ||= s.dirty; if (!any) return; }
  last.copy(vp); fr.setFromProjectionMatrix(vp, camera.coordinateSystem, camera.reversedDepth); const k = bias * .4877 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); Object.assign(stat, { tris: 0, full: 0, calls: 0, shown: 0, total: 0 }); busy = false;
  for (const s of sets.values()) busy = s.update(camera.position, fr, k, dt, instant) || busy;
}

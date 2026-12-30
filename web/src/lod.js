// LOD 系統：每種物件一個 LodSet。每次相機移動時逐實例做視錐剔除 + 距離選級，再寫進各級的 InstancedMesh
import * as THREE from 'three/webgpu';
import { material, shadowMaterial } from './materials.js';
import { lookIntoRooms, roomAt, roomsSeen } from './classroom.js';
import { partition, findWalls, selectCones, covered } from './spatial.js';
import { buildFarBatches, updateFarBatches } from './far-batches.js';

// [L0 上限, L1 上限, 完全剔除]，單位公尺 (以 fov 52 度為準，距離算到包圍盒)
const DIST = { Rain: [13, 60], Terminalia: [14, 58], Shrub: [9, 34, 150], Grass: [7, 16, 42], Litter: [6, 14, 34], Palm: [14, 45], Cone: [6, 20, 110], Aircon: [8, 26, 85], Manhole: [5, 14, 60], GutterGrate: [4.5, 13, 60], GutterHole: [3.5, 9, 42], PedPole: [12, 40], Plumeria: [12, 42], CornerProps: [12, 50], UtilBox: [8, 24, 120], SignalMast: [14, 45], SignalHead: [12, 40], PedHead: [12, 40], Pole: [14, 50], LampPost: [12, 38], Hoop: [12, 40, 190], Block: [8, 40, 150],
  Gym_Porch: [20, 70], Campus_EntryStair: [24, 75], Gym_Annex: [22, 75], Gym_Ramp: [12, 50], Gym_Hall: [9, 34], Hall_Props: [8, 24, 60], NetPost: [6, 20, 60], RedChair: [6, 18, 60], PingPong: [7, 22, 60], HandGoal: [9, 32, 170], VolleyPost: [9, 32, 170], VolleyNet: [12, 40, 170], CourtLamp: [12, 45], CourtBench: [7, 25, 140], Field_Fence: [12, 50], Campus_L: [30, 100], Campus_Row: [26, 85], RowBay: [15, 52], RowRail: [15, 52], RowFront: [14, 46], RowBack: [14, 46], ClassFront: [14, 46], ClassBack: [14, 46], ClassRoom: [13, 46, 52], ClassDesk: [5.5, 20, 46], ClassFan: [6, 20, 46], Campus_Bridge: [22, 75], RowGarden: [16, 60], Juniper: [10, 36, 170], Ixora: [8, 32, 150], RoyalPalm: [15, 50], Campus_West: [26, 85], Campus_South: [28, 90], Campus_Lib: [28, 90], Campus_Stair: [18, 65], Campus_Yard: [20, 70], Tent: [12, 45], Campus_Tower: [26, 85], Campus_CourtHall: [20, 70], Campus_CourtWing: [16, 55], Campus_CourtGarden: [14, 50], CourtLight: [9, 30, 150], Bamboo: [12, 42], Willow: [13, 46], Slope_Walls: [14, 50], Slope_Props: [12, 45], URail: [6, 20, 130], SolarLamp: [12, 40], PlateCover: [5, 14, 60],
  GuardHouse: [22, 65], Pillar: [26, 75], PillarText: [20, 55], SideGate: [15, 48], Building_Main: [24, 85], Building_West: [30, 95], WestBay: [16, 55], WestEnd: [18, 60], WestBack: [14, 50], WestPavilion: [14, 50], WestGarden: [16, 60], BankPole: [14, 50], Building_Gym: [30, 90], Campus_Back: [40, 120], PosterWall: [14, 50], Garage: [34, 95], Hospital_White: [55, 150], Hospital_Ward: [55, 150], Skybridge: [40, 110], Drain: [16, 60], Wires: [25, 70], Shelter: [12, 45], StreetCorner: [10, 40], StreetSigns: [16, 200], TaxiStand: [14, 45], Fence: [16, 55], Scooter: [7, 24, 125], StreetLamp: [12, 45], GardenLamp: [10, 35, 140], TreeBrace: [10, 90, 90], ConeBars: [8, 30], SG_Arch: [9, 26], SG_Brace: [9, 200], GateLeaf: [9, 28], Veh_: [13, 42], Veh_bus: [26, 75], Wheel_: [12, 38], BusLeaf: [18, 50],
  EastPlanter: [12, 45], EastWall: [12, 45], EastFence: [12, 48], EastProps: [12, 55], BackGate: [14, 48], Back_Walls: [14, 55], Back_Fence: [13, 50], Back_Gate: [11, 45], Back_Props: [9, 34, 90], Back_Houses: [20, 70], Back_AptA: [24, 80], Back_AptB: [34, 90], Back_Red: [30, 90], Back_Beige: [28, 85], Back_Blocks: [40, 130], Back_Towers: [70, 240], LanePole: [12, 40], CurveLamp: [12, 40], LaneWall: [14, 60], YouBike: [6, 20, 130], BikeDock: [6, 20, 70], Banyan: [14, 55], BanyanOld: [17, 60], NestFern: [9, 32, 150], SchoolBike: [6, 20, 110], Campus_JuniorYard: [13, 48], Campus_BikeShed: [15, 55], Campus_RampWall: [16, 60], Campus_YardWall: [12, 45], Mango: [13, 48], Bird_: [4.5, 15, 110], BirdAO: [200, 200, 45], Nest_: [4.5, 16, 70], RedTree: [13, 50], Reed: [10, 32, 230] };
const VEH = /^(Veh|Wheel_|BusLeaf|Bird)/, BIRD = /^Bird_/, SPIN = /^AirconFan$/, SPARE = 24;  // 車輛、鳥的實例可動態增減，預留 SPARE 個位置
const NOCAST = /^(AirconFan|ClassFan|ClassDesk|Bird|Nest_|Gym_Hall|Hall_Props|NetPost|RedChair|PingPong|Ground|Skyline|Decals|Litter|Manhole|PlateCover|Gutter|SG_Rail|VehAO)/, NEARONLY = /^(Grass|Reed|BikeDock|Wires|PillarText|Shelter|Street|GardenLamp|TreeBrace|BraceDark|Cone|SG_|GateLeaf|Boom|Barrier)/;
const conf = n => DIST[n] ?? DIST[Object.keys(DIST).sort((a, b) => b.length - a.length).find(k => n.startsWith(k))] ?? null;
const INROOM = /^Class(Room|Desk|Fan)/, LOW = /^ClassDesk/;                    // 教室裡的東西：從窗戶看不到的那幾間不畫（classroom.js）
const FADE = .32, _m = new THREE.Matrix4(), _b = new THREE.Box3();
export const sets = new Map(), stat = { tris: 0, full: 0, calls: 0, shown: 0, total: 0 };

export class LodSet {
  constructor(name) { this.name = name; this.items = []; this.lods = []; this.dist = conf(name); this.box = new THREE.Box3(); this.dirty = true; this.shadow = []; this.veh = VEH.test(name); this.xf = this.veh || SPIN.test(name); this.pair = BIRD.test(name); this.room = INROOM.test(name) ? LOW.test(name) ? 2 : 1 : 0; this.stat = { tris: 0, full: 0, calls: 0, shown: 0, total: 0 }; sets.set(name, this); }
  add(m = new THREE.Matrix4()) { const it = { m, cell: this.room ? roomAt(m.elements[12], m.elements[13], m.elements[14]) : -1, box: new THREE.Box3(), lod: -1, prev: -1, t: 1, seen: false, seed: Math.random() }; this.items.push(it); return it; }
  // ---- 車輛實例：可借還，並記住上一幀矩陣（動態向量用）、車色與燈號 ----
  alloc(dyn, tint) { let it = this.items.find(q => q.off && q.dyn === dyn); if (!it) { if (this.cap && this.items.length >= this.cap) throw Error(this.name + ' 實例已滿'); it = this.add(); it.dyn = dyn; it.pm = new THREE.Matrix4(); } it.off = false; it.fresh = true; it.lod = -1; it.seen = false; it.tint = tint; it.state = [0, 0, 0, 0]; return it; }
  free(it) { it.off = true; this.dirty = true; }
  place(it, m) { it.pm.copy(it.fresh ? m : it.m); it.fresh = false; it.m.copy(m); it.box.copy(this.box).applyMatrix4(m); this.dirty = true; }
  setMatrix(i, m) { const it = this.items[i]; it.m.copy(m); it.box.copy(this.box).applyMatrix4(m); this.dirty = true; }
  addLod(l, node) {                                                  // node：GLB 節點 (含反量化矩陣)。包圍球先算好：頂點資料之後會被 memory.js 釋放
    node.updateWorldMatrix(true, true); const parts = []; let tris = 0;
    node.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingSphere(); parts.push({ g: o.geometry, m: o.matrixWorld.clone(), mat: o.material.name }); tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; } });
    this.lods[l] = { parts, tris, meshes: [], n: 0 }; if (this.box.isEmpty()) { for (const p of parts) { p.g.computeBoundingBox(); this.box.union(_b.copy(p.g.boundingBox).applyMatrix4(p.m)); } }
  }
  build(scene, l, shadows) {
    const L = this.lods[l], n = this.cap = this.items.length + (this.veh ? SPARE : 0); if (!L || L.meshes.length || !n) return;
    L.matrix = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16).setUsage(THREE.DynamicDrawUsage); L.fade = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); L.local = L.parts[0].m;
    const W = this.pair ? 32 : 16; if (this.xf) L.prev = new THREE.InstancedInterleavedBuffer(new Float32Array(n * W), W).setUsage(THREE.DynamicDrawUsage);              // 著色器用的實例矩陣：車輛是上一幀，扇葉不移動所以就是目前的；鳥兩者都要 (aPrev、aCur)
    if (this.veh) { const dyn = k => new THREE.InstancedBufferAttribute(new Float32Array(n * k), k).setUsage(THREE.DynamicDrawUsage); L.tint = dyn(3); L.state = dyn(4); }
    for (const p of L.parts) {
      const g = new THREE.BufferGeometry(); g.index = p.g.index; for (const k in p.g.attributes) if (k !== 'uv1') g.setAttribute(k, p.g.attributes[k]); g.boundingSphere = p.g.boundingSphere; g.setAttribute('aFade', L.fade); if (this.xf) for (let k = 0; k < 4; k++) { g.setAttribute('aPrev' + k, new THREE.InterleavedBufferAttribute(L.prev, 4, k * 4)); if (this.pair) g.setAttribute('aCur' + k, new THREE.InterleavedBufferAttribute(L.prev, 4, 16 + k * 4)); } if (this.veh) { g.setAttribute('aTint', L.tint); g.setAttribute('aState', L.state); }
      const im = new THREE.InstancedMesh(g, material(p.mat), n); im.instanceMatrix = L.matrix; im.count = 0; im.visible = false; im.frustumCulled = false; im.receiveShadow = true; im.castShadow = false; im.matrixAutoUpdate = false; if (/^glass/.test(p.mat)) im.renderOrder = 2; if (/^(decals|veh_ao|bird_ao|desk_ao|net)/.test(p.mat)) im.renderOrder = 1; im.name = `${this.name}_L${l}_${p.mat}`; scene.add(im); L.meshes.push(im);
    }
    for (const it of this.items) it.box.copy(this.box).applyMatrix4(it.m); this.dirty = true;
    if (buildings?.has(this)) { L.walls = findWalls(L); refresh = true; }
    else if (this.items[0]?.outer) updateOuter(this);
  }
  // 陰影代理：圖層 1 = 近距串接 (最高可用級)，圖層 2 = 全區串接 (L1)；與畫面上的剔除/LOD 無關，因此陰影圖可以快取
  buildShadow(scene, layer, l, region) {
    for (const s of this.shadow.filter(s => s.layer === layer)) { for (const m of s.meshes) { m.removeFromParent(); m.dispose(); } } this.shadow = this.shadow.filter(s => s.layer !== layer);
    if (NOCAST.test(this.name) || (layer === 2 && NEARONLY.test(this.name)) || (layer === 1 && /^(ClassRoom|Row)/.test(this.name))) return; if (/^(Class|Row)/.test(this.name)) l = this.room ? 2 : Math.max(l, 1);      // 近段陰影只涵蓋校門口，校舍用簡化模型投影就夠
    while (l < 3 && !this.lods[l]) l++; const L = this.lods[l] ?? this.lods[0]; if (!L) return;
    const pick = this.items.filter(it => !it.dyn && !it.off && it.box.intersectsBox(region)); if (!pick.length) return; const at = new THREE.InstancedBufferAttribute(new Float32Array(pick.length * 16), 16), meshes = [];
    for (const p of L.parts) { if (/^(glass|desk_ao|net|decals|led|banner|sign|nosmoke|posters)/.test(p.mat)) continue; const g = new THREE.BufferGeometry(); g.index = p.g.index; g.setAttribute('position', p.g.attributes.position); g.boundingSphere = p.g.boundingSphere; if (p.mat.startsWith('leaf_')) g.setAttribute('uv', p.g.attributes.uv);
      const im = new THREE.InstancedMesh(g, shadowMaterial(p.mat), pick.length); im.instanceMatrix = at; im.layers.set(layer); im.castShadow = true; im.frustumCulled = false; im.matrixAutoUpdate = false; im.name = `shadow${layer}_${this.name}`; scene.add(im); meshes.push(im); }
    this.shadow.push({ layer, meshes, pick, at, local: L.parts[0].m }); this.syncShadow();
  }
  // 圖層 3：行駛中的車輛，每幀更新
  buildDynShadow(scene) {
    const L = this.lods[1] ?? this.lods[0]; if (!this.veh || !L || NOCAST.test(this.name)) return; const at = new THREE.InstancedBufferAttribute(new Float32Array(SPARE * 16), 16).setUsage(THREE.DynamicDrawUsage), meshes = [];
    for (const p of L.parts) { const g = new THREE.BufferGeometry(); g.index = p.g.index; g.setAttribute('position', p.g.attributes.position); g.boundingSphere = p.g.boundingSphere; const im = new THREE.InstancedMesh(g, shadowMaterial(p.mat), SPARE); im.instanceMatrix = at; im.count = 0; im.visible = false; im.layers.set(3); im.castShadow = true; im.frustumCulled = false; im.matrixAutoUpdate = false; im.name = 'shadow3_' + this.name; scene.add(im); meshes.push(im); }
    this.dynShadow = { meshes, at, local: L.parts[0].m };
  }
  syncDynShadow() { const s = this.dynShadow; if (!s) return; let n = 0; for (const it of this.items) if (it.dyn && !it.off && n < SPARE) _m.multiplyMatrices(it.m, s.local).toArray(s.at.array, n++ * 16); for (const m of s.meshes) { m.count = n; m.visible = n > 0; } if (n) s.at.needsUpdate = true; }
  syncShadow() { for (const s of this.shadow) { s.pick.forEach((it, i) => _m.multiplyMatrices(it.m, s.local).toArray(s.at.array, i * 16)); s.at.needsUpdate = true; } }
  choose(d, cur, k) { const D = this.dist; if (!D) return 0; if (D[2] && d > D[2] * k * (cur >= 0 ? 1.05 : 1)) return -1; const h = q => cur >= 0 && cur <= q ? 1.08 : .94; return d < D[0] * k * h(0) ? 0 : d < D[1] * k * h(1) ? 1 : 2; }
  avail(l) { if (l < 0) return -1; for (let i = l; i < 3; i++) if (this.lods[i]?.meshes.length) return i; for (let i = l; i >= 0; i--) if (this.lods[i]?.meshes.length) return i; return -1; }
  update(eye, frustum, k, dt, instant, cones) {
    let fading = false; const stat = this.stat; Object.assign(stat, { tris: 0, full: 0, calls: 0, shown: 0, total: 0 }); for (const L of this.lods) if (L) L.n = 0;
    const put = (l, it, f) => { const L = this.lods[l]; _m.multiplyMatrices(it.m, L.local).toArray(L.matrix.array, L.n * 16); if (this.pair) _m.toArray(L.prev.array, L.n * 32 + 16); if (this.xf) _m.multiplyMatrices(it.pm ?? it.m, L.local).toArray(L.prev.array, L.n * (this.pair ? 32 : 16)); if (this.veh) { L.tint.setXYZ(L.n, ...it.tint); L.state.setXYZW(L.n, ...it.state); } L.fade.setXYZ(L.n++, f, this.dist ? l : 3, it.seed); };
    const items = this.cells ? this.candidates : this.items;
    if (this.cells) {
      items.length = 0;
      for (const cell of this.cells) {
        const active = frustum.intersectsBox(cell.box);
        if (active) for (const it of cell.items) items.push(it);
        else if (cell.active) for (const it of cell.items) { it.seen = false; it.t = 1; }
        cell.active = active;
      }
    }
    for (const it of items) {
      if (it.off) continue;
      if (it.cell >= 0 && !(roomsSeen[it.cell] & this.room)) { it.seen = false; continue; }
      const see = frustum.intersectsBox(it.box), want = this.avail(this.choose(it.box.distanceToPoint(eye), it.lod, k));
      if (want !== it.lod) { it.prev = it.lod; it.lod = want; it.t = instant || !it.seen || !see ? 1 : 0; }
      if (it.t < 1) { it.t = Math.min(1, it.t + dt / FADE); fading ||= it.t < 1; } it.seen = see; if (!see) continue;
      if (cones?.length && it.outer && (it.lod >= 0 || it.t < 1) && covered(it.outer, cones)) continue;
      if (it.lod >= 0) { put(it.lod, it, Math.max(.001, it.t)); stat.shown++; } if (it.t < 1 && it.prev >= 0 && this.lods[it.prev]?.meshes.length) put(it.prev, it, 1 + it.t);
      stat.full += (this.lods[0] ?? this.lods[1])?.tris ?? 0;
    }
    stat.total += this.items.length;
    for (const L of this.lods) { if (!L?.meshes.length) continue; for (const m of L.meshes) { m.count = L.n; m.visible = L.n > 0; } if (L.n) { for (const [a, s] of [[L.matrix, 16], [L.fade, 3], ...this.xf ? [[L.prev, this.pair ? 32 : 16]] : [], ...this.veh ? [[L.tint, 3], [L.state, 4]] : []]) { a.clearUpdateRanges(); a.addUpdateRange(0, L.n * s); a.needsUpdate = true; } stat.tris += L.tris * L.n; stat.calls += L.meshes.length; } }
    this.dirty = false; return this.fading = fading;
  }
}
const fr = new THREE.Frustum(), vp = new THREE.Matrix4(), last = new THREE.Matrix4();
let buildings, cones, batches, refresh = false;
export function enableSpatial(scene) {
  buildings = new Set();
  for (const s of sets.values()) {
    if (s.veh || s.xf || /^(SG_|GateLeaf|Boom_|Ground|Skyline)/.test(s.name)) continue;
    if (s.items.length === 1 && /^(Building_|Campus_|Hospital_|Back_|Garage|Gym_)/.test(s.name) && s.items[0].m.equals(new THREE.Matrix4())) {
      buildings.add(s);
      for (const L of s.lods) if (L?.meshes.length) L.walls = findWalls(L);
    } else {
      if (s.items.length >= 100) { s.cells = partition(s.items); s.candidates = []; }
      updateOuter(s);
    }
  }
  batches = buildFarBatches(scene, buildings);
  refresh = true;
}
// 各級外框不一定相同，遮擋測試取聯集。高模串流完成後只需要已保留的 boundingBox。
function updateOuter(s) {
  const outer = new THREE.Box3();
  for (const L of s.lods) if (L?.meshes.length) for (const { g } of L.parts) {
    if (!g.boundingBox) g.computeBoundingBox();
    outer.union(_b.copy(g.boundingBox).applyMatrix4(L.local));
  }
  for (const it of s.items) it.outer = outer.clone().applyMatrix4(it.m);
}
export function updateLods(camera, bias, dt, instant) {
  camera.updateMatrixWorld(); vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const all = instant || refresh || !vp.equals(last);
  last.copy(vp); fr.setFromProjectionMatrix(vp, camera.coordinateSystem, camera.reversedDepth); const k = bias * .4877 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); let any = false; if (all) lookIntoRooms(camera.position);
  if (buildings && all) {
    refresh = false;
    for (const s of buildings) {
      s.update(camera.position, fr, k, dt, instant);
      if (s.fading) refresh = true;
    }
    cones = selectCones(buildings, camera, fr);
    any = true;
  }
  for (const s of sets.values()) if (!buildings?.has(s) && (all || s.dirty || s.fading)) { s.update(camera.position, fr, k, dt, instant, cones); any = true; }
  if (any) { for (const key in stat) stat[key] = 0; for (const s of sets.values()) for (const key in stat) stat[key] += s.stat[key]; }
  if (any && batches) stat.calls -= updateFarBatches(batches);
}

export function ingest(root) { for (const n of [...root.children]) { const m = /^(?:I_)?(.+?)(?:__L(\d))?$/.exec(n.name); (sets.get(m[1]) ?? new LodSet(m[1])).addLod(+(m[2] ?? 0), n); } }
export function addInstances(s, list) {
  const up = new THREE.Vector3(0, 1, 0), yaw = new THREE.Quaternion();
  for (const [x, y, z, r, a, b, c, gx = 0, gy = 0] of list) s.add(new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromUnitVectors(up, new THREE.Vector3(-gx, 1, gy).normalize()).multiply(yaw.setFromAxisAngle(up, r)), new THREE.Vector3(a, c, b)));
}

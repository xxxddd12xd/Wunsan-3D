import { BufferGeometry, Float32BufferAttribute, InstancedBufferAttribute, InstancedMesh, Matrix4 } from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// 分區共用 L2。只有同組的建築都在畫面內且已切完 LOD 時才用合併版，避免增加面數。
const groups = [
  ['Back_AptA', 'Back_AptB', 'Back_Houses'],
  ['Back_Beige', 'Back_Red', 'Back_Towers'],
  ['Back_BlocksS', 'Back_BlocksW'],
  ['Campus_CourtHall', 'Campus_EntryStair', 'Campus_CourtWing'],
  ['Campus_Lib', 'Campus_L', 'Campus_Stair'],
  ['Campus_Row', 'Campus_Bridge'],
  ['Campus_West', 'Campus_South', 'Campus_Tower'],
  ['Building_Gym', 'Gym_Annex', 'Gym_Porch', 'Gym_Ramp'],
  ['Hospital_White', 'Hospital_Ward', 'Garage'],
];

// 各棟 GLB 的反量化矩陣不同。只取靜態材質，將頂點轉到世界座標，保留原本的 UV 和色票。
function worldGeometry({ g, matrix }) {
  const out = new BufferGeometry();
  for (const [name, a] of Object.entries(g.attributes)) {
    if (name === 'uv1') continue;
    const data = new Float32Array(a.count * a.itemSize);
    for (let i = 0, k = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) data[k++] = a.getComponent(i, j);
    out.setAttribute(name, new Float32BufferAttribute(data, a.itemSize));
  }
  out.setIndex(g.index);
  return out.applyMatrix4(matrix);
}

export function buildFarBatches(scene, buildings) {
  const byName = new Map([...buildings].map(s => [s.name, s]));
  const batches = [];
  for (const names of groups) {
    const buckets = new Map();
    for (const name of names) {
      const level = byName.get(name)?.lods[2];
      if (!level) continue;
      level.parts.forEach(({ g, mat }, i) => {
        const source = level.meshes[i];
        if (!source || source.material.transparent || source.material.positionNode || !g.index) return;
        if (!/^(flat|wall_|tile_|brick_|concrete|win_dark|win_lit|white_wall|aggregate|wash_|beige)/.test(mat)) return;
        const key = mat + ':' + Object.keys(g.attributes).sort().map(k => k + g.attributes[k].itemSize).join(',');
        if (!buckets.has(key)) buckets.set(key, []);
        buckets.get(key).push({ g, matrix: level.local, source, level });
      });
    }
    for (const parts of buckets.values()) {
      if (parts.length < 2) continue;
      const geometry = mergeGeometries(parts.map(worldGeometry));
      if (!geometry) continue;
      geometry.setAttribute('aFade', new InstancedBufferAttribute(new Float32Array([1, 2, 0]), 3));
      const mesh = new InstancedMesh(geometry, parts[0].source.material, 1);
      mesh.setMatrixAt(0, new Matrix4());
      mesh.name = 'Far_' + parts[0].source.name;
      mesh.frustumCulled = mesh.visible = false;
      mesh.receiveShadow = true;
      scene.add(mesh);
      batches.push({ mesh, parts });
    }
  }
  return batches;
}

export function updateFarBatches(batches) {
  let saved = 0;
  for (const { mesh, parts } of batches) {
    mesh.visible = parts.every(({ level }) => level.n === 1 && level.fade.getX(0) === 1);
    for (const { source, level } of parts) source.visible = !mesh.visible && level.n > 0;
    if (mesh.visible) saved += parts.length - 1;
  }
  return saved;
}

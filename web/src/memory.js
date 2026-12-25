// 模型與貼圖上傳到顯示卡後，主記憶體裡的副本就用不到了：定期釋放已上傳的部分（約省 300 MB）
// 只處理載入後不再改動的資料；實例矩陣等每幀更新的緩衝不在此列。還沒上傳的（例如尚未靠近過的 LOD）保留到上傳後
import { sets } from './lod.js';
import { nodes } from './materials.js';
import { skies } from './light.js';

const EMPTY = new Uint8Array(0);
export function releaseUploaded(renderer) {
  const { backend } = renderer, uploaded = o => { const d = backend.has(o) && backend.get(o); return !!(d && (d.buffer ?? d.bufferGPU ?? d.texture ?? d.textureGPU)); };
  for (const set of sets.values()) for (const L of set.lods) for (const { g } of L?.parts ?? []) for (const a of [g.index, ...Object.values(g.attributes)]) {
    const t = a?.data ?? a; if (t?.array.length && uploaded(t)) t.array = new t.array.constructor(0);            // 型別要保留，three 依它決定頂點格式
  }
  for (const t of [...skies, ...[...nodes.values()].map(l => l[0].value)]) if (t.isCompressedTexture && t.mipmaps[0]?.data.length && uploaded(t)) for (const m of t.mipmaps) m.data = EMPTY;
}

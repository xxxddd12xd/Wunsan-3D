// 使用正式的材質與載入器排程，模擬貼圖回傳，確認低階、近景補載及切換。
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { Texture, NoColorSpace, SRGBColorSpace } from 'three/webgpu';
import { read as readKTX2, KHR_DF_TRANSFER_SRGB } from 'three/addons/libs/ktx-parse.module.js';
import { terrain } from '../src/terrain.js';
import { initBirds, initGround, initMaterials, material, clothMaterial, loadTextures, nodes } from '../src/materials.js';
import { sharedMaps, tints, median } from '../src/texture-variants.js';

const path = file => new URL('../public/' + file, import.meta.url);
const read = file => readFileSync(path(file));
const json = file => JSON.parse(read(file));
const cfg = json('models/scene.json'), index = json('tex/index.json');
terrain.set(json('models/terrain.json'));
initGround();
initMaterials(index, cfg.palette, cfg.paletteNames, json('models/vehicles.json'));
initBirds(json('models/birds.json').species);
for (const c of cfg.cloths) clothMaterial(c.tex, c.both);

const skipped = [...sharedMaps.keys(), ...Object.keys(tints)];
assert.equal(new Set(skipped).size, 64);
for (const tier of ['lo', 'hi']) {
  const models = tier === 'lo' ? ['base', 'base2', 'props', 'vehicles', 'birds'] : ['detail', 'detail2', 'detail3'];
  for (const file of models) {
    const b = read('models/' + file + '.glb');
    const gltf = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)));
    for (const mesh of gltf.meshes) for (const p of mesh.primitives) material(gltf.materials[p.material].name);
  }
  const tex = n => 'tex/' + tier + '/' + n + '.ktx2';
  const size = n => statSync(path(tex(n))).size;
  for (const [key, source] of sharedMaps) {
    assert(read(tex(key)).equals(read(tex(source))), tier + ' ' + key);
  }
  for (const [name, [source]] of Object.entries(tints)) {
    assert(median[source] > 0 && nodes.has(source), name);
    assert(read(tex(name)).subarray(20, 28).equals(read(tex(source)).subarray(20, 28)), name);
  }
  const requests = new Map();
  await loadTextures({ async loadAsync(url) {
    const t = new Texture();
    requests.set(url, t);
    return t;
  } }, tier);
  assert.equal(requests.size, 199);
  for (const n of skipped) assert(!nodes.has(n), n);
  for (const n of index[tier].filter(n => nodes.has(n))) {
    const t = requests.get('./' + tex(n));
    assert(t, n);
    const dfd = readKTX2(read(tex(n))).dataFormatDescriptor[0];
    assert.equal(t.colorSpace, dfd.transferFunction === KHR_DF_TRANSFER_SRGB ? SRGBColorSpace : NoColorSpace, tex(n));
    if (n === 'wear') assert.equal(t.colorSpace, NoColorSpace, 'wear stores masks, not RGB color');
    for (const ref of nodes.get(n)) assert.equal(ref.value, t, n);
  }
  console.log(tier, requests.size, 'textures, bytes saved:', skipped.reduce((s, n) => s + size(n), 0));
}

// 用實際 GLB 和相機重播靜態場景。只計算主畫面的 LOD 提交量，不含陰影與後處理。
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { initGround, initMaterials } from '../src/materials.js';
import { initClassrooms } from '../src/classroom.js';
import { terrain } from '../src/terrain.js';
import { FLOORS } from '../src/bounds.js';
import { VIEWS, onGround } from '../src/views.js';
import { sets, stat, ingest, addInstances, enableSpatial, updateLods } from '../src/lod.js';

const read = path => readFileSync(new URL('../public/' + path, import.meta.url));
const json = path => JSON.parse(read(path));
const cfg = json('models/scene.json');
terrain.set(json('models/terrain.json'));
FLOORS.push(...cfg.floors);
initGround();
initClassrooms(cfg.classrooms);
initMaterials(json('tex/index.json'), cfg.palette, cfg.paletteNames, json('models/vehicles.json'));
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(52, 16/9, .15, 1500);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const low = process.argv.includes('--low');
for (const name of ['base', 'base2', 'props', ...low ? [] : ['detail', 'detail2', 'detail3']]) {
  const buf = read('models/' + name + '.glb');
  ingest((await loader.parseAsync(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length), '')).scene);
}
for (const s of [...sets.values()]) {
  if (/^(SG_|GateLeaf|Boom_Arm)/.test(s.name)) { sets.delete(s.name); continue; }
  if (cfg.instances[s.name]) addInstances(s, cfg.instances[s.name]);
  if (!s.items.length) s.add();
  for (let l = 0; l < 3; l++) s.build(scene, l);
}

function replay() {
  const rows = [];
  for (const [name, eye, target] of VIEWS) {
    camera.position.copy(onGround(eye));
    camera.lookAt(onGround(target));
    for (const s of sets.values()) for (const it of s.items) it.lod = -1;
    updateLods(camera, low ? .6 : 1.35, 0, true);
    let calls = 0, tris = 0;
    for (const m of scene.children) if (m.visible && m.count) {
      calls++;
      tris += m.count * (m.geometry.index ?? m.geometry.attributes.position).count / 3;
    }
    assert.equal(calls, stat.calls, name);
    assert.equal(tris, stat.tris, name);
    rows.push({ name, calls, tris });
  }
  return rows;
}
const before = replay();
enableSpatial(scene);
const after = replay();
for (const [i, row] of after.entries()) {
  assert(row.tris <= before[i].tris && row.calls <= before[i].calls, row.name);
  if (process.argv.includes('--all')) console.log(i, row.name, before[i].calls, row.calls, before[i].tris, row.tris);
}
console.log(low ? 'low' : 'high', VIEWS.length, 'views');
for (const key of ['calls', 'tris']) {
  const avg = rows => rows.reduce((n, row) => n + row[key], 0) / rows.length;
  const a = avg(before), b = avg(after);
  console.log(key, a.toFixed(1), '->', b.toFixed(1), '(-' + (100 - 100*b/a).toFixed(2) + '%)');
}

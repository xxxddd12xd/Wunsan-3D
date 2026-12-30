import assert from 'node:assert/strict';
import { Box3, BoxGeometry, Matrix4, PerspectiveCamera, Vector3 } from 'three/webgpu';
import { partition, findWalls, selectCones, covered } from '../src/spatial.js';
import { updateFarBatches } from '../src/far-batches.js';

const camera = new PerspectiveCamera(52, 16/9, .15, 100);
camera.position.z = 10;
const level = { local: new Matrix4(), parts: [{ g: new BoxGeometry(10, 10, 1), mat: 'glass' }] };
assert.equal(findWalls(level).length, 0);
level.parts[0].mat = 'concrete';
level.walls = findWalls(level);
const it = { seen: true, lod: 0, t: 1 };
const select = () => selectCones([{ items: [it], lods: [level] }], camera, { intersectsBox: () => true });
const box = (x,y,z) => new Box3().setFromCenterAndSize(new Vector3(x,y,z), new Vector3(1,1,1));
const cones = select();
assert.equal(cones.length, 2);
assert(covered(box(-5,0,-10), cones));
assert(!covered(box(-1.5,0,4), cones)); // 牆前
assert(!covered(box(10.5,-5,-10), cones)); // 邊緣只遮到一部分
assert(!covered(box(-3,-3,.5), cones)); // 穿過牆
it.t = .9;
assert.equal(select().length, 0); // 淡入時不可當成實牆
it.t = 1;
it.seen = false;
assert.equal(select().length, 0);
const items = [-1,0,15,16].map(x => ({ m: new Matrix4().makeTranslation(x,0,0), box: box(x,0,0) }));
const cells = partition(items);
assert.equal(cells.length, 3);
for (const c of cells) for (const item of c.items) assert(c.box.containsBox(item.box));

const parts = [1,2].map(() => ({ source: {}, level: { n: 1, fade: { getX: () => 1 } } }));
const mesh = {}, update = () => updateFarBatches([{ mesh, parts }]);
assert.equal(update(), 1);
assert(mesh.visible && parts.every(p => !p.source.visible));
parts[0].level.fade.getX = () => 1.2;
assert.equal(update(), 0);
assert(!mesh.visible && parts.every(p => p.source.visible));
parts[0].level.n = 0;
assert.equal(update(), 0);
assert(!mesh.visible && !parts[0].source.visible && parts[1].source.visible);
console.log('✓ 分區、遮擋邊界、透明材質與 LOD 淡入淡出');

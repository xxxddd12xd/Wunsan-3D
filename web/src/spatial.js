import { Box3, Plane, Vector3 } from 'three/webgpu';

// 只分割大量、不會移動的實例。分區不增加 mesh，通過測試的實例仍寫進原本的緩衝。
export function partition(items) {
  const cells = new Map();
  for (const it of items) {
    const p = it.m.elements, key = Math.floor(p[12] / 16) + ',' + Math.floor(p[14] / 16);
    if (!cells.has(key)) cells.set(key, { box: new Box3(), items: [], active: true });
    const cell = cells.get(key);
    cell.box.union(it.box);
    cell.items.push(it);
  }
  return [...cells.values()];
}

// 只採用實際繪製的靜態、不透明牆面。保留每級面積最大的三角形，避免用整棟的包圍盒蓋住門窗。
const wall = /^(concrete|wall_|tile_|brick_|white_wall|aggregate|wash_|win_dark|win_lit)/;
export function findWalls(level) {
  const faces = [], a = new Vector3(), b = new Vector3(), c = new Vector3(), ab = new Vector3(), ac = new Vector3();
  for (const { g, mat } of level.parts) {
    if (!wall.test(mat) || !g.index) continue;
    const p = g.attributes.position;
    const read = (v, i) => v.fromBufferAttribute(p, g.index.getX(i)).applyMatrix4(level.local);
    for (let i = 0; i < g.index.count; i += 3) {
      read(a, i); read(b, i + 1); read(c, i + 2);
      const normal = ab.subVectors(b, a).cross(ac.subVectors(c, a));
      const area = normal.length() / 2;
      if (area < 20 || Math.abs(normal.y) > area || (faces.length === 12 && area <= faces[11].area)) continue;
      faces.push({ a: a.clone(), b: b.clone(), c: c.clone(), area, bounds: new Box3().setFromPoints([a,b,c]),
        plane: new Plane().setFromNormalAndCoplanarPoint(normal.normalize(), a),
        center: new Vector3().addVectors(a, b).add(c).multiplyScalar(1/3) });
      faces.sort((x, y) => y.area - x.area);
      if (faces.length > 12) faces.pop();
    }
  }
  return faces;
}

// 相機與三條邊構成遮擋錐。整個包圍盒都在錐內且在牆後才剔除。
export function makeCone({ a, b, c, plane }, eye) {
  return [plane, ...[[a,b], [b,c], [c,a]].map(([u,v]) => new Plane().setFromCoplanarPoints(eye, u, v))];
}
export function covered(box, cones) {
  const { min, max } = box;
  next: for (const cone of cones) {
    for (const { normal: n, constant } of cone) {
      const d = n.x * (n.x > 0 ? max.x : min.x) + n.y * (n.y > 0 ? max.y : min.y) + n.z * (n.z > 0 ? max.z : min.z) + constant;
      if (d > -.5) continue next;
    }
    return true;
  }
  return false;
}

export function selectCones(buildings, camera, frustum) {
  const eye = camera.position, candidates = [];
  // 牆面須在近裁切面所有角點之外，避免超寬畫面邊角透過裁切面看穿牆。
  const { elements: p } = camera.projectionMatrix;
  const minDepth = Math.max(1, camera.near * Math.hypot(1, 1/p[0], 1/p[5]));
  for (const s of buildings) {
    const it = s.items[0];
    if (!it.seen || it.t < 1 || it.lod < 0) continue;
    for (const f of s.lods[it.lod].walls) {
      const d = f.plane.distanceToPoint(eye);
      if (d < minDepth || !frustum.intersectsBox(f.bounds)) continue;
      f.score = f.area * d / Math.max(1, eye.distanceTo(f.center)) ** 3;
      if (f.score > .004) candidates.push(f);
    }
  }
  return candidates.sort((x,y) => y.score - x.score).slice(0, 8).map(f => makeCone(f, eye));
}

// 布料顯示：同一張貼圖的旗面合成一個網格，每幀把 sim.js 算好的頂點、法線寫進去
import * as THREE from 'three/webgpu';
import { clothMaterial, shadowMaterial } from '../materials.js';

const ROD = 6, TIE = 4, BIAS = .4;                                       // 重桿、綁繩的邊數；BIAS：影子代理往背光側退後的距離
const FAR = 170;                                                        // 超過就不畫

export class ClothView {
  constructor(scene, sim) {
    this.batches = [...Map.groupBy(sim.cloths, c => c.tex)].map(([tex, cloths]) => {
      const parts = []; let nv = 0; const index = [], uv = [], tube = (v0, rings, side) => { for (let i = 0; i < rings - 1; i++) for (let k = 0; k < side; k++) { const a = v0 + i * side + k, b = v0 + i * side + (k + 1) % side; index.push(a, b, a + side, b, b + side, a + side); } };
      for (const c of cloths) {
        const W = c.nx + 1, [u0, v0, u1, v1] = c.uv, P = { c, at: nv, rod: 0, tie: 0 };
        for (let j = 0; j <= c.ny; j++) for (let i = 0; i <= c.nx; i++) { uv.push(u0 + (u1 - u0) * i / c.nx, 1 - v1 + (v1 - v0) * j / c.ny); if (i < c.nx && j < c.ny) { const a = nv + j * W + i; index.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); } }
        nv += c.n; const white = n => { for (let i = 0; i < n; i++) uv.push((u0 + u1) / 2, 1 - v0 - (v1 - v0) * .015); nv += n; };                       // 桿子與繩子取貼圖下緣桿套的白色
        if (c.hem) { P.rod = nv; tube(nv, W, ROD); white(W * ROD); } if (c.tie) { P.tie = nv; tube(nv, 2, TIE); tube(nv + TIE * 2, 2, TIE); white(TIE * 4); } parts.push(P);
      }
      const g = new THREE.BufferGeometry(), dyn = k => { const a = new THREE.BufferAttribute(new Float32Array(nv * 3), 3).setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; }, pos = dyn('position'), nor = dyn('normal'), old = dyn('aOld'), fade = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { fade[i * 3] = 1; fade[i * 3 + 1] = 3; }
      g.setIndex(index); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aFade', new THREE.BufferAttribute(fade, 3));
      const b = { parts, pos, nor, old, live: 0, mesh: new THREE.Mesh(g, clothMaterial(tex, cloths[0].both)) }; b.mesh.name = 'cloth_' + tex; b.mesh.frustumCulled = false; b.mesh.receiveShadow = true; scene.add(b.mesh);
      if (cloths[0].kind !== 'class') { const s = b.shade = new THREE.Mesh(new THREE.BufferGeometry(), shadowMaterial('cloth')); s.geometry.setIndex(g.index); s.geometry.setAttribute('position', pos); s.layers.set(1); s.layers.enable(2); s.castShadow = true; s.frustumCulled = false; s.name = 'shadow_' + b.mesh.name; scene.add(s); }      // 室內的班旗不投影
      for (const p of parts) this.write(b, p); old.array.set(pos.array); return b;
    });
  }
  write({ pos, nor }, { c, at, rod, tie }) {
    const P = pos.array, N = nor.array, { p, normal, n, nx, ny } = c; c.normals();
    for (let i = 0, k = at * 3, s = 0; i < n; i++, k += 3, s += 3) { P[k] = p[s]; P[k + 1] = p[s + 2]; P[k + 2] = -p[s + 1]; N[k] = normal[s]; N[k + 1] = normal[s + 2]; N[k + 2] = -normal[s + 1]; }
    const base = ny * (nx + 1) * 3, ring = (v, side, x, y, z, ax, ay, az, r) => {                                                   // 垂直於軸向 (ax, ay, az) 的一圈頂點
      let ux = -ay, uy = ax, uz = 0, l = Math.hypot(ux, uy); if (l < .05) { ux = 1; uy = 0; l = 1; } ux /= l; uy /= l; const vx = ay * uz - az * uy, vy = az * ux - ax * uz, vz = ax * uy - ay * ux;
      for (let k = 0; k < side; k++) { const a = k / side * Math.PI * 2, C = Math.cos(a), S = Math.sin(a), i = (v + k) * 3, X = ux * C + vx * S, Y = uy * C + vy * S, Z = uz * C + vz * S; P[i] = x + X * r; P[i + 1] = z + Z * r; P[i + 2] = -y - Y * r; N[i] = X; N[i + 1] = Z; N[i + 2] = -Y; }
    };
    if (rod) { const e = base + nx * 3, d = [0, 1, 2].map(a => p[e + a] - p[base + a]), l = Math.hypot(...d); for (let i = 0; i <= nx; i++) { const s = base + i * 3; ring(rod + i * ROD, ROD, p[s], p[s + 1], p[s + 2], d[0] / l, d[1] / l, d[2] / l, .011); } }
    if (tie) for (const [e, q] of [[0, 0], [nx, 1]]) { const s = base + e * 3, T = c.tie[q], d = [0, 1, 2].map(a => T[a] - p[s + a]), l = Math.hypot(...d) || 1; for (const f of [0, 1]) ring(tie + (q * 2 + f) * TIE, TIE, p[s] + d[0] * f, p[s + 1] + d[1] * f, p[s + 2] + d[2] * f, d[0] / l, d[1] / l, d[2] / l, .0025); }
  }
  /** eye：相機 (three 座標)；dir：光線來向 */
  update(eye, dir) {
    for (const b of this.batches) {
      let moved = false, d = 1e9; for (const { c } of b.parts) { moved ||= c.moved; d = Math.min(d, Math.hypot(eye.x - c.at[0], eye.y - c.at[2], eye.z + c.at[1])); } b.mesh.visible = d < FAR;
      if (b.shade) b.shade.position.copy(dir).multiplyScalar(-BIAS);                                                              // 影子只在陽光移動時重畫，旗面會飄離當時的位置；代理沿光線退後，落影不變，旗面也不會被自己的舊影子遮黑
      if (!moved && !b.live) continue; b.live = moved;                                                                             // 停下來的那一幀還要再傳一次，讓動態向量歸零
      b.old.array.set(b.pos.array); if (moved) for (const p of b.parts) if (p.c.moved) this.write(b, p); b.old.needsUpdate = true; if (moved) b.pos.needsUpdate = b.nor.needsUpdate = true;
    }
  }
}

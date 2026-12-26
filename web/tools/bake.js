// 離線烘焙天空可見度體積：從上半球 160 個方向各畫一張正交深度圖，累加每個體素是否看得到天空，存成一階球諧 (RGBA8 + gzip)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { VOL } from '../src/volume.js';
import { terrain, H as ground } from '../src/terrain.js';
const { min: MIN, size: SIZE, dim: [NX, NY, NZ] } = VOL, N = 160, RES = 2048, COLS = 8, W = NX * COLS, H = NZ * NY / COLS, log = s => document.getElementById('log').textContent = s;
try {
  const r = new THREE.WebGLRenderer({ powerPreference: 'high-performance' }); r.autoClear = false; for (const e of ['EXT_color_buffer_float', 'EXT_float_blend']) if (!r.getContext().getExtension(e)) throw Error('需要 ' + e);
  const ktx = new KTX2Loader().setTranscoderPath('/basis/').detectSupport(r), cfg = await (await fetch('/models/scene.json')).json(), src = new THREE.Group(), gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); for (const n of ['base', 'base2']) src.add(...(await gl.loadAsync(`/models/${n}.glb`)).scene.children);
  const scene = new THREE.Scene(), solid = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }), leaf = {}, SKIP = /^(I_)?(Decals|Litter|Grass|Wires|SG_|GateLeaf|Boom|Manhole|Cone)/;
  const M = new THREE.Matrix4(), box = new THREE.Box3();
  src.updateMatrixWorld(true); terrain.set(await (await fetch('/models/terrain.json')).json());
  for (const n of src.children) {
    const m = /^(I_)?(.+?)(?:__L(\d))?$/.exec(n.name); if (SKIP.test(n.name) || (m[3] && m[3] !== '1')) continue; const parts = []; n.traverse(o => o.isMesh && parts.push(o));
    for (const o of parts) { const t = o.material.name; if (/^(glass|decals|net)/.test(t)) continue; let mat = solid;
      if (/^leaf_(?!stem)/.test(t)) mat = leaf[t] ??= new THREE.MeshDepthMaterial({ side: THREE.DoubleSide, map: await ktx.loadAsync(`/tex/lo/${t}.ktx2`), alphaTest: .4 });
      const L = m[1] ? cfg.instances[m[2]] ?? [] : [null]; if (!L.length) continue; const im = new THREE.InstancedMesh(o.geometry, mat, L.length); im.frustumCulled = false;
      L.forEach((v, i) => { M.identity(); if (v) M.compose(new THREE.Vector3(v[0], v[2], -v[1]), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), v[3]), new THREE.Vector3(v[4], v[6], v[5])); im.setMatrixAt(i, M.multiply(o.matrixWorld)); }); scene.add(im); }
  }
  const depth = new THREE.WebGLRenderTarget(RES, RES, { depthTexture: new THREE.DepthTexture(RES, RES, THREE.FloatType), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
  const cam = new THREE.OrthographicCamera(-80, 80, 80, -80, 1, 400), C = new THREE.Vector3(0, 6, -10), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation,
    uniforms: { t: { value: depth.depthTexture }, m: { value: new THREE.Matrix4() }, d: { value: new THREE.Vector3() }, j: { value: new THREE.Vector3() } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `uniform sampler2D t;uniform mat4 m;uniform vec3 d,j;void main(){ivec2 p=ivec2(gl_FragCoord.xy);vec3 v=vec3(p.x%${NX},(p.x/${NX})+(p.y/${NZ})*${COLS},p.y%${NZ});
      vec3 w=vec3(${MIN.map(x => x.toFixed(1))})+(v+.5+j)*vec3(${SIZE.map((s, i) => (s / [NX, NY, NZ][i]).toFixed(6))});vec3 c=(m*vec4(w,1.)).xyz*.5+.5;float s=0.;for(int i=0;i<4;i++){vec2 o=(vec2(i&1,i>>1)-.5)*.0016;s+=step(c.z-.0004,texture2D(t,c.xy+o).r)*.25;}gl_FragColor=vec4(s,s*d);}` })), qs = new THREE.Scene(), qc = new THREE.Camera(); q.frustumCulled = false; qs.add(q);
  r.setRenderTarget(acc); r.setClearColor(0, 0); r.clear(); const t0 = performance.now(), hal = (i, b) => { let f = 1, x = 0; while (i) { f /= b; x += f * (i % b); i = i / b | 0; } return x; };
  for (let i = 0; i < N; i++) {
    const y = (i + .5) / N, a = i * 2.399963, s = Math.sqrt(1 - y * y), d = new THREE.Vector3(Math.cos(a) * s, y, Math.sin(a) * s); cam.position.copy(C).addScaledVector(d, 200); cam.lookAt(C); cam.updateMatrixWorld();
    r.setRenderTarget(depth); r.clear(); r.render(scene, cam); const u = q.material.uniforms; u.m.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); u.d.value.copy(d); u.j.value.set(hal(i + 1, 2) - .5, hal(i + 1, 3) - .5, hal(i + 1, 5) - .5).multiplyScalar(.9); r.setRenderTarget(acc); r.render(qs, qc);
    if (i % 16 === 0) { log(`${i}/${N}`); await new Promise(f => setTimeout(f)); }
  }
  const f = new Float32Array(W * H * 4); r.readRenderTargetPixels(acc, 0, 0, W, H, f); const vol = new Float32Array(NX * NY * NZ * 4), at = (x, y, z) => ((z * NY + y) * NX + x) * 4;
  for (let z = 0; z < NZ; z++) for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) { const s = (((y / COLS | 0) * NZ + z) * W + (y % COLS) * NX + x) * 4, o = at(x, y, z); for (let k = 0; k < 4; k++) vol[o + k] = f[s + k] / N; }
  let bad = 0; for (let pass = 0; pass < 2; pass++) { const c = vol.slice(); for (let z = 0; z < NZ; z++) for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) { const o = at(x, y, z); if (c[o] > .015) continue; const s = [0, 0, 0, 0]; let n = 0;   // 實體內部的體素用鄰居補，避免牆面漏黑
    for (const [a, b, e] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const X = x + a, Y = y + b, Z = z + e; if (X < 0 || Y < 0 || Z < 0 || X >= NX || Y >= NY || Z >= NZ) continue; const p = at(X, Y, Z); if (c[p] > .015) { n++; for (let k = 0; k < 4; k++) s[k] += c[p + k]; } } if (n) { for (let k = 0; k < 4; k++) vol[o + k] = s[k] / n; bad++; } } }
  const out = new Uint8Array(vol.length); let mean = 0; for (let i = 0; i < vol.length; i += 4) { out[i] = Math.min(255, vol[i] * 255 + .5); mean += vol[i]; for (let k = 1; k < 4; k++) out[i + k] = Math.max(0, Math.min(255, (vol[i + k] * .5 + .5) * 255 + .5)); }
  const gz = await new Response(new Blob([out]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer(), res = await fetch('/__save-vis', { method: 'POST', body: gz }); if (!res.ok) throw Error('寫檔失敗 ' + res.status);
  const col = (x, y) => { const X = Math.round((x + 60) / .625), Z = Math.round((-y + 55) / .625); return [1, 2, 4, 8].map(h => +vol[at(X, Math.floor((ground(x, y) + h - MIN[1]) / SIZE[1] * NY), Z)].toFixed(2)); };
  log(`完成 ${(performance.now() - t0 | 0)} ms，${(gz.byteLength / 1e6).toFixed(2)} MB`); window.__bake = { ms: performance.now() - t0 | 0, bytes: gz.byteLength, mean: mean / (vol.length / 4), filled: bad, street: col(0, -18), underTree: col(27, -7), guard: col(-8, 2), drive: col(0, 12), grove: col(-35, -32) };
} catch (e) { console.error(e); log('失敗：' + e); window.__bake = { error: String(e.stack) }; }

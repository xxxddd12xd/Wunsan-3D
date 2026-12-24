import * as THREE from 'three/webgpu';
import { pass, mrt, output, uniform, positionWorld, vec2, vec3, vec4, float, mix, screenUV, renderOutput, smoothstep, dot } from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { sharpen } from 'three/addons/tsl/display/SharpenNode.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { U, initMaterials, loadTextures, setVolume } from './materials.js';
import { LodSet, sets, stat, updateLods } from './lod.js';
import { Lighting } from './light.js';

const $ = id => document.getElementById(id), q = new URLSearchParams(location.search);
const B = (x, y, z) => new THREE.Vector3(x, z, -y);            // Blender (Z-up) -> Three (Y-up)
const { clamp, lerp, smoothstep: sstep } = THREE.MathUtils, touch = matchMedia('(pointer:coarse)').matches;
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* 無痕模式 */ } } };

// ---------- 畫質 ----------
const PRESET = {
  high: { label: '高', dpr: 1.5, bias: 1.35, shadow: 4096, ao: true, taa: true, bloom: true, hi: true },
  mid: { label: '中', dpr: 1.25, bias: 1, shadow: 2048, ao: false, taa: true, bloom: true, hi: true },
  low: { label: '低', dpr: 1, bias: .6, shadow: 2048, ao: false, taa: false, bloom: false, hi: false },
};
let quality = [q.get('q'), store.get('q')].find(k => k in PRESET) ?? (touch ? 'low' : 'high'), P = PRESET[quality], scale = 1;

const renderer = new THREE.WebGPURenderer({ canvas: $('c'), antialias: false, powerPreference: 'high-performance', forceWebGL: q.has('webgl') });
renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.info.autoReset = false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(52, 1, .15, 1500), orbit = new OrbitControls(camera, renderer.domElement);
Object.assign(orbit, { enableDamping: true, dampingFactor: .08, maxPolarAngle: 1.62, minDistance: 1.5, maxDistance: 160 });
const light = new Lighting(renderer, scene, P.shadow, B);

// ---------- 後製：GTAO -> TRAA -> Bloom -> 銳化/調色 ----------
const vp = uniform(new THREE.Matrix4()), pvp = uniform(new THREE.Matrix4()); let pipe, scenePass, aoPass;
const ndc = m => { const c = m.mul(vec4(positionWorld, 1)); return c.xy.div(c.w); };
// 連目前看不到的 LOD 也先編譯，避免第一次切換時卡頓 (compileAsync 會同步收集可見物件，收集完立即還原)
function compileAll(p) { const off = []; for (const s of sets.values()) for (const L of s.lods) for (const m of L?.meshes ?? []) if (!m.visible) { m.visible = true; m.count = 1; off.push(m); } const c = p.compileAsync(renderer); for (const m of off) { m.visible = false; m.count = 0; } return c; }
let job = 0;
async function buildPipeline() {                                  // 新管線編譯完才換上，切換畫質不卡頓
  const id = ++job, old = [pipe, aoPass, scenePass]; let aoPass_ = null;
  const scenePass_ = pass(scene, camera, { samples: P.taa ? 0 : 4 }); let c;
  if (P.taa) scenePass_.setMRT(mrt({ output, velocity: ndc(vp).sub(ndc(pvp)) }));
  c = scenePass_.getTextureNode('output');
  if (P.ao) { aoPass_ = ao(scenePass_.getTextureNode('depth'), null, camera); aoPass_.resolutionScale = .5; aoPass_.useTemporalFiltering = true; aoPass_.radius.value = .55; aoPass_.thickness.value = .6; aoPass_.samples.value = 12; c = vec4(c.rgb.mul(mix(1, aoPass_.getTextureNode().sample(screenUV).r, .8)), c.a); }
  if (P.taa) c = traa(c, scenePass_.getTextureNode('depth'), scenePass_.getTextureNode('velocity'), camera);
  let o = c.rgb; if (P.bloom) o = o.add(bloom(c, .10, .55, 2.4).rgb);
  const v = screenUV.sub(.5); o = o.mul(float(1).sub(dot(v, v).mul(.42)));
  const lum = dot(o, vec3(.2126, .7152, .0722)); o = mix(vec3(lum), o, 1.16).max(0);
  const pipe_ = new THREE.RenderPipeline(renderer); pipe_.outputColorTransform = false; let out = renderOutput(vec4(o, 1), THREE.AgXToneMapping, THREE.SRGBColorSpace);
  out = vec4(mix(out.rgb, smoothstep(0, 1, out.rgb), .55), 1); if (P.taa) out = sharpen(out, .35); pipe_.outputNode = out;
  await compileAll(scenePass_); if (id !== job) { pipe_.dispose(); aoPass_?.dispose(); scenePass_.dispose(); return; }
  pipe = pipe_; aoPass = aoPass_; scenePass = scenePass_; old.forEach(o => o?.dispose?.());
}

// ---------- 時間 ----------
let hour = 9.5;
function setTime(h, bake = true) { hour = h; light.setTime(h, bake); $('clock').textContent = `${String(Math.floor(h + 1e-6)).padStart(2, '0')}:${String(Math.floor((h + 1e-6) % 1 * 60)).padStart(2, '0')}`; }

// ---------- 伸縮門：與 Blender 腳本相同的連桿公式 ----------
const SG = { n: 26, x: 4.62, y: 1.3, w: .24, L: .52, min: 1.3, photo: 5.2, max: 9.0, span: 5.2 }, headHome = 4.62 - 5.2 - .16;
const M4 = new THREE.Matrix4(), QT = new THREE.Quaternion(), ONE = new THREE.Vector3(1, 1, 1), ZAX = new THREE.Vector3(0, 0, 1);
const touched = (...n) => { for (const k of n) sets.get(k).syncShadow(); light.redraw(); };
function layoutGate(span) {
  SG.span = span; const d = span / SG.n, a = Math.asin(d / SG.L), A = sets.get('SG_Arch'), C = sets.get('SG_Brace');
  for (let i = 0; i <= SG.n; i++) A.setMatrix(i, M4.makeTranslation(B(SG.x - i * d, SG.y, 0)));
  for (let i = 0, j = 0; i < SG.n; i++) for (let k = 0; k < 8; k++, j++) { const s = k & 1 ? 1 : -1, y = SG.y + (k & 4 ? SG.w : -SG.w) + .03 * s; C.setMatrix(j, M4.compose(B(SG.x - (i + .5) * d, y, k & 2 ? .46 : 1.02), QT.setFromAxisAngle(ZAX, -s * a), ONE)); }
  sets.get('SG_Head').setMatrix(0, M4.makeTranslation(SG.x - span - .16 - headHome, 0, 0)); touched('SG_Arch', 'SG_Brace', 'SG_Head');
}

// ---------- 動畫 ----------
const tweens = new Map(), tween = (key, from, to, dur, fn) => tweens.set(key, { from, to, dur, fn, t: 0 });
function stepTweens(dt) { for (const [k, w] of tweens) { w.t = Math.min(1, w.t + dt / w.dur); const e = w.t < .5 ? 4 * w.t ** 3 : 1 - (-2 * w.t + 2) ** 3 / 2; w.fn(lerp(w.from, w.to, e)); if (w.t >= 1) tweens.delete(k); } }
let gateOpen = true, boomUp = true, boomA = 0; const doors = {};
function toggleGate() { gateOpen = !gateOpen; const to = gateOpen ? SG.photo : SG.max; tween('gate', SG.span, to, 1 + Math.abs(to - SG.span) * .6, layoutGate); sync(); }
const HINGE = B(-4.59, -.48, 1), RZ = new THREE.Matrix4();
function setBoom(a) { boomA = a; sets.get('Boom_Arm').setMatrix(0, M4.makeTranslation(HINGE).multiply(RZ.makeRotationZ(a)).multiply(new THREE.Matrix4().makeTranslation(-HINGE.x, -HINGE.y, -HINGE.z))); touched('Boom_Arm'); }
function toggleBoom() { boomUp = !boomUp; tween('boom', boomA, boomUp ? 0 : -Math.PI / 2, 2, setBoom); sync(); }
function setDoor(d, a) { d.a = a; d.leaves.forEach(l => { const s = l.r ? Math.PI - a : a; sets.get('GateLeaf').setMatrix(l.i, M4.compose(B(l.x, l.y, 0), QT.setFromAxisAngle(new THREE.Vector3(0, 1, 0), s), ONE)); }); }
function toggleDoor(id) { const d = doors[id]; d.open = !d.open; tween(id, d.a, d.open ? 1.4 : 0, 1.6, a => { setDoor(d, a); touched('GateLeaf'); }); }
function sync() {
  $('gate').textContent = gateOpen ? '關閉伸縮門' : '打開伸縮門'; $('boom').textContent = boomUp ? '放下柵欄' : '升起柵欄'; $('quality').textContent = `畫質：${P.label}`;
  $('walk').setAttribute('aria-pressed', walking); $('stick').hidden = !(walking && touch); $('info').setAttribute('aria-pressed', !$('stats').hidden); $('lodview').setAttribute('aria-pressed', U.debug.value > 0);
  $('hint').textContent = walking ? 'WASD／方向鍵移動，Shift 快走，拖曳轉頭，Esc 離開' : '拖曳旋轉，滾輪縮放，右鍵平移，可點擊各扇門';
}

// ---------- 視角（0~8 對應參考照片，9 以後對應街景與空拍圖） ----------
const VIEWS = [
  ['正面', [.1, -21, 1.75], [.1, 0, 4.4]], ['斜角', [.6, -12.5, 1.6], [-.4, 3, 4.2]], ['立柱', [.4, -6.4, 1.6], [6.2, 1.6, 4.4]], ['警衛室', [-3.6, -7.2, 1.6], [-7.7, 1, 2.9]],
  ['入口', [-1.2, -4, 1.6], [-.5, 12, 3.4]], ['左側門', [-11.4, -5.6, 1.6], [-18, 5, 4.0]], ['人行道', [9.5, -21, 1.7], [18, 0, 5.6]], ['校內回望', [-.4, 28, 2.7], [0, 0, 5.4]], ['鳥瞰', [30, -46, 30], [-3, 8, 2]],
  ['公園路往西', [-16, -15.2, 2.3], [30, -20, 3.6]], ['公園路往東', [30, -22.5, 2.3], [-20, -17.5, 4]], ['對街', [-1.4, -8, 1.8], [-.4, -60, 5]], ['空拍', [-4, 14, 150], [-4, 14.2, 0]],
];
let active = -1;
function setView(i, instant) {
  if (walking) setWalk(false);
  const [, p, t] = VIEWS[i], p1 = B(...p), t1 = B(...t), p0 = camera.position.clone(), t0 = orbit.target.clone(); active = i;
  [...$('views').children].forEach((b, k) => b.setAttribute('aria-pressed', k === i));
  const go = e => { camera.position.lerpVectors(p0, p1, e); if (e > 0 && e < 1) camera.position.y += Math.sin(e * Math.PI) * Math.min(9, p0.distanceTo(p1) * .22); orbit.target.lerpVectors(t0, t1, e); camera.lookAt(orbit.target); };
  if (instant) { tweens.delete('cam'); go(1); } else tween('cam', 0, 1, 2, go);
}
VIEWS.forEach(([n], i) => { const b = document.createElement('button'); b.textContent = n; b.onclick = () => setView(i); $('views').append(b); });

// ---------- 步行模式 ----------
let walking = false, yaw = 0, pitch = 0; const keys = new Set(), joy = { x: 0, y: 0 }, trunks = [];
const groundZ = (x, y) => sstep(y, 5, 40) + ((x > 7 && y > -10.5 && y < .4) || (x < -20 && y > -10.5 && y < -3) || (x < -6 && y < -27) || (x > 5 && y < -37.2) ? .11 : 0);
// 障礙物 [x0,x1,y0,y1]（Blender 平面座標）
const SOLID = [[4.35, 6.95, 0, 2.6], [-11.2, -4.8, -.4, 4.8], [-4.8, -4.4, -.5, 0], [9.95, 10.37, .4, 2.3], [13.37, 13.79, .4, 2.3], [-17.96, -17.54, 1.7, 3.5], [-14.54, -14.12, 1.7, 3.5], [-11.12, -10.7, 1.7, 3.5],
  [14.2, 23.6, -3.4, 2.7], [23.5, 200, -3.4, -2.9], [-28, -18.5, -2.7, 5.7], [-200, -28, -3.4, -2.9], [-47.4, -14.2, 9.6, 22], [-68, -12.5, 27, 58], [17, 114, 26, 43], [18, 110, 60, 72], [22, 45, 72, 118], [11, 200, -120, -39.8], [-120, -9.2, -31, -30.4], [-104, -20, -150, -84], [-27.6, -22.6, -8.9, -7.8]];
const blocked = (x, y) => {
  const r = .3, hit = (a, b, c, d) => x > a - r && x < b + r && y > c - r && y < d + r;
  if (Math.abs(x) > 105 || y < -92 || y > 122 || Math.hypot(x + 2.4, y - 58.5) < 4.7) return true;
  if (SOLID.some(s => hit(...s)) || hit(SG.x - SG.span - .3, 4.4, 1.0, 1.6) || trunks.some(t => Math.hypot(x - t[0], y - t[1]) < t[2])) return true;
  if (!boomUp && hit(-4.6, -.6, -.55, -.4)) return true;
  return Object.values(doors).some(d => !d.open && hit(d.x0, d.x1, d.y - .05, d.y + .05));
};
function setWalk(on) {
  walking = on; orbit.enabled = !on; keys.clear();
  if (on) {
    tweens.delete('cam'); active = -1; [...$('views').children].forEach(b => b.setAttribute('aria-pressed', false));
    let x = camera.position.x, y = -camera.position.z; if (blocked(x, y) || camera.position.y > 4) { x = -2.4; y = -9; camera.lookAt(B(-1, 6, 3)); }
    const e = new THREE.Euler().setFromQuaternion(camera.quaternion, 'YXZ'); yaw = e.y; pitch = clamp(e.x, -1.2, 1.2); camera.position.copy(B(x, y, groundZ(x, y) + 1.65));
  } else orbit.target.copy(camera.position).add(camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(8));
  sync();
}
function stepWalk(dt) {
  const k = (...a) => a.some(c => keys.has(c)) ? 1 : 0; yaw -= (k('KeyE') - k('KeyQ')) * dt * 1.6;
  let f = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown') - joy.y, s = k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft') + joy.x; const l = Math.hypot(f, s); if (l > 1) { f /= l; s /= l; }
  const v = (k('ShiftLeft', 'ShiftRight') ? 6.5 : 3) * dt, dx = (-Math.sin(yaw) * f + Math.cos(yaw) * s) * v, dy = (Math.cos(yaw) * f + Math.sin(yaw) * s) * v;
  let x = camera.position.x, y = -camera.position.z; const stuck = blocked(x, y); if (stuck || !blocked(x + dx, y)) x += dx; if (stuck || !blocked(x, y + dy)) y += dy;
  camera.position.set(x, lerp(camera.position.y, groundZ(x, y) + 1.65, Math.min(1, dt * 10)), -y); camera.rotation.set(pitch, yaw, 0, 'YXZ');
}
addEventListener('keydown', e => { if (e.code === 'Escape' && walking) return setWalk(false); if (walking && /^(Arrow|Key[WASDQE])/.test(e.code) && !e.ctrlKey && !e.metaKey) { keys.add(e.code); e.preventDefault(); } if (e.key === 'Shift') keys.add(e.code); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());

// ---------- 點擊：以包圍盒判定，不對高面數模型做射線檢測 ----------
const ray = new THREE.Raycaster(), hb = new THREE.Box3(), hv = new THREE.Vector3(); let down = null;
const HITS = [
  () => [hb.set(B(SG.x - SG.span - .32, 1.62, 0), B(SG.x, .98, 1.8)), toggleGate], () => [hb.set(B(-4.9, .05, 0), B(-4.3, -.55, 1.3)), toggleBoom],
  () => [boomUp ? hb.set(B(-4.75, -.4, 1), B(-4.45, -.56, 4.9)) : hb.set(B(-4.6, -.38, .85), B(-.7, -.58, 1.15)), toggleBoom],
];
function pick(e) {
  ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), camera); let best = 60, act;
  for (const f of [...HITS, ...Object.entries(doors).map(([id, d]) => () => [hb.set(B(d.x0, d.y + (d.open ? 1.4 : .08), 0), B(d.x1, d.y - .08, 1.8)), () => toggleDoor(id)])]) {
    const [b, a] = f(); b.set(b.min.clone().min(b.max), b.min.clone().max(b.max)); const h = ray.ray.intersectBox(b, hv), l = h ? h.distanceTo(ray.ray.origin) : 1e9; if (l < best) { best = l; act = a; }
  } return act;
}
const cv = renderer.domElement;
cv.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, px: e.clientX, py: e.clientY, id: e.pointerId }; if (!walking) tweens.delete('cam'); });
cv.addEventListener('pointermove', e => {
  if (down && walking && down.id === e.pointerId) { yaw += (e.clientX - down.px) * .0032; pitch = clamp(pitch + (e.clientY - down.py) * .0032, -1.3, 1.3); down.px = e.clientX; down.py = e.clientY; }
  if (!down && !touch && app.ready) cv.classList.toggle('hot', !!pick(e));
});
addEventListener('pointerup', e => { if (down && e.target === cv && app.ready && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5) pick(e)?.(); down = null; });
addEventListener('pointercancel', () => down = null);
{ const st = $('stick'), nub = st.firstElementChild, mv = e => { const r = st.getBoundingClientRect(); let x = (e.clientX - r.left) / 56 - 1, y = (e.clientY - r.top) / 56 - 1; const l = Math.max(1, Math.hypot(x, y)); joy.x = x / l; joy.y = y / l; nub.style.transform = `translate(${joy.x * 34}px,${joy.y * 34}px)`; };
  st.onpointerdown = e => { st.setPointerCapture(e.pointerId); mv(e); }; st.onpointermove = e => st.hasPointerCapture(e.pointerId) && mv(e); st.onpointerup = st.onpointercancel = () => { joy.x = joy.y = 0; nub.style.transform = ''; }; }
$('gate').onclick = toggleGate; $('boom').onclick = toggleBoom; $('walk').onclick = () => { setWalk(!walking); $('walk').blur(); };
$('info').onclick = () => { $('stats').hidden = !$('stats').hidden; sync(); }; $('lodview').onclick = () => { U.debug.value = U.debug.value ? 0 : 1; sync(); };
$('quality').onclick = () => { const k = Object.keys(PRESET); setQuality(k[(k.indexOf(quality) + 1) % 3]); };
async function setQuality(k) { quality = k; P = PRESET[k]; store.set('q', k); scale = 1; sync(); await buildPipeline(); resize(); updateLods(camera, P.bias, 0, true); if (P.hi) loadHi(); }
let bakeT; $('time').oninput = e => { setTime(+e.target.value, false); clearTimeout(bakeT); bakeT = setTimeout(() => setTime(hour), 120); };

// ---------- 載入：base (L1/L2 + 小圖) 先顯示，detail (L0) 與大圖背景串流 ----------
const NEAR = new THREE.Box3(B(-42, 46, -1), B(42, -42, 40)), FAR = new THREE.Box3(B(-112, 112, -1), B(112, -112, 60)); for (const b of [NEAR, FAR]) { const a = b.min.clone(), c = b.max.clone(); b.min.copy(a).min(c); b.max.copy(a).max(c); }
const caster = s => /^(Building|Hospital|Garage|Campus)/.test(s.name) ? FAR : NEAR;   // 低角度陽光下，遠處高樓的影子也會落到校門
const ktx = new KTX2Loader().setTranscoderPath('./basis/'), gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); let hiDone = false;
const progress = {}; const bar = (k, v) => { progress[k] = v; $('bar').value = Object.values(progress).reduce((a, b) => a + b, 0) / 4; };
async function loadHi() { if (hiDone) return; hiDone = true; await loadTextures(ktx, 'hi'); app.hi = true; }
function ingest(root) { for (const n of [...root.children]) { const m = /^(?:I_)?(.+?)(?:__L(\d))?$/.exec(n.name); (sets.get(m[1]) ?? new LodSet(m[1])).addLod(+(m[2] ?? 0), n); } }
async function boot() {
  await renderer.init(); ktx.detectSupport(renderer); app.backend = renderer.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL2';
  const json = u => fetch(u).then(r => { if (!r.ok) throw Error(u + ' ' + r.status); return r.json(); });
  const [cfg, index, base] = await Promise.all([json('./models/scene.json'), json('./tex/index.json'), gltf.loadAsync('./models/base.glb', e => e.total && bar('glb', e.loaded / e.total * 2)), light.load(() => bar('sky', (progress.sky ?? 0) + .25))]);
  initMaterials(index, cfg.palette, cfg.paletteNames); ingest(base.scene);
  for (const [n, list] of Object.entries(cfg.instances)) { const s = sets.get(n); if (!s) continue; for (const [x, y, z, r, a, b, c] of list) s.add(new THREE.Matrix4().compose(B(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r), new THREE.Vector3(a, c, b))); if (/^(Rain|Terminalia)/.test(n)) for (const i of list) trunks.push([i[0], i[1], .62 * i[4]]); }
  for (let i = 0; i <= SG.n; i++) sets.get('SG_Arch').add(); for (let i = 0; i < SG.n * 8; i++) sets.get('SG_Brace').add();
  cfg.sideGates.forEach((g, i) => { const id = g.name.slice(0, -2), d = doors[id] ??= { a: 0, open: false, leaves: [], y: g.y }; d.leaves.push({ i, x: g.x, y: g.y, r: g.r > 1 }); d[g.r > 1 ? 'x1' : 'x0'] = g.x; sets.get('GateLeaf').add(); });
  for (const s of sets.values()) { if (!s.items.length && !/^(SG_Arch|SG_Brace|GateLeaf)$/.test(s.name)) s.add(); for (let l = 0; l < 3; l++) s.build(scene, l); s.buildShadow(scene, 2, 1, FAR); s.buildShadow(scene, 1, 1, caster(s)); }
  for (const d of Object.values(doors)) setDoor(d, 0); layoutGate(SG.photo);
  light.lamps([...cfg.lamps.map(([x, y, z]) => [B(x, y - .4, z + 3.5), 15, 0xffdfae, 26]), [B(-8, 1.6, 2.95), 7, 0xfff0d6, 12], [B(4.75, -2.2, .9), 9, 0xffcf96, 9], [B(6.55, -2.2, .9), 9, 0xffcf96, 9], ...cfg.poles.slice(0, 6).map(([x, y]) => [B(x, y - 2.5, 7.9), 36, 0xffd2a0, 260])]);
  await loadTextures(ktx, 'lo', v => bar('tex', (progress.tex ?? 0) + v));
  try { const r = await fetch('./models/vis.bin'); if (r.ok) { const b = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); if (b.length === 192 * 32 * 144 * 4) setVolume(b); } } catch (e) { console.warn('沒有天空可見度資料', e); }
  resize(); const h = clamp(+q.get('time') || 9.5, 5, 21); $('time').value = h; setTime(h); setView(clamp(+q.get('view') || 0, 0, VIEWS.length - 1), true); if (q.has('lod')) U.debug.value = 1; if (q.has('stats')) $('stats').hidden = false; sync();
  $('loadmsg').textContent = '編譯材質中…'; updateLods(camera, P.bias, 0, true); await buildPipeline();
  renderer.setAnimationLoop(frame); $('ui').hidden = false; $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 700); app.ready = true;
  const det = await gltf.loadAsync('./models/detail.glb'); ingest(det.scene);
  for (const s of sets.values()) if (s.lods[0] && !s.lods[0].meshes.length) { s.build(scene, 0); await new Promise(r => setTimeout(r)); }
  await compileAll(scenePass); for (const s of sets.values()) s.buildShadow(scene, 1, 0, caster(s)); light.redraw(); app.detail = true; if (P.hi) await loadHi();
}
function resize() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, P.dpr) * scale); renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w / h < 1.25 ? Math.min(82, THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(.4538) * 1.25 / (w / h)))) : 52; camera.updateProjectionMatrix(); }
addEventListener('resize', resize);

// ---------- 主迴圈 ----------
const timer = new THREE.Timer(); let acc = 0, frames = 0, slow = 0, fast = 0, fps = 60;
function frame(t) {
  timer.update(t); const raw = timer.getDelta(), dt = Math.min(.1, raw); U.time.value += dt; U.frame.value = (U.frame.value + 1) % 64; stepTweens(dt);
  if (walking) stepWalk(dt); else if (!tweens.has('cam')) { orbit.update(); if (camera.position.y < .4) camera.position.y = .4; }
  updateLods(camera, P.bias, dt); pvp.value.copy(vp.value); vp.value.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); light.sky.position.copy(camera.position); light.haze(camera.position.y);
  renderer.info.reset(); pipe.render(); app.frames++; acc += raw; frames++;
  if (acc >= .5) {                                               // 動態解析度：掉幀就降，有餘裕再升
    fps = frames / acc; acc = frames = 0; if (!q.has('fixed')) { slow = fps < 42 ? slow + 1 : 0; fast = fps > 57 ? fast + 1 : 0; const s = slow >= 3 ? Math.max(.55, scale - .1) : fast >= 10 ? Math.min(1, scale + .1) : scale; if (s !== scale) { scale = s; slow = fast = 0; resize(); } }
    if (!$('stats').hidden) { const f = n => Math.round(n).toLocaleString('en-US'); $('stats').textContent = `${app.backend}　${Math.round(fps)} fps　解析度 ${Math.round(renderer.getPixelRatio() * 100)}%\n三角面 ${f(stat.tris)}（不用 LOD：${f(stat.full)}）\ndraw calls ${stat.calls}　物件 ${f(stat.shown)} / ${f(stat.total)}${app.detail ? '' : '\n高模串流中…'}`; }
  }
}
const app = window.__app = { ready: false, detail: false, hi: false, frames: 0, setView, setTime, toggleGate, toggleBoom, toggleDoor, setWalk, setQuality, doors, SG, camera, orbit, renderer, keys, scene, light, U, stat, sets, get fps() { return fps; }, get quality() { return quality; }, get boomA() { return boomA; } };
sync(); boot().catch(e => { console.error(e); app.error = String(e?.stack ?? e); $('loadmsg').textContent = location.protocol === 'file:' ? '請用 start.bat 或網頁伺服器開啟，不要直接雙擊 index.html。' : '載入失敗，請重新整理；若仍失敗，請更新瀏覽器或顯示卡驅動程式。'; });

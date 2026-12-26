import * as THREE from 'three/webgpu';
import { pass, mrt, output, positionWorld, vec2, vec3, vec4, float, mix, screenUV, renderOutput, smoothstep, dot, Fn } from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { sharpen } from 'three/addons/tsl/display/SharpenNode.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { U, shared, initGround, initMaterials, initBirds, loadTextures, setVolume } from './materials.js';
import { LodSet, sets, stat, updateLods } from './lod.js';
import { releaseUploaded } from './memory.js';
import { Lighting } from './light.js';
import { initClassrooms } from './classroom.js';
import { TrafficSim } from './traffic/sim.js';
import { VehicleView, SignalView } from './traffic/view.js';
import { Sound } from './audio/index.js';
import { BirdSim } from './birds/sim.js';
import { BirdView } from './birds/view.js';
import { ClothSim } from './cloth/sim.js';
import { ClothView } from './cloth/view.js';
import { SOLID, FLOORS, GYM, active, floorZ, inside, edgeName, clampOrbit, clampFly } from './bounds.js';
import { terrain, H } from './terrain.js';

const $ = id => document.getElementById(id), q = new URLSearchParams(location.search);
const B = (x, y, z) => new THREE.Vector3(x, z, -y);            // Blender (Z-up) -> Three (Y-up)
const { clamp, lerp, smoothstep: sstep } = THREE.MathUtils, touch = matchMedia('(pointer:coarse)').matches;
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* 無痕模式 */ } } };

// ---------- 畫質 ----------
const PRESET = {
  high: { label: '高', dpr: 1.5, bias: 1.35, shadow: 4096, ao: true, taa: true, bloom: true, hi: true },
  mid: { label: '中', dpr: 1.25, bias: 1, shadow: 2048, ao: false, taa: true, bloom: true, hi: true },
  low: { label: '低', dpr: 1, bias: .6, shadow: 2048, ao: false, taa: false, bloom: false, hi: false },      // hi=false：不載入 2K 貼圖與近距高模 (detail*.glb)
};
let quality = [q.get('q'), store.get('q')].find(k => k in PRESET) ?? (touch ? 'low' : 'high'), P = PRESET[quality], scale = 1;

const renderer = new THREE.WebGPURenderer({ canvas: $('c'), antialias: false, powerPreference: 'high-performance', forceWebGL: q.has('webgl'), reversedDepthBuffer: true });      // 反向深度：遠近精度一致，遠處門窗、標線不會 z-fighting
renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.info.autoReset = false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(52, 1, .15, 1500), orbit = new OrbitControls(camera, renderer.domElement);
Object.assign(orbit, { enableDamping: true, dampingFactor: .08, maxPolarAngle: 1.95, minDistance: 1.5, maxDistance: 160 });
const light = new Lighting(renderer, scene, P.shadow, B);

// ---------- 後製：GTAO -> TRAA -> Bloom -> 銳化/調色 ----------
const vp = shared(new THREE.Matrix4()), pvp = shared(new THREE.Matrix4()); let pipe, scenePass, aoPass;
const ndc = (m, p = vec4(positionWorld, 1)) => { const c = m.mul(p); return c.xy.div(c.w); };
const velocity = Fn(b => ndc(vp).sub(ndc(pvp, b.material.userData.prevWorld)))();      // 靜態物只有相機在動；車輛另外提供上一幀的世界座標
// 連目前看不到的 LOD 也先編譯，避免第一次切換時卡頓 (compileAsync 會同步收集可見物件，收集完立即還原)
function compileAll(p) { const off = []; for (const s of sets.values()) for (const L of s.lods) for (const m of L?.meshes ?? []) if (!m.visible) { m.visible = true; m.count = 1; off.push(m); } const c = p.compileAsync(renderer); for (const m of off) { m.visible = false; m.count = 0; } return c; }
let job = 0;
async function buildPipeline() {                                  // 新管線編譯完才換上，切換畫質不卡頓
  const id = ++job, old = [pipe, aoPass, scenePass]; let aoPass_ = null;
  const scenePass_ = pass(scene, camera, { samples: P.taa ? 0 : 4 }); let c;
  if (P.taa) scenePass_.setMRT(mrt({ output, velocity }));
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
const time0 = parseFloat(q.get('time')), hour0 = Number.isFinite(time0) ? clamp(time0, 0, 24) : 9.5, FLOW = 24 / 300; let hour = hour0, flow = q.has('flow'), held = false, beat = 0;      // FLOW：自動流動時，現實 1 秒前進的時數（5 分鐘走完 24 小時）；held：正在拖曳時間軸
function setTime(h, bake = true, far = true) { hour = h; light.setTime(h, bake, far); $('clock').textContent = `${String(Math.floor(h + 1e-6)).padStart(2, '0')}:${String(Math.floor((h + 1e-6) % 1 * 60)).padStart(2, '0')}`; }
/** 時間自動流動：太陽每幀移動；環境光與全區陰影較耗時，輪流隔幾幀更新 */
function stepTime(dt) { if (!flow || held) return; beat++; setTime((hour + dt * FLOW) % 24, beat % 4 === 0, beat % 4 === 2); $('time').value = hour; }
function setFlow(on) { flow = on; if (!on) setTime(hour); sync(); }

// ---------- 伸縮門：與 Blender 腳本相同的連桿公式 ----------
const SG = { n: 26, x: 4.62, y: 1.3, w: .24, L: .52, min: 1.3, photo: 5.2, max: 9.0, span: 5.2 }, headHome = 4.62 - 5.2 - .16;
const M4 = new THREE.Matrix4(), QT = new THREE.Quaternion(), ONE = new THREE.Vector3(1, 1, 1), ZAX = new THREE.Vector3(0, 0, 1);
const touched = (...n) => { for (const k of n) sets.get(k).syncShadow(); light.redraw(); };
function layoutGate(span) {
  SG.span = span; const d = span / SG.n, a = Math.asin(d / SG.L), A = sets.get('SG_Arch'), C = sets.get('SG_Brace');
  for (let i = 0; i <= SG.n; i++) A.setMatrix(i, M4.makeTranslation(B(SG.x - i * d, SG.y, terrain.gate)));
  for (let i = 0, j = 0; i < SG.n; i++) for (let k = 0; k < 8; k++, j++) { const s = k & 1 ? 1 : -1, y = SG.y + (k & 4 ? SG.w : -SG.w) + .03 * s; C.setMatrix(j, M4.compose(B(SG.x - (i + .5) * d, y, (k & 2 ? .46 : 1.02) + terrain.gate), QT.setFromAxisAngle(ZAX, -s * a), ONE)); }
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
function setDoor(d, a) { d.a = a; d.leaves.forEach(l => { const s = l.r ? Math.PI - a : a; sets.get('GateLeaf').setMatrix(l.i, M4.compose(B(l.x, l.y, terrain.gate), QT.setFromAxisAngle(new THREE.Vector3(0, 1, 0), s), ONE)); }); }
function toggleDoor(id) { const d = doors[id]; d.open = !d.open; tween(id, d.a, d.open ? 1.4 : 0, 1.6, a => { setDoor(d, a); touched('GateLeaf'); }); }
function sync() {
  $('gate').textContent = gateOpen ? '關閉伸縮門' : '打開伸縮門'; $('boom').textContent = boomUp ? '放下柵欄' : '升起柵欄'; $('quality').textContent = `畫質：${P.label}`;
  $('walk').setAttribute('aria-pressed', walking); $('fly').setAttribute('aria-pressed', flying); $('stick').hidden = !((walking || flying) && touch); $('info').setAttribute('aria-pressed', !$('stats').hidden); $('lodview').setAttribute('aria-pressed', U.debug.value > 0);
  $('follow').setAttribute('aria-pressed', follow); $('flow').setAttribute('aria-pressed', flow);
  const s = sound.state, on = s === 'on' || s === 'loading'; $('sound').textContent = `聲音：${{ on: '開', loading: '準備中…', error: '無法播放', off: '關' }[s]}`; $('sound').setAttribute('aria-pressed', on); $('volrow').hidden = !on; $('bell').disabled = s !== 'on';
  $('aim').hidden = !(walking && locked());
  $('hint').textContent = touch && (walking || flying) ? '搖桿移動，拖曳轉頭' : walking ? `WASD／方向鍵移動，Shift 快走，${locked() ? '滑鼠轉向，點擊準星處的門可開關，Esc 放開滑鼠' : '點擊畫面用滑鼠轉向，Esc 離開'}` : flying ? `WASD 飛行，E／Q 升降，Shift 加速，${locked() ? '滑鼠轉向，Esc 放開滑鼠' : '點擊畫面用滑鼠轉向，Esc 離開'}` : '拖曳旋轉，滾輪縮放，右鍵平移，可點擊各扇門';
}

// ---------- 視角。介面只有「回到入口」(0)，其餘供網址參數 ?view= 與參考照片比對（0~8 對應照片，9 以後對應街景與空拍圖）。高度為離地高；20 m 以上視為空中，不隨地形 ----------
const VIEWS = [
  ['正面', [.1, -21, 1.75], [.1, 0, 4.4]], ['斜角', [.6, -12.5, 1.6], [-.4, 3, 4.2]], ['立柱', [.4, -6.4, 1.6], [6.2, 1.6, 4.4]], ['警衛室', [-3.6, -7.2, 1.6], [-7.7, 1, 2.9]],
  ['入口', [-1.2, -4, 1.6], [-.5, 12, 3.4]], ['左側門', [-11.4, -5.6, 1.6], [-18, 5, 4.0]], ['人行道', [9.5, -21, 1.7], [18, 0, 5.6]], ['校內回望', [-.4, 28, 1.95], [0, 0, 5.4]], ['鳥瞰', [30, -46, 30], [-3, 8, 2]],
  ['公園路往西', [-16, -15.2, 2.3], [30, -20, 3.6]], ['公園路往東', [30, -22.5, 2.3], [-20, -17.5, 4]], ['對街', [-1.4, -8, 1.8], [-.4, -60, 5]], ['空拍', [-4, 14, 150], [-4, 14.2, 0]],
  ['公車站', [-24.6, -16.6, 1.7], [-26.4, -7, 1.7]], ['榜單看板', [34.3, -11.9, 1.75], [34.4, -3.4, 2.0]], ['計程車招呼站', [23.2, -36.4, 1.7], [23.6, -31.6, 1.5]], ['長庚停車場', [3.4, -39, 1.7], [15, -57, 6.4]],
  ['往東-宿舍', [-46, -20, 2.3], [-38, 10, 6]], ['往東-中段', [-46, -17.2, 2.3], [-80, -17.35, 2.3]], ['往東-學校後門', [-78, -14.6, 2.3], [-71.6, -4, 2.9]], ['往東-向西回看', [-80, -16, 2.3], [0, -19, 3]],
  ['往東-鳥瞰', [-40, -70, 55], [-80, -12, 0]],
  ['國中部', [8, 13.5, 1.7], [30, 28.6, 5.6]], ['國中部-涼亭', [40.5, 11.5, 1.8], [50.4, 20.6, 3.4]], ['往西-大排', [128, -13.6, 2.3], [172, -24, 3.4]], ['往西-尾段正修', [176, -20.4, 2.4], [204, -20.9, 6.4]], ['往西-向東回看', [196, -20.6, 2.6], [160, -17.6, 2.8]],
  ['活動中心', [-5.7, 50.2, 1.7], [-19.1, 40.4, 3.3]], ['活動中心室內', [-28.4, 42.5, 1.65], [-61.5, 42.5, 3.4]], ['排球場', [3.6, 101.5, 1.6], [-15.5, 60, 4.1]], ['田徑場', [-34, 60, 12.5], [-23, 136, 2]], ['教學大樓', [4.6, 73.5, 1.7], [26, 90, 11]], ['國中部天橋', [24.5, 55.4, 1.7], [54.5, 65.15, 9.8]], ['校舍群-鳥瞰', [22, 30, 34], [66, 64, 2.2]], ['操場空拍', [16, 12, 46], [-2, 96, 6]], ['操場空拍-向北', [-29.6, 166.4, 13], [-15, 108.2, 10.4]],
  ['國中部教室', [27.6, 33.9, 1.5], [35.2, 35.3, 1.48]], ['國中部教室-走廊', [31.4, 26.6, 1.6], [34.2, 31.6, 1.35]], ['國中部教室-回望', [33.9, 31.4, 1.7], [27.4, 34.0, 1.2]],
  ['長庚停車場入口', [-3, -87, 2.3], [22, -84.5, 7.5]], ['長庚-天橋與兒童大樓', [2, -148, 2.3], [1, -108, 8]], ['長庚兒童大樓', [1, -58, 2.3], [-30, -82, 16]], ['長庚復健大樓', [56, -34, 2.4], [88, -66, 15]], ['長庚排水溝', [60, -35.6, 2.4], [26, -44, .6]], ['長庚-鳥瞰', [40, -10, 100], [36, -84, 0]],
  ['南棟教室', [60.3, 66.7, 1.5], [67.6, 68.4, 1.48]], ['南棟教室-走廊', [62.6, 60.5, 1.6], [66.8, 62.2, 1.4]], ['南棟教室-窗外', [30.5, 55.2, 1.7], [36.5, 62, 2.2]],
  ['長庚停車場側門轉角', [-3, -26.5, 2.4], [8.6, -44, 2.4]], ['長庚兒童大樓轉角', [1.5, -24, 2.4], [-12, -36, 1.7]], ['YouBike 站前側溝', [-56, -14.2, 1.8], [-70, -9.4, .4]],
  ['坡道-由球場', [-1.4, 71.0, 1.55], [4.2, 104, 1.9]], ['坡道-台階前', [5.9, 73.6, 1.65], [9.4, 103, 1.5]], ['坡道-向北回看', [16.2, 184.5, 5.6], [2.2, 128, 5.0]], ['高年級大樓-向西北', [24.0, 164.4, 1.75], [29.2, 152.0, 2.3]], ['高年級大樓-向東北', [24.0, 164.4, 1.75], [14.0, 154.2, 2.2]], ['高年級大樓', [22.6, 160.6, 1.65], [31.6, 169.6, 5.0]], ['坡道-鳥瞰', [-14, 176, 34], [17, 142, 0]],
  ['操場後方小門', [4.1, 236.2, 2.65], [2.25, 216.3, .5]], ['小門-巷道', [4.1, 236.2, 2.65], [-2.1, 255.2, 9.4]], ['小門-住宅', [4.1, 236.2, 2.65], [21.3, 246.4, 9.4]], ['小門-校內側', [14.8, 208, 1.65], [11.2, 224.8, 1.2]], ['高年級大樓-連接段', [30, 118, 31], [44, 176, 8]], ['小門-鳥瞰', [-34, 196, 44], [12, 246, 0]],
  ['穿堂-向西', [24.3, 86.5, 1.55], [33, 87.2, 1.4]], ['穿堂-世界地圖', [27.6, 88.4, 1.6], [26.6, 81.4, 1.35]], ['穿堂-室內水池', [27.7, 90.7, 1.6], [30.2, 97.2, .55]], ['學務處門廳', [32.0, 99.2, 1.6], [31.7, 106.6, 1.25]], ['魚池庭園', [32.4, 88.8, 1.6], [40, 91.6, .9]], ['庭園-竹叢', [33.5, 84.6, 1.65], [39.6, 89.6, 1.35]],
  ['庭園-環形座椅', [34.2, 88.4, 1.65], [38.2, 95.6, .9]], ['庭園-向西', [35.4, 95.3, 1.6], [47.6, 94.2, .9]], ['庭園-花台', [35.6, 92.9, 1.6], [39.2, 98.6, 1.3]], ['西南翼通道', [42.0, 96.6, 1.6], [43.4, 110, 1.3]], ['庭園-回看穿堂', [45.4, 88.6, 1.65], [31, 92, 1.6]], ['魚池庭園-鳥瞰', [60, 74, 31], [37, 94, 7]],
  ['入口大樓梯', [10.4, 101.2, 3.4], [25, 101.9, 2.3]], ['穿堂-仰望樓梯', [23.0, 91.0, 1.1], [30.6, 95.6, 2.5]], ['二樓走廊', [31.7, 95.0, 5.1], [31.0, 103, 4.75]], ['二樓-望向庭園', [30.2, 93.8, 5.1], [38, 92.4, 2.6]], ['操場-望向圓塔樓', [-27.4, 127.3, .8], [20.1, 164, 7.8]],
  ['老榕樹', [8.1, 33.4, 2.0], [16.1, 33.8, 2.3]], ['腳踏車棚', [19.6, 40.0, 1.6], [31, 43.6, 1.5]],
  ['圖書資訊大樓前坡道', [8.86, 54.28, 1.5], [10.85, 63.9, -1.1]], ['坡道矮牆-低路側', [5.9, 76.5, 1.6], [8.9, 62, 1.0]],
];
const onGround = ([x, y, z]) => B(x, y, z < 20 ? z + Math.max(floorZ(x, y), H(x, y)) : z);
function setView(i, instant) {
  follow = false; setMode(null); const [, p, t] = VIEWS[i]; moveCam(onGround(p), onGround(t), instant);
}
function moveCam(p1, t1, instant) {
  const p0 = camera.position.clone(), t0 = orbit.target.clone();
  const go = e => { camera.position.lerpVectors(p0, p1, e); if (e > 0 && e < 1) camera.position.y += Math.sin(e * Math.PI) * Math.min(9, p0.distanceTo(p1) * .22); orbit.target.lerpVectors(t0, t1, e); camera.lookAt(orbit.target); };
  if (instant) { tweens.delete('cam'); go(1); } else tween('cam', 0, 1, 2, go);
}

// ---------- 步行與自由（飛行）模式（可到達的範圍在 bounds.js） ----------
let noticeT; function notice(t) { const n = $('notice'); n.textContent = t; n.classList.add('on'); clearTimeout(noticeT); noticeT = setTimeout(() => n.classList.remove('on'), 1600); }
let foot = 0, walking = false, flying = false, yaw = 0, pitch = 0; const keys = new Set(), joy = { x: 0, y: 0 }, trunks = [];
const onNE = (x, y) => x < -6 && y < -27 && (x < -22.5 || (y < -28.6 && !(x > -8.5 && y > -31.1 && Math.hypot(x + 8.5, y + 31.1) > 2.5)));      // 兒童大樓側人行道的緣石以內（lib_corner.py 的 CURB）；外側是與路面同高的水泥角
const groundZ = (x, y, foot) => Math.max(floorZ(x, y, foot), H(x, y) + ((x > 7 && y > -10.5 && y < .4) || (x < -20 && x > -53.8 && y > -10.5 && y < -3) || onNE(x, y) ? .11 : 0));
const blocked = (x, y, foot = groundZ(x, y)) => {
  const r = .3, hit = (a, b, c, d) => x > a - r && x < b + r && y > c - r && y < d + r;
  if (!inside(x, y) || Math.hypot(x + 2.4, y - 58.5) < 4.7) return true;
  if (SOLID.some(s => hit(...s) && active(s, foot)) || hit(SG.x - SG.span - .3, 4.4, 1.0, 1.6) || trunks.some(t => Math.hypot(x - t[0], y - t[1]) < t[2])) return true;
  if (traffic?.hits(x, y, r)) return true;
  if (!boomUp && hit(-4.6, -.6, -.55, -.4)) return true;
  return Object.values(doors).some(d => !d.open && hit(d.x0, d.x1, d.y - .05, d.y + .05));
};
/** 切換鏡頭模式：'walk' 步行、'fly' 自由、null 環繞 */
function setMode(m) {
  const was = walking || flying; walking = m === 'walk'; flying = m === 'fly'; orbit.enabled = !m; keys.clear(); vel.set(0, 0, 0);
  if (m) {
    follow = false; tweens.delete('cam'); let x = camera.position.x, y = -camera.position.z;
    if (walking && (blocked(x, y, groundZ(x, y, camera.position.y - 1.2)) || camera.position.y - groundZ(x, y, camera.position.y - 1.2) > 3)) { x = -2.4; y = -9; camera.lookAt(B(-1, 6, 3)); }
    const e = new THREE.Euler().setFromQuaternion(camera.quaternion, 'YXZ'); yaw = e.y; pitch = clamp(e.x, -PITCH(), PITCH()); if (walking) { foot = groundZ(x, y, camera.position.y - 1.2); camera.position.copy(B(x, y, foot + 1.65)); }
  } else if (was) {                                               // 注視點放在視線落地處，高空俯視時離開也不會轉向
    const d = camera.getWorldDirection(new THREE.Vector3()), p = camera.position, h = p.y - H(p.x, -p.z); orbit.target.copy(p).addScaledVector(d, d.y < -.05 ? clamp(h / -d.y, 2, 150) : 8);
  }
  if (m) lock(); else if (locked()) document.exitPointerLock(); sync();
}
/** 離開自由模式：停在環繞鏡頭到不了的地方時，平順移回範圍內 */
function leaveFly() { setMode(null); const p = camera.position.clone(), t = orbit.target.clone(); clampOrbit(p, t, H); if (p.distanceTo(camera.position) + t.distanceTo(orbit.target) > .5) moveCam(p, t); }
// 步行與自由模式鎖定滑鼠；鎖定失敗（觸控、瀏覽器不允許）時仍可拖曳轉頭
const vel = new THREE.Vector3(), PITCH = () => flying ? 1.55 : 1.3, locked = () => document.pointerLockElement === renderer.domElement;
async function lock() { if (!touch) try { await renderer.domElement.requestPointerLock(); } catch { /* 改用拖曳 */ } }
document.addEventListener('pointerlockchange', () => { if (locked() && !walking && !flying) return document.exitPointerLock(); keys.clear(); cv.classList.remove('hot'); down = null; sync(); });
function stepFly(dt) {
  const k = (...a) => a.some(c => keys.has(c)) ? 1 : 0; camera.rotation.set(pitch, yaw, 0, 'YXZ');
  const v = new THREE.Vector3(k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft') + joy.x, 0, k('KeyS', 'ArrowDown') - k('KeyW', 'ArrowUp') + joy.y).applyQuaternion(camera.quaternion); v.y += k('KeyE', 'Space') - k('KeyQ');
  vel.lerp(v.clampLength(0, 1).multiplyScalar(k('ShiftLeft', 'ShiftRight') ? 36 : 10), 1 - Math.exp(-dt * 9)); camera.position.addScaledVector(vel, dt); if (clampFly(camera.position, H)) notice('已到場景邊界');
}
function stepWalk(dt) {
  const k = (...a) => a.some(c => keys.has(c)) ? 1 : 0; yaw -= (k('KeyE') - k('KeyQ')) * dt * 1.6;
  let f = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown') - joy.y, s = k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft') + joy.x; const l = Math.hypot(f, s); if (l > 1) { f /= l; s /= l; }
  const v = (k('ShiftLeft', 'ShiftRight') ? 6.5 : 3) * dt, dx = (-Math.sin(yaw) * f + Math.cos(yaw) * s) * v, dy = (Math.cos(yaw) * f + Math.sin(yaw) * s) * v;
  let x = camera.position.x, y = -camera.position.z; const stuck = blocked(x, y, foot); if (l && !inside(x + dx * 4, y + dy * 4)) notice(edgeName(x, y));
  const go = (a, b) => (stuck && inside(a, b)) || (!blocked(a, b, foot) && groundZ(a, b, foot) - foot < .45);                  // 高於一階的檯面（舞台、門廊側邊）要走台階
  if (go(x + dx, y)) x += dx; if (go(x, y + dy)) y += dy; foot = groundZ(x, y, foot);
  camera.position.set(x, lerp(camera.position.y, foot + 1.65, Math.min(1, dt * 10)), -y); camera.rotation.set(pitch, yaw, 0, 'YXZ');
  if (locked()) $('aim').classList.toggle('on', !!pick());
}
addEventListener('keydown', e => { if (e.code === 'Escape' && walking) return setMode(null); if (e.code === 'Escape' && flying) return leaveFly(); if ((walking || flying) && (/^(Arrow|Key[WASDQE])/.test(e.code) || (flying && e.code === 'Space')) && !e.ctrlKey && !e.metaKey) { keys.add(e.code); e.preventDefault(); } if (e.key === 'Shift') keys.add(e.code); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());

// ---------- 點擊：以包圍盒判定，不對高面數模型做射線檢測 ----------
const ray = new THREE.Raycaster(), hb = new THREE.Box3(), hv = new THREE.Vector3(); let down = null;
const G = (x, y, z) => B(x, y, z + terrain.gate), HITS = [               // G：以校門地坪為準的高度
  () => [hb.set(G(SG.x - SG.span - .32, 1.62, 0), G(SG.x, .98, 1.8)), toggleGate], () => [hb.set(G(-4.9, .05, 0), G(-4.3, -.55, 1.3)), toggleBoom],
  () => [boomUp ? hb.set(G(-4.75, -.4, 1), G(-4.45, -.56, 4.9)) : hb.set(G(-4.6, -.38, .85), G(-.7, -.58, 1.15)), toggleBoom],
];
/** 游標（不給 e 時為畫面中央的準星）指到的可操作物件 */
function pick(e) {
  ray.setFromCamera(e ? new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2) : new THREE.Vector2(), camera); let best = 60, act;
  for (const f of [...HITS, ...Object.entries(doors).map(([id, d]) => () => [hb.set(G(d.x0, d.y + (d.open ? 1.4 : .08), 0), G(d.x1, d.y - .08, 1.8)), () => toggleDoor(id)])]) {
    const [b, a] = f(); b.set(b.min.clone().min(b.max), b.min.clone().max(b.max)); const h = ray.ray.intersectBox(b, hv), l = h ? h.distanceTo(ray.ray.origin) : 1e9; if (l < best) { best = l; act = a; }
  } return act;
}
const cv = renderer.domElement;
cv.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, px: e.clientX, py: e.clientY, id: e.pointerId }; if (flying || walking) { if (!locked() && (flying || !pick(e))) lock(); } else tweens.delete('cam'); });      // 步行時滑鼠放開後直接點門是開關門，點其他地方才重新鎖定
cv.addEventListener('pointermove', e => {
  const turn = (dx, dy) => { yaw += dx * .0032; pitch = clamp(pitch + dy * .0032, -PITCH(), PITCH()); };
  if (locked()) return turn(-e.movementX * .7, -e.movementY * .7);
  if (down && (walking || flying) && down.id === e.pointerId) { turn(e.clientX - down.px, e.clientY - down.py); down.px = e.clientX; down.py = e.clientY; }
  if (flying) cv.classList.remove('hot'); else if (!down && !touch && app.ready) cv.classList.toggle('hot', !!pick(e));
});
addEventListener('pointerup', e => { if (down && e.target === cv && app.ready && !(flying && !touch) && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5) pick(locked() ? null : e)?.(); down = null; });
addEventListener('pointercancel', () => down = null);
{ const st = $('stick'), nub = st.firstElementChild, mv = e => { const r = st.getBoundingClientRect(); let x = (e.clientX - r.left) / 56 - 1, y = (e.clientY - r.top) / 56 - 1; const l = Math.max(1, Math.hypot(x, y)); joy.x = x / l; joy.y = y / l; nub.style.transform = `translate(${joy.x * 34}px,${joy.y * 34}px)`; };
  st.onpointerdown = e => { st.setPointerCapture(e.pointerId); mv(e); }; st.onpointermove = e => st.hasPointerCapture(e.pointerId) && mv(e); st.onpointerup = st.onpointercancel = () => { joy.x = joy.y = 0; nub.style.transform = ''; }; }
$('gate').onclick = toggleGate; $('boom').onclick = toggleBoom; $('follow').onclick = () => { follow = !follow; followed = null; if (follow) setMode(null); if (!follow && !inside(camera.position.x, -camera.position.z)) setView(0); sync(); };      // 公車會開出活動範圍，停止跟隨時回到校門
$('walk').onclick = () => { setMode(walking ? null : 'walk'); $('walk').blur(); }; $('fly').onclick = () => { if (flying) leaveFly(); else setMode('fly'); $('fly').blur(); }; $('home').onclick = () => { setView(0); $('home').blur(); };
$('info').onclick = () => { $('stats').hidden = !$('stats').hidden; sync(); }; $('lodview').onclick = () => { U.debug.value = U.debug.value ? 0 : 1; sync(); };
$('quality').onclick = () => { const k = Object.keys(PRESET); setQuality(k[(k.indexOf(quality) + 1) % 3]); };
async function setQuality(k) { quality = k; P = PRESET[k]; store.set('q', k); scale = 1; sync(); await buildPipeline(); resize(); updateLods(camera, P.bias, 0, true); if (P.hi) loadHi(); }
$('flow').onclick = () => setFlow(!flow); $('time').onpointerdown = () => held = true; for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => held = false);
let bakeT; $('time').oninput = e => { setTime(+e.target.value, false); clearTimeout(bakeT); bakeT = setTimeout(() => { setTime(hour); if (!flow && hour >= 8 && hour <= 17 && Math.abs(hour - Math.round(hour)) < 1e-3) sound.ring(); }, 120); };      // 時間停在整點就打鐘

// ---------- 聲音（規則與波形在 audio/，這裡只負責把場景狀態交出去） ----------
const sound = new Sound({ store, hrtf: !touch, onChange: () => sync(), site: () => ({ trees: trunks, walls: [...SOLID, GYM].filter(([a, b, c, d]) => Math.min(b - a, d - c) > 6).map(s => [...s.slice(0, 4), 14 + H((s[0] + s[1]) / 2, (s[2] + s[3]) / 2)]), aircons }) });
let aircons = []; const _f = new THREE.Vector3(), _u = new THREE.Vector3();
$('sound').onclick = () => sound.toggle(); $('bell').onclick = () => sound.ring(); $('volume').value = sound.volume; $('volume').oninput = e => sound.setVolume(+e.target.value); sound.resume($('sound'));
const stepSound = dt => sound.update(dt, { pos: camera.position, dir: camera.getWorldDirection(_f), up: _u.set(0, 1, 0).applyQuaternion(camera.quaternion), t: U.time.value, hour, vehicles: traffic.vehicles, birds: birds.birds, gate: SG, boom: boomA, doors, walking, follow });

// ---------- 交通：號誌、公車、停放車輛（規則在 traffic/，這裡只負責接線） ----------
let traffic, signalView, follow = false, followed = null, followH = 0, followZ = 0; const views = new Map(), _c = new THREE.Vector3(), _h = new THREE.Vector3(), _d = new THREE.Vector3();
function initTraffic(cfg, info) {
  const ao = new THREE.Group(); ao.add(new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ name: 'veh_ao' }))); new LodSet('VehAO').addLod(0, ao);
  for (const [model, x, y, h, tint] of cfg.parked) { const v = new VehicleView(model, info, { tint }), m = info.models[model], c = Math.cos(h), s = Math.sin(h), e = [m.rear, m.front].map(k => x + c * k), hw = m.width / 2 + Math.abs(s) * m.length / 2; v.pose({ x, y, h, spin: x * 7.3 % 6.28 }); SOLID.push([Math.min(...e), Math.max(...e), y - hw, y + hw]); }
  SOLID.push(...cfg.solids); FLOORS.push(...cfg.floors); aircons = cfg.instances.Aircon.map(a => a.slice(0, 3)); traffic = new TrafficSim(info.models); signalView = new SignalView(scene, cfg.signals);
  traffic.onSpawn = v => views.set(v, new VehicleView(v.model, info, { tint: v.tint, dynamic: true })); traffic.onRemove = v => { views.get(v).dispose(); views.delete(v); if (followed === v) followed = null; };
}
const pose = (v, view) => view.pose({ x: v.cx, y: v.cy, h: v.h, pitch: v.pitch.x, roll: v.roll.x, spin: v.spin, steer: y => v.wheelSteer(y), door: v.door, lamp: v.lamp, head: light.night > .35 ? 1 : 0 });
function stepTraffic(dt) {
  traffic.people = walking ? [{ x: camera.position.x, y: -camera.position.z }] : []; traffic.update(dt, hour); signalView.update(traffic, U.time.value); let near = null, best = 1e9;
  for (const [v, view] of views) { pose(v, view); const d = _d.copy(B(v.cx, v.cy, 1 + H(v.cx, v.cy))).distanceToSquared(camera.position); if (d < best) { best = d; near = v; } }
  for (const s of sets.values()) if (s.veh) s.syncDynShadow();
  if (near) { const x = near.cx + Math.cos(near.h) * (near.spec.front + 3.2), y = near.cy + Math.sin(near.h) * (near.spec.front + 3.2); light.vehicle(_c.copy(B(near.cx, near.cy, 1 + H(near.cx, near.cy))), _h.copy(B(x, y, 1.1 + H(x, y)))); } else light.vehicle(null);
  if (follow && !tweens.has('cam')) stepFollow(near);
}
/** 跟隨公車：相機跟著平移，並隨車身轉向，使用者仍可自由旋轉縮放 */
function stepFollow(v) {
  if (!v) return; const z = H(v.cx, v.cy), t = B(v.cx, v.cy, 1.7 + z);
  if (followed !== v) { followed = v; orbit.target.copy(t); camera.position.copy(B(v.cx + Math.cos(v.h + .27) * 14, v.cy + Math.sin(v.h + .27) * 14, 2.7 + z)); followH = v.h; followZ = z; }
  else { _d.copy(t).sub(orbit.target).setY(z - followZ); followZ = z; orbit.target.add(_d); camera.position.add(_d); const dh = Math.atan2(Math.sin(v.h - followH), Math.cos(v.h - followH)); followH = v.h; camera.position.sub(orbit.target).applyAxisAngle(camera.up, dh).add(orbit.target); }
}

// ---------- 鳥（行為在 birds/，這裡只負責接線） ----------
let birds, birdView, seenAt = null; const _s = new THREE.Vector3(), _v = new THREE.Vector3();
function stepBirds(dt) {
  const p = camera.position, d = camera.getWorldDirection(_v), v = seenAt && dt ? Math.min(8, seenAt.distanceTo(p) / dt) : 0; (seenAt ??= new THREE.Vector3()).copy(p);
  const threats = walking || flying ? [{ x: p.x, y: -p.z, z: p.y - .9, r: 1.9 + Math.min(1, v / 3) * 2.1 }] : [];                // 慢慢靠近可以看得比較近；環繞鏡頭不會驚動鳥
  birds.update(dt, { view: { x: p.x, y: -p.z, z: p.y, fx: d.x, fy: -d.z }, hour, threats }); birdView.update(U.time.value, _s.copy(light.sun.position).sub(light.sun.target.position).normalize(), sstep(hour, 6, 8) * (1 - sstep(hour, 16.2, 17.8)));
}

// ---------- 旗面（模擬在 cloth/，這裡只負責接線） ----------
let cloths, clothView; const _e = {};
function stepCloth(dt) { const p = camera.position, d = camera.getWorldDirection(_v); Object.assign(_e, { x: p.x, y: -p.z, z: p.y, fx: d.x, fy: -d.z, fz: d.y }); cloths.update(dt, U.time.value, _e, U.wind.value); clothView.update(p, light.dir); }

// ---------- 載入：base、base2 (L1/L2 + 小圖) 先顯示，detail (L0) 與大圖背景串流 ----------
const NEAR = new THREE.Box3(B(-42, 46, -6), B(42, -42, 44)), FAR = new THREE.Box3(B(-256, 112, -6), B(112, -112, 66)); for (const b of [NEAR, FAR]) { const a = b.min.clone(), c = b.max.clone(); b.min.copy(a).min(c); b.max.copy(a).max(c); }
const caster = s => /^(Building|Hospital|Garage|Campus|West[BE]|Class[FB])/.test(s.name) ? FAR : NEAR;   // 低角度陽光下，遠處高樓的影子也會落到校門
const ktx = new KTX2Loader().setTranscoderPath('./basis/'), gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const progress = {}; const bar = (k, v) => { progress[k] = v; $('bar').value = Object.values(progress).reduce((a, b) => a + b, 0) / 4; };
function ingest(root) { for (const n of [...root.children]) { const m = /^(?:I_)?(.+?)(?:__L(\d))?$/.exec(n.name); (sets.get(m[1]) ?? new LodSet(m[1])).addLod(+(m[2] ?? 0), n); } }
async function boot() {
  await renderer.init(); { const lost = renderer.onDeviceLost; renderer.onDeviceLost = i => { lost.call(renderer, i); renderer.setAnimationLoop(null); const n = $('notice'); n.textContent = '顯示卡已重置，請重新整理頁面'; n.classList.add('on'); clearTimeout(noticeT); }; }      // 模型與貼圖的主記憶體副本已釋放 (memory.js)，無法就地復原
  ktx.detectSupport(renderer); app.backend = renderer.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL2';
  const json = u => fetch(u).then(r => { if (!r.ok) throw Error(u + ' ' + r.status); return r.json(); });
  const [cfg, ground, index, vehInfo, vehGlb, props, birdInfo, birdGlb, base, base2] = await Promise.all([json('./models/scene.json'), json('./models/terrain.json'), json('./tex/index.json'), json('./models/vehicles.json'), gltf.loadAsync('./models/vehicles.glb'), gltf.loadAsync('./models/props.glb'), json('./models/birds.json'), gltf.loadAsync('./models/birds.glb'), gltf.loadAsync('./models/base.glb', e => e.total && bar('glb', e.loaded / e.total * 2)), gltf.loadAsync('./models/base2.glb'), light.load(ktx, hour0, v => bar('sky', (progress.sky ?? 0) + v))]);
  terrain.set(ground); HINGE.y = 1 + terrain.gate; initGround(); initClassrooms(cfg.classrooms); initMaterials(index, cfg.palette, cfg.paletteNames, vehInfo); ingest(base.scene); ingest(base2.scene); ingest(vehGlb.scene); ingest(props.scene); ingest(birdGlb.scene); initTraffic(cfg, vehInfo);
  initBirds(birdInfo.species); birds = new BirdSim(birdInfo, cfg.instances, { H }); birdView = new BirdView(birds);
  for (const [n, list] of Object.entries(cfg.instances)) { const s = sets.get(n); if (!s) continue; for (const [x, y, z, r, a, b, c, gx = 0, gy = 0] of list) s.add(new THREE.Matrix4().compose(B(x, y, z), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-gx, 1, gy).normalize()).multiply(QT.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r)), new THREE.Vector3(a, c, b))); if (/^(Rain|Terminalia)/.test(n)) for (const i of list) trunks.push([i[0], i[1], .62 * i[4]]); }
  cloths = new ClothSim(cfg.cloths); clothView = new ClothView(scene, cloths);
  for (let i = 0; i <= SG.n; i++) sets.get('SG_Arch').add(); for (let i = 0; i < SG.n * 8; i++) sets.get('SG_Brace').add();
  cfg.sideGates.forEach((g, i) => { const id = g.name.slice(0, -2), d = doors[id] ??= { a: 0, open: false, leaves: [], y: g.y }; d.leaves.push({ i, x: g.x, y: g.y, r: g.r > 1 }); d[g.r > 1 ? 'x1' : 'x0'] = g.x; sets.get('GateLeaf').add(); });
  for (const s of sets.values()) { if (!s.items.length && !s.veh && !/^(SG_Arch|SG_Brace|GateLeaf)$/.test(s.name)) s.add(); for (let l = 0; l < 3; l++) s.build(scene, l); s.buildShadow(scene, 2, 1, FAR); s.buildShadow(scene, 1, 1, caster(s)); s.buildDynShadow(scene); }
  for (const d of Object.values(doors)) setDoor(d, 0); layoutGate(SG.photo);
  light.lamps([...cfg.lamps.map(([x, y, z]) => [B(x, y - .4, z + 3.5), 15, 0xffdfae, 26]), [G(-8, 1.6, 2.95), 7, 0xfff0d6, 12], [G(4.75, -2.2, .9), 9, 0xffcf96, 9], [G(6.55, -2.2, .9), 9, 0xffcf96, 9], ...cfg.poles.slice(0, 4).map(([x, y, z]) => [B(x, y - 2.5, 7.9 + z), 36, 0xffd2a0, 260]), ...cfg.instances.StreetLamp.filter(([x]) => x === -52 || x === -121 || x === 33).map(([x, y, z]) => [B(x, y + 2.3, z + 7.9), 36, 0xffd2a0, 260])]);
  await loadTextures(ktx, 'lo', v => bar('tex', (progress.tex ?? 0) + v));
  try { const r = await fetch('./models/vis.bin'); if (r.ok) { const b = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); if (b.length === 192 * 32 * 144 * 4) setVolume(b); } } catch (e) { console.warn('沒有天空可見度資料', e); }
  resize(); $('time').value = hour0; setTime(hour0); setView(clamp(+q.get('view') || 0, 0, VIEWS.length - 1), true); if (q.has('lod')) U.debug.value = 1; if (q.has('stats')) $('stats').hidden = false; sync();
  $('loadmsg').textContent = '編譯材質中…'; updateLods(camera, P.bias, 0, true); await buildPipeline();
  renderer.setAnimationLoop(frame); $('ui').hidden = false; $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 700); app.ready = true;
  light.rest(); setInterval(() => releaseUploaded(renderer), 2000); if (P.hi) await loadHi();
}
/** 近距高模與 2K 貼圖。低畫質不載入；之後切到較高畫質才補 */
let hiJob; const loadHi = () => hiJob ??= (async () => {
  for (const g of await Promise.all(['detail', 'detail2', 'detail3'].map(n => gltf.loadAsync(`./models/${n}.glb`)))) ingest(g.scene);
  for (const s of sets.values()) if (s.lods[0] && !s.lods[0].meshes.length) { s.build(scene, 0); await new Promise(r => setTimeout(r)); }
  await compileAll(scenePass); for (const s of sets.values()) s.buildShadow(scene, 1, 0, caster(s)); light.redraw(); app.detail = true;
  await loadTextures(ktx, 'hi'); app.hi = true;
})().catch(e => { hiJob = null; console.warn('高畫質資源載入失敗', e); });
function resize() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, P.dpr) * scale); renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w / h < 1.25 ? Math.min(82, THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(.4538) * 1.25 / (w / h)))) : 52; camera.updateProjectionMatrix(); }
addEventListener('resize', resize);

// ---------- 主迴圈 ----------
const timer = new THREE.Timer(); let acc = 0, frames = 0, slow = 0, fast = 0, fps = 60;
function frame(t) {
  timer.update(t); const raw = timer.getDelta(), dt = Math.min(.1, raw); U.time.value += dt; U.dt.value = dt; U.frame.value = (U.frame.value + 1) % 64; stepTweens(dt); stepTime(dt); light.drift(flow && !held ? dt * 5 : dt);      // 時間自動流動時雲也飄得快一些
 
  stepTraffic(dt);
  if (walking) stepWalk(dt); else if (flying) stepFly(dt); else if (!tweens.has('cam')) { orbit.update(); if (follow || app.free) camera.position.y = Math.max(.4 + H(camera.position.x, -camera.position.z), camera.position.y); else clampOrbit(camera.position, orbit.target, H); }
  stepBirds(dt); stepCloth(dt); stepSound(dt);
  updateLods(camera, P.bias, dt); pvp.value.copy(vp.value); vp.value.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); light.sky.position.copy(camera.position); light.focus(camera.position.x, -camera.position.z); light.haze(camera.position.y);
  renderer.info.reset(); pipe.render(); app.frames++; acc += raw; frames++;
  if (acc >= .5) {                                               // 動態解析度：掉幀就降，有餘裕再升
    fps = frames / acc; acc = frames = 0; if (!q.has('fixed')) { slow = fps < 42 ? slow + 1 : 0; fast = fps > 57 ? fast + 1 : 0; const s = slow >= 3 ? Math.max(.55, scale - .1) : fast >= 10 ? Math.min(1, scale + .1) : scale; if (s !== scale) { scale = s; slow = fast = 0; resize(); } }
    if (!$('stats').hidden) { const f = n => Math.round(n).toLocaleString('en-US'); $('stats').textContent = `${app.backend}　${Math.round(fps)} fps　解析度 ${Math.round(renderer.getPixelRatio() * 100)}%\n三角面 ${f(stat.tris)}（不用 LOD：${f(stat.full)}）\ndraw calls ${stat.calls}　物件 ${f(stat.shown)} / ${f(stat.total)}${app.detail || !P.hi ? '' : '\n高模串流中…'}`; }
  }
}
const app = window.__app = { blocked, groundZ, H, terrain, ready: false, detail: false, hi: false, frames: 0, setView, setTime, setFlow, get hour() { return hour; }, toggleGate, toggleBoom, toggleDoor, setMode, setQuality, doors, SG, camera, orbit, renderer, keys, scene, light, U, stat, sets, get fps() { return fps; }, get quality() { return quality; }, get boomA() { return boomA; }, get traffic() { return traffic; }, views, sound, get cloths() { return cloths; }, get birds() { return birds; } };
sync(); boot().catch(e => { console.error(e); app.error = String(e?.stack ?? e); $('loadmsg').textContent = location.protocol === 'file:' ? '請用 start.bat 或網頁伺服器開啟，不要直接雙擊 index.html。' : '載入失敗，請重新整理；若仍失敗，請更新瀏覽器或顯示卡驅動程式。'; });

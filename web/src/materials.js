// 材質：PBR 掃描貼圖 (KTX2)、天空可見度體積 AO、世界座標髒汙、葉片透光與風、LOD 抖動淡入淡出
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, attribute, mat4, uniform, uniformArray, texture, texture3D, uv, positionWorld, positionLocal, normalWorld, normalViewGeometry, normalMap, screenCoordinate, interleavedGradientNoise, float, int, vec2, vec3, vec4, mix, smoothstep, sin, abs, min, cross, sign, cameraViewMatrix, cameraPosition, fract, floor, max, cos, dFdx, dFdy, dot, log2, select, varying, hash, faceDirection, renderGroup } from 'three/tsl';

import { sRGBTransferOETF, sRGBTransferEOTF } from 'three/tsl';
import { sharedMaps, tints, median, textureKind } from './texture-variants.js';
import { VOL } from './volume.js';
import { H } from './terrain.js';
import { insideHall, hallLight, porchLight, floorReflection, windowGlow } from './hall.js';
import { insideCourt, courtSky, courtLight } from './court.js';
import { insideClass, classLight, glassMaterial } from './classroom.js';
/** 全場共用的 uniform。three 預設把 uniform 放在「每個物件一份」的群組，每幀會變的值就得逐物件重傳；放進 renderGroup 後每次繪製只傳一份 */
export const shared = v => uniform(v).setGroup(renderGroup);
export const U = { time: shared(0), dt: shared(0), wind: shared(1), night: shared(0), debug: shared(0), frame: shared(0), vis: shared(0), led: shared(1) };
const px = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; };
export const nodes = new Map();                                            // 貼圖名 -> 所有引用它的 texture node，換級時直接換 value
function T(name, at) {
  const key = sharedMaps.get(name) ?? name;
  if (!nodes.has(key)) nodes.set(key, []);
  const refs = nodes.get(key);
  // 後載入的近景也沿用已就緒的低階貼圖，直到整組切換到高階。
  const n = texture(refs[0]?.value ?? px(128, 128, key.endsWith('_n') ? 255 : 128), at ?? uv());
  refs.push(n);
  return n;
}

// 擋土牆每段只平移 U，保留牆頂、垂直水痕和水平模板線。相鄰段共用交界處的取樣。
function retainingWallSampler(at) {
  const x = at.x.mul(2.7), cell = floor(x);
  // 相鄰段中心在來源圖上相距約 0.61 週期，加入有限的亂數以免連續抽到同一片水痕。
  const offset = i => at.add(vec2(fract(i.mul(.24).add(hash(i.add(4096)).mul(.20))), 0));
  const a = offset(cell), b = offset(cell.add(1));
  // 讓交界避開筆直的分割線。限制偏移，確保換段時權重已到 0 或 1。
  const jitter = T('grunge', at.mul(vec2(1.7, .85))).b.sub(.5).mul(.52);
  const weight = smoothstep(.34, .66, fract(x).add(jitter));
  // 偏移在段界會跳變，用原 UV 的梯度選 mip，避免交界出現模糊線。
  const dx = dFdx(at), dy = dFdy(at);
  return name => {
    const map = T(name);
    return mix(map.sample(a).grad(dx, dy), map.sample(b).grad(dx, dy), weight);
  };
}

// 花崗岩：粗晶集中在不規則的礦物帶內。三張貼圖用相同的尺度和遮罩。
function graniteSampler(at) {
  const field = T('grunge', at.mul(vec2(2.65, 4.6)).add(.17));
  const coarse = smoothstep(.25, .61, field.b.add(field.r.mul(.15)));
  const small = at.mul(1.87).add(vec2(.37, .12));
  return name => {
    const map = T(name, at);
    return mix(map.sample(small), map, coarse);
  };
}

// 木板已經沿 U 排紋。只彎曲細纖維，讓纖維繞過零星木節，保留原圖直線板縫。
function woodFinish(at, color, rough) {
  const grid = at.mul(vec2(2.8, 6.3)), cell = floor(grid);
  const seed = cell.x.add(cell.y.mul(157)).add(65536);
  const center = vec2(hash(seed), hash(seed.add(317))).mul(.54).add(.23);
  const p = fract(grid).sub(center), d = dot(p, p);
  const knot = smoothstep(.5, .85, hash(seed.add(631)));
  // 影響半徑小於格心到邊界的最小距離 .23，換格時不會切斷紋路。
  const bend = smoothstep(0, .043, d).oneMinus().mul(knot);
  const wave = T('grunge', at.mul(vec2(.66, 1.45))).b.sub(.4);
  // wear 的 B 通道沿 V 排列，對調軸向使纖維沿板長延伸。
  const grainUV = vec2(at.y.add(wave.mul(.009)).sub(p.y.mul(bend).mul(.19)), at.x);
  const strand = T('wear', grainUV.mul(vec2(1.4, .58))).b.sub(.5);
  // 表層刮痕不隨木節扭曲，取樣範圍覆蓋整片桌板。
  const fine = T('wear', at.yx.mul(vec2(3.1, 1.32)));
  const core = smoothstep(.0003, .0025, d).oneMinus().mul(knot);
  const grain = strand.mul(.74).add(fine.b.sub(.5).mul(.46)).sub(core.mul(.60));
  const scratch = smoothstep(.16, .6, fine.g);
  const tint = vec3(.8, 1, 1.18).mul(grain).add(1).max(.18);
  return {
    color: color.mul(tint).add(scratch.mul(vec3(.07, .05, .025))),
    rough: rough.sub(grain.mul(.17)).add(scratch.mul(.22)).clamp(.22, .9),
  };
}

function baseColor(name, at, sample = T) {
  const tint = tints[name];
  if (!tint) return sample(name, at).rgb;
  const [src, rgb, contrast, minimum] = tint;
  // Python 是在 sRGB 上計算亮度。貼圖取樣已是線性值，換色後要轉回線性供 PBR 使用。
  const encoded = sRGBTransferOETF(sample(src, at).rgb);
  const luma = dot(encoded, vec3(.30, .59, .11));
  const scale = luma.mul(255 * contrast / median[src]).add(1 - contrast).clamp(minimum, 1.45);
  return sRGBTransferEOTF(vec3(...rgb).mul(scale).div(255).clamp(0, 1));
}

// ---------- 天空可見度體積：離線烘焙的大範圍環境遮蔽 (一階球諧) ----------
const volTex = new THREE.Data3DTexture(new Uint8Array([255, 128, 191, 128]), 1, 1, 1); volTex.needsUpdate = true; const volNode = texture3D(volTex);
export function setVolume(bytes) { const [x, y, z] = VOL.dim, t = new THREE.Data3DTexture(bytes, x, y, z); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; volNode.value = t; U.vis.value = 1; }
const skyVis = Fn(([n, push]) => {
  const p = positionWorld.add(n.mul(push)).sub(vec3(...VOL.min)).div(vec3(...VOL.size)).toVar();
  const e = p.sub(.5).abs(), inside = float(1).sub(smoothstep(.44, .5, max(e.x, e.z))).mul(float(1).sub(smoothstep(.85, 1, p.y)));
  const s = volNode.sample(p.clamp(.004, .996)).toVar(), d = s.yzw.mul(2).sub(1), k = float(1.6);
  const v = s.x.add(dot(n, d).mul(k)).div(n.y.mul(.5).mul(k).add(1)).clamp(.04, 1);
  return select(insideHall(positionWorld).or(insideClass()), float(.07), select(insideCourt(), courtSky(n), mix(1, v.pow(.55).mul(.70).add(.30), inside.mul(U.vis))));      // 提亮項近似多次反彈；活動中心與教室的室內不吃天光，另由 hall.js、classroom.js 打光
});

// ---------- 地面高度圖（1 m 一格）：髒汙、車廂內裝以「離地高度」計算，不受坡地影響 ----------
const GX = 300, GY = 400, groundNode = texture(px(0, 0, 0)), above = (p, n = vec3(0)) => { const q = p.add(n.mul(.6)); return p.y.sub(groundNode.sample(vec2(q.x.add(GX + .5).div(GX * 2 + 1), q.z.add(GY + .5).div(GY * 2 + 1))).level(0).r); };      // 沿法線往外 0.6 m 取樣：擋土牆要看牆前的地面
export function initGround() {
  const w = GX * 2 + 1, h = GY * 2 + 1, a = new Uint16Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) a[j * w + i] = THREE.DataUtils.toHalfFloat(H(i - GX, GY - j));
  const t = new THREE.DataTexture(a, w, h, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; groundNode.value = t;
}

// ---------- 夜間燈光：著色器內累加，白天以動態分支整段跳過 ----------
const NL = 15; export const lampPos = Array.from({ length: NL }, () => new THREE.Vector4(0, -99, 0, 1)), lampCol = Array.from({ length: NL }, () => new THREE.Vector3());
const uPos = uniformArray(lampPos, 'vec4').setGroup(renderGroup), uCol = uniformArray(lampCol, 'vec3').setGroup(renderGroup);
const lampSum = count => Fn(([n, wrap]) => {
  const sum = vec3(0).toVar();
  If(U.night.greaterThan(.01), () => { Loop(count, ({ i }) => {
    const L = uPos.element(i), d = L.xyz.sub(positionWorld).toVar(), l = d.length().toVar(), f = l.div(L.w).pow(4).oneMinus().saturate();
    sum.addAssign(uCol.element(i).mul(dot(n, d.div(l)).add(wrap).div(wrap.add(1)).saturate()).mul(f.mul(f)).div(l.mul(l).add(.4)));
  }); });
  return sum.mul(U.night);
});
const lampLight = lampSum(NL), lampLightVeh = lampSum(NL - 1);          // 最後一盞是公車頭燈，不照車輛自己

// ---------- LOD：aFade = (進度, 層級, 亂數)。0~1 淡入，1~2 淡出 ----------
const aFade = attribute('aFade', 'vec3');
const lodMask = Fn(() => { const f = varying(aFade.x), n = interleavedGradientNoise(screenCoordinate.xy.add(U.frame.mul(5.588238))); return select(f.greaterThan(1), n.greaterThanEqual(f.sub(1)), n.lessThan(f)); });
const lodTint = c => { const l = varying(aFade.y); return mix(c, select(l.greaterThan(2.5), vec3(.3), select(l.lessThan(.5), vec3(.9, .12, .08), select(l.lessThan(1.5), vec3(.85, .6, .05), vec3(.05, .35, .8)))), U.debug.mul(.72)); };

const wind = Fn(() => {
  const c = attribute('color', 'vec4'), p = positionLocal.toVar(), t = U.time;
  const gust = sin(t.mul(.75).add(p.x.mul(.11)).add(p.z.mul(.09))).mul(.6).add(sin(t.mul(1.7).add(p.x.mul(.27)).sub(p.z.mul(.2))).mul(.3)).add(.25);
  const h = smoothstep(.2, 14, p.y), sway = h.mul(h).mul(.16).mul(gust), fl = sin(t.mul(4.6).add(c.z.mul(6.283)).add(p.x.add(p.z).mul(1.4))).mul(c.y).mul(gust.abs().mul(.5).add(.35)).mul(.045);
  return p.add(vec3(sway.add(fl), fl.mul(.7), sway.mul(.55).sub(fl.mul(.6))).mul(U.wind));
});

const ROAD = /^asphalt/, GROUND = /^(asphalt|asphalt_new|asphalt_old|grass|grass_field|soil|paving|paving_grey)$/, WEATHER = /^(tile_(?!court)|wall_(?!strip)|brick_|concrete|white_wall|beige|granite|aggregate(?!_dk)|wash_|roof_)/, LEAF = /^leaf_/;
export const mats = {}; let files = { lo: [], hi: [] }, palette, paint = [0, 0], vehPalette, vehLamps = [], vehIndex = {};
const has = n => files.lo.includes(sharedMaps.get(n) ?? n);

// ---------- 純色材質的表面細節：依種類決定顆粒、刮痕、灰塵、纖維，名稱對應 Blender 的調色盤 ----------
const SURFACE = [                                                      // [名稱, 顆粒起伏, 刮痕磨損, 灰塵, 纖維方向性]
  [/^paint_/, .5, 1, .4, 0], [/^court_/, .35, .22, .22, 0], [/^(class_|hall_|stage_front|screen|pane_|acrylic|table_)/, .10, .20, .25, 0], [/^(stage_red|drape_|tarp_|mat_)/, .45, .05, .25, .7], [/^(garage_|fin_|ward_|cg_|csu_|steel_(cab|desk)|board_felt|glass|win|lamp|lens|water|curtain|gold|plate|paper|chrome)/, 0, .1, .25, 0],
  [/^hole_dark$/, .02, 0, .02, 0], [/^cast_iron$/, .45, .35, .22, 0], [/^(rubber|tyre)/, .55, .25, .9, 0], [/^(vinyl)/, .9, .15, .35, 0], [/^(wood)/, .25, .4, .5, 1], [/^(straw|card)/, .3, .2, .4, .8],
  [/^(black|plastic|plastic_dk|grey|interior|bed)$/, .7, .35, .6, 0], [/^(cone|pl_(red|blue)|letter_plum|orange)$/, .35, .8, .75, 0],
  [/^(steel|steel_dark|steel_bright|alu|alloy|bronze)$/, .12, .75, .45, 0], [/^paint$/, .05, 0, .45, 0], [/^(sc_|lens_)/, .05, .25, .30, 0], [/./, .16, .55, .6, 0],
];
const surfaceOf = n => SURFACE.find(([r]) => r.test(n)).slice(1);
const facing = (p, n) => { const a = abs(n); return select(a.y.greaterThan(max(a.x, a.z)), p.xz, select(a.x.greaterThan(a.z), p.zy, p.xy)); };          // 沿最接近的軸投影
/** p、n：貼圖用的座標與法線（車輛用車身座標，紋路才不會在行駛時滑動）。回傳 { color, rough, bump } */
function surface(m, base, rough, p, n, s, dirtH = 1) {
  const q = facing(p, n).toVar(), w = T('wear', q.mul(2.6)), g = T('grunge', q.mul(.85)), up = normalWorld.y.max(0), low = smoothstep(.55, .02, above(positionWorld, normalWorld)).mul(dirtH);
  const fibre = T('wear', vec2(q.x.mul(5), q.y.mul(.55))).b.sub(.5).mul(s.w), scratch = smoothstep(.16, .60, w.g).mul(s.y), dust = g.b.mul(.75).add(.25).mul(up.mul(.13).add(low.mul(.42)).add(.012)).mul(s.z).clamp(0, .7), lum = dot(base, vec3(.3, .5, .2));
  let c = base.mul(mix(vec3(1), vec3(g.b.mul(.34).add(.83)), s.y.add(s.z).min(1))).mul(w.r.sub(.5).mul(s.x).mul(.5).add(1)).mul(fibre.mul(1.7).add(1));
  c = mix(c, mix(vec3(.30, .29, .27), base.mul(.55), smoothstep(.18, .42, lum)), scratch.mul(.55)); c = mix(c, vec3(.205, .180, .145), dust);
  const near = smoothstep(26, 9, positionWorld.sub(cameraPosition).length()), d = T('wear_n', q.mul(3.7)).xy.sub(.5).mul(s.x.mul(near).mul(1.25)), t = cross(normalWorld, vec3(.31, .17, .93)).normalize(), b = cross(normalWorld, t);
  if (has('wear_n')) m.normalNode = cameraViewMatrix.transformDirection(normalWorld.add(t.mul(d.x)).add(b.mul(d.y)).normalize());
  return { color: c, rough: rough.add(dust.mul(.5)).add(scratch.mul(.18)).add(g.b.sub(.5).mul(.16).mul(s.y)).clamp(.04, 1), dust };
}
function finish(m, color, ao, wrap = 0, lights = lampLight) {
  m.colorNode = Array.isArray(color) ? vec4(lodTint(color[0]), color[1]) : lodTint(color); m.maskNode = lodMask();
  m.aoNode = ao; const base = Array.isArray(color) ? color[0] : color; let lamp = lights(normalWorld, float(wrap)).mul(base).mul(.32); if (lights !== lampLightVeh) lamp = lamp.add(Fn(() => { const c = vec3(0).toVar(); If(insideHall(positionWorld), () => { c.assign(hallLight(normalWorld, U.night)); }).Else(() => { c.assign(porchLight(normalWorld, U.night).add(classLight(normalWorld, U.night)).add(courtLight(normalWorld, U.night))); }); return c; })().mul(base)); m.emissiveNode = m.userData.glow ? lamp.add(m.userData.glow) : lamp; return m;
}
// ---------- 車輛：烤漆 × 車色、車燈依 aState = (煞車, 左轉, 右轉, 大燈) 發光。prevWorld 供 TRAA 計算移動物件的動態向量 ----------
const vehicle = m => { m.userData.prevWorld = mat4(attribute('aPrev0', 'vec4'), attribute('aPrev1', 'vec4'), attribute('aPrev2', 'vec4'), attribute('aPrev3', 'vec4')).mul(vec4(positionLocalRaw(), 1)); return m; };
const positionLocalRaw = () => attribute('position', 'vec3');
// 車身座標（公尺，原點在包圍盒中心）：頂點以量化座標儲存，乘上矩陣的縮放還原。sight = 車身座標中的視線
const vehLocal = () => { const c = [0, 1, 2].map(i => attribute('aPrev' + i, 'vec4').xyz), k = c[0].length(), v = positionWorld.sub(cameraPosition); return { p: varying(positionLocalRaw().mul(k)), n: varying(attribute('normal', 'vec3')), sight: varying(vec3(dot(v, c[0]), dot(v, c[1]), dot(v, c[2])).div(k)) }; };
const behindGlass = (view, L, glass) => Fn(() => { const c = vec3(0).toVar(); If(glass.greaterThan(.3), () => { c.assign(view(L.p, L.sight)); }); return c; })();          // 只有玻璃像素才計算
/** 汽車假內裝：視線穿過玻璃後，與前後座椅的盒子求交；沒擋到就透過對側車窗看出去 */
const cabinView = Fn(([p, v]) => {
  const d = v.normalize().toVar(), inv = vec3(1).div(d.add(vec3(1e-5))), best = float(9).toVar(), col = vec3(.012).toVar();
  const far = select(d.z.greaterThan(0), float(.72), float(-.72)).sub(p.z).div(d.z).toVar(), h = p.add(d.mul(far)), open = smoothstep(.10, .16, h.y).mul(smoothstep(.56, .50, h.y)).mul(smoothstep(1.25, 1.15, h.x.add(.25).abs())).mul(smoothstep(.03, .06, h.x.add(.38).abs()));
  col.assign(mix(vec3(.014, .014, .015), vec3(.115, .135, .13), open.mul(smoothstep(.02, .10, d.z.abs()))));
  for (const [cx, cy, cz, sx, sy, sz, l] of [-.38, .38].flatMap(z => [[-.12, .02, z, .07, .33, .25, 1], [-.17, .42, z, .045, .085, .13, 1.25], [-.98, .02, z, .08, .33, .33, .8], [-1.03, .40, z, .045, .07, .12, 1]]).concat([[.62, .06, 0, .16, .10, .70, .5]])) {
    const a = vec3(cx - sx, cy - sy, cz - sz).sub(p).mul(inv), b = vec3(cx + sx, cy + sy, cz + sz).sub(p).mul(inv), lo = min(a, b), hi = max(a, b), t0 = max(max(lo.x, lo.y), lo.z).toVar(), t1 = min(min(hi.x, hi.y), hi.z), hit = t1.greaterThan(max(t0, 0)).and(t0.lessThan(best)).and(t0.greaterThan(0));
    const y = p.y.add(d.y.mul(t0)); col.assign(select(hit, vec3(.060, .057, .054).mul(l).mul(y.sub(cy).div(sy).mul(.35).add(.75)), col)); best.assign(select(hit, t0, best));
  }
  return col;
});
/** 公車假內裝：天花板燈帶、對側車窗、扶手桿與椅背 */
const busView = Fn(([p, v]) => {
  const d = v.normalize().toVar(), eye = above(positionWorld).toVar(), side = select(d.z.greaterThan(0), float(1.16), float(-1.16)), tz = side.sub(p.z).div(d.z).abs(), ty = float(2.86).sub(eye).div(d.y.add(1e-5)), top = d.y.greaterThan(0).and(ty.lessThan(tz));
  const w = p.add(d.mul(tz)), wy = eye.add(d.y.mul(tz)), pane = smoothstep(.02, .05, abs(fract(w.x.div(1.42)).sub(.5)).oneMinus().sub(.56).negate().add(.40)).mul(smoothstep(1.72, 1.78, wy)).mul(smoothstep(2.74, 2.66, wy));
  const c = p.add(d.mul(ty)), roof = mix(vec3(.075, .076, .073), vec3(.26, .27, .25), smoothstep(.10, .06, c.z.abs().sub(.45).abs()).mul(smoothstep(.48, .42, abs(fract(c.x.mul(.55)).sub(.5))))), col = select(top, roof, mix(vec3(.035, .036, .036), vec3(.135, .155, .15), pane)).toVar();
  for (const z of [-.86, .86, -.30, .30]) { const t = float(z).sub(p.z).div(d.z), q = p.add(d.mul(t)), y = eye.add(d.y.mul(t)), in_ = t.greaterThan(.02).and(t.lessThan(tz)), fx = fract(q.x.div(.82)).sub(.5).abs();
    if (Math.abs(z) > .5) col.assign(select(in_.and(y.lessThan(fx.mul(3.1).pow(6).mul(-.10).add(1.93))).and(fx.lessThan(.33)), vec3(.020, .045, .085).mul(y.sub(1.2).mul(1.2).clamp(.3, 1.3)), col));
    else col.assign(select(in_.and(fract(q.x.div(2.5)).sub(.5).abs().lessThan(.006).or(abs(y.sub(2.40)).lessThan(.011).and(z > 0 ? float(1).greaterThan(0) : float(0).greaterThan(1)))), vec3(.34, .22, .03), col)); }
  return col;
});
function makeVehicle(name) {
  const m = new THREE.MeshPhysicalNodeMaterial({ metalness: 0, roughness: .4 }); m.name = name; vehicle(m); const st = varying(attribute('aState', 'vec4')), ao = skyVis(normalWorld, float(.4)), lampGain = mix(1, .42, U.night), dim = mix(1, .5, U.night), street = c => c.mul(vec3(1, .74, .46)).mul(U.night).mul(.035);      // 夜間壓低月光藍、補一點街燈漫射
  const L = vehLocal();
  if (name === 'veh') {
    const i = floor(uv().x.mul(64)), is = n => float(i.equal(vehIndex[n]).select(1, 0)), P = r => texture(vehPalette, vec2(uv().x, r)), base = P(.125).rgb, rm = P(.375), paint = is('paint'), tint = varying(attribute('aTint', 'vec3'));
    const white = vec3(1, .95, .84), red = vec3(1, .02, .01), amber = vec3(1, .30, .01);
    m.userData.glow = white.mul(is('lamp_head').mul(st.w).mul(9).add(is('lamp_drl').mul(st.w).mul(3)).add(is('lamp_roof').mul(st.w).mul(1.4)).add(is('lamp_cabin').mul(st.w).mul(2))).add(red.mul(is('lamp_tail').mul(st.w).mul(1.2).add(is('lamp_brake').mul(st.x.mul(4.5).add(st.w.mul(.5)))))).add(amber.mul(is('lamp_left').mul(st.y).add(is('lamp_right').mul(st.z)).mul(4.5))).mul(lampGain).add(street(mix(base, tint, paint)));
    const s = texture(vehPalette, vec2(uv().x, .875)), flake = T('wear', facing(L.p, L.n).mul(9)).r.sub(.5), S0 = surface(m, mix(base, tint.mul(flake.mul(.22).add(1)), paint), mix(rm.r, .40, paint), L.p, L.n, s), glass = is('glass');
    const lamp = vehLamps.reduce((a, n) => a.add(is(n)), float(0)), cell = fract(facing(L.p, L.n).mul(vec2(34, 34))).sub(.5), facet = smoothstep(.62, .1, cell.length()).mul(.75).add(.45);                                      // 燈殼反光杯的格紋
    const cab = behindGlass(cabinView, L, glass).mul(mix(.42, .05, U.night));
    const c = mix(mix(S0.color, base.mul(facet), lamp), cab.add(S0.dust.mul(.05)), glass);
    m.clearcoatNode = paint.mul(S0.dust.mul(1.5).oneMinus().max(.1)).add(lamp.mul(.8)); m.clearcoatRoughnessNode = S0.dust.mul(.6).add(.05); m.roughnessNode = mix(S0.rough, .05, glass); m.metalnessNode = mix(rm.g, .22, paint); return finish(m, c.mul(dim), ao, 0, lampLightVeh);
  }
  const t = T('bus'), glass = smoothstep(.36, .2, t.a), coat = smoothstep(.7, .9, t.a), cabin = hash(floor(uv().x.mul(16))).mul(.5).add(.6), g = T('grunge', facing(L.p, L.n).mul(.55)).b, foot = smoothstep(1.35, .35, above(positionWorld)).mul(g.mul(.8).add(.2)).mul(.42).mul(glass.oneMinus());                                    // alpha = 表面種類，見 4_vehicle_textures.py
  if (has('bus_n')) m.normalNode = normalMap(T('bus_n'), vec2(.42));
  const cab = behindGlass(busView, L, glass).mul(mix(.50, .14, U.night)); const skin = mix(mix(t.rgb.mul(.86).mul(g.mul(.16).add(.92)), vec3(.21, .185, .15), foot), cab.add(t.rgb.mul(.35)), glass);
  m.roughnessNode = mix(mix(.6, .38, coat).add(foot.mul(.5)), .05, glass); m.clearcoatNode = coat.mul(foot.mul(1.8).oneMinus().max(.1)); m.clearcoatRoughnessNode = float(.06); m.userData.glow = vec3(1, .86, .62).mul(glass).mul(cabin).mul(st.w).mul(U.night).mul(select(uv().y.greaterThan(.45), float(.006), float(.028))).add(street(t.rgb)); return finish(m, skin.mul(dim), ao, 0, lampLightVeh);
}
/** 號誌燈泡：aOn = (是否點亮, 0 圓燈／1 站立人形／2 行走人形) */
export function signalMaterial() {
  const m = new THREE.MeshStandardNodeMaterial({ roughness: .35 }); m.name = 'signal'; const on = varying(attribute('aOn', 'vec2')), c = varying(attribute('aCol', 'vec3')), p = uv().sub(.5).mul(2).toVar();
  const seg = (a, b, r) => { const pa = p.sub(vec2(...a)), ba = vec2(b[0] - a[0], b[1] - a[1]), h = dot(pa, ba).div(dot(ba, ba)).clamp(0, 1); return smoothstep(r + .05, r - .02, pa.sub(ba.mul(h)).length()); };
  const any = (...l) => l.reduce((a, b) => max(a, b)), headShape = smoothstep(.17, .11, p.sub(vec2(0, .62)).length());
  const stand = any(headShape, seg([0, .30], [0, -.10], .17), seg([-.09, -.1], [-.09, -.78], .075), seg([.09, -.1], [.09, -.78], .075), seg([-.24, .28], [-.24, -.16], .055), seg([.24, .28], [.24, -.16], .055)), walk = any(headShape, seg([.02, .32], [0, -.08], .14), seg([0, -.1], [.30, -.76], .08), seg([0, -.1], [-.30, -.72], .08), seg([.03, .30], [.36, .0], .055), seg([0, .30], [-.33, .02], .055));
  const shape = select(on.y.lessThan(.5), float(1), select(on.y.lessThan(1.5), stand, walk)); m.maskNode = on.y.greaterThan(.5).or(p.length().lessThan(.96));
  const led = smoothstep(.9, .35, fract(p.mul(9)).sub(.5).length().mul(2)).mul(.5).add(.5);                                                                                      // LED 顆粒
  m.colorNode = mix(vec3(.02), c.mul(.05).add(.010), shape); m.emissiveNode = c.mul(shape).mul(led).mul(on.x).mul(mix(2.3, .8, U.night)); return m;
}
/** 冷氣室外機的扇葉：繞自身 z 軸轉動，不必逐幀更新矩陣。真實轉速（每秒十幾轉）在 60 fps 下會閃爍或看似倒轉，所以放慢 */
function makeFan() {
  const m = new THREE.MeshStandardNodeMaterial({ roughness: .6 }), inst = mat4(...[0, 1, 2, 3].map(i => attribute('aPrev' + i, 'vec4'))), seed = aFade.z; m.name = 'fan';
  const turn = (v, back) => { const a = fract(U.time.sub(back).mul(seed.mul(.5).add(FAN_REV)).add(seed.mul(7))).mul(-Math.PI * 2), c = cos(a), s = sin(a); return vec3(v.x.mul(c).sub(v.y.mul(s)), v.x.mul(s).add(v.y.mul(c)), v.z); };      // 從正面看順時針：依葉片傾角，這個方向才是往外吹
  m.positionNode = inst.mul(vec4(turn(attribute('position', 'vec3'), 0), 1)).xyz; m.userData.prevWorld = inst.mul(vec4(turn(attribute('position', 'vec3'), U.dt), 1));
  m.normalNode = cameraViewMatrix.transformDirection(varying(inst.mul(vec4(turn(attribute('normal', 'vec3'), 0), 0)).xyz).normalize()).normalize();
  const a = T('ph_aircon_arm'), deep = smoothstep(-.03, .06, varying(attribute('position', 'vec3').z)); m.roughnessNode = a.g; m.metalnessNode = a.b;
  return finish(m, T('ph_aircon').rgb.mul(2).add(.06), a.r.mul(.4).add(.6).mul(deep.mul(.45).add(.55)).mul(skyVis(normalWorld, float(.3))));         // 掃描貼圖的葉片近黑，隔著鐵網看不出轉動，因此提亮；越靠機身內側越暗
}
const FAN_REV = 2.6;                                                 // 每秒轉數，各台再加 0～0.5
/** 鳥：摺翅與展翅兩組羽毛都在同一個網格，依頂點色 R 分部位（見 blender/11_build_birds.py）
 *  aState = (展翅程度, 拍翅角, 轉頭, 點頭)，aTint = (上一幀拍翅角, 身體俯仰, 收腳程度) */
let birdMeta = {}; const BIRD_TEX = {}; export const initBirds = species => { birdMeta = species; for (const n in species) BIRD_TEX['bird_' + n] = 1; };
function makeBird(name) {
  const M = birdMeta[name.slice(5)], v3 = ([x, y, z]) => vec3(x, z, -y), mat = n => mat4(...[0, 1, 2, 3].map(i => attribute(n + i, 'vec4'))), cur = mat('aCur'), m = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide }); m.name = name;
  const C = attribute('color', 'vec4'), P = attribute('position', 'vec3'), Nm = attribute('normal', 'vec3'), st = attribute('aState', 'vec4'), ti = attribute('aTint', 'vec3'), k = select(P.z.lessThan(0), float(-1), float(1)), is = (a, b) => C.r.greaterThan(a).and(C.r.lessThan(b));
  const rotX = (v, a) => { const c = cos(a), s = sin(a); return vec3(v.x, v.y.mul(c).sub(v.z.mul(s)), v.y.mul(s).add(v.z.mul(c))); }, rotY = (v, a) => { const c = cos(a), s = sin(a); return vec3(v.x.mul(c).add(v.z.mul(s)), v.y, v.z.mul(c).sub(v.x.mul(s))); }, rotZ = (v, a) => { const c = cos(a), s = sin(a); return vec3(v.x.mul(c).sub(v.y.mul(s)), v.x.mul(s).add(v.y.mul(c)), v.z); };
  const sh = v3([M.shoulder[0], 0, M.shoulder[2]]).add(vec3(0, 0, k.mul(M.shoulder[1]))), hip = v3(M.hip), neck = v3(M.neck), open = smoothstep(.15, .9, st.x), shut = smoothstep(.05, .7, st.x).oneMinus(), legs = ti.z.mul(-1.25);
  const pose = (v, dir, flap, tilt) => {                                                          // dir：法線只轉不移
    const about = (o, f) => dir ? f(v) : f(v.sub(o)).add(o), wingA = k.mul(flap).mul(C.g.mul(.55).add(.45)).negate(), size = (f, s) => dir ? f : f.sub(sh).mul(s).add(sh);
    const head = about(neck, p => rotY(rotZ(p, st.w.mul(C.g)), st.z.mul(C.g))), wing = size(about(sh, p => rotX(p, wingA)), open), fold = size(v, shut), leg = about(hip, p => rotZ(p, legs).mul(dir ? 1 : ti.z.mul(-.3).add(1)));
    const top = select(is(.4, .6), wing, select(is(.15, .35), fold, head)), t = dir ? rotZ(top, tilt) : rotZ(top.sub(hip), tilt).add(hip); return select(C.r.greaterThan(.65), leg, t);
  };
  m.positionNode = cur.mul(vec4(pose(P, false, st.y, ti.y), 1)).xyz; m.userData.prevWorld = vec4(varying(mat('aPrev').mul(vec4(pose(P, false, ti.x, ti.y), 1)).xyz), 1);      // 在頂點階段算好；直接交出去會把四欄矩陣都變成片段輸入，超過 16 個的上限
  m.normalNode = cameraViewMatrix.transformDirection(varying(cur.mul(vec4(pose(Nm, true, st.y, ti.y), 0)).xyz).normalize()).normalize().mul(faceDirection);
  const t = uv(), eye = float(t.x.greaterThan(.5).and(t.x.lessThan(.625)).and(t.y.greaterThan(.875)).select(1, 0)); m.roughnessNode = mix(.72, .10, eye); m.metalnessNode = float(0);
  const c = T(name).rgb; return finish(m, c.mul(mix(.60, .82, smoothstep(.45, .85, min(c.r, c.b)))), varying(C.b).mul(skyVis(normalWorld, float(.4))));
}
function make(name) {
  if (name === 'fan') return makeFan(); if (name in BIRD_TEX) return makeBird(name);
  if (name === 'veh' || name === 'bus') return makeVehicle(name);
  const S = p => { const m = new THREE.MeshStandardNodeMaterial(p); m.name = name; return m; };
  const wx = positionWorld, wall = vec2(wx.x.add(wx.z), wx.y), N = normalWorld;
  if (LEAF.test(name) && name !== 'leaf_stem') {
    const m = new THREE.MeshSSSNodeMaterial({ side: THREE.DoubleSide, roughness: .62, metalness: 0 }); m.name = name;
    const t = T(name), c = attribute('color', 'vec4'), sd = varying(aFade.z), litter = name === 'leaf_litter';
    const dx = dFdx(uv().mul(1024)), dy = dFdy(uv().mul(1024)), mip = log2(max(dot(dx, dx), dot(dy, dy))).mul(.5).max(0);
    const tint = litter ? vec3(1) : mix(vec3(.70, .80, .74), vec3(.98, .92, .78), fract(sd.mul(7.13).add(c.z.mul(.35)))), col = t.rgb.mul(tint).mul(mix(.62, 1.04, c.x));
    m.alphaTest = .42; m.normalNode = has(name + '_n') ? normalViewGeometry.add(vec3(T(name + '_n').xy.mul(2).sub(1).mul(.45), 0)).normalize() : normalViewGeometry;
    m.positionNode = wind(); m.specularIntensityNode = float(litter ? .5 : .35);
    if (!litter) { m.thicknessColorNode = t.rgb.mul(vec3(.95, 1.0, .40)).mul(c.x); m.thicknessDistortionNode = float(.25); m.thicknessAmbientNode = float(.16); m.thicknessAttenuationNode = float(.24); m.thicknessPowerNode = float(3); m.thicknessScaleNode = float(2.2); }
    return finish(m, [col, t.a.mul(mip.mul(.22).add(1))], c.x.mul(skyVis(N, float(.3))), .5);
  }
  if (name === 'flat') {
    const m = S({}), P = r => texture(palette, vec2(uv().x, r)); let c = P(.125).rgb; const rm = P(.375), i = uv().x.mul(NPAL);
    const g = T('grunge', wx.xz.mul(.55)).g, g2 = T('grunge', wx.xz.mul(.07)).b, road = i.greaterThan(paint[0]).and(i.lessThan(paint[1])), court = i.greaterThan(paint[2]).and(i.lessThan(paint[1]));   // 路面標線磨損；球場 PU 面層較耐磨，只有零星褪色
    c = c.mul(mix(.86, 1.08, T('grunge', wall.mul(.23)).b)); // 標線：成片剝落（各處輕重不同，露出柏油）、被裂縫切斷、輪胎磨灰
    const rd = T('grunge_road', wx.xz.mul(.13)), fl = T('grunge_road', wx.xz.mul(.47).add(.37)).g, thr = mix(.95, .50, smoothstep(.30, .72, g2.mul(.65).add(g.mul(.35)))), peel = smoothstep(thr, thr.add(.07), fl), grey = smoothstep(.62, .82, g.mul(.72).add(g2.mul(.42)));
    c = mix(c, select(court, mix(c.mul(.92), vec3(.15, .15, .148), grey.mul(.16)), mix(mix(mix(c.mul(.90), vec3(.13, .13, .126), grey.mul(.45)), vec3(.066, .066, .065), peel.mul(.93)), vec3(.016), smoothstep(.25, .7, rd.r).mul(.9))), select(road, 1, 0));
    const s = surface(m, c, rm.r, wx, N, texture(palette, vec2(uv().x, .875))); m.roughnessNode = s.rough; m.metalnessNode = rm.g; return finish(m, s.color, skyVis(N, float(.4)));
  }
  if (name === 'glass') { const m = new THREE.MeshPhysicalNodeMaterial({ transparent: true, depthWrite: false, roughness: .05, metalness: 0, side: THREE.DoubleSide }); m.name = name; m.opacityNode = float(.34); m.ior = 1.52; return finish(m, vec3(.06, .085, .085), float(1)); }
  if (name === 'glass_clear') { const { m, color, alpha } = glassMaterial(skyVis(N, float(.5))); return finish(m, [color, alpha], skyVis(N, float(.5))); }
  if (name === 'desk_ao') { const m = S({ transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), e = uv().sub(.5).abs().mul(2).oneMinus(); return finish(m, [vec3(.004), smoothstep(0, .55, e.x).mul(smoothstep(0, .55, e.y)).mul(.62)], float(1)); }      // 桌椅底下的接觸陰影
  if (name === 'class_lamp') { const m = S({ roughness: .4 }); m.userData.glow = vec3(.94, 1, .97).mul(U.night.mul(1.9)); return finish(m, vec3(.62), float(.2)); }
  if (name === 'cloth_green') {                                        // 窗簾：白天背光透出亮綠色，布紋由 uv（公尺）產生
    const m = S({ side: THREE.DoubleSide, roughness: .92, metalness: 0 }), t = uv(), w = sin(t.x.mul(2600)).mul(sin(t.y.mul(2600))).mul(smoothstep(4, 1, positionWorld.sub(cameraPosition).length())).mul(.06).add(1), g = T('grunge', t.mul(.6)).b.mul(.25).add(.88), c = vec3(.085, .285, .200).mul(w).mul(g);
    const x = t.x.mod(93 / 23), pane = x.sub(.32).div(.85).fract().sub(.5).abs(), lit = smoothstep(.86, 1.0, t.y).mul(smoothstep(2.72, 2.6, t.y)).mul(smoothstep(.27, .42, x)).mul(smoothstep(3.77, 3.62, x)).mul(smoothstep(.50, .44, pane).mul(.45).add(.55)).mul(smoothstep(.02, .07, t.y.sub(2.138).abs()).mul(.45).add(.55)), fold = N.z.abs().pow(2).mul(.75).add(.25);      // 透光只在窗洞範圍，窗框與橫檔投下較暗的影子；皺褶側面布料較厚、較暗
    m.userData.glow = vec3(.040, .36, .19).mul(w).mul(g).mul(lit.mul(.93).add(.07)).mul(fold).mul(U.night.oneMinus()).mul(1.15); return finish(m, c, skyVis(N, float(.3)));
  }
  if (name === 'net') { const m = S({ transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .8 }), t = T(name); return finish(m, [t.rgb, t.a], skyVis(N, float(.4))); }
  if (name === 'hall_floor') {                                         // 綠色 PU 地板：刮痕、鞋印使反光深淺不一
    const m = S({ roughness: .5, metalness: 0 }), g = T('grunge', wx.xz.mul(.11)), s = T('wear', wx.xz.mul(vec2(.9, .35))), worn = smoothstep(.35, .75, g.g).mul(.5).add(smoothstep(.2, .6, s.g).mul(.5)), c = mix(vec3(.050, .150, .112), vec3(.085, .185, .150), worn).mul(g.b.mul(.35).add(.82)), r = worn.mul(.35).add(.08);
    m.roughnessNode = r.add(.3); m.userData.glow = floorReflection(r, U.night).mul(worn.mul(.45).oneMinus()); return finish(m, c, float(.05));
  }
  if (name === 'perf_teal') {                                         // 沖孔鐵板：孔徑 26 mm、孔距 42 mm（uv 為公尺）。遠處改成平均透光率，不會閃爍
    const m = S({ transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .45, metalness: 0 }), q = uv().div(.042), w = max(dFdx(q).length(), dFdy(q).length()), d = fract(q).sub(.5).length(), hole = smoothstep(w.mul(.7).add(.02), w.mul(-.7).sub(.02), d.sub(.31)), far = smoothstep(.45, 1.1, w);
    return finish(m, [vec3(.075, .33, .285), mix(hole, float(.30), far).oneMinus()], skyVis(N, float(.4)));
  }
  if (name === 'pond') {                                              // 魚池：墨綠水面，兩組慢速交錯的細波；岸邊與雲影讓深淺不一
    const m = S({ roughness: .06, metalness: 0 }), t = U.time, a = wx.x.mul(5.1).add(wx.z.mul(3.3)).add(t.mul(.9)), b = wx.x.mul(-3.7).add(wx.z.mul(6.3)).sub(t.mul(.7)), g = T('grunge', wx.xz.mul(.21)).b, k = U.wind.mul(.010).add(.004);
    m.normalNode = cameraViewMatrix.transformDirection(vec3(sin(a).add(sin(b.mul(1.7)).mul(.6)).mul(k), 1, sin(b).add(sin(a.mul(1.9)).mul(.6)).mul(k)).normalize());
    return finish(m, mix(vec3(.036, .042, .014), vec3(.082, .084, .032), g), skyVis(vec3(0, 1, 0), float(.4)).mul(.5));      // 四周是樹與校舍，倒影裡的天空只佔一半
  }
  if (name === 'win_in') { const m = S({ roughness: .4 }); m.userData.glow = windowGlow(U.night); return finish(m, vec3(.05), float(.1)); }
  if (name === 'porch_lamp') { const m = S({ roughness: .4 }); m.userData.glow = vec3(1, .90, .72).mul(U.night.mul(2.6)); return finish(m, vec3(.55, .53, .48), skyVis(N, float(.4))); }
  if (name === 'hall_lamp') { const m = S({ roughness: .4 }); m.userData.glow = vec3(1, .94, .82).mul(U.night.mul(1.2).add(1.8)); return finish(m, vec3(.5), float(.2)); }
  if (/^decals/.test(name)) { const m = S({ transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), t = T(name); return finish(m, [t.rgb, t.a.mul(.85)], skyVis(N, float(.4))); }
  if (name === 'veh_ao') { const m = vehicle(S({ transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })), e = uv().sub(.5).abs().mul(2).oneMinus(), a = smoothstep(0, .30, e.x.mul(4.5).min(1)).mul(smoothstep(0, .85, e.y)); return finish(m, [vec3(.006), a.mul(.72)], float(1)); }      // 車底接觸陰影
  if (name === 'bird_ao') { const m = vehicle(S({ transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })), r = uv().sub(.5).length().mul(2); return finish(m, [vec3(.006), smoothstep(1, .25, r).mul(varying(attribute('aTint', 'vec3').x))], float(1)); }      // 鳥腳下的影子
  if (name === 'nest') {                                              // 架在樹上的巢 (seed > .5) 跟著樹枝擺動，不含葉片的抖動
    const m = S({ roughness: .95 }), p = positionLocal.toVar(), t = U.time, h = smoothstep(.2, 14, p.y), g = sin(t.mul(.75).add(p.x.mul(.11)).add(p.z.mul(.09))).mul(.6).add(sin(t.mul(1.7).add(p.x.mul(.27)).sub(p.z.mul(.2))).mul(.3)).add(.25), w = h.mul(h).mul(.16).mul(g).mul(U.wind).mul(aFade.z.greaterThan(.5).select(1, 0));
    m.positionNode = p.add(vec3(w, 0, w.mul(.55))); return finish(m, T(name).rgb, skyVis(N, float(.4)));
  }
  if (/^win_/.test(name)) {
    const m = S({ roughness: .07, metalness: 0 }), id = hash(floor(wx.x.mul(.31)).add(floor(wx.y.mul(.29)).mul(57)).add(floor(wx.z.mul(.31)).mul(131)));
    if (name === 'win_lit') m.userData.glow = mix(vec3(1, .62, .28), vec3(.85, .95, 1), id.greaterThan(.6).select(1, 0)).mul(id.mul(.7).add(.25)).mul(U.night).mul(.22);
    return finish(m, mix(vec3(.018, .024, .026), vec3(.05, .055, .052), id), skyVis(N, float(.5)));
  }
  if (name === 'lamp') { const c = vec3(1, .86, .62), m = S({ roughness: .4 }); m.userData.glow = c.mul(U.night.mul(2.6).add(.05)); return finish(m, c.mul(.5), float(1)); }

  const m = S({ roughness: .8, metalness: 0 }), bark = name.startsWith('bark'), kind = name; if (ROAD.test(name)) name = 'asphalt';
  const at = uv(), granite = name === 'granite_pink' || name === 'granite_grey';
  let sample = T;
  if (granite) sample = graniteSampler(at);
  else if (name === 'wall_stain' || name === 'wall_black') sample = retainingWallSampler(at);
  let c = baseColor(name, at, sample), r = float(.8), ao = float(1);
  if (GROUND.test(name)) { const far = baseColor(name, uv().mul(.31).add(.37)), k = T('grunge', wx.xz.mul(.045)).b; c = mix(c, far, smoothstep(.35, .7, k).mul(.55)); c = c.mul(mix(.80, 1.18, T('grunge', wx.xz.mul(.021).add(.3)).b)); if (name === 'asphalt') {
    c = mix(vec3(dot(c, vec3(.333))), c, .4).mul(1.05).add(.004);                                            // 補鋪的柏油：新的偏黑、細料飽滿，舊的泛白；龜裂只在部分區域出現
    if (kind !== name) { c = kind === 'asphalt_new' ? mix(c, vec3(.030), .42).mul(.80) : c.mul(1.22).add(.007); }
    const fresh = kind === 'asphalt_new', rd = T('grunge_road', wx.xz.mul(.13)), spot = smoothstep(.46, .66, T('grunge', wx.xz.mul(.017).add(.61)).b); c = c.mul(mix(.80, 1.20, rd.b)); c = mix(c, vec3(.011), smoothstep(.2, .75, rd.r).mul(fresh ? .12 : .82).mul(spot.mul(.8).add(fresh ? 0 : .2)));
  } }
  if (has(name + '_arm')) { const a = sample(name + '_arm', at); ao = a.r; r = a.g; m.metalnessNode = a.b; }
  if (has(name + '_n')) m.normalNode = normalMap(sample(name + '_n', at), vec2(name === 'asphalt' ? .8 : 1));
  if (granite) {
    // 讓深色礦粒和亮晶面在斜光下也能分辨。
    const mineral = smoothstep(.045, .30, dot(c, vec3(.30, .59, .11))).sub(.5);
    c = c.mul(mineral.mul(.38).add(1));
    r = r.sub(mineral.mul(.18));
  }
  if (name === 'class_wood') ({ color: c, rough: r } = woodFinish(at, c, r));
  if (WEATHER.test(name)) {                                           // 牆面：大尺度色差 + 垂直流痕 + 近地髒汙
    const g = T('grunge', wall.mul(.13)).b, s = T('grunge', vec2(wall.x.mul(.9), wall.y.mul(.07))).b, foot = smoothstep(1.1, 0, wx.y).mul(T('grunge', wall.mul(.6)).b);
    const soft = /^(wall_|tile_ochre|tile_tan|tile_apt|tile_house|tile_map|tile_wing|tile_amber|tile_tower|tile_brown)/.test(name);              // 校舍的漆面與磁磚較新，流痕較淡
    c = c.mul(soft ? mix(.90, 1.08, g) : mix(.80, 1.14, g)).mul(mix(1, soft ? .92 : .78, smoothstep(.55, .85, s).mul(N.y.abs().oneMinus()))).mul(mix(vec3(1), vec3(.60, .56, .49), foot.mul(.75))); r = r.add(g.sub(.5).mul(.18)).clamp(.15, 1);
  }
  m.roughnessNode = r;
  if (name === 'led') { m.userData.glow = T(name).rgb.mul(U.led); m.roughnessNode = float(.35); }
  if (name === 'bus_led') { vehicle(m); m.userData.glow = T(name).rgb.mul(mix(3.4, 1.1, U.night)); m.roughnessNode = float(.3); }
  if (/^flag/.test(name)) m.side = THREE.DoubleSide;
  if (bark) { m.positionNode = wind(); ao = ao.mul(attribute('color', 'vec4').x); }
  if (name === 'leaf_stem') { m.positionNode = wind(); c = vec3(.16, .22, .08); }
  return finish(m, c, ao.mul(skyVis(N, float(.5))));
}
/** 旗面：頂點由 cloth/view.js 每幀寫入（世界座標），aOld 是上一幀的位置。both：雙面印刷，背面的字也是正的 */
export function clothMaterial(tex, both) {
  const m = new THREE.MeshSSSNodeMaterial({ side: THREE.DoubleSide, roughness: .74, metalness: 0 }), t = uv(), c = T(tex, both ? vec2(select(faceDirection.lessThan(0), t.x.oneMinus(), t.x), t.y) : t).rgb.mul(.86); m.name = 'cloth_' + tex; m.userData.prevWorld = vec4(attribute('aOld', 'vec3'), 1);
  m.specularIntensityNode = float(.4); m.thicknessColorNode = c.mul(.55); m.thicknessDistortionNode = float(.2); m.thicknessAmbientNode = float(.05); m.thicknessAttenuationNode = float(.3); m.thicknessPowerNode = float(2); m.thicknessScaleNode = float(1.6);      // 逆光時布面微微透亮
  return finish(m, c, skyVis(normalWorld, float(.4)), .25);
}
export const material = name => mats[name] ??= make(name);
const NPAL = 256;                                                    // 靜態物件的色票寬度，同 lib_mesh.py 的 NPAL；車輛為 64
function paletteTexture(pal, names, W) {                                 // 四列：顏色、粗糙與金屬度、(空)、表面細節
  const d = new Uint16Array(W * 4 * 4), h = THREE.DataUtils.toHalfFloat; pal.forEach((p, i) => { for (let k = 0; k < 3; k++) d[i * 4 + k] = h(p[k]); d[i * 4 + 3] = h(1); d[(W + i) * 4] = h(p[3]); d[(W + i) * 4 + 1] = h(p[4]); d[(W + i) * 4 + 3] = h(1); surfaceOf(names[i]).forEach((v, k) => { d[(W * 3 + i) * 4 + k] = h(v); }); });
  const t = new THREE.DataTexture(d, W, 4, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
export function initMaterials(index, pal, names, veh) {
  files = index; palette = paletteTexture(pal, names, NPAL); vehPalette = paletteTexture(veh.palette, veh.paletteNames, 64); vehLamps = veh.paletteNames.filter(n => /^(lamp_|lens)/.test(n)); vehIndex = Object.fromEntries(veh.paletteNames.map((n, i) => [n, i])); const id = names.map((n, i) => /^(paint|court)_/.test(n) ? i : -1).filter(i => i >= 0); paint = [id[0], id.at(-1) + 1, names.findIndex(n => n.startsWith('court_'))];
}
// 陰影專用材質：不透明物共用一個，葉片只做鏤空
const shadowMats = {}; export function shadowMaterial(name) {
  const leaf = LEAF.test(name) && name !== 'leaf_stem', k = leaf ? name : 'solid'; if (shadowMats[k]) return shadowMats[k];
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }); m.name = 'shadow_' + k; if (leaf) m.maskShadowNode = T(name).a.greaterThan(.4); return shadowMats[k] = m;
}
// 先載 lo (小圖) 就能顯示，hi 在背景逐張換上
export async function loadTextures(loader, tier, onEach) {
  const want = files[tier].filter(n => nodes.has(n)); let i = 0;
  await Promise.all(Array.from({ length: tier === 'lo' ? 8 : 3 }, async () => { while (i < want.length) { const n = want[i++]; try {
    const t = await loader.loadAsync(`./tex/${tier}/${n}.ktx2`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = tier === 'lo' ? 4 : 8; t.colorSpace = textureKind(n) === 'color' ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true;
    const old = nodes.get(n)[0].value; for (const x of nodes.get(n)) x.value = t; old.dispose(); } catch (e) { console.warn('貼圖載入失敗', n, e); } onEach?.(1 / want.length); } }));
}

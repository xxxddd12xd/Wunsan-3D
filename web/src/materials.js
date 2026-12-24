// 材質：PBR 掃描貼圖 (KTX2)、天空可見度體積 AO、世界座標髒汙、葉片透光與風、LOD 抖動淡入淡出
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, attribute, uniform, uniformArray, texture, texture3D, uv, positionWorld, positionLocal, normalWorld, normalViewGeometry, normalMap, screenCoordinate, interleavedGradientNoise, float, int, vec2, vec3, vec4, mix, smoothstep, sin, fract, floor, max, dFdx, dFdy, dot, log2, select, varying, hash } from 'three/tsl';

export const U = { time: uniform(0), wind: uniform(1), night: uniform(0), debug: uniform(0), frame: uniform(0), vis: uniform(0), led: uniform(1) };
const px = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; };
const nodes = new Map();                                              // 貼圖名 -> 所有引用它的 texture node，換級時直接換 value
const T = (name, at) => { const n = texture(px(128, 128, name.endsWith('_n') ? 255 : 128), at ?? uv()); if (!nodes.has(name)) nodes.set(name, []); nodes.get(name).push(n); return n; };

// ---------- 天空可見度體積：離線烘焙的大範圍環境遮蔽 (一階球諧) ----------
export const VOL = { min: [-60, 0, -55], size: [120, 20, 90], dim: [192, 32, 144] };
const volTex = new THREE.Data3DTexture(new Uint8Array([255, 128, 191, 128]), 1, 1, 1); volTex.needsUpdate = true; const volNode = texture3D(volTex);
export function setVolume(bytes) { const [x, y, z] = VOL.dim, t = new THREE.Data3DTexture(bytes, x, y, z); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; volNode.value = t; U.vis.value = 1; }
const skyVis = Fn(([n, push]) => {
  const p = positionWorld.add(n.mul(push)).sub(vec3(...VOL.min)).div(vec3(...VOL.size)).toVar();
  const e = p.sub(.5).abs(), inside = float(1).sub(smoothstep(.44, .5, max(e.x, e.z))).mul(float(1).sub(smoothstep(.85, 1, p.y)));
  const s = volNode.sample(p.clamp(.004, .996)).toVar(), d = s.yzw.mul(2).sub(1), k = float(1.6);
  const v = s.x.add(dot(n, d).mul(k)).div(n.y.mul(.5).mul(k).add(1)).clamp(.04, 1);
  return mix(1, v.pow(.55).mul(.70).add(.30), inside.mul(U.vis));      // 提亮項近似多次反彈
});

// ---------- 夜間燈光：著色器內累加，白天以動態分支整段跳過 ----------
const NL = 14; export const lampPos = Array.from({ length: NL }, () => new THREE.Vector4(0, -99, 0, 1)), lampCol = Array.from({ length: NL }, () => new THREE.Vector3());
const uPos = uniformArray(lampPos, 'vec4'), uCol = uniformArray(lampCol, 'vec3');
const lampLight = Fn(([n, wrap]) => {
  const sum = vec3(0).toVar();
  If(U.night.greaterThan(.01), () => { Loop(NL, ({ i }) => {
    const L = uPos.element(i), d = L.xyz.sub(positionWorld).toVar(), l = d.length().toVar(), f = l.div(L.w).pow(4).oneMinus().saturate();
    sum.addAssign(uCol.element(i).mul(dot(n, d.div(l)).add(wrap).div(wrap.add(1)).saturate()).mul(f.mul(f)).div(l.mul(l).add(.4)));
  }); });
  return sum.mul(U.night);
});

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

const GROUND = /^(asphalt|grass|soil|paving)$/, WEATHER = /^(tile_|brick_|concrete|white_wall|beige|granite|roof_)/, LEAF = /^leaf_/;
export const mats = {}; let files = { lo: [], hi: [] }, palette, paint = [0, 0];
const has = n => files.lo.includes(n);

function finish(m, color, ao, wrap = 0) {
  m.colorNode = Array.isArray(color) ? vec4(lodTint(color[0]), color[1]) : lodTint(color); m.maskNode = lodMask();
  m.aoNode = ao; const lamp = lampLight(normalWorld, float(wrap)).mul(color[0] ?? color).mul(.32); m.emissiveNode = m.userData.glow ? lamp.add(m.userData.glow) : lamp; return m;
}
function make(name) {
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
    const m = S({}), P = r => texture(palette, vec2(uv().x, r)); let c = P(.25).rgb; const rm = P(.75), i = uv().x.mul(64);
    const g = T('grunge', wx.xz.mul(.55)).g, g2 = T('grunge', wx.xz.mul(.07)).b, road = i.greaterThan(paint[0]).and(i.lessThan(paint[1]));   // 路面標線磨損
    c = c.mul(mix(.86, 1.08, T('grunge', wall.mul(.23)).b)); c = mix(c, mix(c.mul(.92), vec3(.15, .15, .148), smoothstep(.62, .82, g.mul(.72).add(g2.mul(.42))).mul(.8)), select(road, 1, 0));
    m.roughnessNode = rm.r; m.metalnessNode = rm.g; return finish(m, c, skyVis(N, float(.4)));
  }
  if (name === 'glass') { const m = new THREE.MeshPhysicalNodeMaterial({ transparent: true, depthWrite: false, roughness: .05, metalness: 0, side: THREE.DoubleSide }); m.name = name; m.opacityNode = float(.34); m.ior = 1.52; return finish(m, vec3(.06, .085, .085), float(1)); }
  if (name === 'decals') { const m = S({ transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), t = T(name); return finish(m, [t.rgb, t.a.mul(.85)], skyVis(N, float(.4))); }
  if (/^win_/.test(name)) {
    const m = S({ roughness: .07, metalness: 0 }), id = hash(floor(wx.x.mul(.31)).add(floor(wx.y.mul(.29)).mul(57)).add(floor(wx.z.mul(.31)).mul(131)));
    if (name === 'win_lit') m.userData.glow = mix(vec3(1, .62, .28), vec3(.85, .95, 1), id.greaterThan(.6).select(1, 0)).mul(id.mul(.7).add(.25)).mul(U.night).mul(.22);
    return finish(m, mix(vec3(.018, .024, .026), vec3(.05, .055, .052), id), skyVis(N, float(.5)));
  }
  if (/^(lamp|signal_)/.test(name)) { const c = { lamp: vec3(1, .86, .62), signal_red: vec3(1, .03, .01), signal_green: vec3(.03, 1, .45) }[name], m = S({ roughness: .4 }); m.userData.glow = c.mul(name === 'lamp' ? U.night.mul(2.6).add(.05) : U.night.oneMinus().mul(2.4).add(.8)); return finish(m, c.mul(.5), float(1)); }

  const m = S({ roughness: .8, metalness: 0 }), bark = name.startsWith('bark'); let at = uv(), c = T(name).rgb, r = float(.8), ao = float(1);
  if (GROUND.test(name)) { const far = T(name, uv().mul(.31).add(.37)).rgb, k = T('grunge', wx.xz.mul(.045)).b; c = mix(c, far, smoothstep(.35, .7, k).mul(.55)); c = c.mul(mix(.80, 1.18, T('grunge', wx.xz.mul(.021).add(.3)).b)); if (name === 'asphalt') c = mix(vec3(dot(c, vec3(.333))), c, .4).mul(1.05).add(.004); }
  if (has(name + '_arm')) { const a = T(name + '_arm'); ao = a.r; r = a.g; m.metalnessNode = a.b; }
  if (has(name + '_n')) m.normalNode = normalMap(T(name + '_n'), vec2(name === 'asphalt' ? .8 : 1));
  if (WEATHER.test(name)) {                                           // 牆面：大尺度色差 + 垂直流痕 + 近地髒汙
    const g = T('grunge', wall.mul(.13)).b, s = T('grunge', vec2(wall.x.mul(.9), wall.y.mul(.07))).b, foot = smoothstep(1.1, 0, wx.y).mul(T('grunge', wall.mul(.6)).b);
    c = c.mul(mix(.80, 1.14, g)).mul(mix(1, .78, smoothstep(.55, .85, s).mul(N.y.abs().oneMinus()))).mul(mix(vec3(1), vec3(.60, .56, .49), foot.mul(.75))); r = r.add(g.sub(.5).mul(.18)).clamp(.15, 1);
  }
  m.roughnessNode = r;
  if (name === 'led') { m.userData.glow = T(name).rgb.mul(U.led); m.roughnessNode = float(.35); }
  if (/^flag/.test(name)) m.side = THREE.DoubleSide;
  if (bark) { m.positionNode = wind(); ao = ao.mul(attribute('color', 'vec4').x); }
  if (name === 'leaf_stem') { m.positionNode = wind(); c = vec3(.16, .22, .08); }
  return finish(m, c, ao.mul(skyVis(N, float(.5))));
}
export const material = name => mats[name] ??= make(name);
export function initMaterials(index, pal, names) {
  files = index; const d = new Uint16Array(64 * 2 * 4), h = THREE.DataUtils.toHalfFloat; pal.forEach((p, i) => { for (let k = 0; k < 3; k++) d[i * 4 + k] = h(p[k]); d[i * 4 + 3] = h(1); d[(64 + i) * 4] = h(p[3]); d[(64 + i) * 4 + 1] = h(p[4]); d[(64 + i) * 4 + 3] = h(1); });
  palette = new THREE.DataTexture(d, 64, 2, THREE.RGBAFormat, THREE.HalfFloatType); palette.minFilter = palette.magFilter = THREE.NearestFilter; palette.needsUpdate = true; const id = names.map((n, i) => /^(paint|court)_/.test(n) ? i : -1).filter(i => i >= 0); paint = [id[0], id.at(-1) + 1];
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
    const t = await loader.loadAsync(`./tex/${tier}/${n}.ktx2`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = tier === 'lo' ? 4 : 8; t.colorSpace = /(_n|_arm|^grunge)$/.test(n) ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.needsUpdate = true;
    const old = nodes.get(n)[0].value; for (const x of nodes.get(n)) x.value = t; old.dispose(); } catch (e) { console.warn('貼圖載入失敗', n, e); } onEach?.(1 / want.length); } }));
}

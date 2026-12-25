// 光照：HDRI 天空混合、IBL、兩段快取陰影、高度霧、夜間燈具
import * as THREE from 'three/webgpu';
import { Fn, If, uniform, texture, positionWorld, positionWorldDirection, cameraPosition, float, vec2, vec3, vec4, mix, smoothstep, max, abs, atan, asin, dot, exp, fog, shadow } from 'three/tsl';
import { U, lampPos, lampCol } from './materials.js';
const { clamp, lerp, degToRad, smoothstep: sstep } = THREE.MathUtils, KEYS = ['day', 'gold', 'dusk', 'night'], HEADLIGHT = lampPos.length - 1;      // 最後一盞夜間燈保留給車頭燈

class LwLight extends THREE.Object3D { constructor() { super(); this.target = new THREE.Object3D(); } }
// 固定於世界座標的兩段陰影：校門 36m 見方 (每像素約 1cm) + 全區 210m，只有太陽或門移動時才重畫。
// 第三段只畫行駛中的車輛（圖層 3），跟著最近的車移動並每幀重畫；面數少，成本低，靜態陰影因此維持快取
class Cascades extends THREE.ShadowBaseNode {
  constructor(light, defs) {
    super(light); this.defs = defs.map(d => { const l = new LwLight(); l.castShadow = true; const s = light.shadow.clone(); s.mapSize.setScalar(d.size); const c = s.camera; c.left = c.bottom = -d.r; c.right = c.top = d.r; c.near = 1; c.far = d.depth * 2; c.layers.mask = 1 << d.layer; c.updateProjectionMatrix(); s.autoUpdate = false; s.needsUpdate = true; s.bias = d.bias; s.normalBias = d.normalBias; s.radius = d.radius; l.shadow = s; return { ...d, l, s }; });
    this.mat = uniform(new THREE.Matrix4());
  }
  /** 全區陰影只涵蓋約 210 m：鏡頭往東走遠時，整段移到公園路東段；走進操場時移到球場與田徑場 */
  shift(x, z = 4) { const d = this.defs[1]; if ((d.center.x === x && d.center.z === z) || !this.dir) return; d.center.x = x; d.center.z = z; d.l.position.copy(d.center).addScaledVector(this.dir, d.depth); d.l.target.position.copy(d.center); d.l.updateMatrixWorld(); d.l.target.updateMatrixWorld(); d.s.needsUpdate = true; }
  follow(p) { const d = this.defs[2]; d.center.copy(p); d.l.position.copy(p).addScaledVector(this.dir, d.depth); d.l.target.position.copy(p); d.l.updateMatrixWorld(); d.l.target.updateMatrixWorld(); d.s.needsUpdate = true; }
  place(dir) { this.dir = dir; for (const d of this.defs) { d.l.position.copy(d.center).addScaledVector(dir, d.depth); d.l.target.position.copy(d.center); d.l.updateMatrixWorld(); d.l.target.updateMatrixWorld(); d.s.needsUpdate = true; } const c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); c.position.copy(dir); c.lookAt(0, 0, 0); c.updateMatrixWorld(); const d = this.defs[0]; this.mat.value.makeScale(1 / d.r, 1 / d.r, 1).multiply(c.matrixWorldInverse).multiply(new THREE.Matrix4().makeTranslation(-d.center.x, -d.center.y, -d.center.z)); }
  setup() {
    this.nodes ??= this.defs.map(d => shadow(d.l, d.s));
    return Fn(b => { this.setupShadowPosition(b); const p = this.mat.mul(vec4(positionWorld, 1)).xy.abs(), near = max(p.x, p.y).lessThan(.97), r = float(1).toVar(); If(near, () => { r.assign(this.nodes[0]); }).Else(() => { r.assign(this.nodes[1]); }); return r.mul(this.nodes[2]); })();
  }
}

export class Lighting {
  constructor(renderer, scene, size, B) {
    Object.assign(this, { renderer, scene }); const sun = this.sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true; scene.add(sun, sun.target);
    this.csm = new Cascades(sun, [{ size, r: 19, depth: 190, layer: 1, center: B(0, 1, 2), bias: -.00008, normalBias: .012, radius: 2.2 }, { size, r: 105, depth: 190, layer: 2, center: B(0, -4, 0), bias: -.0004, normalBias: .09, radius: 1.3 }, { size: Math.min(size, 2048), r: 24, depth: 120, layer: 3, center: B(0, 0, -50), bias: -.0004, normalBias: .03, radius: 1.6 }]); sun.shadow.shadowNode = this.csm; for (const d of this.csm.defs) scene.add(d.l, d.l.target);
    this.u = { w: KEYS.map(() => uniform(0)), rot: KEYS.map(() => uniform(0)), dir: uniform(new THREE.Vector3(0, 1, 0)), disc: uniform(new THREE.Color(0)), ground: uniform(new THREE.Color(0)), fog: uniform(new THREE.Color(0)), glow: uniform(new THREE.Color(0)), dens: uniform(.0016) };
  }
  async load(onEach) {
    const L = new THREE.TextureLoader(); this.info = await (await fetch('./sky/sky.json')).json();
    this.tex = await Promise.all(KEYS.map(async k => { const t = await L.loadAsync(`./sky/${k}.jpg`); t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; onEach?.(); return t; })); this.build();
  }
  build() {
    const u = this.u, d = positionWorldDirection, sky = Fn(([d, bg]) => {
      const phi = atan(d.z, d.x), el = asin(d.y.clamp(-1, 1)).div(Math.PI / 2), c = vec3(0).toVar();
      KEYS.forEach((k, i) => If(u.w[i].greaterThan(.0005), () => { const v = texture(this.tex[i], vec2(phi.add(u.rot[i]).div(Math.PI * 2).add(.5), el.clamp(.002, .998))).level(0).rgb.pow(2.2).min(.97); c.addAssign(v.div(v.oneMinus()).mul(u.w[i]).mul(k === 'night' ? vec3(.62, .85, 1.4) : vec3(1))); }));
      const s = dot(d, u.dir).saturate(); c.addAssign(u.disc.mul(smoothstep(.99992, .99997, s).mul(60).add(s.pow(900).mul(.9)).add(s.pow(60).mul(.05))).mul(bg));
      return mix(mix(u.fog, u.ground, bg.oneMinus()), c, smoothstep(-.01, .05, d.y));
    });
    const mk = bg => { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false, fog: false }); m.name = 'sky' + bg; m.colorNode = sky(d, float(bg)); const o = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), m); o.frustumCulled = false; o.renderOrder = -10; return o; };
    this.sky = mk(1); this.scene.add(this.sky); this.envScene = new THREE.Scene(); this.envScene.add(mk(0)); this.pmrem = new THREE.PMREMGenerator(this.renderer);
    const v = positionWorld.sub(cameraPosition), dist = v.length(), h = max(positionWorld.y, 0).mul(-.022).exp(), a = float(1).sub(exp(dist.sub(25).max(0).mul(u.dens).mul(h).negate()));   // 高度霧 + 朝陽光方向的散射
    this.scene.fogNode = fog(mix(u.fog, u.glow, dot(v.div(dist), u.dir).saturate().pow(6)), a);
  }
  setTime(h, bake) {
    const { u, sun, scene, info } = this, t = (h - 6) / 12, elev = Math.sin(t * Math.PI) * 68, az = lerp(118, -62, clamp(t, -.1, 1.1));
    const dir = new THREE.Vector3().setFromSphericalCoords(1, degToRad(90 - elev), degToRad(az * .75)), day = sstep(elev, 9, 30), night = 1 - sstep(elev, -9, 1.5), low = Math.max(0, 1 - day - night), dusk = t > .5 ? 1 - sstep(elev, 3, 15) : 0;
    const W = [day, low * (1 - dusk), low * dusk, night], G = [1, .62, .30, .022]; const fogc = new THREE.Color(0, 0, 0); let sum = 0;
    KEYS.forEach((k, i) => { u.w[i].value = W[i] * G[i]; const phi = Math.atan2(dir.z, dir.x); u.rot[i].value = (info[k].az / 360 - .5) * Math.PI * 2 - phi; const c = info[k].horizon; fogc.r += c[0] * W[i] * G[i]; fogc.g += c[1] * W[i] * G[i]; fogc.b += c[2] * W[i] * G[i]; sum += W[i] * G[i]; });
    const up = elev > .8, warm = 1 - sstep(elev, 4, 34), ld = up ? dir : new THREE.Vector3(.35, .8, .45).normalize(); u.dir.value.copy(dir); this.csm.place(ld); sun.position.copy(ld).multiplyScalar(100); this.dir = ld;
    sun.color.set(0xfff1de).lerp(new THREE.Color(0xff8a3c), warm * .85); if (!up) sun.color.set(0x8aa6e0); sun.intensity = up ? 12 * sstep(elev, .8, 22) + .35 : .22;
    u.disc.value.copy(sun.color).multiplyScalar(up ? Math.min(6, sun.intensity) : 0); u.fog.value.copy(fogc).multiplyScalar(.82); u.glow.value.copy(fogc).lerp(sun.color.clone().multiplyScalar(sum * 1.9), .5); u.ground.value.copy(sun.color).multiplyScalar(sun.intensity * Math.max(0, ld.y) * .045).add(fogc.clone().multiplyScalar(.16)); this.dens = u.dens.value = lerp(.0026, .0015, day);
    this.night = 1 - sstep(elev, -4, 7); U.night.value = this.night; U.led.value = lerp(1.5, .26, this.night); this.exposure = lerp(lerp(3.3, 1.45, sstep(elev, -9, 4)), .62, sstep(elev, 2, 30)); this.renderer.toneMappingExposure = this.exposure;
    if (bake) { const rt = this.pmrem.fromScene(this.envScene, 0, .1, 2000); scene.environment = rt.texture; this.env?.dispose(); this.env = rt; }
  }
  lamps(list) { list.forEach(([p, r, c, i], k) => { lampPos[k].set(p.x, p.y, p.z, r); const q = new THREE.Color(c).multiplyScalar(i); lampCol[k].set(q.r, q.g, q.b); }); }
  /** 行駛車輛：最近一輛的位置（陰影範圍中心）與車頭燈位置；沒有車時傳 null */
  vehicle(p, head) { if (p) this.csm.follow(p); else if (this.had) this.csm.defs[2].s.needsUpdate = true; this.had = !!p; const k = HEADLIGHT; if (p) { lampPos[k].set(head.x, head.y, head.z, 13); lampCol[k].set(1, .93, .8).multiplyScalar(11); } else lampCol[k].set(0, 0, 0); }
  haze(y) { this.u.dens.value = this.dens * (1 - .85 * sstep(y, 20, 140)); }
  focus(x, y = 0) { const c = this.csm.defs[1].center; if (y > 78 || (y > 66 && c.z < -50)) this.csm.shift(-20, -130); else if (x < -136) this.csm.shift(-150); else if (x < -66 && x > -124) this.csm.shift(-60); else if (x > -54) this.csm.shift(0); }   // 後門一帶兩側都看得到；更遠只有自由模式會到
  redraw(far) { this.csm.defs[0].s.needsUpdate = true; if (far) this.csm.defs[1].s.needsUpdate = true; }
}

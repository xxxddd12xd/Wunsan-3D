// 學生活動中心室內：採光、地板反光與可走上去的地坪。範圍與 blender/lib_campus.py 的 hall() 相同（three 座標：x 西正，y 高，z = -南）
import { Fn, If, abs, cameraPosition, clamp, dot, float, floor, fract, hash, max, min, mix, positionWorld, reflect, smoothstep, vec2, vec3 } from 'three/tsl';

const FL = 5.35, X0 = -67.9, X1 = -24.12, XL = -19.32, ZN = -27.32, ZS = -57.68, ZM = -42.5, GX = -3.5;      // 地坪高、東牆、西牆、門廳外牆、北牆、南牆、中軸
/** 是否在室內（0 或 1）。上緣沿天花剖面，外面的斜屋頂才不會被算進來 */
const local = p => p.sub(vec3(GX, 0, 0));                            // 整棟的東西平移 (lib_campus.py 的 GX)；本檔的尺寸都是平移前的
export const insideHall = q => {
  const p = local(q);
  const d = min(p.z.sub(ZS), float(ZN).sub(p.z)), top = min(d.mul(.42).add(8.0), 10.9).add(FL + .3);
  const main = p.x.greaterThan(X0).and(p.x.lessThan(X1)).and(d.greaterThan(-.17)).and(p.y.lessThan(top)), lobby = p.x.greaterThanEqual(X1).and(p.x.lessThan(XL)).and(p.z.lessThan(-38.02)).and(p.z.greaterThan(-47.38)).and(p.y.lessThan(FL + 2.74));
  return p.y.greaterThan(FL - .4).and(main.or(lobby));
};
/** 室內照度：兩側高窗、北側落地窗與大門的日光，加上天花吊燈（夜間為主） */
export const hallLight = Fn(([n, night]) => {
  const p = local(positionWorld), y = p.y.sub(FL), sum = vec3(0).toVar(), day = night.oneMinus(), from = (x, h, z, k, fall) => { const v = vec3(x, float(FL + h), z).sub(p), d = v.length(); return dot(n, v.div(d)).mul(.72).add(.28).max(0).mul(k).div(d.mul(d).mul(fall).add(1)); };
  const stage = smoothstep(-58.2, -59.6, p.x), under = smoothstep(9.9, 11.4, abs(p.z.sub(ZM))).mul(smoothstep(3.4, 2.4, y)), along = clamp(p.x, -57, -25);
  const sky = from(along, 6.35, float(ZN), .62, .020).add(from(along, 6.35, float(ZS), .62, .020)).mul(under.mul(.8).oneMinus());
  const low = from(along, 1.7, float(ZN), .55, .06).mul(smoothstep(-58, -54, p.x)), door = from(float(-19.6), 1.3, float(ZM), .75, .05);
  const amb = n.y.mul(.05).add(.15).mul(under.mul(.35).oneMinus()).mul(mix(1, .45, smoothstep(7.6, 9.8, y)));
  sum.addAssign(vec3(1, .985, .95).mul(sky.add(low).add(door).add(amb)).mul(mix(1, .34, stage)).mul(day).mul(2.5));
  const down = n.y.mul(.5).add(.5).mul(.34).add(.10).mul(under.mul(.55).oneMinus()).mul(mix(1, .5, stage));      // 複金屬吊燈
  return sum.add(vec3(1, .93, .80).mul(down).mul(night.mul(.42).add(day.mul(.16))));
});
/** 門廊天花的兩組燈具，夜間點亮（全場 15 盞燈的名額已滿，這裡只照門廊範圍） */
export const porchLight = Fn(([n, night]) => {
  const p = local(positionWorld), sum = vec3(0).toVar();
  If(night.greaterThan(.01).and(p.x.greaterThan(XL - .02)).and(p.x.lessThan(-3)).and(p.z.lessThan(-34)).and(p.z.greaterThan(-52)).and(p.y.lessThan(FL + 4.76)), () => {
    for (const z of [-40.6, -45.0]) { const d = vec3(-14.8, FL + 4.5, z).sub(p), l = d.length(); sum.addAssign(vec3(1, .90, .72).mul(dot(n, d.div(l)).mul(.8).add(.2).max(0)).mul(1.5).div(l.mul(l).mul(.16).add(1)).mul(smoothstep(-3, -8, p.x)).mul(smoothstep(8.5, 5, p.z.add(42.8).abs()))); }
  }); return sum.mul(night);
});
/** 亮面 PU 地板：反射兩側高窗、北側落地窗、紅絨幕與天花 */
export const floorReflection = Fn(([rough, night]) => {
  const p = local(positionWorld), v = positionWorld.sub(cameraPosition).normalize(), r = reflect(v, vec3(0, 1, 0)).toVar(), day = night.oneMinus(), blur = rough.mul(2).add(.25);
  const zw = mix(float(ZS), float(ZN), r.z.greaterThan(0).select(1, 0)), tz = zw.sub(p.z).div(r.z.abs().max(1e-3).mul(r.z.sign())), tx = float(-58.4).sub(p.x).div(r.x.min(-1e-3)), ty = float(9.8).div(r.y.max(1e-3)), c = vec3(.030, .030, .032).toVar();
  If(tz.greaterThan(0).and(tz.lessThan(ty)).and(tz.lessThan(tx.greaterThan(0).select(tx, float(1e4)))), () => {
    const h = r.y.mul(tz), x = p.x.add(r.x.mul(tz)), band = (a, b) => smoothstep(float(a).sub(blur), float(a).add(blur), h).mul(smoothstep(float(b).add(blur), float(b).sub(blur), h)), cell = fract(x.add(57.2).div(2.72)), gap = smoothstep(0, .12, cell).mul(smoothstep(.62, .50, cell));
    const hi = band(5.45, 7.25).mul(gap).mul(smoothstep(-57.8, -55, x)), lo = band(.95, 2.45).mul(r.z.greaterThan(0).select(1, 0)).mul(smoothstep(-57, -50, x)).mul(smoothstep(.02, .20, r.z.abs()));
    c.assign(mix(vec3(.10, .095, .085), vec3(.012, .035, .020), band(2.7, 3.5)).mul(day.mul(.8).add(.2))); c.addAssign(vec3(.92, .97, 1).mul(hi.mul(2.0).add(lo.mul(2.3))).mul(day));
  }).ElseIf(tx.greaterThan(0).and(tx.lessThan(ty)), () => { const h = r.y.mul(tx), z = p.z.add(r.z.mul(tx)).sub(ZM).abs(); c.assign(mix(vec3(.13, .12, .105), mix(vec3(.17, .16, .15), vec3(.050, .003, .007), max(smoothstep(4.6, 5.6, z), smoothstep(5.6, 6.4, h))), smoothstep(9.9, 9.4, z).mul(smoothstep(1.0, 1.4, h))).mul(day.mul(.7).add(.3))); });
  const f = float(1).sub(r.y.clamp(0, 1)).pow(5).mul(.90).add(.045); return c.mul(f);
});
export const windowGlow = night => { const p = positionWorld, k = hash(floor(vec2(p.x.mul(1.37), p.y.mul(.9)))).mul(.25).add(.85); return mix(vec3(2.6, 2.75, 2.85).mul(k), vec3(.010, .014, .024), night); };

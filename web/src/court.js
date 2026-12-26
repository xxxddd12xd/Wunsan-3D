// 圖書資訊大樓下方穿堂、學務處門廳與西南翼通道的採光。範圍同 blender/lib_court.py（three 座標：x 西正，y 高，z = -南）
import { Fn, If, dot, exp, float, max, positionWorld, select, smoothstep, vec3 } from 'three/tsl';

const FL = 6.606, CE = 9.6, XE = 22.3, XW = 33.02, N = 81.0, S = 98.32, LOBBY = 106.9, OX = 40.98, PX = 45.42, PS = 110;      // 地坪、天花、東緣、西緣、北牆、門廳北界、門廳南牆、通道東西緣與南緣
const south = () => positionWorld.z.negate();
const hall = () => { const p = positionWorld, s = south(), h = p.y.greaterThan(FL - .5); return h.and(s.greaterThan(N)).and(p.x.greaterThan(XE)).and(s.lessThan(S).and(p.x.lessThan(XW)).and(p.y.lessThan(CE)).or(s.greaterThanEqual(S).and(s.lessThan(LOBBY)).and(p.x.lessThan(34.62)).and(p.x.greaterThan(28.6)).and(p.y.lessThan(CE)))); };
const wing = () => { const p = positionWorld, s = south(); return p.x.greaterThan(OX).and(p.x.lessThan(PX)).and(s.greaterThan(98.4)).and(s.lessThan(PS)).and(p.y.lessThan(9.96)).and(p.y.greaterThan(6)); };
/** 入口大樓梯、挑空與二樓走廊（blender/lib_entry.py）；一樓的穿堂與門廳由 hall() 處理，要先判斷 */
const entry = () => { const p = positionWorld, s = south(); return p.x.greaterThan(19.7).and(p.x.lessThan(33.02)).and(s.greaterThan(90.38)).and(s.lessThan(107.95)).and(p.x.greaterThan(XE).or(s.greaterThan(97.9))).and(p.y.greaterThan(FL - .5)).and(p.y.lessThan(13.24)); };
export const insideCourt = () => hall().or(wing()).or(entry());
/** 天空可見度：只從西側（庭園）與東側（平台）兩個開口進光，越深越暗；門廳只剩北面來的漫射光。天花只收到地面反光 */
export const courtVis = Fn(([n]) => {
  const p = positionWorld, s = south(), v = float(1).toVar();
  If(hall(), () => {
    const deep = exp(max(s.sub(S), 0).mul(-.24)), w = exp(float(XW).sub(p.x).max(0).mul(-.17)), e = exp(p.x.sub(XE).max(0).mul(-.24)), up = n.y.max(0).mul(.30), down = n.y.negate().max(0);
    const west = w.mul(n.x.mul(.5).add(.5).mul(.55).add(up)), east = e.mul(n.x.negate().mul(.5).add(.5).mul(.40).add(up.mul(.7))), lob = smoothstep(S, S + 1, s).mul(n.z.mul(.5).add(.5)).mul(.24);
    const corner = smoothstep(0, .7, p.y.sub(FL)).mul(.22).add(.78);
    v.assign(west.add(east).mul(deep).add(lob.mul(deep)).add(.115).mul(down.mul(.12).oneMinus()).mul(corner));
  }).ElseIf(wing(), () => {
    const w = exp(float(PX).sub(p.x).max(0).mul(-.20)), a = exp(s.sub(98.4).max(0).mul(-.30)).add(exp(float(PS).sub(s).max(0).mul(-.30))).min(1);
    v.assign(w.mul(n.x.mul(.5).add(.5).mul(.50).add(n.y.max(0).mul(.22))).add(a.mul(.30)).add(.12).mul(n.y.negate().max(0).mul(.35).oneMinus()));
  }).ElseIf(entry(), () => {                                            // 東面整片開口最亮；二樓走廊從西側欄杆進光，往南漸暗
    const e = exp(p.x.sub(18).max(0).mul(-.13)), w = exp(float(XW).sub(p.x).max(0).mul(-.20)).mul(smoothstep(9.9, 10.6, p.y)).mul(exp(s.sub(98.3).max(0).mul(-.42))), up = n.y.max(0).mul(.30);
    v.assign(e.mul(n.x.negate().mul(.5).add(.5).mul(.55).add(up).add(.10)).add(w.mul(n.x.mul(.5).add(.5).mul(.55).add(up))).add(.10).mul(n.y.negate().max(0).mul(.25).oneMinus()));
  });
  return v.clamp(.05, 1);
});
export const courtSky = Fn(([n]) => courtVis(n).mul(.30));                              // 天光偏藍，室內只留三成；其餘改由 courtLight 的中性日光（地面與牆面的反光）補足
/** 夜間：穿堂的嵌燈與通道的日光燈（全場燈具名額已滿，這裡只照自己的範圍） */
const LAMPS = [[24.6, 85.5], [28.9, 85.5], [31.0, 91.5], [27.4, 90.2], [29.9, 97.2], [31.6, 102.6]], UPPER = [[18.4, 101.4], [29.5, 92.8], [31.6, 97.4], [31.6, 104.0], [24.4, 101.6], [27.6, 107.0]];
export const courtLight = Fn(([n, night]) => {
  const sum = vec3(0).toVar(), p = positionWorld;
  If(night.greaterThan(.01), () => {
    If(hall(), () => { for (const [x, y] of LAMPS) { const d = vec3(x, CE - .1, -y).sub(p), l = d.length().max(.4); sum.addAssign(vec3(1, .90, .74).mul(dot(n, d.div(l)).mul(.72).add(.28).max(0)).mul(.34).div(l.mul(l).mul(.10).add(1))); } })
      .ElseIf(entry(), () => { for (const [x, y] of UPPER) { const d = vec3(x, 13.1, -y).sub(p), l = d.length().max(.4); sum.addAssign(vec3(1, .92, .78).mul(dot(n, d.div(l)).mul(.72).add(.28).max(0)).mul(.36).div(l.mul(l).mul(.09).add(1))); } })
      .ElseIf(wing(), () => { for (const y of [100.6, 104.5, 108.2]) { const d = vec3(42.65, 9.8, -y).sub(p), l = d.length().max(.4); sum.addAssign(vec3(.94, 1, .97).mul(dot(n, d.div(l)).mul(.72).add(.28).max(0)).mul(.32).div(l.mul(l).mul(.12).add(1))); } });
  });
  sum.mulAssign(night); If(insideCourt().and(night.lessThan(.99)), () => { sum.addAssign(vec3(1, .985, .95).mul(courtVis(n)).mul(night.oneMinus()).mul(1.25)); });
  return sum;
});

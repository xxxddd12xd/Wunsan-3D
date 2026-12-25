"""車輛建模 -> build/vehicles.glb + web/public/models/vehicles.json
用法: blender -b --factory-startup -P 5_build_vehicles.py
車種參考台灣道路常見的房車、跨界休旅、計程車、七人座與小貨車，尺寸為概略值；公車依「橘12」照片比例推估。
每輛車 = 車身 (Veh_*) + 共用車輪 (Wheel_*)，公車另有車門葉片 (BusLeaf*)，由網頁端組裝"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import lib_mesh; lib_mesh.NPAL = 64                                          # 車輛的色票寬度，同 materials.js 的 vehPalette
from lib_vehicles import *
load_font(); scn = bpy.context.scene

# 調色盤：paint 由每輛車的車色相乘；lamp_* 依車輛狀態發光（見 web/src/materials.js）
for n, c, r, m in (('paint', (1, 1, 1), .30, 0), ('black', (.012, .012, .013), .6, 0), ('rubber', (.018, .018, .019), .88, 0), ('plastic', (.035, .035, .037), .62, 0), ('chrome', (.62, .63, .64), .16, 1), ('steel_bright', (.50, .505, .51), .26, 1), ('alloy', (.27, .28, .29), .34, .9), ('steel', (.20, .20, .21), .45, .8), ('steel_dark', (.10, .10, .105), .5, .7),
                   ('glass', (.012, .016, .018), .045, 0), ('white', (.66, .66, .64), .38, 0), ('grey', (.22, .22, .22), .6, 0), ('red', (.60, .025, .02), .35, 0), ('yellow', (.80, .42, .03), .45, 0), ('plate', (.72, .72, .70), .5, 0), ('interior', (.045, .046, .05), .85, 0), ('bed', (.09, .12, .16), .7, .1), ('lens', (.30, .32, .34), .12, .4),
                   ('lamp_head', (.80, .82, .84), .12, 0), ('lamp_drl', (.75, .77, .80), .15, 0), ('lamp_tail', (.34, .012, .012), .18, 0), ('lamp_brake', (.40, .014, .012), .16, 0), ('lamp_left', (.55, .20, .02), .18, 0), ('lamp_right', (.55, .20, .02), .18, 0), ('lamp_rev', (.55, .56, .56), .2, 0), ('lamp_roof', (.70, .66, .50), .3, 0), ('lamp_cabin', (.60, .60, .56), .4, 0)):
    mat(n, color=c, rough=r, metal=m)
make_flat(); MATS['flat'].name = 'veh'; MATS['cut'] = bpy.data.materials.new('cut'); MATS['cut'].use_nodes = True
mat('bus', 'bus.png', rough=.35); mat('bus_led', 'bus_led.jpg', rough=.4, emit=1)
META = {}


def side_lamps(sk, poly, view, m_left, m_right, **k): sk.patch(m_left, poly, view, **k); sk.patch(m_right, [(-a, b) for a, b in poly], view, **k)


def car(name, c):
    """c 的曲線以 d = 離車頭的距離 (m) 描述。belt 車腰線、top 上緣線（引擎蓋→擋風玻璃→車頂→後窗→尾門）"""
    L, W, wb, fo, R, tw = c['L'], c['W'], c['wb'], c['fo'], c['R'], c['tw']; xf = wb / 2 + fo; X = lambda d: xf - d; end = c.get('cab', L)
    B, T, E, CR, PL, ZL, BOW = (curve(c[k], c.get('soft', .05)) for k in ('belt', 'top', 'edge', 'crown', 'plan', 'low', 'bow'))
    def sec(d):
        w, z0, b = PL(d) * W / 2, ZL(d), B(d); t, e = max(T(d), b + .012), min(E(d), w * .955 - .01); h = b - z0; wt = w * .955; zt = lambda y: t + CR(d) * (1 - (y / e) ** 2)
        p = [(0, z0), (w * .80, z0), (w * .945, z0 + .025), (w * .982, z0 + h * .16), (w, z0 + h * .36), (w * .999, z0 + h * .58), (w * .9925, z0 + h * .69), (w * .9985, z0 + h * .735), (w * .984, z0 + h * .80), (w * .972, z0 + h * .93), (wt, b)]
        p += [(mix(wt, e, u) + .018 * sin(pi * u) * min(1, (t - b) * 3), mix(b, t - .02, u)) for u in (.2, .45, .7, .88)] + [(e, t - .012), (e * .965, zt(e * .965))] + [(e * u, zt(e * u)) for u in (.86, .66, .42, .2)] + [(0, zt(0))]
        return [(BOW(d) * (1 - min(1, y / e) ** 2) if i > 14 else 0, y, z) for i, (y, z) in enumerate(p)]
    def fn(M):
        st = (.030, .11, .26)[Q()]; n = max(8, round(end / st)); ds = [end * i / n for i in range(n + 1)]; ds = sorted(set(round(q, 4) for q in ds + [.015, .04, .08, end - .015, end - .04, end - .08])) if Q() < 2 else ds
        me = body_mesh(lambda x: sec(X(x)), [X(d) for d in reversed(ds)], c.get('nose', .10), c.get('rear', .06), (14, 6, 4)[Q()]); sk = Skin(M, me); Rw = R + c.get('gap', .055); Y = lambda s: (s * (W / 2 - .02), s * W / 2)
        axles = [wb / 2] + ([] if 'cab' in c else [-wb / 2]); cut = carve(me, [cutter('cyl', r=Rw, d=.62, at=(x, s * W / 2, R + .012)) for x in axles for s in (-1, 1)])
        for p in cut.polygons:
            q = [cut.vertices[i].co for i in p.vertices]; low = p.normal.z < -.7 and max(v.z for v in q) < .45; m_ = 'black' if p.material_index or low else 'paint'
            if m_ == 'paint':                                                                         # 玻璃底下的車身也塗黑，曲率大的地方不會露出車漆
                e = p.center; n = p.normal; d = xf - e.x; g0, g1 = c['dlo']
                if g0 + .06 < d < g1 - .06 and abs(n.y) > .55 and B(d) + .05 < e.z < T(d) - .09: m_ = 'glass'
                for (d0, d1), sg in ((c['wind'], 1), (c['back'], -1)):
                    if min(d0, d1) + .05 < d < max(d0, d1) - .05 and abs(e.y) < E(d) - .07 and n.x * sg > .12: m_ = 'glass'
            M.face(m_, q, smooth=True)
        P = lambda d, z: (X(d), z)
        # 車窗：黑框墊底、玻璃略高；A/B/C 柱留在底層
        def dlo(a, b, lo, hi): k = max(2, round((b - a) / (.07, .16, .4)[Q()])); q = [a + (b - a) * i / k for i in range(k + 1)]; return [P(d, B(d) + lo) for d in q] + [P(d, max(T(d) - hi, B(d) + lo + .004)) for d in reversed(q)]
        a, b = c['dlo']; sk.both('black', dlo(a - .035, b + .03, .012, .052), 'L', off=.004, grid=.09)
        for u, v in zip([a] + [q + .035 for q in c['pillars']], [q - .035 for q in c['pillars']] + [b]): sk.both('glass', dlo(u, v, .030, .070), 'L', off=.008, grid=.09)
        for u, v in zip([a] + [q + .035 for q in c['pillars']], [q - .035 for q in c['pillars']] + [b]): sk.seal('black', dlo(u + .004, v - .004, .033, .073), 'L', .0055, .010)          # 車窗膠條
        sk.seal('chrome' if c.get('chrome_belt') else 'black', [P(d_, max(T(d_) - .046, B(d_) + .016)) for d_ in [mix(a, b, i / 16) for i in range(17)]], 'L', .006, .008, closed=False)
        if c.get('chrome_belt') and Q() < 2: sk.both('chrome', [P(a, B(a) + .006), P(b, B(b) + .006), P(b, B(b) + .020), P(a, B(a) + .020)], 'L', off=.006)
        def screen(d0, d1, ins, view, m, off):                                                        # 前後擋風玻璃，沿斜面的外緣取形
            k = (9, 5, 2)[Q()]; q = [d0 + (d1 - d0) * i / k for i in range(k + 1)]; z = lambda d, y: T(d) + CR(d) * (1 - (y / E(d)) ** 2); hw = [E(d) * .965 - ins for d in q]; ys = lambda h: [h * (1 - 2 * i / 8) for i in range(1, 8)]
            left = [(h, z(d, h)) for d, h in zip(q, hw)]; sk.patch(m, left + [(y, z(d1, y)) for y in ys(hw[-1])] + [(-y, v) for y, v in reversed(left)] + [(-y, z(d0, y)) for y in ys(hw[0])], view, off=off, grid=.075)
        for (d0, d1), view in ((c['wind'], 'F'), (c['back'], 'B')): s = .035 if d1 > d0 else -.035; screen(d0, d1, .004, view, 'black', .007); screen(d0 + s, d1 - s * .8, .040, view, 'glass', .012)
        # 車頭、車尾
        if 'grille' in c: g = c['grille']; sk.patch('black', g, 'F', off=.004); sk.slats('plastic', g, 'F', .024, .009, .009, 14); sk.seal(c.get('grille_m', 'chrome' if c.get('chrome') else 'plastic'), g, 'F', .008, .006, both=False)
        for g in c.get('intake', []): sk.patch('black', g, 'F', off=.004); sk.slats('plastic', g, 'F', .036, .014, .010, 10); sk.seal('plastic', g, 'F', .009, .005, both=False)
        if Q() == 0:
            for z, w in c.get('bars', []): sk.patch('chrome' if c.get('chrome') else 'plastic', [(-w, z - .008), (w, z - .008), (w, z + .008), (-w, z + .008)], 'F', off=.012)
            for z in c.get('emblem', []): sk.patch('chrome', ellipse(0, z, .055, .036), 'F', off=.016); sk.patch('black', ellipse(0, z, .044, .026), 'F', off=.018)
            sk.patch('chrome', ellipse(0, c['emblem_b'], .055, .038), 'B', off=.010)
        h = c['head']; sk.both('black', off(h, .010) if Q() == 0 else h, 'FW', off=.004); sk.both('lens', h, 'FW', off=.007); sk.both('lamp_drl', c['drl'], 'FW', off=.010); side_lamps(sk, c['turn_f'], 'FW', 'lamp_left', 'lamp_right', off=.010)
        if Q() == 0: sk.seal('black', h, 'FW', .0035, .008, grid=.02); [sk.seal('chrome', ellipse(a_, b_, r_ + .007, r_ + .007), 'FW', .005, .011, grid=.02) for a_, b_, r_ in c['beam']]
        for a_, b_, r_ in c['beam']: sk.both('lamp_head', ellipse(a_, b_, r_, r_), 'FW', off=.012)
        if c.get('tail'):
            sk.both('lamp_tail', c['tail'], 'BW', off=.009, grid=.028); sk.both('lamp_brake', c['brake'], 'BW', off=.020, grid=.028); side_lamps(sk, c['turn_b'], 'BW', 'lamp_left', 'lamp_right', off=.020, grid=.028); sk.both('lamp_rev', c['rev'], 'BW', off=.020, grid=.028)
        if c.get('tail') and Q() == 0:                                                                # 尾燈邊框、後保桿反光片、倒車雷達
            sk.seal('black', c['tail'], 'BW', .0035, .010); z_ = c['plate'][1] - .24; sk.seal('lamp_tail', [(.40, z_), (.58, z_)], 'B', .013, .003, closed=False); [sk.both('plastic', ellipse(y_, z_ + .07, .013, .013), 'B', off=.008) for y_ in (.24, .64)]
        if 'garnish' in c: sk.patch(c.get('garnish_m', 'chrome'), c['garnish'], 'B', off=.014, grid=.05)
        for g in c.get('bumper_b', []): sk.patch('plastic', g, 'B', off=.004); sk.seal('black', g, 'B', .004, .004, both=False)
        for view, zp, s in ((('F', c['plate'][0], 1),) if 'cab' in c else (('F', c['plate'][0], 1), ('B', c['plate'][1], -1))):
            h_ = max((sk.hit(view, 0, zp + q)[0] for q in (-.07, 0, .07)), key=lambda v: v.x * s); M.box('plate', *sorted((h_.x, h_.x + s * .016)), -.16, .16, zp - .075, zp + .075); M.box('plastic', *sorted((h_.x - s * .004, h_.x + s * .012)), -.172, .172, zp - .087, zp + .087); [M.tube('steel', [(h_.x + s * .012, y_, zp + .055), (h_.x + s * .020, y_, zp + .055)], .006, 6) for y_ in ((-.11, .11) if Q() == 0 else ())]
            if Q() == 0: M.text('black', c['no'], .092, (0, 0, 0), 'serif', 0, T=Matrix(((0, 0, s, h_.x + s * .019), (s, 0, 0, 0), (0, 1, 0, zp), (0, 0, 0, 1))))
        # 板縫、把手、油箱蓋
        zs = lambda d: ZL(d) + .13
        for ln in c['gaps']: sk.line('black', [P(d, B(d) + z if z >= 0 and z < .2 else (zs(d) if z == -1 else z)) for d, z in ln], 'L')
        if 'hood' in c:
            d0, d1 = c['hood']; k = [d0 + (d1 - d0) * i / 5 for i in range(6)]
            for s in (-1, 1): sk.line('black', [(X(d), s * (E(d) + .012)) for d in k], 'T', both=False)
        if Q() == 0:                                                                                  # 門把凹槽、鑰匙孔、油箱蓋、保桿接縫、車頂導水槽
            for d, z in c['handles']: sk.both('black', ellipse(X(d), z - .002, .075, .024), 'L', off=.003, grid=.04); sk.both('steel_dark', ellipse(X(d) - .10, z, .008, .008), 'L', off=.004)
            f0, f1 = fo - Rw, fo + wb + Rw
            sk.seal('black', [P(f0 - .01, R + .30), P(.34, B(.34) - .10), P(.30, B(.30) - .03)], 'L', .0035, .0015, closed=False, grid=.03)
            if 'cab' not in c:
                sk.seal('black', [P(f1 + .01, R + .34), P(L - .30, B(L - .30) - .30), P(L - .26, B(L - .26) - .22)], 'L', .0035, .0015, closed=False, grid=.03); u = min(f1 + .16, L - .34); z = B(u) - .13; o = rrect(X(u) - .075, X(u) + .075, z - .065, z + .065, .02); sk.line('black', o + [o[0]], 'L', w=.005, both=False)
                for s in (-1, 1): sk.line('black', [(X(d_), s * (E(d_) - .022)) for d_ in [mix(c['wind'][1] + .05, c['back'][1] - .05, i / 6) for i in range(7)]], 'T', w=.010, both=False)
        for d, z in c['handles'] if Q() < 2 else []:
            for v, s in (('L', 1), ('R', -1)): p, _ = sk.hit(v, X(d), z); M.tube('paint' if not c.get('chrome') else 'chrome', [(p.x + .085, p.y + s * .004, p.z), (p.x + .06, p.y + s * .026, p.z), (p.x - .06, p.y + s * .026, p.z), (p.x - .085, p.y + s * .004, p.z)], .011, 6)
        if c.get('clad'):                                                                             # 休旅車的輪拱與門檻防刮飾板
            n_ = (18, 9, 5)[Q()]; w_ = c['clad']
            for x in (wb / 2, -wb / 2):
                for i in range(n_): a0, a1 = (radians(-8 + 196 * t / n_) for t in (i, i + 1)); q = lambda r, a: (x + r * cos(a), R + .012 + r * sin(a)); sk.both('plastic', [q(Rw - .002, a0), q(Rw + w_, a0), q(Rw + w_, a1), q(Rw - .002, a1)], 'L', off=.006, grid=.2)
            d0, d1 = fo + Rw - .02, fo + wb - Rw + .02; sk.both('plastic', [P(d0, ZL(d0) + .03), P(d1, ZL(d1) + .03), P(d1, ZL(d1) + .17), P(d0, ZL(d0) + .17)], 'L', off=.006, grid=.25)
        # 後視鏡
        d = c['mirror']; z = B(d) + .035
        for s in (-1, 1):
            p, _ = sk.hit('L' if s > 0 else 'R', X(d), z); y = p.y + s * .13; M.tube('plastic', [(p.x, p.y - s * .02, z), (p.x, y, z + .03)], .022, 6); q = lambda g: rect(p.x - .045 - g, p.x + .055 + g, y - .095 - g, y + .095 + g, .035)
            mm = c.get('mirror_m', 'paint'); pod(M, mm, p.x + .005, y, .058, .104, z - .014, z + .150); M.tube('lamp_left' if s > 0 else 'lamp_right', [(p.x + .005 + .061 * abs(cos(t)) ** .42, y + s * .107 * abs(sin(t)) ** .42 * (1 if t > 0 else -1), z + .066) for t in (radians(-20 + 85 * i / 10) for i in range(11))], .006, 6); M.quad('chrome', (p.x - .056, y + .080, z + .024), (p.x - .056, y - .080, z + .024), (p.x - .056, y - .080, z + .112), (p.x - .056, y + .080, z + .112)); Q() == 0 and M.tube('black', [(p.x - .054, y + a, z + b) for a, b in ((.082, .022), (-.082, .022), (-.082, .114), (.082, .114), (.082, .022))], .004, 5, cap=False)
        if Q() < 2:                                                                                   # 雨刷、鯊魚鰭天線、車頂架、底盤
            for y0, y1 in ((-.52, -.02), (.08, .60)):
                ps = [sk.hit('T', X(c['wind'][0] + .015 + .10 * t), mix(y0, y1, t))[0] + V((0, 0, .012)) for t in (0, .5, 1)]; M.tube('black', ps, .007, 5); M.tube('plastic', [v + V((0, 0, .010)) for v in ps], .0045, 5)
            if c.get('fin'): d = c['fin']; p, _ = sk.hit('T', X(d), 0); M.stack('paint', [(rect(p.x - .09, p.x + .07, -.022, .022, .015), p.z - .01), (rect(p.x - .09, p.x - .03, -.008, .008, .003), p.z + .055)])
            if c.get('rails'):
                d0, d1 = c['rails']
                for s in (-1, 1): ps = [sk.hit('T', X(mix(d0, d1, t)), s * (E(mix(d0, d1, t)) - .035))[0] + V((0, 0, .004 if t in (0, 1) else .04)) for t in (0, .06, .35, .65, .94, 1)]; M.tube('plastic', ps, .013, 6)
        if Q() < 2 and 'cab' not in c:                                                                # 排氣管、擋泥板、後雨刷
            xr = X(L); M.tube('steel', [(xr + .55, -.42, .24), (xr + .12, -.46, .235), (xr + .015, -.46, .235)], .030, 12); M.tube('black', [(xr + .013, -.46, .235), (xr + .016, -.46, .235)], .024, 12)
            for s in (-1, 1): M.box('black', -wb / 2 - Rw - .015, -wb / 2 - Rw + .005, *sorted((s * (W / 2 - .24), s * (W / 2 - .03))), .13, .36)
            if c.get('rails'):
                d0, d1 = c['back']; ps = [sk.hit('B', mix(0, .38, t), T(mix(d0, d1, .12 + .16 * t)))[0] + V((-.022, 0, 0)) for t in (0, .35, .7, 1)]; M.tube('black', ps, .008, 6); M.tube('black', [ps[0] + V((.02, 0, 0)), ps[0] - V((.012, 0, 0))], .024, 10)
        if c.get('extra'): c['extra'](M, sk, X)
        M.box('black', -wb / 2 - .1, wb / 2 + .1, -.30, .30, .17, .30)
        for x in (wb / 2, -wb / 2): M.box('black', x - .05, x + .05, -W / 2 + .2, W / 2 - .2, R - .05, R + .05)
    proto('Veh_' + name, fn, 0); META[name] = dict(length=L, width=W, height=c['H'], front=xf, rear=xf - L, wheelbase=wb, radius=R, wheel=c['wheel'], wheels=[[x, s * (W / 2 - tw / 2 - .025)] for x in (wb / 2, -wb / 2) for s in (1, -1)])


def quad(y0, y1, za, zb, zc=None, zd=None): return [(y0, za), (y1, zb), (y1, zb if zd is None else zd), (y0, zc)] if zc is not None else [(y0, za), (y1, za), (y1, zb), (y0, zb)]


# ============ 房車（Altis 級） ============
car('altis', dict(L=4.63, W=1.78, H=1.455, wb=2.70, fo=.94, R=.325, tw=.21, wheel='Wheel_five', no='BKT-3806', emblem=[.60], emblem_b=.96, chrome=True, chrome_belt=True, fin=3.05,
    belt=[(0, .60), (.05, .66), (.30, .755), (1.0, .865), (1.6, .915), (3.5, .965), (4.2, .985), (4.52, .965), (4.60, .90), (4.63, .80)],
    top=[(0, .615), (.05, .69), (.28, .80), (.95, .925), (1.20, .965), (2.02, 1.375), (2.35, 1.418), (2.75, 1.425), (3.15, 1.385), (3.92, 1.075), (4.10, 1.05), (4.50, 1.04), (4.58, .97), (4.63, .82)],
    edge=[(0, .66), (.3, .69), (1.0, .735), (1.25, .725), (2.05, .585), (3.1, .565), (3.95, .645), (4.4, .68), (4.63, .64)], crown=[(0, .01), (.4, .035), (1.2, .035), (2.1, .032), (3.2, .03), (4.0, .02), (4.6, .01)],
    plan=[(0, .80), (.05, .865), (.18, .93), (.45, .975), (.9, 1), (3.6, 1), (4.2, .965), (4.5, .91), (4.63, .83)], low=[(0, .24), (.08, .19), (.6, .17), (3.9, .18), (4.45, .24), (4.63, .33)], bow=[(0, 0), (.95, 0), (1.25, .10), (2.0, .07), (2.6, 0), (3.2, -.04), (3.9, -.09), (4.2, -.03), (4.63, 0)],
    dlo=(1.42, 3.72), pillars=[2.52, 3.42], wind=(1.20, 2.06), back=(3.95, 3.14), mirror=1.62, hood=(.30, 1.16),
    grille=[(-.52, .56), (.52, .56), (.58, .625), (-.58, .625)], intake=[[(-.66, .27), (.66, .27), (.56, .50), (-.56, .50)]], bars=[(.33, .60), (.39, .59), (.45, .57), (.592, .55)],
    head=[(.50, .615), (.80, .665), (.86, .745), (.80, .765), (.60, .705)], drl=[(.52, .622), (.80, .672), (.80, .684), (.52, .636)], turn_f=[(.79, .70), (.845, .725), (.84, .745), (.79, .735)], beam=[(.64, .672, .024), (.72, .694, .024)],
    tail=[(.42, .80), (.88, .78), (.88, .93), (.70, .945), (.42, .885)], brake=[(.60, .825), (.86, .81), (.86, .85), (.60, .86)], turn_b=[(.62, .872), (.84, .872), (.84, .902), (.62, .902)], rev=[(.44, .82), (.56, .815), (.56, .85), (.44, .855)],
    garnish=[(-.42, .875), (.42, .875), (.42, .892), (-.42, .892)], bumper_b=[[(-.62, .30), (.62, .30), (.56, .40), (-.56, .40)]], plate=(.40, .74),
    gaps=[[(1.38, .02), (1.40, .72), (1.46, .45), (1.47, -1)], [(2.52, .02), (2.54, .60), (2.52, -1)], [(3.50, .02), (3.52, .80), (3.36, .60), (3.26, -1)], [(1.47, -1), (3.26, -1)]], handles=[(2.38, .835), (3.36, .855)]))

# ============ 跨界休旅（Corolla Cross 級） ============
cross = dict(L=4.46, W=1.825, H=1.62, wb=2.64, fo=.93, R=.345, tw=.215, wheel='Wheel_ten', no='BRW-6120', emblem=[.655], emblem_b=1.02, fin=3.35, clad=.055, gap=.06, rails=(2.05, 3.75),
    belt=[(0, .72), (.05, .80), (.25, .90), (.95, 1.00), (1.5, 1.04), (3.4, 1.10), (4.1, 1.12), (4.36, 1.08), (4.46, .92)],
    top=[(0, .74), (.05, .83), (.22, .935), (.90, 1.045), (1.12, 1.085), (1.86, 1.51), (2.2, 1.572), (2.8, 1.585), (3.6, 1.545), (3.86, 1.49), (4.24, 1.145), (4.36, 1.09), (4.46, .94)],
    edge=[(0, .70), (.3, .74), (1.0, .77), (1.2, .755), (1.95, .625), (3.6, .61), (3.9, .62), (4.25, .70), (4.46, .70)], crown=[(0, .01), (.4, .035), (1.1, .035), (2.0, .03), (3.7, .03), (4.3, .015), (4.46, .01)],
    plan=[(0, .82), (.05, .88), (.18, .94), (.45, .98), (.9, 1), (3.5, 1), (4.1, .97), (4.36, .92), (4.46, .86)], low=[(0, .30), (.08, .24), (.6, .21), (3.8, .22), (4.3, .29), (4.46, .38)], bow=[(0, 0), (.9, 0), (1.15, .10), (1.9, .07), (2.5, 0), (3.6, -.02), (3.9, -.05), (4.25, -.06), (4.46, 0)],
    dlo=(1.36, 3.82), pillars=[2.42, 3.30], wind=(1.12, 1.92), back=(4.22, 3.86), mirror=1.54, hood=(.26, 1.08),
    grille=[(-.44, .48), (.44, .48), (.60, .72), (.52, .755), (-.52, .755), (-.60, .72)], intake=[[(-.70, .30), (.70, .30), (.62, .42), (-.62, .42)]], bars=[(.52, .44), (.565, .47), (.61, .50), (.655, .53), (.70, .55)],
    head=[(.54, .775), (.82, .80), (.875, .87), (.80, .895), (.62, .85)], drl=[(.56, .782), (.82, .807), (.82, .82), (.56, .796)], turn_f=[(.80, .84), (.86, .855), (.855, .872), (.80, .866)], beam=[(.65, .822, .024), (.73, .838, .024)],
    tail=[(.40, .945), (.90, .92), (.90, 1.06), (.72, 1.075), (.40, 1.005)], brake=[(.60, .955), (.88, .935), (.88, .97), (.60, .985)], turn_b=[(.62, .998), (.86, 1.00), (.86, 1.032), (.66, 1.03)], rev=[(.42, .955), (.56, .95), (.56, .985), (.42, .985)],
    bumper_b=[[(-.80, .36), (.80, .36), (.76, .56), (-.76, .56)]], garnish=[(-.40, .955), (.40, .955), (.40, .975), (-.40, .975)], plate=(.45, .80),
    gaps=[[(1.32, .02), (1.33, .85), (1.42, .56), (1.43, -1)], [(2.42, .02), (2.44, .7), (2.42, -1)], [(3.36, .02), (3.38, .92), (3.24, .70), (3.12, -1)]], handles=[(2.28, .945), (3.22, .975)])
car('cross', cross)

# ============ 計程車（RAV4 級休旅，稜角較方） ============
def taxi_sign(M, sk, X):
    p, _ = sk.hit('T', X(2.35), 0); z = p.z; q = lambda g: rect(p.x - .075 - g, p.x + .075 + g, -.20 - g, .20 + g, .03); M.box('black', p.x - .09, p.x + .09, -.22, .22, z - .005, z + .022); M.stack('lamp_roof', [(q(0), z + .02), (q(0), z + .10), (q(-.02), z + .125)])
    if Q() == 0:
        for s in (1, -1): M.text('red', 'TAXI', .10, (0, 0, 0), 'serif', 0, T=Matrix(((0, 0, s, p.x + s * .078), (s, 0, 0, 0), (0, 1, 0, z + .062), (0, 0, 0, 1))))
car('taxi', cross | dict(L=4.60, W=1.855, H=1.685, wb=2.69, fo=.93, R=.352, no='TDK-7285', clad=.07, fin=3.5, rails=(2.1, 3.9), extra=taxi_sign, soft=.035, chrome=True, mirror_m='plastic', grille_m='plastic', garnish_m='plastic',
    belt=[(0, .78), (.05, .88), (.20, .97), (.95, 1.05), (1.5, 1.08), (3.5, 1.13), (4.25, 1.15), (4.50, 1.12), (4.60, .95)],
    top=[(0, .80), (.05, .91), (.18, 1.005), (.90, 1.10), (1.12, 1.13), (1.84, 1.565), (2.2, 1.635), (2.9, 1.65), (3.8, 1.61), (4.04, 1.555), (4.40, 1.18), (4.50, 1.13), (4.60, .97)],
    edge=[(0, .74), (.3, .78), (1.0, .80), (1.2, .785), (1.95, .655), (3.8, .64), (4.05, .645), (4.4, .73), (4.60, .73)],
    plan=[(0, .85), (.05, .91), (.16, .955), (.40, .985), (.9, 1), (3.6, 1), (4.25, .98), (4.50, .94), (4.60, .89)], low=[(0, .32), (.08, .25), (.6, .22), (3.95, .23), (4.45, .30), (4.60, .40)], bow=[(0, 0), (.9, 0), (1.15, .09), (1.9, .07), (2.5, 0), (3.8, -.02), (4.05, -.05), (4.4, -.06), (4.60, 0)],
    dlo=(1.36, 3.98), pillars=[2.46, 3.42], back=(4.38, 4.04), mirror=1.55, emblem=[.76], emblem_b=1.05,
    grille=[(-.50, .70), (-.40, .60), (.40, .60), (.50, .70), (.46, .84), (-.46, .84)], intake=[[(-.62, .32), (.62, .32), (.50, .55), (-.50, .55)]], bars=[(.37, .54), (.43, .50), (.49, .47), (.66, .42), (.80, .42)],
    head=[(.52, .80), (.84, .83), (.90, .90), (.84, .93), (.56, .89)], drl=[(.54, .875), (.86, .908), (.86, .922), (.54, .888)], turn_f=[(.80, .842), (.875, .86), (.875, .876), (.80, .858)], beam=[(.62, .842, .026), (.71, .852, .026)],
    tail=[(.46, .98), (.92, .95), (.92, 1.09), (.46, 1.07)], brake=[(.62, .985), (.90, .965), (.90, 1.0), (.62, 1.02)], turn_b=[(.64, 1.032), (.89, 1.022), (.89, 1.055), (.64, 1.058)], rev=[(.48, .99), (.58, .985), (.58, 1.02), (.48, 1.025)],
    bumper_b=[[(-.82, .38), (.82, .38), (.78, .62), (-.78, .62)]], garnish=[(-.44, .985), (.44, .985), (.44, 1.015), (-.44, 1.015)], plate=(.45, .84),
    gaps=[[(1.32, .02), (1.33, .88), (1.43, .58), (1.44, -1)], [(2.46, .02), (2.48, .72), (2.46, -1)], [(3.46, .02), (3.48, .95), (3.32, .72), (3.18, -1)]], handles=[(2.32, .985), (3.32, 1.01)]))

# ============ 七人座（Sienta 級） ============
def rail(M, sk, X):                                                                                  # 滑門軌道
    sk.line('black', [(X(3.05), .93), (X(4.05), .95)], 'L', w=.018)
car('sienta', dict(L=4.26, W=1.695, H=1.695, wb=2.75, fo=.80, R=.30, tw=.185, wheel='Wheel_five', no='BHS-0531', emblem=[.695], emblem_b=1.06, extra=rail, fin=3.5,
    belt=[(0, .70), (.05, .78), (.22, .88), (.70, .98), (1.2, 1.02), (3.3, 1.04), (4.0, 1.05), (4.18, 1.02), (4.26, .88)],
    top=[(0, .72), (.05, .81), (.20, .92), (.62, 1.04), (.80, 1.08), (1.62, 1.565), (2.0, 1.645), (2.7, 1.665), (3.7, 1.635), (3.93, 1.58), (4.13, 1.12), (4.20, 1.05), (4.26, .90)],
    edge=[(0, .64), (.3, .69), (.7, .715), (.9, .705), (1.7, .60), (3.7, .60), (3.95, .61), (4.15, .68), (4.26, .67)], crown=[(0, .01), (.4, .03), (.8, .03), (1.8, .03), (3.7, .03), (4.1, .015), (4.26, .01)],
    plan=[(0, .80), (.05, .87), (.18, .94), (.42, .98), (.8, 1), (3.5, 1), (4.0, .98), (4.18, .94), (4.26, .88)], low=[(0, .26), (.08, .20), (.5, .17), (3.8, .18), (4.15, .24), (4.26, .32)], bow=[(0, 0), (.6, 0), (.85, .10), (1.7, .08), (2.3, 0), (3.7, -.02), (3.95, -.05), (4.15, -.05), (4.26, 0)],
    dlo=(1.05, 3.88), pillars=[2.08, 3.16], wind=(.80, 1.68), back=(4.12, 3.93), mirror=1.24, hood=(.24, .76),
    grille=[(-.40, .66), (.40, .66), (.46, .73), (-.46, .73)], intake=[[(-.62, .28), (.62, .28), (.54, .56), (-.54, .56)]], bars=[(.35, .56), (.42, .54), (.49, .52), (.695, .42)],
    head=[(.46, .74), (.74, .72), (.81, .80), (.78, .90), (.68, .90), (.52, .81)], drl=[(.52, .80), (.68, .885), (.76, .885), (.76, .87), (.69, .87), (.53, .787)], turn_f=[(.74, .735), (.795, .79), (.78, .81), (.73, .76)], beam=[(.60, .775, .03), (.685, .80, .03)],
    tail=[(.64, .84), (.83, .82), (.83, 1.16), (.70, 1.16)], brake=[(.68, .98), (.82, .97), (.82, 1.14), (.71, 1.14)], turn_b=[(.67, .91), (.82, .90), (.82, .955), (.675, .965)], rev=[(.655, .85), (.82, .835), (.82, .885), (.665, .895)],
    garnish=[(-.42, .985), (.42, .985), (.42, 1.01), (-.42, 1.01)], bumper_b=[[(-.60, .30), (.60, .30), (.56, .42), (-.56, .42)]], plate=(.42, .86),
    gaps=[[(1.02, .02), (1.03, .82), (1.16, .52), (1.18, -1)], [(2.08, .02), (2.09, .6), (2.08, -1)], [(3.14, .02), (3.14, .72), (3.10, .50), (3.06, -1)], [(1.18, -1), (3.06, -1)]], handles=[(1.94, .90), (2.24, .90)]))

# ============ 小貨車（中華菱利／J Space 級，藍色車身） ============
def cargo(M, sk, X):
    d0, d1, w, z = 1.86, 4.36, .80, .74; x0, x1 = X(d1), X(d0)
    M.box('bed', x0, x1, -w, w, z - .05, z); M.box('black', x0 + .1, X(1.3), -.38, -.28, .42, .70); M.box('black', x0 + .1, X(1.3), .28, .38, .42, .70)
    for i in range(6): x = mix(x0 + .1, x1 - .1, i / 5); M.box('black', x - .03, x + .03, -w + .04, w - .04, z - .11, z - .05)
    for s in (-1, 1):                                                                                # 邊板與壓筋
        y0, y1 = sorted((s * w, s * (w + .035))); M.box('paint', x0, x1, y0, y1, z - .06, z + .32)
        for zz in ((.02, .12, .22) if Q() < 2 else ()): a, b = sorted((s * (w + .035), s * (w + .047))); M.box('paint', x0 + .05, x1 - .05, a, b, z + zz, z + zz + .05)
        for i in range((4, 4, 0)[Q()]): x = mix(x0 + .2, x1 - .2, i / 3); a, b = sorted((s * (w + .03), s * (w + .055))); M.box('steel_dark', x - .02, x + .02, a, b, z - .08, z + .02)
        n = (12, 7, 3)[Q()]; r = .345; xw = -c_truck['wb'] / 2                                         # 後擋泥板
        for i in range(n): a, b = (radians(15 + 150 * t / n) for t in (i, i + 1)); q = lambda t, y: (xw + r * cos(t), y, .29 + r * sin(t)); M.face('black', [q(a, s * .56), q(b, s * .56), q(b, s * .80), q(a, s * .80)][::s], smooth=True); M.face('black', [q(a, s * .56), q(b, s * .56), q(b, s * .80), q(a, s * .80)][::-s], smooth=True)
    M.box('paint', x0 - .035, x0, -w - .035, w + .035, z - .06, z + .32); M.box('paint', x1, x1 + .035, -w - .035, w + .035, z - .06, z + .36)
    for zz in ((.02, .12, .22) if Q() < 2 else ()): M.box('paint', x0 - .047, x0 - .035, -w, w, z + zz, z + zz + .05)
    for y in (-.74, -.25, .25, .74): M.tube('steel_dark', [(x1 + .02, y, z + .3), (x1 + .02, y, 1.80)], .018, 8)          # 車頭護架
    for zz in (1.35, 1.80): M.tube('steel_dark', [(x1 + .02, -.76, zz), (x1 + .02, .76, zz)], .018, 8)
    if Q() < 2:                                                                                      # 貨物：紙箱與帆布
        for a, b, y0, y1, h in ((.25, .85, -.62, -.05, .42), (.30, .80, .05, .60, .30), (.95, 1.5, -.55, .10, .34)): M.box('yellow' if h > .4 else 'grey', x1 - b, x1 - a, y0, y1, z, z + h)
    M.box('black', x0 + .02, x0 + .08, -.80, .80, .46, .60); M.box('plate', x0 - .004, x0 + .02, -.16, .16, .455, .605)
    if Q() == 0: M.text('black', c_truck['no'], .092, (0, 0, 0), 'serif', 0, T=Matrix(((0, 0, -1, x0 - .006), (-1, 0, 0, 0), (0, 1, 0, .53), (0, 0, 0, 1))))
    for s in (-1, 1):
        for y, m in ((.70, 'lamp_left' if s > 0 else 'lamp_right'), (.60, 'lamp_brake'), (.50, 'lamp_rev')): a, b = sorted((s * (y - .045), s * (y + .045))); M.box(m, x0 - .01, x0 + .03, a, b, .49, .58)
c_truck = dict(L=4.40, cab=1.80, W=1.66, H=1.90, wb=2.50, fo=.70, R=.285, tw=.165, wheel='Wheel_steel', no='BMN-9173', emblem=[.86], emblem_b=1.0, extra=cargo, nose=.07, rear=0, gap=.05,
    belt=[(0, .84), (.05, .93), (.20, 1.02), (.5, 1.08), (1.80, 1.09)], top=[(0, .86), (.04, .96), (.12, 1.06), (.22, 1.13), (.82, 1.79), (1.05, 1.865), (1.6, 1.875), (1.76, 1.84), (1.80, 1.80)],
    edge=[(0, .70), (.1, .72), (.25, .72), (.85, .665), (1.80, .66)], crown=[(0, .02), (.3, .03), (.9, .03), (1.8, .025)], plan=[(0, .90), (.05, .95), (.18, .985), (.4, 1), (1.72, 1), (1.80, .985)], low=[(0, .30), (.06, .25), (.4, .24), (1.80, .34)], bow=[(0, .02), (.22, .07), (.85, .05), (1.2, 0), (1.8, 0)],
    dlo=(.44, 1.52), pillars=[], wind=(.21, .86), back=(1.795, 1.78), mirror=.48,
    grille=[(-.44, .60), (.44, .60), (.44, .68), (-.44, .68)], intake=[[(-.60, .32), (.60, .32), (.54, .48), (-.54, .48)]], bars=[(.64, .42)],
    head=[(.50, .66), (.74, .66), (.79, .74), (.78, .86), (.56, .82)], drl=[(.52, .67), (.72, .67), (.72, .682), (.52, .682)], turn_f=[(.73, .77), (.782, .78), (.775, .845), (.725, .84)], beam=[(.63, .745, .05)], plate=(.40, .5),
    gaps=[[(.38, .02), (.40, .85), (.36, .70)], [(1.60, .02), (1.60, -1)], [(1.10, -1), (1.60, -1)], [(1.60, .02), (1.58, 1.80), (.95, 1.80)]], handles=[(1.45, .98)])
car('truck', c_truck)

# ============ 公車：橘12 ============
BL, BF, BW2, BWB, BR, ZT, ZB = 11.1, 5.0, 1.25, 5.8, .50, 3.2, .33; DOORS = [dict(x0=3.56, x1=4.60, leaf='BusLeafF'), dict(x0=-1.00, x1=.30, leaf='BusLeafM')]; DZ = (.42, 2.52); TEXN, SIDE_, FACE_ = 2048, 2048 / BL, 300
def bus(M):
    rc, rr, rf = .20, .16, .34
    def sec(x):
        df, db = BF - x, x - (BF - BL); r = lambda d, R_: 0 if d >= R_ else R_ - math.sqrt(max(0, R_ * R_ - (R_ - d) ** 2)); w = BW2 - max(r(df, rf) * .75, r(db, rr)); top = ZT - max(r(df, .22) * .8, r(db, .14)) - .02; zb = ZB
        side = [zb + .05, .55, .85, 1.15, 1.45, 1.75, 2.05, 2.35, 2.65, top - rc]; tum = lambda z: .035 * max(0, (z - 1.3) / 1.9) ** 1.5; rake = lambda z: -.17 * max(0, (z - 1.25) / 1.9) ** 1.3 * (1 if df < rf else 0) * (1 - df / rf if df < rf else 0)
        p = [(0, zb), (w - .06, zb), *[(w - tum(z), z) for z in side], *[(w - tum(top) - rc * (1 - cos(radians(a))), top - rc + rc * sin(radians(a))) for a in (11, 22, 34, 45, 57, 68, 79, 90)], (w * .5, top + .015), (0, top + .02)]
        return [(rake(z), max(0, y), z) for y, z in p]
    xs = [BF - BL + q for q in (0, .015, .05, .10, .16)] + [mix(BF - BL + .16, BF - rf, i / 40) for i in range(1, 40)] + [BF - q for q in (rf, .24, .16, .10, .05, .02, 0)]
    if Q(): xs = xs[:5] + xs[5:-7:(1, 3, 6)[Q()]] + xs[-7:]
    if Q() == 2: xs = xs[::2] if len(xs) % 2 else xs[::2] + [xs[-1]]
    me = body_mesh(sec, xs, .15, .02, (24, 8, 4)[Q()]); sk = Skin(M, me); Rw = BR + .07
    cuts = [cutter('cyl', r=Rw, d=.76, at=(x, s * BW2, BR + .02)) for x in (BWB / 2, -BWB / 2) for s in (-1, 1)] + [cutter('box', a=(d['x0'], -1.6, DZ[0]), b=(d['x1'], -.60, DZ[1])) for d in DOORS]; out = carve(me, cuts)
    for p in out.polygons:
        q = [out.vertices[i].co.copy() for i in p.vertices]; n = p.normal; c = p.center
        if p.material_index: M.face('interior' if c.y < -.55 and any(d['x0'] - .02 < c.x < d['x1'] + .02 for d in DOORS) else 'black', q, smooth=False); continue
        if n.z < -.7: M.face('black', q); continue
        if n.z > .80: M.face('red' if c.x > BF - .3 else 'white', q, smooth=True); continue
        if n.x > .3 and n.x > abs(n.y) * 1.1: uv = [((v.y + 1.3) * FACE_, 1130 + (ZT - v.z) * FACE_) for v in q]
        elif n.x < -.74: uv = [(800 + (1.3 - v.y) * FACE_, 1130 + (ZT - v.z) * FACE_) for v in q]
        elif n.y > 0: uv = [((BF - v.x) * SIDE_, (ZT - v.z) * SIDE_) for v in q]
        else: uv = [((v.x - BF + BL) * SIDE_, 560 + (ZT - v.z) * SIDE_) for v in q]
        M.face('bus', q, [(a / TEXN, 1 - b / TEXN) for a, b in uv], True)
    U = lambda u, v: (BF - u / 1680 * BL, 3.10 - v * 2.77 / 480)                                       # 照片像素 -> 車身座標，同 4_vehicle_textures.py
    for view, win in (('L', [(215, 415), (435, 660), (678, 905), (1040, 1222), (1240, 1415), (1432, 1545)]), ('R', [(395, 540), (560, 660), (965, 1130), (1150, 1300), (1320, 1440), (1460, 1550)])):
        for i, (a, b) in enumerate(win):                                                              # 車窗膠條；上下推拉窗另有鋁框（橘12 照片）
            (x1, z1), (x0, z0) = U(a, 42), U(b, 236); slide = i in ((1, 3) if view == 'L' else (1, 2, 4)); sk.seal('black', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], view, .011, .004, both=False)
            if slide and Q() < 2:
                zm = U(0, 100)[1]; xm = (x0 + x1) / 2
                for p, q_ in (((x0 + .03, zm), (x1 - .03, zm)), ((xm, z0 + .03), (xm, zm)), ((x0 + .03, z0 + .03), (x1 - .03, z0 + .03)), ((x0 + .03, z0 + .03), (x0 + .03, z1 - .03)), ((x1 - .03, z0 + .03), (x1 - .03, z1 - .03)), ((x0 + .03, z1 - .03), (x1 - .03, z1 - .03))): sk.seal('alloy', [p, q_], view, .008, .008, closed=False, both=False)
    sk.seal('black', [(-1.17, 1.32), (1.17, 1.32), (1.17, 2.95), (-1.17, 2.95)], 'F', .014, .004, both=False); sk.seal('black', [(-1.0, 1.95), (1.0, 1.95), (1.0, 2.62), (-1.0, 2.62)], 'B', .013, .004, both=False)
    for z in (.40, .66): sk.seal('black', [(-1.15, z), (1.15, z)], 'F', .006, .001, closed=False, both=False)
    sk.seal('steel_dark', [(-.94, .70), (.94, .70), (.94, 1.32), (-.94, 1.32)], 'B', .006, .002, both=False); sk.slats('steel_dark', [(-.72, .78), (.30, .78), (.30, 1.24), (-.72, 1.24)], 'B', .05, .026, .014)
    for view in ('L', 'R'):                                                                           # 側面散熱格柵、導水槽
        for u0, u1, v0, v1, st in ((1566, 1624, 262, 158, .058), (1482, 1566, 454, 308, .062)): (x1, z0), (x0, z1) = U(u0, v0), U(u1, v1); sk.slats('steel_dark', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], view, st, .030, .012)
        sk.seal('white', [(BF - BL + .3, 3.02), (BF - .5, 3.02)], view, .010, .004, closed=False, both=False, grid=.4)
    # 路線牌
    sk.patch('bus_led', rrect(-1.0, 1.0, 2.62, 2.90, .02), 'F', off=.006, uv=(0, .5, 1, 1)); sk.patch('bus_led', rrect(-.62, .62, 2.70, 2.94, .02), 'B', off=.006, uv=(.5, 0, 0, .5)); sk.patch('bus_led', rrect(2.52, 3.36, 2.30, 2.52, .01), 'R', off=.008, uv=(.5, 0, 1, .5))
    # 車頭燈組：近光、遠光、方向燈、霧燈
    for a, b, r in ((.60, .79, .078), (.79, .81, .084)): sk.both('chrome', ellipse(a, b, r + .014, r + .014), 'F', off=.006); sk.both('lamp_head', ellipse(a, b, r, r), 'F', off=.012); sk.seal('chrome', ellipse(a, b, r + .008, r + .008), 'F', .009, .010, grid=.03)
    for a, b, r in ((.80, .45, .045), (.92, .45, .045)): sk.both('black', ellipse(a, b, r + .012, r + .012), 'F', off=.005); sk.both('lens', ellipse(a, b, r, r), 'F', off=.010); sk.seal('steel_dark', ellipse(a, b, r + .004, r + .004), 'F', .006, .008, grid=.03)
    side_lamps(sk, ellipse(.965, .85, .060, .060), 'F', 'lamp_left', 'lamp_right', off=.012)
    # 車尾燈組與第三煞車燈
    for z, m in ((1.34, 'lamp_brake'), (1.16, None), (.98, 'lamp_tail'), (.80, 'lamp_rev')):
        sk.both('chrome', ellipse(1.08, z, .082, .082), 'B', off=.006); sk.seal('black', ellipse(1.08, z, .080, .080), 'B', .008, .008, grid=.03)
        if m: sk.both(m, ellipse(1.08, z, .068, .068), 'B', off=.012)
        else: side_lamps(sk, ellipse(1.08, z, .068, .068), 'B', 'lamp_left', 'lamp_right', off=.012)
    sk.patch('lamp_brake', rrect(-.35, .35, 2.655, 2.685, .008), 'B', off=.008)
    for s, v in ((1, 'L'), (-1, 'R')):                                                               # 側邊方向燈與反光片
        for x in (3.62, .9, -1.6, -5.7): sk.patch(('lamp_left' if s > 0 else 'lamp_right') if x > 3 else 'yellow', rrect(x - .07, x + .07, .80, .85, .01) if v == 'L' or x < 3 else rrect(4.68, 4.78, .80, .85, .01), v, off=.008)
    for view, z, s in (('F', .46, 1), ('B', .62, -1)):
        h, _ = sk.hit(view, 0, z); M.box('plate', *sorted((h.x, h.x + s * .014)), -.19, .19, z - .08, z + .08)
        if Q() == 0: M.text('black', 'KKB-0012', .115, (0, 0, 0), 'serif', 0, T=Matrix(((0, 0, s, h.x + s * .018), (s, 0, 0, 0), (0, 1, 0, z), (0, 0, 0, 1))))
    # 車門內：踏階、黃色扶手、車內燈
    for d in DOORS:
        a, b = d['x0'], d['x1']; M.box('grey', a, b, -.92, -.60, DZ[0], DZ[0] + .24, 'db'); M.box('yellow', a, b, -.935, -.92, DZ[0] + .20, DZ[0] + .24); M.box('lamp_cabin', a + .2, b - .2, -.85, -.70, DZ[1] - .02, DZ[1] - .012)
        if Q() < 2:
            for x in (a + .06, b - .06): M.tube('yellow', [(x, -.78, DZ[0] + .3), (x, -.78, DZ[1] - .1)], .016, 8)
    # 後視鏡：右側長臂（兔耳）、左側短臂
    for pts, c in (([(4.78, -1.12, 2.80), (5.02, -1.34, 2.82), (5.20, -1.46, 2.74), (5.25, -1.48, 2.52)], (5.25, -1.48, 2.18)), ([(4.78, 1.16, 2.52), (4.96, 1.34, 2.55), (5.02, 1.42, 2.46)], (5.02, 1.43, 2.12))):
        M.tube('white', pts, .034, 12); M.tube('steel_dark', [V(pts[0]) - (V(pts[1]) - V(pts[0])) * .06, V(pts[0]) + (V(pts[1]) - V(pts[0])) * .25], .05, 12); pod(M, 'white', c[0] + .005, c[1], .068, .112, c[2] - .24, c[2] + .34, .40, .30); M.quad('chrome', (c[0] - .067, c[1] + .085, c[2] - .15), (c[0] - .067, c[1] - .085, c[2] - .15), (c[0] - .067, c[1] - .085, c[2] + .25), (c[0] - .067, c[1] + .085, c[2] + .25))
    if Q() < 2:
        for y0, y1 in ((-.95, -.12), (.95, .12)): a = [sk.hit('F', y, z)[0] + V((.03, 0, 0)) for y, z in ((y0, 1.24), (mix(y0, y1, .5), 1.36), (y1, 1.47))]; M.tube('black', a, .013, 6); M.tube('plastic', [sk.hit('F', y, z)[0] + V((.022, 0, 0)) for y, z in ((mix(y0, y1, .25), 1.42), (mix(y0, y1, .6), 1.52), (y1, 1.60))], .009, 6); M.tube('steel_dark', [a[0] - V((.03, 0, 0)), a[0] + V((.02, 0, 0))], .028, 10)
        for y in (-.95, .95): M.box('lamp_right' if y < 0 else 'lamp_left', 4.62, 4.72, y - .05, y + .05, 3.14, 3.19)
    # 車頂冷氣、通風蓋、底盤
    q = lambda g: rect(-3.6 + g, -1.0 - g, -.85 + g, .85 - g, .12); M.stack('white', [(q(0), 3.17), (q(0), 3.34), (q(.08), 3.40)])
    if Q() == 0:                                                                                      # 冷氣側格柵與吊耳、車頂加強肋、通風蓋鉸鏈
        for s in (-1, 1):
            for i in range(30): x = -3.45 + i * .08; a, b = sorted((s * .845, s * .858)); M.box('grey', x, x + .045, a, b, 3.21, 3.32)
            for x in (-3.4, -2.3, -1.2): M.tube('steel', [(x - .04, s * .7, 3.40), (x - .04, s * .7, 3.44), (x + .04, s * .7, 3.44), (x + .04, s * .7, 3.40)], .008, 6)
            for y in (.35, .75): M.box('white', -5.6, -3.7, s * y - .02, s * y + .02, 3.17, 3.205); M.box('white', -.9, 1.5, s * y - .02, s * y + .02, 3.17, 3.205); M.box('white', 2.4, 4.3, s * y - .02, s * y + .02, 3.17, 3.205)
        for y in (-.42, .42):
            for i in range(28): t = 2 * pi * i / 28; u = 2 * pi * (i + 1) / 28; M.face('black', [(-2.3 + (.62 if y > 0 else -.62), 0, 3.4115), (-2.3 + (.62 if y > 0 else -.62) + .33 * cos(t), .33 * sin(t), 3.4115), (-2.3 + (.62 if y > 0 else -.62) + .33 * cos(u), .33 * sin(u), 3.4115)])
        for x in (-3.0, .55, 1.35, 4.2): M.box('steel_dark', x - .35, x + .35, .52, .98, .32, .66); M.tube('steel', [(x - .3, .75, .67), (x + .3, .75, .67)], .02, 8)                      # 電瓶箱、儲氣筒
        for y in (.55, .80): M.tube('steel_dark', [(-1.6, y - .2, .52), (-.4, y - .2, .52)], .12, 16)
        M.tube('steel', [(-5.0, .7, .38), (-6.02, .8, .36), (-6.13, .8, .36)], .05, 14); M.tube('black', [(-6.128, .8, .36), (-6.133, .8, .36)], .042, 14)
    if Q() < 2:
        for x in (BWB / 2, -BWB / 2):
            for s in (-1, 1): M.box('black', x - Rw - .06, x - Rw - .045, *sorted((s * .82, s * 1.22)), .16, .48)                                                               # 擋泥板
    for i in range((9, 5, 0)[Q()]): x = -3.3 + i * (.25 if Q() == 0 else .45); M.box('grey', x, x + .10, -.6, .6, 3.40, 3.405)
    M.stack('white', [(rect(1.6, 2.3, -.35, .35, .05), 3.18), (rect(1.6, 2.3, -.35, .35, .05), 3.25)]); M.box('black', -5.6, 4.4, -.45, .45, .28, .60)
    for x in (BWB / 2, -BWB / 2): M.box('black', x - .09, x + .09, -.95, .95, BR - .09, BR + .09)
proto('Veh_bus', bus, 0)
def leaf(w):
    def f(M):
        h0, h1 = DZ[0] + .015, DZ[1] - .015; M.box('white', 0, w, -.018, .018, h0, .95); M.box('black', 0, w, -.018, .018, .95, h1)
        for s in (-1, 1): y = s * .021; q = [(.055, y, 1.0), (w - .055, y, 1.0), (w - .055, y, h1 - .06), (.055, y, h1 - .06)]; M.face('glass', q[::-s]); q = [(.055, y, .52), (w - .055, y, .52), (w - .055, y, .90), (.055, y, .90)]; M.face('glass', q[::-s])
        if Q() == 0:                                                                                  # 門邊膠條、玻璃壓條、鉸鏈、開門警語條
            for s in (-1, 1):
                y = s * .022
                for z0, z1 in ((1.0, h1 - .06), (.52, .90)): M.tube('black', [(.055, y, z0), (w - .055, y, z0), (w - .055, y, z1), (.055, y, z1), (.055, y, z0)], .008, 5, cap=False)
            M.tube('rubber', [(w + .002, 0, h0 + .01), (w + .002, 0, h1 - .01)], .016, 10); M.tube('steel_dark', [(.0, 0, h0), (.0, 0, h1)], .020, 10); M.box('yellow', .04, w - .04, -.0215, .0215, .455, .48)
            for z in (.62, 1.3, 2.2): M.tube('steel', [(.0, 0, z), (.0, 0, z + .10)], .028, 10)
        if Q() < 2: M.tube('yellow', [(w - .10, .02, 1.0), (w - .10, .06, 1.05), (w - .10, .06, 1.5), (w - .10, .02, 1.55)], .012, 6)
    return f
for d in DOORS: proto(d['leaf'], leaf((d['x1'] - d['x0']) / 2 - .006), .004)
META['bus'] = dict(length=BL, width=BW2 * 2, height=3.4, front=BF, rear=BF - BL, wheelbase=BWB, radius=BR, wheel='Wheel_bus', wheels=[[BWB / 2, 1.05], [BWB / 2, -1.05], [-BWB / 2, 1.07], [-BWB / 2, -1.07], [-BWB / 2, .75], [-BWB / 2, -.75]],
                   doors=[dict(leaf=d['leaf'], x=x, y=-1.222, a=a, s=s) for d in DOORS for x, a, s in ((d['x0'], 0, 1), (d['x1'], pi, -1))])

# ============ 車輪 ============
for n, R_, W_, st in (('Wheel_five', .32, .20, 'five'), ('Wheel_ten', .35, .22, 'ten'), ('Wheel_steel', .285, .165, 'steel'), ('Wheel_bus', BR, .28, 'bus')): proto(n, lambda M, a=(R_, W_, st): wheel(M, *a, rim=.60 if a[2] == 'bus' else .68), 0)
WR = dict(Wheel_five=.32, Wheel_ten=.35, Wheel_steel=.285, Wheel_bus=BR)

# ============ 輸出 ============
OUT = HERE + '/build'; WEB = os.path.join(HERE, '..', 'web', 'public', 'models'); os.makedirs(OUT, exist_ok=True); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
json.dump(dict(palette=PAL, paletteNames=list(FLAT), wheelRadius=WR, models=META), open(WEB + '/vehicles.json', 'w'), separators=(',', ':'), default=float)
for m in MATS.values():                                      # GLB 只帶材質名稱，貼圖由網頁端另外載入
    for l in [l for l in m.node_tree.links if l.to_node.type == 'BSDF_PRINCIPLED']: m.node_tree.links.remove(l)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT + '/vehicles.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_skins=False, export_morph=False, export_materials='EXPORT')
for n in dict.fromkeys(k[:-4] for k in PROTO): print(f'TRI {n:14s}', [tri(PROTO[f'{n}__L{q}']) for q in range(3)])

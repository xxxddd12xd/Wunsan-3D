"""長庚院區：停車場、兒童大樓、復健大樓（護理站病房）、天橋，以及岔路北側的排水溝。都有 L0/L1/L2。
參考照片：長庚停車場、長庚醫院(停車場)（停車場東面、圓弧格柵）、長庚醫院(復健大樓-天橋-兒童大樓)（停車場北面、逃生梯、天橋、兒童大樓西北面）、
長庚醫院(兒童大樓-側門入口)（兒童大樓西南端）、長庚醫院(復健大樓-舊照)（復健大樓南面）、公園路(向南)（兩棟北端）、長庚醫院(排水溝-兒童大樓-舊照)（排水溝）。
平面依「空拍圖」換算（0.24 m/px，南北向依模型比例壓縮）。屋頂高度依內政部 DSM（dsm_data.json，用 check_heights.py 核對），各層高度依照片的樓層比例分配。座標同 2_build_scene.py。"""
from lib_mesh import *
import lib_street as St
from lib_street import sign, solid, ccw, landmark, pane, text, M_face, block, rail_fence, NORTH, SOUTH, EAST, WEST
Q = lambda: S.Q
FLATS = (('cg_glass', (.045, .085, .125), .12, .1), ('cg_brown', (.29, .225, .175), .7, 0), ('cg_beige', (.50, .435, .355), .7, 0), ('cg_fin', (.27, .215, .165), .55, .2), ('cg_blind', (.52, .50, .46), .75, 0), ('cg_beam', (.47, .37, .20), .55, 0), ('cg_truss', (.36, .325, .275), .6, .1), ('cg_duct', (.45, .42, .35), .8, 0), ('cg_post', (.25, .19, .135), .55, .1), ('cg_rail', (.05, .075, .125), .14, 0), ('cg_steel', (.21, .22, .22), .5, .5),
         ('letter_orange', (.86, .20, .025), .45, 0), ('letter_sky', (.12, .42, .72), .45, 0), ('cg_canopy', (.30, .25, .20), .5, .2))
def materials():
    mat('wash_grey', 'wash_grey.jpg', rough=.85, scale=.8); mat('tile_sand', 'tile_sand.jpg', scale=.5)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 平面 ============
GX0, GX1, GY0, GY1, GR = 21, 66, -106, -48.5, 20                               # 停車場
FL = [0, 5.0, 9.45, 13.85, 17.75, 21.73]; GH = FL[-1]; B0, B1 = .95, 1.45           # 停車場各層樓板（二、三樓較高，見「天橋-兒童大樓」）；樓板帶往下、往上的高度，約佔層高六成
WU, WV = V((-.875, -.484)).normalized(), V((-.484, .875)).normalized(); W0 = V((-15.5, -103))      # 兒童大樓：長軸朝東北，西端緊鄰院區道路
_w = lambda u, v: tuple(W0 + WU * u + WV * v)
WHITE = [_w(*p) for p in ((5.5, 0), (1.1, 7.2), (1.1, 9), (0, 9), (0, 46), (100, 46), (100, 0))]
WHITE_E = ('chamfer', 'slot', 'none', 'end_w', 'south', 'end_e', 'north')       # 每個邊的立面
WARD = [(143, -47), (71.7, -83.3), (69.3, -106.6), (39, -122), (49, -141.6), (97, -117.1), (106.7, -90.2), (153, -66.6)]      # 復健大樓：兩翼前後錯開，中間以折面相接
WARD_E = ('se_w', 'angle', 'se_e', 'end_ne', 'nw_e', 'nw_mid', 'nw_w', 'end_sw')
area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); assert area(WHITE) > 0 and area(WARD) > 0
DR0, DR1 = Tn.DRAIN; DRY = -37.52                                               # 排水溝東西端；護欄中心線
def _in(P, x, y, d):
    """點在多邊形內或離邊 d 公尺內"""
    c = False; p = V((x, y))
    for a, b in zip(P, P[1:] + P[:1]):
        A, B = V(a), V(b); t = min(1, max(0, (p - A).dot(B - A) / (B - A).length_squared))
        if (A.lerp(B, t) - p).length < d: return True
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def clear(n, x, y):
    """院區建築、天橋與排水溝的範圍內不放植栽與街道小物"""
    if not -150 < y < -36 or not -135 < x < 172: return False
    tree = n.startswith(('Terminalia', 'Rain', 'TreeBrace')); d = 3.0 if tree else .8
    if (20.2 if tree else 18.8) < x < DR1 + 1 and -43.3 - .3 * tree < y < -37.1: return True
    if tree and -22 < x < 20 and -107 < y < -96: return True
    if 4 < x < 21 and -101.5 < y < -80: return True                               # 停車場出入口的車道
    return _in(WHITE, x, y, d) or _in(WARD, x, y, d + 1.0) or (GX0 - 1 - d < x < GX1 + d and GY0 - d < y < GY1 + min(d, 1.5))
CLEAR.append(clear)

# ============ 共用零件 ============
def window(M, x0, x1, z0, z1, y, n=2, dark=.55, f=.07, tr=0):
    """白框窗：y 為玻璃面；n 為直向分格，tr>0 時在該高度比例加橫料。遠級只留玻璃，中級以白底襯出窗框"""
    q = Q(); r = R(0, 1); g = 'win_dark' if r < dark else 'cg_blind' if r < dark + .25 else 'win_lit'
    if q == 2: M.face(g, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); return
    if q == 1:
        M.face('white', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); w = (x1 - x0 - f) / n
        for i in range(n): a = x0 + f + i * w; M.face(g, [(a, y - .03, z0 + f), (a + w - f, y - .03, z0 + f), (a + w - f, y - .03, z1 - f), (a, y - .03, z1 - f)])
        return
    for i in range(n):                                                          # 每扇各自決定有沒有拉窗簾
        a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); M.face(g if R(0, 1) < .7 else 'win_dark', [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)])
    for z in (z0, z1 - f): M.box('white', x0, x1, y - .07, y, z, z + f, 'b')
    for i in range(n + 1): a = mix(x0, x1 - f, i / n); M.box('white', a, a + f, y - (.07 if i in (0, n) else .05), y, z0 + f, z1 - f, 'tdb')
    if tr: z = mix(z0, z1, tr); M.box('white', x0 + f, x1 - f, y - .05, y, z, z + f * .8, 'lrb')
def wall(M, m, L, z0, z1, za, zb, H, d=.22, x0=0):
    """一層樓的牆面，H=[(x0, x1)…] 是同高的窗洞，含側面、窗台與窗楣的厚度"""
    f = lambda a, b, c, e: b - a > 1e-3 and e - c > 1e-3 and M.face(m, [(a, 0, c), (b, 0, c), (b, 0, e), (a, 0, e)])
    if not H: f(x0, L, z0, z1); return
    f(x0, L, z0, za); f(x0, L, zb, z1); e = [x0] + [v for h in H for v in h] + [L]
    for a, b in zip(e[::2], e[1::2]): f(a, b, za, zb)
    if Q() == 2: return
    for a, b in H:
        M.face(m, [(a, 0, za), (b, 0, za), (b, d, za), (a, d, za)]); M.face(m, [(a, d, zb), (b, d, zb), (b, 0, zb), (a, 0, zb)]); M.face(m, [(a, d, za), (a, d, zb), (a, 0, zb), (a, 0, za)]); M.face(m, [(b, 0, za), (b, 0, zb), (b, d, zb), (b, d, za)])
def rail(M, m, P, h=1.0, step=2.4, bars=2, r=.028):
    """沿折線 P（含高度）的管欄杆"""
    P = [V(p) for p in P]
    for a, b in zip(P, P[1:]):
        for k in range(bars): z = V((0, 0, h * (k + 1) / bars)); M.tube(m, [a + z, b + z], r, 6 if Q() == 0 else 4)
        n = max(1, round((b - a).length / step))
        for i in range(n + 1): p = a.lerp(b, i / n); M.tube(m, [p, p + V((0, 0, h))], r, 6 if Q() == 0 else 4)
def tank(M, x, y, z, r, h, m='steel'):
    """屋頂冷卻水塔：圓筒、風扇罩與支架"""
    n = (26, 14, 8)[Q()]; M.tube(m, [(x, y, z + v) for v in (.6, .7, h * .62, h * .72, h * .72, h)], r, n, rs=[r * .9, r, r, r * .72, r * .62, r * .66], raw=True)
    if Q() == 0:
        for a in range(8): t = a * pi / 4; M.tube('steel_dark', [(x + r * .8 * cos(t), y + r * .8 * sin(t), z), (x + r * .8 * cos(t), y + r * .8 * sin(t), z + .7)], .06, 6)
        for a in range(6): t = a * pi / 3; M.box('steel_dark', x - .04 + r * .3 * cos(t), x + .04 + r * .3 * cos(t), y - r * .3, y + r * .3, z + h, z + h + .05)
    else: M.box('steel_dark', x - r * .8, x + r * .8, y - r * .8, y + r * .8, z, z + .6)

# ============ 停車場 ============
def garage(M):
    """東面：米色磁磚樓板帶、橘柱、弧形花台、雨庇與入口；東南角大圓弧包垂直格柵；南面西端白色波浪陽台；北面折線樓板帶與鋼構逃生梯"""
    q = Q(); F = 5; n = (30, 16, 8)[q]; C = V((GX0 + GR, GY1 - GR)); arc = [(C.x + GR * cos(radians(90 + 90 * i / n)), C.y + GR * sin(radians(90 + 90 * i / n))) for i in range(n + 1)]; P = [(GX0, GY0), (GX1, GY0), (GX1, GY1)] + arc
    M.stack('black', [(off(P, -6.5), -1), (off(P, -6.5), GH - .4)], False)
    for f in range(1, F + 1): z = FL[f]; M.stack('concrete' if f == F else 'concrete_dark', [(off(P, -.45), z - .34), (off(P, -.45), z)])
    M.stack('concrete_dark', [(off(P, -.3), -1), (off(P, -.3), .02)])
    planter = lambda x, w, z, y=-.35, d=.62: [(x + w * t / k, y - d * sin(pi * t / k) ** .6) for k in ((14, 6, 3)[q],) for t in range(k + 1)]
    def box_planter(x, w, z):
        A = planter(x, w, z); M.stack('tile_sand', [(A, z - .32), (A, z + .62)], False); M.stack('concrete', [(off(A, .03), z + .62), (off(A, .03), z + .72)]); M.face('concrete', [(*p, z - .32) for p in reversed(A)])
    # ---- 東面（臨院區道路），由南往北 ----
    L = M.edge((GX0, C.y), (GX0, GY0)); nb = 5; E0, E1 = 1.5, L - 1.4; bw = (E1 - E0) / nb
    M.stack('wash_grey', [(rect(-.2, 1.5, -1.0, 1.2), -1), (rect(-.2, 1.5, -.75, 1.2), GH + .7)]); M.box('concrete', E1, L, -.62, 1.0, -1, GH + 1.6)                          # 南端斜面柱、北端清水柱
    for f in range(1, F + 1):
        z = FL[f]
        if f == 1: M.box('concrete', E0, E1, -.35, 0, z - .75, z + .80); M.box('concrete', E0, E1, -.42, .02, z + .80, z + .88)
        elif f == F:                                                            # 女兒牆：主帶、下方內縮的副樑、出挑的簷板
            M.box('tile_sand', E0, E1, -.35, 0, z - .30, z + 1.45); M.box('garage_tile', E0, E1, -.05, .30, z - 1.05, z - .34); M.box('cg_canopy', -1, L + .9, -.95, .2, z + 1.60, z + 1.78); M.box('concrete', E0, E1, -.42, .02, z + 1.45, z + 1.60)
        else:
            M.box('tile_sand', E0, E1, -.35, 0, z - B0, z + B1); M.box('concrete', E0, E1, -.42, .02, z + B1, z + B1 + .08)
            for i in range(nb): box_planter(E0 + (i + .08) * bw, 3.7, z + .68)
        if f < F and q < 2:
            y0 = z + (.88 if f == 1 else B1 + .08); M.tube('steel', [(E0, -.2, y0 + .22), (E1, -.2, y0 + .22)], .025, 5)
            if q == 0: [M.tube('steel', [(E0 + k * 1.5, -.2, y0), (E0 + k * 1.5, -.2, y0 + .22)], .016, 5) for k in range(int((E1 - E0) / 1.5) + 1)]
        if f > 1 and q < 2:                                                     # 天花下的紅色消防管與撒水頭
            M.tube('red', [(E0, 1.2, z - 1.08), (E1, 1.2, z - 1.08)], .035, 5)
            if q == 0: [M.tube('red', [(E0 + (k + .5) * 2.3, 1.2, z - (1.28 if k % 2 else .34)), (E0 + (k + .5) * 2.3, 1.2, z - 1.08)], .022, 5) for k in range(int((E1 - E0) / 2.3))]
    for i in range(nb + 1):
        x = E0 + .5 + i * (bw - .16)
        for f in range(F):
            for y in (.32, 5.2) if q == 0 else (.32,): M.box('garage_col' if f else 'concrete', x - .42, x + .42, y, y + .8, FL[f], FL[f + 1] - .34, 'td')
        M.box('garage_col', x - .43, x + .43, .31, 1.13, .9, 2.9, 'td')                                      # 底層柱的橘色警示漆
    if q < 2:
        for f in range(F):
            for i in range(nb * 2): x = 3 + i * bw / 2; M.box('lamp', x, x + 1.5, 2.4, 2.5, FL[f + 1] - .46, FL[f + 1] - .40)
    # 底層：矮牆、雨庇、門架、收費亭
    M.box('tile_sand', E0, 12.1, -.25, 0, -1, .95); M.box('concrete', E0, 12.2, -.30, .05, .95, 1.03); M.box('wash_grey', 1.0, 12.7, -1.7, -.25, -1, .30)
    if q < 2: rail(M, 'steel', [(E0, -.12, 1.03), (12.1, -.12, 1.03)], .42, 1.6, 2, .022)
    M.box('tile_sand', E0, E1, -.30, 0, 3.35, FL[1] - .75); M.stack('cg_canopy', [(rect(4, E1 - 1.6, -2.7, -.05), 3.55), (rect(3.9, E1 - 1.5, -2.85, -.05), 3.80), (rect(3.9, E1 - 1.5, -2.85, -.05), 4.02)]); M.box('concrete', 3.8, E1 - 1.4, -2.95, -.05, 4.02, 4.14)
    if q == 0:
        for k in range(1, 11): x = 4 + k * 2.75; M.box('slab_dark', x - .012, x + .012, -2.862, -2.6, 3.58, 4.02, 'tb')            # 雨庇鋁板接縫
    if q < 2:
        for i, ch in enumerate('長庚醫院停車場'): text(M, 'letter_orange', ch, .78, M_face(7.0 + i * .84, -2.88, 4.52), .05 * (q == 0))
        text(M, 'letter_sky', 'CHANG GUNG HOSPITAL PARKING', .66, M_face(18.6, -2.88, 4.50), .05 * (q == 0))
    for x in (13.4, 17.7, 21.9): M.box('cg_post', x - .13, x + .13, -5.0, -4.7, -1, 3.56)
    for k, a, b in (('gar_exit', 13.25, 17.65), ('gar_in', 17.75, 22.05)): c = (a + b) / 2; sign(M, k, (c, -5.06, 3.10), NORTH, b - a, .80, 'slab_dark', .34)
    sign(M, 'gar_limit', (20.1, -4.98, 2.44), NORTH, 1.7, .46, 'white', .05); M.tube('yellow', [(17.9, -4.85, 2.12), (21.7, -4.85, 2.12)], .035, 8)
    M.box('concrete', 22.4, 26.1, -4.6, -2.7, -1, .15); M.box('tile_sand', 22.6, 25.9, -4.4, -2.8, .15, 1.05); M.box('concrete', 22.5, 26, -4.5, -2.75, 1.05, 1.13); M.box('cg_glass', 22.65, 25.85, -4.35, -2.85, 1.13, 2.62); M.box('concrete', 22.2, 26.3, -4.75, -2.55, 2.62, 2.90)
    for x in (22.62, 23.68, 24.74, 25.8): M.box('white', x, x + .08, -4.38, -2.82, 1.13, 2.62, 'td')
    M.box('white', 22.62, 25.88, -4.38, -4.34, 2.10, 2.17); M.box('board', 22.7, 25.8, -4.365, -4.345, 1.13, 1.95)
    for x in (26.7, 30.9): M.box('cg_post', x - .12, x + .12, -4.9, -4.65, -1, 3.0)
    sign(M, 'gar_moto', (28.8, -4.95, 2.62), NORTH, 4.5, .72, 'cg_post', .30)
    for x, w in ((14.1, 2.6), (18.4, 2.6), (27.4, 2.2)):                         # 柵欄機：黃色機箱、紅白橫桿、發票機
        M.box('yellow', x - .17, x + .17, -3.9, -3.5, -.3, 1.10); M.box('steel', x - .20, x + .20, -3.94, -3.46, 1.10, 1.16); k = (6, 3, 1)[q]
        for j in range(k): M.box('red' if j % 2 else 'white', x + .17 + w * j / k, x + .17 + w * (j + 1) / k, -3.74, -3.66, .92, 1.0)
        M.box('steel', x - .55, x - .28, -4.3, -4.0, -.3, 1.35); M.box('garage_col', x - .9, x + .5, -4.45, -3.4, -.3, .14)
        if q == 0: M.box('black', x - .53, x - .30, -4.306, -4.29, .95, 1.22); M.box('red', x - .5, x - .33, -4.31, -4.29, .74, .82)
    # ---- 北面：逃生梯在東側，樓板帶外挑，西端整片實牆 ----
    L = M.edge((GX0, GY0), (GX1, GY0)); M.box('tile_sand', 37.4, L, -.55, .4, -1, GH + 1.45); M.box('concrete', 37.3, L + .1, -.6, .45, GH + 1.45, GH + 1.6); M.box('concrete', 0, 1.3, -.5, .9, -1, GH + 1.6); M.box('garage_tile', 1.3, 12.6, -.1, .2, -1, GH + 1.45)
    M.box('cg_canopy', -.9, L + .6, -1.7, .3, GH + 1.60, GH + 1.80)
    for f in range(1, F + 1):
        z = FL[f]; a, b = 11.4, 38.2
        if f == 2:                                                              # 辦公層：樓板帶西段抬高、東段降低成玻璃欄杆，後面是整面窗
            for (u0, d0), (u1, d1) in zip(((a, -.35), (29.5, -.35), (32.6, 1.05)), ((29.5, -.35), (32.6, 1.05), (b, 1.05))):
                B = [(u0, z + d0 - 1.15), (u1, z + d1 - 1.15 - (.0 if d1 < 0 else .5)), (u1, z + d1), (u0, z + d0)]; B[0] = (u0, z + d0 - 1.15 - (0 if d0 < 0 else .5))
                M.face('tile_sand', [(u, -1.0, v) for u, v in B]); M.face('concrete', [(B[3][0], -1.0, B[3][1]), (B[2][0], -1.0, B[2][1]), (B[2][0], 0, B[2][1]), (B[3][0], 0, B[3][1])]); M.face('concrete_dark', [(B[0][0], 0, B[0][1]), (B[1][0], 0, B[1][1]), (B[1][0], -1.0, B[1][1]), (B[0][0], -1.0, B[0][1])])
                if d0 < 1:
                    k = max(1, round((u1 - u0) / 1.35)); g = lambda t: (mix(u0, u1, t), z + mix(d0, d1, t))
                    for i in range(k):
                        (p0, h0), (p1, h1) = g(i / k), g((i + 1) / k); M.face('cg_rail', [(p0 + .05, -.92, h0 + .08), (p1 - .05, -.92, h1 + .08), (p1 - .05, -.92, h1 + 1.0), (p0 + .05, -.92, h0 + 1.0)]); M.face('cg_rail', [(p1 - .05, -.90, h1 + .08), (p0 + .05, -.90, h0 + .08), (p0 + .05, -.90, h0 + 1.0), (p1 - .05, -.90, h1 + 1.0)])
                        if q < 2: M.box('steel', p0 - .025, p0 + .025, -.95, -.87, h0, h0 + 1.05); M.tube('steel', [(p0, -.91, h0 + 1.05), (p1, -.91, h1 + 1.05)], .03, 6)
            for u0, u1, k in ((12.6, 18.4, 4), (19.8, 28.6, 6), (30.0, 36.6, 4)):
                zt = FL[3] - .5; M.face('win_dark', [(u0, .9, z), (u1, .9, z), (u1, .9, zt), (u0, .9, zt)])
                for i in range(k + 1): x = mix(u0, u1 - .1, i / k); M.box('steel_dark', x, x + .1, .78, .9, z, zt, 'tdb')
                if q < 2: M.box('steel_dark', u0, u1, .78, .9, z + 2.35, z + 2.45, 'b')
            for u in (18.4, 28.6): M.box('tile_sand', u, u + 1.4, -.2, 1.1, z - .3, FL[3] - .3, 'td')
            A = planter(17.2, 3.6, z, -1.0); M.stack('tile_sand', [(A, z - 1.0), (A, z - .1)]); continue
        top = f == F; m = 'concrete' if f == 1 else 'tile_sand'; M.box(m, a, b, -1.0, 0, z - (.35 if top else B0 if f > 1 else .65), z + (hi := 1.35 if top else B1 if f > 1 else 1.05)); M.box('concrete', a - .04, b + .04, -1.07, .02, z + hi, z + (1.6 if top else hi + .08))
        if f in (3, 4): A = planter(17.2, 3.2, z, -1.0); M.stack('tile_sand', [(A, z + .25), (A, z + B1 - .13)]); M.stack('concrete', [(off(A, .03), z + B1 - .13), (off(A, .03), z + B1 - .05)])
        if q < 2 and not top: M.tube('steel', [(a, -.85, z + hi + .31), (b, -.85, z + hi + .31)], .025, 5)
        for x in (12.2, 19.4, 28.6, 36.2):
            if f < F: M.box('garage_col' if x in (19.4, 28.6) else 'garage_tile', x - .42, x + .42, .32, 1.1, z, FL[f + 1] - .34, 'td')
            if q == 0: lo = .35 if top else B0 if f > 1 else .65; M.face('concrete', [(x - .2, 0, z - lo - .01), (x + .2, 0, z - lo - .01), (x + .2, -.95, z - lo - .01), (x - .2, -.95, z - lo - .01)][::-1]); M.box('garage_tile', x - .2, x + .2, -.9, .3, z - lo - (.20 if not top else .25), z - lo + .03)
    for x in (12.2, 19.4, 28.6, 36.2): M.box('garage_col', x - .42, x + .42, .32, 1.1, 0, FL[1] - .5, 'td')
    M.stack('wash_grey', [(rect(14.6, 27.4, -7.6, -1.6), -1.5), (rect(14.6, 27.4, -7.6, -1.6), 3.7)]); M.box('concrete', 14.5, 27.5, -7.7, -1.5, 3.7, 3.84)          # 機房：洗石子牆、三道百葉
    for x in (16.4, 18.2, 20.0):
        M.box('black', x, x + .85, -7.63, -7.5, .6, 2.7, 'b')
        if q == 0: [M.box('steel_dark', x + .03, x + .82, -7.68, -7.6, .66 + k * .16, .72 + k * .16) for k in range(13)]
    stairs(M, q)
    # ---- 西面 ----
    L = M.edge((GX1, GY0), (GX1, GY1))
    for f in range(1, F + 1): z = FL[f]; M.box('tile_sand', 0, L, -.3, 0, z - .95, z + 1.45); M.box('concrete', 0, L, -.36, .02, z + 1.45, z + (1.6 if f == F else 1.53))
    for i in range(8):
        for f in range(F): x = 1 + i * (L - 2) / 7; M.box('garage_col' if f else 'concrete', x - .4, x + .4, .32, 1.1, FL[f], FL[f + 1] - .34, 'td')
    M.X = Matrix()
    # ---- 圓弧與南面的垂直格柵 ----
    line = [(57.5, GY1)] + arc; O = [V(p) for p in line]; st = (.44, .62, 1.3)[q]; out = lambda p: V((0, 1)) if p.x > C.x else (p - C).normalized()
    for a, b in zip(O, O[1:]):
        for z0, z1, d, m in [(FL[f] - .34, FL[f] + .75, .10, 'garage_tile') for f in range(1, F)] + [(GH - .3, GH + .45, .30, 'garage_tile'), (-1, .55, .75, 'wash_grey')] + [(FL[f] + 2.2, FL[f] + 2.32, .34, 'cg_canopy') for f in range(F)]:
            na, nb_ = out(a) * d, out(b) * d; A, B = a + na, b + nb_; M.face(m, [(*B, z0), (*A, z0), (*A, z1), (*B, z1)], smooth=True); i0, i1 = a + na * .2, b + nb_ * .2; M.face(m, [(*B, z1), (*A, z1), (*i0, z1), (*i1, z1)]); q == 0 and M.face(m, [(*A, z0), (*B, z0), (*i1, z0), (*i0, z0)])
    acc = 0
    for a, b in zip(O, O[1:]):                                                  # 格柵高過屋頂，頂端留一圈透空，看得到天空
        Lk = (b - a).length; e = (b - a) / Lk
        while acc < Lk:
            p = a + e * acc; n_ = out(p); t = V((-n_.y, n_.x)); M.X = Matrix(((t.x, n_.x, 0, p.x), (t.y, n_.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1))); w = .055 if q < 2 else .16; M.box('cg_fin', -w, w, .36, .66, .5, GH + 1.62, 'td'); acc += st
        acc -= Lk
    M.X = Matrix(); ring = lambda d: [p + out(p) * d for p in O]
    for A, B, z0, z1 in ((ring(.95), ring(-1.1), GH + 1.62, GH + 1.84),):
        for i in range(len(O) - 1):
            for (p0, p1, h) in ((A[i + 1], A[i], 0), (B[i], B[i + 1], 0)): M.face('cg_canopy', [(*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1)], smooth=True)
            M.face('cg_canopy', [(*A[i], z1), (*B[i], z1), (*B[i + 1], z1), (*A[i + 1], z1)]); M.face('cg_canopy', [(*A[i], z0), (*A[i + 1], z0), (*B[i + 1], z0), (*B[i], z0)])
    for i in range(0, len(O), (4, 4, 4)[q]): p = O[i]; M.tube('cg_steel', [(*(p - out(p) * .8), GH), (*(p - out(p) * .8), GH + 1.65)], .09, 6)
    for a, b in zip(O, O[1:]):                                                  # 屋頂層的迴旋車道內牆（空拍圖可見）
        if a.x < C.x + .1: i0, i1 = C + (a - C) * .62, C + (b - C) * .62; M.face('concrete', [(*i0, GH), (*i1, GH), (*i1, GH + .95), (*i0, GH + .95)]); M.face('concrete', [(*i1, GH), (*i0, GH), (*i0, GH + .95), (*i1, GH + .95)])
    M.box('black', 41.5, 55, GY1 - 13, GY1 - 9.4, GH, GH + .03); M.box('concrete', 41.3, 55.2, GY1 - 13.25, GY1 - 13, GH, GH + .95); M.box('concrete', 41.3, 55.2, GY1 - 9.4, GY1 - 9.15, GH, GH + .95)
    if q < 2:                                                                   # 屋頂停車格線
        for i in range(15): y = GY0 + 6 + i * 2.6; [M.box('paint_white', a, a + 5, y, y + .1, GH, GH + .012, 'd') for a in (28, 37, 48, 57)]
    # ---- 白色波浪陽台 ----
    k = (36, 12, 5)[q]
    for f in range(1, F + 1):
        z = FL[f]; W = [(57.6 + 8.4 * i / k, GY1 + 1.5 + .95 * sin(2 * pi * i / k + .5)) for i in range(k + 1)]; Pw = ccw(W + [(65.96, GY1 - .9), (57.6, GY1 - .9)]); M.stack('white_clean', [(Pw, z - B0), (Pw, z + B1)]); M.stack('concrete', [(off(Pw, .04), z + B1), (off(Pw, .04), z + B1 + .08)])
        if q == 0: M.tube('steel', [(x, y - .12, z + B1 + .34) for x, y in W], .025, 6); [M.tube('steel', [(x, y - .12, z + B1 + .08), (x, y - .12, z + B1 + .34)], .016, 5) for x, y in W[::4]]
    M.box('white_clean', 57.6, 61.5, GY1 - 1, GY1 + .3, -1, FL[1] - .5); M.box('tile_sand', 61.5, 66, GY1 - 1, GY1 - .4, -1, FL[1] - .5); [M.box('garage_tile', 57.7, 60.5, GY1 - 1.2, GY1 - .6, FL[f], FL[f + 1] - .5) for f in range(1, F)]
    M.box('white_clean', 59.8, 63.4, GY1 - 5.2, GY1 - 1.0, GH, GH + 3.8); M.box('concrete', 59.7, 63.5, GY1 - 5.3, GY1 - .9, GH + 3.8, GH + 3.95); text(M, 'letter_sky', 'P', 2.4, Matrix(((-1, 0, 0, 61.6), (0, 0, 1, GY1 - .985), (0, 1, 0, GH + 2.2), (0, 0, 0, 1))))          # 屋頂梯間與 P 字（見「望向停車場與長庚」，DSM 高出屋頂 3.9 m）
def stairs(M, q):
    """北側鋼構折返逃生梯：藍色玻璃欄板、清水圓柱，頂上斜向大雨庇。M.X 為停車場北面座標"""
    X = (1.6, 4.4, 9.8, 12.8); Y0, Y1, Y2 = -5.9, -3.7, -1.4; m = 'cg_steel'
    def panel(a, b):                                                            # 一段欄板：玻璃、立柱、上下橫桿
        a, b = V(a), V(b); L = V((b.x - a.x, b.y - a.y)).length; k = max(1, round(L / 1.15)); up = V((0, 0, 1)); e = (b - a).normalized(); s = V((e.y, -e.x, 0)).normalized() * .012
        for i in range(k):
            p, r = a.lerp(b, i / k), a.lerp(b, (i + 1) / k); g = (r - p) * .06; c = [p + g + up * .10, r - g + up * .10, r - g + up * 1.12, p + g + up * 1.12]; M.face('cg_rail', [v + s for v in c]); M.face('cg_rail', [v - s for v in c[::-1]])
            if q < 2: M.tube('steel', [p, p + up * 1.22], .026, 5)
        for h in (.05, 1.22) if q < 2 else (1.22,): M.tube('steel', [a + up * h, b + up * h], .034, 6)
        M.tube('steel', [b, b + up * 1.22], .026, 5)
    def slab(x0, x1, y0, y1, z): M.box('concrete_dark', x0, x1, y0, y1, z - .10, z); [M.box(m, x0, x1, y - .06, y + .06, z - .34, z - .10) for y in (y0 + .06, y1 - .06)]; q == 0 and [M.box(m, x - .05, x + .05, y0, y1, z - .28, z - .10) for x in (x0 + .05, (x0 + x1) / 2, x1 - .05)]
    def flight(x0, x1, y0, y1, z0, z1):
        n = (11, 5, 1)[q]
        for y in (y0 + .05, y1 - .05): M.face(m, [(x0, y, z0 - .34), (x1, y, z1 - .34), (x1, y, z1), (x0, y, z0)]); M.face(m, [(x1, y, z1 - .34), (x0, y, z0 - .34), (x0, y, z0), (x1, y, z1)])
        for i in range(n): a, b = i / n, (i + 1) / n; z = mix(z0, z1, b); M.box('concrete_dark', *sorted((mix(x0, x1, a), mix(x0, x1, b))), y0, y1, z - (.05 if q < 2 else .3), z)
    lv = [0] + FL[1:]
    for f in range(5):
        z0, z1 = lv[f], lv[f + 1]; zm = (z0 + z1) / 2
        flight(X[1], X[2], Y0, Y1, z0, zm); flight(X[2], X[1], Y1, Y2, zm, z1); slab(X[2], X[3], Y0, Y2, zm); slab(X[0], X[1], Y0, Y2, z1)
        panel((X[1], Y0, z0), (X[2], Y0, zm)); panel((X[2], Y0, zm), (X[3], Y0, zm)); panel((X[3], Y0, zm), (X[3], Y2, zm)); panel((X[2], Y2, zm), (X[1], Y2, z1)); panel((X[0], Y0, z1), (X[1], Y0, z1)); panel((X[0], Y2, z1), (X[0], Y0, z1)); panel((X[1], Y1, z1), (X[2], Y1, zm))
    top = GH + 3.6
    for x, y in ((3.2, -3.7), (11.2, -3.7), (3.2, -.9), (11.2, -.9)): M.tube('concrete', [(x, y, -1), (x, y, top + (-y - 1) * .22)], .24, 12)
    c = lambda d: [(-2.4, -8.6), (14.4, -8.6), (14.4, 1.6), (-2.4, 1.6)]; h = lambda y, o: top + .1 + (-y - 1) * .22 + o; R_ = c(0)
    M.face('cg_canopy', [(x, y, h(y, .34)) for x, y in R_]); M.face('cg_canopy', [(x, y, h(y, 0)) for x, y in reversed(R_)]); [M.face('cg_steel', [(*a, h(a[1], 0)), (*b, h(b[1], 0)), (*b, h(b[1], .34)), (*a, h(a[1], .34))]) for a, b in zip(R_, R_[1:] + R_[:1])]
    if q == 0:
        for i in range(1, 12): x = -2.4 + i * 1.4; M.face('cg_steel', [(x, 1.5, h(1.5, -.02)), (x, -8.5, h(-8.5, -.02)), (x + .05, -8.5, h(-8.5, -.02)), (x + .05, 1.5, h(1.5, -.02))][::-1])
        for x in (3.2, 11.2): M.tube(m, [(x, 1.2, h(1.2, -.16)), (x, -8.2, h(-8.2, -.16))], .14, 8)

# ============ 兒童大樓 ============
WZ = [0, 2.95] + [2.95 + 4.53 * i for i in range(1, 5)] + [21.07 + 3.85 * i for i in range(1, 8)]; WN, WH = len(WZ) - 1, 49.8      # 十二層的分割縫（窗頂貼著縫）：下段每層 4.53 m、上面七層 3.85 m，由「公園路(向南)」北端的窗列量得
def sill(M, x0, x1, z, notch):
    """窗下出挑的磁磚花台；長的一組中間有 V 形缺口"""
    c = (x0 + x1) / 2; parts = [(x0, x1, 0, 0)] if not notch else [(x0, c, 0, 1), (c, x1, 1, 0)]
    for a, b, l, r in parts:
        P = [(a + .08 * l, 0), (a + .08 * l, -.18), (a + .50 * l, -.58), (b - .50 * r, -.58), (b - .08 * r, -.18), (b - .08 * r, 0)] if l or r else [(a, 0), (a, -.58), (b, -.58), (b, 0)]
        M.stack('tile_white', [(P, z - .56), (P, z - .06)]); Q() == 0 and M.stack('concrete', [(off(P, .025), z - .06), (off(P, .025), z - .01)])
def hospital_white(M):
    """每層一道橫向分割縫；西北、東南長面是八扇一組的橫窗，端面中央三組窗；一樓整排高窗"""
    q = Q(); M.stack('tile_white', [(off(WHITE, -.5), -5), (off(WHITE, -.5), WH)], False); M.stack('concrete', [(off(WHITE, .06), -5), (off(WHITE, .06), .25)], False)
    for i, k in enumerate(WHITE_E):
        L = M.edge(WHITE[i], WHITE[(i + 1) % len(WHITE)])
        if k in ('north', 'south'): n = 9; a = 1.0; s = 2.9; g = (L - 2 * a - s - .9) / n; small = [(L - a - s, L - a)] if k == 'north' else [(a, a + s)]; o = 0 if k == 'north' else s + .9; G = sorted([(a + o + j * g, a + o + (j + 1) * g - 1.1, 8, 1) for j in range(n)] + [(*w, 3, 0) for w in small])
        elif k in ('end_w', 'end_e'): t = L / 37; G = [(9.2 * t, 12.0 * t, 3, 0), (12.9 * t, 24.2 * t, 8, 1), (25.0 * t, 28.0 * t, 3, 0)]
        elif k == 'slot': G = [(.25, L - .25, 2, 0)]
        else: G = []
        for f in range(WN):
            z, z1 = WZ[f], WZ[f + 1]; za, zb = (z + .95, z + 2.75) if f == 0 else (z1 - 1.35, z1 - .15); H = [g[:2] for g in G]
            if f == 0 and k in ('north', 'south'): H = [(1.0 + j * 7.0, 7.6 + j * 7.0) for j in range(int((L - 2) // 7))]
            wall(M, 'tile_white', L, z + (0 if f else -5), z1, za, zb, H); wide = f in (2, 6)                                        # 三樓、七樓是寬幅大玻璃
            for (a, b), n in zip(H, [g[2] for g in G] if f or k[0] != 'n' and k[0] != 's' else [6] * len(H)): window(M, a, b, za, zb, .16 if q < 2 else -.02, max(1, n // 2) if wide and f else n, .50)
            if f:
                M.box('tile_white', -.10, L + .10, -.13, 0, z - .02, z + .20, 'b'); M.box('slab_dark', 0, L, -.02, 0, z - .11, z - .02, 'tblr')                          # 分割縫：上層外皮略突出，下緣有陰影
                for a, b, n, c in G: sill(M, a - .16, b + .16, za, c) if k != 'slot' else M.box('tile_white', a, b, -.3, 0, za - .4, za)
        wall(M, 'tile_white', L, WZ[-1], WH, 0, 0, []); M.box('tile_white', -.10, L + .10, -.13, 0, WZ[-1] - .02, WZ[-1] + .20, 'b'); M.box('slab_dark', 0, L, -.02, 0, WZ[-1] - .11, WZ[-1] - .02, 'tblr')
        if q == 0 and k in ('north', 'south'):                                   # 雨水管
            for j in range(1, 9, 3): x = 1.0 + (s + .9 if k == 'south' else 0) + j * g - .55; M.tube('ac_white', [(x, -.12, .3), (x, -.12, WH)], .07, 8)
        if k == 'end_w' and q < 2:                                              # 側門：深色玻璃門、小雨庇、紅色消防箱
            M.box('steel_dark', 27.6, 31.4, -.12, .02, 0, 2.7); M.box('cg_glass', 27.75, 31.25, -.15, -.1, .105, 2.545); [M.box('steel', x, x + .07, -.18, -.12, .1, 2.55) for x in (28.6, 29.46, 30.33)]; M.box('white_clean', 26.8, 32.2, -2.0, 0, 2.90, 3.20); M.box('red', 17.2, 18.6, -.35, -.02, .5, 2.2)
    M.X = Matrix(); P = WHITE; M.stack('tile_white', [(P, WH), (P, WH + 1.35)], False); M.stack('concrete', [(off(P, .10), WH + 1.35), (off(P, .10), WH + 1.5), (off(P, -.35), WH + 1.5)], False); M.stack('tile_white', [(off(P, -.35), WH + 1.5), (off(P, -.35), WH)], False); M.face('concrete_dark', [(*p, WH) for p in off(P, -.3)])
    if q < 2: K = [(*p, WH + 1.5) for p in off(P, -.15)]; rail(M, 'steel', K + K[:1], .75, 3.0, 2, .03)
    X = Matrix(((WU.x, -WV.x, 0, W0.x), (WU.y, -WV.y, 0, W0.y), (0, 0, 1, 0), (0, 0, 0, 1))); M.X = X; B = lambda u0, u1, v0, v1, z0, z1, m='tile_white': M.box(m, u0, u1, -v1, -v0, z0, z1)      # 屋頂：u 沿長軸、v 朝東南
    B(37, 64, 19, 40, WH, WH + 8.2); B(36.6, 64.4, 18.6, 40.4, WH + 8.2, WH + 8.6, 'concrete'); B(4, 18, 32, 45, WH, WH + 3.4); B(3.7, 18.3, 31.7, 45.3, WH + 3.4, WH + 3.7, 'concrete'); B(70.5, 71.3, 1.5, 17, WH, WH + 2.4, 'concrete'); B(20, 21.4, 38, 39.4, WH, WH + 3.2, 'garage_col')
    HP = WH + 3.0; B(82, 97, 14, 29, HP - .35, HP, 'concrete'); [B(u, u + .5, v, v + .5, WH, HP - .35, 'concrete') for u in (82.4, 89.25, 96) for v in (14.4, 21.2, 28)]              # 停機坪，架高 3 m；機房與停機坪高度依 DSM，位置依空拍圖
    if q < 2: B(82.6, 96.4, 14.6, 28.4, HP, HP + .015, 'paint_white'); [B(*b, HP + .015, HP + .03, 'paint_red') for b in ((87, 88, 18.5, 24.5), (91, 92, 18.5, 24.5), (88, 91, 21, 22))]
    for u, v, r in ((7, 6, 1.9), (6, 13, 1.9), (6, 20, 1.9), (7.5, 36, 1.7), (13, 36, 1.7)): tank(M, u, -v, WH + (3.7 if v > 30 else 0), r, 3.2)
    M.X = Matrix(); L = M.edge(WHITE[-1], WHITE[0])
    for i, ch in enumerate('長庚醫院'): text(M, 'letter_plum', ch, 3.1, M_face(17 + i * 15.5, -.36, WH - .08), .16 if q == 0 else .1)
def hospital_east(M):
    """兒童大樓東側階梯狀的院區大樓，只供遠望"""
    for x0, x1, y0, y1, h in ((-178, -140, -146, -106, 34), (-232, -186, -152, -131, 27)):
        B = rect(x0, x1, y0, y1); M.lift = Tn.level(x0, x1, y0, y1); M.stack('white_clean', [(B, -6), (B, h)]); M.stack('white_clean', [(off(B, .2), h), (off(B, .2), h + 1)]); M.box('white_clean', x0 + 6, x0 + 18, y0 + 6, y0 + 16, h, h + 5)
        for e in range(4):
            L = M.edge(B[e], B[(e + 1) % 4]); n = int(L // 7)
            for f in range(int(h // 3.9)):
                z = f * 3.9; M.box('ward_grey', 0, L, -.03, 0, z + 3.5, z + 3.6, 'b')
                for i in range(n): x = (i + .5) * L / n; pane(M, x - 2.8, x + 2.8, z + 1.5, z + 2.6); [M.box('white_clean', x + j * .7 - .05, x + j * .7 + .05, -.09, 0, z + 1.5, z + 2.6, 'tdb') for j in range(-4, 5)]; M.box('white_clean', x - 3, x + 3, -.5, 0, z + .95, z + 1.4, 'b')
        M.X = Matrix()
    M.lift = 0

# ============ 復健大樓（護理站病房） ============
PF, PH, RF, RN = 4.65, 14.75, 3.85, 9; RH = PH + RF * RN; DEP = 1.15              # 裙樓三層（層高 PF）、病房九層；比例由「復健大樓-舊照」的窗列做透視擬合；DEP 是凹陽台深度
SEQ = {'se_w': 'e1.2 r3.2 p3.2 r3.4 p3.2 r3.4 p1.9 g4.0 p2.2 r3.4 p3.3 r3.4 p3.3 r3.4 p2.2 j.4 P2.6 b11 P4.4 b7.6 P1.5', 'angle': 'P1.2 s3.2 P2.7 s3 P2.4 s3 P2.4 s3 P1.6', 'se_e': 'p1.6 r3.4 p3 r3.4 p1.8 g3.6 p2.2 r3.4 p3 r3.4 p3 r3.2 e1.2',
       'end_ne': 'e7 G7.6 e7.4', 'nw_e': 'e1.2 r3.4 p3 r3.4 p3 r3.4 p3 r3.4 p1.8 g3.8 p2 r3.4 p3 r3.4 p3 r3.4 p3 r3.4 P2', 'nw_mid': 'P2 b8 P3.4 s3.2 P2.4 s3.2 P2', 'nw_w': 'P2 r3.4 p3 r3.4 p3 r3.4 p1.8 g3.8 p2 r3.4 p3 r3.4 p3 r3.4 p3 r3.4 e1.2', 'end_sw': 'e8 w5 e9'}
def hospital_ward(M):
    q = Q(); core = off(WARD, -DEP); M.stack('cg_brown', [(core, PH - .2), (core, RH)], False); PP = off(WARD, .9); wins = lambda *a, **k: window(M, *a, **k)
    for i, k in enumerate(WARD_E):
        a, b = WARD[i], WARD[(i + 1) % len(WARD)]; L = M.edge(a, b); seq = [(t[0], float(t[1:])) for t in SEQ[k].split()]; sc = L / sum(w for _, w in seq); x = 0
        for j, (t, w) in enumerate(seq):
            w *= sc; u, v = x, x + w; x = v; prev, nxt = seq[j - 1][0] if j else '', seq[j + 1][0] if j + 1 < len(seq) else ''; skip = 'td' + ('l' if not j else '') + ('r' if not nxt else '')
            if t in 'pP':
                M.box('cg_beige', u, v, 0, DEP + .05, PH, RH, skip + 'b')
                if t == 'p':                                                    # 柱帶兩側的轉角窗，與凹陽台的窗相鄰
                    for f in range(RN):
                        z = PH + f * RF + 2.05; ww = min(1.2, w * .42)
                        if prev == 'r': wins(u + .04, u + ww, z, z + 1.28, -.02, 2, .25)
                        if nxt == 'r': wins(v - ww, v - .04, z, z + 1.28, -.02, 2, .25)
            elif t in 'rbs':
                for f in range(RN):
                    z = PH + f * RF; y = .20 if t == 'r' else .12; M.box('cg_brown', u, v, y, DEP, z, z + 1.90, 'dblr'); M.box('cg_beige', u, v, y - .04, y + .14, z + 1.90, z + 1.98, 'lr')
                    M.box('ward_grey', u, v, y - (.16 if t != 'r' else .02), DEP, z + RF - .16, z + RF, 'blr')                                                # 樓板外緣，陽台內因此有深影
                    if t == 'r':
                        ww = min(1.15, w * .36); wins(u + .05, u + ww, z + 2.05, z + 3.36, DEP - .06, 2, .6); wins(v - ww, v - .05, z + 2.05, z + 3.36, DEP - .06, 2, .6)
                    elif t == 's': wins(u + w * .30, u + w * .72, z + 2.08, z + 3.40, DEP - .06, 2, .45)
                    else:
                        g = max(2, round(w / 3.4)); c = w / g
                        for n in range(g): wins(u + c * n + .35, u + c * (n + 1) - .22, z + 2.08, z + 3.42, DEP - .28, 3, .35)
                        q < 2 and M.box('cg_brown', u, u + .3, DEP - .5, DEP, z + 1.90, z + RF - .16, 'tdb')
            elif t in 'gG':                                                     # 通高玻璃帷幕；G 是北端有米黃橫樑的一種
                o = -.45 if t == 'g' else -.10; top = RH + (2.0 if t == 'g' else 1.4); bot = 1.0 if t == 'g' else PH + .25; t == 'G' and [M.box('wash_grey', u, v, -.30, DEP, -4, PH - .05, 'dlr'), M.box('concrete', u - .3, v + .3, -.75, -.2, PH - .45, PH - .05), M.box('concrete', u + .6, v - .6, -2.2, -.3, 3.3, 3.55), M.box('cg_glass', u + 1.41, v - 1.41, -.36, -.28, 0, 2.99, 'd'), [M.box('alu', x, x + .09, -.42, -.34, 0, 3.0, 'd') for x in (u + 1.4 + c * (w - 2.89) / 4 for c in range(5))], [window(M, u + .9 + c * 2.0, u + 2.3 + c * 2.0, z_ + 1.35, z_ + 3.7, -.32, 2, .35, tr=.28) for z_ in (PF, 2 * PF) for c in range(3)]]; M.box('cg_beige' if t == 'g' else 'wash_grey', u, v, o + .06, DEP, bot - 1, top, 'd'); M.face('cg_glass', [(u + .08, o, bot), (v - .08, o, bot), (v - .08, o, top - .1), (u + .08, o, top - .1)]); n = (4 if t == 'g' else 8) if q < 2 else 2
                for c in range(n + 1): s = mix(u, v - .10, c / n); M.box('white' if t == 'G' or q == 2 else 'alu', s, s + .10, o - .10, o, bot, top, 'db')
                nf = int((top - bot) / RF); per = 2 if q == 0 and t == 'g' else 1
                for f in range(nf * per + 1):
                    z = bot + f * RF / per
                    if z > top - .3: break
                    if t == 'G': M.box('cg_beam', u - .25, v + .25, o - .42, o, z - .30, z + .34); q == 0 and M.box('alu', u, v, o - .07, o, z + 2.95, z + 3.01, 'blr')
                    else: M.box('alu', u, v, o - .07, o, z, z + .08, 'blr')
                M.box('alu' if t == 'g' else 'wash_grey', u - .1, v + .1, o - .16, DEP, top, top + .16)
            elif t == 'w':                                                      # 西南端：白板與玻璃交錯的直窗
                M.box('ward_grey', u, v, .25, DEP, 0, RH + .3, 'd'); n = (4, 4, 2)[q]
                for f in range(int(RH / 1.7)):
                    for c in range(n): a_, b_ = mix(u, v, c / n) + .05, mix(u, v, (c + 1) / n) - .05; z = f * 1.7; M.face('white_clean' if (f * 3 + c * 5) % 7 in (0, 3) else 'cg_glass', [(a_, .20, z + .06), (b_, .20, z + .06), (b_, .20, z + 1.62), (a_, .20, z + 1.62)])
                    q < 2 and M.box('alu', u, v, .12, .22, f * 1.7 - .05, f * 1.7 + .05, 'b')
                q < 2 and [M.box('alu', s, s + .1, .10, .22, 0, RH, 'tdb') for s in (mix(u, v - .1, c / n) for c in range(n + 1))]
            elif t == 'e':
                M.box('wash_grey', u, v, -.30, DEP + .05, -4, RH + 1.1, skip.replace('t', '').replace('l', '').replace('r', '') + 'b')
                if q == 0 and w > 4: [M.box('concrete_dark', u, v, -.312, -.29, z, z + .03, 'btdlr') for z in (4.2 + c * RF for c in range(12))]; M.box('concrete_dark', (u + v) / 2, (u + v) / 2 + .03, -.316, -.29, 0, RH + 1, 'btdlr')
            else: M.box('ward_grey', u, v, .30, DEP, PH, RH, 'td'); M.tube('alu', [((u + v) / 2, .12, PH - .5), ((u + v) / 2, .12, RH + .6)], .11, 8)                       # 伸縮縫與落水管
        if k.startswith('end'): continue
        # 裙樓：洗石子直肋、三排白框窗、上緣橫樑
        Lp = M.edge(PP[i], PP[(i + 1) % len(PP)]); n = max(2, round(Lp / 2.5)); c = Lp / n
        for f in range(3): z = f * PF; H = [(j * c + .42, (j + 1) * c - .42) for j in range(n)]; wall(M, 'wash_grey', Lp, z - (4 if f == 0 else 0), z + PF, z + 1.35, z + 3.85, H, .25); [window(M, s, e, z + 1.35, z + 3.85, .20 if q < 2 else -.02, 2, .35, tr=.28) for s, e in H]
        for j in range(n + 1): s = min(max(j * c - .17, 0), Lp - .34); M.box('wash_grey', s, s + .34, -.55, 0, -3, 3 * PF, 'tdb')
    M.X = Matrix(); M.stack('wash_grey', [(PP, 3 * PF), (PP, 3 * PF + .05), (off(PP, .75), 3 * PF + .05), (off(PP, .75), 3 * PF + .80), (off(PP, .55), 3 * PF + .95)]); W2 = off(WARD, .28); M.stack('ward_grey', [(WARD, RH), (W2, RH), (W2, RH + .42), (off(WARD, -.6), RH + .42), (off(WARD, -.6), RH + .1)])
    if q < 2: K = [(*p, RH + .42) for p in off(WARD, -.25)]; rail(M, 'steel', K + K[:1], 1.15, 2.8 if q == 0 else 5.6, 3 if q == 0 else 2, .03)
    d = V((V(WARD[0]) - V(WARD[1]))).normalized(); A = math.atan2(d.y, d.x)                 # 屋頂：中央機房、兩翼梯間、冷卻水塔、水箱
    for x, y, w, l, h, m in ((82, -101, 17, 13, 5.8, 'ward_grey'), (95, -92, 9, 8, 3.6, 'cg_beige'), (132, -66, 9, 7, 4.0, 'ward_grey'), (60, -124, 10, 6, 3.6, 'ward_grey'), (118, -74, 5, 5, 3.0, 'cg_beige')): M.X = St.at(x, y, RH + .1, A); M.box(m, -w / 2, w / 2, -l / 2, l / 2, 0, h); M.box('concrete', -w / 2 - .2, w / 2 + .2, -l / 2 - .2, l / 2 + .2, h, h + .25); q == 0 and [M.box('black', -w / 2 + 1 + s * 1.6, -w / 2 + 2 + s * 1.6, l / 2, l / 2 + .03, .8, 1.9, 'f') for s in range(int(w / 1.6) - 1)]
    M.X = Matrix(); [tank(M, x, y, RH + .1, 1.7, 3.0) for x, y in ((107, -78), (103.5, -80), (72, -118), (68.6, -119.6))]

# ============ 天橋 ============
def skybridge(M):
    """跨越院區道路：外露桁架、波浪側板、玻璃廊道、深色屋頂；停車場端是粗圓斜撐與彎管"""
    q = Q(); x0, x1, y0, y1, z0, z1 = -20.6, 20.9, -104.0, -100.0, FL[2] - .4, FL[2] + 3.5; n = 8; XN = [mix(x0 + .9, x1 - .9, i / n) for i in range(n + 1)]
    M.box('concrete', x0, x1, y0 + .35, y1 - .35, z0 - .30, z0); M.box('cg_canopy', x0, x1, y0 + .1, y1 - .1, z1, z1 + .12); M.stack('cg_canopy', [(rect(x0, x1, y0 - .55, y1 + .55), z1 + .12), (rect(x0, x1, y0 - .65, y1 + .65), z1 + .30), (rect(x0, x1, y0 - .65, y1 + .65), z1 + .95), (rect(x0, x1, y0 - .3, y1 + .3), z1 + 1.05)])
    for s, y in ((-1, y0), (1, y1)):
        yi = y - s * .42; out = lambda d: y + s * d; Y = lambda a, b: sorted((out(a), out(b)))
        M.box('cg_truss', x0, x1, *Y(-.05, .22), z0 - .12, z0 + .22); M.box('cg_truss', x0, x1, *Y(-.05, .22), z1 - .22, z1 + .12); M.box('concrete_dark', x0, x1, *Y(-.30, .0), z0 - .95, z0 - .12)
        if q == 0:
            for i in range(int((x1 - x0) / .55)): x = x0 + .1 + i * .55; M.box('concrete', x, x + .28, *Y(-.02, .07), z0 - .93, z0 - .14)                   # 側板的直向波浪
        for a, b, m in ((z0 + .22, z0 + 1.15, 'cg_rail'), (z0 + 1.15, z1 - .55, 'cg_glass'), (z1 - .55, z1 - .1, 'white_clean')): c = [(x0, yi, a), (x1, yi, a), (x1, yi, b), (x0, yi, b)]; M.face(m, c if s < 0 else c[::-1])
        if q < 2:
            for i in range(int((x1 - x0) / 1.2) + 1): x = x0 + i * 1.2; M.box('steel_dark', x, x + .06, *sorted((yi, yi + s * .06)), z0 + .2, z1 - .1, 'td')
            for z in (z0 + 1.15, z1 - .55): M.box('steel_dark', x0, x1, *sorted((yi, yi + s * .07)), z - .03, z + .03)
        for i, x in enumerate(XN):
            M.box('cg_truss', x - .26, x + .26, *Y(-.02, .46), z0 - .55, z1 + .20); q == 0 and M.box('cg_truss', x - .34, x + .34, *Y(-.02, .52), z0 - .62, z0 - .40)
            if i < n:
                a, b = (z0 + .1, z1 - .1) if i % 2 else (z1 - .1, z0 + .1); M.tube('cg_truss', [(x, out(.24), a), (XN[i + 1], out(.24), b)], .17, 10)
                if q == 0:                                                      # 節點板與銷
                    for u, w in ((x, a), (XN[i + 1], b)): M.tube('cg_steel', [(u, out(.44), w), (u, out(.54), w)], .16, 12)
    if q < 2:
        M.box('concrete_dark', x0, x1, y0 + .4, y1 - .4, z0, z0 + .03); [M.box('lamp', x0 + 2 + i * 3.6, x0 + 3.4 + i * 3.6, -102.1, -101.9, z1 - .16, z1 - .1) for i in range(11)]
    for y in (y0 - .1, y1 + .1): M.tube('cg_duct', [(16.8, y, -1), (13.6, y, z1 + 1.0)], .42, 14); M.tube('cg_duct', [(13.7, y, z1 + .5), (19.5, y, z1 + .7)], .20, 10)          # 停車場端的粗圓斜撐
    for x, y in ((17.6, y0 + .7), (17.6, y1 - .7), (-17.6, y0 + .7), (-17.6, y1 - .7)): M.tube('concrete', [(x, y, -2.5), (x, y, z0 - .3)], .46, 14)
    k = (10, 5, 2)[q]
    for y, h in ((y0 + 1.3, 5.6), (y0 + 2.5, 4.9)):                              # 進出機房的大彎管
        B = [(20.4, y, h)] + [(18.4 - 1.1 * sin(t), y, h - 1.1 + 1.1 * cos(t)) for t in (pi / 2 * i / k for i in range(k + 1))] + [(17.3, y, -1)]; M.tube('cg_duct', B, .40, 14)
        if q == 0: [M.tube('cg_duct', [(17.3, y, z), (17.3, y, z + .12)], .46, 16) for z in (.6, 2.2, 3.6)]
    M.box('concrete_dark', -19, -16.2, y0, y1, -2.5, .3); M.box('white_clean', x0 - .2, x0 + .5, y0 - .8, y1 + .8, z0 - 1.0, z1 + 1.3)

# ============ 排水溝 ============
GARDEN = Tn.GARDEN
def drain(M):
    """岔路北側的排水溝。由南往北：洗石子柱護欄、溝壁、溝底細流、舊混凝土牆與平台、高的洗石子擋牆（頂上矮欄杆）；東端是箱涵口。
    見「長庚醫院(排水溝-兒童大樓-舊照)」「復健大樓-舊照」。溝深被護欄擋住看不到，為推估；高度 0 = 岔路路面"""
    q = Q(); near, far = M.lift, 0; bed = -Tn.DRAIN_D; a, b = DR0, DR1; rnd = random.Random(5)
    rail_fence(M, (17.2, DRY), (b, DRY)); M.X = Matrix(); M.cut = 'x'
    M.box('wash_grey', a, b, DRY + .02, DRY + .12, -.02, .5, 'tdlrf'); M.box('concrete_dark', a, b, DRY - .24, DRY + .1, bed - .3, .0, 'dblr')                       # 靠路側溝壁
    M.box('concrete_dark', a, b, -41.62, DRY - .1, bed - .4, bed + .06, 'dfblr'); M.box('water', a, b, -40.3, -38.7, bed + .06, bed + .085, 'dfblr')
    M.face('concrete_dark', [(a, -41.28, bed), (a, -41.46, -.10), (b, -41.46, -.10), (b, -41.28, bed)]); M.box('concrete', a, b, -42.95, -41.46, -.35, -.08, 'dflr')                 # 舊混凝土牆與上面的平台
    M.box('concrete', a, b, -41.50, -41.30, -.30, -.04, 'lr')
    if q < 2:
        x = a + 1
        while x < b - 2:                                                        # 修補過的淺色牆段、外露鋼筋
            w = rnd.uniform(.5, 1.5)
            if rnd.random() < .42: M.face('concrete', [(x, -41.24, bed + .3), (x, -41.41, -.30), (x + w, -41.41, -.30), (x + w, -41.24, bed + .3)])
            elif q == 0: M.tube('steel_dark', [(x, -41.42, -.05), (x + .02, -41.43, .14)], .010, 5)
            x += w + rnd.uniform(.05, .6)
    for x in range(int(a) + 8, int(b), 26):                                     # 集水井與出水口、牆上洩水管
        M.box('concrete_dark', x, x + .95, -42.6, -41.55, -.1, .62); M.box('black', x + .30, x + .62, -41.548, -41.54, .10, .44, 'b')
        if q < 2: M.tube('ac_white', [(x + 7, -42.0, -.02), (x + 13, -42.0, -.02), (x + 13.2, -41.9, -.02), (x + 13.3, -41.38, -.02), (x + 13.3, -41.30, -.5)], .035, 7); M.tube('black', [(x + 17, -42.85, .28), (x + 17, -42.88, .28)], .10, 12)
    M.lift, M.cut = 0, None; top = GARDEN + .34; T = max(Tn.H(x, -36.9) for x in range(24, 160, 4)); low = -3.2
    n = round((b - a) / 2.4); w = (b - a) / n
    for i in range(n):
        x = a + i * w; M.box('wash_grey', x, x + w, -43.12, -42.86, low, top, 'dlr')
        if q == 0: M.box('concrete', x - .012, x + .012, -42.862, -42.85, low + 1, top, 'dfb')                                                              # 伸縮縫
    for i in range(round((b - a) / 3.6) + 1):
        x = min(a + .2 + i * 3.6, b - .2); M.box('rail_teal', x - .07, x + .07, -43.05, -42.93, top, top + .30); q == 0 and M.box('rail_teal', x - .10, x + .10, -43.08, -42.90, top + .12, top + .26)
    for z in (.14, .28): M.tube('rail_teal', [(a, -42.99, top + z), (b, -42.99, top + z)], .024, 6)
    # 兩端：東端箱涵從院區道路下方出來，西端接二山圳的溝壁
    z0 = Tn.H(a + 2, -38.5) - .1
    for x, s in ((a, -1), (b, 1)):
        u, v = sorted((x, x + s * .34)); M.box('wash_grey', u, v, -43.12, DRY - .2, low, top if s < 0 else GARDEN + .2); e = x - s * .012; zb = Tn.H(x - s * 2, -39.5) + .1; c = [(e, -41.2, zb), (e, -38.1, zb), (e, -38.1, zb + 1.35), (e, -41.2, zb + 1.35)]; M.face('black', c[::-1] if s < 0 else c); [M.box('concrete', *sorted((x, x - s * .12)), y, y + .28, zb - .1, zb + 1.6) for y in (-41.48, -38.1)]; M.box('concrete', *sorted((x, x - s * .12)), -41.48, -37.82, zb + 1.35, zb + 1.63)
    z = Tn.BED + .7; M.box('concrete', 168, 168.35, -41.7, -37.9, z - .3, z + 1.9); M.face('black', [(168.362, -41.3, z), (168.362, -38.3, z), (168.362, -38.3, z + 1.5), (168.362, -41.3, z + 1.5)]); M.box('concrete', 168, 169.6, -41.7, -37.9, Tn.BED - .2, z - .05)
    M.lift = near

# ============ 擺放 ============
def build():
    lods('Garage', garage, 'Surroundings', 0, lift=Tn.LEVEL['garage']); lods('Hospital_White', hospital_white, 'Surroundings', 0, lift=Tn.LEVEL['white']); lods('Hospital_Ward', hospital_ward, 'Surroundings', 0, lift=Tn.LEVEL['ward']); lods('Skybridge', skybridge, 'Surroundings', 0, lift=Tn.zN(-101)); landmark('Hospital_East', hospital_east)
    lods('Drain', drain, 'Surroundings', 0, lift=lambda x, y: Tn.H(x, -36.9))
    solid(GX0 - .8, GX1, GY0, GY1 + 1); solid(17.0, 20.3, -37.8, -37.2); solid(20.3, DR1 + .4, -43.2, -37.2)
    for i in range(10): c = [_w(i * 10, 0), _w(i * 10 + 10, 0), _w(i * 10 + 10, 46), _w(i * 10, 46)]; solid(min(p[0] for p in c) + 4, max(p[0] for p in c) - 4, min(p[1] for p in c) + 3, max(p[1] for p in c) - 3)
def place(tree):
    """排水溝後方與停車場周邊的綠地"""
    for i in range(6): tree(f'Rain_{i % 2}', 24 + i * 6.6, -45.2, R(.32, .40), 0); put('TreeBrace', 24 + i * 6.6, -45.2, 0, R(0, 6))
    for x in (20.6, 34, 47.6, 61): put('GardenLamp', x, -44.2, 0, 0)
    for i in range(16): tree(f'Terminalia_{i % 3}', 70 + i * 5.2 + R(-.6, .6), -46.0 + R(-.8, .6), R(.42, .58), 0); i % 2 or put('TreeBrace', 70 + i * 5.2, -46.0, 0, R(0, 6))
    for i in range(46): put(f'Shrub_{i % 3}', R(20.6, 66), R(-44.6, -43.7), 0, R(0, 6.28), R(.45, .8))

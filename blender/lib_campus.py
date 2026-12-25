"""校園內部：學生活動中心（外觀、門廊、可走進去的室內）、球場、田徑場與周邊設施。座標同 2_build_scene.py。
活動中心以室內地坪為 z=0（世界高度 FL）；平面由「空拍圖(門口處放大)」換算，高度依「花壇後方望向學生活動中心」以人身高估算。
照片對照：文山學生活動中心.jpg（門廊與北側）、文山學生活動中心(內部).jpg（室內）、花壇後方望向學生活動中心.jpg（西南角、球場）、
公園路(往東-中段-學校後門).jpg（東北角）、田徑場全景.jpg（跑道、球場）、操場空拍1.jpg、操場空拍2.jpg、操場空拍3.jpg（球場配色、西側校舍；3 是教學大樓東南面）、空拍圖.jpg（平面尺寸）"""
from lib_mesh import *; from lib_vehicles import tyre, lathe; import lib_street as St
UVS = json.load(open(TEX + 'campus_signs.json', encoding='utf8')); St.UVS.update(UVS); Q = lambda: S.Q; box_ = rect
FL = 5.35                                                                       # 室內地坪的世界高度，比門廊前的車道高 0.5～1.1 m（車道往北下坡）
FLATS = (('maroon', (.150, .055, .058), .55, 0), ('gym_roof', (.56, .66, .47), .55, .1), ('gym_fascia', (.34, .45, .38), .55, .15), ('gym_grey', (.36, .37, .36), .85, 0), ('shutter', (.34, .38, .36), .5, .3), ('hall_wall', (.76, .73, .68), .85, 0), ('hall_ceil', (.085, .082, .085), .7, .1), ('hall_beam', (.33, .285, .235), .8, 0), ('hall_duct', (.36, .34, .27), .6, .2),
         ('fascia_green', (.030, .125, .060), .6, 0), ('stage_red', (.30, .010, .028), .9, 0), ('stage_front', (.10, .075, .10), .8, 0), ('screen', (.70, .66, .64), .9, 0), ('drape_green', (.065, .21, .035), .9, 0), ('mat_navy', (.016, .019, .034), .75, 0), ('mat_blue', (.030, .085, .24), .7, 0), ('mat_dark', (.050, .052, .056), .8, 0),
         ('frp', (.60, .62, .62), .5, 0), ('post_yellow', (.72, .50, .035), .4, 0), ('hoop_blue', (.020, .115, .33), .45, 0), ('hoop_green', (.010, .125, .040), .5, 0), ('chair_red', (.50, .030, .055), .45, 0), ('door_yellow', (.56, .40, .13), .6, 0), ('tarp_green', (.030, .30, .075), .85, 0), ('hall_line', (.60, .64, .60), .5, 0), ('gym_teal', (.27, .44, .45), .5, .2), ('gym_fblue', (.44, .53, .56), .5, .2), ('metal_cream', (.58, .53, .40), .55, .1), ('peach', (.52, .31, .22), .8, 0), ('bougain', (.55, .035, .22), .75, 0), ('leafgreen', (.055, .12, .022), .75, 0), ('pane_blue', (.055, .115, .17), .12, 0), ('acrylic', (.42, .50, .52), .15, 0), ('louvre_grn', (.105, .155, .150), .5, .3), ('canopy_red', (.42, .035, .045), .6, 0), ('table_blue', (.028, .10, .15), .5, 0))
def materials():
    """在 make_flat() 之前呼叫"""
    mat('sign_c', 'sign_c.jpg', rough=.6); mat('roof_clay', 'roof_clay.jpg', scale=1); mat('tile_white', 'tile_white.jpg', scale=.5)
    [mat(n, n + '.jpg', scale=.5) for n in ('tile_gym', 'brick_gym', 'tile_ochre')]; mat('wall_cream', 'wall_cream.jpg', scale=.3); mat('roof_slate', 'roof_slate.jpg', scale=1); mat('wall_white', 'wall_white.jpg', scale=.3); mat('wall_grey', 'wall_grey.jpg', scale=.4); mat('grass_field', 'grass_field.jpg', scale=.40)
    for n in ('net', 'decals_field'): mat(n, n + '.png', rough=.8, cutout=True)
    mat('hall_floor', color=(.052, .150, .115), rough=.24, emit=1); mat('win_in', color=(.8, .85, .9), rough=.4, emit=1); mat('porch_lamp', color=(.7, .68, .62), rough=.4, emit=1); mat('hall_lamp', color=(.9, .9, .85), rough=.4, emit=1)      # 四種在網頁端 materials.js 另外寫著色
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 工具 ============
def corr(M, m, P, step, r=.022):
    """浪板或金屬屋面的立稜：P=[下左, 下右, 上右, 上左]，稜線由下到上"""
    M.face(m, P)
    if Q(): return
    a, b, c, d = map(V, P); n = (b - a).cross(d - a).normalized(); k = max(1, round((b - a).length / step)); e = (b - a).normalized() * r
    for i in range(k + 1):
        t = i / k; p, q = a.lerp(b, t), d.lerp(c, t); o = n * r * 1.5
        for u, v, w, x in ((p - e, p - e * .5 + o, q - e * .5 + o, q - e), (p - e * .5 + o, p + e * .5 + o, q + e * .5 + o, q - e * .5 + o), (p + e * .5 + o, p + e, q + e, q + e * .5 + o)): M.face(m, [u, v, w, x][::-1] if n.dot((v - u).cross(x - u)) < 0 else [u, v, w, x])
def window(M, x0, x1, z0, z1, nx=2, nz=2, d=.0, glass=None, sill='gym_grey', bars=False, t=.07):
    """白鋁窗：在 M.edge 座標內，外面是 -y；d 為牆面位置。bars：窗外白鐵欄杆（一樓）"""
    g = glass or ('win_lit' if R(0, 1) < .35 else 'win_dark'); q = Q(); M.face(g, [(x0, d - .012, z0), (x1, d - .012, z0), (x1, d - .012, z1), (x0, d - .012, z1)]); f = .05; w = (z1 - z0) * .34 if nz == 2 else 0
    for a, b in ((z0, z0 + f), (z1 - f, z1)): M.box('white', x0, x1, d - t, d, a, b, 'b')
    for i in range(nx + 1): x = mix(x0, x1 - f, i / nx); M.box('white', x, x + f, d - t * (1 if i in (0, nx) else .8), d, z0, z1, 'btd')
    if q == 2: return
    for j in range(1, nz): z = z1 - w if nz == 2 else mix(z0, z1, j / nz); M.box('white', x0, x1, d - t * .9, d, z - f / 2, z + f / 2, 'blr')
    if sill: M.box(sill, x0 - .08, x1 + .08, d - .14, d, z0 - .07, z0 - .002, 'b')
    if q == 0:
        if not glass and R(0, 1) < .6: k = R(.35, .95); M.face('curtain', [(x0 + f, d - .020, mix(z1, z0, k)), (x1 - f, d - .020, mix(z1, z0, k)), (x1 - f, d - .020, z1 - f), (x0 + f, d - .020, z1 - f)])
        if bars:
            for i in range(1, max(2, int((x1 - x0) / .14))): x = mix(x0, x1, i / max(2, int((x1 - x0) / .14))); M.box('white', x - .008, x + .008, d - .17, d - .154, z0, z1, 'td')
            for z in (z0 + .05, (z0 + z1) / 2, z1 - .05): M.box('white', x0, x1, d - .175, d - .15, z - .012, z + .012)
def ribbon(M, x0, x1, z0, z1, xs, w, m='brick_gym', nx=2, d=0):
    """窗帶：窗與窗之間貼紅磚，上下各一道灰色收邊（西、南、北立面的三樓窗）"""
    for a, b in ((z0 - .16, z0), (z1, z1 + .16)): M.box('gym_grey', x0, x1, d - .045, d, a, b, 'b')
    e = [x0] + [v for x in xs for v in (x - w / 2, x + w / 2)] + [x1]
    for a, b in zip(e[::2], e[1::2]):
        if b - a > .02: M.box(m, a, b, d - .035, d, z0, z1, 'btd')
    for x in xs: window(M, x - w / 2, x + w / 2, z0, z1, nx, 2, d, sill=None)
def pipe(M, x, z0, z1, d=0, m='gym_grey', r=.055):
    if Q() == 2: return
    M.tube(m, [(x, d - .09, z0), (x, d - .09, z1)], r, 9)
    if Q() == 0:
        for k in range(int((z1 - z0) / 1.8) + 1): z = z0 + .25 + k * 1.8; M.tube(m, [(x, d - .09, z), (x, d - .09, z + .07)], r + .014, 9); M.box('steel', x - .09, x + .09, d - .04, d, z + .01, z + .05, 'b')
def handrail(M, P, h=.95, m='steel', posts=1.2, mid=True, r=.022):
    """欄杆：P 為底部折線"""
    P = [V(p) for p in P]; up = V((0, 0, h)); M.tube(m, [p + up for p in P], r, 9)
    if mid and Q() < 2: M.tube(m, [p + up * .55 for p in P], r * .75, 7)
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / posts))
        for i in range(n + 1): p = a.lerp(b, i / n); M.tube(m, [p, p + up], r * .85, 7, cap=False)
def both(M, m, f, smooth=False, d=.004):
    """雙面：背面往法線反方向錯開"""
    p = [V(v) for v in f]; n = (p[1] - p[0]).cross(p[-1] - p[0]); n = n.normalized() * d if n.length > 1e-9 else V((0, 0, d)); M.face(m, f, smooth=smooth); M.face(m, [tuple(v - n) for v in p][::-1], smooth=smooth)
def drape(M, m, a, b, z0, z1, fold=.16, amp=.05, side=1, pinch=None):
    """布幕：平面上 a->b，帶皺摺；pinch=(z, 比例) 時在該高度收束（綁起來的側幕）"""
    a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; q = Q(); n = max(2, round(L / fold) * (6, 2, 1)[q]); e = (b - a).normalized(); o = V((-e.y, e.x, 0)) * side; rows = ([0, .12, .3, .5, .7, .88, 1] if q == 0 else [0, .5, 1]) if pinch or q == 0 else [0, 1]; G = []
    for v in rows:
        z = mix(z0, z1, v); w = 1
        if pinch: pz, pk = pinch; w = 1 - (1 - pk) * math.exp(-((z - pz) / (.9 if z > pz else 1.6)) ** 2)
        G.append([tuple(a + e * (i / n * L * w) + o * (amp * sin(i * 2 * pi / 6 if q == 0 else i * pi) * mix(1.15, .8, v) + .012 * sin(i * 1.7 + v * 5)) + V((0, 0, z))) for i in range(n + 1)])
    for A, B in zip(G, G[1:]):
        for i in range(n): both(M, m, [A[i], A[i + 1], B[i + 1], B[i]], True)
def net(M, a, b, c, d, cell=.045):
    """球網：四角 a(下左) b(下右) c(上右) d(上左)，貼圖每格 cell 公尺"""
    a, b, c, d = map(V, (a, b, c, d)); u, v = (b - a).length / (cell * 4), (d - a).length / (cell * 4); M.face('net', [a, b, c, d], [(0, 0), (u, 0), (u, v), (0, v)])
def lathe_up(M, m, prof, n, x=0, y=0, z=0):
    """直立旋轉體：prof=[(半徑, 高度)]"""
    X = M.X; M.X = X @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(pi / 2, 4, 'X'); lathe(M, m, prof, n); M.X = X

# ============ 活動中心外觀 ============
X0, X1, XF, Y0, Y1 = -68., -24., -18., 27., 58.; EAVE = 11.2; TOP = 14.0; TW = 15.3               # 大跨距屋身 X0..X1，前棟 X1..XF；簷高、屋頂高、角塔高
PY0, PY1, PX = 38.0, 47.4, -12.5; DOOR = (40.9, 44.1, 2.45)                      # 門廊的南北界、柱列前緣；大門 y0, y1, 高
def shell(M):
    """牆體：門廊下的一樓內縮，其餘直接到底"""
    B = -4; T = 'tile_gym'
    def wall(a, b, z0, z1, m=T): M.face(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
    wall((X0, Y0), (XF, Y0), B, EAVE); wall((XF, Y1), (X0, Y1), B, EAVE); wall((X0, Y1), (X0, Y0), B, EAVE); wall((XF, Y0), (XF, PY0), B, EAVE); wall((XF, PY1), (XF, Y1), B, EAVE); wall((XF, PY0), (XF, PY1), 2.75, EAVE)
    x = XF - 1.3; d0, d1, dz = DOOR; wall((x, PY0), (x, d0), 0, 2.75); wall((x, d1), (x, PY1), 0, 2.75); wall((x, d0), (x, d1), dz, 2.75); wall((XF, PY0), (x, PY0), 0, 2.75); wall((x, PY1), (XF, PY1), 0, 2.75); M.face('wall_white', [(XF, PY0, 2.75), (x, PY0, 2.75), (x, PY1, 2.75), (XF, PY1, 2.75)])
def rib_w(n, a, b): return [mix(a, b, (i + .5) / n) for i in range(n)]
def roof(M):
    """簷口浪板、斜屋面、女兒牆與太陽能板（見「學校後門」與空拍圖）"""
    F = rect(X0, XF, Y0, Y1); G = off(F, .55); I = rect(X0 + 3.6, X1 - .5, Y0 + 3.6, Y1 - 3.6)
    tx, t0, t1 = XF - 7.6, Y0 + 4.0, Y1 - 4.0; H_ = off(F, .22); cl = [((X0 - .55, None), (tx, None)), ((None, t0), (None, t1)), ((tx, None), (X0 - .55, None)), None]                 # 簷口在角塔處中斷
    for i in range(4):
        j = (i + 1) % 4; ends = [[list(F[i]), list(F[j])], [list(G[i]), list(G[j])], [list(H_[i]), list(H_[j])]]
        for E in ends:
            for k in (0, 1):
                if cl[i]:
                    for t in (0, 1):
                        if cl[i][k][t] is not None and not (k == (0 if i == 0 else 1) and i in (0, 2)): E[k][t] = cl[i][k][t]
        (a, b), (c, d), (e, f) = ends; M.face('gym_grey', [(*b, EAVE), (*a, EAVE), (*c, EAVE + .02), (*d, EAVE + .02)]); corr(M, 'gym_fascia', [(*c, EAVE + .02), (*d, EAVE + .02), (*f, EAVE + 1.0), (*e, EAVE + 1.0)], .30, .018); corr(M, 'gym_roof', [(*H_[i], EAVE + 1.0), (*H_[j], EAVE + 1.0), (*I[j], TOP), (*I[i], TOP)], .62)
    M.stack('gym_fascia', [(I, TOP), (off(I, .10), TOP + .04), (off(I, .10), TOP + .62), (off(I, -.12), TOP + .62), (off(I, -.12), TOP + .22)], False); x0, x1, y0, y1 = I[0][0] + .12, I[1][0] - .12, I[0][1] + .12, I[2][1] - .12; ym = (y0 + y1) / 2
    for a, b, za, zb in ((y0, ym, .24, .52), (ym, y1, .52, .24)): corr(M, 'gym_roof', [(x0, a, TOP + za), (x1, a, TOP + za), (x1, b, TOP + zb), (x0, b, TOP + zb)], .9)
    W, D = 9.2, 5.35                                                             # 4 x 4 組太陽能板，中間留維修走道
    for i in range(4):
        for j in range(4):
            a, b = x0 + .75 + i * 9.75, y0 + .35 + j * 5.72; s = .28 / (ym - y0); z = lambda y: TOP + .62 + (y - y0 if y < ym else y1 - y) * s; zc = (z(b), z(b + D)); M.face('solar', [(a, b, zc[0]), (a + W, b, zc[0]), (a + W, b + D, zc[1]), (a, b + D, zc[1])]); M.face('steel_dark', [(a, b, zc[0] - .03), (a, b + D, zc[1] - .03), (a + W, b + D, zc[1] - .03), (a + W, b, zc[0] - .03)])
            if Q() == 0:
                for k in range(10): x = a + W * k / 9; M.tube('alu', [(x, b, zc[0] + .012), (x, b + D, zc[1] + .012)], .018, 4, raw=True, cap=False)
                for k in range(4): y = b + D * k / 3; zz = mix(*zc, k / 3); M.tube('alu', [(a, y, zz + .012), (a + W, y, zz + .012)], .018, 4, raw=True, cap=False)
    if Q() < 2:                                                                  # 東北角屋脊的採光窗帶、排氣球
        for k in range(5): a = X0 + 3.9 + k * 1.9; M.face('win_dark', [(a, I[0][1] - .115, TOP + .10), (a + 1.7, I[0][1] - .115, TOP + .10), (a + 1.7, I[0][1] - .115, TOP + .54), (a, I[0][1] - .115, TOP + .54)])
def corner_tower(M, y0, y1, shut):
    """西南、西北角塔：紅磚框、青綠磚面、頂部灰色鐵捲板"""
    x0, x1 = XF - 7.6, XF + .28; P = rect(x0, x1, y0, y1); M.stack('tile_gym', [(P, EAVE - 1.2), (P, TW)], False); M.stack('gym_grey', [(off(P, .10), TW), (off(P, .10), TW + .16), (off(P, -.25), TW + .16), (off(P, -.25), TW - .1)], False); M.face('concrete', [(*p, TW - .1) for p in off(P, -.25)])
    if Q() < 2: M.face('solar', [(x0 + .8, y0 + .5, TW + .15), (x1 - .7, y0 + .5, TW + .15), (x1 - .7, y1 - .5, TW + .45), (x0 + .8, y1 - .5, TW + .45)])
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4]); f = -.05; M.box('brick_gym', -.05, L + .05, f, 0, TW - 1.55, TW, 'b')
        for a, b, lo in ((-.05, .95, EAVE + 1.2 if e in (0, 3) else -4), (L - .85, L + .05, EAVE + 1.2 if e in (0, 2, 3) else -4)): M.box('brick_gym', a, b, f, 0, max(lo, EAVE + .1 if e in (0, 3) else -4), TW - 1.55, 'bt')
        if e == 1:                                                               # 正面：鐵捲板與框
            a, b = 1.05, L - 1.0; M.box('gym_grey', a - .12, b + .12, -.10, 0, TW - 4.55, TW - 1.62, 'b'); k = 22 if Q() == 0 else 0
            M.face('shutter', [(a, -.104, TW - 4.4), (b, -.104, TW - 4.4), (b, -.104, TW - 1.8), (a, -.104, TW - 1.8)])
            for i in range(k): z = mix(TW - 4.35, TW - 1.88, i / k); M.box('shutter', a, b, -.125, -.104, z, z + .075, 'b')
    M.X = Matrix()
    if Q() == 0:                                                                 # 塔頂投光燈（照片右上角）
        for x in (x1 - .3,): M.tube('steel_dark', [(x, y1 - .4, TW + .16), (x, y1 - .4, TW + .75)], .03, 8); M.box('black', x - .22, x + .22, y1 - .52, y1 - .28, TW + .70, TW + 1.05)
def west_face(M):
    """西立面（正面）：s 由北往南"""
    L = M.edge((XF, Y0), (XF, Y1)); s = lambda y: y - Y0; q = Q()
    z0, z1 = 6.35, 8.0; ribbon(M, 4.25, 26.75, z0, z1, [5.6, 7.2, 9.0, 10.6, 12.6, 14.2, 16.2, 17.8, 20.9, 22.4, 24.0, 25.5], .85)
    for x in (27.95, 29.75): window(M, x, x + .8, z0, z1, 2, 2, -.05); window(M, x, x + .8, 3.7, 5.3, 2, 2, -.05); window(M, x, x + .8, .7, 2.3, 2, 2, -.05, bars=True)
    M.box('brick_gym', 27.90, 30.60, -.045, 0, 3.7, 5.3, 'b'); M.box('brick_gym', 27.90, 30.60, -.045, 0, z0, z1, 'b')
    for k in range(8): a = 20.75 + k * .74; M.box('brick_gym' if k % 2 else 'tile_gym', a, a + .46, -.11, 0, 3.55, 5.6, 'bd')                        # 二樓紅磚、青綠磚相間的直條
    M.box('gym_grey', 20.45, 26.85, -.13, 0, 5.6, 5.76, 'b'); M.box('gym_grey', 20.45, 26.85, -.13, 0, 3.39, 3.55, 'b'); M.box('brick_gym', 20.45, 26.85, -.09, 0, 2.55, 3.39, 'btd')
    window(M, 20.9, 22.4, .95, 2.35, 4, 2, 0, bars=True); window(M, 22.9, 24.4, .95, 2.35, 4, 2, 0, bars=True); M.face('louvre', [(25.2, -.014, 0), (26.3, -.014, 0), (26.3, -.014, 2.2), (25.2, -.014, 2.2)]); M.box('white', 25.14, 25.2, -.06, 0, 0, 2.26, 'b'); M.box('white', 26.3, 26.36, -.06, 0, 0, 2.26, 'b'); M.box('white', 25.14, 26.36, -.06, 0, 2.2, 2.26, 'b')
    pipe(M, 20.62, -1, EAVE); pipe(M, 26.6, -1, EAVE)
    if q == 0:
        for k in range(3): x = 21.6 + k * 2.0; M.box('ac_white', x - .4, x + .4, -.42, -.02, 5.80, 6.24); M.cyl('black', x + .15, -.425, 5.9, 5.91, .01)
SAW = 24.0                                                                       # 雨遮中心，由西端起算
def long_face(M, a, b, south):
    """南、北立面。南：s 由西往東；北：s 由東往西"""
    L = M.edge(a, b); q = Q(); z0, z1 = 6.35, 8.0; t = 7.85 if south else 0; lo, hi = (t + .2, L - .3) if south else (.3, L - 4.3)
    n = 19; W = [lo + (i + .5) * (hi - lo) / n for i in range(n)]; ribbon(M, lo, hi, z0, z1, W, .85)
    if south:                                                                    # 角塔下方：二、三樓小窗
        for x in (1.35, 5.4): window(M, x, x + .85, 6.35, 8.0, 2, 2, 0); window(M, x, x + .85, 3.6, 5.2, 2, 2, 0); window(M, x, x + .85, .8, 2.3, 2, 2, 0, bars=True)
        M.box('brick_gym', 2.25, 5.35, -.04, 0, 6.35, 8.0, 'b'); M.box('gym_grey', .95, 7.0, -.06, 0, 8.0, 8.16, 'b'); M.box('gym_grey', .95, 7.0, -.06, 0, 6.19, 6.35, 'b')
    u0, u1 = (7.85, L) if south else (8.6, L - 4.2); M.box('gym_grey', u0, u1, -.50, 0, 4.55, 4.72, 'b'); M.box('brick_gym', u0, u1, -.42, 0, 3.55, 4.55, 'bt'); k = 8 if south else 6; w = (u1 - u0 - .6) / k
    for i in range(k + 1): x = u0 + .3 + i * w; M.box('brick_gym', x - .3, x + .3, -.42, 0, -4, 3.55, 'bt'); M.box('gym_grey', x - .33, x + .33, -.45, 0, .30, .44, 'b')
    for i in range(k):
        x = u0 + .3 + i * w; M.box('tile_gym', x + .3, x + w - .3, -.14, 0, 2.62, 3.55, 'bt'); M.box('gym_grey', x + .3, x + w - .3, -.17, 0, 2.48, 2.62, 'b'); c = (w - .6 - .5) / 2
        for j in range(2): y = x + .3 + .15 + j * (c + .2); window(M, y, y + c, .95, 2.40, 4, 2, 0, bars=True)
        M.box('brick_gym', x + .3, x + w - .3, -.03, 0, -.6, .3, 'b')
        if i % 2: pipe(M, x, -3, EAVE, -.42 if i else 0, 'white')
        if q == 0 and i % 3 == 1: y = x + w / 2; M.box('ac_white', y - .42, y + .42, -.40, -.05, 5.35, 5.90); M.box('steel_dark', y - .45, y + .45, -.42, 0, 5.29, 5.34)
    if q == 0:
        for i in range(6): x = lo + (i + .5) * (hi - lo) / 6; M.tube('steel', [(x, 0, 9.6), (x, -.16, 9.6)], .03, 8); M.tube('steel', [(x, -.16, 9.6), (x, -.20, 9.52)], .06, 10)              # 牆面小燈
    if south: x = SAW; roof_face(M, [(x - 2.2, -2.1, 3.95), (x + 2.2, -2.1, 3.95), (x + 2.2, -.03, 5.45), (x - 2.2, -.03, 5.45)], .30, .06, True, .6, 'roof_clay'); M.box('wall_white', x - 2.2, x + 2.2, -2.1, -.51, 3.80, 3.92); [M.box('wall_white', y - .12, y + .12, -2.0, -1.76, -3, 3.80, 't') for y in (x - 2.0, x + 2.0)]                 # 南側出入口的橘瓦雨遮（「操場空拍3」）
    if not south:                                                                # 東北角外凸的青綠磚量體，下緣紅磚
        M.box('tile_gym', 0, 7.6, -1.0, 0, 2.7, 5.95, 'b'); M.box('brick_gym', .3, 7.4, -.62, 0, 2.2, 2.7, 'b'); M.box('gym_grey', -.02, 7.62, -1.03, 0, 5.95, 6.08, 'b'); window(M, 6.7, 7.4, 3.6, 5.1, 2, 2, -1.0); window(M, 5.2, 6.2, .5, 2.0, 2, 2, 0); M.box('brick_gym', 7.6, 8.6, -.42, 0, -4, 5.9, 'b')
def east_face(M):
    """東立面：上排方形小窗洞、紅磚下層與懸挑風管箱（見「學校後門」）"""
    L = M.edge((X0, Y1), (X0, Y0)); q = Q(); n = 14
    M.box('gym_grey', 0, L, -.05, 0, 6.10, 6.24, 'b')
    for i in range(n):
        x = 1.2 + i * 1.72; M.face('win_dark', [(x, -.02, 6.5), (x + .7, -.02, 6.5), (x + .7, -.02, 7.75), (x, -.02, 7.75)])
        for a, b, c, d in ((x - .1, x, 6.4, 7.85), (x + .7, x + .8, 6.4, 7.85)): M.box('tile_gym', a, b, -.22, 0, c, d, 'b')
        M.box('tile_gym', x - .1, x + .8, -.22, 0, 7.75, 7.85, 'b'); M.box('brick_gym', x + .8, x + 1.62, -.06, 0, 6.24, 7.85, 'b')
    M.box('gym_grey', 0, L, -.62, 0, 5.35, 5.52, 'b'); M.box('brick_gym', 0, L, -.52, 0, 4.2, 5.35, 'bt'); k = 6; w = L / k
    for i in range(k + 1): x = min(L - .35, max(.35, i * w)); M.box('brick_gym', x - .35, x + .35, -.52, 0, -4, 4.2, 'bt')
    for i in range(k):
        x = i * w; M.box('tile_gym', x + .35, x + w - .35, -.12, 0, .4, 4.2, 'bt')
        if i == k - 1 or q == 0: window(M, x + w - 1.35, x + w - .55, 1.6, 3.8, 2, 2, -.12)
        M.box('brick_gym', x + .35, x + w - .35, -.2, 0, -4, .4, 'b')
    a, b = L - 5.4, L - 2.5; S_ = [(-.0, 9.75), (-.9, 9.70), (-1.5, 9.2), (-1.75, 8.45), (-1.75, 8.15), (0, 7.45)]                                       # 風管箱剖面 (y, z)
    for m, u in (('gym_roof', a), ('gym_roof', b)): M.face(m, [(u, y, z) for y, z in (S_ if u == a else S_[::-1])])
    for (y0, z0), (y1, z1) in zip(S_, S_[1:]): M.face('gym_roof' if z1 > 8.2 else 'louvre', [(a, y0, z0), (a, y1, z1), (b, y1, z1), (b, y0, z0)], smooth=False)
    if q == 0:
        for u in (a, a + 1.45, b - .05): M.tube('gym_grey', [(u + .02, y - .02, z) for y, z in S_], .03, 6)
def gym(M):
    shell(M); roof(M); corner_tower(M, Y0 - .12, Y0 + 4.0, 0); corner_tower(M, Y1 - 4.0, Y1 + .12, 1); west_face(M); M.X = Matrix(); long_face(M, (XF, Y1), (X0, Y1), True); long_face(M, (X0, Y0), (XF, Y0), False); east_face(M); M.X = Matrix()

# ============ 門廊、平台、冷卻水塔、北側小樓 ============
def porch(M):
    q = Q(); y0, y1, x1, x0 = PY0, PY1, PX, XF; cw = .95; H = 4.75
    for y in (y0, y1 - cw):                                                      # 紅磚柱：灰色腰帶、雀替、混凝土端塊
        P = rect(x1 - cw, x1, y, y + cw); M.stack('brick_gym', [(P, -2), (P, -.02)], False); M.stack('gym_grey', [(off(P, .012), -.02), (off(P, .012), .22)], False); M.stack('brick_gym', [(P, .22), (P, H - .45)], False); M.stack('wall_white', [(off(P, .03), H - .45), (off(P, .03), H - .25), (off(P, .20), H - .25), (off(P, .20), H)])
        c = off(P, .14); e = [(x1 - 1.35, y - .14), (x1 + .22, y - .14), (x1 + .22, y + cw + .14), (x1 - 1.35, y + cw + .14)]; M.stack('wall_grey', [(off(e, -.10), H + .02), (e, H + .30), (e, H + 1.75), ([(e[0][0], e[0][1]), (x1 - .55, e[1][1]), (x1 - .55, e[2][1]), e[3]], H + 2.65)]); M.tube('black', [(x1 - .9, y + cw / 2, H + 2.6), (x1 - .9, y + cw / 2, H + 2.86)], .035, 8); M.X = at_yaw(x1 - .9, y + cw / 2, H + 2.92, .5); lathe(M, 'black', [(.0, -.05), (.11, -.05), (.17, .16), (.12, .15), (.0, .02)][::-1], 14 if q == 0 else 6); M.X = Matrix(); pipe_x = y + (cw + .10 if y > 42 else -.10); M.tube('gym_grey', [(x1 - .3, pipe_x, -1.6), (x1 - .3, pipe_x, H + .3)], .05, 9)
    a, b = y0 + cw + .14, y1 - cw - .14                                          # 門楣：白收邊、棗紅色板、金字
    M.box('wall_white', x1 - .85, x1 + .04, y0 + cw, y1 - cw, H, H + .16); M.box('maroon', x1 - .60, x1 - .04, a, b, H + .16, H + 1.62, 'l'); M.box('gym_grey', x1 - .85, x1 + .10, a - .02, b + .02, H + 1.62, H + 1.80)
    if q < 2:
        n = 6
        for i in range(1, n): y = mix(a, b, i / n); M.box('black', x1 - .042, x1 - .036, y - .008, y + .008, H + .17, H + 1.61, 'l')
    for i, ch in enumerate('學生活動中心'): kai(M, 'gold', ch, .62, face_w(x1 - .036, a + (b - a) * (.845 - i * .128), H + .90), .03)
    roof_face(M, [(x1 + .34, a - .04, H + 1.80), (x1 + .34, b + .04, H + 1.80), (x1 - 1.25, b + .04, H + 2.72), (x1 - 1.25, a - .04, H + 2.72)], .27, .085, True, .36, 'roof_clay'); M.tube('roof_clay', [(x1 - 1.25, a - .04, H + 2.76), (x1 - 1.25, b + .04, H + 2.76)], .11, 10)
    M.face('wall_white', [(x0, y0, H), (x1 - .85, y0, H), (x1 - .85, y1, H), (x0, y1, H)][::-1]); R0 = rect(x0, x1 - 1.2, y0, y1); M.face('wall_grey', [(*p, H + 1.9) for p in R0])                                       # 天花、屋面
    for y, s in ((y0, -1), (y1, 1)):                                             # 側牆：由外往內升高的混凝土板（「花壇後方…」照片左側）
        P = [(x1 - .95, H - .02), (x1 - .95, H + 1.9), (x1 - 1.6, H + 2.1), (x0, H + 4.0), (x0, H - .02)]; f = [(x, y + s * .02, z) for x, z in P]; g = [(x, y - s * .22, z) for x, z in P]; M.face('wall_grey', f if s < 0 else f[::-1]); M.face('wall_grey', g[::-1] if s < 0 else g)
        for i in range(4): p = [f[i], f[(i + 1)], g[(i + 1)], g[i]]; M.face('wall_grey', p[::-1] if s < 0 else p)
    M.box('wall_white', x0, x1 - .85, (y0 + y1) / 2 - .16, (y0 + y1) / 2 + .16, H - .38, H, 't')
    for y in (y0 + 1.6, y0 + 3.5, y0 + 6.1, y0 + 7.9):                           # 吸頂燈具
        M.box('steel_dark', -15.1, -14.5, y - .62, y + .62, H - .07, H, 't'); M.face('porch_lamp', [(-15.05, y - .57, H - .073), (-15.05, y + .57, H - .073), (-14.55, y + .57, H - .073), (-14.55, y - .57, H - .073)])
    if q == 0:                                                                   # 二樓平台外緣的欄架與綠色遮陽網
        for y in rib_w(5, y0 + .4, y1 - .4): M.tube('black', [(x1 - 2.0, y, H + 1.9), (x1 - 2.0, y, H + 3.5), (x0 + .3, y, H + 4.4)], .025, 6)
    G = [[(x1 - 1.9 - (x1 - 1.9 - x0 - .2) * u, mix(y0 + 2.2, y1 - .5, v / 14), H + 3.45 + .95 * u - .16 * sin(pi * u) * (1 + .5 * sin(v * 1.9))) for u in (0, .33, .66, 1)] for v in range(15)]; St.surf(M, 'tarp_green', G); St.surf(M, 'tarp_green', [[(a, b, c - .006) for a, b, c in r_] for r_ in G], True)
    # 地坪與台階（車道往北下坡，北端看得到的階數較多）
    M.box('wall_grey', x0 - 1.3, -14.0, y0 + .02, y1 - .02, -.12, 0, 'l'); M.box('wall_grey', x0 - 1.3, -14.0, y0 + .02, y1 - .02, -3, -.12, 't'); n = 8; g0, g1 = y0 + cw * 0 + .02, y1 - .02
    for i in range(n): x = -14.0 + i * .30; z = -(i + 1) * .165; ya, yb = (g0, g1) if x + .3 < x1 - cw else (y0 + cw + .005, y1 - cw - .005); M.box('wall_white', x, x + .30, ya, yb, -3, z, 'l'); (M.box('granite_grey', x, x + .315, ya, yb, z, z + .012, 'd') if q < 2 else None)
    for i in range(4):                                                           # 台階前四座 ㄇ 型不鏽鋼車阻
        y = y0 + 1.35 + i * 1.95; g = Tn.H(-11.0, y + .6) - FL; M.tube('steel', [(-11.0, y, g - .1), (-11.0, y, g + .46), (-11.0, y + .05, g + .56), (-11.0, y + .14, g + .60), (-11.0, y + 1.16, g + .60), (-11.0, y + 1.25, g + .56), (-11.0, y + 1.30, g + .46), (-11.0, y + 1.30, g - .1)], .027, 10)
        if q == 0: [M.cyl('steel', -11.0, y + o, g, g + .015, .07) for o in (0, 1.3)]
    M.edge((x0 - 1.3, y0), (x0 - 1.3, y1)); d0, d1 = DOOR[0] - y0, DOOR[1] - y0  # 一樓門面：窗、門、大門、門、窗
    window(M, .95, 1.95, .85, 2.35, 2, 3, 0, bars=True); window(M, 6.95 + .75, 8.75, .85, 2.35, 2, 3, 0, bars=True)
    for a_ in (2.12, 6.5): M.box('white', a_, a_ + .85, -.05, 0, 0, 2.45, 'b'); M.face('ac_white', [(a_ + .06, -.056, .05), (a_ + .79, -.056, .05), (a_ + .79, -.056, .95), (a_ + .06, -.056, .95)]); window(M, a_ + .06, a_ + .79, 1.0, 2.38, 2, 4, -.05, sill=None); M.tube('steel', [(a_ + .74, -.10, 1.0), (a_ + .74, -.10, 1.18)], .012, 7)
    for u, v in ((d0 - .10, d0), (d1, d1 + .10)): M.box('steel_dark', u, v, -.06, .25, 0, 2.45, 'd')
    M.box('steel_dark', d0 - .10, d1 + .10, -.10, .25, 2.45, 2.62); M.X = Matrix(); xw = x0 - 1.3
    St.sign(M, 'exit', (xw + .16, 42.5, 2.68 - .14), 0, .72, .22); St.sign(M, 'poster', (xw + .02, y0 + .52, 1.35), 0, .66, .95); St.sign(M, 'rules', (xw + .02, DOOR[0] - .28, 1.5), 0, .26, .34); St.sign(M, 'rules', (xw + .02, DOOR[1] + .26, 1.55), 0, .26, .34)
    M.box('red', xw + .02, xw + .28, y1 - .62, y1 - .08, .55, 1.35); St.sign(M, 'hydrant', (xw + .285, y1 - .35, 1.0), 0, .4, .4)
def at_yaw(x, y, z, r): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z')
def face_w(x, y, z): return Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))                                 # 字面朝 +X（西）
def kai(M, m, ch, size, T, ext=.02): M.text(m, ch, size, (0, 0, 0), 'kai', ext, T=T @ Matrix.Scale(size, 4))      # 用 glyphs.json 的描邊；直接以字型排字會缺筆畫（「生」的豎）
AN = (-18., -12.4, 27.4, 32.2)                                                   # 北側小樓：x0, x1, y0, y1
def annex(M):
    """門廊北側：紅陶瓦小樓、二樓平台、冷卻水塔、賀布條、白磚花台（「文山學生活動中心」左半）"""
    q = Q(); x0, x1, y0, y1 = AN; P = rect(x0, x1, y0, y1); M.stack('tile_gym', [(P, -4), (P, 3.0)], False); M.stack('wall_grey', [(P, 3.0), (P, 6.95)], False); M.stack('gym_grey', [(off(P, .02), 6.9), (off(P, .75), 7.05), (off(P, .80), 7.22)])
    a = off(P, .80); r = (x0 + 1.9, (y0 + y1) / 2, 9.1); s = (x1 - 1.9, (y0 + y1) / 2, 9.1); c = [(*p, 7.24) for p in a]
    for F in ([c[0], c[1], s, r], [c[1], c[2], s, s], [c[2], c[3], r, s], [c[3], c[0], r, r]): roof_face(M, F, .27, .08, True, .36, 'roof_clay')
    M.tube('roof_clay', [r, s], .13, 10); [M.tube('roof_clay', [c[i], (s if i in (1, 2) else r)], .10, 9) for i in range(4)]
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4])
        for u, v in ((-.03, .62), (L - .62, L + .03)): M.box('brick_gym', u, v, -.06, 0, -4, 3.0, 'b')
        if e == 3: continue
        M.box('brick_gym', .62, L - .62, -.045, 0, -1.55, -1.1, 'b'); M.box('gym_grey', .5, L - .5, -.20, 0, .42, .60, 'b')
        for z in (.75, -2.9 + 2.1): window(M, .95, L - .95, z, z + 1.55 if z > 0 else z + 1.05, 5 if L > 5 else 4, 3, 0)
        M.box('gym_grey', .45, L - .45, -.35, 0, 4.18, 4.36, 'b')
        for i in range(4 if L > 5 else 3): w = (L - .9) / (4 if L > 5 else 3); u = .45 + i * w; window(M, u, u + w - .05, 4.42, 6.35, 2, 3, 0, 'pane_blue' if i % 2 or q else 'win_dark', None)
        if q == 0:
            for i in range(9): u = .7 + i * (L - 1.4) / 8; M.box('gym_grey', u - .03, u + .03, -.03, 0, 3.1, 4.0, 'b')
    M.X = Matrix(); z = 2.85; tx0, tx1, ty0, ty1 = -18., -13.0, y1, PY0; T = rect(tx0, tx1, ty0, ty1)      # 平台
    M.stack('wall_white', [(T, z - .5), (T, z)]); M.edge((tx1, ty0), (tx1, ty1)); L = ty1 - ty0; M.box('tile_gym', 0, L, -.02, .22, z, z + 1.05); M.box('brick_gym', 0, L, -.03, .02, z - .5, z, 'b'); M.box('gym_grey', -.02, L + .02, -.06, .28, z + 1.05, z + 1.15)
    M.box('wall_white', 0, L, 1.6, 1.8, -4, z - .5); window(M, .4, 2.6, .8, 2.1, 5, 2, 1.6, bars=True); M.face('louvre', [(3.4, 1.585, -.4), (4.3, 1.585, -.4), (4.3, 1.585, 1.8), (3.4, 1.585, 1.8)]); M.X = Matrix(); handrail(M, [(tx1 - .1, ty0 + .1, z + 1.15), (tx1 - .1, ty1 - .1, z + 1.15)], .35, mid=False)
    St.sign(M, 'banner_2012', (tx1 + .10, y1 + 1.95, z + .30), 0, 3.8, 1.80, None)
    if q == 0: [M.tube('white_clean', [(tx1 + .10, y1 + 1.95 + sy * 1.9, z + .30 + sz * .9), (tx1 - .05, y1 + 1.95 + sy * 2.0, z + .30 + sz * 1.0)], .006, 4) for sy in (-1, 1) for sz in (-1, 1)]
    cx, cy, s = -15.7, 34.9, 1.45; zz = z + .45                                  # 方形冷卻水塔：FRP 板、分格稜、圓形風筒
    for i in range(3): S0 = mix(1, .93, i / 3); M.stack('frp', [(rect(cx - s * S0, cx + s * S0, cy - s * S0, cy + s * S0, .05), zz + i * .82), (rect(cx - s * S0, cx + s * S0, cy - s * S0, cy + s * S0, .05), zz + i * .82 + .80), (rect(cx - s * S0 - .04, cx + s * S0 + .04, cy - s * S0 - .04, cy + s * S0 + .04, .05), zz + i * .82 + .80), (rect(cx - s * S0 - .04, cx + s * S0 + .04, cy - s * S0 - .04, cy + s * S0 + .04, .05), zz + i * .82 + .84)])
    zt = zz + 2.46; B = rect(cx - s * .95, cx + s * .95, cy - s * .95, cy + s * .95, .3); C_ = [(cx + 1.02 * cos(t), cy + 1.02 * sin(t)) for t in (math.atan2(p[1] - cy, p[0] - cx) for p in B)]; M.stack('frp', [(B, zt), (C_, zt + .42)], False); lathe_up(M, 'frp', [(1.02, .40), (.96, .52), (1.0, .80), (1.05, .86), (.95, .86), (.90, .50), (0, .48)], (40, 18, 9)[q], cx, cy, zt)
    for i in range(4): t = pi / 4 + i * pi / 2; M.tube('steel', [(cx + 1.3 * cos(t) * 1.35, cy + 1.3 * sin(t) * 1.35, z), (cx + 1.3 * cos(t) * 1.35, cy + 1.3 * sin(t) * 1.35, zz)], .06, 8)
    if q == 0:
        for i in range(4):
            t = i * pi / 2; o = V((cos(t), sin(t), 0)); w = V((-sin(t), cos(t), 0)); c0 = V((cx, cy, 0))
            for k in (-.5, 0, .5):
                for j in range(3): S0 = mix(1, .93, j / 3); p = c0 + o * (s * S0 + .012) + w * (k * s); M.tube('frp', [p + V((0, 0, zz + j * .82 + .02)), p + V((0, 0, zz + j * .82 + .78))], .022, 6)
            for j in range(14): p = c0 + o * (s + .03); z_ = zz + .12 + j * .045; M.box('gym_grey', *sorted((p.x - w.x * .6 - abs(o.x) * .02, p.x + w.x * .6 + abs(o.x) * .02)), *sorted((p.y - w.y * .6 - abs(o.y) * .02, p.y + w.y * .6 + abs(o.y) * .02)), z_, z_ + .018)
        for b in range(5): t = 2 * pi * b / 5; M.face('steel_dark', [(cx + .12 * cos(t), cy + .12 * sin(t), zt + .60), (cx + .86 * cos(t), cy + .86 * sin(t), zt + .58), (cx + .86 * cos(t + .34), cy + .86 * sin(t + .34), zt + .66), (cx + .12 * cos(t + .8), cy + .12 * sin(t + .8), zt + .66)])
        for dy, zp in ((-1.0, .3), (-1.0, .6)): M.tube('steel', [(cx + s + .02, cy + dy, zz + zp), (cx + s + .5, cy + dy, zz + zp), (cx + s + .5, cy + dy, z - .3)], .06, 9)
    # 白磚花台：頂面水平，外牆隨車道下降而變高；南端接門廊的矮牆與四個排水孔
    p = [(-17.9, 33.0), (-13.4, 33.0), (-12.2, 33.6), (-11.5, 34.8), (-11.3, 36.0), (-11.3, 37.55), (-17.9, 37.55)]; ht = .55; M.stack('tile_white', [(p, -4), (p, ht)], False); M.stack('concrete_dark', [(off(p, .03), ht), (off(p, .05), ht + .02), (off(p, .05), ht + .12), (off(p, -.22), ht + .12), (off(p, -.22), ht - .04)], False); M.face('soil', [(*v, ht - .03) for v in off(p, -.22)])
    M.box('wall_white', -14.1, -11.3, 37.56, PY0 - .02, -4, .62)
    for i in range(4): x = -13.75 + i * .62; M.X = Matrix.Translation((x, PY0 - .02, .30)); lathe(M, 'black', [(.055, .10), (.075, .10), (.075, 0)][::-1], 12 if q == 0 else 6); M.X = Matrix()
def ramp(M):
    """門廊南側的無障礙坡道與白欄杆"""
    q = Q(); x0, x1, ya, yb = XF, -16.2, PY1 + .15, 55.2; g = Tn.H(-16.5, yb) - FL; n = 12; P = [(mix(ya + 1.3, yb, i / n), mix(0, g + .02, i / n)) for i in range(n + 1)]; P = [(ya, 0)] + P
    for (a, za), (b, zb) in zip(P, P[1:]): M.face('concrete', [(x0, a, za), (x1, a, za), (x1, b, zb), (x0, b, zb)]); M.face('tile_gym', [(x1, a, -3), (x1, b, -3), (x1, b, zb), (x1, a, za)])
    M.face('tile_gym', [(x0, ya, -3), (x1, ya, -3), (x1, ya, 0), (x0, ya, 0)])
    rail = [(x1 - .08, y, z) for y, z in P]; handrail(M, rail, .92, 'white', 1.5, r=.028); (M.tube('white', [(x, y, z + .72) for x, y, z in rail], .02, 8) if q < 2 else None)

# ============ 活動中心室內 ============
HX0, HX1, HY0, HY1 = -67.70, -24.35, 27.32, 57.68; GD, GZ = 4.6, 2.75             # 內牆面、看台深度與底高
SX, SH, SW = -58.4, 1.15, 9.5                                                    # 舞台前緣 x、台高、台口半寬
CY = (HY0 + HY1) / 2; ST = 8.0; CT = 10.3                                                    # 中軸、側牆頂高
COLS = (-52.6, -45.6, -38.6, -31.6)                                              # 看台下的柱列
def zc(y): d = min(y - HY0, HY1 - y); return ST + (CT - ST) * min(1, d / 6.2) + .4 * max(0, (d - 6.2) / 9)      # 天花剖面：兩側斜、中間緩
def hall(M):
    q = Q(); X = Matrix(); W = 'hall_wall'
    def quad(m, *p): M.face(m, list(p))
    n = 11
    for i in range(n): a, b = mix(SX, HX1 + .001, i / n), mix(SX, HX1 + .001, (i + 1) / n); quad('hall_floor', (a, HY0, 0), (b, HY0, 0), (b, HY1, 0), (a, HY1, 0))
    d0, d1, dz = DOOR; e0, e1 = 40.2, 44.8; LZ = 2.70; xa = XF - 1.3                # 門廳
    quad('hall_floor', (HX1, PY0 + .1, 0), (xa, PY0 + .1, 0), (xa, PY1 - .1, 0), (HX1, PY1 - .1, 0)); quad(W, (HX1, PY0 + .1, LZ), (HX1, PY1 - .1, LZ), (xa, PY1 - .1, LZ), (xa, PY0 + .1, LZ))
    quad(W, (HX1 + .25, PY0 + .1, 0), (HX1 + .25, PY0 + .1, LZ), (xa, PY0 + .1, LZ), (xa, PY0 + .1, 0)); quad(W, (xa, PY1 - .1, 0), (xa, PY1 - .1, LZ), (HX1 + .25, PY1 - .1, LZ), (HX1 + .25, PY1 - .1, 0))
    for a, b in ((PY0 + .1, d0), (d1, PY1 - .1)): quad(W, (xa - .2, a, 0), (xa - .2, a, LZ), (xa - .2, b, LZ), (xa - .2, b, 0))
    quad(W, (xa - .2, d0, dz + .17), (xa - .2, d0, LZ), (xa - .2, d1, LZ), (xa - .2, d1, dz + .17))
    # 西牆：入口開口；二樓控制室窗
    for a, b in ((HY0, e0 - .06), (e1 + .06, HY1)): M.box(W, HX1, HX1 + .25, a, b, 0, 2.55, 'td')
    M.box(W, HX1, HX1 + .25, HY0, HY1, 2.55, ST)
    M.box('wood', HX1 - .03, HX1 + .28, e0 - .12, e0, 0, 2.55); M.box('wood', HX1 - .03, HX1 + .28, e1, e1 + .12, 0, 2.55); M.box('wood', HX1 - .03, HX1 + .28, e0 - .12, e1 + .12, 2.55, 2.70)
    tri_ = [(HX1, HY0, ST), (HX1, HY1, ST)] + [(HX1, y, zc(y)) for y in (HY1 - 6.2, CY, HY0 + 6.2)]; M.face(W, tri_)
    def inner(m, a, b, z0, z1, o=.02): M.face(m, [(HX1 - o, a, z0), (HX1 - o, a, z1), (HX1 - o, b, z1), (HX1 - o, b, z0)])
    for i in range(5): a = 37.2 + i * 2.2; inner('pane_blue', a, a + 1.8, 4.2, 5.4); [M.box('white', HX1 - .07, HX1, u, u + .05, 4.2, 5.4) for u in (a, a + .88, a + 1.75)]; [M.box('white', HX1 - .07, HX1, a, a + 1.8, z, z + .05) for z in (4.2, 5.35)]
    St.sign(M, 'score', (HX1 - .12, 42.5, 7.0), pi, 3.4, 1.96, 'steel_dark', .1); St.sign(M, 'exit', (HX1 - .10, 42.5, 2.95), pi, .72, .22); St.sign(M, 'rules', (HX1 - .03, 45.6, 1.6), pi, .5, .66)
    # 南北側牆：上排窗、窗簾、冷氣、窗上橫管；看台下北側白牆、南側深藍保護墊
    M.box(W, HX0, HX1, HY0 - .2, HY0, 0, ST + .02, 'tdlrf'); M.box(W, HX0, HX1, HY1, HY1 + .2, 0, ST + .02, 'tdlrb'); random.seed(5)
    for sd, y, e in ((1, HY0, -1), (-1, HY1, 1)):
        P = lambda x, o, z: (x, y + sd * o, z); F = lambda m, a, b, z0, z1, o: M.face(m, [P(a, o, z0), P(b, o, z0), P(b, o, z1), P(a, o, z1)][::-sd])
        for i in range(12):
            a = -57.2 + i * 2.72
            if i % 4 == 3: M.box('ac_white', a + .1, a + 1.5, *sorted((y + sd * .02, y + sd * .42)), 6.6, 7.15) if q < 2 else None; M.box('mat_dark', a + .15, a + 1.45, *sorted((y + sd * .42, y + sd * .44)), 6.66, 6.86); continue
            F('win_in', a, a + 1.5, 5.45, 7.25, .015)
            for u in (a, a + .73, a + 1.45): M.box('white', u, u + .05, *sorted((y, y + sd * .06)), 5.45, 7.25)
            for z in (5.45, 6.55, 7.20): M.box('white', a, a + 1.5, *sorted((y, y + sd * .055)), z, z + .05)
            if q == 0 and random.random() < .7: s_ = random.choice((0, 1)); drape(M, 'stage_red', (a + s_ * 1.1, y + sd * .13), (a + s_ * 1.1 + .42, y + sd * .13), 5.35, 7.35, .10, .035)
        M.tube('steel_dark', [P(-57.5, .16, 7.42), P(HX1, .16, 7.42)], .02, 6)
        for i in range(6): x = -55.5 + i * 5.9; M.box('steel_dark', x - .06, x + .06, *sorted((y, y + sd * .5)), 7.45, 7.55); M.box('black', x - .30, x + .30, *sorted((y + sd * .35, y + sd * .75)), 7.25, 7.7)
        # 看台：板、綠色正面、欄杆、柱、柱下托座
        g = y + sd * GD; ya, yb = sorted((y, g)); xe = -53.4 + 0; M.box(W, xe, HX1, ya, yb, GZ, GZ + .22); fa = sorted((g, g + sd * .12)); M.box('fascia_green', xe - .12, HX1, *fa, GZ - .06, GZ + .72); M.box('fascia_green', xe - .12, xe, *sorted((y, g)), GZ - .06, GZ + .72); M.box('gym_grey', xe - .14, HX1, *sorted((g - sd * .04, g + sd * .16)), GZ + .72, GZ + .78)
        zr = GZ + .78; yy = g + sd * .05; M.tube('steel', [(xe - .05, yy, zr + 1.0), (HX1, yy, zr + 1.0)], .03, 8); M.tube('steel', [(xe - .05, yy, zr + .08), (HX1, yy, zr + .08)], .018, 6); m = (116, 58, 0)[q]
        for i in range(m + 1 if m else 0): x = mix(xe, HX1 - .05, i / m); M.box('white', x - .012, x + .012, yy - .012, yy + .012, zr, zr + 1.0, 'td')
        M.tube('steel', [(xe - .05, yy, zr + 1.0), (xe - .05, y + sd * .1, zr + 1.0)], .03, 8)
        for i in range(3): M.box('mat_dark' if i else 'concrete', xe + 1.2, HX1 - .1, *sorted((y, y + sd * (2.7 - i * .9))), GZ + .22 + i * .32, GZ + .54 + i * .32)
        for x in COLS: c = sorted((g - sd * .75, g - sd * .15)); M.box('wall_white', x - .32, x + .32, *c, 0, GZ); M.box('mat_dark', x - .325, x + .325, c[0] - .005, c[1] + .005, 1.35, 1.5); (M.box(W, x - .18, x + .18, *sorted((y, g)), GZ - .42, GZ) if q < 2 else None)
        for k, x in enumerate((-50.6, -47.4, -43.3, -40.2, -36.5, -33.2, -29.4)): St.sign(M, f'flag{(k + (sd > 0)) % 4}', (x, g + sd * .19, GZ + .30), pi / 2 * sd, .78, 1.07, None) if k % 3 != 2 else None
        for x in COLS: M.box('black', x + 2.9, x + 3.45, *sorted((g + sd * .20, g + sd * .52)), GZ + .62, GZ + 1.32)      # 看台外側的喇叭
        if sd > 0:                                                              # 北側：白牆、大窗、綠色布幔
            for i in range(5):
                a = -51.8 + i * 5.45; F('win_in', a, a + 3.6, .95, 2.45, .015)
                for j in range(5): u = a + j * .8875; M.box('white', u, u + .05, y, y + .06, .95, 2.45)
                M.box('white', a, a + 3.6, y, y + .06, 1.9, 1.95); drape(M, 'drape_green', (a - .75, y + .35), (a - .05, y + .35), .08, 2.62, .12, .05, pinch=(1.2, .55))
        else: F('mat_navy', -52, HX1, .02, 2.2, .06); [M.box('mat_dark', u, u + .03, y - .075, y, .02, 2.2) for u in (rib_w(20, -52, HX1) if q < 2 else ())]
    # 天花：深色浪板、縱向桁條、土黃色大梁（沿柱位橫跨，斜段粗、中段水平）、兩支縱向風管在舞台前彎下
    Yk = [HY0, HY0 + 6.2, CY, HY1 - 6.2, HY1]
    for a, b in zip(Yk, Yk[1:]): M.face('hall_ceil', [(HX0, a, zc(a)), (HX0, b, zc(b)), (HX1, b, zc(b)), (HX1, a, zc(a))])
    if q < 2:
        for i in range(27 if q == 0 else 13): y = HY0 + .8 + i * (HY1 - HY0 - 1.6) / (26 if q == 0 else 12); M.tube('gym_grey', [(HX0, y, zc(y) - .09), (HX1, y, zc(y) - .09)], .045, 4, raw=True, cap=False)
    for x in [-58.2] + [c + .0 for c in COLS] + [HX1 - .4]:
        prof = [(HY0, ST - .95, .42), (HY0 + .35, ST - .75, .42), (HY0 + 5.6, CT - .95, .42), (HY1 - 5.6, CT - .95, .42), (HY1 - .35, ST - .75, .42), (HY1, ST - .95, .42)]
        for (a, za, w), (b, zb, _) in zip(prof, prof[1:]): w = .30; T = .62; f = lambda s_, top: [(x + s_ * w, a, za + top * T), (x + s_ * w, b, zb + top * T)]; A, B, C, D = f(-1, 0), f(1, 0), f(1, 1), f(-1, 1); M.face('hall_beam', [A[0], A[1], B[1], B[0]]); M.face('hall_beam', [B[0], B[1], C[1], C[0]]); M.face('hall_beam', [D[0], D[1], A[1], A[0]])
        for y, sd in ((HY0, 1), (HY1, -1)): M.box('wall_white', x - .42, x + .42, *sorted((y, y + sd * .55)), ST - 1.9, ST - .7)
    if q < 2:
        for x in rib_w(5, -57, -25.4): M.tube('hall_beam', [(x, HY0 + 5.8, CT - .2), (x, HY1 - 5.8, CT - .2)], .07, 5)                                        # 次梁
    for sd in (-1, 1):
        y = CY + sd * 9.4; D = [(HX1 - .3, 8.85, .66), (-49.0, 8.85, .66), (-52.6, 8.75, .64), (-54.9, 8.1, .58), (-56.0, 7.2, .52), (-56.8, 6.4, .48), (-57.7, 6.05, .46), (-59.0, 5.95, .46)]; C = D[:2] + St.cat(D[1:], 3)[1:]; ring = lambda i: (lambda p, t, w: [(p[0] + t[1] * -h, y + v, p[1] + t[0] * h) for v, h in ((-w, -.38), (w, -.38), (w, .38), (-w, .38))])((C[i][0], C[i][1]), (lambda d: (abs(d.x), -d.y * (1 if d.x < 0 else -1)))(V((C[min(i + 1, len(C) - 1)][0] - C[max(i - 1, 0)][0], C[min(i + 1, len(C) - 1)][1] - C[max(i - 1, 0)][1])).normalized()), C[i][2]); RR = [ring(i) for i in range(len(C))]
        for A, B in zip(RR, RR[1:]):
            for i in range(4): j = (i + 1) % 4; M.face('hall_duct', [A[i], A[j], B[j], B[i]])
        if q == 0:
            for i in range(12): x = -49.5 + i * 2.05; M.box('gym_grey', x, x + .05, y - .70, y + .70, 8.44, 9.26); M.box('mat_dark', x + .7, x + 1.35, y - sd * .66 - .02, y - sd * .66 + .02, 8.68, 9.03)
    for i in range(6):                                                           # 吊燈
        for j in range(5): x, y = -54.5 + i * 5.4, CY + (j - 2) * 3.6; z = 9.0; lathe_up(M, 'hall_lamp', [(.16, .03), (.17, 0), (0, 0)][::-1], 10 if q == 0 else 5, x, y, z); lathe_up(M, 'steel_dark', [(.19, 0), (.12, .20), (.05, .28), (.0, .28)], 12 if q == 0 else 5, x, y, z); (M.tube('black', [(x, y, z + .28), (x, y, zc(y))], .008, 3, raw=True, cap=False) if q == 0 else None)
    # 舞台：台口牆、紅絨幕、投影幕、台階、兩側小門
    y0, y1 = CY - SW, CY + SW; M.box('wood', HX0, SX - .02, HY0 + 5.2, HY1 - 5.2, SH - .06, SH, 'd'); M.box('stage_front', SX - .3, SX, y0, y1, 0, SH - .06, 'tdl')
    for i in range(24 if q == 0 else 8): n_ = 24 if q == 0 else 8; w = (2 * SW + 1.5) / n_; y = CY - SW - .75 + i * w; M.face('white_clean', [(SX + .012, y + w * .25, SH - .16), (SX + .012, y + w * .5, SH - .19), (SX + .012, y + w * .75, SH - .16), (SX + .012, y + w, SH - .08), (SX + .012, y, SH - .08)])
    for a, b in ((HY0, y0), (y1, HY1)): M.box(W, SX - .3, SX, a, b, 0, 7.2, 'd')
    M.box('mat_dark', SX - .3, SX - .01, y0, y1, 7.0, 7.4, 'd'); M.face('hall_ceil', [(SX, HY0, 7.2), (SX, HY1, 7.2), (SX, HY1, ST), (SX, HY1 - 6.2, CT), (SX, CY, CT + .4), (SX, HY0 + 6.2, CT), (SX, HY0, ST)])
    M.box('mat_dark', HX0, HX0 + .05, HY0, HY1, 0, 9, 'd'); M.box('mat_dark', HX0, SX - .3, y0 - .4, y0 - .3, SH, 9, 'd'); M.box('mat_dark', HX0, SX - .3, y1 + .3, y1 + .4, SH, 9, 'd'); M.face('mat_dark', [(HX0, y0, 8.9), (HX0, y1, 8.9), (SX - .3, y1, 8.9), (SX - .3, y0, 8.9)])
    M.box('screen', -62.6, -62.55, CY - 5.0, CY + 5.0, SH + .05, 5.9); St.sign(M, 'stage_banner', (-60.6, CY, 6.05), 0, 9.6, .73, 'stage_red', .02)
    drape(M, 'stage_red', (SX + .10, y0 - .1), (SX + .10, y1 + .1), 6.25, 7.75, .30, .07, -1)                  # 眉幕
    for sd in (-1, 1): ye = CY + sd * (SW + .05); drape(M, 'stage_red', (SX - .50, ye), (SX - .50, ye - sd * 3.4), SH + .02, 7.2, .30, .09, 1, (2.6, .36)); drape(M, 'stage_red', (-60.2, ye), (-60.2, ye - sd * 4.6), SH + .02, 7.4, .32, .09); drape(M, 'stage_red', (-64.2, ye), (-64.2, ye - sd * 4.0), SH + .02, 7.4, .36, .09)
    for sd in (-1, 1):
        yd = CY + sd * (SW + 1.25); M.box('door_yellow', SX - .005, SX + .035, yd - .45, yd + .45, 0, 2.05, 'dl'); M.box('white', SX, SX + .06, yd - .53, yd - .45, 0, 2.12); M.box('white', SX, SX + .06, yd + .45, yd + .53, 0, 2.12); M.box('white', SX, SX + .06, yd - .53, yd + .53, 2.05, 2.12); M.tube('steel', [(SX + .05, yd - .36, 1.0), (SX + .05, yd - .36, 1.12)], .012, 7); yu = CY + sd * (SW + 2.9); M.box('maroon', SX, SX + .04, yu - .42, yu + .42, 3.6, 5.3); M.box('ac_white', SX, SX + .22, yd - .18, yd + .18, 4.6, 5.1)
        for k in range(6): u = CY + sd * (SW - .1); M.box('stage_front', SX + .02, SX + .28 + (5 - k) * .28, *sorted((u - sd * .0, u - sd * 1.3)), k * SH / 6 + (.0 if k == 0 else .0005), (k + 1) * SH / 6)
    lines(M)
def lines(M):
    """地板線：五面羽球場、中央排球場與籃球邊線"""
    def ln(a, b, w=.04, m='hall_line', z=.004): a, b = V(a), V(b); e = (b - a).normalized(); n = V((-e.y, e.x)) * w / 2; M.face(m, [(*(a - n), z), (*(b - n), z), (*(b + n), z), (*(a + n), z)])
    for cx, cy in BADM:
        for y in (-3.05, -2.59, 2.59, 3.05): ln((cx - 6.7, cy + y), (cx + 6.7, cy + y))
        for x in (-6.7, -5.94, -1.98, 1.98, 5.94, 6.7): ln((cx + x, cy - 3.05), (cx + x, cy + 3.05), z=.0065)
        for s in (-1, 1): ln((cx + s * 1.98, cy), (cx + s * 6.7, cy), z=.009)
    cx = -41.6
    for y in (-4.5, 4.5): ln((cx - 9, CY + y), (cx + 9, CY + y), .05, 'post_yellow', .0115)
    for x in (-9, -3, 0, 3, 9): ln((cx + x, CY - 4.5), (cx + x, CY + 4.5), .05, 'post_yellow', .014)
BADM = [(x, y) for x in (-49.3, -33.4) for y in (CY - 6.6, CY, CY + 6.6)]
def netpost(M):
    """羽球柱：黃色立柱、斜撐、配重輪座（照片前景）。網面朝 X，本體在 +Y 側"""
    q = Q(); M.tube('post_yellow', [(0, 0, .02), (0, 0, 1.55)], .024, 14); M.tube('post_yellow', [(0, 0, .16), (0, .62, .16)], .024, 12); M.tube('post_yellow', [(0, .02, .62), (0, .56, .20)], .018, 12); M.box('post_yellow', -.05, .05, -.06, .10, 0, .03); M.box('post_yellow', -.20, .20, .52, .90, .10, .30)
    M.tube('steel_dark', [(-.30, .74, .15), (.30, .74, .15)], .016, 10); n = (32, 14, 8)[q]
    for s in (-1, 1): X = M.X; M.X = X @ Matrix.Translation((s * .27, .74, .15)) @ Matrix.Rotation(-s * pi / 2, 4, 'Z'); lathe(M, 'rubber', [(.09, -.045), (.13, -.045), (.148, -.028), (.15, 0), (.148, .028), (.13, .045), (.09, .045)], n); lathe(M, 'alu', [(.09, .040), (.085, .030), (.045, .026), (.040, .050), (0, .050)], n); lathe(M, 'alu', [(0, -.035), (.09, -.035)], n); M.X = X
    if q == 0:
        for z in (.55, 1.0, 1.42): M.tube('steel_dark', [(0, 0, z), (0, 0, z + .04)], .029, 14)
        M.tube('steel', [(-.04, 0, 1.18), (.04, 0, 1.18)], .010, 8); M.tube('steel', [(.045, 0, 1.18), (.045, .05, 1.10)], .008, 8); M.tube('white_clean', [(.012, 0, 1.55), (-.012, 0, 1.55)], .02, 10)
def goal(M):
    """手球門 3 x 2 m，紅白相間，後方斜撐與網；門面朝 +Y（室內舞台前與操場）"""
    q = Q(); w = .04; n = 10
    def bar(a, b, k):
        for i in range(k): p, r_ = V(a).lerp(V(b), i / k), V(a).lerp(V(b), (i + 1) / k); lo = [min(u, v) - w for u, v in zip(p, r_)]; hi = [max(u, v) + w for u, v in zip(p, r_)]; ax = max(range(3), key=lambda t: abs(r_[t] - p[t])); lo[ax] += w; hi[ax] -= w; M.box('red' if i % 2 else 'white_clean', lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    for x in (-1.54, 1.54): bar((x, 0, 0), (x, 0, 2.0), n)
    bar((-1.58, 0, 2.04), (1.58, 0, 2.04), 15); B = 1.0
    for x in (-1.54, 1.54): M.tube('white_clean', [(x, -.04, 2.02), (x, -.75, 1.96), (x, -.86, 1.85), (x, -B, .06), (x, -B + .04, .03), (x, 0, .03)], .021, 10)
    for y, z in ((-.80, 1.94), (-B, .04)): M.tube('white_clean', [(-1.54, y, z), (1.54, y, z)], .020, 10)
    net(M, (1.54, -B, .05), (-1.54, -B, .05), (-1.54, -.82, 1.94), (1.54, -.82, 1.94), .10); net(M, (1.54, -.82, 1.95), (-1.54, -.82, 1.95), (-1.54, 0, 2.0), (1.54, 0, 2.0), .10)
    for x in (-1.53, 1.53): net(M, (x, -B, .05), (x, 0, .05), (x, 0, 2.0), (x, -.82, 1.95), .10)
    if q == 0:
        for i in range(17): x = -1.44 + i * .18; M.tube('white_clean', [(x, .0, 1.99), (x, -.035, 1.985), (x, -.045, 2.0)], .004, 5)
def chair(M):
    """紅色塑膠扶手椅（看台下）"""
    q = Q(); m = 'chair_red'; k = (10, 4, 2)[q]; seat = [[(mix(-.24, .24, u / k), mix(.24, -.20, v / k), .40 - .025 * sin(pi * v / k) * (1 if 0 < u < k else .3)) for u in range(k + 1)] for v in range(k + 1)]; back = [[(mix(-.22, .22, u / k) * (1 - .10 * v / k), -.20 - .13 * v / k - .05 * (1 - (2 * u / k - 1) ** 2), .40 + .46 * v / k) for u in range(k + 1)] for v in range(k + 1)]
    for G in (seat, back): St.surf(M, m, G); St.surf(M, m, [[(a, b - .006, c - .008) for a, b, c in r] for r in G], True)
    for s in (-1, 1): M.tube(m, St.cat([(s * .27, .27, 0), (s * .26, .24, .38), (s * .275, .22, .60), (s * .275, .10, .645), (s * .27, -.14, .64), (s * .235, -.26, .62)], 4), .020, 8); M.tube(m, [(s * .27, -.33, 0), (s * .22, -.22, .40)], .020, 8)
    if q == 0: [M.tube(m, [(x, -.245 - .05, .47), (x * .95, -.325 - .03, .78)], .008, 6) for x in (-.12, -.06, 0, .06, .12)]
def pingpong(M):
    """桌球桌"""
    q = Q(); M.stack('table_blue', [(rect(-1.37, 1.37, -.7625, .7625, .01), .735), (rect(-1.37, 1.37, -.7625, .7625, .01), .760)]); M.box('white_clean', -1.37, 1.37, -.006, .006, .760, .7625, 'd')
    for a in ((-1.37, 1.37, -.7625, -.7425), (-1.37, 1.37, .7425, .7625), (-1.37, -1.35, -.7425, .7425), (1.35, 1.37, -.7425, .7425)): M.box('white_clean', *a, .760, .7625, 'd')
    net(M, (0, -.91, .765), (0, .91, .765), (0, .91, .912), (0, -.91, .912), .03); M.box('white_clean', -.004, .004, -.915, .915, .905, .918); [M.tube('steel_dark', [(0, s * .915, .70), (0, s * .915, .918)], .012, 8) for s in (-1, 1)]
    for x in (-1.0, -.35, .35, 1.0):
        for y in (-.6, .6): M.tube('steel_dark', [(x, y, .735), (x * 1.03, y, .07)], .019, 10); (lathe_x(M, x * 1.03, y) if q == 0 else None)
        M.tube('steel_dark', [(x, -.6, .30), (x, .6, .30)], .014, 8)
    for y in (-.62, .62): M.box('steel_dark', -1.30, 1.30, y - .015, y + .015, .685, .735)
def lathe_x(M, x, y): X = M.X; M.X = X @ Matrix.Translation((x, y, .035)); lathe(M, 'black', [(.022, -.014), (.032, -.014), (.035, 0), (.032, .014), (.0, .014)], 14); M.X = X
def hall_props(M):
    """散落的器材：羽球網、水桶、保護墊、折疊桌"""
    q = Q()
    for cx, cy in NETS: net(M, (cx, cy - 3.05, .79), (cx, cy + 3.05, .79), (cx, cy + 3.05, 1.53), (cx, cy - 3.05, 1.53), .028); M.box('white_clean', cx - .006, cx + .006, cy - 3.05, cy + 3.05, 1.47, 1.55); M.tube('white_clean', [(cx, cy - 3.05, .79), (cx, cy + 3.05, .79)], .005, 6)
    for x, y, m in ((-50.6, 36.0, 'chair_red'), (-50.5, 36.9, 'mat_blue'), (-55.8, 50.6, 'chair_red'), (-55.6, 51.7, 'cone')): St.bucket(M, x, y, .21, .52, m)
    for i, (x, y, r) in enumerate(((-57.0, 36.6, .1), (-56.8, 36.7, .12), (-57.1, 36.5, .05))): M.X = at_yaw(x, y, i * .16, r); M.stack('mat_blue', [(rect(-.9, .9, -.6, .6, .04), 0), (rect(-.92, .92, -.62, .62, .04), .03), (rect(-.92, .92, -.62, .62, .04), .12), (rect(-.9, .9, -.6, .6, .04), .15)]); M.X = Matrix()
    for x in (-28.0, -26.4):                                                     # 灰藍配重（照片左前方）
        M.X = at_yaw(x, 35.2, 0, .3); M.stack('mat_blue', [(rect(-.36, .36, -.22, .22, .06), 0), (rect(-.38, .38, -.24, .24, .06), .04), (rect(-.30, .30, -.17, .17, .06), .17), (rect(-.27, .27, -.14, .14, .06), .19)]); M.tube('steel', [(0, 0, .15), (0, 0, 1.55)], .022, 12); M.X = Matrix()
NETS = [BADM[0], BADM[4], BADM[5]]

# ============ 球場設施 ============
def hoop(M):
    """籃球架（「花壇後方…」中景）：綠色立柱、藍色桁架懸臂、透明壓克力籃板。立柱在原點，籃框朝 -Y"""
    q = Q(); m = 'hoop_blue'; M.tube('hoop_green', [(0, 0, 0), (0, 0, 3.15)], .10, 18); M.box('hoop_green', -.22, .22, -.22, .22, 0, .03); D = 1.55; zb = 2.90
    for s in (-1, 1):                                                            # 兩片桁架
        x = s * .26; A = [(x * .35, .12, 2.25), (x, -D + .10, zb + .06)]; B = [(x * .35, .12, 3.10), (x, -D + .10, zb + .78)]; M.tube(m, A, .030, 10); M.tube(m, B, .030, 10); M.tube(m, [B[0], (x * .5, .95, 2.65), A[0]], .026, 10)
        for i in range((5, 3, 0)[q]): n = (5, 3, 0)[q]; t0, t1 = i / n, (i + 1) / n; p = V(A[0]).lerp(V(A[1]), t0); r_ = V(B[0]).lerp(V(B[1]), (t0 + t1) / 2); w = V(A[0]).lerp(V(A[1]), t1); M.tube(m, [p, r_, w], .017, 8)
    for y, z in ((-D + .10, zb + .06), (-D + .10, zb + .78), (-.8, 2.86)): M.tube(m, [(-.26, y, z), (.26, y, z)], .022, 9)
    if q < 2:
        for z in (2.25, 3.05): M.tube(m, [(0, 0, z - .05), (0, 0, z + .05)], .118, 18)
    board(M, -D, 'acrylic', 'white_clean'); rim(M, -D, zb + .05)
def board(M, y, face, frame):
    """籃板 1.8 x 1.05 m，下緣 2.90 m"""
    q = Q(); z0, z1 = 2.90, 3.95; M.X = Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1))); M.stack(face, [(rect(-.9, .9, z0, z1, .05), .004), (rect(-.9, .9, z0, z1, .05), .033)]); M.X = Matrix(); f = y - .037
    for a, b, c, d in ((-.9, .9, z0, z0 + .05), (-.9, .9, z1 - .05, z1), (-.9, -.85, z0 + .05, z1 - .05), (.85, .9, z0 + .05, z1 - .05)): M.box(frame, a, b, f - .012, f, c, d); M.box(frame, a, b, y, y + .02, c, d)
    c_ = 'red' if frame != 'white_clean' else 'white_clean'
    for a, b, c, d in ((-.295, .295, 3.05, 3.10), (-.295, .295, 3.45, 3.50), (-.295, -.245, 3.10, 3.45), (.245, .295, 3.10, 3.45)): M.box(c_, a, b, f - .008, f, c, d)
def rim(M, y, z):
    q = Q(); c = y - .037 - .15 - .225; M.tube('cone', [(.229 * cos(2 * pi * i / 28), c + .229 * sin(2 * pi * i / 28), z + .10) for i in range(29)], .010, 9, cap=False); M.box('cone', -.09, .09, y - .20, y - .033, z + .052, z + .112)
    if q == 2: return
    n = (12, 8)[q]; R_ = (.225, .19, .155, .135, .13); P = lambda k, i: (R_[i] * cos(2 * pi * (k + .5 * (i % 2)) / n), c + R_[i] * sin(2 * pi * (k + .5 * (i % 2)) / n), z + .085 - .105 * i)
    for i in range(4):
        for k in range(n):
            for e in (0, 1 if i % 2 else -1): M.tube('white_clean', [P(k, i), P(k + e, i + 1)], .0045, 3, cap=False, raw=True)
def hoop_pad(M):
    """排球場旁的籃球架：單柱包防撞墊（下綠上藍）、白色籃板黑框"""
    q = Q(); M.tube('hoop_blue', [(0, 0, 0), (0, 0, 3.35)], .085, 18); M.tube('hoop_green', [(0, 0, .02), (0, 0, 1.42)], .17, 26); M.tube('hoop_blue', [(0, 0, 1.44), (0, 0, 2.35)], .155, 26)
    for z in (1.43,): M.tube('white_clean', [(0, 0, z - .012), (0, 0, z + .012)], .173, 22)
    M.tube('hoop_blue', St.cat([(0, 0, 3.30), (0, -.18, 3.42), (0, -.62, 3.45)], 4), .055, 12); M.tube('hoop_blue', [(0, 0, 2.62), (0, -.60, 3.05)], .040, 12)
    for x in (-.55, .55): M.tube('hoop_blue', [(0, -.30, 3.42), (x, -.62, 3.72)], .018, 8); M.tube('hoop_blue', [(0, -.30, 3.10), (x, -.62, 3.05)], .018, 8)
    M.box('hoop_blue', -.60, .60, -.66, -.62, 3.02, 3.07); M.box('hoop_blue', -.60, .60, -.66, -.62, 3.70, 3.75); board(M, -.66, 'white_clean', 'black'); rim(M, -.66, 2.95)
    if q == 0:
        for z in (.35, .75, 1.15): M.tube('black', [(0, 0, z), (0, 0, z + .035)], .173, 26); M.box('steel', .165, .19, -.03, .03, z - .005, z + .04)
        M.cyl('steel', 0, 0, 0, .02, .24, seg=20)
def vpost(M):
    """排球柱：藍色立柱與防撞墊"""
    q = Q(); M.tube('hoop_blue', [(0, 0, 0), (0, 0, 2.55)], .05, 18); M.tube('hoop_blue', [(0, 0, .06), (0, 0, 1.95)], .135, 28); M.cyl('steel', 0, 0, 0, .02, .20, seg=24)
    for z in (.4, .95, 1.5): M.tube('black', [(0, 0, z), (0, 0, z + .04)], .138, 28)
    M.tube('steel', [(0, 0, 2.55), (0, 0, 2.59)], .060, 18)
    if q == 0: M.box('steel', .045, .12, -.04, .04, 2.05, 2.22); M.tube('steel', [(.12, 0, 2.14), (.17, 0, 2.14), (.17, 0, 2.02)], .010, 10); M.tube('black', [(.17, 0, 2.03), (.17, 0, 1.95)], .016, 10); M.tube('steel', [(-.06, 0, 2.44), (.06, 0, 2.44)], .016, 12)
def vnet(M):
    """排球網：網帶、網身、標誌桿；中心在原點，沿 X"""
    q = Q(); z0, z1, w = 1.43, 2.43, 4.75; sag = lambda x: -.035 * (1 - (x / 5.2) ** 2); n = (16, 6, 2)[q]; P = [mix(-w, w, i / n) for i in range(n + 1)]
    for a, b in zip(P, P[1:]):
        u = lambda x: (x + w) / .4; M.face('net', [(a, 0, z0 + sag(a)), (b, 0, z0 + sag(b)), (b, 0, z1 + sag(b)), (a, 0, z1 + sag(a))], [(u(a), 0), (u(b), 0), (u(b), 2.5), (u(a), 2.5)])
        for h0, h1 in ((z1 - .07, z1), (z0, z0 + .05)):
            for s in (-1, 1): f = [(a, s * .004, h0 + sag(a)), (b, s * .004, h0 + sag(b)), (b, s * .004, h1 + sag(b)), (a, s * .004, h1 + sag(a))]; M.face('white_clean', f if s < 0 else f[::-1])
    for h in (z1, z0): M.tube('steel', [(x, 0, h + sag(x)) for x in [-5.15] + P + [5.15]], .004, 5, cap=False)
    for x in (-4.5, 4.5):
        for i in range(9 if q == 0 else 1): k = 9 if q == 0 else 1; M.tube('red' if i % 2 else 'white_clean', [(x, .012, z0 + 1.8 * i / k), (x, .012, z0 + 1.8 * (i + 1) / k)], .006, 7)
        for s in (-1, 1): M.box('white_clean', x - .03, x + .03, s * .006 - .002, s * .006 + .002, z0, z1)
def flood(M):
    """球場高燈（「田徑場全景」前景）：兩節式鋼管、圓形燈頭"""
    q = Q(); M.cyl('concrete', 0, 0, 0, .12, .24, seg=20); M.tube('gym_grey', [(0, 0, .1), (0, 0, 4.6)], .085, 22); M.tube('gym_grey', [(0, 0, 4.6), (0, 0, 4.68), (0, 0, 9.6)], .06, 20, rs=[.092, .062, .048]); lathe_up(M, 'pl_silver', [(0, 9.62), (.05, 9.62), (.07, 9.72), (.20, 9.80), (.24, 9.92), (.22, 10.05), (.12, 10.16), (0, 10.20)], (40, 16, 8)[q]); lathe_up(M, 'lamp', [(0, 9.72), (.19, 9.79)], (32, 12, 6)[q])
    if q == 0:
        for a in range(6): t = a * pi / 3; M.tube('steel', [(.16 * cos(t), .16 * sin(t), .11), (.16 * cos(t), .16 * sin(t), .17)], .013, 8)
        M.cyl('gym_grey', 0, 0, .12, .14, .20, seg=24); M.box('steel_dark', -.05, .05, -.095, -.08, .7, 1.0); [M.tube('steel', [(0, 0, z), (0, 0, z + .03)], .094, 24) for z in (1.6, 3.1, 4.54)]
def bench(M):
    """球場邊的磨石子長椅：三條椅面、混凝土腳座與固定螺栓"""
    q = Q()
    for y in (-.155, 0, .155):
        P = lambda d, z: ([(-.92 + .07 + (.07 - d) * cos(t), y + (.07 - d) * sin(t)) for t in [pi / 2 + pi * i / 8 for i in range(9)]] + [(.92 - .07 + (.07 - d) * cos(t), y + (.07 - d) * sin(t)) for t in [-pi / 2 + pi * i / 8 for i in range(9)]], z) if q == 0 else (rect(-.92 + d, .92 - d, y - .07 + d, y + .07 - d), z)
        M.stack('aggregate', [P(.012, .40), P(0, .412), P(0, .462), P(.012, .474)])
    for x in (-.62, .62):
        M.stack('concrete', [(rect(x - .15, x + .15, -.19, .19, .03), 0), (rect(x - .15, x + .15, -.19, .19, .03), .05), (rect(x - .10, x + .10, -.14, .14, .03), .10), (rect(x - .10, x + .10, -.14, .14, .03), .32), (rect(x - .14, x + .14, -.22, .22, .03), .37), (rect(x - .14, x + .14, -.22, .22, .03), .40)])
        if q == 0: [M.cyl('steel', x, y, .474, .479, .013, seg=12) for y in (-.155, 0, .155)]

# ============ 西側校舍（「操場空拍1、2」與空拍圖） ============
CL = 6.5                                                                         # 教學區地坪，比車道高 1.4 m
def hip(M, x0, x1, y0, y1, z, rise, ov=.8, m='roof_slate', sp=.50, seg=2.0):
    """四坡屋頂：白色簷口、筒瓦與脊瓦"""
    P = off(rect(x0, x1, y0, y1), ov); M.stack('white_clean', [(P, z - .28), (off(P, .06), z - .06), (off(P, .06), z)], True); a, b, c, d = [(*p, z + .02) for p in P]; ym, xm = (y0 + y1) / 2, (x0 + x1) / 2; w, h = (P[1][0] - P[0][0]) / 2, (P[2][1] - P[1][1]) / 2
    if w >= h: r, s = (P[0][0] + h, ym, z + rise), (P[1][0] - h, ym, z + rise); F = ([a, b, s, r], [b, c, s, s], [c, d, r, s], [d, a, r, r])
    else: r, s = (xm, P[0][1] + w, z + rise), (xm, P[2][1] - w, z + rise); F = ([a, b, r, r], [b, c, s, r], [c, d, s, s], [d, a, r, s])
    for f in F: roof_face(M, f, sp, .085, True, seg, m)
    if (V(r) - V(s)).length > .1: M.tube(m, [r, s], .13, 9)
    for p, q in ((a, r), (b, s if w >= h else r), (c, s), (d, r if w >= h else s)): M.tube(m, [p, q], .11, 8)
def bays(M, a, b, z0, nf, n, fh=3.6, brick=True):
    """教室立面：白色柱樑格，格內兩扇深色窗夾一片紅磚（牆面內縮 0.4 m）"""
    L = M.edge(a, b); w = L / n; q = Q(); T = z0 + nf * fh
    for f in range(nf + 1): z = z0 + f * fh; M.box('wall_white', 0, L, 0, .42, z - .38 if f else z - .5, (z + .92) if f < nf else z + .02, 'b'); (M.box('white_clean', -.02, L + .02, -.06, 0, z + .92, z + .99, 'b') if f < nf and q < 2 else None)
    for i in range(n + 1): x = min(L - .25, max(.25, i * w)); M.box('wall_white', x - .25, x + .25, -.16, .42, z0 - .5, T, 'bt')
    for f in range(nf):
        z = z0 + f * fh
        for i in range(n):
            x0, x1 = i * w + .27, (i + 1) * w - .27; k = (x1 - x0) * .30
            if brick: M.box('brick_bldg', x0 + k, x1 - k, .26, .42, z + .92, z + fh - .38, 'btd'); window(M, x0, x0 + k, z + .95, z + fh - .40, 1, 2, .39, 'win_dark', None); window(M, x1 - k, x1, z + .95, z + fh - .40, 1, 2, .39, 'win_dark', None)
            else: window(M, x0, x1, z + .95, z + fh - .40, 4, 2, .39, None, None)
            if q == 0 and (i * 5 + f * 3) % 4 == 0: M.box('ac_white', x0 + k + .1, x0 + k + .85, -.02, .26, z + 1.05, z + 1.55); M.box('steel_dark', x0 + k + .05, x0 + k + .90, -.05, .26, z + .99, z + 1.04)
    for i in range(0, n + 1, 2): pipe(M, min(L - .12, max(.12, i * w + .34)), z0 - 3.4, T, -.02, 'white_clean', .05)
def blank(M, a, b, z0, z1):
    """白色山牆：水漬分縫與雨水管"""
    L = M.edge(a, b); M.box('wall_white', 0, L, 0, .42, z0, z1)
    if Q() < 2:
        for z in (z1 - 1.5, z1 - 2.6): M.box('gym_grey', 0, L, -.035, 0, z, z + .09, 'b')
        for f in range(1, 5): M.box('gym_grey', .02, L - .4, -.010, 0, z0 + f * 3.6 + .30, z0 + f * 3.6 + .33, 'b')
        pipe(M, L - .3, z0, z1, 0, 'white_clean', .05)
    return L
NW_, BAR, SW_, AH, AL_ = (22.3, 39.6, 72.6, 81.4), (22.3, 33.0, 81.4, 98.3), (22.3, 45.4, 98.3, 110.0), (17.6, 32.0, 110.0, 118.4), (32.0, 41.0, 110.0, 118.4)
TWR, PORT = (21.3, 27.7, 104.6, 111.0), (102.6, 107.4, 112.2)                    # 塔樓；附屬樓架空入口的柱
def campus_l(M):
    """五層 L 形教學大樓：綠瓦斜屋頂、架空一樓、紅磚白框立面、東南角塔樓"""
    q = Q(); F, H1 = 3.6, 18.0; c = lambda r: rect(*r); inn = lambda r, d=.4: off(rect(*r), -d)
    for r, z in ((NW_, -3), (SW_, -3), (BAR, F - .5)): M.stack('wall_white', [(inn(r), z), (inn(r), H1)])
    N, B, W = c(NW_), c(BAR), c(SW_)
    L = blank(M, N[0], N[1], -3, H1 + .6)                                        # 北端山牆：三層橫窗、中央一列窗與百葉
    for f in (1, 2, 3): window(M, .8, 3.2, f * F + 1.95, f * F + 2.55, 5, 1, 0, 'win_dark', 'gym_grey')
    for f in (0, 1, 2, 3): window(M, 8.2, 9.7, f * F + .95, f * F + 2.75, 2, 2, 0, 'win_dark', 'gym_grey'); (M.box('louvre', 9.75, 10.5, -.10, 0, f * F + .95, f * F + 2.75, 'b') if f < 3 else None)
    for f in (1, 3): window(M, 13.6, 15.6, f * F + .55, f * F + 1.15, 4, 1, 0, 'win_dark', 'gym_grey')
    M.box('wall_white', 11.0, 13.2, -.85, 0, 4 * F - .3, 5 * F - .6); M.box('gym_grey', 10.95, 13.25, -.9, 0, 4 * F - .42, 4 * F - .3); M.face('shutter', [(11.2, -.856, 4 * F + .3), (12.7, -.856, 4 * F + .3), (12.7, -.856, 4 * F + 2.3), (11.2, -.856, 4 * F + 2.3)])
    L = blank(M, N[1], N[2], -3, H1 + .6)                                        # 西端塔樓：一列窗，窗下橘紅磚
    for f in range(5): window(M, 5.7, 6.9, f * F + 1.0, f * F + 2.7, 1, 2, 0, 'win_dark', None); (M.box('brick_bldg', 5.7, 6.9, -.05, 0, f * F + .25, f * F + .98, 'b') if f else None)
    M.box('gym_grey', 3.6, 3.7, -.05, 0, H1 - 2.0, H1 - .9, 'b') if q < 2 else None
    bays(M, N[2], (BAR[1], NW_[3]), F, 4, 2); bays(M, (BAR[1], BAR[2]), (BAR[1], BAR[3]), F, 4, 4); bays(M, (BAR[1], SW_[2]), (SW_[1], SW_[2]), F, 4, 3)
    bays(M, (22.3, 104.0), (22.3, 81.4), F, 4, 7)                                # 東立面：七個柱間，南端緊鄰塔樓處有小陽台（「操場空拍3」）
    L = blank(M, (22.3, 81.4), (22.3, 72.6), -3, H1 + .6)
    for f in (1, 2, 3, 4):
        for x in (2.5, 6.0): window(M, x, x + 1.35, f * F + .95, f * F + 2.8, 2, 3, 0, 'win_dark', 'gym_grey')
    M.edge((22.3, 104.0), (22.3, 98.0)); z = 4 * F; M.box('wall_grey', .3, 3.3, -1.15, 0, z - .15, z, ''); M.box('tile_ochre', .3, 3.3, -1.15, -1.03, z, z + .62, 'd'); [M.box('tile_ochre', *sorted((x, x + .12)), -1.03, 0, z, z + .62, 'fbd') for x in (.3, 3.18)]
    for i in range(4 if q < 2 else 1): M.box('wall_white', .3, 3.3, -1.13, -1.08, z + .70 + i * .10, z + .74 + i * .10)
    for x in (.32, 1.77, 3.22): M.box('wall_white', x, x + .06, -1.14, -1.07, z + .62, z + 1.08, 'd')
    L = blank(M, W[1], W[2], -3, H1 + .3)                                        # 西南翼端牆：三、四樓小陽台
    for f in (2, 3, 4):
        z = f * F; window(M, 1.3, 2.9, z + .1, z + 2.5, 2, 2, 0, 'win_dark', None); M.box('wall_grey', .8, 3.5, -.85, 0, z - .15, z, ''); M.box('brick_bldg', .8, 3.5, -.85, -.72, z - 1.1, z - .15); M.box('brick_bldg', .8, 3.5, -.03, 0, z - 1.1, z - .15, 'b')
        for i in range(14 if q == 0 else 0): M.box('steel_dark', .82 + i * .2, .85 + i * .2, -.80, -.77, z, z + .9, 'd')
        M.box('steel_dark', .8, 3.5, -.81, -.76, z + .9, z + .95) if q < 2 else None
    bays(M, W[2], (27.8, SW_[3]), F, 4, 5); L = M.edge(W[2], W[3]); M.box('wall_white', 0, L, 0, .42, -3, F - .5)                   # 南立面與北面同樣是紅磚窗格（「操場空拍3」）
    L = blank(M, W[3], (SW_[0], 104.0), -3, H1); M.X = Matrix()
    for x in (BAR[0] + .35, (BAR[0] + BAR[1]) / 2, BAR[1] - .35):                # 架空層柱列、天花、樑
        for y in rib_w(4, BAR[2], BAR[3]) : M.box('wall_white', x - .28, x + .28, y - .28, y + .28, -2, F - .49)
    if q < 2:
        for y in rib_w(4, BAR[2], BAR[3]): M.box('wall_white', BAR[0] + .4, BAR[1] - .4, y - .2, y + .2, F - .95, F - .495, 't')
    P = off(rect(22.3, BAR[1], NW_[3] - 3, SW_[2] + 3), .8); xm, z = (P[0][0] + P[1][0]) / 2, H1 + .02; e, w, a, b = P[0][0], P[1][0], P[0][1], P[2][1]; M.box('white_clean', e, w, a, b, H1 - .28, H1)
    roof_face(M, [(e, b, z), (e, a, z), (xm, a, z + 3.0), (xm, b, z + 3.0)], .50, .085, True, 2.0, 'roof_slate'); roof_face(M, [(w, a, z), (w, b, z), (xm, b, z + 3.0), (xm, a, z + 3.0)], .50, .085, True, 2.0, 'roof_slate'); M.tube('roof_slate', [(xm, a, z + 3.0), (xm, b, z + 3.0)], .13, 9)
    hip(M, *NW_, H1 + .85, 3.0); hip(M, *SW_, H1 + .42, 3.7)
    T = rect(*TWR); M.stack('wall_cream', [(T, 13.0), (T, H1 + 5.0)]); hip(M, *TWR, H1 + 5.0, 3.1, 1.1); u, v = (TWR[0] + TWR[1]) / 2, (TWR[2] + TWR[3]) / 2; M.tube('white_clean', [(u, v, H1 + 8.0), (u, v, H1 + 10.6)], .06, 8)
    for e_ in range(4):                                                          # 塔樓：上緣水平分縫，東南轉角整片玻璃與外框格柵
        L = M.edge(T[e_], T[(e_ + 1) % 4]); [M.box('peach', 0, L, -.03, 0, z, z + .10, 'b') for z in (H1 + 2.9, H1 + 3.5, H1 + 4.1)]; [M.box('peach', x, x + .28, -.05, 0, H1 + 3.0, H1 + 4.72, 'b') for x in (1.5, L - 1.78)]
        if e_ in (2, 3): lattice(M, *((L - 2.9, L) if e_ == 2 else (0, 2.9)), 14.3, 20.2, 3, 6, .16, .22 if e_ == 2 else 0, .22 if e_ == 3 else 0)
    M.X = Matrix(); annex_s(M); terrace(M)
DX, DY, DZ, NS = 13.4, (72.2, 118.36), .10, 6                                   # 平台西緣前的台階：最上階 x、南北範圍、平台高（相對 CL）、級數
def terrace(M):
    """教學大樓東側的平台與通往車道的長台階（「操場空拍3」）"""
    q = Q(); y0, y1 = DY; r, t = .25, .42; M.box('wall_grey', DX, 22.28, y0, y1, -1.9, DZ, 'd')
    for i in range(1, NS):
        a = DX - i * t; z = DZ - i * r; M.box('wall_cream', a, a + t, y0, y1, -1.9, z, 'dr')
    for i in range(NS if q < 2 else 0): a = DX - i * t; M.box('granite_grey', a - .025, a + .06, y0 + .01, y1 - .01, DZ - i * r - .05, DZ - i * r + .006, 'rd')      # 止滑石條
    for y in rib_w(17, y0, y1) if q < 2 else (): M.box('granite_grey', DX + .4, 17.5, y - .06, y + .06, DZ, DZ + .006, 'dfb')                  # 鋪面分縫
    for a, b in ((y0 - .28, y0 - .01), (y1 + .05, y1 + .32)):                   # 兩端奶油色矮牆，隨台階斜下
        P = [(DX - NS * t - .1, -1.9), (17.55, -1.9), (17.55, DZ + .42), (DX, DZ + .42), (DX - NS * t - .1, -1.05)]; f, g = [[(x, y, z) for x, z in P] for y in (a, b)]
        M.face('wall_cream', f); M.face('wall_cream', g[::-1]); [M.face('wall_cream', [f[(i + 1) % 5], f[i], g[i], g[(i + 1) % 5]]) for i in range(1, 5)]
def lattice(M, x0, x1, z0, z1, nx, nz, d, e0=0, e1=0):
    """玻璃外的灰綠色金屬格柵：在 M.edge 座標內，外凸 d；e0、e1 為橫桿往左右多伸出的長度"""
    q = Q(); M.face('win_dark', [(x0, -.02, z0), (x1, -.02, z0), (x1, -.02, z1), (x0, -.02, z1)])
    for i in range(nx + 1): x = mix(x0, x1 - .07, i / nx); M.box('louvre_grn', x, x + .07, -d, -.021, z0, z1, 'b')
    for i in range(nz + 1): z = mix(z0, z1 - .09, i / nz); M.box('louvre_grn', x0 - e0, x1 + e1, -d - .07, -d - .003, z, z + .09, '' if q == 0 else 'b')
def punch(M, m, x0, x1, z0, z1, holes, d=.45):
    """開洞的厚牆：正面在 y=0，洞 (x0, x1, z0, z1) 的四個側面內縮 d"""
    X = sorted({x0, x1, *(h[0] for h in holes), *(h[1] for h in holes)})
    for a, b in zip(X, X[1:]):
        z = z0
        for h in sorted((h for h in holes if h[0] <= a and h[1] >= b), key=lambda h: h[2]): M.face(m, [(a, 0, z), (b, 0, z), (b, 0, h[2]), (a, 0, h[2])]); z = h[3]
        M.face(m, [(a, 0, z), (b, 0, z), (b, 0, z1), (a, 0, z1)])
    for a, b, s, t in holes: M.face(m, [(a, 0, s), (a, d, s), (a, d, t), (a, 0, t)]); M.face(m, [(b, d, s), (b, 0, s), (b, 0, t), (b, d, t)]); M.face('wall_white', [(a, 0, s), (b, 0, s), (b, d, s), (a, d, s)]); M.face(m, [(a, d, t), (b, d, t), (b, 0, t), (a, 0, t)])
def ac(M, x, z, d):
    """窗邊冷氣室外機：機身、風扇罩、角鐵架"""
    q = Q(); M.box('ac_white', x, x + .80, d - .34, d - .02, z, z + .56, 'b')
    if q == 0: [M.tube('steel_dark', [(x + .30, d - .345, z + .28), (x + .30, d - .352, z + .28)], r, 14, cap=r < .1) for r in (.23, .07)]; [M.box('steel_dark', x + .08, x + .52, d - .356, d - .35, z + .10 + i * .06, z + .11 + i * .06, 'b') for i in range(7)]
    if q < 2: M.box('steel_dark', x - .03, x + .83, d - .37, d, z - .05, z - .004, 'b')
def slab(M, x0, x1, y0, y1, z, skip): M.box('wall_grey', x0, x1, y0, y1, z, z + .22, skip)
def annex_s(M):
    """南側附屬樓（「操場空拍3」；平面依衛星空拍圖）：土黃磁磚、兩層連窗的內凹窗洞、東面格柵與架空入口；西段較低。招牌小字照片看不清，未做"""
    q = Q(); x0, x1, y0, y1 = AH; H, S_, o = 13.1, 7.3, 'tile_ochre'; ex, ey = 22.3, 100.0
    L = M.edge((x1, y1), (x0, y1)); C = [(1.0, 2.8), (4.1, 5.9), (7.2, 9.0)]; G = [(.6, 2.9), (3.8, 6.2), (7.0, 9.4)]; d = .45                          # 南面
    punch(M, o, 0, L, -3, H, [(a, b, 4.6, 10.7) for a, b in C] + [(a, b, .5, 3.2) for a, b in G] + [(11.0, 12.2, 1.4, 8.2)], d)
    for i, (a, b) in enumerate(C):
        window(M, a, b, 8.7, 10.7, 3, 2, d, None, None); window(M, a, b, 4.6, 6.6, 3, 2, d, None, None); M.box('wall_white', a, b, d - .10, d, 6.6, 8.7, 'blr'); ac(M, a + .06, 8.8 if i == 2 else 4.7, d); ac(M, a + .92, 8.8, d) if i == 2 else None
    for a, b in G: window(M, a, b, .5, 3.2, 4, 2, d, 'win_dark', None); M.box('gym_grey', a - .1, b + .1, -.30, 0, 3.22, 3.36, 'b')
    window(M, 11.0, 12.2, 5.6, 8.2, 1, 3, d, 'win_dark', None); M.box('wall_white', 11.0, 12.2, d - .08, d, 3.6, 5.6, 'blr'); window(M, 11.0, 12.2, 1.4, 3.6, 1, 3, d, 'win_dark', None); pipe(M, .25, -3, H - .3, 0, 'white_clean', .06); pipe(M, 10.2, -3, H - .8, 0, 'white_clean', .06)
    L = M.edge((x0, y1), (x0, ey)); M.face(o, [(0, 0, S_), (L, 0, S_), (L, 0, H), (0, 0, H)]); M.face(o, [(0, 0, -3), (1.3, 0, -3), (1.3, 0, S_), (0, 0, S_)])          # 東面：上層格柵帶，南端一條落到地面
    lattice(M, .0, 1.3, DZ + .08, S_ + .3, 2, 16 if q == 0 else 8, .30, .22); lattice(M, 1.3, L - 1.6, S_ + .3, 10.9, 14, 8 if q == 0 else 5, .30); lattice(M, .0, 1.3, S_ + .3, 10.9, 2, 8 if q == 0 else 5, .30, .22)
    L = M.edge((x0, ey), (ex, ey)); M.face(o, [(0, 0, S_), (L, 0, S_), (L, 0, H), (0, 0, H)])
    M.X = Matrix(); xi, yi, yj = x0 + 3.2, y1 - 1.3, ey + 2                      # 架空入口：退縮的牆、玻璃門、柱、天花
    for a, b in (((x0, yi), (xi, yi)), ((xi, yj), (ex, yj))): L = M.edge(b, a) if a[1] == yi else M.edge(a, b); M.face(o, [(0, 0, -3), (L, 0, -3), (L, 0, S_), (0, 0, S_)])
    L = M.edge((xi, yi), (xi, yj)); D = [(1.0, 3.6, .9, 5.6), (4.8, 8.2, -1.6, 2.6), (4.8, 8.2, 3.2, 5.6), (9.4, 12.6, .9, 5.6)]; punch(M, 'wall_cream', 0, L, -3, S_, D, .3)
    for a, b, s, t in D: window(M, a, b, s, t, 4 if b - a > 3 else 3, 3 if t - s > 3 else 2, .3, 'win_dark', None)
    M.X = Matrix(); M.face('wall_white', [(x0, y1, S_), (ex, y1, S_), (ex, ey, S_), (x0, ey, S_)])
    for y in PORT: M.box('wall_white', x0 + .15, x0 + .65, y - .25, y + .25, -3, S_, 'td')
    for y in rib_w(4, ey + 1, yi) if q < 2 else (): M.box('white_clean', x0 + 1.2, x0 + 2.4, y - .10, y + .10, S_ - .08, S_ - .003, 't')
    M.box('canopy_red', x0 + .2, 22.28, 96.4, ey - .02, 4.7, 4.95); [M.tube('steel', [(x0 + .5, y, 4.95), (22.28, y, 6.6)], .025, 8) for y in (97.0, 99.4)] if q < 2 else None
    L = M.edge((x1, y0), (x1, y1)); punch(M, o, 0, L, -3, H, [(a, a + 1.7, 8.8, 10.7) for a in (1.4, 5.0)], .3); [window(M, a, a + 1.7, 8.8, 10.7, 3, 2, .3, None, None) for a in (1.4, 5.0)]
    M.X = Matrix(); slab(M, x0 - .9, x1 + .7, y0, y1 + .9, H, 'f'); slab(M, x0 - .9, 22.28, ey - .9, y0, H, 'b')
    for x in rib_w(6, x0, x1): M.box(o, x - .10, x + .10, y1 - .02, y1 + .75, H - .34, H - .002, 'ft')
    for y in rib_w(7, ey, y1): M.box(o, x0 - .75, x0 + .02, y - .10, y + .10, H - .34, H - .002, 'rt')
    if q < 2:                                                                    # 屋頂：設備基座、冷氣、通風管
        for x, y in ((24.4, 114.6), (26.0, 114.6), (29.4, 113.0)): M.box('wall_white', x - .6, x + .6, y - .45, y + .45, H + .22, H + .45, 'd'); M.box('ac_white', x - .5, x + .5, y - .2, y + .2, H + .45, H + 1.35, 'd')
        for x, y in ((19.6, 116.8), (30.6, 116.4)): M.tube('steel', [(x, y, H + .2), (x, y, H + 1.2)], .09, 10); M.tube('steel', [(x, y, H + 1.2), (x, y, H + 1.32)], .20, 10)
    x0, x1, y0, y1 = AL_; H = 7.4                                                # 西段：兩層，屋頂有混凝土棚架
    L = M.edge((x1, y1), (x0, y1)); C = [(a, a + 2.0) for a in (.9, 3.7, 6.4)]; punch(M, o, 0, L, -3, H, [(a, b, z, z + 2.1) for a, b in C for z in (.8, 4.5)], .4); [window(M, a, b, z, z + 2.1, 3, 2, .4, None, None) for a, b in C for z in (.8, 4.5)]; ac(M, 1.0, .9, .4); ac(M, 6.5, 4.6, .4)
    L = M.edge((x1, y0), (x1, y1)); C = [(a, a + 1.6) for a in (1.2, 5.2)]; punch(M, o, 0, L, -3, H, [(a, b, z, z + 1.7) for a, b in C for z in (1.0, 4.6)], .3); [window(M, a, b, z, z + 1.7, 3, 2, .3, None, None) for a, b in C for z in (1.0, 4.6)]; pipe(M, .3, -3, H, 0, 'white_clean', .06)
    M.X = Matrix(); slab(M, x0 + .02, x1 + .7, y0, y1 + .7, H, 'fl'); P = off(rect(x0 + .02, x1, y0 + .02, y1), -.02); M.stack('wall_white', [(P, H + .22), (P, H + 1.1), (off(P, -.18), H + 1.1), (off(P, -.18), H + .23)], False)
    for y in rib_w(4, 110.5, 117.9): M.box('wall_grey', x0 + .4, x1 - .4, y - .12, y + .12, 9.9, 10.2)
    for x in (x0 + .7, (x0 + x1) / 2, x1 - .7): M.box('wall_grey', x - .12, x + .12, 110.5, 117.9, 10.2, 10.45); [M.box('wall_grey', x - .12, x + .12, y - .12, y + .12, H + .2, 9.9, 'td') for y in (111.6, 116.8)]
ROWS = ((19.6, 54.0), (78.2, 110.0))                                             # 前排校舍東、西兩段，中間是停車空地
def campus_row(M):
    """前排三層校舍：北側走廊與綠瓦雨庇、浪板屋頂、屋緣一圈短柱欄杆（「操場空拍1」左下）"""
    q = Q(); y0, y1, F, H1 = 59.4, 71.4, 3.5, 10.5
    for k, (x0, x1) in enumerate(ROWS):
        P = rect(x0, x1, y0, y1); I = rect(x0, x1, y0 + 2.2, y1); M.stack('wall_cream', [(I, -4), (I, H1)]); M.box('concrete', x0, x1, y0, y0 + 2.2, -4, 0, 'd'); nb = round((x1 - x0) / 4.3); L = M.edge(P[0], P[1]); w = L / nb
        for f in range(3):
            z = f * F; M.box('wall_white', 0, L, 0, 2.2, z + F - .35, z + F, 'b'); M.box('wall_white', 0, L, 0, .14, z + .95, z + 1.08); M.box('wall_white', 0, L, 0, .14, z, z + .14)
            n = (nb * 14, nb * 9, 0)[q]; [M.box('wall_white', (i + .5) * L / n - .07, (i + .5) * L / n + .07, .03, .11, z + .14, z + .95, 'td') for i in range(n)]
            if q == 2: M.face('wall_white', [(0, .07, z + .14), (L, .07, z + .14), (L, .07, z + .95), (0, .07, z + .95)])
            for i in range(nb + 1): x = min(L - .2, max(.2, i * w)); M.box('wall_white', x - .2, x + .2, .15, .55, z, z + F - .35, 'td')
            for i in range(nb): x = i * w; window(M, x + .9, x + w - 1.3, z + 1.0, z + 2.6, 4, 2, 2.2, None, None); M.box('wood' if f % 2 else 'pl_blue', x + w - 1.15, x + w - .3, 2.14, 2.2, z, z + 2.2, 'bd')
            roof_face(M, [(-.2, -.75, z + F - .22), (L + .2, -.75, z + F - .22), (L + .2, 0, z + F + .16), (-.2, 0, z + F + .16)], .42, .08, True, .8)
        for e in (1, 2, 3):
            L = M.edge(P[e], P[(e + 1) % 4]); n = max(2, int(L // 4.3)); w = L / n
            for f in range(3):
                z = f * F; M.box('wall_white', 0, L, -.12, 0, z + F - .3, z + F - .02, 'b')
                for i in range(n):
                    x = i * w
                    if e == 2 or 0 < i < n - 1 or f: window(M, x + .7, x + w - .7, z + 1.0, z + 2.6, 5, 2, 0, None, None); M.box('brick_bldg', x + .35, x + w - .35, -.05, 0, z + .1, z + .92, 'b')
            for i in range(n + 1): x = min(L - .15, max(.15, i * w)); M.box('wall_white', x - .15, x + .15, -.2, 0, -4, H1, 'bt')
        M.X = Matrix(); O = off(P, .25); M.stack('wall_white', [(O, H1 - .02), (O, H1 + .22)]); mt = 'gym_teal' if k == 0 else 'metal_cream'; ym = (y0 + y1) / 2 + .6
        for A in ([(x1 - .5, y1 - .35, H1 + .35), (x0 + .5, y1 - .35, H1 + .35), (x0 + .5, ym, H1 + 1.7), (x1 - .5, ym, H1 + 1.7)], [(x0 + .5, y0 + .5, H1 + .35), (x1 - .5, y0 + .5, H1 + .35), (x1 - .5, ym, H1 + 1.7), (x0 + .5, ym, H1 + 1.7)]): corr(M, mt, A, .42, .022)
        for x in (x0 + .5, x1 - .5): f = [(x, y0 + .5, H1 + .2), (x, y1 - .35, H1 + .2), (x, y1 - .35, H1 + .35), (x, ym, H1 + 1.7), (x, y0 + .5, H1 + .35)]; M.face(mt, f if x > (x0 + x1) / 2 else f[::-1])
        for e in range(4):                                                      # 屋緣短柱欄杆
            L = M.edge(O[e], O[(e + 1) % 4]); n = max(3, int(L / 1.5)); [M.box('wall_white', i * L / n - .07 + (.09 if i == 0 else -.09 if i == n else 0), i * L / n + .07 + (.09 if i == 0 else -.09 if i == n else 0), .04, .20, H1 + .22, H1 + .95, 'd') for i in range(n + 1)]; M.box('wall_white', 0, L, .02, .22, H1 + .95, H1 + 1.07); (M.box('wall_white', 0, L, .08, .16, H1 + .55, H1 + .62) if q < 2 else None)
        M.X = Matrix()
def school(M, x0, x1, y0, y1, nf, m, roof, lift, fh=3.5, panel=None, ends='metal_cream'):
    """其他校舍：窗列立面加屋頂。roof：solar=太陽能板雙坡、metal=淺藍浪板、flat=女兒牆平頂"""
    q = Q(); M.lift = lift; P = rect(x0, x1, y0, y1); H1 = nf * fh; M.stack(m, [(P, -7), (P, H1)])
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4]); n = max(2, int(L // 3.9)); w = L / n
        for f in range(nf):
            z = f * fh; M.box('wall_white', -.05, L + .05, -.18, 0, z + fh - .3, z + fh - .02)
            for i in range(n):
                x = i * w; window(M, x + .6, x + w - .6, z + 1.0, z + 2.65, 4 if q < 2 else 2, 2, 0, None, None)
                if q == 0 and (i * 3 + f * 5 + e) % 4 == 0: M.box('ac_white', x + w - 1.5, x + w - .75, -.62, -.18, z + .30, z + .82); M.cyl('mat_dark', x + w - 1.25, -.625, z + .40, z + .41, .01, seg=8); M.box('steel_dark', x + w - 1.55, x + w - .7, -.64, 0, z + .24, z + .29); M.tube('white_clean', [(x + w - .72, -.25, z + .5), (x + w - .66, -.12, z + .5), (x + w - .66, -.08, z - .6)], .022, 7)
                if q == 0:                                                       # 一樓白鐵窗、樓上窗台
                    if f == 0: [M.box('white', x + .6 + k * .16, x + .62 + k * .16, -.13, -.115, z + 1.0, z + 2.65, 'td') for k in range(int((w - 1.2) / .16) + 1)]; [M.box('white', x + .55, x + w - .55, -.14, -.11, z + h, z + h + .025) for h in (1.05, 1.8, 2.6)]
                    else: M.box('gym_grey', x + .5, x + w - .5, -.17, 0, z + .92, z + .98, 'b')
                if panel and q < 2: M.box(panel, x + .5, x + w - .5, -.04, 0, z + .15, z + .92, 'b')
        for i in range(n + 1): x = min(L - .18, max(.18, i * w)); M.box('wall_white', x - .18, x + .18, -.26, 0, -3, H1 - .3, 'bt')
    M.X = Matrix(); O = off(P, .6)
    if roof == 'flat':
        O = off(P, .3); M.stack('wall_white', [(O, H1), (O, H1 + 1.0), (off(O, -.3), H1 + 1.0), (off(O, -.3), H1 + .2)], False); M.face('concrete', [(*p, H1 + .2) for p in off(O, -.3)]); M.box('wall_white', x0 + 3, x0 + 7, (y0 + y1) / 2 - 2.5, (y0 + y1) / 2 + 2.5, H1 + .2, H1 + 3.0)
    else:
        M.stack('white_clean', [(O, H1), (O, H1 + .25)]); hm = 'gym_fblue' if roof == 'metal' else ends; lx = x1 - x0 > y1 - y0; a, b, c, d = [(*p, H1 + .27) for p in O]; z = H1 + .27 + 1.7; ym, xm = (y0 + y1) / 2, (x0 + x1) / 2; r, s = ((O[0][0] + 3, ym, z), (O[1][0] - 3, ym, z)) if lx else ((xm, O[0][1] + 3, z), (xm, O[2][1] - 3, z)); G = ([a, b, s, r], [b, c, s, s], [c, d, r, s], [d, a, r, r]) if lx else ([a, b, r, r], [b, c, s, r], [c, d, s, s], [d, a, r, s])
        for f in G: corr(M, hm, f, .7, .022) if (V(f[2]) - V(f[3])).length > .01 else M.face(hm, f[:3])
        if roof == 'solar':
            for f in ((G[0], G[2]) if lx else (G[1], G[3])):
                A, B, C, D = map(V, f); u = lambda s_, t: A.lerp(B, s_).lerp(D.lerp(C, s_), t) + V((0, 0, .10)); k = max(1, round((B - A).length / 9))
                for i in range(k): s0, s1 = .06 + .88 * i / k, .06 + .88 * (i + .96) / k; M.face('solar', [u(s0, .06), u(s1, .06), u(s1, .95), u(s0, .95)])
    M.lift = CL
def campus_west(M): school(M, 80, 95, 77.4, 114.6, 3, 'wall_white', 'solar', CL, panel='brick_bldg'); school(M, 98, 121.5, 78, 93.4, 2, 'wall_cream', 'solar', CL)
def campus_south(M):
    """田徑場西側校舍：淺藍屋頂長棟、圓弧陽台樓與相連的磚色大樓、東南側小棟"""
    school(M, 33.2, 95, 130.8, 144, 3, 'wall_cream', 'metal', 4.6, panel='brick_bldg'); school(M, 49.4, 97.8, 160.6, 176, 4, 'peach', 'flat', 2.2); school(M, 24, 45.6, 188.2, 200, 3, 'wall_white', 'solar', 1.2)
    M.lift = 2.6; round_tower(M)
def round_tower(M):
    q = Q(); cx, cy, r = 38., 171.4, 8.6; n = (48, 32, 20)[q]; H, fh = 5, 3.5; pt = lambda a, k: (cx + k * cos(a), cy + k * sin(a)); A = [2 * pi * i / n for i in range(n)]; C = [pt(a, r) for a in A]; M.stack('wall_cream', [(C, -5), (C, H * fh)])
    for f in range(H + 1):
        z = f * fh; t = .95 if f < H else .5; o = [pt(a, r + 1.55) for a in A]; i_ = [pt(a, r + 1.38) for a in A]; M.stack('wall_white', [(o, z - .24), (o, z + t), (i_, z + t), (i_, z)], False); M.face('concrete', [(*p, z + .012) for p in i_]); M.face('wall_white', [(*p, z - .24) for p in o[::-1]])
        if q < 2: M.stack('peach', [([pt(a, r + 1.60) for a in A], z - .05), ([pt(a, r + 1.60) for a in A], z + .10)])
        if f == H: break
        for i in range(n):
            a, b = A[i], A[i] + 2 * pi / n; p, s = pt(a + .02, r + .03), pt(b - .02, r + .03); M.face('win_lit' if R(0, 1) < .3 else 'win_dark', [(*p, z + 1.0), (*s, z + 1.0), (*s, z + 2.75), (*p, z + 2.75)])
            if q < 2:
                for u0, z0, z1 in ((a, 1.0, 2.75),): u, v = pt(a - .012, r + .06), pt(a + .012, r + .06); M.face('white', [(*u, z + z0), (*v, z + z0), (*v, z + z1), (*u, z + z1)])
                u, v = pt(a, r + .05), pt(b, r + .05); M.face('white', [(*u, z + 1.95), (*v, z + 1.95), (*v, z + 2.02), (*u, z + 2.02)])
            if i % 4 == 0 and q < 2: e = V(pt(a, r + 1.25)); M.tube('wall_white', [(*e, z), (*e, z + fh - .24)], .14, 8, cap=False)
    C = [pt(a, 4.6) for a in A]; o = [pt(a, 5.0) for a in A]; M.stack('peach', [(C, H * fh), (C, H * fh + 3.4)]); M.stack('wall_white', [(o, H * fh + 3.4), (o, H * fh + 3.75)])
def pergola(M):
    """球場西側的弧形花架（九重葛）"""
    q = Q(); c, r0, r1 = (31.5, 89.2), 11.2, 13.4; n = 14; A = [pi - .78 + 1.56 * i / n for i in range(n + 1)]; p = lambda a, r: (c[0] + r * cos(a), c[1] + r * sin(a)); H = 2.75
    for r in (r0, r1): M.tube('white_clean', [(*p(a, r), H) for a in A], .06, 10)
    for i, a in enumerate(A):
        u, v = p(a, r0 - .35), p(a, r1 + .35); M.tube('white_clean', [(*u, H + .10), (*v, H + .10)], .04, 8)
        if i % 2 == 0: [M.tube('white_clean', [(*p(a, r), -1.6), (*p(a, r), H)], .055, 12) for r in (r0, r1)]
    for k in range(5): r = r0 + (r1 - r0) * k / 4; M.tube('white_clean', [(*p(a, r), H + .16) for a in A], .02, 6)
    rnd = random.Random(3); N = (9000, 2600, 700)[q]; s = (.055, .10, .19)[q]                                                          # 花與葉
    for i in range(N):
        a = rnd.uniform(A[0], A[-1]); r = rnd.uniform(r0 - .5, r1 + .6); d = rnd.random() ** 2.2; z = H + .15 + rnd.uniform(0, .5) - (d * 1.5 if r > r1 - .1 or r < r0 + .1 else 0); x, y = p(a, r); e = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, .6))).normalized() * s; f = e.cross(V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 1))).normalized() * s * .7; o = V((x, y, z)); g = [o - e, o + f, o + e, o - f]; m = 'bougain' if rnd.random() < .55 else 'leafgreen'; both(M, m, g)
def tent(M):
    """活動中心南側的白色帳篷"""
    P = rect(-1.8, 1.8, -1.8, 1.8); Z = 2.3
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; f = [(*a, Z), (*b, Z), (0, 0, Z + 1.1)]; both(M, 'white_clean', f); g = [(*a, Z - .28), (*b, Z - .28), (*b, Z), (*a, Z)]; both(M, 'white_clean', g); M.tube('steel', [(*a, 0), (*a, Z)], .025, 14); M.tube('steel', [(*a, Z), (*b, Z)], .018, 10); M.tube('steel', [(*a, Z), (0, 0, Z + 1.09)], .015, 10); M.box('steel', a[0] - .07, a[0] + .07, a[1] - .07, a[1] + .07, 0, .02); M.tube('steel', [(a[0], a[1], 1.5), (a[0] * .62 + b[0] * .38, a[1] * .62 + b[1] * .38, Z)], .014, 10); M.tube('steel', [(b[0], b[1], 1.5), (a[0] * .38 + b[0] * .62, a[1] * .38 + b[1] * .62, Z)], .014, 10)
PARKED = [['altis', 71.0, 66.5, pi / 2, (.05, .052, .056)], ['cross', 68.2, 66.3, -pi / 2, (.50, .50, .49)], ['sienta', 64.4, 66.6, pi / 2, (.10, .10, .11)], ['altis', 61.6, 66.4, pi / 2, (.55, .55, .54)]]

# ============ 圍籬、指標建築 ============
TC, TY0, TY1, RI, RO = -25.2, 137.3, 204.8, 24.8, 33.0                           # 跑道中軸、兩端圓心、內外半徑
FENCE = [(8.4, 108.0), (8.4, 204.0), (7.4, 214.5), (1.6, 228.0), (-8.1, 237.0), (-19.6, 240.2), (-30.8, 240.2), (-42.3, 237.0), (-52.0, 228.0), (-58.4, 214.5), (-62.0, 203.0), (-62.0, 104.0)]
def field_fence(M):
    """操場周圍的白色鋼管矮欄杆（「操場空拍2」）"""
    q = Q(); P = FENCE
    for a, b in zip(P, P[1:]):
        a, b = V(a), V(b); L = (b - a).length; n = max(1, round(L / 2.6)); e = (b - a).normalized(); w = V((-e.y, e.x))
        for i in range(n):
            p, r_ = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); c = [p - w * .09, r_ - w * .09, r_ + w * .09, p + w * .09]; M.stack('wall_grey', [(c, -.6), (c, .30), ([p - w * .07, r_ - w * .07, r_ + w * .07, p + w * .07], .33)])
            if q < 2 or i % 2 == 0: M.tube('white_clean', [(*p, .3), (*p, 1.25)], .030, 9 if q == 0 else 5)
            for z in ((.58, .90, 1.22) if q < 2 else (1.22,)): M.tube('white_clean', [(*p, z), (*r_, z)], .024 if z > 1 else .018, 7 if q == 0 else 4, cap=False)
            if q == 0: M.tube('white_clean', [(*p, 1.25), (*p, 1.29)], .040, 9); M.tube('steel', [(*p, .33), (*p, .35)], .060, 9)
def south_city(M):
    """操場以南的街屋與高樓（「田徑場全景」遠處）：左側住宅大樓群、中央紅磚大樓、右側白色公寓"""
    random.seed(31)
    def tw(x, y, w, d, h, m, crown):
        P = rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2); M.lift = Tn.H(x, min(395, y)); M.stack(m, [(P, -8), (P, h)]); M.stack('concrete', [(off(P, .4), h), (off(P, .4), h + 1)])
        for e in range(4):
            L = M.edge(P[e], P[(e + 1) % 4]); n = max(2, int(L // 4.6)); wx = L / n
            for f in range(int(h // 3.3)):
                z = f * 3.3 + 1.0
                for i in range(n):
                    x_ = i * wx; M.face('win_lit' if R(0, 1) < .35 else 'win_dark', [(x_ + .7, -.03, z), (x_ + wx - .7, -.03, z), (x_ + wx - .7, -.03, z + 1.5), (x_ + .7, -.03, z + 1.5)])
                    if e == 0 and i % 2 == 0: M.box('white_clean', x_ + .4, x_ + wx - .4, -1.0, 0, z - .5, z + .35, 'b')
        M.X = Matrix()
        if crown: M.stack('ward_grey', [(off(P, -2), h + 1), (off(P, -2), h + 4), (off(P, -4.5), h + 7)])
        else: M.box(m, x - 2.5, x + 2.5, y - 2.5, y + 2.5, h, h + 3.2)
    for i in range(11): tw(-196 + i * 13.6 + R(-2, 2), 318 + (i % 3) * 17 + i * 3.0, 11.5, 12, R(38, 54) - abs(i - 5) * 1.2, ('ward_grey', 'csu_light', 'white_wall')[i % 3], True)
    for x, y, w, d, h, m in ((-34, 268, 34, 15, 23, 'brick_bldg'), (-20, 276, 13, 12, 30, 'brick_bldg'), (-6, 262, 18, 13, 16, 'white_wall'), (12, 258, 15, 13, 17, 'white_wall'), (28, 262, 14, 12, 13, 'beige'), (-66, 262, 22, 12, 12, 'white_wall'), (-88, 268, 18, 12, 14, 'white_wall'), (44, 256, 15, 14, 16, 'concrete'), (62, 252, 16, 12, 15, 'white_wall')): tw(x, y, w, d, h, m, False)
    M.lift = 0

# ============ 地面：球場、跑道 ============
def oval(r0, r1, z, m, M, k=36):
    """跑道形環：兩個半圓加直線段"""
    P = lambda r: [(TC + r * cos(pi + pi * i / k), TY0 + r * sin(pi + pi * i / k)) for i in range(k + 1)] + [(TC + r * cos(pi * i / k), TY1 + r * sin(pi * i / k)) for i in range(k + 1)]
    A, B = P(r0), P(r1)
    for i in range(len(A)): j = (i + 1) % len(A); M.face(m, [(*A[i], z), (*B[i], z), (*B[j], z), (*A[j], z)] if r0 > 0 else [(TC, A[i][1], z), (*B[i], z), (*B[j], z), (TC, A[j][1], z)])
def grounds(M, sheet, line, arc):
    """球場與田徑場地面（在 Ground 網格內）。line(折線, 寬, 材質, z)"""
    sheet(M, 'asphalt', -18.2, -7.0, 47.0, 60.0, .024); hx0, hx1, hy0, hy1 = -11.6, -7.6, 48.6, 53.6; line([(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1), (hx0, hy0 - .05)], .12, 'paint_yellow', .040); [line([(hx0, y), (hx1, y)], .10, 'paint_yellow', .043) for y in [hy0 + .5 * i for i in range(1, 10)]]      # 門廊右前方的黃色禁停網線
    Z = .055
    sheet(M, 'asphalt', 5.7, 9.8, 60, 104, .016); sheet(M, 'wall_grey', 9.8, 13.6, 66, 120, .018); sheet(M, 'asphalt', 8.7, 13.4, 104, 236, .022); sheet(M, 'concrete', 23.4, 46, 81.4, 98.3, .020); sheet(M, 'asphalt', 54.1, 78.1, 59.2, 71.6, .020); [line([(x, 63.8), (x, 69.2)], .10, 'paint_white', .034) for x in (59.9, 63.0, 66.3, 69.6, 72.7)]; sheet(M, 'court_red', -60.4, 5.5, 70.4, 101.0, .03)
    sheet(M, 'court_teal', -6.85, 2.15, 76.7, 94.7, .045); vx, vy = -2.35, 85.7      # 排球場 9 x 18，球網東西向
    line([(vx - 4.5, vy - 9), (vx + 4.5, vy - 9), (vx + 4.5, vy + 9), (vx - 4.5, vy + 9), (vx - 4.5, vy - 9.025)], .085, 'paint_white', Z); [line([(vx - 4.5, vy + d), (vx + 4.5, vy + d)], .085, 'paint_white', Z + .003) for d in (-3, 0, 3)]
    for x0 in BB:
        x1, y0, y1 = x0 + 14.4, 72.2, 100.4; cx, my = (x0 + x1) / 2, (y0 + y1) / 2; sheet(M, 'court_teal', x0, x1, y0, y1, .045); c = arc(cx, my, 1.8, 0, 360, 36); M.face('court_red', [(*p, .0505) for p in c[:-1]])
        line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - .03)], .085, 'paint_white', Z); line([(x0, my), (x1, my)], .085, 'paint_white', Z + .003); line(c, .085, 'paint_white', Z + .006)
        for s, y in ((1, y0), (-1, y1)):
            sheet(M, 'court_red', cx - 2.45, cx + 2.45, min(y, y + s * 5.8), max(y, y + s * 5.8), .0502); line([(cx - 2.45, y), (cx - 2.45, y + s * 5.8), (cx + 2.45, y + s * 5.8), (cx + 2.45, y)], .085, 'paint_white', Z + .003); line(arc(cx, y + s * 5.8, 1.8, 0 if s > 0 else 180, 180 if s > 0 else 360, 18), .085, 'paint_white', Z + .006)
            t = math.degrees(math.asin(1.4 / 6.6)); line([(cx + 6.45, y)] + arc(cx, y + s * 1.575, 6.6, 0 if s > 0 else 360, 180, 30)[1:-1] + [(cx - 6.45, y)], .085, 'paint_white', Z + .009)
    sheet(M, 'court_sea', -60.4, 5.5, 101.0, 131, .03)
    oval(RI, RO, .050, 'court_clay', M); oval(0, RI, .044, 'grass_field', M)
    for k in range(7): r = RI + .06 + k * 1.22; oval(r, r + .05, .058, 'paint_white', M)
    oval(RO - .08, RO + .06, .070, 'concrete', M)
    for x, y in ((TC + RI + 3.7, TY1 - 4), (TC - RI - 3.7, TY0 + 4)):                # 起跑線、分道號
        line([(x - 3.7, y), (x + 3.8, y)], .085, 'paint_white', .062)
        for k in range(6): St.text(M, 'paint_white', str(k + 1), .7, Matrix.Translation((TC + (1 if x > TC else -1) * (RI + .67 + k * 1.22), y + (.75 if x > TC else -.75), .062)) @ Matrix.Rotation(pi if x > TC else 0, 4, 'Z'))
    xa, xb, ya, yb = TC - 21.6, TC + 21.6, 192.4, 216.4; w = lambda y: math.sqrt(max(0, RI ** 2 - max(0, y - TY1) ** 2)) - .5; Ys = [ya - .9 + i * (TY1 + RI - .8 - ya + .9) / 26 for i in range(27)]      # 操場南端：黃色手球場與青綠色緩衝區
    for a, b in zip(Ys, Ys[1:]): M.face('court_teal', [(TC - w(a), a, .049), (TC + w(a), a, .049), (TC + w(b), b, .049), (TC - w(b), b, .049)])
    sheet(M, 'court_yellow', xa, xb, ya, yb, .054); ym = (ya + yb) / 2; xa, xb, ya, yb = TC - 20, TC + 20, ym - 10, ym + 10; line([(xa, ya), (xb, ya), (xb, yb), (xa, yb), (xa, ya - .03)], .085, 'paint_white', .062); line([(TC, ya), (TC, yb)], .085, 'paint_white', .065)
    for s, x in ((1, xa), (-1, xb)):
        for r_, d in ((6, 0), (9, 1)):
            c = [(x + s * r_ * cos(t), ym + (1.5 if t > 0 else -1.5) + r_ * sin(t)) for t in [(-90 + i * 7.5) * pi / 180 for i in range(25)] if abs(1.5 * (1 if t > 0 else -1) + r_ * sin(t)) < 9.95]
            if d == 0: line(c, .085, 'paint_white', .068)
            else: [line([a, b], .085, 'paint_white', .068) for a, b in list(zip(c, c[1:]))[::2]]
BB = (-23.9, -41.6, -59.3)
def patches(M):
    """草皮枯斑：球門前、中場、跑道內緣踩出的裸土"""
    rnd = random.Random(8)
    for x, y, w, h in ((TC, 128, 9, 6), (TC - 2, 157, 16, 10), (TC + 10, 141, 7, 4), (TC - 13, 150, 8, 5), (TC + 4, 175, 14, 6), (TC - 9, 182, 9, 5), (TC + 15, 165, 6, 8), (TC - 17, 135, 5, 7), (TC + 13, 187, 10, 4), (-30, 63.5, 7, 3), (-44, 65, 8, 3), (-20.5, 64, 5, 4)):
        c = rnd.randrange(4); a = rnd.uniform(-.4, .4); e, f = V((cos(a), sin(a), 0)) * w / 2, V((-sin(a), cos(a), 0)) * h / 2; p = V((x, y, .062)); u, v = c % 2 / 2, .5 - c // 2 / 2; M.face('decals_field', [p - e - f, p + e - f, p + e + f, p - e + f], [(u + .004, v + .004), (u + .496, v + .004), (u + .496, v + .496), (u + .004, v + .496)])

# ============ 輸出與擺放 ============
FLOORS = []                                                                      # 走得上去的地坪：[x0, x1, y0, y1, 北/東端高, 南/西端高, 坡向]
def build():
    g = FL; lods('Building_Gym', gym, 'Buildings', .012, lift=g); lods('Gym_Porch', porch, 'Buildings', .010, lift=g); lods('Gym_Annex', annex, 'Buildings', .010, lift=g); lods('Gym_Ramp', ramp, 'Buildings', .006, lift=g); lods('Gym_Hall', hall, 'Buildings', 0, lift=g); lods('Hall_Props', hall_props, 'Props', .004, lift=g)
    c = CL; lods('Campus_L', campus_l, 'Buildings', .010, lift=c); lods('Campus_Row', campus_row, 'Buildings', 0, lift=c); lods('Campus_West', campus_west, 'Buildings', 0, lift=c); lods('Campus_South', campus_south, 'Buildings', 0, lift=c); lods('Pergola', pergola, 'Props', 0, lift=CL)
    lods('Field_Fence', field_fence, 'Surroundings', 0, lift=Tn.H)
    for n, f, h in (('Landmark_South', south_city, 0),): random.seed(6); M = Mesh(n, 'Surroundings', h); f(M); M.X = Matrix(); M.done()
    for n, f, b in (('NetPost', netpost, .003), ('HandGoal', goal, 0), ('RedChair', chair, 0), ('PingPong', pingpong, .003), ('HoopPad', hoop_pad, .004), ('VolleyPost', vpost, .004), ('VolleyNet', vnet, 0), ('CourtLamp', flood, .004), ('CourtBench', bench, .012), ('Tent', tent, 0)): proto(n, f, b)
    walls()
def walls():
    s = St.solid; t = .35; s(X0, XF, Y0, Y0 + t); s(X0, XF, Y1 - t, Y1); s(X0, X0 + t, Y0, Y1); s(-24.35, XF, Y0, PY0 + .1); s(-24.35, XF, PY1 - .1, Y1)
    s(-24.35, -24.1, PY0, 40.2); s(-24.35, -24.1, 44.8, PY1); s(-19.5, -19.3, PY0, DOOR[0]); s(-19.5, -19.3, DOOR[1], PY1)
    s(PX - .95, PX, PY0, PY0 + .95); s(PX - .95, PX, PY1 - .95, PY1); s(-18, -12.4, 27, 33); s(-18, -11.3, 33, PY0 + .02); s(-16.35, -16.1, PY1 + .15, 55.2)
    for y0, y1 in ((HY0, CY - SW), (CY + SW, HY1)): s(HX0, SX, y0, y1)
    for x in COLS:
        for y in (HY0 + GD - .45, HY1 - GD + .45): s(x - .32, x + .32, y - .3, y + .3)
    for a, b in zip(FENCE, FENCE[1:]):                                           # 斜的圍籬切成小段軸向盒
        n = 1 if a[0] == b[0] else max(1, round(math.dist(a, b) / 1.3))
        for i in range(n): (u, v), (p, q) = [(mix(a[0], b[0], t), mix(a[1], b[1], t)) for t in (i / n, (i + 1) / n)]; s(min(u, p) - .15, max(u, p) + .15, min(v, q) - .15, max(v, q) + .15)
    for r in (NW_, SW_, (22.3, 32.0, 110.0, 118.4), (20.8, 22.3, 102.0, 118.4), (17.6, 20.8, 117.1, 118.4), *[(17.75, 18.25, y - .25, y + .25) for y in PORT], AL_, (80, 95, 77.4, 114.6), (98, 121.5, 78, 93.4)): s(*r)
    for a, b in ROWS: s(a, b, 59.4, 71.4)
    for d in (-2.0, 2.0): s(XF - SAW - d - .12, XF - SAW - d + .12, Y1 + 1.76, Y1 + 2.0)      # 南側雨遮的柱
    for x in (BAR[0] + .35, (BAR[0] + BAR[1]) / 2, BAR[1] - .35): [s(x - .28, x + .28, y - .28, y + .28) for y in rib_w(4, BAR[2], BAR[3])]
    f = lambda *a: FLOORS.append([round(v, 3) for v in a]); f(HX0, HX1, HY0, HY1, FL, FL, 0); f(HX1, -14.0, PY0, PY1, FL, FL, 0); f(-14.0, -11.6, PY0, PY1, FL, FL - 1.32, 0); f(HX0, SX, HY0, HY1, FL + SH, FL + SH, 0)
    for u in (CY - SW + .1, CY + SW - 1.4): f(SX, SX + 1.70, u, u + 1.3, FL + SH, FL + .1, 0)
    f(DX, 22.3, *DY, CL + DZ, CL + DZ, 0); [f(DX - i * .42, DX - (i - 1) * .42, *DY, CL + DZ - i * .25, CL + DZ - i * .25, 0) for i in range(1, NS)]; [s(DX - 2.6, 17.55, *v) for v in ((DY[0] - .28, DY[0]), (DY[1] + .05, DY[1] + .32))]
    f(XF, -16.2, PY1 - .1, PY1 + 1.45, FL, FL, 1); f(XF, -16.2, PY1 + 1.45, 55.2, FL, Tn.H(-16.5, 55.2), 1)
def place(tree):
    """實例擺放。tree(名稱, x, y, 縮放, 離地)"""
    rnd = random.Random(40); random.seed(40)
    for x0 in BB: put('Hoop', x0 + 7.2, 100.4 + 1.55 + .1 - .0, .03, 0); put('Hoop', x0 + 7.2, 72.2 - 1.65, .03, pi); [St.solid(x0 + 7.05, x0 + 7.35, y - .15, y + .15) for y in (102.05, 70.55)]
    put('HoopPad', -2.35, 70.9, .03, pi); St.solid(-2.55, -2.15, 70.7, 71.1)
    vx, vy = -2.35, 85.7; put('VolleyNet', vx, vy, .03); [(put('VolleyPost', vx + s * 5.2, vy, .03, 0 if s > 0 else pi), St.solid(vx + s * 5.2 - .15, vx + s * 5.2 + .15, vy - .15, vy + .15)) for s in (-1, 1)]
    put('HandGoal', TC - 20, 204.4, .05, -pi / 2); put('HandGoal', TC + 20, 204.4, .05, pi / 2); [St.solid(*q) for q in ((TC - 21.1, TC - 19.9, 202.8, 206.0), (TC + 19.9, TC + 21.1, 202.8, 206.0))]
    for x, y in ((6.6, 71.5), (6.6, 100.5), (-25.8, 101.6), (-60.9, 86.0)): put('CourtLamp', x, y, .02, rnd.uniform(0, 6)); St.solid(x - .15, x + .15, y - .15, y + .15)
    for x in (-13, -17.5, -31, -36, -48.5, -53): put('CourtBench', x, 68.6, .0); St.solid(x - .92, x + .92, 68.36, 68.84)
    # 室內
    for cx, cy in NETS: put('NetPost', cx, cy + 3.10, 0, 0, 1, FL); put('NetPost', cx, cy - 3.10, 0, pi, 1, FL); St.solid(cx - .05, cx + .05, cy - 3.1, cy + 3.1); [St.solid(cx - .3, cx + .3, *sorted((cy + s * 3.0, cy + s * 4.0))) for s in (-1, 1)]
    put('HandGoal', SX + 1.35, CY + .6, 0, -pi / 2, 1, FL); St.solid(SX + .3, SX + 1.45, CY - 1, CY + 2.2)
    for x, y, r in ((-41.5, 53.9, .3), (-34.2, 53.6, -.4), (-47.9, 54.3, .1), (-46.9, 54.4, -.2), (-29.0, 53.8, .5)): put('RedChair', x, y, 0, pi + r, 1, FL); St.solid(x - .3, x + .3, y - .3, y + .3)
    for x in (-49.6, -42.0, -35.0): put('PingPong', x, 29.6, 0, 0, 1, FL); St.solid(x - 1.4, x + 1.4, 28.8, 30.4)
    for i in range(16): t = i / 15; x, y = (mix(-12.0, -12.0, t), mix(37.1, 34.6, t * 1.0)) if i < 6 else (mix(-12.3, -17.4, (i - 6) / 9), rnd.uniform(33.8, 36.6)); put(f'Shrub_{i % 3}', x, y, .5, rnd.uniform(0, 6), (rnd.uniform(.62, .8), rnd.uniform(.62, .8), .95), FL)
    # 植栽：球場與活動中心之間的草地、操場東側與南側的成排大樹
    for x, y, s in ((-31, 63.0, .62), (-38, 62.4, .66), (-45.5, 63.4, .70), (-53, 62.6, .66), (-61, 63.5, .8)): tree(f'Rain_{int(-x) % 2}', x, y, s)
    for i in range(26): tree(f'Rain_{i % 2}', -66.6 + rnd.uniform(-1.6, .4), 71 + i * 6.5, rnd.uniform(.85, 1.12))
    for i in range(12): tree(f'Rain_{i % 2}', -58 + i * 5.9, 246 + rnd.uniform(-1, 3) - (9 if i in (0, 11) else 4 if i in (1, 10) else 0), rnd.uniform(.6, .85))
    W = [(50, 78), (58, 80), (67, 77), (75, 82), (52, 88), (62, 90), (72, 92), (50, 99), (59, 101), (68, 104), (76, 108), (50, 112), (60, 115), (70, 118), (28, 124.5), (40, 125.5), (52, 124), (64, 126), (77, 124), (90, 122), (16.5, 128), (18, 141), (22, 151.5), (34, 152), (46, 152.5), (58, 151.5), (70, 153), (84, 152), (98, 151), (14.8, 178), (15.6, 190), (15, 203), (28, 210), (44, 212), (58, 190), (70, 186), (84, 188), (98, 190), (58, 206), (74, 204), (90, 206), (106, 170), (110, 136), (110, 152), (128, 184), (125, 160), (128, 138), (124, 122)]
    for i, (x, y) in enumerate(W): tree(f'Rain_{i % 2}', x + rnd.uniform(-.6, .6), y + rnd.uniform(-.6, .6), rnd.uniform(.55, .8))
    for x, y in ((12.2, 121.6), (16.0, 122.8)): tree('Rain_1', x, y, .42)
    for i in range(11): x, y = 7.05 + (i % 2) * .5, 71.6 + i * .95; put(f'Shrub_{i % 3}', x - 1.0, y, .02, rnd.uniform(0, 6), .8)
    put('Tent', -25.4, 64.6, .0, .1); [St.solid(-25.4 + a * 1.8 - .1, -25.4 + a * 1.8 + .1, 64.6 + b * 1.8 - .1, 64.6 + b * 1.8 + .1) for a in (-1, 1) for b in (-1, 1)]
    for x, y in ((-21.5, 60.8), (-41.6, 60.6)): put('Palm_0', x, y, 0, 1.1, 1.05)
    put('LampPost', -9.9, 33.4, 0, pi / 2); St.solid(-10.05, -9.75, 33.25, 33.55)

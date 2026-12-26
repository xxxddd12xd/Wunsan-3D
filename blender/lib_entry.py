"""圖書資訊大樓入口的大樓梯與二樓走廊。整座樓梯是一體的：由平台往西直上，南側一路貼著斜牆，北緣到中段平台以後往西北展開，跨過室內水池接到二樓。座標同 lib_school.py（z=0 為 CL）。
南半是一般踏階（下段 12 級、上段 12 級），北半是雙倍級高的座階（6 階 + 6 階），兩者以曲線為界；三根圓柱立在梯階上。
照片對照：圖書資訊大樓空拍3、空拍4（踏階、座階、曲線、彩繪與三根圓柱）、圖書資訊大樓前2（北側梯側牆在底部往外彎、扶手在平台轉平）、圖資大樓穿堂（從穿堂仰望）、圖書資訊大樓、圖書資訊大樓2、圖書資訊大樓前。七張聯立解相機位置後反算尺寸。
P1070574～616（二樓走廊往南看：綠色包柱、土黃磁磚牆與扶手、直貼磚方柱、窗台與走廊底的彩繪門）。學務處旁的樓梯在牆後的走向與走廊北端照片看不到，是推估"""
from lib_school import *
S2 = 6.70; NL = NU = 12; R_ = (F - DZ) / (NL + NU)                                # 二樓天花；上下段級數、級高
X0, TL = 20.4, .38; X1 = X0 + (NL - 1) * TL; ZL = DZ + NL * R_                    # 下段：起點、踏面；中段平台前緣與高度
X2, TU = X1 + .92, .32; X3 = X2 + (NU - 1) * TU                                   # 上段：起點、踏面；二樓樓板邊緣
YN0, YE, XW2, YV = 98.06, 93.7, 33.0, 90.6                                        # 北側扶手面、上段最高階的北端、走廊西緣、挑空北緣
XE_ = X3 - .10                                                                    # 二樓邊緣在挑空北端的 x
XA, XK, YK, XC = 20.6, 30.6, 106.1, 32.4                                          # 土黃斜牆的東端與西端、走廊底牆、教室窗
YO = lambda x: 106.6 - (x - XA) * .215                                            # 土黃斜牆的北面
TW = .15                                                                          # 斜牆厚
CV = ((20.4, 102.35), (20.78, 102.25), (21.54, 101.7), (22.3, 101.25), (23.06, 100.9), (23.82, 100.77), (24.58, 100.8), (25.5, 100.85), (26.14, 101.1), (26.78, 101.5), (27.42, 101.7), (29.1, 101.8))       # 踏階與座階的分界
XS, XM, XL, YS_ = 29.3, 26.06, 24.75, 107.86                                      # 學務處旁樓梯：起步與二樓緣、折返平台西緣與東緣、南牆
YM = 106.60                                                                       # 兩段之間的牆（門廳南牆）
COLS = ((31.4, 94.5), (30.9, 98.3), (30.4, 99.95)); PILS = ((32.72, 94.95), (32.72, 96.6), (32.72, 98.5))      # 二樓圓柱、方柱
def lin_(P, x):
    for (a, b), (c, d) in zip(P, P[1:]):
        if x <= c: return mix(b, d, max(0, (x - a) / (c - a)))
    return P[-1][1]
yb = lambda x: lin_(CV, x)
yn = lambda x: YN0 - .95 * max(0, (22.2 - x) / 1.8) ** 2 if x <= X2 else YN0 + (YE - YN0) * min(1, (x - X2) / (X3 - X2))
KEYS = (('key_lilac', 1), ('key_lime', 1), ('key_peach', 0), ('key_rose', 1), ('key_yellow', 1), ('key_plum', 0)), (('key_green', 1), ('key_peach2', 1), ('key_rose2', 1), ('key_olive', 0), ('key_plum', 1), ('gym_grey', 0))      # 座階踢面的琴鍵色（由下往上）、有沒有黑鍵
def materials():
    mat('perf_teal', color=(.075, .33, .285), rough=.45, emit=1); mat('mural_night', 'mural_night.jpg', rough=.6); mat('wrap_green', color=(.004, .30, .185), rough=.5)      # 沖孔由網頁端 materials.js 畫
    mat('stair_lo', 'stair_lo.jpg', rough=.6); mat('stair_up', 'stair_up.jpg', rough=.6); mat('pale_cyan', color=(.56, .80, .82), rough=.6); mat('seat_dark', color=(.105, .085, .070), rough=.7)
    for n, c in (('key_lilac', (.76, .66, .76)), ('key_lime', (.56, .74, .25)), ('key_peach', (.85, .52, .28)), ('key_rose', (.72, .26, .29)), ('key_yellow', (.74, .68, .05)), ('key_plum', (.45, .37, .55)), ('key_green', (.36, .52, .16)), ('key_peach2', (.62, .34, .22)), ('key_rose2', (.56, .24, .27)), ('key_olive', (.46, .42, .05))): mat(n, color=c, rough=.65)
def face(M, m, P, n, **k):
    """依指定的法線方向決定繞向"""
    P = [V(p) for p in P]; N = V((0, 0, 0))
    for a, b in zip(P, P[1:] + P[:1]): N += a.cross(b)
    M.face(m, [tuple(p) for p in (P if N.dot(V(n)) >= 0 else P[::-1])], **k)
def ribbon(M, m, x0, x1, za, zb_, off_=0., n=8, s=1):
    """貼著土黃斜牆的立面：x0→x1，za、zb_ 為 x 的函數；s=1 朝北、-1 朝南"""
    n = max(1, n if Q() == 0 else n // 2) if callable(za) and x1 - x0 > 1 else 1; k = SCALE[m] if m in SCALE else 1; f = lambda g, x: g(x) if callable(g) else g
    for i in range(n):
        a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); P = [(x, YO(x) + off_, z) for x, z in ((a, f(za, a)), (b, f(za, b)), (b, f(zb_, b)), (a, f(zb_, a)))]; U_ = [(p[0] * k, p[2] * k) for p in P]; M.face(m, P if s > 0 else P[::-1], U_ if s > 0 else U_[::-1], True)
def strip(M, x, a, b, z, m='black'):
    """踏面前緣的止滑條"""
    if Q() < 2 and b - a > .3: M.box(m, x + .035, x + .080, a + .08, b - .08, z, z + .006, 'd')
def steps(M, x0, t, n, z0, m, ends):
    """南半的踏階：踢面合起來是一整幅彩繪。ends 為 (圖南端 y, 圖北端 y)"""
    ya, yz = ends
    for i in range(n):
        x, z = x0 + i * t, z0 + i * R_; a, b = yb(x), YO(max(x, XA)); u = lambda y: (ya - y) / (ya - yz); M.face(m, [(x, b, z), (x, a, z), (x, a, z + R_), (x, b, z + R_)], [(u(b), i / n), (u(a), i / n), (u(a), (i + 1) / n), (u(b), (i + 1) / n)], True)
        if i < n - 1: e = x + t; face(M, 'wall_ash', [(x, a, z + R_), (e, yb(e), z + R_), (e, YO(max(e, XA)), z + R_), (x, b, z + R_)], (0, 0, 1)); strip(M, x, a, b, z + R_, 'granite_grey')
def seats(M, x0, t, n, z0, keys):
    """北半的座階：每階兩級高，踢面漆成琴鍵，踏面深色"""
    q = Q()
    for j in range(n):
        x, z, zt = x0 + 2 * j * t, z0 + 2 * j * R_, z0 + 2 * (j + 1) * R_; a, b = yn(x) + .11, yb(x); (m, blk), w = keys[j], 99.95; M.face(m, [(x, b, z), (x, a, z), (x, a, zt), (x, b, zt)])
        if blk and q < 2: M.face('black', [(x - .004, w, z + R_ * 1.05), (x - .004, a, z + R_ * 1.05), (x - .004, a, zt), (x - .004, w, zt)])
        if q == 0: M.box('white_clean', x - .016, x, mix(a, w, .62), mix(a, w, .62) + .22, z + R_ * 1.35, z + R_ * 1.60, 'r')         # 踢面上的小燈
        N = [x, x + t] + ([x + 2 * t] if j < n - 1 else []); N = N if j < n - 1 else [x]
        for u, v in zip(N, N[1:]): face(M, 'seat_dark', [(u, yn(u) + .11, zt), (v, yn(v) + .11, zt), (v, yb(v), zt), (u, yb(u), zt)], (0, 0, 1))
        e = x + t; face(M, 'wall_ash', [(x, yb(x), zt - R_), (e, yb(e), zt - R_), (e, yb(e), zt), (x, yb(x), zt)], (0, 1, 0))                                                     # 座階比旁邊的踏階高一級的側面
def flights(M):
    q = Q(); steps(M, X0, TL, NL, DZ, 'stair_lo', (106.7, 100.6)); seats(M, X0, TL, NL // 2, DZ, KEYS[0]); steps(M, X2, TU, NU, ZL, 'stair_up', (105.6, 100.8)); seats(M, X2, TU, NU // 2, ZL, KEYS[1])
    e = X0 + 10 * TL; face(M, 'seat_dark', [(e, YN0 + .11, ZL), (X1, YN0 + .11, ZL), (X1, yb(X1), ZL), (e, yb(e), ZL)], (0, 0, 1)); e = X2 + 10 * TU; face(M, 'tile_court', [(e, yn(e) + .11, F), (X3, yn(X3) + .11, F), (X3, yb(X3), F), (e, yb(e), F)], (0, 0, 1))
    face(M, 'tile_court', [(X1, YN0 + .02, ZL), (X2, YN0 + .02, ZL), (X2, YO(X2), ZL), (X1, YO(X1), ZL)], (0, 0, 1)); strip(M, X1, yb(X1), YO(X1), ZL, 'granite_grey')
    # 圓柱下段的淺藍漆與國旗貼紙、柱上的壁燈
    for (x, y), r, z0, z1, zl in zip(ENT, ER, (DZ + 3 * R_, DZ + 3 * R_, ZL), (2.88, 2.50, 4.18), (3.05, 2.97, 0)):
        M.tube('pale_cyan', [(x, y, z0), (x, y, z1)], r + .008, (40, 20, 10)[q], cap=False)
        if zl and q < 2: M.box('black', x - r - .10, x - r + .02, y - .07, y + .07, zl - .16, zl + .12)
        if q == 0:
            for k, (h, a0, c0, c1) in enumerate(((.55, 3.0, 'pl_red', 'white_clean'), (1.05, 3.35, 'lib_green', 'court_yellow'), (1.55, 2.85, 'white_clean', 'pl_red'), (1.45, 4.2, 'pl_blue', 'white_clean'))):
                for i in range(3): A = [a0 + (i + s) * .16 for s in (0, 1)]; p = [(x + (r + .014) * cos(v), y + (r + .014) * sin(v), z1 - 2.0 + h + .035 * (i + s) + .012 * sin((i + s) * 2.1)) for s, v in enumerate(A)]; M.face(c0 if i != 1 else c1, [p[0], p[1], p[1][:2] + (p[1][2] + .20,), p[0][:2] + (p[0][2] + .20,)])
E_ = [(X0, .10), (20.9, .10), (21.5, .10), (22.2, .10), (X1, ZL - .92), (X2, ZL - .72), (X3 + .02, 2.95)]       # 梯側牆底線 (x, 底高)
def top(x): return DZ + R_ + .13 + (ZL - DZ - R_) * min(1, max(0, (x - X0) / (X1 - X0))) + (F - ZL) * min(1, max(0, (x - X2 + TU) / (X3 - X2 + TU)))
def edge():
    """北側梯側牆的平面折線：[(x, y, 底, 頂)]，底部往外彎"""
    P = [(x, yn(x), b, top(x)) for x, b in E_]; return P + [(XE_, YV, 2.95, top(X3 + .02))]
def stringer(M):
    """實心洗石子梯側牆與梯底（圖資大樓穿堂.jpg）"""
    P = edge(); m = 'aggregate_col'; w = .16; k = SCALE[m]; L = 0
    for (x0, y0, b0, t0), (x1, y1, b1, t1) in zip(P, P[1:]):
        d = V((x1 - x0, y1 - y0)); l = d.length; d /= l; n = V((d.y, -d.x)); o = -n * w; f, g = (x0, y0), (x1, y1); u, v = (L * k, (L + l) * k); L += l
        M.face(m, [(*g, b1), (*f, b0), (*f, t0), (*g, t1)][::-1] if n.y > 0 else [(*f, b0), (*g, b1), (*g, t1), (*f, t0)], [(u, b0 * k), (v, b1 * k), (v, t1 * k), (u, t0 * k)], True)
        i0, i1 = (x0 + o.x, y0 + o.y), (x1 + o.x, y1 + o.y); face(M, m, [(*i0, t0 - .5), (*i1, t1 - .5), (*i1, t1), (*i0, t0)], (*(-n), 0)); face(M, m, [(*f, t0), (*g, t1), (*i1, t1), (*i0, t0)], (0, 0, 1))
        if x1 > x0 + .1 and b1 > .11: face(M, 'wall_cream', [(*f, b0), (*g, b1), (x1, YO(x1), b1), (x0, YO(x0), b0)], (0, 0, -1))
    x, y, b, t = P[0]; M.box(m, x - .02, x, y, y + w, b, t, 'dr'); x = X3 + .02; e = XE_ + .06; [face(M, 'wall_cream', [(u, s, 2.96), (v, t, 2.96), (v, t, F - .02), (u, s, F - .02)], (1, 0, 0)) or face(M, 'wall_cream', [(u - .06, s, 2.95), (u, s, 2.95), (v, t, 2.95), (v - .06, t, 2.95)], (0, 0, -1)) for u, s, v, t in ((e, YV, x + .06, YE), (x + .06, YE, x + .06, YO(x)))]
def railing(M):
    """青綠沖孔鐵板欄杆：每片約 1.1 m，上方另有一道扶手管"""
    q = Q(); g = 'rail_teal'; P = [V((x, y + (.08 if x < X3 else 0), t)) + (V((.08, 0, 0)) if x > X3 - .2 else V((0, 0, 0))) for x, y, b, t in edge()]; up = lambda h: V((0, 0, h)); M.tube(g, [p + up(1.02) for p in P], .030, (14, 9, 6)[q])
    for a, b in zip(P, P[1:]):
        l = (b - a).length; n = max(1, round(l / 1.12)); L = 0
        for i in range(n):
            s, t = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); d = (t - s); w = d.length; e = d.normalized() * .03; s_, t_ = s + e, t - e
            M.face('perf_teal', [s_ + up(.10), t_ + up(.10), t_ + up(.84), s_ + up(.84)], [(0, 0), (w, 0), (w, .74), (0, .74)], True)
            if q < 2: M.tube(g, [s_ + up(.08), t_ + up(.08), t_ + up(.86), s_ + up(.86), s_ + up(.08)], .017, (8, 6)[q])
            for p in ((s, t) if i == n - 1 else (s,)): M.tube(g, [p - up(.04), p + up(1.02)], .022, (12, 8, 5)[q]); q == 0 and M.tube(g, [p + up(.0), p + up(.012)], .05, 12)
    # 土黃牆上的扶手（空拍4、P1070574）：隨梯段上行，在平台轉平，到二樓收進牆面
    z = lambda x: top(x) - .13 + .82; H = [(XA + .3, YO(XA + .3) - .02, z(XA + .3)), (XA + .3, YO(XA + .3) - .09, z(XA + .3))] + [(x, YO(x) - .09, z(x)) for x in (X1, X2 - TU, X3)] + [(XK - .25, YO(XK - .25) - .09, F + .86), (XK - .25, YO(XK - .25) - .02, F + .86)]; M.tube(g, H, .021, (12, 8, 5)[q])
    for i in range(10 if q < 2 else 0): x = 21.2 + i * .98; y = YO(x); M.tube(g, [(x, y, z(x) - .09), (x, y - .06, z(x) - .09), (x, y - .09, z(x) - .02)], .009, 7); M.tube(g, [(x, y, z(x) - .09), (x, y - .008, z(x) - .09)], .028, 12)
def walls_(M):
    """土黃斜牆：樓梯南側由平台一路到二樓走廊；一樓西段只留二樓樓板以上，下面是門廳"""
    o, c = 'tile_amber', 'wall_cream'; XB = 28.75; ribbon(M, o, XA, XB, -.1, S2, 0); ribbon(M, o, XB, XK, 3.10, S2, 0); ribbon(M, c, XA, XB, -.1, S2, TW, s=-1); ribbon(M, c, XB, XK, 3.10, S2, TW, s=-1)
    M.face(o, [(XK, YO(XK) + TW, F), (XK, YO(XK), F), (XK, YO(XK), S2), (XK, YO(XK) + TW, S2)][::-1]); z = lambda x: top(x) - .13; [ribbon(M, 'aggregate_col', a, b, lambda x: z(x) - .02, lambda x: z(x) + .15, -.008, n) for a, b, n in ((XA, X1, 2), (X1, X2 - TU, 1), (X2 - TU, X3, 2), (X3, XK, 1))]          # 踢腳的洗石子帶
    a = math.atan2(-1, -.215); m = 23.9; St.sign(M, 'lib_mural', (m, YO(m) - .05, 4.75), a, 5.2, 2.25, 'wood', .04)          # 牆上的壁畫
    a, b, h = 30.75, 32.25, F + 2.30; M.face(c, [(XK, YK, F), (XC, YK, F), (XC, YK, S2), (XK, YK, S2)]); M.box('steel_worn', a - .07, b + .07, YK - .05, YK, h, h + .30, 'b'); [M.box('steel_dark', x, x + .07, YK - .05, YK, F, h, 'b') for x in (a - .07, b)]          # 走廊底的彩繪鐵門（P1070590）
    M.face('mural_night', [(a, YK - .03, F + .01), (b, YK - .03, F + .01), (b, YK - .03, h), (a, YK - .03, h)], [(0, 0), (1, 0), (1, 1), (0, 1)], False)
def stairwell(M):
    """學務處旁往二樓的樓梯間（推估）：第一段在 lib_court.py 的 lobby()，在牆後折返，第二段往西上到二樓走廊"""
    c, t, q = 'wall_cream', 'tile_court', Q(); g = 'rail_grass'; y0 = YM + .12; A = lambda x: YO(x) + TW
    M.face(t, [(XL, A(XL), ZL), (XM, A(XM), ZL), (XM, YS_, ZL), (XL, YS_, ZL)]); flight(M, (XM, y0, ZL), (1, 0), YS_ - y0, NU, R_, (XS - XM) / NU, 'aggregate_col', None, .20)
    M.face(t, [(XS, A(XS), F), (XK, A(XK), F), (XK, YS_, F), (XS, YS_, F)]); M.face(c, [(XS, YM, 3.08), (XS, A(XS), 3.08), (XS, A(XS), F), (XS, YM, F)][::-1])
    M.box(c, XM, XS, YM, y0, DZ, S2, 'dt'); M.face(c, [(XL, A(XL), DZ), (XL, YS_, DZ), (XL, YS_, S2), (XL, A(XL), S2)][::-1]); M.face(c, [(XL, YS_, DZ), (XK, YS_, DZ), (XK, YS_, S2), (XL, YS_, S2)]); M.face(c, [(XK, YK, F), (XK, YS_, F), (XK, YS_, S2), (XK, YK, S2)][::-1]); M.face('wall_white', [(XL, YS_, S2), (XK, YS_, S2), (XK, A(XK), S2), (XL, A(XL), S2)])
    k = R_ / ((XS - XM) / NU); h = lambda x: DZ + (XS - x) * k; M.face('skirt_maroon', [(XS, YM - .012, h(XS)), (XM, YM - .012, h(XM)), (XM, YM - .012, h(XM) + .30), (XS, YM - .012, h(XS) + .30)][::-1])
    z = F + 2.25; M.box(c, XK - TW, XK, A(XK), YK, z, S2, 't'); M.box(c, XK - TW, XK, YK - .12, YK, F, z, 'dt')                                     # 通往走廊的開口
    handrail(M, [(XS + .03, A(XS) + .02, F), (XS + .03, YM - .02, F)], .95, g, .45, True, .02)
    for P in ([(XM + .1, y0 + .06, ZL + R_), (XS, y0 + .06, F)], [(XM + .1, YS_ - .06, ZL + R_), (XS, YS_ - .06, F)]): M.tube(g, [(x, y, h + .88) for x, y, h in P], .024, (12, 8, 5)[q]); q < 2 and [M.tube(g, [(mix(P[0][0], P[1][0], k), P[0][1], mix(P[0][2], P[1][2], k) + .80), (mix(P[0][0], P[1][0], k), P[0][1] + (-.06 if P[0][1] < 107.2 else .06), mix(P[0][2], P[1][2], k) + .80)], .010, 7) for k in (.05, .35, .65, .95)]
def corridor(M):
    q = Q(); t, g = 'tile_court', 'aggregate_dk'; e = X3 + .08; w = .35
    M.face(t, [(XE_, YV - .2, F), (X3, YV - .2, F), (X3, YE, F)]); M.face(t, [(X3, 98.7, F), (XK, 98.7, F), (XK, YO(XK), F), (X3, YO(X3), F)])
    for a, b, c, d in ((X3, XW2 - w, YV - .2, 98.7), (XK, XC - w, 98.7, YK)): M.face(t, [(a, c, F), (b, c, F), (b, d, F), (a, d, F)])
    for a, b, c, d in ((XW2 - w, XW2, YV - .2, 98.7), (XC - w, XC, 98.7, YK)): M.face(g, [(a, c, F), (b, c, F), (b, d, F), (a, d, F)])
    M.box('tile_wing', XW2 - .42, XW2 + .02, 89.9, 98.72, F - .52, F - .002, 'd'); M.box('wall_cream', X3 + .1, XC, 98.72, YK, F - .30, F - .002, 'd')
    for x, y in COLS:                                                              # 圓柱：綠色包布、上下黑邊，貼著海報（P1070574）
        M.tube('aggregate_col', [(x, y, F), (x, y, S2)], .45, (36, 20, 12)[q], cap=False, vs=3)
        if y < 95: continue
        for z0, z1, m, r in ((.95, 1.95, 'wrap_green', .459), (.925, .965, 'black', .463), (1.935, 1.975, 'black', .463)): M.tube(m, [(x, y, F + z0), (x, y, F + z1)], r, (48, 24, 12)[q])
        if q < 2:
            for k in range(6): a = [radians(-128 + (k + s) * 6) for s in (0, 1)]; p = [(x + .464 * cos(v), y + .464 * sin(v)) for v in a]; M.face('paper', [(*p[0], F + 1.05), (*p[1], F + 1.05), (*p[1], F + 1.82), (*p[0], F + 1.82)]); [M.face(c, [(x + .466 * cos(a[0]), y + .466 * sin(a[0]), F + z), (x + .466 * cos(a[1]), y + .466 * sin(a[1]), F + z), (x + .466 * cos(a[1]), y + .466 * sin(a[1]), F + z + h), (x + .466 * cos(a[0]), y + .466 * sin(a[0]), F + z + h)]) for c, z, h in (('pl_blue', 1.72, .05), ('peach', 1.46, .16), ('court_yellow', 1.16, .14)) if 0 < k < 5]
    for x, y in PILS + ((32.72, 90.17),): M.box('tile_wing', x - .27, x + .27, y - .25, y + .25, F, S2, 'dt'); q == 0 and M.box('white_clean', x - .278, x - .27, y - .04, y + .04, F + .52, F + .64, 'r')
    M.box('tile_wing', 30.9, 32.45, 98.32, 98.68, S2 - .46, S2, 't'); M.box('tile_wing', XW2 - .46, XW2 - .06, 90.4, 98.25, S2 - .46, S2, 't')
    Y = [90.4] + [y for _, y in PILS]; Y = [(Y[0], Y[1] - .25), (Y[1] + .25, Y[2] - .25), (Y[2] + .25, Y[3] - .25)]; x = 32.86; r = 'rail_teal'       # 面向庭園的欄杆：粗扶手、成對立管、扁鐵欄（P1070610）
    for a, b in Y:
        M.box('aggregate_col', XW2 - .30, XW2 + .03, a, b, F, F + .20, 'd'); M.tube(r, [(x, a, F + 1.10), (x, b, F + 1.10)], .042, (16, 10, 6)[q]); [M.tube(r, [(x, a, F + h), (x, b, F + h)], .018, (8, 6, 4)[q]) for h in (.30, .82)]; n = max(1, round((b - a) / 1.45))
        for i in range(n if b - a > 1.5 else 1): y = mix(a, b, (i + .5) / n); [M.tube(r, [(x, y + s, F + .2), (x, y + s, F + 1.08)], .021, (10, 7, 4)[q]) for s in (-.075, .075)]
        for i in range(round((b - a) / .125) if q == 0 else 0): y = a + .06 + i * .125; M.box(r, x - .008, x + .008, y - .022, y + .022, F + .30, F + .82, 'dt')
    # 西側教室窗：洗石子窗台、綠框（P1070574 右側）
    M.box('aggregate_col', XC - .34, XC, 98.76, YK, F, F + .34, 'dr'); L = M.edge((XC, YK), (XC, 98.75))
    M.box('tile_wing', 0, L, 0, .1, F + .34, F + .92, 'b'); M.face('win_dark', [(0, .06, F + .92), (L, .06, F + .92), (L, .06, F + 2.55), (0, .06, F + 2.55)]); M.box('tile_wing', 0, L, 0, .1, F + 2.55, S2, 'b')
    for i in range(5):
        a, b = mix(0, L, i / 5), mix(0, L, (i + 1) / 5); M.box('tile_wing', a, a + .16, -.02, .1, F + .92, F + 2.55, 'b'); a += .16; [M.box('lib_green', *s, F + u, F + v, 'b') for s, u, v in (((a, b, -.01, .06), .92, 1.0), ((a, b, -.01, .06), 2.47, 2.55), ((a, b, -.01, .06), 1.92, 1.98))]
        for k in range(4 if q < 2 else 0): s = mix(a, b - .05, k / 3); M.box('lib_green', s, s + .05, -.005, .06, F + .92, F + 2.55, 'btd')
        if q == 0: M.face('curtain', [(a + .06, .055, F + 1.0), (a + .42, .055, F + 1.0), (a + .42, .055, F + 1.92), (a + .06, .055, F + 1.92)])
    M.X = Matrix(); M.box('door_oak', 29.6, 31.4, 90.4, 90.46, F, F + 2.2, 'df'); [M.box('lib_green', a, b, 90.4, 90.48, F, F + 2.28, 'df') for a, b in ((29.52, 29.6), (30.47, 30.53), (31.4, 31.48))]; M.box('lib_green', 29.52, 31.48, 90.4, 90.48, F + 2.2, F + 2.28, 'f')        # 走廊北端的門（推估）
    for x, y in ((29.5, 92.6), (30.0, 96.2), (32.0, 93.4), (31.4, 100.6), (31.6, 104.4), (24.2, 99.8), (24.2, 103.6), (27.6, 102.6), (19.6, 101.4), (27.6, 107.2)) if q < 2 else ():       # 嵌燈
        n = (20, 10)[q]; z = (SOF if x < 26.4 else S2) - .004; p = lambda r, h: [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), h) for i in range(n)]
        for A, B in ((p(.115, z), p(.105, z - .014)), (p(.105, z - .014), p(.08, z - .010))): [M.face('white_clean', [A[(i + 1) % n], A[i], B[i], B[(i + 1) % n]], smooth=True) for i in range(n)]
        M.face('porch_lamp', p(.081, z - .008)[::-1])
    if q == 0: M.box('red', 32.05, 32.13, YK - .8, YK - .72, F + 2.62, F + 2.76); [M.box('card' if 'card' in FLAT else 'wood', XC - .33, XC - .06, y, y + .36, F + .34, F + .34 + h, 'd') for y, h in ((100.1, .26), (100.55, .18), (102.6, .22))]          # 窗台上的紙箱
def entry(M): flights(M); stringer(M); railing(M); walls_(M); stairwell(M); corridor(M)
def build(): lods('Campus_EntryStair', entry, 'Buildings', .005, lift=CL)
def solids(floors):
    """上層地坪與障礙物帶高度：地坪第 8 欄為 1 表示要從同高處走上去；障礙物第 5、6 欄是作用的高度範圍（絕對高程）"""
    f = lambda a, b, c, d, z0, z1: floors.append([round(v, 3) for v in (a, b, c, d, CL + z0, CL + z1, 0, 1)]); hi = lambda z0, z1, *r: St.SOLIDS.append([round(v, 2) for v in (*r, CL + z0, CL + z1)])
    n = 6; A = lambda x: YO(x) + TW
    for i in range(n): a, b = mix(X0, X1, i / n), mix(X0, X1, (i + 1) / n); h = lambda x: DZ + R_ + (ZL - DZ - R_) * (x - X0) / (X1 - X0); f(a, b, yn((a + b) / 2), YO(max(a, XA)), h(a), h(b))
    for i in range(n): a, b = mix(X2, X3, i / n), mix(X2, X3, (i + 1) / n); h = lambda x: ZL + (F - ZL) * (x - X2) / (X3 - X2); f(a, b, yn((a + b) / 2), YO(a), h(a), h(b)); hi(ZL - .2, 6, a, b, yn(b) - .3, yn(b) + .06)
    f(X1, X2, YN0, YO(X1), ZL, ZL); f(X3, XW2, YV - .2, 98.7, F, F); f(X3, XK, 98.7, YO(X3), F, F); f(XK, XC, 98.7, YK, F, F)
    # 樓梯間：第一段、折返平台、第二段、二樓平台與開口
    f(XM, XS, YM - 1.05, YM, ZL, DZ); f(XL, XM, A(XL), YS_, ZL, ZL); f(XM, XS, YM, YS_, ZL, F); f(XS, XK, A(XK), YS_, F, F)
    hi(-.5, 1.0, 23.2, 26.4, 98.2, YO(26.4)); hi(1.2, 7, XM, XS, YM, YM + .12); hi(-.5, 1.6, XM, XS, YM, YM + .12); hi(2.9, 7, XS - .1, XS, A(XS), YM); hi(1.2, 7, XL - .3, XL, 105.8, YS_); hi(1.2, 7, XL, XK, YS_, YS_ + .3); hi(2.5, 7, XK - .1, XK + .05, YK - .08, YS_); hi(-.5, 1.4, XL, XM, YM, YS_)
    m = 24
    for i in range(m):                                                              # 斜牆切段；一樓西段（門廳上方）只擋二樓的人
        a, b = mix(XA, XK, i / m), mix(XA, XK, (i + 1) / m); y, e = YO(b), YO(a) + TW; hi(-.5 if a < 28.4 else 2.5, 7, a, b, y, e)
    for i in range(3): a, b = mix(LX, XA, i / 3), mix(LX, XA, (i + 1) / 3); s = lambda x: mix(YP, YO(XA), (x - LX) / (XA - LX)); hi(-.5, 7, a, b, s(b), s(a) + .3)
    for i in range(4): a, b = mix(X0 - .05, 22.4, i / 4), mix(X0 - .05, 22.4, (i + 1) / 4); hi(-.5, 6, a, b, yn(a) - .10, yn(b) + .10)
    hi(-.5, 6, 22.4, X2, YN0 - .1, YN0 + .12)
    hi(2.5, 7, XK, XC, YK, YK + .3); hi(2.5, 7, XC - .20, XC + .3, 99.0, YK); hi(2.5, 7, XE_ - .06, X3 + .16, YV, YE); hi(2.5, 7, 32.68, 33.2, 90.2, 98.8); hi(2.5, 7, X3, XW2, 90.1, 90.42)
    for x, y in COLS: hi(2.5, 7, x - .40, x + .40, y - .40, y + .40)
    for x, y in PILS: hi(2.5, 7, x - .27, x + .27, y - .25, y + .25)

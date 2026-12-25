"""教學區校舍外觀：圖書資訊大樓、教學大樓、前排校舍東端的室外梯、田徑場西側各棟、西側棚架與廚房一帶。座標同 2_build_scene.py，z=0 為 CL（6.5 m）。
照片對照：圖書資訊大樓2.jpg（東面正視，立面比例由此反算）、圖書資訊大樓.jpg（格柵、入口、窗板顏色）、圖書資訊大樓前.jpg（北側轉角、入口內部、大台階）、
操場空拍1～3.jpg（屋頂與南、西、北面）、空拍圖.jpg（平面、棚架與低矮建築）。
東面的 u 由南往北量。低矮建築只有空拍圖可對照：位置與屋頂照圖，高度與立面是推估。"""
from lib_campus import *; from lib_slope import STEP_S, annex_south
F, H1, FX = 3.6, 18.0, 22.3                                                      # 樓高、簷口高、教學大樓東牆面 x
ROW_E = 5.7                                                                     # 前排校舍東段一樓地坪（lib_row.py 的 ZE）
NW_, BAR, SW_, AL_ = (FX, 39.6, 74.4, 81.4), (FX, 33.0, 81.4, 98.3), (26.0, 45.4, 98.3, 110.0), (32.0, 41.0, 110.0, 118.4)
LX, LX1, LY0, LY1, LH, SOF, YP = 17.6, 32.0, 98.6, 118.4, 12.0, 6.72, 107.9      # 圖書資訊大樓：東、西、北、南牆面，牆頂、入口天花高、入口南牆
TWR = (21.3, 28.0, 99.8, 106.4)                                                  # 塔樓
DX, DY, DZ, NS, ST_, SR = 13.0, (72.2, 118.36), .10, 6, .66, .25                 # 平台：最上階 x、南北範圍、高度、級數、踏面、級高
YN, XN = 82.3, 13.0 - 3 * .66                                                    # 上三階只到 YN；以北改成矮牆，牆在 x = XN
CAN = (26.66, 90.4, 9.26)                                                        # 紅色雨遮外緣圓弧：圓心、半徑
PIL = (94.5, 90.4, 86.3)                                                         # 東面一樓圓柱

# ============ 共用 ============
def tall(M, x0, x1, z0, z1, d, blind=.22):
    """深色鋁窗：上段墨綠遮陽板，下段推拉窗與氣窗"""
    q = Q(); h = z1 - z0; g, t = z1 - h * .30, z0 + h * .20; M.face('win_dark', [(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)]); M.box('lib_green', x0, x1, d - .05, d, g, z1, 'b')
    if q == 2: return
    n = 2 if x1 - x0 < 1.6 else 4
    for z in (t, z0): M.box('steel_dark', x0, x1, d - .06, d, z, z + .05, 'b')
    for i in range(n + 1): x = mix(x0, x1 - .045, i / n); M.box('steel_dark', x, x + .045, d - .06, d, z0, g, 'btd')
    if q == 0 and R(0, 1) < blind:
        for i in range(n): a, b = mix(x0, x1, i / n) + .05, mix(x0, x1, (i + 1) / n) - .01; M.face('curtain', [(a, d - .014, t + .05), (b, d - .014, t + .05), (b, d - .014, g), (a, d - .014, g)])
def louvre(M, x0, x1, z0, z1, nx, nz, d=.28, e0=0, e1=0, blind=0):
    """玻璃外的墨綠鋼格柵：直桿貼近玻璃，橫桿外挑並伸出兩側"""
    q = Q(); m = 'lib_green'; M.face('win_dark', [(x0, -.02, z0), (x1, -.02, z0), (x1, -.02, z1), (x0, -.02, z1)])
    for i in range(nx + 1): x = mix(x0, x1 - .07, i / nx); M.box(m, x, x + .07, -d + .06, -.021, z0, z1, 'b')
    k = nz if q < 2 else max(2, nz // 2)
    for i in range(k + 1): z = mix(z0, z1 - .07, i / k); M.box(m, x0 - e0, x1 + e1, -d - .08, -d + .055, z, z + .07, '')
    if q == 0:
        for i in range(k + 1): z = mix(z0, z1 - .07, i / k); [M.tube(m, [(x + .035, -d, z), (x + .035, -.03, z - .10)], .016, 6) for x in [mix(x0, x1 - .07, j / nx) for j in range(nx + 1)]]
        for i in range(nx):
            for j in range(nz):
                if R(0, 1) < blind: a, b, s, t = mix(x0, x1, i / nx) + .09, mix(x0, x1, (i + 1) / nx) - .02, mix(z0, z1, j / nz) + .08, mix(z0, z1, (j + 1) / nz) - .02; M.face('curtain', [(a, -.030, s), (b, -.030, s), (b, -.030, t), (a, -.030, t)])
def corbel(M, x, z, o=.9, w=.13, m='wall_ash'):
    """簷下斜撐托座（M.edge 座標，z 為簷板底）"""
    f, g = [[(x + s * w, y, h) for y, h in ((0, z - .62), (-.10, z - .62), (-o, z - .16), (-o, z), (0, z))] for s in (-1, 1)]; M.face(m, f); M.face(m, g[::-1])
    for i in range(1, 3): M.face(m, [f[i + 1], f[i], g[i], g[i + 1]])
    M.face(m, [f[1], f[0], g[0], g[1]])
def pillar(M, x, y, z0, z1, r=.42, m='wall_ash', skirt=True):
    M.tube(m, [(x, y, z0), (x, y, z1)], r, 36, cap=False)
    if skirt and Q() < 2: M.tube('white_clean', [(x, y, DZ), (x, y, 2.0)], r + .012, 36)                                    # 柱腳刷白、貼海報
def flight(M, p, d, w, n, rise, run, m='wall_ash', risers=None, t=.22, sm=None):
    """一段樓梯：p 起點、d 上行方向（單位向量）、w 寬（往行進左側）。sm 為側板材質"""
    X = M.X; e = V((*d, 0)); s = V((-e.y, e.x, 0)); M.X = X @ Matrix(((e.x, s.x, 0, p[0]), (e.y, s.y, 0, p[1]), (0, 0, 1, p[2]), (0, 0, 0, 1))); side = [(0, 0)]
    for i in range(n):
        a, b, z = i * run, (i + 1) * run, (i + 1) * rise; M.face(risers[i % len(risers)] if risers else m, [(a, w, z - rise), (a, 0, z - rise), (a, 0, z), (a, w, z)]); M.face(m, [(a, 0, z), (b, 0, z), (b, w, z), (a, w, z)]); side += [(a, z), (b, z)]
        if Q() == 0: M.box('steel_dark', a - .012, a + .05, .02, w - .02, z + .003, z + .010, 'd')
    L, Z = n * run, n * rise; side += [(L, Z - t - rise * .4), (0, -t if t > .3 else -.02)]; sm = sm or m; M.face(sm, [(x, 0, z) for x, z in side][::-1]); M.face(sm, [(x, w, z) for x, z in side]); M.face(m, [(0, 0, side[-1][1]), (0, w, side[-1][1]), (L, w, side[-2][1]), (L, 0, side[-2][1])]); M.X = X
def ovals(M, m, x0, x1, z0, z1, k, t=.12):
    """挖橢圓孔的欄板（M.edge 座標，外面在 y=0）"""
    w = (x1 - x0) / k; n = (24, 12, 0)[Q()]; zc_, a, b = (z0 + z1) / 2, w * .34, (z1 - z0) * .20
    if not n: M.box(m, x0, x1, 0, t, z0, z1); return
    M.box(m, x0, x1, 0, t, z1 - .001, z1, 'fbd'); M.box(m, x0, x1, 0, t, z0, z0 + .001, 'fbt'); M.face(m, [(x0, t, z0), (x0, 0, z0), (x0, 0, z1), (x0, t, z1)]); M.face(m, [(x1, 0, z0), (x1, t, z0), (x1, t, z1), (x1, 0, z1)])
    for i in range(k):
        xc = x0 + (i + .5) * w; A = [2 * pi * (j + .5) / n for j in range(n)]; I = [(xc + a * cos(u), zc_ + b * sin(u)) for u in A]; O = []
        for u in A: c, s = cos(u), sin(u); f = min(w / 2 / max(1e-6, abs(c)), (z1 - z0) / 2 / max(1e-6, abs(s))); O.append((xc + c * f, zc_ + s * f))
        C = [(xc + sx * w / 2, zc_ + sz * (z1 - z0) / 2) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for j in range(n):
            j1 = (j + 1) % n; p, r = O[j], O[j1]; c = next((c for c in C if (abs(p[0] - c[0]) < 1e-6 and abs(r[1] - c[1]) < 1e-6) or (abs(p[1] - c[1]) < 1e-6 and abs(r[0] - c[0]) < 1e-6)), None) if abs(p[0] - r[0]) > 1e-6 and abs(p[1] - r[1]) > 1e-6 else None
            G = [I[j], p] + ([c] if c else []) + [r, I[j1]]; M.face(m, [(x, 0, z) for x, z in G]); M.face(m, [(x, t, z) for x, z in G][::-1]); M.face(m, [(I[j][0], 0, I[j][1]), (I[j1][0], 0, I[j1][1]), (I[j1][0], t, I[j1][1]), (I[j][0], t, I[j][1])])

# ============ 圖書資訊大樓 ============
def library(M):
    """土黃磁磚量體：東面 L 形格柵、直式金字、挑高入口；屋頂一圈懸空的灰色簷板"""
    q = Q(); o = 'tile_ochre'; L = M.edge((LX, LY1), (LX, LY0)); a, b, us, ub = 1.6, 4.5, 8.8, LY1 - YP                              # 東面
    punch(M, o, 0, us, -1.6, LH, [(a, b, 1.0, 7.6)], .4); tall(M, a, b, 5.0, 7.6, .39, .3); tall(M, a, b, 1.0, 3.6, .39, .3); M.box('wall_ash', a, b, .28, .40, 3.6, 5.0, 'blr'); M.box('wall_ash', -.04, us, -.04, 0, -1.6, .85, 'b')
    M.face(o, [(us, 0, 10.15), (L, 0, 10.15), (L, 0, LH), (us, 0, LH)]); louvre(M, us, ub, .95, 10.15, 1, 15, e0=.32, blind=.10); M.box('lib_green', us - .08, ub + .05, -.36, 0, DZ, .95)
    louvre(M, ub, L, 7.7, 10.15, 6, 4, e1=.34, blind=.10); M.box('lib_green', ub, L + .10, -.10, 0, SOF, 7.70, 'b')
    for i in range(1, 6) if q < 2 else (): x = mix(ub, L, i / 6); M.box('steel', x - .012, x + .012, -.106, -.10, SOF + .02, 7.68, 'b')
    X = M.X.copy()
    for i, ch in enumerate('圖書資訊大樓館'): kai(M, 'gold', ch, .74, X.inverted() @ Matrix(((0, 0, -1, LX - .045), (-1, 0, 0, LY1 - 7.15), (0, 1, 0, 9.45 - i * .98), (0, 0, 0, 1))), .05)
    M.X = Matrix(); St.sign(M, 'lib_plaque', (LX - .42, LY1 - 9.65, 2.3), pi, 1.9, .72, 'steel_dark', .05)
    if q < 2: M.box('black', LX - .16, LX, LY1 - 8.3, LY1 - 8.14, 2.0, 2.45); M.box('black', LX - .16, LX, LY1 - 5.3, LY1 - 5.14, 2.0, 2.45)
    L = M.edge((LX, LY0), (FX, LY0)); w = 3.3; M.face(o, [(0, 0, 10.15), (L, 0, 10.15), (L, 0, LH), (0, 0, LH)]); M.face(o, [(w, 0, 7.7), (L, 0, 7.7), (L, 0, 10.15), (w, 0, 10.15)]); M.face(o, [(3.9, 0, SOF), (L, 0, SOF), (L, 0, 7.7), (3.9, 0, 7.7)])      # 北面：格柵轉角
    louvre(M, 0, w, 7.7, 10.15, 2, 4, e0=.34, blind=.10); M.box('lib_green', -.10, 3.9, -.10, 0, SOF, 7.70, 'b')
    L = M.edge((LX, YP), (30.5, YP)); louvre(M, 0, w, .95, 6.55, 2, 9, e0=.0, blind=.05); M.box('lib_green', .0, w + .05, -.30, 0, DZ, .95, 'b'); M.face(o, [(0, 0, 6.55), (w, 0, 6.55), (w, 0, SOF), (0, 0, SOF)]); M.face(o, [(w, 0, -1.6), (L, 0, -1.6), (L, 0, SOF), (w, 0, SOF)])      # 入口南牆：格柵、壁畫
    M.X = Matrix(); St.sign(M, 'lib_mural', (LX + 6.3, YP - .05, 4.75), St.NORTH, 5.2, 2.25, 'wood', .04); M.face('wall_white', [(LX, YP, SOF), (30.5, YP, SOF), (30.5, LY0, SOF), (LX, LY0, SOF)])
    pillar(M, LX + 2.3, 104.2, -1.6, SOF); pillar(M, FX - .4, LY0 + .7, -1.6, SOF, .46); M.tube('white_clean', [(FX - .75, LY0 + 1.25, DZ), (FX - .75, LY0 + 1.25, SOF)], .06, 10)
    # 入口內部：平台、彩色台階、二樓樓板與透空的後牆
    M.box('wall_ash', FX - .02, 30.5, 98.32, YP, -1.9, DZ, 'd')
    flight(M, (21.2, 99.9, DZ), (1, 0), 3.4, 14, .25, .37, 'wall_cream', ('pl_red', 'orange', 'yellow', 'post_green', 'pl_blue', 'maroon'), .4); M.box('wall_ash', 26.38, 30.5, 98.32, YP, 3.3, 3.6)
    for y in (99.86, 103.34): handrail(M, [(21.2, y, DZ + .1), (26.38, y, 3.6), (30.4, y, 3.6)], .95, 'lib_green', 1.1)
    L = M.edge((30.5, YP), (30.5, 98.32)); punch(M, 'wall_cream', 0, L, DZ, SOF, [(1.0, 4.2, 3.9, 6.3), (5.2, 8.6, 3.9, 6.3)], .3); [tall(M, s, t, 3.9, 6.3, .3, 0) for s, t in ((1.0, 4.2), (5.2, 8.6))]; [M.box('white_clean', x - .02, x + .02, -.10, -.06, 3.62, 4.6, 'd') for x in rib_w(40, .1, L - .1)] if q == 0 else None; M.box('white_clean', .05, L - .05, -.11, -.05, 4.6, 4.65)
    # 南面：三列窗，窗間灰板；一樓開口較寬
    L = M.edge((LX1, LY1), (LX, LY1)); C = [(1.6, 3.5), (5.9, 7.8), (10.2, 12.1)]; G = [(1.1, 3.7), (5.4, 8.3), (9.7, 12.8)]; d = .45; punch(M, o, 0, L, -3, LH, [(s, t, 4.3, 10.1) for s, t in C] + [(s, t, .5, 3.1) for s, t in G], d)
    for i, (s, t) in enumerate(C): window(M, s, t, 8.1, 10.1, 3, 2, d, None, None); window(M, s, t, 4.3, 6.2, 3, 2, d, None, None); M.box('wall_ash', s, t, d - .10, d, 6.2, 8.1, 'blr'); ac(M, s + .06, 8.2 if i == 2 else 4.4, d); ac(M, s + .92, 8.2, d) if i == 2 else None
    for s, t in G: window(M, s, t, .5, 3.1, 4, 2, d, 'win_dark', None); M.box('gym_grey', s - .1, t + .1, -.30, 0, 3.12, 3.26, 'b')
    pipe(M, .25, -3, LH - .2, 0, 'white_clean', .06); pipe(M, L - .5, -3, LH - .2, 0, 'white_clean', .06)
    L = M.edge((LX1, 110.0), (LX1, LY1)); punch(M, o, 0, L, 6, LH, [(s, s + 1.7, 8.2, 10.1) for s in (1.4, 5.0)], .3); [window(M, s, s + 1.7, 8.2, 10.1, 3, 2, .3, None, None) for s in (1.4, 5.0)]
    # 屋頂：女兒牆內側、懸空簷板與短柱
    M.X = Matrix(); zr = 11.35; M.face('concrete', [(LX, 110, zr), (LX1, 110, zr), (LX1, LY1, zr), (LX, LY1, zr)]); M.face('concrete', [(LX, LY0, zr), (26, LY0, zr), (26, 110, zr), (LX, 110, zr)])
    M.box('wall_white', LX, LX + .3, LY0, LY1, zr, LH, 'dlfb'); M.box('wall_white', LX + .3, LX1, LY1 - .3, LY1, zr, LH, 'dblr'); M.box('wall_white', LX + .3, FX, LY0, LY0 + .3, zr, LH, 'dflr'); M.box('wall_white', LX1 - .3, LX1, 110, LY1 - .3, zr, LH, 'drfb')
    z0, z1 = 12.32, 12.62; g = 'wall_ash'; M.box(g, LX - .95, LX + .85, LY0 - .9, LY1 + .95, z0, z1); M.box(g, LX + .85, LX1 + .7, LY1 - .85, LY1 + .95, z0, z1, 'l'); M.box(g, LX + .85, FX - .1, LY0 - .9, LY0 + .8, z0, z1, 'l')
    for y in rib_w(8, LY0, LY1): M.box(g, LX - .62, LX + .26, y - .11, y + .11, LH, z0, 'dt'); M.box(g, LX - .62, LX, y - .11, y + .11, LH - .26, LH, 'rt')
    for x in rib_w(5, LX + 1, LX1): M.box(g, x - .11, x + .11, LY1 - .26, LY1 + .62, LH, z0, 'dt'); M.box(g, x - .11, x + .11, LY1, LY1 + .62, LH - .26, LH, 'ft')
    if q < 2:
        for x, y in ((LX - .5, LY1 + .4), (LX + .3, LY1 + .3)): M.tube('steel_dark', [(x, y, z1), (x, y, z1 + .4)], .03, 8); M.box('black', x - .22, x + .18, y - .2, y + .2, z1 + .4, z1 + .68)      # 東南角的探照燈
        for x, y in ((24.4, 114.6), (26.0, 114.6), (29.4, 113.0)): M.box('wall_white', x - .6, x + .6, y - .45, y + .45, zr, zr + .25, 'd'); M.box('ac_white', x - .5, x + .5, y - .2, y + .2, zr + .25, zr + 1.15, 'd')
    # 西段：兩層，屋頂有混凝土棚架
    x0, x1, y0, y1 = AL_; H = 7.4; L = M.edge((x1, y1), (x0, y1)); C = [(s, s + 2.0) for s in (.9, 3.7, 6.4)]; punch(M, o, 0, L, -3, H, [(s, t, z, z + 2.1) for s, t in C for z in (.8, 4.5)], .4); [window(M, s, t, z, z + 2.1, 3, 2, .4, None, None) for s, t in C for z in (.8, 4.5)]; ac(M, 1.0, .9, .4); ac(M, 6.5, 4.6, .4)
    L = M.edge((x1, y0), (x1, y1)); C = [(s, s + 1.6) for s in (1.2, 5.2)]; punch(M, o, 0, L, -3, H, [(s, t, z, z + 1.7) for s, t in C for z in (1.0, 4.6)], .3); [window(M, s, t, z, z + 1.7, 3, 2, .3, None, None) for s, t in C for z in (1.0, 4.6)]; pipe(M, .3, -3, H, 0, 'white_clean', .06)
    M.X = Matrix(); slab(M, x0 + .02, x1 + .7, y0, y1 + .7, H, 'fl'); P = off(rect(x0 + .02, x1, y0 + .02, y1), -.02); M.stack('wall_white', [(P, H + .22), (P, H + 1.1), (off(P, -.18), H + 1.1), (off(P, -.18), H + .23)], False)
    for y in rib_w(4, 110.5, 117.9): M.box('wall_ash', x0 + .4, x1 - .4, y - .12, y + .12, 9.9, 10.2)
    for x in (x0 + .7, (x0 + x1) / 2, x1 - .7): M.box('wall_ash', x - .12, x + .12, 110.5, 117.9, 10.2, 10.45); [M.box('wall_ash', x - .12, x + .12, y - .12, y + .12, H + .2, 9.9, 'td') for y in (111.6, 116.8)]
    canopy(M)
def canopy(M):
    """教學大樓東面的紅色弧形鋼雨遮：工字鋼外緣、放射肋、採光板，三根圓柱各拉兩支斜桿"""
    q = Q(); cx, cy, r = CAN; m = 'canopy_red'; z = 4.35; xi = FX - .06; am = math.acos((cx - xi) / r) - .005; n = (36, 18, 10)[q]; A = [pi - am + 2 * am * i / n for i in range(n + 1)]; p = lambda a, k=r: (cx + k * cos(a), cy + k * sin(a))
    for a, b in zip(A, A[1:]):
        for r0, r1, z0, z1 in ((r - .05, r, z + .05, z + .33), (r - .17, r + .10, z, z + .05), (r - .17, r + .10, z + .33, z + .38)) if q < 2 else ((r - .06, r + .06, z, z + .38),):
            c = [(*p(a, r1), 0), (*p(b, r1), 0), (*p(b, r0), 0), (*p(a, r0), 0)]; B, T = [(x, y, z0) for x, y, _ in c], [(x, y, z1) for x, y, _ in c]; M.face(m, T[::-1]); M.face(m, B); M.face(m, [B[1], B[0], T[0], T[1]]); M.face(m, [B[3], B[2], T[2], T[3]])
        (x, y), (u, v) = p(a, r - .06), p(b, r - .06); both(M, 'acrylic', [(u, v, z + .425), (x, y, z + .425), (xi, y, z + .475), (xi, v, z + .475)])      # 採光板
    ya, yb = p(A[-1])[1], p(A[0])[1]; ya, yb = min(ya, yb), max(ya, yb); M.box(m, xi - .12, xi, ya, yb, z, z + .40)
    for i in range(1, (14, 8, 4)[q]): y = mix(ya, yb, i / (14, 8, 4)[q]); x = cx - math.sqrt(max(0, r * r - (y - cy) ** 2)) + .06; M.box(m, x, xi - .12, y - .05, y + .05, z + .08, z + .33, 'lr'); M.box(m, x, x + .10, y - .05, y + .05, z + .39, z + .55, 'd') if q < 2 else None
    for y in PIL:
        x = cx - math.sqrt(r * r - (y - cy) ** 2) + .5
        for s in (-1, 1): M.tube(m, [(FX - .02, y + s * .10, z + 1.55), (max(x, 19.0), y + s * 1.25, z + .42)], .045, 10)
        M.box(m, FX - .10, FX, y - .22, y + .22, z + 1.35, z + 1.75, 'r')

# ============ 教學大樓 ============
def grid_e(M):
    """東立面：灰色樓板帶之間，窗、奶油色柱、窗、紅磚依序排列，逐層左右錯開"""
    q = Q(); L = M.edge((FX, TWR[2]), (FX, BAR[2])); g = 'wall_ash'; uo = TWR[2] - PIL[1]; ww, wa, wb = 1.2, .62, 1.07
    for f in range(1, 5):
        z = f * F; u0 = uo if f == 1 else 0; M.box(g, u0, L, 0, .42, z - (.38 if f > 1 else .55), z + .92, 'b'); M.box('gym_grey', u0, L, .10, .42, z + F - .62, z + F - .38, 'btd'); u, k = L, 0; lim = 1.6 if f >= 3 else u0
        if f >= 3: M.box('black', 0, 1.5, .40, .42, z, z + F - .38, 'btdlr'); M.box('wall_white', 1.5, 1.68, .0, .42, z + .92, z + F - .38, 'btd')      # 陽台門洞
        while u > lim + .2:
            a = max(lim, u - ww); tall(M, a, u, z + .92, z + F - .62, .30); u = a; w = wa if (k + f) % 2 == 0 else wb; a = max(lim, u - w)
            if q == 0 and (k * 5 + f * 3) % 7 == 0: M.box('ac_white', u + .16, u + .90, -.05, .28, z + .98, z + 1.52); M.tube('mat_dark', [(u + .42, -.052, z + 1.25), (u + .42, -.056, z + 1.25)], .19, 12)
            if u > lim + .02: M.box(*(('wall_white', a, u, -.02) if w == wa else ('brick_tan', a, u, .08)), .42, z + .92, z + F - .38, 'btd')
            u = a; k += 1
    M.box(g, 0, L, 0, .42, H1 - .38, H1, 'bt'); M.box('white_clean', TWR[2] - LY0, uo - .02, -.02, .30, SOF - .03, SOF + .22, 'b'); M.box(g, 0, uo, 0, .42, 2 * F - .5, 2 * F - .38, 't'); M.box(g, uo - .3, uo + .001, .0, .42, F, 2 * F - .38, 'btd')
    for i, x in enumerate((TWR[2] - 98.0, 5.9, 10.0, 14.1)): corbel(M, x, H1)
    pipe(M, 1.75, 2 * F, H1 - .1, -.02, 'white_clean', .05); M.X = Matrix()
def end_e(M):
    """東面北段：兩列小窗，窗下彩色板（由下往上）"""
    L = blank(M, (FX, 81.4), (FX, NW_[2]), -3, H1)
    for f in range(5):
        z = f * F
        for a, c in ((1.55, ('peach', 'lib_green', 'court_yellow', 'lib_green', 'lib_green')[f]), (4.20, ('lib_green', 'lib_green', 'lib_green', 'pl_blue', 'red')[f])):
            window(M, a, a + 1.3, z + 2.2, z + 3.2, 2, 1, 0, 'win_dark', None); M.box(c, a, a + 1.3, -.03, 0, z + 1.18, z + 2.16, 'b'); M.box('wall_ash', a, a + 1.3, -.018, 0, z - .30, z + 1.15, 'b') if f else None
    for x in (.3, L - .5): corbel(M, x, H1)
    M.X = Matrix()
def teach(M):
    """五層 L 形教學大樓：綠瓦斜屋頂、東面一樓架空、挑高入口、東南角塔樓"""
    q = Q(); c = lambda r: rect(*r); inn = lambda r, d=.4: off(rect(*r), -d); W_ = 'wall_white'; S2 = 2 * F - .5
    for r, z0, z1 in ((inn(NW_), -3, H1), (rect(FX + .43, 32.6, 81.0, 90.4), F - .5, H1), (rect(FX + .43, 32.6, 90.4, 98.7), S2, H1), (rect(27.2, 32.6, 90.4, 94.1), F - .5, S2), (rect(26.4, 45.0, 97.9, 109.6), S2, H1), (rect(31.0, 45.0, 98.7, 109.6), -3, S2)): M.stack(W_, [(r, z0), (r, z1)])
    N, W = c(NW_), c(SW_)
    L = blank(M, N[0], N[1], -3, H1)                                             # 北端山牆：三層橫窗、中央一列窗與百葉
    for f in (1, 2, 3): window(M, .8, 3.2, f * F + 1.95, f * F + 2.55, 5, 1, 0, 'win_dark', 'gym_grey')
    for f in (0, 1, 2, 3): window(M, 8.2, 9.7, f * F + .95, f * F + 2.75, 2, 2, 0, 'win_dark', 'gym_grey'); (M.box('louvre', 9.75, 10.5, -.10, 0, f * F + .95, f * F + 2.75, 'b') if f < 3 else None)
    for f in (1, 3): window(M, 13.6, 15.6, f * F + .55, f * F + 1.15, 4, 1, 0, 'win_dark', 'gym_grey')
    M.box(W_, 11.0, 13.2, -.85, 0, 4 * F - .3, 5 * F - .6); M.box('gym_grey', 10.95, 13.25, -.9, 0, 4 * F - .42, 4 * F - .3); M.face('shutter', [(11.2, -.856, 4 * F + .3), (12.7, -.856, 4 * F + .3), (12.7, -.856, 4 * F + 2.3), (11.2, -.856, 4 * F + 2.3)])
    L = blank(M, N[1], N[2], -3, H1)                                             # 西端塔樓：一列窗，窗下橘紅磚，上緣橫紋
    for f in range(5): window(M, 4.4, 5.6, f * F + 1.0, f * F + 2.7, 1, 2, 0, 'win_dark', None); (M.box('brick_tan', 4.4, 5.6, -.05, 0, f * F + .25, f * F + .98, 'b') if f else None)
    bays(M, N[2], (BAR[1], NW_[3]), F, 4, 2); bays(M, (BAR[1], BAR[2]), (BAR[1], 94.1), F, 4, 3); bays(M, (BAR[1], 94.1), (BAR[1], BAR[3]), 2 * F, 3, 1); bays(M, (BAR[1], SW_[2]), (SW_[1], SW_[2]), F, 4, 3)
    grid_e(M); end_e(M)
    L = blank(M, W[1], W[2], -3, H1 + .3)                                        # 西南翼端牆：三、四樓小陽台
    for f in (2, 3, 4):
        z = f * F; window(M, 1.3, 2.9, z + .1, z + 2.5, 2, 2, 0, 'win_dark', None); M.box('wall_ash', .8, 3.5, -.85, 0, z - .15, z, ''); M.box('brick_tan', .8, 3.5, -.85, -.72, z - 1.1, z - .15); M.box('brick_tan', .8, 3.5, -.03, 0, z - 1.1, z - .15, 'b')
        for i in range(14 if q == 0 else 0): M.box('steel_dark', .82 + i * .2, .85 + i * .2, -.80, -.77, z, z + .9, 'd')
        M.box('steel_dark', .8, 3.5, -.81, -.76, z + .9, z + .95) if q < 2 else None
    bays(M, W[2], W[3], F, 4, 5); L = M.edge(W[2], W[3]); M.box(W_, 0, L, 0, .42, -3, F - .5); L = M.edge((SW_[0], 110), (SW_[0], TWR[3])); M.box(W_, 0, L, 0, .42, 11.3, H1); M.X = Matrix()
    # 架空層：東側圓柱、西側方柱、二樓樓板、北上的室外梯
    for y in PIL: pillar(M, FX + .42, y, -2, S2 if y > 94 else F - .5)
    for x in ((BAR[0] + BAR[1]) / 2, BAR[1] - .35):
        for y in rib_w(4, BAR[2], BAR[3]): M.box(W_, x - .28, x + .28, y - .28, y + .28, -2, F - .49, 'd')
    for y in rib_w(4, BAR[2], 90.4) if q < 2 else (): M.box(W_, BAR[0] + .85, BAR[1] - .4, y - .2, y + .2, F - .95, F - .505, 't')
    M.box('wall_ash', 25.6, 32.55, 90.37, 98.28, F - .3, F); flight(M, (23.7, 97.6, DZ), (0, -1), 1.8, 14, .25, .45, 'wall_ash', None, .4)
    handrail(M, [(25.5, 97.6, DZ + .1), (25.5, 91.3, F)], .95, 'lib_green', 1.1); handrail(M, [(25.7, 98.2, F), (25.7, 91.4, F)], .95, 'lib_green', 1.1)
    if q < 2: M.box('white_clean', 32.85, 32.95, 94.1, 98.3, F + .95, F + 1.05); [M.box('white_clean', 32.87, 32.93, y - .03, y + .03, F, F + .95, 'td') for y in rib_w(22, 94.1, 98.3)]
    if q < 2: f = [(21.0, 81.0, DZ), (21.0, 76.4, DZ), (21.0, 76.4, DZ + .75), (21.0, 81.0, DZ + 1.15)]; both(M, 'rail_teal', f, d=.05); M.tube('rail_teal', [f[2], f[3]], .035, 10); [M.tube('rail_teal', [(21.0, y, DZ), (21.0, y, DZ + .9)], .03, 8) for y in (76.4, 78.7, 81.0)]      # 無障礙坡道欄板
    # 屋頂：灰色厚簷板、綠瓦；北端與西南翼高出一截
    g = 'wall_ash'; e, w, a, b = 21.25, 34.0, 73.4, 104.0; M.box(g, e, w, a, TWR[2] - .02, H1, H1 + .42); M.box(g, w, 40.5, a + .1, 82.3, H1, H1 + .30, 'l'); xm, z, zr = 27.62, H1 + .44, H1 + 3.3; T = 'roof_slate'
    roof_face(M, [(e, TWR[2], z), (e, a, z), (xm, a + 5, zr), (xm, TWR[2], zr)], .50, .085, True, 2.0, T); roof_face(M, [(e, a, z), (w, a, z), (xm, a + 5, zr), (xm, a + 5, zr)], .50, .085, True, 2.0, T); roof_face(M, [(w, a, z), (w, b, z), (xm, b, zr), (xm, a + 5, zr)], .50, .085, True, 2.0, T); M.tube(T, [(xm, a + 5, zr + .02), (xm, b, zr + .02)], .13, 8); [M.tube(T, [(x, a, z), (xm, a + 5, zr)], .11, 8) for x in (e, w)]
    P = rect(24.4, 39.4, 74.7, 81.0); M.stack(W_, [(P, H1 + .1), (P, H1 + 2.5)]); hip(M, 24.4, 39.4, 74.7, 81.0, H1 + 2.8, 2.1, 1.0, T, eave=g)
    for k in (0, 1, 2): M.stack('stripe_tan', [(off(P, .02), H1 + 1.45 + k * .32), (off(P, .02), H1 + 1.54 + k * .32)], False)
    hip(M, *SW_, H1 + .42, 3.7, 1.0, T, eave=g)
    if q < 2: [M.tube('steel', [(x, y, zr - .3), (x, y, zr + h)], .025, 8) for x, y, h in ((27.0, 83.6, 2.2), (27.5, 83.9, 1.5), (26.6, 84.3, 1.2))]      # 天線
    # 塔樓：米黃橫紋、東南轉角整片格柵
    P = c(TWR); M.stack(W_, [(P, 11.3), (P, 22.0)]); hip(M, *TWR, 22.3, 2.2, 1.05, T, eave=g); u, v = (TWR[0] + TWR[1]) / 2, (TWR[2] + TWR[3]) / 2; M.tube('white_clean', [(u, v, 24.4), (u, v, 26.4)], .05, 8)
    for i in range(4):
        L = M.edge(P[i], P[(i + 1) % 4]); [M.box('stripe_tan', -.02, L + .02, -.022, 0, h, h + .11, 'b') for h in (20.0, 20.65, 21.3)]; M.box('brick_tan', L / 2 - .16, L / 2 + .16, -.04, 0, 19.95, 21.45, 'b'); [corbel(M, x, 22.02, .95) for x in (.16, L - .16)]
        if i in (2, 3): s, t = (L - 2.2, L) if i == 2 else (0, 2.2); louvre(M, s, t, 13.6, 18.8, 2, 8, .34, .18 if i == 2 else .42, .42 if i == 2 else .18, .05); M.box('lib_green', s - (0 if i == 3 else .1), t + (0 if i == 2 else .1), -.40, 0, 18.8, 18.92, 'b')
    M.X = Matrix(); o = 'tile_ochre'; x, y0, y1, z = 20.45, 98.3, 101.3, 4 * F - .15                                                   # 五樓的土黃小陽台
    M.box(o, x, FX, y0, y1, z - .25, z); L = M.edge((x, y1), (x, y0)); punch(M, o, 0, L, z, z + 1.45, [(.75, 2.35, z + .45, z + 1.15)], .12); M.face(o, [(L, .12, z), (0, .12, z), (0, .12, z + 1.45), (L, .12, z + 1.45)]) if q == 2 else None
    if q < 2: [M.box('white_clean', s - .02, s + .02, .03, .09, z + .45, z + 1.15, 'td') for s in rib_w(9, .75, 2.35)]; [M.box('white_clean', .75, 2.35, .035, .085, h - .02, h + .02, 'lr') for h in rib_w(4, z + .45, z + 1.15)]
    M.X = Matrix(); M.box(o, x + .12, FX, y0, y0 + .12, z, z + 1.45, 'dlr'); M.box(o, x + .12, TWR[0], y1 - .12, y1, z, z + 1.45, 'dlr'); M.box(o, x, x + .12, y0, y1, z + 1.445, z + 1.45, 'd'); M.tube('rail_teal', [(FX - .3, y0 + .06, z + 1.62), (x + .06, y0 + .06, z + 1.62), (x + .06, y1 - .06, z + 1.62), (TWR[0], y1 - .06, z + 1.62)], .035, 10)
    terrace(M)
def terrace(M):
    """平台與米色磁磚大台階（「圖書資訊大樓前」）：上三階到 YN 為止接洗石子端牆，下兩階一路往北"""
    q = Q(); y0, y1 = DY; r, t = SR, ST_; tl, gr = 'wall_cream', 'wall_ash'; M.box(gr, DX, FX - .02, YN, y1, -1.9, DZ, 'df'); M.box(gr, XN + .24, FX - .02, y0, YN, -1.9, DZ, 'dbl'); M.box(gr, XN, XN + .24, y0, YN, -1.9, DZ + .55, 'd')
    M.box(tl, DX - .02, DX + .34, YN + .4, y1, -1.9, DZ + .004, 'drfb'); ye = y1; y1 = STEP_S
    for i in range(1, NS):
        a = DX - i * t; z = DZ - i * r; b = y0 if i >= 4 else YN; M.box(tl, a, a + t, b, y1, -1.9, z, 'dr')
        if q == 0:                                                               # 磁磚縫：立面每 30 cm、踏面兩道
            for y in rib_w(round((y1 - b) / .30), b, y1): M.face('gym_grey', [(a - .003, y + .004, z - r + .01), (a - .003, y - .004, z - r + .01), (a - .003, y - .004, z), (a - .003, y + .004, z)])
            for x in (a + .30, a + .60): M.face('gym_grey', [(x - .004, b, z + .003), (x + .004, b, z + .003), (x + .004, y1, z + .003), (x - .004, y1, z + .003)])
    if q == 0: [M.face('gym_grey', [(DX - .023, y + .004, DZ - r + .01), (DX - .023, y - .004, DZ - r + .01), (DX - .023, y - .004, DZ), (DX - .023, y + .004, DZ)]) for y in rib_w(round((ye - YN) / .30), YN, ye) if y > YN + .45]; y1 = ye
    M.box('aggregate', XN - .02, DX + .30, YN - .02, YN + .42, -1.9, DZ + .62, 'd')                                                # 洗石子端牆
    for y in rib_w(17, y0, y1) if q < 2 else (): M.box('granite_grey', (DX if y > YN + .5 else XN) + .45, 17.5, y - .06, y + .06, DZ, DZ + .006, 'dfb')      # 鋪面分縫
    if q: y1 = ye
    for a, b, u in ((y0 - .28, y0 - .01, DX - NS * t - .1), (ye + .05, ye + .32, DX - .1)):          # 北端矮牆隨台階斜下；台階南端接花台的擋土牆（lib_slope.py），平台再往南到圖書資訊大樓轉角
        P = [(u, -1.9), (17.55, -1.9), (17.55, DZ + .42), (DX, DZ + .42), (u, -1.05 if u < DX - 1 else DZ + .42)]; f, g = [[(x, y, z) for x, z in P] for y in (a, b)]
        M.face(tl, f); M.face(tl, g[::-1]); [M.face(tl, [f[(i + 1) % 5], f[i], g[i], g[(i + 1) % 5]]) for i in range(1, 5)]
    M.box('wall_yellow', 16.2, 16.42, 68.0, 71.8, -2, .75, 'd'); St.sign(M, 'puzzle', (16.18, 69.9, -.20), pi, 3.7, 1.8, None)                                              # 拼圖彩繪矮牆

# ============ 前排校舍東端的室外梯 ============
def stair_e(M):
    """「圖書資訊大樓2」右側：淺黃山牆、暗紅側板的折返梯、斜版雨遮、帶橢圓孔的走廊欄板"""
    q = Q(); FH = 3.5; x0, x1, yn, ys, yl = 16.95, 19.49, 61.7, 66.4, 68.3; g = 'wall_ash'; n = 10; M.lift = ROW_E; run = (ys - yn) / n; xm = (x0 + x1) / 2
    M.box('wall_white', 19.50, 19.60, yn, yl, -.9, 9.3, 'r')
    for f in (0, 1):
        z = f * FH; s = -.5 if f == 0 else 0; k = (FH / 2 - s) / n
        flight(M, (x1, yn, z + s), (0, 1), 1.22, n, k, run, g, None, .18, 'maroon'); M.box(g, x0, x1, ys, yl, z + FH / 2 - .16, z + FH / 2); flight(M, (x0, ys, z + FH / 2), (0, -1), 1.22, n, FH / 2 / n, run, g, None, .18, 'maroon')
        handrail(M, [(x0 + .04, yn, z + FH), (x0 + .04, ys, z + FH / 2), (x0 + .04, yl - .05, z + FH / 2), (x1 - .1, yl - .05, z + FH / 2)], .95, 'maroon', .12 if q == 0 else 1.2, r=.018)      # 直桿密排
        for x, a, b in ((x1 - 1.26, z + s, z + FH / 2), (x0 + 1.26, z + FH, z + FH / 2)): handrail(M, [(x, yn, a), (x, ys, b)], .95, 'maroon', .12 if q == 0 else 1.2, r=.018)
        if q == 0: [M.tube('steel_dark', [(x0 + .10 + w, ys, z + FH / 2 - .30), (x0 + .10 + w, yn, z + FH - .30)], .05, 8) for w in (.1, .95)]; [M.box('steel_dark', x0 + .1, x1 - .1, y - .05, y + .05, z + FH / 2 - .30, z + FH / 2 - .165, 't') for y in (ys + .3, yl - .3)]
    for z in (FH, 2 * FH, 3 * FH):                                               # 走廊外端：樓板、欄板
        M.box(g, x0 - .1, 19.62, 59.0, yn, z - .20, z); L = M.edge((x0, yn), (x0, 59.4)); ovals(M, 'wall_cream', 0, L, z + .02, z + 1.02, 3); L = M.edge((x0, 59.4), (19.6, 59.4)); ovals(M, 'wall_cream', .12, L, z + .02, z + 1.02, 3); M.X = Matrix()
    c = [(59.0, 10.32), (yn, 10.32), (ys, 8.95), (yl + .2, 8.95)]
    for (a, p), (b, r) in zip(c[1:], c[2:]): B, T = [[(x0 - .15, a, p + h), (19.62, a, p + h), (19.62, b, r + h), (x0 - .15, b, r + h)] for h in (-.14, 0)]; M.face(g, T); M.face(g, B[::-1]); M.face(g, [B[3], B[0], T[0], T[3]]); M.face(g, [B[1], B[2], T[2], T[1]])
    M.box(g, x0 - .15, 19.62, yl + .19, yl + .2, 8.81, 8.95, 'f')
    for y in rib_w(6, yn + .2, yl) if q < 2 else (): h = 10.2 if y < yn else mix(10.2, 8.85, min(1, (y - yn) / (ys - yn))); M.tube('steel', [(x0 + .02, y, -.9), (x0 + .02, y, h)], .03, 10)
    hr = lambda y: 10.16 if y <= yn else mix(10.16, 8.80, min(1, (y - yn) / (ys - yn))); u = x0 - .05
    for P in ([(yl, 5.30), (ys, 5.30), (yn, 7.05), (yn, hr(yn)), (ys, hr(ys)), (yl, hr(yl))], [(yl, 1.80), (ys, 1.80), (ys - .9, 2.15), (ys - .9, 5.20), (ys, 4.95), (yl, 4.95)]): f = [(u, y, z) for y, z in P]; both(M, 'wall_ash', f, d=.012)
    lo = lambda y: 5.30 if y >= ys else mix(5.30, 7.05, (ys - y) / (ys - yn))
    if q < 2:                                                                    # 浪板肋條與鋼框
        for y in rib_w((44, 22)[q], yn, yl): M.box('wall_ash', u - .030, u - .001, y - .035, y + .035, lo(y) + .06, hr(y) - .06, 'r')
        for y in rib_w((18, 9)[q], ys - .9, yl): M.box('wall_ash', u - .030, u - .001, y - .035, y + .035, 1.86 if y > ys else 2.2, 4.9, 'r')
        for P in ([(yl, 5.28), (ys, 5.28), (yn, 7.03)], [(yl, 1.78), (ys, 1.78)], [(yl, 4.97), (ys, 4.97)]): M.tube('steel_dark', [(u - .02, y, z) for y, z in P], .035, 8)
    B = [(yl, -.9), (yl, 1.52), (ys, 1.52), (yn + .3, -.25), (yn + .3, -.9)]; both(M, 'maroon', [(x0 + .06, y, z) for y, z in B], d=.03); M.tube(g, [(x0 + .06, yl, 1.55), (x0 + .06, ys, 1.55), (x0 + .06, yn + .3, -.22)], .05, 8)
    M.box('pl_blue', x0 + .15, x0 + .45, 61.35, 61.65, -.9, 3.3, 'td'); M.box('wall_ash', x0 + .15, x0 + .45, 61.35, 61.65, 3.5, 10.3, 'td')

# ============ 田徑場西側校舍 ============
def rib_block(M, x0, x1, y0, y1, nf, lift, fh=3.5):
    """磚色大樓（「操場空拍1」）：頂樓整排白窗，以下三、五扇成組，成對的白色雨水管，屋頂太陽能板"""
    q = Q(); M.lift = lift; m = 'tile_tan'; P = rect(x0, x1, y0, y1); T = nf * fh; M.stack(m, [(P, -4), (P, T)]); O = off(P, .35); M.stack('white_clean', [(O, T), (O, T + .55), (off(O, -.3), T + .55), (off(O, -.3), T + .1)], False); M.face('concrete', [(*p, T + .1) for p in off(O, -.3)]); M.face('white_clean', [(*p, T) for p in O[::-1]])
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4]); lo = e in (0, 2)
        for f in range(nf):
            z = f * fh + 1.0; M.box('white_clean', -.04, L + .04, -.05, 0, z - .16, z - .04, 'b') if f == nf - 1 else None
            if not lo: [window(M, a, a + 2.6, z, z + 1.6, 4, 2, 0, None, None) for a in (1.6, L - 4.2)]; continue
            u, k = 1.0, 0
            while u < L - 2.2:
                w = 3.4 if f < nf - 1 and k % 3 else 5.6; w = min(w, L - .8 - u); window(M, u, u + w, z, z + 1.55, max(2, round(w / .85)), 2, 0, None, None)
                if q == 0 and (k + f) % 3 == 1: M.box('ac_white', u + .3, u + 1.1, -.42, 0, z - .75, z - .2, 'b')
                u += w + (.25 if f == nf - 1 else 1.1); k += 1
        for x in (L * .33, L * .33 + .5, L * .72, L * .72 + .5) if lo else (): pipe(M, x, -3, T, 0, 'white_clean', .06)
    M.X = Matrix(); ym = (y0 + y1) / 2
    for s in (-1, 1):
        for i in range(4): a, b = mix(x0 + 1.5, x1 - 1.5, i / 4) + .15, mix(x0 + 1.5, x1 - 1.5, (i + 1) / 4) - .15; u, v = ym + s * .3, ym + s * ((y1 - y0) / 2 - 1.2); A = [(a, u, T + 2.0), (b, u, T + 2.0), (b, v, T + 1.15), (a, v, T + 1.15)]; M.face('solar', A if s > 0 else A[::-1]); M.face('steel', [(x, y, z - .05) for x, y, z in (A[::-1] if s > 0 else A)]); [M.tube('steel', [(x, y, T + .1), (x, y, z - .05)], .04, 6) for x, y, z in A] if q < 2 else None
def s1_east(M):
    """南側長棟的東端樓（「圖書資訊大樓2」左側）：白牆、暗紅簷帶與轉角柱、二樓陽台門廊，後方是缺角的高山牆"""
    q = Q(); M.lift = 4.6; x0, x1, y0, y1 = 23.0, 33.4, 130.6, 143.4; H = 10.35; m = 'maroon'; P = rect(x0, x1, y0, y1); M.stack('wall_white', [(P, -2), (P, H - .62)]); O = off(P, .10); M.stack(m, [(O, H - .62), (O, H), (off(O, -.35), H), (off(O, -.35), H - .3)], False); M.face(m, [(*p, H - .62) for p in O[::-1]]); M.face('roof_brown', [(*p, H - .3) for p in off(O, -.35)])
    M.box(m, x0 - .09, x0 + .50, y0 - .09, y0 + .50, -1.5, H - .621, 'dtrb'); M.box(m, x1 - .5, x1 - .02, y0 - .09, y0 + .1, -1.5, H - .621, 'dtb')
    L = M.edge((x0, y1), (x0, y0))                                               # 東面
    M.box(m, L - 3.3, L + .5, -1.5, 0, 6.75, 7.4); M.box('wall_white', L - 3.2, L, -1.35, 0, 2.7, 2.9); M.box('wall_white', L - 3.2, L, -1.35, -1.22, 2.9, 4.6, 'd'); M.box('wall_white', L - 3.2, L - 3.07, -1.22, 0, 2.9, 4.6, 'db'); M.box('black', L - 1.6, L - .7, -.02, 0, 2.95, 6.7, 'b'); M.box('gym_grey', L - 3.0, L - 1.7, -.03, 0, 4.0, 6.0, 'b'); M.box(m, L - .75, L - .25, -1.35, -.9, 4.6, 6.75, 'td'); M.box('black', L - 2.4, L - 1.1, -.02, 0, -.4, 2.0, 'b')
    for a in (1.2, 4.0, 6.8): [window(M, a, a + 1.9, z, z + 1.1, 3, 1, 0, 'win_dark', 'gym_grey') for z in (1.2, 4.9, 7.9)]
    pipe(M, L - 3.6, -2, H - .7, 0, 'white_clean', .05); L = M.edge((x0, y0), (x1, y0)); [window(M, a, a + 1.8, z, z + 1.3, 3, 2, 0, 'win_dark', 'gym_grey') for a in (2.2, 6.2) for z in (1.3, 4.8)]
    M.X = Matrix(); G = [(144.2, -3), (144.2, 13.6), (136.6, 13.6), (135.4, 13.1), (135.4, 11.6), (132.2, 9.0), (131.6, 8.2), (131.6, -3)]; a, b = 33.42, 36.2; f, g = [[(x, y, z) for y, z in G] for x in (a, b)]; n = len(G); M.face('wall_cream', f); M.face('wall_cream', g[::-1])
    for i in range(n): j = (i + 1) % n; M.face('gym_grey' if i in (1, 2) else 'wall_cream', [f[j], f[i], g[i], g[j]])
    M.box('gym_grey', a - .25, b + .25, 135.2, 144.45, 13.6, 14.0); [M.box('win_dark', a - .02, a, y, y + .35, 9.0 - .9, 9.3 - .8, 'r') for y in (133.0, 134.1)]
    if q < 2: M.tube('steel', [(26.0, 134.0, H - .3), (26.0, 134.0, H + 4.6)], .03, 8); M.tube('steel', [(29.0, 133.0, H - .3), (29.0, 133.0, H + 2.2)], .025, 8); [M.tube('steel', [(28.6, 133.0, H + h), (29.4, 133.0, H + h)], .012, 6) for h in (1.7, 1.95, 2.15)]
def campus_south(M):
    """田徑場西側：太陽能屋頂長棟與東端樓、磚色大樓、東南側小棟與白磚端樓；圓塔樓在 lib_slope.py"""
    q = Q(); school(M, 36.3, 95, 130.8, 144, 3, 'wall_cream', 'solar', 4.6, panel='brick_tan', ends='gym_fblue'); s1_east(M); annex_south(M); rib_block(M, 49.4, 86, 160.6, 176, 4, 3.6)
    M.lift = 3.0; P = rect(86.1, 99.5, 161.2, 174.6); M.stack('beige', [(P, -4), (P, 10.5)]); O = off(P, .4); M.stack('white_clean', [(O, 10.5), (O, 10.75)]); M.face('roof_brown', [(*p, 10.76) for p in O])
    for e in range(4): L = M.edge(P[e], P[(e + 1) % 4]); [window(M, a, a + 2.4, z, z + 1.6, 4, 2, 0, None) for a in rib_w(3, .3, L - 2.7) for z in (1.0, 4.5, 8.0) if e != 3]
    M.X = Matrix(); school(M, 25.6, 45.6, 188.2, 200, 3, 'wall_white', 'solar', 3.2); M.lift = 3.2; P = rect(19.4, 25.5, 189.4, 198.67); H = 10.6; M.stack('tile_white', [(P, -3), (P, H)]); O = off(P, .22); M.stack('wall_cream', [(O, H), (O, H + .7), (off(O, -.25), H + .7), (off(O, -.25), H + .1)], False); M.face('concrete', [(*p, H + .1) for p in off(O, -.25)]); M.face('wall_cream', [(*p, H) for p in O[::-1]])
    for e in (0, 2, 3):
        L = M.edge(P[e], P[(e + 1) % 4])
        for z in (1.0, 4.4, 7.8): [window(M, a, a + 1.0, z, z + 1.5, 2, 2, 0, 'win_dark', 'gym_grey') for a in ((.9, 2.05, L - 3.05, L - 1.9))]
    M.X = Matrix(); lathe_up(M, 'peach', [(1.9, 0), (1.9, 2.5), (0, 2.5)], (32, 18, 10)[q], 22.4, 192.2, H + .1)

# ============ 西側棚架、廚房一帶與國中部後方的長屋（只有空拍圖） ============
def low(M, x0, x1, y0, y1, h, lift, m, roof, n=3.4):
    """單層建築：窗、門、雨遮；roof=(材質, 'gable'|'flat'|'mono')"""
    q = Q(); M.lift = lift; P = rect(x0, x1, y0, y1); M.stack(m, [(P, -3), (P, h)]); rm, kind = roof; O = off(P, .45)
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4]); k = max(1, int(L // n)); w = L / k
        for i in range(k):
            x = i * w
            if (i + e) % 4 == 2: M.box('door_dark', x + .5, x + 1.5, -.04, 0, 0, 2.1, 'bd'); M.box('gym_grey', x + .3, x + 1.7, -.7, 0, 2.3, 2.4, 'b')
            else: window(M, x + .6, x + w - .6, 1.0, 2.2, 4 if w > 3 else 3, 2, 0, None, 'gym_grey', True)
        M.box('wall_ash', -.03, L + .03, -.03, 0, -3, .25, 'b'); pipe(M, L - .2, -.5, h, 0, 'white_clean', .045)
    M.X = Matrix(); a, b, c, d = [(*p, h + .05) for p in O]; lx = x1 - x0 >= y1 - y0
    if kind == 'flat': M.stack('wall_ash', [(O, h), (O, h + .5), (off(O, -.2), h + .5), (off(O, -.2), h + .1)], False); M.face(rm, [(*p, h + .1) for p in off(O, -.2)]); M.face('wall_ash', [(*p, h) for p in O[::-1]]); return
    up = lambda p, v: (p[0], p[1], p[2] + v); I = off(P, .40); e, f, g, i = [(*p, h + .05) for p in I]; M.stack('metal_cream', [(O, h - .12), (O, h + .045)])
    if kind == 'mono': corr(M, rm, [a, b, up(c, .9), up(d, .9)], .45); M.face(m, [i, g, up(g, .84), up(i, .84)][::-1]); M.face(m, [f, g, up(g, .84)]); M.face(m, [i, e, up(i, .84)]); return
    v = min(x1 - x0, y1 - y0) * .17
    if lx: ym = (y0 + y1) / 2; r, s = (O[0][0], ym, h + v), (O[1][0], ym, h + v); corr(M, rm, [a, b, s, r], .45); corr(M, rm, [c, d, r, s], .45); M.face(m, [f, g, (g[0], ym, h + v - .03)]); M.face(m, [i, e, (e[0], ym, h + v - .03)]); M.tube(rm, [r, s], .08, 8)
    else: xm = (x0 + x1) / 2; r, s = (xm, O[0][1], h + v), (xm, O[2][1], h + v); corr(M, rm, [b, c, s, r], .45); corr(M, rm, [d, a, r, s], .45); M.face(m, [e, f, (xm, e[1], h + v - .03)]); M.face(m, [g, i, (xm, g[1], h + v - .03)]); M.tube(rm, [r, s], .08, 8)
def yard(M):
    q = Q(); M.lift = 6.0                                                        # 並排四座白色山形棚架
    for i in range(4):
        x0 = 113.4 + i * 3.64; x1 = x0 + 3.6; y0, y1, h, xm = 63.3, 74.2, 3.0, x0 + 1.8; corr(M, 'frp', [(x1, y0, h), (x1, y1, h), (xm, y1, h + 1.0), (xm, y0, h + 1.0)], .4); corr(M, 'frp', [(x0, y1, h), (x0, y0, h), (xm, y0, h + 1.0), (xm, y1, h + 1.0)], .4)
        M.face('gym_grey', [(x1, y1, h - .02), (x1, y0, h - .02), (xm, y0, h + .97), (xm, y1, h + .97)]); M.face('gym_grey', [(x0, y0, h - .02), (x0, y1, h - .02), (xm, y1, h + .97), (xm, y0, h + .97)])
        for y in (y0 + .15, (y0 + y1) / 2, y1 - .15):
            for a, b in (((x0 + .05, y, h - .06), (x1 - .05, y, h - .06)), ((x0 + .05, y, h - .06), (xm, y, h + .92)), ((x1 - .05, y, h - .06), (xm, y, h + .92)), ((xm, y, h - .06), (xm, y, h + .92))): M.tube('steel', [a, b], .035, 10)
            for x in (x0 + .05,) + ((x1 - .05,) if i == 3 else ()): M.tube('steel', [(x, y, -2.2), (x, y, h)], .055, 12)
        for x in (x0 + .05, x1 - .05): M.tube('steel', [(x, y0, h - .05), (x, y1, h - .05)], .04, 10)
    low(M, 96.9, 105.8, 97, 106.4, 4.0, 6.4, 'wall_cream', ('dado_green', 'flat')); low(M, 104.5, 113.2, 107.4, 113.2, 3.8, 6.2, 'wall_white', ('dado_green', 'flat')); low(M, 93.2, 103.4, 107.4, 113.2, 3.3, 6.3, 'wall_white', ('frp', 'mono')); low(M, 103.2, 112.8, 114.2, 124.3, 3.4, 5.6, 'wall_cream', ('metal_cream', 'gable')); low(M, 71.4, 101.6, 42.4, 46.4, 3.0, 5.1, 'wall_white', ('frp', 'gable'), 3.8)
    M.lift = 6.4; random.seed(4)
    for x, y in ((98.4, 99.0), (98.6, 101.4), (99.2, 104.4), (101.4, 98.6), (102.6, 104.8)):                                      # 屋頂的不鏽鋼水塔與通風球
        lathe_up(M, 'chrome', [(.62, 0), (.62, 1.25), (.30, 1.50), (0, 1.54)], (28, 14, 8)[q], x, y, 4.65); M.box('steel_dark', x - .55, x + .55, y - .55, y + .55, 4.1, 4.65, 'd')
    for x, y in ((104.4, 98.4), (104.5, 100.6), (104.3, 103.0)): M.tube('steel', [(x, y, 4.1), (x, y, 4.6)], .20, 12); lathe_up(M, 'alu', [(.20, 0), (.34, .12), (.38, .28), (.30, .44), (0, .52)], (20, 10, 6)[q], x, y, 4.6)
# ============ 輸出、障礙物、擺放 ============
def build():
    c = CL; lods('Campus_L', teach, 'Buildings', .010, lift=c); lods('Campus_Lib', library, 'Buildings', .008, lift=c); lods('Campus_Stair', stair_e, 'Buildings', .006, lift=c); lods('Campus_South', campus_south, 'Buildings', 0, lift=c); lods('Campus_Yard', yard, 'Buildings', 0, lift=c)
YARD = ((96.9, 105.8, 97, 106.4), (104.5, 113.2, 107.4, 113.2), (93.2, 103.4, 107.4, 113.2), (103.2, 112.8, 114.2, 124.3), (71.4, 101.6, 42.4, 46.4))
def walls(floors):
    s = St.solid; f = lambda *a: floors.append([round(v, 3) for v in a])
    for r in (NW_, (30.5, 45.4, 98.3, 110.0), (LX, LX1, YP, LY1), AL_, (21.2, 26.5, 99.8, 103.4), (23.7, 25.7, 91.2, 98.3), (16.9, 19.6, 59.3, 68.4), (XN, XN + .26, DY[0], YN), (XN, DX + .32, YN - .02, YN + .42), (16.2, 16.42, 68, 71.8), *YARD): s(*r)
    for x, y, r in [(FX + .42, y, .42) for y in PIL] + [(LX + 2.3, 104.2, .42), (FX - .4, LY0 + .7, .46)]: s(x - r, x + r, y - r, y + r)
    for x in ((BAR[0] + BAR[1]) / 2, BAR[1] - .35): [s(x - .28, x + .28, y - .28, y + .28) for y in rib_w(4, BAR[2], BAR[3])]
    z = CL + DZ; f(DX, FX, YN, DY[1], z, z, 0); f(XN + .26, FX, DY[0], YN, z, z, 0); f(FX, 30.5, 98.32, YP, z, z, 0)
    for i in range(1, NS): h = z - i * SR; f(DX - i * ST_, DX - (i - 1) * ST_, DY[0] if i >= 4 else YN, STEP_S, h, h, 0)
    s(DX - NS * ST_ - .1, 17.55, DY[0] - .28, DY[0]); s(DX, DX + .1, STEP_S, DY[1])
def place():
    """清掉落在新建築裡的樹與草，並補上平台上的兩棵小樹"""
    R_ = [*YARD, (113.4, 128.1, 63.3, 74.2), (22.9, 36.4, 130.4, 144.4), (19.2, 45.8, 188, 200.2), (49, 99.8, 160.4, 176.2), (19.4, 47.0, 157.4, 185.0)]
    for n, I in INST.items():
        if n.startswith(('Rain', 'Terminalia', 'Shrub', 'Grass', 'Palm', 'Litter')): e = 2.0 if n[0] in 'RT' else .2; I[:] = [i for i in I if not any(a - e < i[0] < b + e and c - e < i[1] < d + e for a, b, c, d in R_)]
    for i, y in enumerate((77.6, 73.4)): put(f'Terminalia_{i}', 16.4, y, DZ, 1.3 + i * 2, .46, CL)

"""教學區校舍外觀：圖書資訊大樓、教學大樓、前排校舍東端的室外梯、田徑場西側各棟、西側棚架與廚房一帶。座標同 2_build_scene.py，z=0 為 CL（6.5 m）。
照片對照：圖書資訊大樓2.jpg（東面正視，立面比例由此反算）、圖書資訊大樓.jpg（格柵、入口、窗板顏色）、圖書資訊大樓前.jpg（北側轉角、入口內部、大台階）、
操場空拍1～3.jpg（屋頂與南、西、北面）、高年級大樓4.jpg（磚色大樓的東山牆、南棟與東端樓：由圓塔樓與端樓的已知位置反算相機，再量各部尺寸）、空拍圖.jpg（平面、棚架與低矮建築）。
東面的 u 由南往北量。低矮建築只有空拍圖可對照：位置與屋頂照圖，高度與立面是推估。"""
from lib_campus import *; from lib_slope import STEP_S, annex_south
F, H1, FX = 3.6, 18.0, 22.3                                                      # 樓高、簷口高、教學大樓東牆面 x
ROW_E = 5.7                                                                     # 前排校舍東段一樓地坪（lib_row.py 的 ZE）
NW_, BAR, SW_, AL_ = (FX, 39.6, 74.4, 81.4), (FX, 33.0, 81.4, 98.3), (26.0, 45.4, 98.3, 110.0), (32.0, 41.0, 110.0, 118.4)
LX, LX1, LY0, LY1, LH, SOF, YP = 17.6, 32.0, 98.6, 118.4, 12.0, 6.72, 107.9      # 圖書資訊大樓：東、西、北、南牆面，牆頂、入口天花高、入口南牆
TWR = (21.3, 28.0, 99.8, 106.4)                                                  # 塔樓
DX, DY, DZ, NS, ST_, SR = 13.0, (80.0, 118.36), .10, 6, .66, .25                 # 平台：最上階 x、南北範圍、高度、級數、踏面、級高
YN, XN = 82.3, 13.0 - 3 * .66                                                    # 上三階只到 YN；以北改成矮牆，牆在 x = XN
CAN = (26.66, 90.4, 9.26)                                                        # 紅色雨遮外緣圓弧：圓心、半徑
ENT, ER = ((22.46, 104.2), (22.40, 98.60), (25.95, 101.05)), (.46, .46, .41)        # 立在大樓梯上的三根圓柱與半徑（空拍3、空拍4）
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
    L = M.edge((LX, YP), (20.6, 106.6)); louvre(M, 0, L, .95, 6.55, 2, 9, e0=.0, blind=.05); M.box('lib_green', .0, L + .05, -.30, 0, DZ, .95, 'b'); M.face(o, [(0, 0, 6.55), (L, 0, 6.55), (L, 0, SOF), (0, 0, SOF)])      # 入口南側的格柵；後段的土黃斜牆與壁畫在 lib_entry.py
    M.X = Matrix(); M.face('wall_white', [(LX, YP, SOF), (30.5, YP, SOF), (30.5, LY0, SOF), (LX, LY0, SOF)])
    [pillar(M, x, y, -1.6, SOF, r, skirt=False) for (x, y), r in zip(ENT, ER)]; M.tube('white_clean', [(21.84, 98.72, DZ), (21.84, 98.72, SOF)], .06, 10)      # 前排兩根與東面其他圓柱同一排，第三根立在中段平台後緣
    # 入口內部只留地坪；大樓梯、中段平台與二樓走廊在 lib_entry.py
    M.box('wall_ash', FX - .02, 30.5, 98.32, YP, -1.9, DZ, 'd')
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
    for r, z0, z1 in ((inn(NW_), -3, H1), (rect(FX + .43, 32.6, 81.0, 90.4), F - .5, H1), (rect(FX + .43, 32.6, 90.4, 98.7), S2, H1), (rect(26.4, 45.0, 97.9, 109.6), S2, H1), (rect(32.52, 45.0, 98.77, 109.6), F - .15, S2)): M.stack(W_, [(r, z0), (r, z1)])
    N, W = c(NW_), c(SW_)
    L = blank(M, N[0], N[1], -3, H1)                                             # 北端山牆：三層橫窗、中央一列窗與百葉
    for f in (1, 2, 3): window(M, .8, 3.2, f * F + 1.95, f * F + 2.55, 5, 1, 0, 'win_dark', 'gym_grey')
    for f in (0, 1, 2, 3): window(M, 8.2, 9.7, f * F + .95, f * F + 2.75, 2, 2, 0, 'win_dark', 'gym_grey'); (M.box('louvre', 9.75, 10.5, -.10, 0, f * F + .95, f * F + 2.75, 'b') if f < 3 else None)
    for f in (1, 3): window(M, 13.6, 15.6, f * F + .55, f * F + 1.15, 4, 1, 0, 'win_dark', 'gym_grey')
    M.box(W_, 11.0, 13.2, -.85, 0, 4 * F - .3, 5 * F - .6); M.box('gym_grey', 10.95, 13.25, -.9, 0, 4 * F - .42, 4 * F - .3); M.face('shutter', [(11.2, -.856, 4 * F + .3), (12.7, -.856, 4 * F + .3), (12.7, -.856, 4 * F + 2.3), (11.2, -.856, 4 * F + 2.3)])
    L = blank(M, N[1], N[2], -3, H1)                                             # 西端塔樓：一列窗，窗下橘紅磚，上緣橫紋
    for f in range(5): window(M, 4.4, 5.6, f * F + 1.0, f * F + 2.7, 1, 2, 0, 'win_dark', None); (M.box('brick_tan', 4.4, 5.6, -.05, 0, f * F + .25, f * F + .98, 'b') if f else None)
    bays(M, N[2], (BAR[1], NW_[3]), F, 4, 2); bays(M, (BAR[1], BAR[2]), (BAR[1], 89.87), F, 4, 2, foot=.45); bays(M, (BAR[1], 89.87), (BAR[1], BAR[3]), 2 * F, 3, 2, foot=.45); bays(M, (BAR[1], SW_[2]), (SW_[1], SW_[2]), F, 4, 3, foot=.45)
    grid_e(M); end_e(M)
    L = blank(M, W[1], W[2], F - .15, H1 + .3)                                        # 西南翼端牆：三、四樓小陽台
    for f in (2, 3, 4):
        z = f * F; window(M, 1.3, 2.9, z + .1, z + 2.5, 2, 2, 0, 'win_dark', None); M.box('wall_ash', .8, 3.5, -.85, 0, z - .15, z, ''); M.box('brick_tan', .8, 3.5, -.85, -.72, z - 1.1, z - .15); M.box('brick_tan', .8, 3.5, -.03, 0, z - 1.1, z - .15, 'b')
        for i in range(14 if q == 0 else 0): M.box('steel_dark', .82 + i * .2, .85 + i * .2, -.80, -.77, z, z + .9, 'd')
        M.box('steel_dark', .8, 3.5, -.81, -.76, z + .9, z + .95) if q < 2 else None
    bays(M, W[2], W[3], F, 4, 5, foot=.45); L = M.edge(W[2], W[3]); M.box(W_, 4.45, L, 0, .42, -3, F - .5); L = M.edge((SW_[0], 110), (SW_[0], TWR[3])); M.box(W_, 0, L, 0, .42, 11.3, H1); M.X = Matrix()
    # 架空層：東側圓柱、地坪、天花、其餘柱子與後方庭園在 lib_court.py
    for y in PIL: pillar(M, FX + .42, y, -2, S2 if y > 94 else F - .5, m='aggregate_col', skirt=False)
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
    q = Q(); y0, y1 = DY; r, t = SR, ST_; tl, gr = 'wall_cream', 'wall_ash'; M.box(gr, DX, FX - .02, YN, y1, -1.9, DZ, 'df'); M.box(gr, 13.64, FX - .02, y0, YN, -1.9, DZ, 'dbl'); M.box('wall_grey', XN, XN + .24, 68.44, YN, -1.9, .30, 'd')                  # 花台其餘三面在 lib_ramp
    M.box(tl, DX - .02, DX + .34, YN + .4, y1, -1.9, DZ + .004, 'drfb'); ye = y1; y1 = STEP_S
    for i in range(1, NS):
        a = DX - i * t; z = DZ - i * r; b = {4: 67.90, 5: 67.35}.get(i, YN); M.box(tl, a, a + t, b, y1, -1.9, z, 'dr')
        if q == 0:                                                               # 磁磚縫：立面每 30 cm、踏面兩道
            for y in rib_w(round((y1 - b) / .30), b, y1): M.face('gym_grey', [(a - .003, y + .004, z - r + .01), (a - .003, y - .004, z - r + .01), (a - .003, y - .004, z), (a - .003, y + .004, z)])
            for x in (a + .30, a + .60): M.face('gym_grey', [(x - .004, b, z + .003), (x + .004, b, z + .003), (x + .004, y1, z + .003), (x - .004, y1, z + .003)])
    if q == 0: [M.face('gym_grey', [(DX - .023, y + .004, DZ - r + .01), (DX - .023, y - .004, DZ - r + .01), (DX - .023, y - .004, DZ), (DX - .023, y + .004, DZ)]) for y in rib_w(round((ye - YN) / .30), YN, ye) if y > YN + .45]; y1 = ye
    M.box('aggregate', XN - .02, DX + .30, YN - .02, YN + .42, -1.9, .32, 'd')                                                # 洗石子端牆
    for y in rib_w(14, y0 + .5, y1) if q < 2 else (): M.box('granite_grey', DX + (.45 if y > YN + .5 else .70), 17.5, y - .06, y + .06, DZ, DZ + .006, 'dfb')      # 鋪面分縫
    if q: y1 = ye
    for a, b, u in ((ye + .05, ye + .32, DX - .1),):          # 台階北端接 S 形矮牆（lib_ramp.py）；南端接花台的擋土牆（lib_slope.py），平台再往南到圖書資訊大樓轉角
        P = [(u, -1.9), (17.55, -1.9), (17.55, DZ + .42), (DX, DZ + .42), (u, -1.05 if u < DX - 1 else DZ + .42)]; f, g = [[(x, y, z) for x, z in P] for y in (a, b)]
        M.face(tl, f); M.face(tl, g[::-1]); [M.face(tl, [f[(i + 1) % 5], f[i], g[i], g[(i + 1) % 5]]) for i in range(1, 5)]

# ============ 前排校舍東端的室外梯 ============
def stair_e(M):
    """「圖書資訊大樓2」右側：淺黃山牆、暗紅側板的折返梯、斜版雨遮、帶橢圓孔的走廊欄板"""
    q = Q(); FH = 3.5; x0, x1, yn, ys, yl = 19.45, 21.99, 61.7, 66.4, 68.3; XR = 22.12; g = 'wall_ash'; n = 10; M.lift = ROW_E; run = (ys - yn) / n; xm = (x0 + x1) / 2
    M.box('wall_white', 22.0, 22.1, yn, yl, -.9, 9.3, 'r'); M.box('maroon', x0 + .09, x1, yl - .16, yl - .04, -.9, 1.58, 'd')              # 梯腳南面
    for f in (0, 1):
        z = f * FH; s = -.1 if f == 0 else 0; k = (FH / 2 - s) / n
        flight(M, (x1, yn, z + s), (0, 1), 1.22, n, k, run, g, None, .18, 'maroon'); M.box(g, x0, x1, ys, yl, z + FH / 2 - .16, z + FH / 2); flight(M, (x0, ys, z + FH / 2), (0, -1), 1.22, n, FH / 2 / n, run, g, None, .18, 'maroon')
        handrail(M, [(x0 + .04, yn, z + FH), (x0 + .04, ys, z + FH / 2), (x0 + .04, yl - .05, z + FH / 2), (x1 - .1, yl - .05, z + FH / 2)], .95, 'steel', .12 if q == 0 else 1.2, r=.018)      # 直桿密排
        for x, a, b in ((x1 - 1.26, z + s, z + FH / 2), (x0 + 1.26, z + FH, z + FH / 2)): handrail(M, [(x, yn, a), (x, ys, b)], .95, 'steel', .12 if q == 0 else 1.2, r=.018)
        if q == 0: [M.tube('steel_dark', [(x0 + .10 + w, ys, z + FH / 2 - .30), (x0 + .10 + w, yn, z + FH - .30)], .05, 8) for w in (.1, .95)]; [M.box('steel_dark', x0 + .1, x1 - .1, y - .05, y + .05, z + FH / 2 - .30, z + FH / 2 - .165, 't') for y in (ys + .3, yl - .3)]
    for z in (FH, 2 * FH, 3 * FH):                                               # 走廊外端：樓板、欄板
        M.box(g, x0 - .1, XR, 59.0, yn, z - .20, z); L = M.edge((x0, yn), (x0, 59.4)); ovals(M, 'wall_cream', 0, L, z + .02, z + 1.02, 3); L = M.edge((x0, 59.4), (22.1, 59.4)); ovals(M, 'wall_cream', .12, L, z + .02, z + 1.02, 3); M.X = Matrix()
    c = [(59.0, 10.32), (yn, 10.32), (ys, 8.95), (yl + .2, 8.95)]
    for (a, p), (b, r) in zip(c[1:], c[2:]): B, T = [[(x0 - .15, a, p + h), (XR, a, p + h), (XR, b, r + h), (x0 - .15, b, r + h)] for h in (-.14, 0)]; M.face(g, T); M.face(g, B[::-1]); M.face(g, [B[3], B[0], T[0], T[3]]); M.face(g, [B[1], B[2], T[2], T[1]])
    M.box(g, x0 - .15, XR, yl + .19, yl + .2, 8.81, 8.95, 'f')
    for y in rib_w(6, yn + .2, yl) if q < 2 else (): h = 10.2 if y < yn else mix(10.2, 8.85, min(1, (y - yn) / (ys - yn))); M.tube('steel', [(x0 + .02, y, -.9), (x0 + .02, y, h)], .03, 10)
    hr = lambda y: 10.16 if y <= yn else mix(10.16, 8.80, min(1, (y - yn) / (ys - yn))); u = x0 - .05
    for P in ([(yl, 5.30), (ys, 5.30), (yn, 7.05), (yn, hr(yn)), (ys, hr(ys)), (yl, hr(yl))], [(yl, 1.80), (ys, 1.80), (ys - .9, 2.15), (ys - .9, 5.20), (ys, 4.95), (yl, 4.95)]): f = [(u, y, z) for y, z in P]; both(M, 'wall_ash', f, d=.012)
    lo = lambda y: 5.30 if y >= ys else mix(5.30, 7.05, (ys - y) / (ys - yn))
    if q < 2:                                                                    # 浪板肋條與鋼框
        for y in rib_w((44, 22)[q], yn, yl): M.box('wall_ash', u - .030, u - .001, y - .035, y + .035, lo(y) + .06, hr(y) - .06, 'r')
        for y in rib_w((18, 9)[q], ys - .9, yl): M.box('wall_ash', u - .030, u - .001, y - .035, y + .035, 1.86 if y > ys else 2.2, 4.9, 'r')
        for P in ([(yl, 5.28), (ys, 5.28), (yn, 7.03)], [(yl, 1.78), (ys, 1.78)], [(yl, 4.97), (ys, 4.97)]): M.tube('steel_dark', [(u - .02, y, z) for y, z in P], .035, 8)
    B = [(yl, -.9), (yl, 1.52), (ys, 1.52), (yn + .3, .52), (yn + .3, -.9)]; both(M, 'maroon', [(x0 + .06, y, z) for y, z in B], d=.03); M.tube(g, [(x0 + .06, yl, 1.55), (x0 + .06, ys, 1.55), (x0 + .06, yn + .3, .55)], .05, 8)
    M.box('pl_blue', x0 + .15, x0 + .45, 61.35, 61.65, -.9, 3.3, 'td'); M.box('wall_ash', x0 + .15, x0 + .45, 61.35, 61.65, 3.5, 10.3, 'td')

# ============ 田徑場西側校舍 ============
def turn(M, m, P, n):
    """依指定的朝外方向決定頂點順序（多邊形可以是凹的）"""
    P = [V(p) for p in P]; a = V((0, 0, 0))
    for i, p in enumerate(P): a += p.cross(P[(i + 1) % len(P)])
    M.face(m, P if a.dot(V(n)) > 0 else P[::-1])
def rows(M, L, nf, top, pil=(), fh=3.5):
    """教室棟的窗側立面：頂樓整排白窗、成對的冷氣室外機與淺色柱（「高年級大樓4」），以下三、五扇成組，成對的白色雨水管"""
    q = Q(); gap = []
    for f in range(nf):
        last = f == nf - 1; z0 = f * fh + 1.35; z1 = top - .12 if last else f * fh + 2.95; u, k = .5, 0
        if last: M.box('white_clean', 0, L, -.06, 0, z0 - .20, z0 - .08, 'b')
        while u < L - 1.6:
            w = min(3.4 if not last and k % 3 else 5.6, L - .5 - u); n = [p for p in pil if last and u - .4 < p < u + w + .4]
            if n: w = n[0] - .42 - u
            if w > .9: window(M, u, u + w, z0, z1, max(2, round(w / .85)), 2, 0, None, None)
            u = n[0] + .42 if n else u + w + (.22 if last else 1.1); k += 1; f or gap.append(u - .55)
    for p in pil: M.box('white_clean', p - .32, p + .32, -.34, 0, (nf - 1) * fh + 1.15, top, 'bt')
    for i in range(int((L - 6) // 8.8) + 1) if q < 2 else ():
        x = 8.5 + i * 8.8; z = top - 1.62
        for a in (x, x + 1.12) if x + 2.2 < L else ():
            M.box('ac_white', a, a + .92, -.50, -.10, z, z + .74); M.box('steel_dark', a + .02, a + .90, -.52, 0, z - .06, z, 'b')
            if q == 0:
                M.cyl('mat_dark', a + .34, 0, 0, .01, .01, seg=6); [M.tube('steel', [(a + .34 + r * cos(t), -.506, z + .37 + r * sin(t)) for t in (2 * pi * j / 20 for j in range(21))], .008, 5) for r in (.10, .19, .27)]; M.tube('white_clean', [(a + .8, -.12, z + .1), (a + .8, -.07, z - .2), (a + .8, -.07, z - 1.3)], .022, 7)
    for x in (gap[int((len(gap) - 1) * t)] + d for t in (.33, .75) for d in (-.22, .22)): pipe(M, x, -3, (nf - 1) * fh + 1.1, 0, 'white_clean', .06)
def gable_house(M, x0, x1, yw, yc, yr, nf, lift, zr, tip, soffit, shaft, pil=(), fh=3.5):
    """斜屋頂教室棟（「高年級大樓4」）：屋脊偏走廊側，長坡往窗側挑出厚簷；屋脊往走廊側是貼磚的直牆，下接平屋頂。兩端白磚山牆高出屋面，屋脊處有帶深色壓頂的凸柱。
    yw 窗側牆、yc 走廊側牆、yr 屋脊牆；tip = 簷尖的 (y, 上緣, 下緣)，soffit = 簷底接牆的高度；shaft = 凸柱的 (y, y, 柱頂, 壓頂)"""
    q = Q(); M.lift = lift; s = 1 if yw > yc else -1; T = nf * fh; t, w, c = 'tile_tower', 'wall_cream', 'concrete_dark'; A = 1.1; ty, zt, zu = tip; ya, yb, zs, zc = shaft; a, b = x0 + A, x1 - A; bx = lambda m, p, r, u, v, z0, z1, skip='': M.box(m, p, r, min(u, v), max(u, v), z0, z1, skip)
    G = [(ya, -4), (ya, zs), (yb, zs), (yb, zr), (ty, zt), (ty, zu), (yw, soffit), (yw, -4)]                                              # 山牆
    for u, v in ((x0, a), (b, x1)):
        turn(M, t, [(u, y, z) for y, z in G], (-1, 0, 0)); turn(M, t, [(v, y, z) for y, z in G], (1, 0, 0))
        for (y, z), (y1, z1), n in zip(G, G[1:], ((0, -s, 0), (0, 0, 1), (0, s, 0), (0, .2 * s, 1), (0, s, 0), (0, 0, -1), (0, s, 0))): turn(M, t, [(u, y, z), (v, y, z), (v, y1, z1), (u, y1, z1)], n)
        bx(c, u - .16, v + .16, ya - s * .42, yb + s * .42, zs, zc); bx(c, u - .10, v + .10, ya - s * .34, yb + s * .34, zs - .09, zs, 't')                               # 凸柱壓頂
        turn(M, c, [(u - .02, yb + s * .02, zr + .03), (v + .02, yb + s * .02, zr + .03), (v + .02, ty + s * .02, zt + .03), (u - .02, ty + s * .02, zt + .03)], (0, 0, 1))
        bx(t, u, v, yc, ya, -4, T + .82, 'b' if s > 0 else 'f')                                          # 走廊側的端牆
    R0, R1 = (yr, zr - .06), (ty, zt - .07); up = lambda e, d=0: (mix(R0[0], R1[0], e), mix(R0[1], R1[1], e) + d); quad = lambda m, p, r, e0, e1, d, n=(0, 0, 1): turn(M, m, [(p, *up(e0, d)), (r, *up(e0, d)), (r, *up(e1, d)), (p, *up(e1, d))], n)
    quad('concrete', a, b, 0, 1, 0); turn(M, w, [(a, ty, zu), (b, ty, zu), (b, *R1), (a, *R1)], (0, s, 0)); turn(M, w, [(a, ty, zu), (b, ty, zu), (b, yw, soffit), (a, yw, soffit)], (0, 0, -1)); q < 2 and bx(c, a, b, ty, ty + s * .05, R1[1] - .05, R1[1] + .03)
    n = max(2, round((b - a) / 4.4))
    for i in range(n):                                                             # 太陽能板順著長坡，離屋面 12 公分
        p, r = mix(a + .5, b - .5, i / n) + .06, mix(a + .5, b - .5, (i + 1) / n) - .06; quad('solar', p, r, .10, .93, .14); quad('steel', p, r, .10, .93, .09, (0, 0, -1))
        if q == 0: [M.tube('steel', [(x, *up(e)), (x, *up(e, .12))], .03, 6) for x in (p + .3, r - .3) for e in (.14, .5, .9)]
    bx(t, a, b, yr, yr + s * .28, T, zr, 'd'); bx(c, a, b, yr - s * .05, yr + s * .33, zr, zr + .07); M.face('concrete', [(a, min(yc, yr), T + .36), (b, min(yc, yr), T + .36), (b, max(yc, yr), T + .36), (a, max(yc, yr), T + .36)])                  # 屋脊牆與走廊上方的平屋頂
    L = M.edge((b, yw), (a, yw)) if s > 0 else M.edge((a, yw), (b, yw)); M.face('tile_tan', [(0, 0, -4), (L, 0, -4), (L, 0, soffit), (0, 0, soffit)]); rows(M, L, nf, soffit, [b - x if s > 0 else x - a for x in pil], fh); M.X = Matrix()
    return a, b
def bars(M, P, zs, post=2.2, m='steel', r=.022):
    """平行的多道橫管欄杆：P 為折線，zs 由下到上"""
    q = Q(); [M.tube(m, [(x, y, z) for x, y in P], r, 8) for z in (zs if q < 2 else zs[-1:])]
    for u, v in zip(P, P[1:]) if q < 2 else (): n = max(1, round(math.dist(u, v) / post)); [M.tube(m, [(mix(u[0], v[0], i / n), mix(u[1], v[1], i / n), zs[0] - .22), (mix(u[0], v[0], i / n), mix(u[1], v[1], i / n), zs[-1])], r * 1.15, 8) for i in range(n + 1)]
def brown_block(M):
    """磚色大樓：四層，窗側朝北；東山牆接圓塔樓的走廊。走廊側（南面）沒有照片，窗列依北面推估"""
    a, b = gable_house(M, 49.4, 86, 160.6, 176, 169.75, 4, 4.3, 17.5, (158.8, 14.65, 13.75), 13.72, (169.72, 167.6, 18.1, 18.62), (63.1, 75.0)); q = Q(); T = 14.0; M.box('tile_tan', a, b, 170.0, 176, -4, T + .36, 'dtfrl'); M.box('white_clean', a, b, 175.7, 176.3, T + .36, T + .82, 'rl'); L = M.edge((b, 176), (a, 176))
    gap = []
    for f in range(4):
        u, k = 1.0, 0
        while u < L - 2.2:
            w = min(3.4 if k % 3 else 5.6, L - .8 - u); window(M, u, u + w, f * 3.5 + 1.1, f * 3.5 + 2.7, max(2, round(w / .85)), 2, 0, None, None); u += w + 1.1; k += 1; f or gap.append(u - .55)
    [pipe(M, x, -3, T, 0, 'white_clean', .06) for x in (gap[int((len(gap) - 1) * t)] + d for t in (.33, .75) for d in (-.22, .22))]; M.X = Matrix()
def south_block(M):
    """南棟：兩層，窗側朝南；北面是透空走廊——貼磚欄板、深色壓頂、方柱，屋頂邊一排橫管欄杆（「高年級大樓3」左側、「高年級大樓4」）"""
    y0, yi = 187.0, 189.5; a, b = gable_house(M, 24.3, 47.6, 202, y0, 190.35, 2, 4.3, 11.05, (204.7, 8.45, 7.80), 7.20, (190.35, 192.75, 11.15, 12.25), (35.9,)); q = Q(); t, w, c = 'tile_tower', 'wall_cream', 'concrete_dark'; e, T = 26.4, 7.0
    M.box(w, e, b, yi, 190.3, -4, T + .3, 'dtbrl')
    for f in (0, 3.5): M.face('concrete', [(e, y0 + .2, f + .02), (b, y0 + .2, f + .02), (b, yi, f + .02), (e, yi, f + .02)])
    for z0, z1, zc in ((-4, .95, 1.05), (3.21, 4.90, 5.0), (T, T + .72, T + .82)): M.box(t, e, b, y0, y0 + .24, z0, z1, 'dtrl'); M.box(c, e, b, y0 - .07, y0 + .31, z1, zc, 'rl')
    for z in (3.04, 6.83): M.box(w, e, b, y0 - .04, y0 + .30, z, z + .17, 'rl'); M.face(w, [(e, yi, z + .06), (b, yi, z + .06), (b, y0 + .3, z + .06), (e, y0 + .3, z + .06)])          # 樑底與走廊天花
    C = [x for x in (30.3, 34.6, 38.9, 43.2) if x < b - 1]
    for x in C: M.box(w, x - .33, x + .33, y0 + .02, y0 + .44, 1.05, 3.04, 'td'); M.box(w, x - .33, x + .33, y0 + .02, y0 + .44, 5.0, 6.83, 'td')
    L = M.edge((e, yi), (b, yi)); D = [0] + [x - e for x in C] + [L]
    for u, v in zip(D, D[1:]):
        for f in (0, 3.5):
            window(M, u + .35, v - 1.55, f + 1.0, f + 2.5, 4, 2, 0, None, 'gym_grey'); M.box('door_dark', v - 1.30, v - .35, -.05, 0, f + .02, f + 2.12, 'bd')
            if q < 2: [M.box('gym_grey', p, r, -.08, 0, f + .02, f + 2.18, 'bd') for p, r in ((v - 1.36, v - 1.30), (v - .35, v - .29))]; M.box('gym_grey', v - 1.36, v - .29, -.08, 0, f + 2.12, f + 2.18, 'b'); M.box('win_dark', v - 1.10, v - .55, -.06, -.05, f + 1.25, f + 1.85, 'b'); M.box('lamp', (u + v) / 2 - .6, (u + v) / 2 + .6, -1.35, -1.20, f + 2.98, f + 3.08, 't')
    M.X = Matrix(); bars(M, [(e + .05, y0 + .12), (b, y0 + .12)], [T + z for z in (1.02, 1.22, 1.42, 1.62, 1.78)])
def south_end(M):
    """南棟東端樓（「高年級大樓4」正面、「操場後方小門」背面）：北面兩排小窗、東面內凹陽台、褐色簷帶轉到東南角的門廊，屋頂有褐色圓筒水塔"""
    q = Q(); M.lift = 3.2; t, w, c, k = 'tile_tower', 'wall_cream', 'concrete_dark', 'tile_brown'; x0, xi, x1 = 20.2, 21.5, 26.4; y0, ym, r0, r1, y1, yp = 182.4, 188.65, 189.0, 191.1, 194.7, 198.0; ZA, ZB, ZR, F2 = 8.95, 9.40, 8.42, 4.50
    M.box(t, x0, x1, y0, ym, -3, ZA, 'dtb'); M.box(t, xi, x1, ym, y1, -3, ZB, 'dtfl'); M.box(t, x0, xi, ym, r0, -3, ZB, 'dtfr'); M.box(t, x0, xi, r1, y1, -3, ZB, 'dtr'); M.box(t, x0, xi, r0, r1, ZR, ZB, 'tfbr'); M.box(w, xi, xi + .1, r0, r1, -3, ZR, 'dtfbr'); M.face('concrete', [(x0, ym, ZB), (x1, ym, ZB), (x1, y1, ZB), (x0, y1, ZB)]); M.face('concrete', [(x0, y0, ZA), (x1, y0, ZA), (x1, ym, ZA), (x0, ym, ZA)]); M.box(t, x0 + .35, x1, ym - .012, ym, ZA, ZB, 'dtbrl')
    # 屋頂：東側實牆、北側矮牆加橫管欄杆、西北角墩
    M.box(t, x0, x0 + .36, y0, ym, ZA, 10.30, 'd'); M.box(t, x0 + .36, x1 - 1.05, y0, y0 + .28, ZA, 9.23, 'drl'); M.box(t, x1 - 1.05, x1, y0, y0 + .62, ZA, 10.12, 'd'); M.box(t, x1 - .28, x1, y0 + .62, ym, ZA, 9.23, 'df'); Z = [9.40, 9.60, 9.80, 10.0, 10.18]; bars(M, [(x0 + .36, y0 + .14), (x1 - 1.05, y0 + .14)], Z, 1.6); bars(M, [(x1 - .14, y0 + .62), (x1 - .14, ym)], Z, 1.6)
    # 北面：四扇小窗，窗下有深色窗台
    L = M.edge((x0, y0), (x1, y0))
    for a in (.80, 3.60):
        for z in (2.40, 6.30): window(M, a, a + .92, z, z + 1.62, 2, 2, 0, 'win_dark', None); M.box('steel_dark', a - .03, a + .95, -.09, 0, z - .20, z - .01, 'b')
    pipe(M, L - .35, -1, 9.0, 0, 'white_clean', .05); M.X = Matrix()
    # 東面內凹處：一樓門、二樓陽台
    M.box(w, x0 + .02, xi, r0, r1, F2 - .16, F2, 'rfb'); L = M.edge((xi, r1), (xi, r0))
    for z in (.32, F2): M.box('door_dark', .30, 1.80, -.05, 0, z, z + 2.25, 'bd'); M.box('gym_grey', .22, 1.88, -.10, 0, z + 2.25, z + 2.34, 'b'); [M.box('gym_grey', a, a + .07, -.10, 0, z, z + 2.25, 'bd') for a in (.23, 1.80)]; [M.box('win_dark', a, a + .5, -.06, -.05, z + 1.1, z + 1.95, 'b') for a in (.45, 1.15)] if q < 2 else None
    M.X = Matrix(); bx, b0, b1 = 19.55, 188.82, 192.0; M.box(k, bx, x0, b0, b1, F2 - .10, F2 + .05, 'r'); M.box(k, bx, bx + .16, b0, b1, F2 + .05, F2 + .95, 'd'); [M.box(k, bx + .16, x0, a, a + .16, F2 + .05, F2 + .95, 'dlr') for a in (b0, b1 - .16)]; bars(M, [(x0, b1 - .08), (bx + .08, b1 - .08), (bx + .08, b0 + .08), (x0, b0 + .08)], [F2 + v for v in (1.17, 1.39, 1.61, 1.83)], 1.1)
    # 褐色簷帶：沿東面往南，轉到門廊的南面；門廊下段是褐磚實牆
    P = [(19.88, ym + .01), (x0 + .05, ym + .01), (x0 + .05, y1 - .05), (24.28, y1 - .05), (24.28, yp), (19.88, yp)]; M.stack(k, [(P, 8.65), (P, 9.45)]); M.face(w, [(19.95, y1, 8.642), (19.95, yp - .06, 8.642), (24.28, yp - .06, 8.642), (24.28, y1, 8.642)]); q < 2 and M.stack(c, [(off(P, .03), 9.45), (off(P, .03), 9.51)])
    B = yp - .12; M.box(k, x0, 24.29, y1, B, -3, F2, 'dfr'); M.box(c, x0 - .05, 24.29, y1, B + .05, F2, F2 + .10, 'dfr'); [M.box(w, x - .20, x + .20, y - .20, y + .20, F2 + .10, 8.65, 'td') for x, y in ((x0 + .24, B - .24), (22.5, B - .24), (x0 + .24, y1 + .30))]
    L = M.edge((x1, y1), (x0, y1)); a = x1 - 24.0; M.box('door_dark', a + .35, a + 1.75, -.05, 0, F2 + .10, F2 + 2.3, 'bd'); M.box('gym_grey', a + .27, a + 1.83, -.09, 0, F2 + 2.3, F2 + 2.38, 'b'); window(M, a + 2.15, a + 3.35, F2 + 1.05, F2 + 2.35, 2, 2, 0, 'win_dark', 'gym_grey'); M.X = Matrix()
    # 圓筒水塔：褐色小磚，頂緣外翻；南東側有爬梯，北側有水管
    n, X, Y, R0 = (56, 26, 12)[q], 23.3, 185.7, 1.55; lathe_up(M, k, [(R0, 0), (R0, 3.35), (1.62, 3.45), (1.76, 3.58), (1.93, 3.72), (1.93, 4.12), (0, 4.20)], n, X, Y, ZA); at = lambda a, r, z: (X + r * cos(radians(a)), Y + r * sin(radians(a)), ZA + z)
    if q < 2:
        for d in (-8, 8): M.tube('steel', [at(132 + d, R0 + .16, .2), at(132 + d, R0 + .16, 3.3), at(132 + d, 2.02, 3.75), at(132 + d, 2.02, 4.75), at(132 + d, 1.7, 4.75), at(132 + d, 1.7, 4.2)], .022, 8)
        [M.tube('steel', [at(124, R0 + .16, .45 + i * .30), at(140, R0 + .16, .45 + i * .30)], .014, 7) for i in range(10)]
        for a, h in ((-88, 3.1), (-62, 2.6)): M.tube('white_clean', [at(a, R0 + .10, 0), at(a, R0 + .10, h), at(a, R0 - .1, h + .02)], .045, 10)
        M.box('mat_dark', 21.6, 22.1, 183.1, 183.5, ZA, ZA + .55)
def low_link(M):
    """南棟西端的連接段與四層樓的小棟：高度依「高年級大樓4」圓塔樓左側露出的屋頂與官方樓高 14 m；立面推估"""
    school(M, 50.3, 56.4, 187.3, 197.8, 4, 'wall_white', 'flat', 3.2, 3.3); M.lift = 4.3; M.box('wall_white', 47.6, 50.4, 188.63, 196.33, -5, 6.93, 'l'); M.box('concrete_dark', 47.6, 50.4, 188.47, 196.43, 6.93, 7.13, 'l')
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
    """田徑場西側：太陽能屋頂長棟與東端樓、磚色大樓、南棟與東端樓；圓塔樓在 lib_slope.py"""
    school(M, 36.3, 95, 130.8, 144, 3, 'wall_cream', 'solar', 4.6, panel='brick_tan', ends='gym_fblue'); s1_east(M); annex_south(M); brown_block(M)      # 樓板與圓塔樓對齊
    M.lift = 3.0; P = rect(86.1, 99.5, 161.2, 174.6); M.stack('beige', [(P, -4), (P, 10.5)]); O = off(P, .4); M.stack('white_clean', [(O, 10.5), (O, 10.75)]); M.face('roof_brown', [(*p, 10.76) for p in O])
    for e in range(4): L = M.edge(P[e], P[(e + 1) % 4]); [window(M, a, a + 2.4, z, z + 1.6, 4, 2, 0, None) for a in rib_w(3, .3, L - 2.7) for z in (1.0, 4.5, 8.0) if e != 3]
    M.X = Matrix(); south_block(M); south_end(M); low_link(M)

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
    for r in (NW_, (LX, LX1, YP, LY1), AL_, (19.4, 22.1, 61.62, 68.4), (19.55, 19.95, 61.3, 61.7), (XN, XN + .26, 68.44, YN), (XN, DX + .32, YN - .02, YN + .42), *YARD): s(*r)
    for x, y, r in [(FX + .42, y, .42) for y in PIL] + [(x, y, r) for (x, y), r in zip(ENT, ER)]: s(x - r, x + r, y - r, y + r)
    z = CL + DZ; f(DX, FX, YN, DY[1], z, z, 0); f(13.6, FX, DY[0], YN, z, z, 0); f(FX, 26.42, 98.32, YP, z, z, 0)
    for i in range(1, NS): h = z - i * SR; f(DX - i * ST_, DX - (i - 1) * ST_, {4: 67.90, 5: 67.35}.get(i, YN), STEP_S, h, h, 0)
    s(DX, DX + .1, STEP_S, DY[1])
def place():
    """清掉落在新建築裡的樹與草，平台上的兩棵小樹在 lib_ramp"""
    R_ = [*YARD, (113.4, 128.1, 63.3, 74.2), (22.9, 36.4, 130.4, 144.4), (19.9, 47.9, 182.2, 202.3), (46.6, 56.6, 187, 198), (49, 99.8, 160.4, 176.2), (19.4, 50.0, 157.4, 187.2)]
    for n, I in INST.items():
        if n.startswith(('Rain', 'Terminalia', 'Shrub', 'Grass', 'Palm', 'Litter')): e = 2.0 if n[0] in 'RT' else .2; I[:] = [i for i in I if not any(a - e < i[0] < b + e and c - e < i[1] < d + e for a, b, c, d in R_)]

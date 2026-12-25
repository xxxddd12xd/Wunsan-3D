"""國中部教室：可以走進去的真室內。北棟（lib_junior.py）與南棟（lib_row.py）格局相同，高中部不適用。
一間教室佔兩個開間。局部座標：x 由教室後方往黑板（西）、y 由走廊牆外皮往內（南）、z=0 為室內地坪。
依「教室內部(國中部大樓).jfif」：綠牆裙、三片式黑板、吊扇、投影機、壁掛電視、鐵櫃、不鏽鋼講桌、綠窗簾、木桌椅與橘紅腳套、磨石子地。
照片只拍到前半部，下列為推估：後牆（公布欄、置物櫃、掃具櫃）、走廊側牆面內側、燈具與吊扇的總數（照看得到的間距排滿）、桌椅 6 行 5 列。"""
from lib_mesh import *; from lib_campus import lathe_up
Q = lambda: S.Q; ART = json.load(open(TEX + 'class_art.json', encoding='utf8'))
BW = 93 / 23; RL, D, T, P, H, FH = 2 * BW, 8.5, .2, .12, 3.34, 3.5                # 開間、教室長、進深（含牆）、外牆與隔間厚、天花高、樓層高
SILL, HEAD, DOOR = .92, 2.66, 2.60                                               # 窗台、窗頂、門洞高（含氣窗）
DR = {'L': (.32, 1.26), 'R': (BW - 1.26, BW - .32)}; WN = {'L': (BW / 2 - .35, BW - .32), 'R': (.32, BW / 2 + .35)}; WS = (.32, BW - .32)      # 走廊側門洞、窗洞；南面窗洞
YW = [7.3, 6.18, 5.06, 3.5, 2.38, 1.26]; XR = [RL - 2.19 - .98 * i for i in range(5)]                                                    # 桌子的行與列
PLAT = (RL - P - 1.0, RL - P, 2.0, 6.8, .15)                                     # 講台
def materials():
    mat('class_wood', 'class_wood.jpg', scale=1); mat('terrazzo', 'terrazzo.jpg', scale=.8); mat('class_art', 'class_art.jpg', rough=.7)
    mat('glass_clear', color=(.8, .86, .85), rough=.04, alpha=.12); mat('desk_ao', color=(0, 0, 0), alpha=.4); mat('class_lamp', color=(.85, .87, .85), rough=.4, emit=1); mat('cloth_green', color=(.075, .33, .22), rough=.9)      # 四種在網頁端 materials.js 另外寫著色
    mat('class_ceil', color=(.56, .62, .63), rough=.9); mat('steel_cab', color=(.34, .38, .40), rough=.5, metal=.2); mat('class_wall', color=(.60, .615, .545), rough=.85); mat('steel_desk', color=(.27, .255, .235), rough=.28, metal=.8); mat('board_felt', color=(.045, .16, .085), rough=.95)

# ============ 工具 ============
def art(M, key, a, b, c, d): u0, v0, u1, v1 = ART[key]; M.quad('class_art', a, b, c, d, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
def panel(M, key, x0, x1, z0, z1, y): art(M, key, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))
def wood(M, x0, x1, y0, y1, z0, z1, ax, skip=''):
    """木料：木紋沿 ax (0=x 1=y 2=z)，每塊取不同位置的紋路"""
    o, w = R(0, 1), R(0, 1); a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1); L = lambda q, z: (*q, z)
    F = [('f', 1, (L(a, z0), L(b, z0), L(b, z1), L(a, z1))), ('r', 0, (L(b, z0), L(c, z0), L(c, z1), L(b, z1))), ('b', 1, (L(c, z0), L(d, z0), L(d, z1), L(c, z1))), ('l', 0, (L(d, z0), L(a, z0), L(a, z1), L(d, z1))), ('t', 2, (L(a, z1), L(b, z1), L(c, z1), L(d, z1))), ('d', 2, (L(d, z0), L(c, z0), L(b, z0), L(a, z0)))]
    for k, n, p in F:
        if k in skip: continue
        i, j = (ax, 3 - ax - n) if n != ax else [t for t in (0, 1, 2) if t != ax]; s = 1 if n != ax else .3; M.face('class_wood', list(p), [(o + v[i] * s, w + v[j]) for v in p])
def cut(M, m, x0, x1, z0, z1, holes, d, sill='class_wall'):
    """開洞的牆面，洞的側面往內 d；落地的洞（門）不做窗台面"""
    X = sorted({x0, x1, *(h[0] for h in holes), *(h[1] for h in holes)})
    for a, b in zip(X, X[1:]):
        z = z0
        for h in sorted((h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6), key=lambda h: h[2]):
            if h[2] > z: M.face(m, [(a, 0, z), (b, 0, z), (b, 0, h[2]), (a, 0, h[2])])
            z = h[3]
        if z1 > z: M.face(m, [(a, 0, z), (b, 0, z), (b, 0, z1), (a, 0, z1)])
    for a, b, s, t in holes if d else ():
        M.face(m, [(a, 0, s), (a, d, s), (a, d, t), (a, 0, t)]); M.face(m, [(b, d, s), (b, 0, s), (b, 0, t), (b, d, t)]); M.face(m, [(a, d, t), (b, d, t), (b, 0, t), (a, 0, t)]); M.face(sill if s > z0 else 'terrazzo', [(a, 0, s), (b, 0, s), (b, d, s), (a, d, s)])
def skirt(M, x0, x1, gaps, z=.86, t=.008, m='dado_green'):
    """綠牆裙，遇門洞斷開"""
    e = [x0] + [v for g in sorted(gaps) for v in g] + [x1]; [M.box(m, a, b, -t, 0, 0, z, 'bd') for a, b in zip(e[::2], e[1::2]) if b - a > .01]
def sash(M, x0, x1, z0, z1, n, split=.70):
    """白鋁窗，裝在牆厚中間：上段固定氣窗、下段推拉窗，真的透明玻璃。最遠一級改成不透明的深色面，室內就不必畫"""
    q = Q(); f = .045; zt = z0 + (z1 - z0) * split; w = (x1 - x0) / n
    if q == 2: M.face('win_dark', [(x0, .02, z0), (x1, .02, z0), (x1, .02, z1), (x0, .02, z1)]); [M.box('white', x0, x1, -.01, .02, a, a + f, 'b') for a in (z0, zt, z1 - f)]; [M.box('white', x - f / 2, x + f / 2, -.008, .02, z0, z1, 'btd') for x in [mix(x0 + f / 2, x1 - f / 2, i / n) for i in range(n + 1)]]; return
    y0, y1 = .035, .135; M.box('white', x0, x1, y0, y1, z0, z0 + f); M.box('white', x0, x1, y0, y1, z1 - f, z1); M.box('white', x0, x0 + f, y0, y1, z0 + f, z1 - f, 'td'); M.box('white', x1 - f, x1, y0, y1, z0 + f, z1 - f, 'td'); M.box('white', x0 + f, x1 - f, y0, y1, zt - f / 2, zt + f / 2, 'lr')
    a0, a1 = x0 + f, x1 - f; pw = (a1 - a0) / n
    for i in range(1, n): x = a0 + i * pw; M.box('white', x - .018, x + .018, y0 + .02, y1 - .02, zt + f / 2, z1 - f, 'td')
    for i in range(n): M.face('glass_clear', [(a0 + i * pw, .085, zt + f / 2), (a0 + (i + 1) * pw, .085, zt + f / 2), (a0 + (i + 1) * pw, .085, z1 - f), (a0 + i * pw, .085, z1 - f)])
    for i in range(n):                                                           # 推拉窗扇，內外兩軌交錯
        y = .062 if i % 2 else .108; a, b, c, e = a0 + i * pw - (.016 if i else 0), a0 + (i + 1) * pw + (.016 if i < n - 1 else 0), z0 + f, zt - f / 2; s = .038
        for u, v, k, l in ((a, b, c, c + s), (a, b, e - s, e)): M.box('white', u, v, y - .015, y + .015, k, l)
        for u in (a, b - s): M.box('white', u, u + s, y - .015, y + .015, c + s, e - s, 'td')
        M.face('glass_clear', [(a + s, y, c + s), (b - s, y, c + s), (b - s, y, e - s), (a + s, y, e - s)])
        if q == 0:                                                               # 膠條與月牙鎖
            for u, v, k, l in ((a + s, b - s, c + s, c + s + .006), (a + s, b - s, e - s - .006, e - s)): M.box('black', u, v, y - .005, y + .005, k, l, 'lr')
            for u in (a + s, b - s - .006): M.box('black', u, u + .006, y - .005, y + .005, c + s + .006, e - s - .006, 'td')
            if i % 2: zc = mix(c, e, .5); M.box('steel', b - s + .008, b - .008, y + .015, y + .024, zc - .035, zc + .035, 'f'); M.tube('steel', [(b - s / 2, y + .024, zc), (b - s / 2, y + .040, zc), (b - s / 2 - .01, y + .044, zc + .035)], .006, 6)
def leaf(M, w=.90, h=2.03, m='door_yellow'):
    """黃木門扇：x 由鉸鏈往把手，外面是 -y"""
    q = Q(); t = .038; M.box(m, 0, w, 0, t, .012, h)
    if q == 2: return
    for y, s in ((0, -1), (t, 1)):
        for z0, z1 in ((.12, .84), (1.02, 1.86)):
            for a, b, c, d in ((.10, w - .10, z0, z0 + .03), (.10, w - .10, z1 - .03, z1), (.10, .13, z0 + .03, z1 - .03), (w - .13, w - .10, z0 + .03, z1 - .03)): M.box(m, a, b, *sorted((y, y + s * .010)), c, d, 'b' if s < 0 else 'f')
        M.box('steel', w - .10, w - .045, *sorted((y, y + s * .005)), .88, 1.12, 'b' if s < 0 else 'f')
        if q == 0: M.tube('steel', [(w - .072, y + s * .004, 1.02), (w - .072, y + s * .055, 1.02), (w - .10, y + s * .062, 1.02), (w - .19, y + s * .060, 1.02)], .010, 10); M.tube('steel', [(w - .072, y + s * .003, .93), (w - .072, y + s * .010, .93)], .014, 12)
    M.face('red_paper', [(.27, -.012, 1.16), (.63, -.012, 1.16), (.63, -.012, 1.70), (.27, -.012, 1.70)])
    if q == 0: [M.tube('steel', [(-.004, .006, z - .05), (-.004, .006, z + .05)], .009, 8) for z in (.25, 1.02, 1.82)]

# ============ 走廊側與南面的開間（兩棟共用，走廊構件由 lib_junior、lib_row 傳入） ============
def front(gallery, wall='wall_cream', dado=('dado_green', .80), door='door_yellow', dp=T / 2):
    """一間教室朝走廊的兩個開間：左半是教室後半（後門關著），右半是前半（前門往內開）。dp：外側洞口深，要接上 room() 的內側洞口"""
    def fn(M):
        q = Q(); X0 = M.X.copy()
        for side in 'LR':
            X = M.X = X0 @ Matrix.Translation((BW if side == 'R' else 0, 0, 0)); gallery(M); M.X = X; (a, b), (u, v) = DR[side], WN[side]; cut(M, wall, 0, BW, 0, FH, [(a, b, 0, DOOR), (u, v, SILL, HEAD)], dp); skirt(M, 0, BW, [(a - .06, b + .06)], dado[1], .012, dado[0])
            sash(M, u, v, SILL, HEAD, 4); M.box('stone_rail', u - .08, v + .08, -.10, .03, SILL - .07, SILL - .002); M.box(wall, u - .05, v + .05, -.03, 0, HEAD + .04, HEAD + .20, 'b')
            for x0, x1 in ((a - .06, a + .02), (b - .02, b + .06)): M.box('white', x0, x1, -.03, 0, 0, DOOR + .06, 'bd')                                 # 門框：外側線板與洞內框
            M.box('white', a + .02, b - .02, -.03, 0, DOOR - .02, DOOR + .06, 'blr'); [M.box('white', *e, 0, .16, *z, 'd') for e, z in (((a, a + .02), (0, DOOR)), ((b - .02, b), (0, DOOR)), ((a + .02, b - .02), (DOOR - .02, DOOR)), ((a + .02, b - .02), (2.06, 2.12)))]
            g = [(a + .02, .08, 2.12), (b - .02, .08, 2.12), (b - .02, .08, DOOR - .02), (a + .02, .08, DOOR - .02)]; M.face('glass_clear' if q < 2 else 'win_dark', g)
            if side == 'L': M.X = X @ Matrix.Translation((a + .02, .05, 0)); leaf(M, m=door)
            else: M.X = X @ Matrix.Translation((b - .03, .17, 0)) @ Matrix.Rotation(radians(93), 4, 'Z'); leaf(M, m=door)
            M.X = X
            if q == 2 and side == 'R': M.face('win_dark', [(a + .02, .10, 0), (b - .02, .10, 0), (b - .02, .10, 2.06), (a + .02, .10, 2.06)])
            if q < 2: x = b + .18 if side == 'L' else a - .21; M.box('white_clean', x, x + .03, -.62, -.04, 2.30, 2.56); M.box('steel', x, x + .03, -.62, 0, 2.56, 2.585)                 # 班牌
        M.X = X0
    return fn
def rear(back_parts, dado=('dado_green', .80), dp=T / 2):
    def fn(M):
        back_parts(M); cut(M, 'wall_cream', 0, BW, 0, FH, [(*WS, SILL, HEAD)], dp); sash(M, *WS, SILL, HEAD, 4); M.box('stone_rail', WS[0] - .08, WS[1] + .08, -.12, .03, SILL - .07, SILL - .002)
        if dado: skirt(M, 0, BW, [], dado[1], .012, dado[0])
    return fn

# ============ 室內 ============
def curtain(M, x0, x1, z0, z1, y, mode):
    """綠窗簾。mode 'tied'：兩片在下方打結，上緣露出 V 形窗面（見照片）；'open'：收到兩側"""
    q = Q(); xm = (x0 + x1) / 2; n = (56, 18, 8)[q]; Z = [i / ((14, 6, 3)[q]) for i in range((14, 6, 3)[q] + 1)]
    for s in (-1, 1):
        a = x0 if s < 0 else x1; G = []
        for v in Z:
            z = mix(z1, z0, v)
            if mode == 'tied': g = .46 * max(0, 1 - v / .56) ** 1.15; e = xm + s * (g + .012); k = 1 + .9 * math.exp(-((v - .56) / .10) ** 2)
            else: e = a - s * mix(.42, .50, v); k = 1.0
            G.append([(mix(a, e, i / n), y + (.040 * sin(i / n * 2 * pi * 7 + v * 1.3) + .012 * sin(i / n * 31 + v * 4)) * mix(.8, 1.25, v) / k, z) for i in range(n + 1)])
        for A, B in zip(G, G[1:]):
            for i in range(n): M.face('cloth_green', [B[i], B[i + 1], A[i + 1], A[i]][::-s], [(p[0], p[2]) for p in [B[i], B[i + 1], A[i + 1], A[i]][::-s]], True)
    if mode == 'tied' and q < 2: z = mix(z1, z0, .56); lathe_up(M, 'cloth_green', [(0, -.05), (.04, -.035), (.055, 0), (.04, .035), (0, .05)], 12, xm, y - .03, z)
def fixture(M, x, y):
    """吊掛的雙管格柵日光燈，長邊朝黑板"""
    q = Q(); z = 2.80; M.X = Matrix.Translation((x, y, 0)); a, w = .63, .155; M.box('white', -a, a, -w, w, z + .055, z + .075); [M.box('white', -a, a, *sorted((s * w, s * (w - .012))), z, z + .055) for s in (-1, 1)]; [M.box('white', *sorted((s * a, s * (a - .012))), -w + .012, w - .012, z, z + .055) for s in (-1, 1)]
    for s in (-1, 1): M.tube('class_lamp', [(-a + .02, s * .07, z + .032), (a - .02, s * .07, z + .032)], .015, 10 if q == 0 else 5)
    if q == 2: M.X = Matrix(); return
    for s in (-.42, .42): M.tube('white', [(s, 0, z + .07), (s, 0, H)], .008, 7); q == 0 and M.tube('white', [(s, 0, H - .03), (s, 0, H)], .035, 12)
    if q == 0:
        M.box('alu', -a + .012, a - .012, -.004, .004, z + .004, z + .052)
        for i in range(1, 14): u = mix(-a, a, i / 14); [M.box('alu', u - .002, u + .002, *sorted((s * .004, s * (w - .012))), z + .004, z + .050) for s in (-1, 1)]
    M.X = Matrix()
def chalkboard(M):
    """黑板牆：M.edge 座標，u 由學生左手邊（南）往右"""
    q = Q(); u0, u1, z0, z1 = 1.45, 6.05, .98, 2.20; f = .035; M.box('alu', u0, u1, -.05, 0, z1, z1 + f, 'b'); M.box('alu', u0, u1, -.05, 0, z0 - f, z0, 'b'); [M.box('alu', u, u + f, -.05, 0, z0, z1, 'btd') for u in (u0, u1 - f)]
    b = [u0 + f, 2.42, 5.08, u1 - f]; W0, V0, W1, V1 = ART['board']
    for i, (s, t) in enumerate(zip(b, b[1:])):
        y = -.040 if i == 1 else -.018; k = lambda u: mix(W0, W1, (u - u0) / (u1 - u0)); M.quad('class_art', (s, y, z0), (t, y, z0), (t, y, z1), (s, y, z1), ((k(s), V0), (k(t), V0), (k(t), V1), (k(s), V1)))
        if i == 1: [M.box('alu', u, u + .022, -.046, -.018, z0, z1, 'btd') for u in (s - .011, t - .011)]
    M.box('alu', u0, u1, -.13, -.05, z0 - f, z0 - f + .010); M.box('alu', u0, u1, -.13, -.122, z0 - f + .010, z0 - f + .030)
    if q == 0:
        for u, l, m in ((2.0, .08, 'paper'), (2.13, .06, 'paper'), (3.3, .07, 'yellow'), (3.42, .05, 'paper'), (4.4, .07, 'pl_red')): M.tube(m, [(u, -.09, z0 - .017), (u + l, -.085, z0 - .017)], .006, 8)
        for u in (2.7, 4.9): M.box('mat_navy', u, u + .14, -.115, -.062, z0 - .024, z0 - .004); M.box('class_wood', u, u + .14, -.115, -.062, z0 - .004, z0 + .014)
        M.box('white_clean', 3.62, 3.92, -.012, 0, z0 - .165, z0 - .085, 'b')                                       # 板下的插座
    for u in (1.95, 3.02, 5.18): M.box('plastic_dk', u - .10, u + .10, -.17, -.02, 2.40, 2.68); M.box('steel_dark', u - .03, u + .03, -.02, 0, 2.48, 2.60, 'b'); q == 0 and [lathe_front(M, 'black', r, u, -.171, z) for r, z in ((.062, 2.49), (.030, 2.61))]      # 喇叭
    M.box('mat_blue', 3.62, 3.92, -.035, 0, 2.38, 2.68, 'b'); panel(M, 'clock', 3.625, 3.915, 2.385, 2.675, -.037)
    for a in (2.05, 4.0):                                                        # 黑板燈：斜照的長燈罩，兩根吊桿
        X = M.X.copy(); M.X = X @ Matrix.Translation((a, -.62, 2.84)) @ Matrix.Rotation(radians(-24), 4, 'X'); M.box('white', 0, 1.30, -.09, .09, .02, .055); M.box('white', 0, 1.30, -.09, -.078, -.03, .02); M.box('white', 0, 1.30, .078, .09, -.03, .02); M.tube('class_lamp', [(.03, 0, 0), (1.27, 0, 0)], .015, 10); M.X = X
        if q < 2: [M.tube('white', [(a + s, -.62, 2.88), (a + s, -.62, H)], .008, 7) for s in (.25, 1.05)]
    if q < 2: M.tube('gym_grey', [(.02, -.025, 3.02), (D - 2 * T - .02, -.025, 3.02)], .014, 8, cap=False); [M.tube('gym_grey', [(u, -.025, 3.02), (u, -.025, 2.68)], .009, 7) for u in (1.95, 3.02, 5.18)]
def lathe_front(M, m, r, x, y, z):
    """朝 -y 的圓形喇叭單體"""
    M.tube(m, [(x, y + .001, z), (x, y - .006, z)], r, 20, cap=False); M.tube(m, [(x, y - .006, z), (x, y - .001, z), (x, y + .004, z)], r, 20, rs=[r, r * .8, r * .25], cap=True)
def cabinet(M, u0):
    """左前角的灰色鐵櫃：左半有門、貼紙，右半開放層架"""
    q = Q(); u1, y0, h = u0 + 1.12, -.46, 1.56; um = u0 + .56; m = 'steel_cab'; M.box(m, u0, um, y0, 0, 0, h, 'bd'); M.box(m, um, u1, -.02, 0, 0, h, 'bd'); M.box(m, u1 - .02, u1, y0, -.016, 0, h - .004, 'd'); [M.box(m, um, u1 - .02, y0, -.02, z, z + .02) for z in (.06, .43, .80, 1.17, h - .025)]
    if q == 2: return
    for z0, z1 in ((.08, .76), (.80, h - .03)): M.box(m, u0 + .015, um - .015, y0 - .012, y0, z0, z1, 'b'); M.box('steel', um - .07, um - .05, y0 - .024, y0 - .012, mix(z0, z1, .45), mix(z0, z1, .6))
    for i, (a, z) in enumerate(((.05, 1.02), (.29, 1.12))): panel(M, f'paper_{i}', u0 + a, u0 + a + .20, z, z + .28, y0 - .015 - .002 * i)
    W0, V0, W1, V1 = ART['books']
    for i, z in enumerate((.08, .45, .82, 1.19)): s = i * .22; M.quad('class_art', (um + .02, -.25, z), (u1 - .04, -.25, z), (u1 - .04, -.25, z + .27), (um + .02, -.25, z + .27), ((mix(W0, W1, s), V0), (mix(W0, W1, s + .3), V0), (mix(W0, W1, s + .3), V1), (mix(W0, W1, s), V1))); M.box('mat_dark', um + .02, u1 - .04, -.245, -.03, z, z + .24, 'fd')
def shelf(M, x0, x1, y0, h, n, key=0):
    """靠牆的木製矮櫃（格位在 -y 面），格內是書背"""
    q = Q(); W0, V0, W1, V1 = ART['books']; wood(M, x0, x1, y0 - .012, 0, h - .025, h, 0); wood(M, x0, x1, y0, 0, .0, .06, 0, 'd'); wood(M, x0, x1, -.015, 0, .06, h - .025, 0, 'b')
    for i in range(n + 1): x = mix(x0, x1 - .02, i / n); wood(M, x, x + .02, y0, -.015, .06, h - .025, 2, 'tdb')
    rows = 2 if h > .75 else 1
    if rows == 2: wood(M, x0 + .02, x1 - .02, y0 + .004, -.015, h * .52 - .01, h * .52 + .01, 0, 'b')
    if q == 2: return
    for r in range(rows):
        zb = .06 if r == 0 else h * .52 + .01; zt = (h * .52 - .01 if rows == 2 and r == 0 else h - .025) - .05
        for i in range(n):
            if R(0, 1) < .18: continue
            a, b = mix(x0, x1 - .02, i / n) + .024, mix(x0, x1 - .02, (i + 1) / n) - .004; s = R(0, .7); y = y0 + R(.04, .09); b2 = a + (b - a) * R(.6, 1); k = (b2 - a) / 1.7; M.quad('class_art', (a, y, zb), (b2, y, zb), (b2, y, zt), (a, y, zt), ((mix(W0, W1, s), V0), (mix(W0, W1, s + k), V0), (mix(W0, W1, s + k), V1), (mix(W0, W1, s), V1))); M.box('mat_dark', a, b2, y + .004, -.02, zb, zt - .02, 'fdb')
def room(M):
    q = Q(); X0, X1, Y0, Y1 = P, RL - P, T, D - T; W = Y1 - Y0
    M.face('terrazzo', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)]); M.face('class_ceil', [(X0, Y1, H), (X1, Y1, H), (X1, Y0, H), (X0, Y0, H)])
    if q == 0:
        for i in range(1, 6): x = mix(X0, X1, i / 6); M.face('bronze', [(x - .002, Y0, .003), (x + .002, Y0, .003), (x + .002, Y1, .003), (x - .002, Y1, .003)])
        for i in range(1, 6): y = mix(Y0, Y1, i / 6); M.face('bronze', [(X0, y - .002, .003), (X1, y - .002, .003), (X1, y + .002, .003), (X0, y + .002, .003)])
    w = 'class_wall'; pil = .17                                                  # 中間橫梁與兩側壁柱
    M.box(w, BW - pil, BW + pil, Y0, Y1, H - .48, H, 'tfb'); M.box(w, BW - pil, BW + pil, Y1 - .14, Y1, .86, H - .48, 'tdb'); M.box('dado_green', BW - pil - .006, BW + pil + .006, Y1 - .148, Y1, 0, .86, 'db')
    # 走廊側（x 反向）
    L = M.edge((RL, Y0), (0, Y0)); f = lambda g: (RL - g[1], RL - g[0]); dr = [DR['L'], tuple(v + BW for v in DR['R'])]; wn = [WN['L'], tuple(v + BW for v in WN['R'])]; cut(M, w, P, RL - P, 0, H, [(*f(g), 0, DOOR) for g in dr] + [(*f(g), SILL, HEAD) for g in wn], T / 2); skirt(M, P, RL - P, [(f(g)[0] - .05, f(g)[1] + .05) for g in dr])
    for g in dr:
        a, b = f(g); [M.box('white', *e, -.02, 0, *z, 'b') for e, z in (((a - .05, a), (0, DOOR + .05)), ((b, b + .05), (0, DOOR + .05)), ((a, b), (DOOR, DOOR + .05)))]; M.X = M.X
        if q < 2: M.box('white_clean', b + .12, b + .20, -.012, 0, 1.24, 1.36, 'b'); [M.box('white', b + .13 + i * .032, b + .154 + i * .032, -.018, -.012, 1.27, 1.33, 'b') for i in range(2)]        # 電燈開關
    # 南面
    M.edge((0, Y1), (RL, Y1)); cut(M, w, P, RL - P, 0, H, [(WS[0] + k * BW, WS[1] + k * BW, SILL, HEAD) for k in (0, 1)], T / 2); skirt(M, P, RL - P, [])
    for k, mode in ((0, 'open'), (1, 'tied')):
        a, b = WS[0] + k * BW - (.10 if k else .14), WS[1] + k * BW + .10; curtain(M, a, b, .74, 2.84, -.13, mode)
        if q < 2: M.tube('white', [(a - .03, -.13, 2.86), (b + .03, -.13, 2.86)], .012, 8); [M.box('white', x - .012, x + .012, -.14, 0, 2.85, 2.875, 'b') for x in (a, (a + b) / 2, b)]
    x = RL - .66; M.box('ac_white', x, x + .34, -.15, 0, 1.80, 2.42, 'b'); q == 0 and (M.box('ac_white', x + .02, x + .32, -.162, -.15, 1.83, 2.39, 'b'), M.box('plastic_dk', x + .20, x + .28, -.166, -.162, 2.22, 2.32, 'b'), M.tube('gym_grey', [(x + .17, -.05, 2.42), (x + .17, -.05, H)], .016, 8, cap=False))       # 配電箱
    shelf(M, BW + .30, BW + 2.60, -.32, .70, 5)
    # 黑板牆、講台、講桌、鐵櫃
    M.edge((X1, Y1), (X1, Y0)); cut(M, w, 0, W, 0, H, [], 0); skirt(M, 0, W, [], .90); chalkboard(M); cabinet(M, .22); M.X = Matrix()
    a, b, c, d, h = PLAT; M.box('terrazzo', a, b, c, d, 0, h, 'dr'); q < 2 and M.box('stone_post', a - .012, a + .03, c - .004, d + .004, h - .03, h + .004, 'd')
    x, y = a + .08, d - 1.02; M.box('steel_desk', x, x + .55, y, y + 1.05, h + .07, h + .92, 'd'); M.box('steel_desk', x - .02, x + .57, y - .02, y + 1.07, h + .92, h + .95); M.box('steel_dark', x + .03, x + .52, y + .03, y + 1.02, h, h + .07, 't')                    # 不鏽鋼講桌
    if q == 0: M.box('steel_desk', x - .006, x, y + .04, y + 1.01, h + .12, h + .87, 'r'); M.box('steel', x + .55, x + .56, y + .06, y + .50, h + .12, h + .86, 'l'); M.box('steel', x + .55, x + .56, y + .55, y + .99, h + .12, h + .86, 'l'); M.box('white_clean', x + .1, x + .4, y + .2, y + .42, h + .95, h + .965); M.box('pl_blue', x + .15, x + .37, y + .55, y + .85, h + .95, h + .975)
    # 後牆（推估）：公布欄、置物矮櫃、掃具櫃、垃圾桶
    M.edge((X0, Y0), (X0, Y1)); cut(M, w, 0, W, 0, H, [], 0); skirt(M, 0, W, [], .90); a, b = 1.55, 6.35; M.box('board_felt', a, b, -.018, 0, 1.02, 2.22, 'b')
    for u, v, s, t in ((a - .05, b + .05, .97, 1.02), (a - .05, b + .05, 2.22, 2.27), (a - .05, a, 1.02, 2.22), (b, b + .05, 1.02, 2.22)): wood(M, u, v, -.032, 0, s, t, 0 if v - u > 1 else 2, 'b')
    if q < 2:
        for i in range(16): u = a + .12 + (i % 8) * .585 + R(-.02, .02); z = (1.66 if i < 8 else 1.10) + R(-.02, .02); k = (i * 3 + i // 8) % 8; panel(M, f'paper_{k}', u, u + .33, z, z + .46, -.022 - .0022 * (i % 2)); q == 0 and [M.tube('pl_red' if i % 3 else 'yellow', [(u + e, -.022, z + .44), (u + e, -.034, z + .44)], .007, 8) for e in (.03, .30)]
    shelf(M, 1.55, 6.35, -.34, .86, 12); M.box('ac_white', 7.05, 7.95, -.42, 0, 0, 1.82, 'bd')
    if q < 2:
        for u in (7.06, 7.505): M.box('ac_white', u, u + .435, -.432, -.42, .06, 1.80, 'b'); M.box('steel', u + (.38 if u < 7.2 else .03), u + (.40 if u < 7.2 else .05), -.445, -.432, .86, 1.0)
        for i, u in enumerate((.95, 1.32)): lathe_up(M, ('pl_blue', 'pl_red')[i], [(0, .01), (.125, .01), (.155, .50), (.165, .51), (.165, .53), (.148, .53), (.12, .03), (0, .03)], (24, 12)[q], u, -.24, 0)
        if q == 0: M.tube('wood', [(7.0, -.10, .02), (6.93, -.03, 1.25)], .011, 8); M.box('straw', 6.88, 7.12, -.16, -.08, .0, .16)
    M.X = Matrix()
    # 天花：日光燈 2 x 3、投影機、線管
    for bx in (BW * .5 + .05, BW * 1.5 - .10): [fixture(M, bx, y) for y in (Y0 + 1.35, (Y0 + Y1) / 2, Y1 - 1.35)]
    x, y = BW + 1.15, 3.05; M.box('ac_white', x - .16, x + .16, y - .20, y + .20, 2.62, 2.74); M.tube('plastic_dk', [(x, y, 2.74), (x, y, H)], .022, 10)
    if q < 2: M.tube('black', [(x + .157, y - .08, 2.68), (x + .175, y - .08, 2.68)], .038, 16); M.tube('plastic_dk', [(x - .03, y, 2.76), (x - .06, y + .05, 2.95), (x - .02, y + .02, 3.15), (x - .03, y, H)], .012, 7)
    if q == 0: [M.box('plastic_dk', x - .10 + i * .03, x - .085 + i * .03, y - .204, y - .19, 2.65, 2.71, 'b') for i in range(6)]; [M.tube('steel_dark', [(x + a, y + b, 2.74), (x, y, 2.90)], .006, 6) for a in (-.1, .1) for b in (-.12, .12)]
    if q < 2: M.tube('gym_grey', [(x, y, H - .02), (x, Y1 - 1.9, H - .02), (X1, Y1 - 1.9, H - .02)], .014, 7, cap=False)
    # 左前角的電視：壁掛架、面向教室中央
    M.X = Matrix.Translation((X1 - .52, Y1 - .62, 2.12)) @ Matrix.Rotation(radians(-72), 4, 'Z'); M.box('plastic_dk', -.50, .50, -.03, .03, -.30, .30); M.face('black', [(-.475, -.032, -.265), (.475, -.032, -.265), (.475, -.032, .278), (-.475, -.032, .278)])
    if q < 2: M.box('plastic_dk', -.25, .25, .03, .07, -.18, .18, 'f'); M.box('steel_dark', -.10, .10, .07, .085, -.10, .10, 'f'); M.tube('steel_dark', [(0, .08, 0), (0, .42, 0)], .022, 10); M.box('steel', .30, .36, -.034, -.032, -.285, -.275, 'b')
    M.X = Matrix()

# ============ 桌椅與吊扇 ============
def leg(M, x, y, h, s=.021, cap=True):
    """方木腳，套橘紅色塑膠腳套"""
    q = Q(); wood(M, x - s, x + s, y - s, y + s, .05 if q < 2 else 0, h, 2, 'd' if q < 2 else 'td')
    if q < 2: M.box('cone', x - s - .004, x + s + .004, y - s - .004, y + s + .004, 0, .085)
def slotted(M, y0, y1, z0, z1, x0, x1, a, h, zc):
    """椅背上橫板，中間有圓端的手把孔：半寬 a、半高 h"""
    n = 8; H_ = [(s * (a - h) + s * h * cos(t), zc + s * h * sin(t)) for s in (1, -1) for t in [-pi / 2 + pi * i / n for i in range(n + 1)]]; k = len(H_)
    def outer(p):
        u, v = p[0] / a, (p[1] - zc) / h; m = max(abs(u), abs(v)); u, v = u / m, v / m; return (u * (y1 - y0) / 2, zc + v * ((z1 - zc) if v > 0 else (zc - z0)))
    c = (y0 + y1) / 2; O = [outer(p) for p in H_]; o, w = R(0, 1), R(0, 1); uv = lambda L: [(o + p[1], w + p[2]) for p in L]
    for i in range(k):
        j = (i + 1) % k; B = [H_[i], O[i], O[j], H_[j]]; corner = None
        if abs(O[i][0] - O[j][0]) > 1e-6 and abs(O[i][1] - O[j][1]) > 1e-6: corner = (O[i][0] if abs(abs(O[i][0]) - (y1 - y0) / 2) < 1e-6 else O[j][0], O[i][1] if abs(abs(O[i][0]) - (y1 - y0) / 2) > 1e-6 else O[j][1]); B = [H_[i], O[i], corner, O[j], H_[j]]
        for x, s in ((x1, 1), (x0, -1)): L = [(x, c + p, z) for p, z in B][::s]; M.face('class_wood', L, uv(L))
        E = [O[i], corner, O[j]] if corner else [O[i], O[j]]
        for p, r in zip(E, E[1:]): L = [(x1, c + p[0], p[1]), (x0, c + p[0], p[1]), (x0, c + r[0], r[1]), (x1, c + r[0], r[1])]; M.face('class_wood', L, uv(L))
        L = [(x0, c + H_[i][0], H_[i][1]), (x1, c + H_[i][0], H_[i][1]), (x1, c + H_[j][0], H_[j][1]), (x0, c + H_[j][0], H_[j][1])]; M.face('class_wood', L, uv(L))
def desk(kind):
    """課桌椅一組，朝 +x（黑板）。kind 0：抽屜裡有書；1：桌上放著黑書包；2：空的"""
    def fn(M):
        q = Q(); a, b, h = .225, .30, .75                                         # 桌：60 x 45 x 75 cm
        n = 3 if q < 2 else 1; [wood(M, -a - .01, a + .01, mix(-b, b, i / n) + (.0008 if i else 0), mix(-b, b, (i + 1) / n), h - .022, h, 0) for i in range(n)] if q == 2 else [wood(M, mix(-a - .01, a + .01, i / n) + (.0008 if i else 0), mix(-a - .01, a + .01, (i + 1) / n), -b, b, h - .022, h, 1) for i in range(n)]
        for x in (-a + .028, a - .028): [leg(M, x, y, h - .022, .022) for y in (-b + .032, b - .032)]
        for y in (-b + .032, b - .032): wood(M, -a + .05, a - .05, y - .010, y + .010, h - .19, h - .022, 0, 'tlr'); q < 2 and wood(M, -a + .05, a - .05, y - .012, y + .012, .16, .20, 0, 'lr')
        wood(M, a - .040, a - .020, -b + .054, b - .054, h - .19, h - .022, 1, 'tlr'); wood(M, -a + .03, a - .04, -b + .042, b - .042, h - .19, h - .178, 1, 'lr')
        if q < 2: wood(M, a - .040, a - .016, -b + .054, b - .054, .16, .20, 1, 'lr'); wood(M, -a + .018, -a + .036, -b + .054, b - .054, h - .048, h - .022, 1, 'tlr')
        if kind == 0 and q < 2:
            z = h - .177
            for i, (m, t, w) in enumerate((('white_clean', .022, .20), ('pl_blue', .016, .185), ('red_paper', .020, .19), ('paper', .018, .175), ('taxi_green', .014, .18))): y = -.17 + R(-.012, .012); M.box(m, -a + .055 + R(0, .02), a - .07, y, y + w, z, z + t - .001); z += t
            M.box('paper', -a + .06, a - .10, .06, .22, h - .177, h - .150)
        if kind == 1:                                                             # 書包
            zz = h + .001; O = lambda i, z: ([(x * i + .0, y * i + .02) for x, y in ((-.13, -.21), (.10, -.21), (.15, -.12), (.15, .12), (.10, .21), (-.13, .21), (-.17, .12), (-.17, -.12))], z); M.stack('mat_dark', [O(.86, zz), O(1.0, zz + .04), O(1.02, zz + .12), O(.94, zz + .19), O(.70, zz + .235)]); q == 0 and (M.tube('black', [(0, -.10, zz + .22), (0, -.07, zz + .275), (0, .11, zz + .275), (0, .14, zz + .22)], .012, 8), M.tube('steel_dark', [(.155, -.12, zz + .10), (.155, .16, zz + .10)], .004, 6), M.box('black', .150, .168, -.09, .13, zz + .02, zz + .09))
        # 椅：座高 43 cm，椅背 80 cm；坐板五片，中間微凹
        c = -.50; s, d_ = .185, .18; zs = .43
        for y in (-s, s): leg(M, c + d_, y, zs - .02, .019); leg(M, c - d_, y, .80, .019); wood(M, c - d_ + .019, c + d_ - .019, y - .010, y + .010, zs - .075, zs - .02, 0, 'lr'); q < 2 and wood(M, c - d_ + .019, c + d_ - .019, y - .011, y + .011, .15, .185, 0, 'lr')
        for x in (c - d_, c + d_): wood(M, x - .010, x + .010, -s + .019, s - .019, zs - .075, zs - .02, 1, 'lr')
        k = (5, 3, 1)[q]; g = (8, 3, 1)[q]; prof = lambda t: -.014 * (1 - (2 * t - 1) ** 2)
        for i in range(k):
            x0, x1 = mix(c - d_ + .022, c + d_ + .030, i / k) + .003, mix(c - d_ + .022, c + d_ + .030, (i + 1) / k) - .003; o, w = R(0, 1), R(0, 1)
            for j in range(g):
                t0, t1 = j / g, (j + 1) / g; ya, yb = mix(-s - .02, s + .02, t0), mix(-s - .02, s + .02, t1); za, zb = zs + prof(t0), zs + prof(t1); th = .018
                for L in ([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], [(x0, yb, zb - th), (x1, yb, zb - th), (x1, ya, za - th), (x0, ya, za - th)], [(x1, ya, za - th), (x1, yb, zb - th), (x1, yb, zb), (x1, ya, za)], [(x0, yb, zb - th), (x0, ya, za - th), (x0, ya, za), (x0, yb, zb)]): M.face('class_wood', L, [(o + p[1], w + p[0] + p[2]) for p in L])
                for e, y, z in ((j == 0, ya, za), (j == g - 1, yb, zb)):
                    if e: L = [(x0, y, z - th), (x1, y, z - th), (x1, y, z), (x0, y, z)][::1 if j == 0 and y < 0 else -1]; M.face('class_wood', L, [(o + p[0] * .3, w + p[2]) for p in L])
        x = c - d_
        if q == 0: slotted(M, -s + .019, s - .019, .675, .795, x - .009, x + .009, .085, .014, .742)
        else: wood(M, x - .009, x + .009, -s + .019, s - .019, .675, .795, 1, 'lr')
        if q < 2: wood(M, x - .009, x + .009, -s + .019, s - .019, .545, .59, 1, 'lr'); wood(M, x - .010, x + .010, -s + .019, s - .019, .20, .235, 1, 'lr'); [wood(M, x - .007, x + .007, y - .016, y + .016, .235, zs - .075, 2, 'td') for y in (-.06, .06)]
        if q == 0:                                                                # 桌側掛鉤、螺絲
            M.tube('steel', [(0, b - .020, h - .10), (0, b + .012, h - .10), (0, b + .020, h - .118), (0, b + .028, h - .092)], .0035, 6)
            for y in (-s, s): [M.tube('steel', [(x + u, y + (.019 if y > 0 else -.019), z), (x + u, y + (.0215 if y > 0 else -.0215), z)], .006, 8) for u, z in ((0, .73), (0, .57), (0, zs - .048), (2 * d_, zs - .048))]
        if q < 2: M.quad('desk_ao', (-.86, -.42, .004), (.36, -.42, .004), (.36, .42, .004), (-.86, .42, .004))
    return fn
def fan(M):
    """五葉吊扇，z=0 為天花"""
    q = Q(); lathe_up(M, 'bar_brown', [(0, -.07), (.03, -.07), (.075, -.02), (.075, 0)], (28, 12, 6)[q]); M.tube('steel_dark', [(0, 0, -.05), (0, 0, -.40)], .014, 10)
    lathe_up(M, 'bar_brown', [(0, -.60), (.05, -.60), (.075, -.575), (.085, -.55), (.135, -.535), (.150, -.505), (.150, -.455), (.125, -.42), (.06, -.395), (0, -.39)], (36, 14, 7)[q])
    if q == 0: lathe_up(M, 'bronze', [(.152, -.486), (.156, -.482), (.156, -.474), (.152, -.470)], 36); M.tube('steel', [(.03, 0, -.60), (.03, 0, -.72)], .002, 5); M.tube('bronze', [(.03, 0, -.72), (.03, 0, -.745)], .006, 8)
    for i in range(5):
        M.X = Matrix.Rotation(2 * pi * i / 5 + .3, 4, 'Z') @ Matrix.Translation((0, 0, -.535)) @ Matrix.Rotation(radians(11), 4, 'X'); n = (9, 4, 1)[q]; E = [(mix(.21, .66, t / n), (.052 + .020 * sin(min(1, t / n * 1.6) * pi / 2)) * (1 if t < n else .82)) for t in range(n + 1)]; m = 'bar_brown'
        for (x0, w0), (x1, w1) in zip(E, E[1:]):
            for z, s in ((.004, 1), (-.004, -1)): M.face(m, [(x0, -w0, z), (x1, -w1, z), (x1, w1, z), (x0, w0, z)][::s])
            for s in (-1, 1): M.face(m, [(x0, s * w0, -.004), (x1, s * w1, -.004), (x1, s * w1, .004), (x0, s * w0, .004)][::-s])
        x, w = E[-1]; M.face(m, [(x, -w, -.004), (x, w, -.004), (x, w, .004), (x, -w, .004)]); x, w = E[0]; M.face(m, [(x, w, -.004), (x, -w, -.004), (x, -w, .004), (x, w, .004)])
        if q < 2: M.box('bronze', .12, .26, -.022, .022, .004, .010); q == 0 and [M.tube('bronze', [(x, y, .010), (x, y, .015)], .006, 8) for x, y in ((.225, -.012), (.225, .012), (.25, 0))]
    M.X = Matrix()

# ============ 擺放 ============
def build(gallery, back_parts):
    proto('ClassFront', front(gallery), .004); proto('ClassBack', rear(back_parts), .004); proto('ClassRoom', room, .003); [proto(f'ClassDesk_{k}', desk(k), .0025) for k in range(3)]; proto('ClassFan', fan, .0015)
def place_room(x, y, z, lift, solid, floor, kind='Class', L=RL, W=D):
    """x、y：教室後方靠走廊的外牆角；z + lift 為地坪世界高度。L、W：這棟的教室長與進深，牆面照比例伸縮，桌椅與吊扇只調整間距、不變形"""
    kx, ky = L / RL, W / D; k_ = (kx, ky, 1); put(kind + 'Front', x, y, z, 0, (kx, 1, 1), lift); [put(kind + 'Back', x + (k + 1) * L / 2, y + W, z, pi, (kx, 1, 1), lift) for k in (0, 1)]; put('ClassRoom', x, y, z, 0, k_, lift); rnd = random.Random(int(x * 10 + z * 7))
    for i, w in enumerate(YW):
        for j, r in enumerate(XR): k = 1 if (i, j) in ((0, 3), (4, 1)) else 2 if rnd.random() < .3 else 0; u, v = x + r * kx, y + w * ky; put(f'ClassDesk_{k}', u + rnd.uniform(-.025, .025), v + rnd.uniform(-.02, .02), z, rnd.gauss(0, .025), 1, lift); solid(u - .55, u + .12, v - .17, v + .17)
    for u in (BW * .5 + .55, BW * 1.5 + .45): [put('ClassFan', x + u * kx, y + w * ky, z + H, u + w + x, 1, lift) for w in (T + 2.6, D - T - 2.6)]
    a, b = DR['L']; c, d = (v + BW for v in DR['R'])                             # 障礙物：外牆（前門開口）、隔間、櫃子、講桌
    for q in ((0, c - .06, 0, T), (d + .06, RL, 0, T), (0, RL, D - T, D), (0, P, 0, D), (RL - P, RL, 0, D), (BW + .3, BW + 2.6, D - T - .32, D), (RL - P - .46, RL, D - T - 1.36, D), (PLAT[0] + .06, PLAT[0] + .65, PLAT[3] - 1.04, PLAT[3] + .05), (0, P + .34, T + .8, D)): solid(x + q[0] * kx, x + q[1] * kx, y + q[2] * ky, y + q[3] * ky)
    f = z + lift; floor(x, x + L, y, y + W, f, f, 0); floor(x + PLAT[0] * kx, x + PLAT[1] * kx, y + PLAT[2] * ky, y + PLAT[3] * ky, f + PLAT[4], f + PLAT[4], 0)
def place_block(x, y, z, lift, solid, floor, n, nf=3, **k):
    """一排 n 間、疊 nf 層的教室；二樓以上走不到，不需要障礙物。回傳 [x, y, 地坪高, 間數, 層數, 長, 進深]，網頁端用來打光與判斷看不看得到室內"""
    L, W, no = k.get('L', RL), k.get('W', D), lambda *a: None
    for f in range(nf):
        for i in range(n): place_room(x + i * L, y, z + f * FH, lift, no if f else solid, no if f else floor, **k)
    return [round(v, 4) for v in (x, y, z + lift, n, nf, L, W)]

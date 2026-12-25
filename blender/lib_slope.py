"""圖書資訊大樓前往南到高年級大樓（圓塔樓）的柏油路：球場旁的排水帶、上坡與米黃矮牆、坡頂的花台、往跑道的缺口、斑駁的灰色擋土牆、圓塔樓前廣場，以及圓塔樓本身。
座標同 2_build_scene.py。路面高低在 lib_terrain.py 的 SLOPE／YWALL／GWALL／FORE；這裡的牆都用絕對高度，路面、標線貼著地形。
參考：排球場（上坡、矮牆端塊、花台擋土牆）、操場旁柏油路（擋土牆與停車格）、高年級大樓1、2（缺口、身障車位、U 型欄、榕樹停車格）、高年級大樓3（圓塔樓門廊）、圖書資訊大樓前（排水帶、人孔蓋）"""
from lib_mesh import *; import lib_street as St, lib_road as Rd, lib_campus as Cp; window, pipe = Cp.window, Cp.pipe; from lib_terrain import lin, road_z, ywall_x, GAP, GWALL, FORE, TOWER
Q = lambda: S.Q; UVS = json.load(open(TEX + 'slope_signs.json', encoding='utf8')); St.UVS.update(UVS)
CX, CY, CR, CZ = FORE; TOP = CZ + .10                                             # 廣場：圓心、半徑、路面高、鋪面高
STEP_S = 106.5                                                                    # 大台階的南端（「排球場」右側：台階到此接花台擋土牆）
GW = [(9.62, 106.5), (9.72, 110), (9.86, 114), (9.95, 116.6), (10.15, 117.7), (10.6, 118.55), (11.3, 119.1), (12.2, 119.34), (13.9, 119.4)]; GW_T, BED = 6.45, 6.36      # 花台擋土牆外緣、頂高、土面
YTOP = [(107, 6.56), (118, 6.50), (124, 6.40), (131, 6.32), (144, 6.20), (155, 5.95)]          # 米黃矮牆頂高：坡頂處只高出路面 0.4 m
GTOP = [(161.5, 6.20), (166, 5.95), (171, 5.76), (185, 5.68), (219, 5.62)]; G_END = 219.0      # 灰牆頂高
STALL, PITCH, STALL_X = 163.2, 5.75, 13.05                                       # 牆腳平行停車格：起點 y、格長、白線 x
TC_ = TOWER[:2]; TR, TU, TD = 9.2, 7.7, 5.2                                          # 圓塔樓：圓心（空拍圖與官方建物輪廓互相對照）、二樓環形欄板、三樓以上、內筒半徑
def materials():
    """在 make_flat() 之前呼叫"""
    mat('wall_stain', 'wall_stain.jpg', scale=1 / 5.12); mat('tile_tower', 'tile_tower.jpg', rough=.5, scale=.5); mat('tile_plaza', 'tile_plaza.jpg', rough=.5, scale=1 / 2.4); mat('tile_rose', 'tile_rose.jpg', rough=.5, scale=1 / 2.4); mat('sign_d', 'sign_d.jpg', rough=.5); mat('decals_slope', 'decals_slope.png', rough=.9, cutout=True)

# ============ 地面 ============
def gw_x(y): return lin([(b, a) for a, b in GW], y)
def road_e(y): return 6.24 if y < 106.9 else ywall_x(y) + .06 if y < GAP[0] else 9.24 if y < GAP[1] else GWALL[1] - .12
def road_w(y):
    """路面西緣：台階、花台牆腳、停車格外緣、往西的支路、廣場外側水溝、東南側小棟"""
    if y <= STEP_S: return 9.55                                                # 鑽到第一階台階底下
    if y < 119.38: return gw_x(y) + .12
    if y < 144: return 20.7
    if y < 151.4: return 27.9
    return 41.0 if y < 156.2 else 0
def arc_x(y, r, s=-1): return CX + s * math.sqrt(max(0, r * r - (y - CY) ** 2))
def strip(M, m, ys, xl, xr, z):
    for a, b in zip(ys, ys[1:]): M.face(m, [(xl(a + 1e-6), a, z), (xr(a + 1e-6), a, z), (xr(b - 1e-6), b, z), (xl(b - 1e-6), b, z)], smooth=True)
def span(a, b, d): n = max(1, round((b - a) / d)); return [a + (b - a) * i / n for i in range(n + 1)]
MOTIF = [(23.2, 166.0, .30), (26.6, 163.6, .30), (25.4, 169.8, .30), (22.0, 170.6, .30), (28.8, 160.9, .30), (28.6, 166.9, .30), (24.4, 174.0, .30), (28.2, 173.6, .30)]
HATCH = [(22.7, 154.5), (29.3, 154.5), (28.6, 156.5), (24.2, 158.2)]
def ground(M, sheet, line, arc):
    """M：Ground。面層高度：路面 .022、補丁 .025～.031、標線 .040"""
    rnd = random.Random(150); Z = .040; w = 'paint_white'
    strip(M, 'asphalt', span(60, 106.9, 4) , road_e, road_w, .022); strip(M, 'asphalt', sorted(set(span(106.9, 119.38, .7) + [106.9])), road_e, road_w, .022); strip(M, 'asphalt', span(119.38, 144, 1.2), road_e, road_w, .022); strip(M, 'asphalt', span(144, 151.4, 1.8), road_e, road_w, .022)
    strip(M, 'asphalt', [151.4, GAP[0]], road_e, lambda y: 41.0, .022); strip(M, 'asphalt', [GAP[0], 156.2], road_e, lambda y: 41.0, .022)
    G = CR + .47; ys = [156.2, CY - G + .001]                                        # 廣場北側到西側的柏油步道、東側沿水溝外緣
    strip(M, 'asphalt', ys, road_e, lambda y: 41.0, .022); Y = [CY - G * cos(radians(a)) for a in range(0, 91, 5)]; Y = sorted([y for y in Y if abs(y - GAP[1]) > .3] + [GAP[1]]); strip(M, 'asphalt', Y, road_e, lambda y: arc_x(y, G), .022)
    strip(M, 'asphalt', [CY - G * cos(radians(a)) for a in range(0, 41, 5)], lambda y: arc_x(y, G, 1), lambda y: 41.0, .022)
    strip(M, 'asphalt', [CY + G * sin(radians(a)) for a in range(0, 61, 6)], road_e, lambda y: arc_x(y, G), .022); strip(M, 'asphalt', span(CY + G * sin(radians(60)), 188, 2.6), road_e, lambda y: 24.5, .022); strip(M, 'asphalt', span(188, 212, 4), road_e, lambda y: 19.15, .022); strip(M, 'asphalt', span(212, 226, 1.4), lambda y: mix(road_e(212), 13.4, sstep(212, 217, y)), lambda y: 19.15 - 2.6 * sstep(213, 226, y), .022)      # 擋土牆尾端：路面收窄成小徑
    # 球場與路之間的水泥排水帶（「圖書資訊大樓前」）：表面剝落、邊緣不齊
    e = lambda y: 5.47 + .025 * sin(y * 3.1) + .02 * sin(y * 7.7); ys = span(60, 106.9, .42); strip(M, 'concrete', ys, e, lambda y: 6.24, .034); strip(M, 'concrete_dark', ys, lambda y: 6.19 + .03 * sin(y * 5.3), lambda y: 6.30 + .035 * sin(y * 4.1 + 1), .037)
    # 廣場：白色方磚、粉紅與深灰的拼花、粉紅磚收邊、水溝
    n = 96; pt = lambda r, i: (CX + r * cos(2 * pi * i / n), CY + r * sin(2 * pi * i / n))
    for a, b in ((0, 4), (4, 8), (8, CR - .30)):
        for i in range(n): M.face('tile_plaza', ([(CX, CY, .10)] if not a else [(*pt(a, i), .10)]) + [(*pt(b, i), .10), (*pt(b, i + 1), .10)] + ([(*pt(a, i + 1), .10)] if a else []))
    for i in range(n):
        u = i % 2 * .25; uv = [(u, 0), (u, .125), (u + .25, .125), (u + .25, 0)]; M.face('tile_rose', [(*pt(CR - .30, i), .10), (*pt(CR, i), .10), (*pt(CR, i + 1), .10), (*pt(CR - .30, i + 1), .10)], uv); M.face('concrete', [(*pt(CR, i), -.03), (*pt(CR, i + 1), -.03), (*pt(CR, i + 1), .10), (*pt(CR, i), .10)]); M.face('concrete_dark', [(*pt(CR, i), .026), (*pt(CR + .47, i), .026), (*pt(CR + .47, i + 1), .026), (*pt(CR, i + 1), .026)])
    for x, y, a in MOTIF:                                                        # 一塊粉紅長方形，右側與下側圍深灰磚
        X = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'); f = lambda x0, x1, y0, y1, u, z=.106: M.face('tile_rose', [X @ V(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))], [(u + p / 2.4, q / 2.4) for p, q in ((0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0))])
        f(-.75, .30, -.30, .30, .001); f(.30, .75, -.30, .60, .501); f(-.45, .30, .30, .60, .501)
    # 停車格
    cars = [STALL + i * PITCH for i in range(8)]; line([(STALL_X, STALL), (STALL_X, cars[-1])], .10, w, Z); [line([(GWALL[1] + .06, y), (STALL_X - .05, y)], .10, w, Z) for y in cars]
    line([(15.7, 124.0), (15.7, 144.0)], .10, w, Z); [line([(15.75, y), (20.4, y)], .10, w, Z) for y in span(124.0, 144.0, 2.5)]
    P = [(20.3, 145.6), (27.5, 145.6), (27.5, 150.2), (20.3, 150.2)]; line(P + P[:1], .10, w, Z); [line([(x, 145.65), (x, 150.15)], .10, w, Z) for x in (22.7, 25.1)]; line([(20.35, 147.9), (22.65, 147.9)], .10, w, Z); line([(25.15, 147.9), (27.45, 147.9)], .10, w, Z)      # 榕樹停車格
    # 身障車位：藍線、白斜紋、輪椅符號（「高年級大樓1」）
    line([(31.4, 151.9), (22.6, 151.9), (22.6, 154.45)], .12, 'paint_blue', Z); line([(22.6, 154.5), (29.4, 154.5)], .12, w, Z); line(HATCH[1:] + HATCH[:1], .12, w, Z)
    at = lambda s, t: V(HATCH[0]).lerp(V(HATCH[1]), s).lerp(V(HATCH[3]).lerp(V(HATCH[2]), s), t)
    for i in range(7): a, b = at(.02 + i * .125, .04), at(min(.98, .16 + i * .135), .96); line([a, b], .13, w, Z - .003)
    c = (24.9, 153.2); line([(c[0] - 1.15, c[1] - .75), (c[0] + 1.15, c[1] - .75), (c[0] + 1.15, c[1] + .75), (c[0] - 1.15, c[1] + .75), (c[0] - 1.15, c[1] - .78)], .11, w, Z)
    k = .52; q = lambda *L: [(c[0] - a * k, c[1] - b * k) for a, b in L]; line(q((.1, .62), (.1, -.05), (.62, -.05), (.82, -.62), (1.05, -.55)), .10, w, Z + .003); line(arc(c[0] - .02, c[1] + .16, .40, 20, 260, 16), .08, w, Z + .006); line(q((.12, .30), (.55, .30)), .08, w, Z + .009); M.face(w, [(c[0] - .06 + .10 * cos(2 * pi * i / 14), c[1] - .47 + .10 * sin(2 * pi * i / 14), Z + .003) for i in range(14)])
    # 補丁：淺色水泥、新舊柏油
    def rag(x, y, a, b, m, z, j=.12, n=54): M.face(m, [(x + (a * (1 + rnd.uniform(-j, j))) * cos(2 * pi * i / n), y + (b * (1 + rnd.uniform(-j, j))) * sin(2 * pi * i / n), z) for i in range(n)])
    rag(21.0, 157.4, 2.3, 1.0, 'concrete', .0255, .10); rag(18.7, 155.3, 1.5, 1.05, 'concrete', .0285, .12); rag(17.2, 152.6, 1.05, 1.7, 'concrete', .0255, .14)
    for x, y, a, b, r, m, z in ((7.6, 91.5, 1.5, 3.2, .02, 'asphalt_old', .025), (8.2, 65.5, 1.3, 2.6, 0, 'asphalt_new', .025), (7.4, 112.5, 1.8, 2.6, .05, 'asphalt_new', .025), (13.6, 127, 1.1, 5.5, .02, 'asphalt_old', .025), (12.9, 137.5, 1.4, 2.4, 0, 'asphalt_new', .025), (15.4, 166, 2.6, 1.4, .1, 'asphalt_old', .025), (16.2, 175.5, 1.0, 9.0, .01, 'asphalt_new', .025), (14.8, 196, 2.0, 3.0, 0, 'asphalt_old', .025), (33.6, 153.6, 2.4, 1.2, .04, 'asphalt_new', .025)): M.face(m, [(*p, z) for p in Rd.rag(Rd.box(x, y, a, b, r))])
    # 草島與榕樹樹穴
    for x, y, a, b, m in ((17.7, 147.6, 1.75, 2.3, 'grass'), (24.0, 148.9, .95, .95, 'soil')): rag(x, y, a, b, m, .034, .05, 28)
def decals(M):
    """裂縫、龜裂、牆腳落葉泥沙。M：Decals"""
    random.seed(151); LK = Rd.LIFT
    def dq(cell, x, y, w, h, a=0, z=.042): e, f = V((cos(a), sin(a), 0)) * w / 2, V((-sin(a), cos(a), 0)) * h / 2; p = V((x, y, z + R(0, .003))); u = cell * .5; M.face('decals_slope', [p - e - f, p + e - f, p + e + f, p - e + f], [(u + .004, .004), (u + .496, .004), (u + .496, .496), (u + .004, .496)])
    for a, b, k in (((7.9, 62), (7.7, 104), .35), ((8.0, 106), (9.0, 120), .2), ((9.6, 121), (13.4, 133), .25), ((13.6, 133), (13.4, 160), .35), ((16.4, 150), (14.8, 186), .3), ((17.8, 186), (17.2, 206), .4), ((12.6, 152), (24.5, 153), .3), ((30, 152.8), (40, 154.2), .3)): Rd.chain(M, (0, 1, 2, 3), a, b, 3.2, 2.0, .034, k)
    for _ in range(30): y = R(62, 208); x0, x1 = road_e(y) + 1.1, (min(road_w(y), 20) if y < 156 else 18.6) - 1.1; x1 > x0 and Rd.quad(M, random.choice((0, 1, 2, 3, 4, 5, 10, 11, 12)), R(x0, x1), y, R(1.8, 3.2), R(1.2, 2.2), R(0, 6.28), .034)
    for y in span(61, 105, 2.0): dq(0, 6.36, y + R(-.3, .3), 2.1, .34, pi / 2 + R(-.02, .02))                                                                            # 排水帶邊的乾草屑
    for y in span(108, 153, 2.1): dq(0, ywall_x(y) + .34, y, 2.2, .5, math.atan2(1, (ywall_x(y + .5) - ywall_x(y - .5))))
    for y in span(162.6, 206, 2.2): dq(0, GWALL[1] + .24, y, 2.3, .5, pi / 2)
    for i in range(22): t = radians(182 + i * 4.2); dq(0, CX + (CR + .32) * cos(t), CY + (CR + .32) * sin(t), 1.1, .30, t + pi / 2, .046)
    for x, y, w, h, a in ((8.4, 78.4, 1.8, 3.2, .1), (8.3, 88, 1.3, 2.4, 0), (18.7, 160.8, 2.6, 2.0, .3), (11.6, 158.4, 2.8, 3.6, 0)): dq(1, x, y, w, h, a)

# ============ 牆 ============
def _disp(y, z): return .012 * sin(y * 2.3 + 1.7 * sin(z * 2.9)) + .010 * sin(y * 5.9 + z * 4.1) + .007 * sin(y * 13.1 - z * 9.7)
def grey_wall(M):
    """跑道旁的混凝土擋土牆（「操場旁柏油路」）：厚約 1 m、壓頂粗糙、模板接縫與洩水孔，路面側滿是水漬"""
    q = Q(); x0, x1 = GWALL; y0, y1 = GAP[1], G_END; ys = span(y0, y1, (.42, 1.5, 7)[q]); nz = (8, 3, 1)[q]; top = lambda y: lin(GTOP, y) + (.016 * sin(y * 1.9) + .010 * sin(y * 7.3) if q < 2 else 0); bot = lambda y: road_z(y) - .5
    P = lambda y, k: (lambda t, b: (x1 + (_disp(y, mix(t, b, k)) if 0 < k < 1 and q < 2 else 0), y, mix(t, b, k)))(top(y) - .10, bot(y)); uv = lambda p: (p[1] / 6.4, .99 - (top(p[1]) - .10 - p[2]) / 3.5)
    for a, b in zip(ys, ys[1:]):
        for i in range(nz): f = [P(a, i / nz), P(b, i / nz), P(b, (i + 1) / nz), P(a, (i + 1) / nz)][::-1]; M.face('wall_stain', f, [uv(p) for p in f], smooth=True)
        ch = lambda y: .035 + .02 * abs(sin(y * 4.7)) if q < 2 else .03                       # 壓頂：缺角的斜邊
        A = lambda y: [(x1 + .05, y, top(y) - .11), (x1 + .06, y, top(y) - ch(y)), (x1 + .06 - ch(y), y, top(y)), (mix(x0, x1, .66), y, top(y) + .008), (mix(x0, x1, .33), y, top(y) + .004), (x0 - .04 + ch(y + 2), y, top(y)), (x0 - .05, y, top(y) - ch(y + 2)), (x0 - .04, y, top(y) - .11)]; U, W = A(a), A(b)
        for i in range(7): M.face('concrete', [U[i], W[i], W[i + 1], U[i + 1]], smooth=True)
        M.face('concrete_dark', [(x1, a, top(a) - .11), (x1, b, top(b) - .11), (x1 + .05, b, top(b) - .11), (x1 + .05, a, top(a) - .11)]); M.face('wall_stain', [(x0, a, 4.7), (x0, b, 4.7), (x0, b, top(b) - .1), (x0, a, top(a) - .1)][::-1], [(a / 6.4, .45), (b / 6.4, .45), (b / 6.4, .75), (a / 6.4, .75)][::-1])
    for y, s in ((y0, 1), (y1, -1)): t = top(y); f = [(x0, y, bot(y)), (x1, y, bot(y)), (x1, y, t - .1), (x0, y, t - .1)][::s]; M.face('wall_stain', f, [((p[0] + 3) / 6.4, .99 - (t - .1 - p[2]) / 3.5) for p in f]); M.box('concrete', x0 - .05, x1 + .06, y - .05 if s > 0 else y, y if s > 0 else y + .05, t - .11, t, 'b' if s > 0 else 'f')
    if q == 2: return
    for y in span(y0 + 3, y1 - 2, 6.1): M.box('black', x1 - .02, x1 + .016, y - .008, y + .008, bot(y) + .5, top(y) - .12, 'l')                                # 伸縮縫
    n = (14, 7)[q]
    for y in span(y0 + 2.2, y1 - 2, 2.05):                                          # 洩水管與拉桿孔
        z = road_z(y) + .42; M.tube('gym_grey', [(x1 - .05, y, z), (x1 + .045, y, z - .008)], .032, n); M.tube('hole_dark', [(x1 + .040, y, z), (x1 + .047, y, z)], .024, n)
        if q == 0: [M.tube('concrete_dark', [(x1 - .02, y + s, h), (x1 + .018, y + s, h)], .018, 7) for s in (-.55, .55) for h in (road_z(y) + .85, road_z(y) + 1.55)]
    a, b = 173.2, 177.6; k = (12, 5)[q]; g = lambda i, j: (lambda y, z: (x1 + _disp(y, z) + (.006 if q == 0 else .034), y, z))(mix(b, a, i / k), mix(road_z(175) + .45, road_z(175) + 1.75, j / 5))                       # 噴漆塗鴉
    for i in range(k):
        for j in range(5): M.face('decals_slope', [g(i + 1, j), g(i, j), g(i, j + 1), g(i + 1, j + 1)], [(u / k * .98 + .01, .505 + v / 5 * .49) for u, v in ((i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1))])
def _run(M, m, P, w, z0, top, mt=None, ch=.02, d=.5):
    """沿折線 P 的牆，厚 w，左右各退 w/2；top(弧長比例) 為頂高。頂緣倒角"""
    q = Q(); P = [V(p) for p in P]; n = len(P); L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]; N = []
    for i in range(n): t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); N.append(V((-t.y, t.x)))
    nz = (4, 1, 1)[q]
    for i in range(n - 1):
        T = [top(L[j] / L[-1]) for j in (i, i + 1)]; C = lambda j, o, z: (*(P[i + j] + N[i + j] * o), z)
        for s in (-1, 1):
            h = s * w / 2
            for k in range(nz): f = [C(0, h, mix(z0, T[0] - ch, k / nz)), C(1, h, mix(z0, T[1] - ch, k / nz)), C(1, h, mix(z0, T[1] - ch, (k + 1) / nz)), C(0, h, mix(z0, T[0] - ch, (k + 1) / nz))]; M.face(m, f if s < 0 else f[::-1], [((L[i + j]) * SCALE[m], p[2] * SCALE[m]) for j, p in zip((0, 1, 1, 0), f)][::1 if s < 0 else -1], smooth=True)
            f = [C(0, h, T[0] - ch), C(1, h, T[1] - ch), C(1, h - s * ch, T[1]), C(0, h - s * ch, T[0])]; M.face(mt or m, f if s < 0 else f[::-1], smooth=True)
        M.face(mt or m, [C(0, -w / 2 + ch, T[0]), C(1, -w / 2 + ch, T[1]), C(1, w / 2 - ch, T[1]), C(0, w / 2 - ch, T[0])], smooth=True)
    for i, s in ((0, 1), (n - 1, -1)): T = top(L[i] / L[-1]); f = [(*(P[i] + N[i] * o), z) for o, z in ((-w / 2, z0), (-w / 2, T - ch), (-w / 2 + ch, T), (w / 2 - ch, T), (w / 2, T - ch), (w / 2, z0))]; M.face(m, f[::s])
def yellow_wall(M):
    """車道與跑道之間的米黃矮牆（「排球場」端塊、「高年級大樓2」南端的階梯狀端牆）"""
    q = Q(); ys = span(108.1, GAP[0], (.36, 1.3, 4)[q]); P = [(ywall_x(y), y) for y in ys]; m = 'wall_yellow'
    _run(M, m, P, .25, 4.2, lambda t: lin(YTOP, mix(ys[0], ys[-1], t)) + (.004 * sin(t * 160) if q < 2 else 0), None, .018)
    B = rect(5.20, 5.70, 106.9, 108.2, .025); M.stack(m, [(B, 4.6), (B, 6.60), (off(B, -.025), 6.625)])                    # 端塊
    y = GAP[0]
    for i, (a, b, z) in enumerate(((10.75, 11.45, 5.62), (10.05, 10.75, 5.44), (9.35, 10.05, 5.27))): R_ = rect(a, b, y - .27, y - .02, .015); M.stack(m, [(R_, 4.2), (R_, z), (off(R_, -.015), z + .015)])
    if q == 2: return
    for y in span(112, 151, 3.9):                                                   # 伸縮縫、牆腳洩水孔
        x = ywall_x(y); t = V((ywall_x(y + .1) - ywall_x(y - .1), .2)).normalized(); M.X = Matrix(((t.x, -t.y, 0, x), (t.y, t.x, 0, y), (0, 0, 1, 0), (0, 0, 0, 1))); T = lin(YTOP, y)
        for s in (-1, 1): M.box('black', -.005, .005, *sorted((s * .120, s * .131)), 4.8, T - .02, 'd')
        M.box('black', -.005, .005, -.107, .107, T, T + .008, 'd'); M.tube('gym_grey', [(1.6, -.10, road_z(y) + .16), (1.6, -.150, road_z(y) + .155)], .026, 12) if T - road_z(y) > .5 else None; M.X = Matrix()
def bed_wall(M):
    """坡頂花台的灰色擋土牆，由台階南端繞過圓角到圖書資訊大樓（「排球場」右側），牆上掛「讓」標誌"""
    q = Q(); P = [V(p) for p in GW]; F = []
    for a, b in zip(P, P[1:]): n = max(1, round((b - a).length / (.30, 1.0, 3)[q])); F += [a.lerp(b, i / n) for i in range(n)]
    F.append(P[-1]); I = []
    for i, p in enumerate(F): t = (F[min(i + 1, len(F) - 1)] - F[max(i - 1, 0)]).normalized(); I.append(p + V((t.y, -t.x)) * .15)
    _run(M, 'wall_grey', I, .30, 4.4, lambda t: GW_T, 'concrete', .025); _run(M, 'wall_grey', [(9.64, STEP_S + .12), (11.4, STEP_S + .12), (13.02, STEP_S + .12)], .24, 4.4, lambda t: GW_T, 'concrete', .025)
    S_ = [(p.x + .1, p.y) for p in I[:-1]] + [(13.95, 119.0), (13.95, 118.72), (12.96, 118.72), (12.96, STEP_S + .2)]; c = (11.7, 112.5)
    for a, b in zip(S_, S_[1:] + S_[:1]): M.face('soil', [(*c, BED + .05), (*b, BED - .05), (*a, BED - .05)])
    if q == 2: return
    x = 9.60
    for y in span(108.6, 115.4, 2.3): M.box('black', x + (y - 106.5) * .031 + .012, x + (y - 106.5) * .031 + .022, y - .006, y + .006, 4.9, GW_T - .03, 'r')
    s = .30; X = (9.60, 107.9, 6.02); f = [(X[0], X[1] + s, X[2] + s * .8), (X[0], X[1] - s, X[2] + s * .8), (X[0], X[1], X[2] - s * .95)]; m, u0, v0, u1, v1 = UVS['yield']; U = lambda a, b: (mix(u0, u1, a), mix(v0, v1, b)); M.face(m, f[::-1], [U(.5, .03), U(.985, .945), U(.015, .945)]); g = [(p[0] + .012, p[1], p[2]) for p in f]; M.face('steel', g)
    for i in range(3): j = (i + 1) % 3; M.face('steel', [f[i], f[j], g[j], g[i]]); M.face('steel', [g[i], g[j], f[j], f[i]])
    M.box('steel', X[0] + .012, X[0] + .06, X[1] - .02, X[1] + .02, X[2] - .1, X[2] + .2)

# ============ 小物 ============
def u_rail(m, w=1.05, h=.46, r=.036):
    """廣場邊的不鏽鋼 U 型矮欄（「高年級大樓2」）：圓角彎管、底部套環與膨脹螺栓"""
    def f(M):
        q = Q(); k = (12, 4, 2)[q]; c = .16; A = [(-w / 2, 0, -.05), (-w / 2, 0, h * .35), (-w / 2, 0, h - c)] + [(-w / 2 + c - c * cos(pi / 2 * i / k), 0, h - c + c * sin(pi / 2 * i / k)) for i in range(1, k + 1)] + [(0, 0, h)]; P = A + [(-x, y, z) for x, y, z in A[:-1][::-1]]; M.tube(m, P, r, (16, 12, 8)[q])
        for s in (-1, 1) if q < 2 else ():
            M.tube(m, [(s * w / 2, 0, 0), (s * w / 2, 0, .012), (s * w / 2, 0, .022)], r * 1.9, (20, 10)[q], rs=[r * 1.9, r * 1.9, r * 1.15])
            if q == 0:
                for a in range(4): t = pi / 4 + a * pi / 2; M.tube('steel', [(s * w / 2 + .054 * cos(t), .054 * sin(t), .008), (s * w / 2 + .054 * cos(t), .054 * sin(t), .024)], .007, 6)
    return f
def solar_lamp(M):
    """太陽能路燈（「高年級大樓1、2」）：灰色鋼桿、桿頂傾斜的方形板、板下的燈頭與電池箱"""
    q = Q(); g = 'gym_grey'; M.stack('concrete', [(rect(-.24, .24, -.24, .24, .03), -.3), (rect(-.24, .24, -.24, .24, .03), .16), (rect(-.21, .21, -.21, .21, .03), .19)]); M.tube(g, [(0, 0, .18), (0, 0, 1.2), (0, 0, 5.3)], .062, 20, .042); M.X = Matrix.Translation((0, 0, 5.36)) @ Matrix.Rotation(.42, 4, 'X')
    M.box('solar', -.52, .52, -.40, .40, .012, .040); M.box('steel', -.54, .54, -.42, .42, -.022, .014)
    if q == 0:
        for i in range(1, 8): M.box('steel', -.52 + i * .13 - .002, -.52 + i * .13 + .002, -.40, .40, .040, .0425, 'd')
        for i in range(1, 5): M.box('steel', -.52, .52, -.40 + i * .16 - .002, -.40 + i * .16 + .002, .040, .0425, 'd')
        for x in (-.532, .532): M.box('alu', x - .010, x + .010, -.42, .42, .014, .048)
        for y in (-.412, .412): M.box('alu', -.54, .54, y - .010, y + .010, .014, .048)
    M.X = Matrix(); M.tube(g, [(0, 0, 4.72), (0, -.34, 4.84), (0, -.62, 4.86)], .026, 12); M.stack('pl_silver', [(rect(-.12, .12, -1.04, -.56, .04), 4.80), (rect(-.14, .14, -1.06, -.54, .05), 4.84), (rect(-.10, .10, -1.00, -.60, .04), 4.90)]); M.stack('lamp', [(rect(-.10, .10, -1.01, -.62, .03), 4.788), (rect(-.10, .10, -1.01, -.62, .03), 4.80)]); M.box('steel_dark', -.13, .13, .06, .24, 4.10, 4.46)
    if q: return
    M.cyl('steel', 0, 0, .19, .205, .13, seg=26); [M.tube('steel', [(.098 * cos(t), .098 * sin(t), .20), (.098 * cos(t), .098 * sin(t), .235)], .011, 8) for t in (pi / 4 + a * pi / 2 for a in range(4))]
    for z in (1.18, 4.05, 4.50, 4.68, 5.24): M.tube(g, [(0, 0, z), (0, 0, z + .04)], .070 if z < 2 else .058, 22)
    M.box('steel', -.035, .035, -.072, -.055, .62, .92); M.tube('steel_dark', [(0, -.075, .88), (0, -.080, .88)], .008, 8); [M.tube('steel', [(s * .20, .0, 5.33), (0, 0, 5.10)], .010, 8) for s in (-1, 1)]; [M.box('steel_dark', -.10, .10, .238, .244, 4.15 + i * .05, 4.17 + i * .05) for i in range(5)]
def plate(M):
    """長方形鑄鐵蓋（「圖書資訊大樓前」前景）：編織狀止滑凸條、中央圓形標記、四周鑄鐵框"""
    q = Q(); w, d = .64, .98; m = 'cast_iron'; M.box(m, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2 + .05, -.03, .010, 'd'); M.box('hole_dark', -w / 2 - .008, w / 2 + .008, -d / 2 - .008, d / 2 + .008, .0095, .0108, 'd'); M.box(m, -w / 2, w / 2, -d / 2, d / 2, -.02, .013, 'd')
    if q == 2: return
    nx, ny = ((14, 22), (7, 11))[q]; a, b = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -w / 2 + (i + .5) * a, -d / 2 + (j + .5) * b
            if math.hypot(x, y) < .115: continue
            u, v = (a * .43, b * .17) if (i + j) % 2 else (a * .17, b * .43); M.stack(m, [(rect(x - u, x + u, y - v, y + v), .013), (rect(x - u * .8, x + u * .8, y - v * .7, y + v * .7), .0185)])
    n = (36, 16)[q]; M.tube(m, [(.095 * cos(2 * pi * i / n), .095 * sin(2 * pi * i / n), .015) for i in range(n + 1)], .006, 8, cap=False); M.stack(m, [(rect(-.05, .05, -.012, .012), .013), (rect(-.045, .045, -.009, .009), .020)]); [M.stack(m, [(rect(x - .010, x + .010, -.05, .05), .013), (rect(x - .008, x + .008, -.045, .045), .020)]) for x in (-.036, .036)]
    for s in (-1, 1): M.box('hole_dark', s * .24 - .03, s * .24 + .03, .452, .468, .0135, .0192, 'd')
def post_sign(M, x, y, key, w, h, z, face, zb, back='steel'):
    """鐵管立牌：管座、抱箍與螺栓"""
    q = Q(); n = V((cos(face), sin(face))); M.tube('steel', [(x, y, zb - .05), (x, y, z + h / 2 + .03)], .024, 14); St.sign(M, key, (x + n.x * .034, y + n.y * .034, z), face, w, h, back, .008)
    if q: return
    M.tube('concrete', [(x, y, zb - .03), (x, y, zb + .03), (x, y, zb + .05)], .10, 20, rs=[.10, .10, .06]); t = V((-n.y, n.x))
    for s in (-1, 1): M.tube('steel', [(x, y, z + s * h * .3 - .014), (x, y, z + s * h * .3 + .014)], .031, 16); [M.tube('steel_dark', [(x + t.x * k + n.x * .030, y + t.y * k + n.y * .030, z + s * h * .3), (x + t.x * k + n.x * .042, y + t.y * k + n.y * .042, z + s * h * .3)], .008, 8) for k in (-.03, .03)]
def tile_bed(M, P, tops, soil, ins):
    """圓塔樓兩側的花台矮牆（「高年級大樓3」）：小磚牆面、水泥壓頂一段段降階。P：外牆折線，tops：各段頂高"""
    a, b = V(P[0]), V(P[1]); n = len(tops); q = Q()
    for i, t in enumerate(tops):
        p, r_ = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); L = M.edge(p, r_); M.box('tile_tower', 0, L, 0, .22, CZ - .8, t, 'd'); M.stack('concrete_dark', [(rect(-.05 if i else -.02, L + .02, -.05, .27), t), (rect(-.05 if i else -.02, L + .02, -.05, .27), t + .11), (rect(-.035, L + .005, -.035, .255), t + .125)])
        if q == 0: [M.box('black', x - .004, x + .004, -.052, .272, t + .02, t + .1255, 'd') for x in (L / 2,)]
    M.X = Matrix(); M.face('soil', [(*p, soil) for p in ins])
BEAN = [(31.55 + 1.55 * cos(t) * (1 + .10 * cos(2 * t)), 160.35 + (.62 + .12 * cos(t)) * sin(t)) for t in (2 * pi * i / 60 for i in range(60))]
R_WALL, L_WALL = ((37.6, 160.45), (33.6, 157.55)), ((24.6, 183.4), (29.8, 181.4))
def props(M):
    """廣場周圍：曲線花壇、兩側花台、標誌立牌、機車旁的水泥塊"""
    q = Q(); B = BEAN if q < 2 else BEAN[::4]; M.stack('concrete', [(B, CZ), (B, CZ + .28), (off(B, -.03), CZ + .33), (off(B, -.17), CZ + .33), (off(B, -.19), CZ + .26)], False); M.face('soil', [(*p, CZ + .27) for p in off(B, -.18)])
    tile_bed(M, R_WALL, [CZ + v for v in (1.36, 1.16, .94, .72)], CZ + .55, [(37.6, 160.2), (33.7, 157.4), (34.4, 156.5), (48.9, 156.5), (48.9, 160.2)]); L = M.edge((33.6, 157.55), (34.3, 156.4)); M.box('tile_tower', 0, L, 0, .2, CZ - .8, CZ + .66); M.box('concrete_dark', -.04, L + .04, -.04, .24, CZ + .66, CZ + .76); M.X = Matrix(); M.box('tile_tower', 34.2, 48.95, 156.35, 156.55, CZ - .9, CZ + .50); M.box('concrete_dark', 34.15, 48.95, 156.31, 156.59, CZ + .50, CZ + .59)
    tile_bed(M, L_WALL, [CZ + .95, CZ + 1.15], CZ + .82, [(24.7, 183.6), (29.9, 181.6), (31.5, 184.0), (31.5, 187.6), (24.7, 187.6)]); M.box('tile_tower', 24.5, 24.72, 183.4, 187.9, CZ - 1.8, CZ + .95); M.box('concrete_dark', 24.46, 24.76, 183.36, 187.9, CZ + .95, CZ + 1.05); M.box('tile_tower', 29.6, 30.15, 181.15, 181.7, CZ - .5, CZ + 1.42); M.box('concrete_dark', 29.55, 30.20, 181.1, 181.75, CZ + 1.42, CZ + 1.54); M.box('tile_tower', 31.3, 31.52, 184.2, 187.9, CZ - 2.2, CZ + .95); M.box('concrete_dark', 31.26, 31.56, 184.16, 187.9, CZ + .95, CZ + 1.05)
    post_sign(M, 33.05, 156.85, 'no_park', .50, .80, CZ + 1.86, atan2_(33.05, 156.85, 25, 164), CZ); post_sign(M, 30.4, 151.35, 'disabled', .30, .60, Tn.H(30.4, 151.35) + 1.75, atan2_(30.4, 151.35, 25, 162), Tn.H(30.4, 151.35))
    z = Tn.H(18.9, 149.9); M.stack('concrete', [(rect(18.4, 19.4, 149.6, 150.2, .05), z - .05), (rect(18.4, 19.4, 149.6, 150.2, .05), z + .16), (rect(18.44, 19.36, 149.64, 150.16, .05), z + .19)])
def atan2_(x, y, u, v): return math.atan2(v - y, u - x)

# ============ 高年級大樓的圓塔樓 ============
def tower(M):
    """「高年級大樓3」：架空門廊、寬大的二樓環形欄板、三樓整圈方格窗、四樓透空環廊；頂上是內縮的梯間（「排球場」遠處）。M.lift = 廣場鋪面高"""
    q = Q(); n = (140, 48, 22)[q]; (cx, cy), T = TC_, 'tile_tower'; pt = lambda a, r, z: (cx + r * cos(a), cy + r * sin(a), z); A = [2 * pi * i / n for i in range(n + 1)]
    def band(m, r, z0, z1, r1=None, inner=False, a0=0, k=1):                      # 環面；r1 讓上緣內外傾；磁磚依弧長鋪
        r1 = r if r1 is None else r1; s = SCALE.get(m, 1)
        for i in range(n):
            for j in range(k):
                u, v = mix(z0, z1, j / k), mix(z0, z1, (j + 1) / k); f = [pt(A[i], mix(r, r1, j / k), u), pt(A[i + 1], mix(r, r1, j / k), u), pt(A[i + 1], mix(r, r1, (j + 1) / k), v), pt(A[i], mix(r, r1, (j + 1) / k), v)]; w = [(A[i + e] * r * s, z * s) for e, z in ((0, u), (1, u), (1, v), (0, v))]; M.face(m, f[::-1] if inner else f, w[::-1] if inner else w, smooth=True)
    def disc(m, r0, r, z, up=True):
        for i in range(n): f = [pt(A[i], r0, z), pt(A[i], r, z), pt(A[i + 1], r, z), pt(A[i + 1], r0, z)] if r0 else [pt(0, 0, z), pt(A[i], r, z), pt(A[i + 1], r, z)]; M.face(m, f if up else f[::-1])
    def cope(r, z, d=.34): band('concrete_dark', r + .06, z, z + .22); band('concrete_dark', r + .06, z + .22, z + .25, r + .03); disc('concrete_dark', r - d, r + .03, z + .25); disc('concrete_dark', r, r + .06, z, False); band('concrete_dark', r - d, z - .02, z + .25, inner=True)
    W = 'wall_cream'; F2, F3, F4, RF = 3.75, 7.25, 10.75, 14.05                       # 各層樓板底
    band('brick_tan', TD, -1.6, F2); band('concrete', TR - .2, -.9, -.02); disc('concrete', 0, TR - .2, -.02)                                            # 門廊內筒
    band(W, TR + .10, F2 - .12, F2 + .32); disc(W, TD, TR + .10, F2 - .12, False); disc(W, TR, TR + .10, F2 + .32); band(W, TR - .03, F2 + .32, F2 + .42); band(T, TR, F2 + .42, F2 + 2.05); disc(T, TR - .03, TR, F2 + .42, False); cope(TR, F2 + 2.05); band(W, TR - .28, F2 + .5, F2 + 2.05, inner=True); disc('concrete', TD, TR - .28, F2 + .50)      # 二樓環形欄板
    band(W, TD + .4, F2 + .5, F3)
    band(W, TU + .10, F3 - .05, F3 + .30); disc(W, TD, TU + .10, F3 - .05, False); disc(W, TU, TU + .10, F3 + .30); band(T, TU, F3 + .30, F3 + 1.30)
    z0, z1 = F3 + 1.30, F3 + 2.95; band('win_dark', TU - .10, z0, z1); disc(W, TU - .12, TU + .04, z0); band(W, TU + .04, z0 - .08, z0); disc(W, TU - .12, TU, z1, False)      # 三樓方格窗
    band(T, TU, z1, F4 + 1.25); cope(TU, F4 + 1.25); band(W, TU - .28, F4 + .2, F4 + 1.25, inner=True); disc('concrete', 0, TU - .28, F4 + .2)
    band(W, TD - .6, F4 + .2, RF); disc(W, 0, TU + .02, RF, False); band(W, TU + .06, RF - .05, RF + .22); disc(W, TU, TU + .06, RF - .05, False); disc(W, TU, TU + .06, RF + .22); band(T, TU, RF + .22, RF + 1.0); cope(TU, RF + 1.0); disc('concrete', 0, TU - .25, RF + .55); band(W, TU - .30, RF + .5, RF + 1.0, inner=True)      # 四樓環廊與屋頂
    band('brick_tan', 4.4, RF + .5, RF + 3.0); band('concrete_dark', 4.75, RF + 3.0, RF + 3.35); disc('concrete_dark', 0, 4.75, RF + 3.0, False); band('roof_brown', 4.75, RF + 3.35, RF + 3.9, 3.0); disc('roof_brown', 0, 3.0, RF + 3.9)
    def rib(a, m, r0, r1, z0, z1, w, skip=''):                                          # 朝外的直條：窗框、樑
        e, s = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)); X = M.X; M.X = X @ Matrix(((e.x, s.x, 0, cx), (e.y, s.y, 0, cy), (0, 0, 1, 0), (0, 0, 0, 1))); M.box(m, r0, r1, -w / 2, w / 2, z0, z1, skip); M.X = X
    nw = 42
    for i in range(nw): rib(2 * pi * i / nw, 'white_clean', TU - .11, TU - .01, z0, z1, .10 if i % 3 else .20)
    if q < 2:
        for h, r in ((z0 + .02, .05), (z0 + .80, .04), (z1 - .06, .05)): band('white_clean', TU - .035, h, h + r); disc('white_clean', TU - .10, TU - .035, h + r); disc('white_clean', TU - .10, TU - .035, h, False)
        for i in range(nw): a = 2 * pi * (i + .5) / nw; i % 5 == 2 and rib(a, 'white_clean', TU - .05, TU + .16, z0 + .84, z0 + .87, 1.0)                 # 推開的氣窗
    seg = (22, 14, 8)[q]
    for i in range(12): a = radians(12 + i * 30); x, y, _ = pt(a, TR - 1.25, 0); cc = [(2 * pi * k / seg) for k in range(seg + 1)]; [M.face(T, [(x + .40 * cos(b), y + .40 * sin(b), h0) for b, h0 in ((s, -1.6), (t, -1.6), (t, F2 - .1), (s, F2 - .1))], [(s * .2, -.8), (t * .2, -.8), (t * .2, F2 / 2), (s * .2, F2 / 2)], smooth=True) for s, t in zip(cc, cc[1:])]; rib(a, W, TD, TR - .15, F2 - .48, F2 - .12, .30)
    for i in range(8):
        a = radians(20 + i * 45)
        for r, h0, h1 in ((TU - .5, F4 + .2, RF), (TR - 1.0, F2 + .5, F3)): M.tube(W, [pt(a, r, h0), pt(a, r, h1)], .19, 12)
    for i in range(12):                                                        # 二、四樓內筒的門窗
        a = 2 * pi * (i + .5) / 12; rib(a, 'win_dark', TD + .38, TD + .42, F2 + 1.35, F2 + 2.75, 1.5); q < 2 and [rib(a + s, 'white_clean', TD + .38, TD + .46, F2 + 1.30, F2 + 2.80, .06, 'l') for s in (-.12, 0, .12)]; i % 2 and rib(a, 'win_dark', TD - .62, TD - .58, F4 + .5, F4 + 2.5, 1.1)
    # 門廊正面（朝廣場）：磚色平牆、公布欄、港灣大圖、橫匾
    a = math.atan2(164.0 - cy, 25.0 - cx); e = V((cos(a), sin(a))); s = V((-e.y, e.x)); o = V((cx, cy)) + e * (TD + .10); L = M.edge(o - s * 3.1, o + s * 3.1); M.box('brick_tan', 0, L, 0, .9, -.1, F2 - .1)
    f = lambda key, x0, x1, z0, z1, y: (lambda m, a, b, c, d: M.face(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(a, b), (c, b), (c, d), (a, d)]))(*UVS[key])
    f('notice', .75, 5.45, 1.55, 2.54, -.075); f('harbor', .70, 5.50, .48, 1.42, -.055); f('lintel', 1.6, 4.6, 2.80, 3.13, -.045)
    for (x0, x1, z0, z1, y) in ((.75, 5.45, 1.55, 2.54, -.07), (.70, 5.50, .48, 1.42, -.05), (1.6, 4.6, 2.80, 3.13, -.04)): M.box('steel_dark', x0, x1, y, 0, z0, z1, 'b')
    if q < 2:
        for x0, x1, z0, z1 in ((.75, 5.45, 1.55, 2.54), (.70, 5.50, .48, 1.42)): [M.box('alu', p, r_, -.10, -.05, u, v) for p, r_, u, v in ((x0 - .04, x0, z0 - .04, z1 + .04), (x1, x1 + .04, z0 - .04, z1 + .04), (x0, x1, z0 - .04, z0), (x0, x1, z1, z1 + .04))]
        for x in (1.925, 3.10, 4.275): M.box('alu', x - .02, x + .02, -.09, -.05, 1.55, 2.54)
        f('poster_t', 5.72, 6.12, 1.10, 1.72, -.012)
    M.X = Matrix()
    if q: return
    for i in range(6): a = radians(42 + i * 60); x, y, _ = pt(a, TD + 1.5, 0); M.box('lamp', x - .30, x + .30, y - .30, y + .30, F2 - .20, F2 - .121, 't'); M.box('white_clean', x - .33, x + .33, y - .33, y + .33, F2 - .17, F2 - .121, 't')          # 吸頂燈
    x, y, _ = pt(math.atan2(-7.6, -5.6), TR - .8, 0); M.box('white_clean', x - .05, x + .05, y - .05, y + .05, F2 - .30, F2 - .12); M.tube('white_clean', [(x, y, F2 - .34), (x - .22, y - .16, F2 - .40)], .05, 14); M.tube('black', [(x - .22, y - .16, F2 - .40), (x - .226, y - .164, F2 - .402)], .038, 14)      # 監視器
    for i in range(nw): a = 2 * pi * (i + .5) / nw; rib(a, 'concrete', TU + .0, TU + .045, z0 - .10, z0 - .06, 1.1)

# ============ 停車格後方的端樓南面（「高年級大樓1、2」） ============
def annex_south(M):
    """底層架空、白磚圓柱；二樓後退的陽台配白色雙橫桿與暗紅柱；三樓挑出的米黃方盒，欄板有兩道長縫；靠路側一座磁磚圓頂。由 lib_school.campus_south 呼叫，M.lift 同端樓"""
    q = Q(); X0, X1, Y, D = 23.0, 33.4, 143.42, 2.05; L = M.edge((X1, Y), (X0, Y)); c = 'wall_cream'; F1, F2, F3 = .42, 2.95, 6.40       # 局部 x 由西（33.4）往東
    M.box('concrete', -.1, L + .1, -D - .25, 0, -1.2, F1 - .15, 'b'); M.box('tile_white', -.05, L + .05, -D - .1, 0, F1 - .15, F1, 'b'); M.box('concrete', L * .3, L * .8, -D - .62, -D - .25, -1.2, F1 - .29, 'b')
    for z, t in ((F2, .26), (F3, .24)): M.box(c, -.12, L + .12, -D - .28, 0, z, z + t, 'b'); M.box('roof_brown', -.16, L + .16, -D - .34, -D - .20, z + t - .02, z + t + .05); M.box('black', -.10, L + .10, -D - .245, -D - .225, z - .004, z, 't')
    n = (26, 14, 8)[q]
    for x in (.5, 3.65, 6.8, L - .5):
        M.tube('tile_tower', [(x, -D + .22, F1), (x, -D + .22, F2)], .21, n); M.box('maroon', x - .15, x + .15, -D + .05, -D + .35, F2 + .26, F3); M.box(c, x - .14, x + .14, -D + .1, 0, F2 - .3, F2, 'tb'); M.box(c, x - .14, x + .14, -D + .1, 0, F3 - .3, F3, 'tb')
    # 一樓：玻璃門、公布欄、長椅；二樓：門窗
    def leaf(x0, x1, z0, h, k, m='door_dark'):                                   # 對開門：門框、上半玻璃、下半踢腳板、把手與氣窗
        M.box(m, x0, x1, -.05, 0, z0, z0 + h, 'bd'); w = (x1 - x0) / k; M.box('gym_grey', x0 - .07, x1 + .07, -.13, 0, z0 + h, z0 + h + .08, 'b'); [M.box('gym_grey', x - .035, x + .035, -.12, 0, z0, z0 + h, 'bd') for x in (x0 - .035, x1 + .035)]
        for i in range(k):
            p, r_ = x0 + i * w + .05, x0 + (i + 1) * w - .05; M.box('win_dark', p + .09, r_ - .09, -.058, -.05, z0 + 1.02, z0 + h - .42, 'b'); M.box('win_dark', p, r_, -.058, -.05, z0 + h - .30, z0 + h - .05, 'b')
            if q == 2: continue
            for u, v, e, f in ((p, p + .09, z0 + .02, z0 + h - .34), (r_ - .09, r_, z0 + .02, z0 + h - .34), (p, r_, z0 + h - .42, z0 + h - .34), (p, r_, z0 + .92, z0 + 1.02), (p, r_, z0 + .02, z0 + .26)): M.box(m, u, v, -.085, -.05, e, f, 'b')
            x = r_ - .05 if i % 2 == 0 else p + .05; M.tube('steel', [(x, -.085, z0 + .98), (x, -.13, z0 + 1.0), (x, -.13, z0 + 1.28), (x, -.085, z0 + 1.30)], .012, 8)
    leaf(.85, 3.25, F1, 2.3, 2, 'gym_grey'); leaf(4.15, 6.25, F1, 2.3, 2); window(M, 7.3, 9.4, F1 + .85, F1 + 2.15, 4, 2, 0, 'win_dark', 'gym_grey', True); pipe(M, 6.75, F1, F2, 0, 'white_clean', .045) if q < 2 else None
    M.box('board_green', 9.55, 9.95, -.05, 0, F1 + 1.0, F1 + 1.6, 'b') if 'board_green' in FLAT else None
    for x0, x1, k in ((.7, 3.3, 4), (4.1, 6.9, 5), (7.4, L - .6, 4)): M.box('win_dark', x0, x1, -.05, 0, F2 + 1.05, F2 + 2.65, 'b'); [M.box('white_clean', a - .03, a + .03, -.09, -.05, F2 + 1.05, F2 + 2.65, 'b') for a in (mix(x0, x1, i / k) for i in range(k + 1))]; [M.box('white_clean', x0, x1, -.085, -.05, z, z + .06, 'b') for z in (F2 + 1.02, F2 + 1.9, F2 + 2.62)]
    for x0, x1 in ((.65, 3.5), (3.8, 6.65), (6.95, L - .65)):
        [M.box('white_clean', x0, x1, -D + .13, -D + .27, z, z + .15) for z in (F2 + .52, F2 + .86)]; [M.box('white_clean', a - .05, a + .05, -D + .15, -D + .25, F2 + .26, F2 + .86, 'd') for a in (x0 + .06, (x0 + x1) / 2, x1 - .06)]
    # 三樓方盒
    a, b, T = .05, 7.15, 10.15; z = F3 + .24; M.box(c, a, a + .18, -D - .15, 0, z, T, 'bd'); M.box(c, b - .18, b, -D - .15, 0, z, T, 'bd'); M.box(c, a - .06, b + .06, -D - .22, 0, T, T + .30, 'b'); M.box('concrete_dark', a - .08, b + .08, -D - .24, 0, T + .30, T + .34, 'b'); M.face('wall_yellow', [(a + .18, -.14, z), (b - .18, -.14, z), (b - .18, -.14, T), (a + .18, -.14, T)])
    for u, v in ((z, z + .30), (z + .42, z + .66), (z + .78, z + 1.10)): M.box(c, a + .18, b - .18, -D - .13, -D + .02, u, v)
    M.box(c, a + 3.2, a + 3.9, -D - .13, -D + .02, z + .30, z + .78, 'td'); window(M, 1.2, 3.4, z + 1.0, z + 2.3, 4, 2, -.14, 'win_dark', 'gym_grey'); X = M.X; M.X = X @ Matrix.Translation((0, -.14, 0)); leaf(b - 1.95, b - .95, z, 2.3, 1); M.X = X
    # 圓頂：貼磚的半橢球，頂上水泥蓋
    x, y, r = 8.75, -D + .75, 1.28; P = [(r * .94, 0), (r, .16), (r * 1.0, .42), (r * .965, .68), (r * .88, .92), (r * .74, 1.12), (r * .58, 1.24)]; O = (*[(p, z + h) for p, h in P],); Cp.lathe_up(M, 'tile_tower', O, (40, 20, 12)[q], x, y, 0); Cp.lathe_up(M, 'concrete_dark', ((r * .66, z + 1.22), (r * .66, z + 1.30), (r * .45, z + 1.40), (0, z + 1.44)), (40, 20, 12)[q], x, y, 0)
    if q < 2:
        for x in (.22, 7.35): M.tube('white_clean', [(x, -D - .36, F3 + .2), (x, -D - .10, F3 - .35), (x, -D - .10, F1 + .1)], .05, 12)
        M.box('lamp', 4.8, 5.2, -D + .5, -D + .62, F2 + 2.7, F2 + 2.86); M.box('gym_fgreen', 4.0, 6.4, -1.1, -.6, F1 + .40, F1 + .46) if 'gym_fgreen' in FLAT else M.box('wood', 4.0, 6.4, -1.1, -.6, F1 + .40, F1 + .46) if 'wood' in FLAT else M.box('concrete', 4.0, 6.4, -1.1, -.6, F1 + .40, F1 + .46)
        [M.box('concrete', x, x + .1, -1.05, -.65, F1, F1 + .40, 'd') for x in (4.2, 6.1)]
    M.X = Matrix()

# ============ 輸出、擺放、碰撞 ============
RAILS = range(17)
def rail_at(i): return radians(178 + i * 7.6)
def build():
    lods('Slope_Walls', lambda M: (grey_wall(M), yellow_wall(M), bed_wall(M)), 'Surroundings', 0)
    lods('Slope_Props', props, 'Props', .006); lods('Campus_Tower', tower, 'Buildings', 0, lift=TOP)
    proto('URail', u_rail('steel'), 0); proto('URailW', u_rail('white_clean', 1.35, .44, .034), 0); proto('SolarLamp', solar_lamp, .003); proto('PlateCover', plate, 0)
def walls(floors):
    s = St.solid
    def run(P, w, d=.8):
        for a, b in zip(P, P[1:]):
            n = max(1, round(math.dist(a, b) / d)) if min(abs(a[0] - b[0]), abs(a[1] - b[1])) > .04 else 1
            for i in range(n): (u, v), (p, q) = [(mix(a[0], b[0], t), mix(a[1], b[1], t)) for t in (i / n, (i + 1) / n)]; s(min(u, p) - w, max(u, p) + w, min(v, q) - w, max(v, q) + w)
    run([(ywall_x(y), y) for y in (107.1, 118.5, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 133, 138, 144, 155)], .125); s(9.35, 11.5, GAP[0] - .27, GAP[0]); s(*GWALL, GAP[1], G_END)
    run([(9.77, 106.6), (9.86, 110), (10.0, 114), (10.1, 116.6), (10.3, 117.6), (10.75, 118.4), (11.4, 118.95), (12.3, 119.2), (13.95, 119.25)], .15); s(9.62, 13.0, STEP_S, STEP_S + .24); s(12.9, 17.6, 118.4, 118.7)
    cx, cy = TC_; r = TD                                                           # 內筒以多層軸向盒近似
    for i in range(6): t0, t1 = asin_(i / 6), asin_((i + 1) / 6); h = r * i / 6; w = r * cos((t0 + t1) / 2); [s(cx - w, cx + w, *sorted((cy + g * h, cy + g * (h + r / 6)))) for g in (-1, 1)]
    a = math.atan2(164.0 - cy, 25.0 - cx); o = (cx + cos(a) * (TD - .3), cy + sin(a) * (TD - .3)); [s(o[0] - sin(a) * k - .42, o[0] - sin(a) * k + .42, o[1] + cos(a) * k - .42, o[1] + cos(a) * k + .42) for k in (-2.7, -1.8, -.9, 0, .9, 1.8, 2.7)]
    for i in range(12): t = radians(12 + i * 30); x, y = cx + (TR - 1.25) * cos(t), cy + (TR - 1.25) * sin(t); s(x - .36, x + .36, y - .36, y + .36)
    run([R_WALL[0], R_WALL[1], (34.3, 156.45), (48.9, 156.45)], .16, .6); run([L_WALL[0], L_WALL[1]], .16, .6); s(24.5, 24.72, 183.4, 187.9); run([(29.9, 181.4), (31.4, 184.2), (31.4, 187.9)], .16, .6); s(22.9, 33.6, 143.4, 145.75); [s(x - .5, x + .5, 159.75, 160.95) for x in (30.6, 31.6, 32.6)]; s(18.4, 19.4, 149.6, 150.2)
    for r_ in ((23, 36.2, 130.6, 144.2), (36.3, 95, 130.8, 144), (49.4, 86, 160.6, 176), (25.6, 45.6, 188.2, 200), (19.4, 25.5, 189.4, 198.67)): s(*r_)
    for i in RAILS: t = rail_at(i); x, y = CX + (CR - .22) * cos(t), CY + (CR - .22) * sin(t); u, v = abs(sin(t)) * .5 + .04, abs(cos(t)) * .5 + .04; s(x - u, x + u, y - v, y + v)
    n = 24                                                                      # 廣場鋪面比路面高 10 公分
    for i in range(n): a, b = CY - CR + 2 * CR * i / n, CY - CR + 2 * CR * (i + 1) / n; m = (a + b) / 2; w = math.sqrt(CR ** 2 - (m - CY) ** 2); floors.append([round(v, 3) for v in (CX - w, CX + w, a, b, TOP, TOP, 0)])
def asin_(v): return math.asin(min(1, v))
W_, S_, R_, K_ = (.62, .62, .60), (.40, .41, .42), (.16, .018, .022), (.02, .022, .026)
# 停車格的車，車頭朝北；依照片由北往南：白、暗紅、白（「操場旁柏油路」），其餘為垂直停車格（「排球場」坡頂後的白車）
PARKED = [['cross', 11.92, 166.05, -pi / 2 + .02, W_], ['altis', 11.94, 171.8, -pi / 2, R_], ['altis', 11.90, 177.6, -pi / 2 - .02, W_], ['sienta', 11.95, 194.9, -pi / 2, S_], ['altis', 18.0, 125.25, 0, W_], ['cross', 18.05, 127.75, .01, W_], ['altis', 18.0, 130.25, -.01, W_], ['sienta', 18.0, 135.25, 0, S_], ['altis', 18.0, 140.25, .01, K_]]
def off_road(n, x, y):
    """路面、廣場、牆上不長草木"""
    if n.startswith(('Grass', 'Shrub', 'Litter', 'Rain', 'Terminalia', 'Mango', 'Banyan', 'Palm')) and 60 < y < 214:
        e = .15 if n[0] in 'GSL' else .5
        if n.startswith('Litter'): return False
        return road_e(y) - e < x < (road_w(y) if y < 156.2 else 19.2) + e if not (15.9 < x < 19.5 and 145.2 < y < 150) and not (22.9 < x < 25.1 and 147.8 < y < 150) else False
    return False
def place(tree):
    rnd = random.Random(152); U = rnd.uniform; random.seed(152)
    for i in RAILS: t = rail_at(i); put('URail', CX + (CR - .22) * cos(t), CY + (CR - .22) * sin(t), .10, t + pi / 2)
    for x, y in ((9.55, 156.6), (9.55, 160.0)): put('URailW', x, y, .02, pi / 2); St.solid(x - .06, x + .06, y - .7, y + .7)
    for i in range(10): t = radians(-78 + i * 4.4); x, y = Cp.TC + (Cp.RO + .55) * cos(t), Cp.TY0 + (Cp.RO + .55) * sin(t); put('URailW', x, y, .03, t + pi / 2)                # 跑道彎道外緣的白色矮欄（「排球場」遠處）
    for y in range(8): put('GutterGrate', 5.86, 64.6 + y * 5.6, .021, pi / 2)
    for i in range(24): y = 62.2 + i * 1.86; abs((y - 64.6 + 2.8) % 5.6 - 2.8) > .62 and put('GutterHole', 5.84 + U(-.06, .06), y, .028, U(0, 6))
    for t in (190, 213, 236, 259): a = radians(t); put('GutterGrate', CX + (CR + .235) * cos(a), CY + (CR + .235) * sin(a), .015, a + pi / 2)
    for x, y in ((7.35, 79.6), (18.6, 152.9), (13.9, 141.5), (15.2, 171.4), (12.9, 121.6)): put('Manhole', x, y, -.030, x)
    put('PlateCover', 7.75, 76.7, .020, .04); put('PlateCover', 16.8, 184.5, .020, 0); put('PlateCover', 8.1, 97.4, .020, 0)
    for x, y, r in ((9.9, 139.6, .4), (20.0, 187.2, 1.2)): put('SolarLamp', x, y, 0, r); St.solid(x - .2, x + .2, y - .2, y + .2)
    put('StreetLamp', 33.0, 155.9, 0, pi); St.solid(32.8, 33.2, 155.7, 156.1)
    St.park_scooter(20.9, 149.2, 1.2, .024); St.park_scooter(21.9, 149.2, 1.35, .024)
    # 花台：兩棵樹、灌木與垂到牆緣的草
    for x, y, n, s in ((11.5, 109.6, 'Mango_1', .50), (12.0, 115.6, 'Rain_1', .40)): put(n, x, y, 0, U(0, 6), s, BED)
    for i in range(34): y = U(107.4, 118.0); x = U(10.4, 12.5); put(f'Shrub_{i % 3}', x, y, -.05, U(0, 6), (U(.30, .52), U(.30, .52), U(.34, .60)), BED)
    for i in range(130): y = U(107.1, 118.2); x = U(9.98 + (y - 106.5) * .04 + max(0, y - 116.8) * .55, 12.8); put('Grass_0', x, y, 0, U(0, 6), U(.7, 1.3), BED)
    # 牆與跑道間的植栽帶
    for x, y, n, s in ((9.0, 131.2, 'Mango_1', .62), (9.6, 137.0, 'Rain_1', .42), (9.5, 144.8, 'Mango_0', .60), (9.8, 151.6, 'Mango_1', .42)): put(n, x, y, 0, U(0, 6), s)
    for i in range(300):
        y = U(119.5, 154.6); b = ywall_x(y) - .22; a = max(Cp.TC + math.sqrt(max(0, (Cp.RO + .25) ** 2 - max(0, Cp.TY0 - y) ** 2)), 5.6); b > a + .1 and put(rnd.choice(('Grass_0', 'Grass_0', 'Grass_1')), U(a, b), y, 0, U(0, 6), U(.6, 1.2))
    for i in range(16): y = U(127, 154); put(f'Shrub_{i % 3}', ywall_x(y) - U(.5, 1.0), y, 0, U(0, 6), U(.28, .5))
    # 榕樹停車格、草島、廣場西北的菩提樹、草地上的樹
    put('Banyan', 24.0, 148.9, 0, .7, (.52, .52, .56)); put('Banyan', 17.7, 147.5, 0, 2.9, (.70, .70, .84)); put('Banyan', 38.6, 158.3, 0, 4.1, (.62, .62, .86), CZ + .5); [St.solid(x - r, x + r, y - r, y + r) for x, y, r in ((24.0, 148.9, .45), (17.7, 147.5, .55))]
    for i in range(70): t, r = U(0, 6.28), U(.3, 1); put('Grass_0', 17.7 + 1.6 * r * cos(t), 147.6 + 2.1 * r * sin(t), .02, U(0, 6), U(.5, .9))
    for x, y, n, s in ((30.4, 147.6, 'Juniper_0', 2.0), (33.6, 148.4, 'Juniper_1', 2.3), (36.6, 147.2, 'Juniper_0', 2.4), (39.8, 148.6, 'Rain_0', .52), (43.0, 149.2, 'Rain_1', .60), (31.8, 146.0, 'Juniper_1', 1.8)): put(n, x, y, 0, U(0, 6), s)
    for i in range(170): put('Grass_0', U(28.3, 44), U(145.2, 151.0), 0, U(0, 6), U(.6, 1.1))
    for i in range(26): put(f'Shrub_{i % 3}', *((U(34.8, 47), U(157.0, 159.7)) if i % 2 else (U(25.2, 30.9), U(184.0, 187.0))), 0, U(0, 6), (U(.5, .75), U(.5, .75), U(.6, 1.0)), CZ + (.5 if i % 2 else .78))
    for i in range(9): put('Ixora', 31.55 + U(-1.0, 1.0), 160.35 + U(-.28, .28), 0, U(0, 6), U(.28, .42), CZ + .26)
    put('Mango_1', 31.2, 160.35, 0, 1.0, (.20, .20, .27), CZ + .27)
    for x, y, s in ((22.4, 181.2, .42), (22.2, 204.5, .62), (23.0, 211, .7)): tree(f'Rain_{int(y) % 2}', x, y, s)
    for z, n in (((6.4, 9.0, 62, 104), 20), ((11.8, 15.4, 121, 150), 26), ((15.2, 27, 146, 156), 34), ((21, 31, 161, 178), 26), ((11, 18.6, 162, 205), 40)):
        for _ in range(n): x, y = U(*z[:2]), U(*z[2:]); put(f'Litter_{rnd.randrange(3)}', x, y, .10 if math.hypot(x - CX, y - CY) < CR else .024, U(0, 6), U(.6, 1.1))

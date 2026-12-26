"""國中部東側：老榕樹與環樹長椅、樹座鋪面、走廊無障礙坡道、腳踏車棚、卵石擋土牆。座標同 2_build_scene.py，物件貼地 (lift=Tn.H)。
依「國中部大樓(老榕樹).jpg」：由山牆、小簷、走廊柱反算相機（位置 (8.1, 33.4)、鏡頭高 5.8 m，各控制線誤差 1 像素內），再投影量出長椅 4.1 m 見方、樹幹叢寬約 2.1 m、車棚寬約 4.4 m。
「正門(國中部放大).jpg」核對長椅、坡道欄杆與樹冠高度；「空拍圖(門口處放大).jpg」核對樹冠範圍與車棚長度。
推估：車棚西段的長度與柱距、停車數量、擋土牆兩端、長椅背面、樹冠上半部。照片中的車棚也停了機車，依使用者說明做成腳踏車棚。地形見 lib_terrain.py 的 _yard"""
from lib_mesh import *; import lib_street as St; from lib_plants import Tree, flare; from lib_campus import handrail, corr; from lib_east import canopy
Q = lambda: S.Q; cat = St.cat
TX, TY = Tn.TREE; BO, BI, SEAT = 2.05, 1.36, .45                                  # 樹中心；長椅外緣、椅背內緣（半寬）、座高
EDGE = [(10.5, 29.45), (7.6, 30.2), (6.0, 31.8), (5.5, 34.0), (5.6, 37.0), (6.1, 38.3), (7.6, 38.9)]; EDGE = [tuple(V(EDGE[i]).lerp(V(EDGE[i + 1]), t) + (V(EDGE[min(i + 2, 6)]) - V(EDGE[i + 1]) - V(EDGE[i]) + V(EDGE[max(0, i - 1)])) * (-t * (1 - t) / 4)) for i in range(6) for t in (0, .25, .5, .75)] + [EDGE[-1]]
KERB = EDGE + [(15.4, 38.9), (15.9, 37.6), (18.93, 37.0)]                         # 樹座的白色緣石；東緣是圓弧
RX0, RX1, RY0, RY1 = 14.6, 19.0, 27.10, 28.52                                     # 走廊東端的無障礙坡道
SX0, SX1, SY0, SY1, NB = 25.0, 52.0, 41.25, 45.0, 6; EH, RH = 2.12, .84           # 車棚：柱列範圍、開間數、簷高、屋頂高差
WX0, WX1 = 18.8, 62.0; WF, WB = Tn.YWALL_S                                        # 擋土牆
FLATS = (('bench_maroon', (.125, .018, .022), .55, 0), ('shed_teal', (.018, .150, .160), .45, .2), ('shed_top', (.18, .40, .42), .42, .25), ('cobble_pale', (.27, .25, .17), .9, 0), ('cobble_moss2', (.13, .12, .035), .95, 0), ('bike_red', (.42, .022, .018), .3, .1), ('bike_blue', (.020, .060, .20), .3, .1), ('bike_silver', (.42, .43, .44), .32, .6), ('pole_orange', (.55, .10, .03), .5, 0))
def materials():
    """在 make_flat() 之前呼叫"""
    mat('cobble_moss', 'cobble_moss.jpg', scale=.5); mat('paver_yard', 'paver_yard.jpg', scale=1 / 1.2); mat('bark_banyan', 'bark_banyan.jpg', scale=1); mat('leaf_nest', 'leaf_nest.png', rough=.6, cutout=True); mat('sign_access', 'sign_access.jpg', rough=.4)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 老榕樹 ============
def old_banyan():
    """十多股樹幹與氣根癒合成一叢，在 2 m 高處往外散成粗枝；東、南、北三面的樹冠壓得很低，西面被教室擋住"""
    T = Tree('leaf_shrub', 'bark_banyan'); T.limb([V((0, 0, -.4)), V((0, 0, .3)), V((.03, 0, 1.0)), V((0, .05, 1.9)), V((-.05, 0, 2.5))], .60, .30, 16, [.74, .56, .44, .40, .20], .42)
    for i in range(24):                                                           # 癒合的樹幹：基部外擴、中段收攏、上方散開
        a = 2 * pi * i / 24 + R(-.12, .12); r = R(.60, .98); w = R(.065, .165); k = R(.95, 1.55); b = a + R(-.35, .35); P = [(r * 1.22, -.35, a), (r * 1.02, .05, a), (r * .80, .55, a + R(-.08, .08)), (r * .70, 1.15, a + R(-.12, .12)), (r * .84, 1.8, b), (r * k * 1.05, 2.5, b), (r * k * 1.45, 3.2, b + R(-.1, .1))]
        T.limb([V((q * cos(t), q * sin(t), z)) for q, z, t in P], w, w * .7, 11, [w * f for f in (1.9, 1.45, 1.05, .95, .95, .88, .7)], R(.55, .85))
    # 粗枝：(終點, 半徑, 起始高)。南枝、北枝的走向由照片量得
    B = [((-.7, 4.9, 4.3), .22, 1.35), ((-1.0, -3.4, 3.8), .21, 1.3), ((.5, -2.9, 5.2), .14, 1.7), ((-4.6, 1.5, 5.2), .15, 1.9), ((-5.6, -2.4, 5.6), .15, 2.0), ((-4.2, 3.9, 5.6), .15, 1.8), ((-2.4, -4.4, 6.0), .15, 1.9), ((.6, 3.2, 6.4), .15, 2.0), ((-1.6, .4, 7.6), .15, 2.3), ((1.4, .5, 7.2), .14, 2.3)]; L = []
    for e, r, z in B:
        e = V(e); d = V((e.x, e.y, 0)).normalized(); p = d * .55 + V((0, 0, z)); m = p.lerp(e, .42) + V((R(-.15, .15), R(-.15, .15), e.z * .06)); P = [p, p.lerp(m, .5) + V((0, 0, .10)), m, m.lerp(e, .5) + V((R(-.2, .2), R(-.2, .2), .16)), e]; P = [V(q) for q in cat([tuple(q) for q in P], 2)]; n = len(P); T.limb(P, r, r * .5, 12, [r * (1.15 - .62 * i / (n - 1)) for i in range(n)], .75); L.append((P, r))
        for j in range(5):                                                        # 次枝
            q = P[int(n * R(.35, .95))]; a = R(0, 6.28); f = q + (V((cos(a), sin(a), 0)) + d * .8).normalized() * R(1.3, 2.6) + V((0, 0, R(.5, 1.8))); f.x = min(f.x, 2.9); T.limb([q, q.lerp(f, .5) + V((R(-.12, .12), R(-.12, .12), .12)), f], r * .36, .022, 7); L.append(([q, f], r * .3))
            for _ in range(3): g = f + V((R(-1.1, 1.1), R(-1.1, 1.1), R(-.1, 1.0))); g.x = min(g.x, 3.1); T.limb([q.lerp(f, .6), f.lerp(g, .5) + V((0, 0, .08)), g], .026, .008, 5)
    T.limb([V((-.9, -3.0, 3.35)), V((-.95, -3.5, 3.15)), V((-1.0, -3.95, 3.35)), V((-1.0, -4.1, 3.95))], .15, .13, 11, [.12, .15, .15, .14])            # 北枝下方往上翹、鋸斷的短枝
    for a, r in ((2.5, .5), (3.6, .42)): T.limb([V((r * cos(a), r * sin(a), 1.7)), V((r * 1.5 * cos(a), r * 1.5 * sin(a), 2.3)), V((r * 2.3 * cos(a), r * 2.3 * sin(a), 2.9))], .085, .075, 9)
    for i in range(46):                                                           # 纏在樹幹外的氣根
        a = R(0, 6.28); r = R(.78, 1.0); z = R(1.8, 3.1); w = R(.012, .034); n = 7; T.limb([V(((r * (1.18 - .30 * sin(pi * t) + (.45 * max(0, t - .7)))) * cos(a + .22 * sin(t * 5 + i)), (r * (1.18 - .30 * sin(pi * t) + (.45 * max(0, t - .7)))) * sin(a + .22 * sin(t * 5 + i)), -.1 + z * t)) for t in (k / (n - 1) for k in range(n))], w, w * .7, 5, ao=.6)
    for i in range(210):                                                          # 垂掛的氣根：成束、長短不一
        P, r = L[i % len(L)] if i % 3 else L[random.choice((0, 6, 12, 18))]; t = R(.25, .98) * (len(P) - 1); q = P[int(t)].lerp(P[min(len(P) - 1, int(t) + 1)], t % 1); l = min(q.z - 1.9, R(.5, 2.6))
        if l > .25: d = V((R(-.06, .06), R(-.06, .06), 0)); T.limb([q, q + d + V((0, 0, -l * .5)), q + d * 1.4 + V((0, 0, -l))], R(.006, .013), .003, 4, ao=.55)
    for n, c, rx, rz, lo in ((1500, (-4.4, 0, 6.3), 4.9, 2.9, -.45), (1050, (-1.6, -4.3, 5.7), 3.7, 2.5, -.5), (1050, (-1.3, 4.4, 6.0), 3.7, 2.6, -.5), (1150, (-.4, 0, 7.6), 3.0, 2.3, -.3), (70, (-1.9, -.1, 4.1), 1.0, .40, -.8), (26, (-1.25, -1.2, 2.45), .35, .28, -.8), (22, (-1.2, .75, 2.2), .30, .25, -.8), (26, (-.7, -2.1, 2.5), .45, .28, -.8)): canopy(T, n, c, rx, rz, .55, .95, (0, 1), lo)
    return T
def nest_fern(M):
    """山蘇：帶狀葉由中心往外拱，黃綠、波浪邊"""
    M.rich = True; q = Q(); n = (30, 16, 8)[q]; m = (8, 4, 2)[q]
    for i in range(n):
        a = i * 2.4 + R(-.2, .2); u = i / (n - 1); L = R(.78, 1.05) * (1 - .25 * u); el = mix(.35, 1.30, u); d = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); w = R(.075, .10) * (1, 1.3, 1.9)[q]; ph = R(0, 1); sh = R(.78, 1.05)
        P = lambda t: d * (.04 + L * t * mix(cos(el), 1, t * .6)) + V((0, 0, .03 + L * (sin(el) * t - .62 * t * t))); nr = (V((0, 0, 1)) + d * .3).normalized(); C = lambda t: (min(1, sh * (.45 + .6 * t)), .6 * t, ph); e = lambda t, g: P(t) + s * (g * w) + V((0, 0, .030 * abs(g) + .012 * sin(t * 26 + g * 2)))
        for j in range(m):
            t, k = j / m, (j + 1) / m
            for g, h in (((-1, 0), (0, 1)) if q < 2 else ((-1, 1),)): M.face('leaf_nest', [e(t, g), e(t, h), e(k, h), e(k, g)], [(.5 + g * .46, t), (.5 + h * .46, t), (.5 + h * .46, k), (.5 + g * .46, k)], True, [nr] * 4, [C(t), C(t), C(k), C(k)])

# ============ 環樹長椅、緣石、坡道 ============
def board(M, m, u0, u1, z0, z1, skew=0):
    """斜接的長板：局部座標 x 沿邊、y 朝樹。u0、u1 = (離樹中心的距離, …)，兩端依距離成 45 度斜接；skew：上緣往內傾的距離"""
    g = .004; f = lambda u, z, s: (s * (u - g), -u, z); a, b = u1, u0; A = [f(a, z0, -1), f(a, z0, 1), f(a - skew, z1, 1), f(a - skew, z1, -1)]; B = [f(b, z0, -1), f(b, z0, 1), f(b - skew, z1, 1), f(b - skew, z1, -1)]
    M.face(m, A); M.face(m, B[::-1]); M.face(m, [A[3], A[2], B[2], B[3]]); M.face(m, [A[1], A[0], B[0], B[1]]); M.face(m, [A[1], B[1], B[2], A[2]]); M.face(m, [B[0], A[0], A[3], B[3]])
def bench(M):
    """四面環繞的暗紅木長椅：座面四條、外緣封板、椅背三條橫板往樹傾"""
    q = Q(); m = 'bench_maroon'; X = Matrix.Translation((TX, TY, 0)); w = (BO - BI - .06) / 4
    for k in range(4):
        M.X = X @ Matrix.Rotation(k * pi / 2, 4, 'Z')
        for j in range(4 if q < 2 else 1): a = BO - .03 - j * w; board(M, m, a - (w - .012 if q < 2 else 4 * w - .012), a, SEAT - .035, SEAT)
        board(M, m, BO - .035, BO, SEAT - .20, SEAT - .038); M.box(m, BO - .13, BO + .012, -BO - .012, -BO + .13, SEAT - .215, SEAT + .006)            # 封板與轉角木塊
        for z0, z1 in ((.55, .69), (.73, .87), (.91, 1.05)): s = (z0 - .5) * .24; board(M, m, BI - s - .032, BI - s, z0, z1, .034)
        for i in range(5):                                                       # 椅腳、椅背立柱、座面橫檔
            x = mix(-BO + .14, BO - .14, i / 4)
            if i < 4 or q == 2: M.box(m, x - .04, x + .04, -BO + .045, -BO + .125, -.10, SEAT - .036, 'd')
            if q == 2 or abs(x) > BI - .1: continue
            M.box(m, x - .03, x + .03, -BO + .13, -BI - .03, SEAT - .105, SEAT - .037); y = -BI + .04; M.face(m, [(x - .035, y, -.1), (x + .035, y, -.1), (x + .035, y + .13, 1.03), (x - .035, y + .13, 1.03)]); M.face(m, [(x + .035, y + .07, -.1), (x - .035, y + .07, -.1), (x - .035, y + .20, 1.03), (x + .035, y + .20, 1.03)]); [M.face(m, [(x + s * .035, y, -.1), (x + s * .035, y + .07, -.1), (x + s * .035, y + .20, 1.03), (x + s * .035, y + .13, 1.03)][::s]) for s in (1, -1)]
            if q == 0:                                                           # 螺絲頭
                for z in (.62, .80, .98): o = -BI + (z - .5) * .24; M.tube('steel_dark', [(x, o + .002, z), (x, o - .010, z)], .011, 7)
                for j in range(4): u = -BO + .03 + (j + .5) * w; M.tube('steel_dark', [(x, u, SEAT - .004), (x, u, SEAT + .003)], .010, 7)
    M.X = Matrix()
def rampz(x): return mix(Tn.H(RX0, 27.8) + .02, Tn.LEVEL['west'] + .1, (x - RX0) / (RX1 - RX0))
def yard(M):
    q = Q(); bench(M); K = [V(p) for p in KERB]
    for a, b in zip(K, K[1:]):                                                   # 白色緣石，每塊約 1 m
        n = max(1, round((b - a).length)); e = (b - a).normalized(); o = V((e.y, -e.x)) * .075
        for i in range(n): c, d = a.lerp(b, i / n) + e * .003, a.lerp(b, (i + 1) / n) - e * .003; P = St.ccw([tuple(c - o), tuple(d - o), tuple(d + o), tuple(c + o)]); M.stack('white', [(P, -.25), (P, .15), (off(P, -.012), .165)] if q == 0 else [(P, -.25), (P, .16)])
    H = Tn.H; n = 6; X = [mix(RX0, RX1 - .02, i / n) for i in range(n + 1)]       # 坡道與兩側白鐵欄杆
    for a, b in zip(X, X[1:]):
        c = [(a, RY0), (b, RY0), (b, RY1), (a, RY1)]; t = [(x, y, rampz(x) - H(x, y)) for x, y in c]; M.face('wash_grey', t)
        for (p, s), (u, v) in (((0, 1), (0, 1)), ((2, 3), (2, 3))): M.face('concrete', [(*c[p], -.3), (*c[s], -.3), t[s], t[p]])
    for y in (RY0 + .06, RY1 - .06):
        P = [(x, y, rampz(x) - H(x, y)) for x in X]; up = lambda p, h: (p[0], p[1], p[2] + h); M.tube('steel', cat([(RX0 - .22, y, .56), (RX0 - .30, y, .74), (RX0 - .16, y, .92)] + [up(p, .90) for p in P], 2), .021, 10); M.tube('steel', cat([(RX0 - .22, y, .56), up(P[0], .55)] + [up(p, .55) for p in P[1:]], 2), .017, 9); k = (30, 15, 5)[q]
        for i in range(k + 1): x = mix(RX0 + .05, RX1 - .1, i / k); z = rampz(x) - H(x, y); M.tube('steel', [(x, y, z - .02), (x, y, z + .90)], .019 if i % 5 == 0 or q else .010, 8 if q == 0 else 5, cap=False)
    # 無障礙標誌：坡道旁（下段橘色）、車棚前
    for x, y, h, r in ((16.7, 28.95, 2.55, 0), (24.1, 45.35, 2.35, 0)):
        M.tube('steel', [(x, y, -.2), (x, y, h)], .030, 12); (M.tube('pole_orange', [(x, y, .42), (x, y, 1.18)], .032, 12, cap=False) if x < 20 else None); X1, X2 = y - .26, y + .26; Z = h - .54; M.box('steel', x - .045, x - .030, X1, X2, Z, h, 'l'); M.quad('sign_access', (x - .046, X2, Z), (x - .046, X1, Z), (x - .046, X1, h), (x - .046, X2, h))
        if q == 0: [M.box('steel_dark', x - .030, x + .036, y - .045, y + .045, z, z + .035) for z in (Z + .10, h - .12)]
        if x > 20: M.box('pl_blue', x - .045, x - .032, X1, X2, Z - .16, Z - .02)

# ============ 腳踏車棚 ============
def shed(M):
    """山形屋頂、東端青綠封板的車棚：白色方管柱、斜撐、浪板屋頂、停車架"""
    q = Q(); ov, ye0, ye1, ym, z = .28, SY0 - .30, SY1 + .30, (SY0 + SY1) / 2, .06; x0, x1 = SX0 - ov, SX1 + ov; zr = z + EH + RH; ze = z + EH; n = (round((x1 - x0) / .19), round((x1 - x0) / .9), 1)[q]
    M.box('concrete', SX0 - .4, SX1 + .3, SY0 - .15, SY1 + .35, -.35, z, 'd')
    for y, s in ((ye0, 1), (ye1, -1)):                                            # 浪板：上緣脊、下緣簷，斷面為梯形肋
        for i in range(n):
            a = mix(x0, x1, i / n); w = (x1 - x0) / n; R_ = [(0, 0), (.52, 0), (.62, .026), (.90, .026), (1, 0)] if q == 0 else [(0, 0), (1, 0)]
            for (u, h), (v, k) in zip(R_, R_[1:]): f = [(a + u * w, y, ze + h), (a + v * w, y, ze + k), (a + v * w, ym, zr + k), (a + u * w, ym, zr + h)][::s]; M.face('shed_top', f); M.face('shed_teal', [(p, t, g - .006) for p, t, g in f][::-1])
        M.box('shed_teal', x0, x1, y - .012, y + .012, ze - .075, ze + .004)
    M.tube('shed_top', [(x0 - .02, ym, zr + .015), (x1 + .02, ym, zr + .015)], .05, 8)
    for x, s in ((x0 + .02, -1), (x1 - .02, 1)):                                   # 山牆封板：直紋浪板、簷緣包邊
        k = (22, 8, 1)[q]
        for i in range(k * 2 if q < 2 else 2):
            c = k * 2 if q < 2 else 2; a, b = mix(ye0, ye1, i / c), mix(ye0, ye1, (i + 1) / c); g = lambda y: ze + RH * (1 - abs(y - ym) / (ym - ye0)); o = s * (.014 if i % 2 and q == 0 else 0); f = [(x + o, a, ze - .05), (x + o, b, ze - .05), (x + o, b, g(b) - .005), (x + o, a, g(a) - .005)]; M.face('shed_teal', f[::s]); M.face('shed_teal', [(x - s * .010, p[1], p[2]) for p in f][::-s])
        q == 0 and M.face('shed_teal', [(x - s * .004, *p) for p in ((ye0, ze - .05), (ye1, ze - .05), (ye1, ze - .005), (ym, zr - .005), (ye0, ze - .005))][::s])                 # 肋間的底板，斜看不透光
        for y in (ye0, ye1): M.tube('shed_top', [(x + s * .02, y, ze), (x + s * .02, ym, zr + .01)], .028, 6)
    for i in range(NB + 1):
        x = mix(SX0, SX1, i / NB)
        for y, s in ((SY0, 1), (SY1, -1)):
            M.box('white_clean', x - .045, x + .045, y - .045, y + .045, z, ze - .02, 'd')
            if q == 0: M.box('steel', x - .10, x + .10, y - .10, y + .10, z, z + .012, 'd'); [M.tube('steel_dark', [(x + a, y + b, z + .012), (x + a, y + b, z + .035)], .011, 6) for a in (-.075, .075) for b in (-.075, .075)]
            for d in (-1, 1):                                                    # 柱頂斜撐
                if q < 2 and 0 <= i + d <= NB: M.tube('white_clean', [(x + d * .03, y, ze - .42), (x + d * .40, y, ze - .05)], .020, 6)
            q < 2 and M.tube('white_clean', [(x, y + s * .03, ze - .40), (x, y + s * .38, ze - .04)], .022, 6)
        M.box('white_clean', x - .03, x + .03, SY0, SY1, ze - .07, ze - .01); M.tube('white_clean', [(x, ym, ze - .02), (x, ym, zr - .06)], .024, 6)
        for y in (ye0 + .05, ye1 - .05): M.tube('white_clean', [(x, y, ze - .02), (x, ym, zr - .05)], .026, 6)
    for y in (SY0, SY1): M.box('white_clean', SX0, SX1, y - .03, y + .03, ze - .085, ze - .015)
    if q < 2:
        for t in (.28, .62, .94):
            for y in (ye0, ye1): v = mix(y, ym, t); M.tube('steel', [(x0 + .05, v, mix(ze, zr, t) - .035), (x1 - .05, v, mix(ze, zr, t) - .035)], .020, 6)
        for i in range(NB): x = mix(SX0, SX1, (i + .5) / NB); M.box('white', x - .62, x + .62, ym - .05, ym + .05, ze + .02, ze + .06); M.box('lamp', x - .60, x + .60, ym - .035, ym + .035, ze - .005, ze + .02, 't')
    for y in (RACK - .06, RACK + .42): M.tube('steel', [(SX0 + .4, y, z + .05), (SX1 - .4, y, z + .05)], .021, 8)
    if q < 2:
        for i in range(SLOTS):                                                   # 夾前輪的 U 形架
            x = SX0 + .75 + i * PITCH
            for d in (-.045, .045): M.tube('steel', cat([(x + d, RACK - .06, z + .05), (x + d, RACK + .02, z + .36), (x + d, RACK + .18, z + .44), (x + d, RACK + .34, z + .36), (x + d, RACK + .42, z + .05)], 3), .009, 6, cap=False)
RACK, PITCH = 44.24, .62; SLOTS = int((SX1 - SX0 - 1.4) / PITCH) + 1
def bicycle(col, kind):
    """學生腳踏車，車頭朝 +X。kind 0：平把登山車；1：低跨、有籃子與後貨架的淑女車"""
    def f(M):
        q = Q(); WR, xr, xf = .33, -.50, .56; w = col; city = kind == 1; tr = .017 if city else .025; ring = lambda x, r, t, m, n, seg: M.tube(m, [(x + r * cos(2 * pi * k / n), 0, WR + r * sin(2 * pi * k / n)) for k in range(n + 1)], t, seg, cap=False)
        for x in (xr, xf):
            n = (44, 18, 9)[q]; ring(x, WR - tr, tr, 'rubber', n, 9); (ring(x, WR - tr * 2 - .008, .011, 'steel' if city else 'steel_dark', n, 6) if q < 2 else None); M.tube('steel', [(x, -.055, WR), (x, .055, WR)], .022, 10); k = (32, 12, 0)[q]
            for i in range(k): t = 2 * pi * i / k; g = .03 * (-1) ** i; M.tube('steel', [(x + .024 * cos(t + g * 12), g, WR + .024 * sin(t + g * 12)), (x + (WR - tr * 2 - .01) * cos(t), 0, WR + (WR - tr * 2 - .01) * sin(t))], .0018, 3, cap=False, raw=True)
            if q == 0 and not city: M.tube('steel_dark', [(x, .040, WR), (x, .043, WR)], .078, 22)                     # 碟盤
            if q == 0 and not city:
                for i in range(48): t = 2 * pi * i / 48; r = WR + .002; [M.box('rubber', x + r * cos(t) - .008, x + r * cos(t) + .008, *sorted((s * .004, s * .021)), WR + r * sin(t) - .004, WR + r * sin(t) + .004) for s in (-1, 1)]
        bb = (-.06, 0, .285); st = (-.215, 0, .76); ht, hb = (.365, 0, .84), (.405, 0, .69); fk = [(hb[0], 0, hb[2]), (.425, 0, .62)]
        M.tube(w, [bb, st], .016, 10); M.tube(w, [ht, hb], .021, 12)
        if city: M.tube(w, cat([(.395, 0, .72), (.27, 0, .50), (.10, 0, .35), bb], 4), .021, 11); M.tube(w, cat([(.375, 0, .80), (.25, 0, .60), (.07, 0, .46), (-.115, 0, .45)], 4), .016, 9)
        else: M.tube(w, [(.395, 0, .72), bb], .021, 11); M.tube(w, [(.370, 0, .82), (-.200, 0, .715)], .017, 10)
        for s in (-1, 1): M.tube(w, [(bb[0], s * .03, bb[2]), (xr + .09, s * .056, WR), (xr, s * .056, WR)], .011, 8); M.tube(w, [(-.195, s * .018, .70), (xr, s * .056, WR)], .009, 8); M.tube(w if city else 'steel_dark', cat([(.425, s * .025, .63), (.440, s * .052, .59), (xf - .020, s * .056, .43), (xf, s * .056, WR)], 3), .014, 8)
        M.box(w if city else 'steel_dark', .405, .445, -.062, .062, .615, .650)
        # 座管、座墊、龍頭
        sz = .93 if city else .96; wd = 1.0 if city else .78; M.tube('steel', [st, (-.260, 0, sz - .04)], .013, 10); G = [[(x, y * h * wd, z + .010 * (1 - abs(y)) - .035 * abs(y) ** 3) for y in (-1, -.6, 0, .6, 1)] for x, h, z in cat([(-.40, .050, sz), (-.37, .088, sz + .010), (-.28, .080, sz + .005), (-.19, .040, sz + .002), (-.11, .020, sz)], 3)]
        St.surf(M, 'vinyl', G); St.surf(M, 'plastic_dk', [[(x, y, z - .034) for x, y, z in r] for r in G], True); M.tube('vinyl', [r[0] for r in G], .015, 6); M.tube('vinyl', [r[-1] for r in G], .015, 6)
        if city: B = cat([(.12, -.29, 1.00), (.22, -.25, 1.01), (.315, -.09, .99), (.315, .09, .99), (.22, .25, 1.01), (.12, .29, 1.00)], 3); M.tube('steel', [ht, (.335, 0, .99)], .013, 10); gp = [((.05, s * .305, .998), (.16, s * .272, 1.006)) for s in (-1, 1)]
        else: B = [(.385, -.33, .955), (.405, -.10, .935), (.405, .10, .935), (.385, .33, .955)]; M.tube('steel_dark', [ht, (.350, 0, .91), (.405, 0, .935)], .016, 10); gp = [((.383, s * .345, .957), (.392, s * .225, .947)) for s in (-1, 1)]
        M.tube('steel' if city else 'steel_dark', B, .011, 8); [M.tube('black', g, .017, 10) for g in gp]
        if q < 2:
            for (a, b, c), (d, e, h) in gp: M.tube('steel_dark', [(d + .035, e * .94, h - .01), (d + .055, mix(e, b, .5), h - .03), (a + .05, b, c - .035)], .006, 6)
        # 曲柄、踏板、鏈條、後變速或鏈蓋、側柱
        lathe = St.lathe; lathe(M, 'steel_dark', [(.0, -.050), (.085, -.050), (.090, -.046), (.085, -.042), (.0, -.042)], (30, 12, 6)[q], (bb[0], 0, bb[2])); lathe(M, 'steel_dark', [(.0, -.050), (.038, -.050), (.040, -.046), (.038, -.034), (.0, -.034)], (22, 10, 5)[q], (xr, 0, WR))
        for s in (-1, 1): M.tube('black', [(bb[0], -.046, bb[2] + s * .086), (xr, -.046, WR + s * .038)], .0055, 5); e = (bb[0] + s * .115, s * .085, bb[2] - s * .115); M.tube('steel', [(bb[0], s * .06, bb[2]), e], .010, 8); M.box('black', e[0] - .045, e[0] + .045, min(e[1], e[1] + s * .09), max(e[1], e[1] + s * .09), e[2] - .012, e[2] + .012)
        M.tube('steel_dark', [(-.16, .05, .29), (-.215, .17, .012)], .009, 8); M.box('lens_red', -.330, -.300, -.022, .022, .80, .84) if q < 2 else None
        if q == 0:
            for s in (-1, 1): M.tube('black', cat([(gp[0][1][0], s * .22, .97), (.44, s * .10, .93), (.455, s * .03, .80), (.44, s * .04, .64)], 5), .004, 5)
        if not city: return
        z0, z1 = .72, .96; lo = [(.42, -.12), (.61, -.12), (.61, .12), (.42, .12)]; hi = [(.40, -.17), (.69, -.17), (.69, .17), (.40, .17)]; loop = lambda P, z: [(x, y, z) for x, y in P + P[:1]]                              # 前籃、後貨架、擋泥板
        for t in ((0, .2, .4, .6, .8, 1), (0, .5, 1), (1,))[q]: M.tube('steel', loop([(mix(a, c, t), mix(b, d, t)) for (a, b), (c, d) in zip(lo, hi)], mix(z0, z1, t)), .0035 if t < 1 else .007, 5)
        if q < 2:
            for (a, b), (c, d), (e, g), (h, i) in zip(lo, lo[1:] + lo[:1], hi, hi[1:] + hi[:1]): n = (9, 4)[q]; [M.tube('steel', [(mix(a, c, k / n), mix(b, d, k / n), z0), (mix(e, h, k / n), mix(g, i, k / n), z1)], .0028, 4, cap=False, raw=True) for k in range(n)]
            for y in (-.055, 0, .055): M.tube('steel', [(-.28, y, .73), (-.80, y, .73)], .006, 6)
            for s in (-1, 1): M.tube('steel', [(-.72, s * .055, .73), (xr, s * .060, WR)], .006, 6)
        M.box('steel', .43, .60, -.11, .11, z0 - .004, z0); n = (16, 7, 3)[q]
        for x, a, b in ((xr, .35, 2.95), (xf, .55, 2.75)): G = [[(x + .352 * cos(t), .030 * v, WR + .352 * sin(t) + .007 * (1 - v * v)) for v in (-1, 0, 1)] for t in (mix(a, b, k / n) for k in range(n + 1))]; St.surf(M, 'steel', G); St.surf(M, 'steel', [[(x_, y, z - .003) for x_, y, z in r] for r in G], True)
    return f

# ============ 卵石擋土牆 ============
def wall(M):
    """黃綠青苔底、嵌灰白小卵石的擋土牆：近景每塊卵石都是凸出的石頭"""
    q = Q(); y = WF + .02; n = (60, 60, 52)[q]; X = [mix(WX0, WX1, i / n) for i in range(n + 1)]; lo = lambda x: Tn.H(x, WF - .3) - .35; hi = lambda x: max(Tn.H(x, WB + .3), Tn.H(x, WF - .3)) + .05
    for a, b in zip(X, X[1:]): M.face('cobble_moss', [(a, y, lo(a)), (b, y, lo(b)), (b, y, hi(b)), (a, y, hi(a))]); M.face('concrete_dark', [(a, y, hi(a)), (b, y, hi(b)), (b, WB + .06, hi(b)), (a, WB + .06, hi(a))]); M.face('concrete_dark', [(b, WB + .06, lo(b)), (a, WB + .06, lo(a)), (a, WB + .06, hi(a)), (b, WB + .06, hi(b))])
    M.face('cobble_moss', [(WX0, WB + .06, lo(WX0)), (WX0, y, lo(WX0)), (WX0, y, hi(WX0)), (WX0, WB + .06, hi(WX0))])
    if q == 2: return
    r = random.Random(5); u = r.uniform; p = (.205, .36)[q]; k = (6, 5)[q]; nx = int((WX1 - WX0) / p)
    for i in range(nx):
        x = WX0 + (i + .5) * p; z = lo(x) + .30
        while z < hi(x) - .07:
            if u(0, 1) < .80:
                a, b, c = x + u(-.05, .05), z + u(-.045, .045), u(.030, .062) * (1, 1.3)[q]; s = u(.72, 1.25); m = 'cobble_pale' if u(0, 1) < .74 else 'cobble_moss2'; d = c * u(.45, .75); t0 = u(0, 1); O = [(a + c * s * cos(t0 + 2 * pi * j / k), b + c * sin(t0 + 2 * pi * j / k)) for j in range(k)]
                A = [(v, y - .001, w) for v, w in O]; B = [(mix(a, v, .62), y - d, mix(b, w, .62)) for v, w in O]; [M.face(m, [A[j], A[(j + 1) % k], B[(j + 1) % k], B[j]], smooth=True) for j in range(k)]; M.face(m, B, smooth=True)
            z += p

# ============ 地面、輸出、擺放 ============
def ground(M):
    """在 Ground 網格內（貼地、沿格線切開）"""
    def rows(m, L, dz):
        for (y0, a, b), (y1, c, d) in zip(L, L[1:]): P = [(a, y0, dz), (b, y0, dz), (d, y1, dz), (c, y1, dz)]; P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]; M.face(m, P)
    xr = lambda y: 19 if y < 37 else mix(18.93, 15.9, (y - 37) / .6) if y < 37.6 else mix(15.9, 15.4, (y - 37.6) / 1.3); xl = lambda y: next((mix(a, c, (y - b) / max(1e-6, d - b)) for (a, b), (c, d) in zip(EDGE, EDGE[1:]) if b <= y <= d), EDGE[-1][0]); rows('paver_yard', [(y, xl(y), xr(y)) for y in sorted({round(y, 4) for _, y in EDGE} | {37.0, 37.001, 37.6})], .034)
    rows('soil', [(37.0, 18.93, 18.99), (37.6, 15.9, 18.99), (38.9, 15.4, 18.99), (39.05, 15.5, 18.99)], .036); rows('soil', [(28.52, 11.2, 19), (29.45, 10.5, 19)], .036); rows('paving', [(26.6, 9.4, 19), (28.52, 9.0, 19)], .030)
    rows('soil', [(TY - 1.25, TX - 1.25, TX + 1.25), (TY + 1.25, TX - 1.25, TX + 1.25)], .045)              # 椅子圍起來的樹穴
    rows('wall_grey', [(39.05, 17.6, 58.9), (45.96, 17.6, 58.9)], .026)
def build():
    lods('Campus_JuniorYard', yard, 'Props', .004, lift=Tn.H); lods('Campus_BikeShed', shed, 'Buildings', .003, lift=Tn.LEVEL['west'] + .02); lods('Campus_YardWall', wall, 'Buildings', 0)
    random.seed(1965); T = old_banyan(); proto('BanyanOld', lambda M: T.emit(M)); proto('NestFern', nest_fern)
    for i, (c, k) in enumerate((('bike_red', 0), ('bike_silver', 1), ('bike_blue', 0), ('black', 1))): proto(f'SchoolBike_{i}', bicycle(c, k), 0)
def walls(floors):
    s = St.solid; f = lambda *a: floors.append([round(v, 3) for v in a]); s(TX - 1.0, TX + 1.0, TY - 1.0, TY + 1.0)
    for a, b, c, d in ((-BO, BO, -BO, -BI), (-BO, BO, BI, BO), (-BO, -BI, -BO, BO), (BI, BO, -BO, BO)): s(TX + a, TX + b, TY + c, TY + d)
    for y in (RY0 + .06, RY1 - .06): s(RX0 - .28, RX1, y - .03, y + .03)
    f(RX0, RX1, RY0, RY1, rampz(RX0), rampz(RX1), 0); z = Tn.LEVEL['west'] + .08; f(SX0 - .4, SX1 + .3, SY0 - .15, SY1 + .35, z, z, 0)
    for i in range(NB + 1): x = mix(SX0, SX1, i / NB); [s(x - .06, x + .06, y - .06, y + .06) for y in (SY0, SY1)]
    s(SX0 + .4, SX1 - .4, 42.95, SY1); s(WX0, WX1, WF - .04, WB + .08); s(16.95, 17.45, 37.95, 38.35)
def clear(n, x, y): return n.startswith(('Grass', 'Shrub', 'Litter', 'Rain', 'Terminalia', 'Mango', 'Palm')) and (5.2 < x < 19 and 26.6 < y < 39.2 or 17.6 < x < 61.5 and 37.5 < y < 46.6)
def place():
    for n, I in INST.items(): I[:] = [i for i in I if not clear(n, i[0], i[1])]
    r = random.Random(29); u = r.uniform; put('BanyanOld', TX, TY, 0, 0, 1); put('RoyalPalm', 17.2, 38.15, 0, 1.1, (.60, .60, .31))
    for x, y, s in ((16.1, 38.35, .95), (17.4, 29.0, 1.05), (15.2, 29.0, .8), (18.45, 37.75, .75), (13.4, 28.98, .85)): put('NestFern', x, y, .02, u(0, 6.28), s)
    for x, y in ((17.9, 37.75), (18.4, 38.6), (16.7, 38.65), (15.9, 29.05), (14.3, 28.95), (12.5, 29.0), (11.8, 28.95), (18.3, 29.0)): put(f'Shrub_{r.randrange(3)}', x, y, .0, u(0, 6.28), (.36, .36, u(.30, .46)))
    for i in range(46): x = 20.8 + i * .89; put(f'Shrub_{i % 2 * 2}', x + u(-.1, .1), 47.1 + u(-.12, .12), 0, u(0, 6.28), (.60, .52, u(.62, .80)))                       # 牆上的黃綠籬
    for i in range(60): put('Grass_0', u(19.8, 60.5), u(46.45, 46.8), 0, u(0, 6.28), u(.7, 1.1))
    for n, x, y, s in (('Terminalia_1', 22.4, 45.1, .78), ('Terminalia_0', 28.6, 48.3, .80), ('Terminalia_2', 37.4, 48.2, .86), ('Terminalia_1', 48.2, 48.3, .80)): put(n, x, y, 0, u(0, 6.28), s); y < 46 and St.solid(x - .25, x + .25, y - .25, y + .25)
    for i in range(SLOTS):
        if i in (3, 4, 9, 15, 16, 17, 23, 29, 30, 36, 40) or i >= SLOTS: continue
        put(f'SchoolBike_{(i * 7 + i // 3) % 4}', SX0 + .75 + i * PITCH, RACK - .40, Tn.LEVEL['west'] + .08, pi / 2 + u(-.035, .035), 1, 0)

"""圖書資訊大樓（教學大樓）下方的穿堂、學務處門廳、西南翼下的通道，以及後方的魚池庭園。座標同 2_build_scene.py；建築部分 z=0 為 CL（6.5 m），庭園以 GZ 為地面。
照片對照：「圖資大樓穿堂參考」資料夾（2014 年拍攝，28 mm 等效焦距、沒有變焦，可直接由像素反算距離）：P1070151（穿堂往西看）、P1070229、235（地圖牆與捲門）、P1070303（往西看庭園）、P1070820（門廳）、
P1070324、329（室內水池）、P1070814、819（柱子、花台、綠色擋板）、P1070698、700、787（西南翼通道）、P1070110、117、241、770、777（庭園、環形座椅、竹叢、鋪面）。
門廳樓梯在牆後的走向、學務處內部與庭園西側的樹位照片看不到，是推估，見 README"""
from lib_school import *; from lib_plants import Tree, flare, at as at_t
GZ = Tn.COURT_Z                                                                  # 庭園地面高程，比穿堂低一階
FZ, CE = DZ + .006, 3.08                                                         # 穿堂地磚面、條板天花底
XW, XL0, XL1, YL, XF = 33.0, 28.75, 34.3, 106.6, 28.9                                      # 穿堂西緣、門廳東牆與西牆、門廳南牆、門廳天花東緣（大樓梯底）
OX, OY, PX = 41.0, 98.6, 45.4                                                    # 土黃量體西牆、北牆；通道外緣
WRAPS = ((31.4, 86.3, 1, .9), (31.4, 90.4, 2, .4), (31.4, 94.5, 3, 1.6)); BARE = ((30.9, 98.3), (30.4, 99.95)); SQ = (32.62, 96.6, .40); CR_ = .45       # 包圖圓柱（x, y, 圖, 起始角）、素面圓柱、方柱
POND_IN = [(26.4, 91.9), (28.2, 91.5), (30.0, 92.1), (30.3, 93.4), (29.5, 94.5), (28.6, 95.4), (27.0, 95.8), (26.15, 94.8), (26.0, 93.2)]
POND = [(38.75, 92.7), (39.4, 90.8), (41.2, 90.05), (43.2, 90.4), (44.0, 91.8), (43.2, 93.1), (41.8, 93.4), (40.7, 94.7), (39.4, 94.6)]
RING = (37.7, 93.9, .92, 1.38); BED = (38.0, 86.4, 3.0); BAM = (37.2, 86.9)       # 環形座椅（圓心、內外半徑）、竹叢草圃、竹叢
PL = (33.9, 39.4, 96.2, 97.4)                                                    # 土黃花台
ARC = (41.5, 84.0, 7.6, 194, 158)                                                # 弧形矮牆：圓心、半徑、起訖角（由北到南）
WAY = (43.4, 86.2); LAMPS = ((47.4, 99.6), (48.5, 95.8), (48.6, 90.0), (46.6, 85.2), (43.2, 82.9)); OWN = [False]; XS_ = 29.3
FLATS = (('door_oak', (.42, .26, .115), .5, 0), ('frame_brown', (.155, .058, .028), .5, 0), ('panel_green', (.010, .120, .040), .4, 0), ('rail_grass', (.020, .165, .050), .4, 0), ('bench_red', (.088, .058, .052), .7, 0), ('bamboo_culm', (.25, .215, .075), .45, 0), ('lily', (.075, .16, .030), .45, 0), ('periwinkle', (.80, .19, .55), .6, 0),
         ('skirt_maroon', (.075, .022, .020), .5, 0), ('light_iron', (.040, .050, .058), .5, .3), ('elec_beige', (.40, .37, .28), .5, 0), ('grille_cream', (.62, .56, .40), .55, 0), ('stone_pale', (.42, .41, .38), .9, 0))
def materials():
    """在 make_flat() 之前呼叫"""
    for n, s in (('tile_court', 1 / 1.2), ('aggregate_dk', 1), ('aggregate_col', 1), ('tile_map', 1 / 2.4), ('tile_amber', 1 / 2.4), ('tile_wing', 1 / 2.4), ('slate_plank', 1 / 2.4), ('paver_court', 1 / 1.6), ('wall_strip', 1)): mat(n, n + '.jpg', scale=s)
    for n in ('sign_map', 'sign_wrap', 'sign_e'): mat(n, n + '.jpg', rough=.45)
    mat('leaf_bamboo', 'leaf_bamboo.png', rough=.6, cutout=True); mat('pond', color=(.020, .024, .012), rough=.06, emit=1)                            # 池水在網頁端 materials.js 另外寫著色
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)
    St.UVS.update(json.load(open(TEX + 'court_signs.json', encoding='utf8')))

# ============ 工具 ============
def curve(P, k=6):
    """通過各點的封閉平滑曲線（逆時針）"""
    P = ccw([tuple(p) for p in P]); n = len(P); k = (k, max(2, k // 2), 1)[Q()]; o = []
    for i in range(n):
        a, b, c, d = (V(P[(i + j) % n]) for j in (-1, 0, 1, 2))
        for j in range(k): t = j / k; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o
ccw = St.ccw
def arc_(cx, cy, r, a0, a1, n): n = (n, max(4, n // 2), max(3, n // 4))[Q()]; return [V((cx + r * cos(radians(mix(a0, a1, i / n))), cy + r * sin(radians(mix(a0, a1, i / n))))) for i in range(n + 1)]
def sweep(M, m, P, prof, closed=True, caps=True):
    """沿平面折線掃出截面：prof = [(往外側的偏移, z)]，由外側底部往內"""
    n = len(P); k = SCALE[m]; N = []
    for i in range(n): a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); d = (b - a).normalized(); N.append(V((d.y, -d.x)))
    G = [[(*(p + q * o), z) for o, z in prof] for p, q in zip(P, N)]; W = [0]; L = 0
    for a, b in zip(prof, prof[1:]): W.append(W[-1] + math.dist(a, b))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; l = (P[j] - P[i]).length
        for a in range(len(prof) - 1): M.face(m, [G[i][a], G[j][a], G[j][a + 1], G[i][a + 1]], [(L * k, W[a] * k), ((L + l) * k, W[a] * k), ((L + l) * k, W[a + 1] * k), (L * k, W[a + 1] * k)], True)
        L += l
    if not closed and caps: M.face(m, G[0]); M.face(m, G[-1][::-1])
def rim(w, z0, z1, r=.05):
    """池緣、座椅的截面：上緣圓角。寬 w，外側為 0"""
    c = [(-r + r * cos(t), z1 - r + r * sin(t)) for t in ((0, .52, 1.05, 1.571) if Q() == 0 else (0, 1.571))]; return [(0, z0)] + c + [(-w - x, z) for x, z in c[::-1]] + [(-w, z0)]
def disc(M, m, x, y, z, r, n=20, rot=0, up=1): n = max(6, (n, n // 2, n // 3)[Q()]); P = [(x + r * cos(rot + 2 * pi * i / n), y + r * sin(rot + 2 * pi * i / n), z) for i in range(n)]; M.face(m, P[::up])
def flat_(M, m, P, z): M.face(m, [(*p, z) for p in P])
def sign(M, key, x, y, z, w, h, face, back='steel', t=.02): St.sign(M, key, (x, y, z), face, w, h, back, t)
def round_col(M, x, y, z1, wrap=None, a0=0.):
    """洗石子圓柱；wrap 為五洲包圖的編號"""
    M.tube('aggregate_col', [(x, y, -.6), (x, y, z1)], CR_, 32, cap=False, vs=3)
    if wrap is None: return
    n = (56, 28, 14)[Q()]; m, u0, v0, u1, v1 = St.UVS[f'wrap{wrap}']; z0, z = FZ + .03, FZ + 2.23; r = CR_ + .012; p = lambda i, h, r=r: (x + r * cos(a0 + 2 * pi * i / n), y + r * sin(a0 + 2 * pi * i / n), h)
    for i in range(n):
        a, b = mix(u0, u1, i / n), mix(u0, u1, (i + 1) / n); M.face(m, [p(i, z0), p(i + 1, z0), p(i + 1, z), p(i, z)], [(a, v0), (b, v0), (b, v1), (a, v1)], True); Q() < 2 and M.face('white_clean', [p(i, z), p(i + 1, z), p(i + 1, z, CR_), p(i, z, CR_)])
def dial(M, x, y, z, r, h, mi):
    """世界時鐘：白鐵框、鐘面、時針分針，朝南"""
    n = (28, 14, 8)[Q()]; m, u0, v0, u1, v1 = St.UVS['dial']; C = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]; M.face(m, [(x - c * r, y + .032, z + s * r) for c, s in C], [(mix(u0, u1, .5 + c * .47), mix(v0, v1, .5 + s * .47)) for c, s in C])
    for (c, s), (d, t) in zip(C, C[1:] + C[:1]):
        for (r0, y0), (r1, y1) in (((r + .014, 0), (r + .014, .04)), ((r + .014, .04), (r - .002, .04)), ((r - .002, .04), (r - .002, .030))): M.face('chrome', [(x - c * r0, y + y0, z + s * r0), (x - d * r0, y + y0, z + t * r0), (x - d * r1, y + y1, z + t * r1), (x - c * r1, y + y1, z + s * r1)], smooth=True)
    if Q() < 2:
        for a, l, w in ((2 * pi * (h % 12 + mi / 60) / 12, .52, .010), (2 * pi * mi / 60, .80, .007)): e, f = V((-sin(a), 0, cos(a))), V((cos(a), 0, sin(a))); o = V((x, y + .035, z)); M.face('black', [o + f * w - e * .02, o - f * w - e * .02, o - f * w * .5 + e * r * l, o + f * w * .5 + e * r * l][::-1])
def shutter(M, x0, x1, y, z0, z1, m='wall_strip'):
    """朝南的捲門：每 7.5 公分一道彎曲鐵片"""
    n = round((z1 - z0) / .075); q = Q()
    if q == 2: M.face('ac_white', [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]); return
    for i in range(n if q == 0 else n // 2):
        a, b = mix(z0, z1, i / (n if q == 0 else n // 2)), mix(z0, z1, (i + 1) / (n if q == 0 else n // 2)); P = [(y, a), (y + .016, a + (b - a) * .25), (y + .016, a + (b - a) * .75), (y, b)] if q == 0 else [(y, a), (y + .014, (a + b) / 2), (y, b)]
        for (u, s), (v, t) in zip(P, P[1:]): M.face('ac_white', [(x1, u, s), (x0, u, s), (x0, v, t), (x1, v, t)])
    M.box('gym_grey', x0, x1, y, y + .03, z0, z0 + .07)
def water(M, P, z): M.face('pond', [(*p, z) for p in P])
def inside(P, x, y):
    r = False
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): r ^= (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a
    return r
def pads(M, P, n, z, s0, s1, seed, m='lily', notch=True):
    """水面植物：睡蓮圓葉（缺口）或四片一簇的浮葉"""
    rnd = random.Random(seed); X, Y = [p[0] for p in P], [p[1] for p in P]; T = [tuple(p) for p in P]; k = 0
    while k < (n, n, n // 3)[Q()]:
        x, y = rnd.uniform(min(X), max(X)), rnd.uniform(min(Y), max(Y)); s = rnd.uniform(s0, s1); a = rnd.uniform(0, 6.28); h = z + rnd.uniform(.004, .012)
        if not all(inside(T, x + d, y + e) for d, e in ((.4, 0), (-.4, 0), (0, .4), (0, -.4))): continue
        k += 1; N = (11, 7, 5)[Q()]
        if notch: M.face(m, [(x, y, h)] + [(x + s * cos(a + .2 + 5.88 * i / N), y + s * sin(a + .2 + 5.88 * i / N), h + .004 * sin(i * 2.1)) for i in range(N + 1)])
        else:
            for i in range(4): e, f = V((cos(a + i * 1.571), sin(a + i * 1.571))), V((-sin(a + i * 1.571), cos(a + i * 1.571))); M.face(m, [(*(V((x, y)) + e * s * u + f * s * v), h) for u, v in ((.05, 0), (.45, -.32), (.95, -.2), (.95, .2), (.45, .32))])

# ============ 穿堂與門廳 ============
def floor(M):
    """淺灰地磚兩塊寬的東西向長條，之間夾 60 公分洗石子帶；每 3.6 m 錯開一個帶寬（P1070151）"""
    X = (FX, 25.9, 29.5, XW - .40, XW, XL1 - .30); a = 'aggregate_dk'
    for k, (x0, x1) in enumerate(zip(X, X[1:])):
        y = 80.5 + (k == 1) * .6
        while y < YL:
            for m, u, v in (('tile_court', y, y + 1.2), (a, y + 1.2, y + 1.8)):
                for lo, hi, p, r in ((81.95, 98.32 if k < 3 else 0, x0, x1), (98.32 if k < 4 else OY, 100.52, x0, x1), (100.52, YL - .45, max(x0, XL0 + .02), x1)):
                    s, t = max(u, lo), min(v, hi)
                    if t - s > .01 and r > p: M.face(m, [(p, s, FZ), (r, s, FZ), (r, t, FZ), (p, t, FZ)], [((g - FX) / 1.2, (h - u) / 1.2) for g, h in ((p, s), (r, s), (r, t), (p, t))] if m != a else None)
            y += 1.8
    for x0, x1, y0, y1 in ((FX, XW - .4, 81.42, 81.95), (XW - .4, XW, 81.42, 98.32), (XL1 - .30, XL1, OY, YL), (XL0, XL1 - .30, YL - .45, YL)):
        if x1 - x0 > .02: M.face(a, [(x0, y0, FZ), (x1, y0, FZ), (x1, y1, FZ), (x0, y1, FZ)])
    M.face(a, [(XW, 81.42, -.6), (XW, OY, -.6), (XW, OY, FZ), (XW, 81.42, FZ)]); M.face(a, [(XW, OY, -.6), (XL1, OY, -.6), (XL1, OY, FZ), (XW, OY, FZ)][::-1])
def ceiling(M):
    q = Q(); m = 'wall_strip'; Rs = ((FX + .43, XW, 81.4, 90.4), (29.10, XW, 90.4, 98.32), (XF, XL1, 98.32, YL))
    for x0, x1, y0, y1 in Rs: M.face(m, [(x0, y1, CE), (x1, y1, CE), (x1, y0, CE), (x0, y0, CE)])
    M.box('gym_grey', XW - .02, XW + .04, 81.4, 98.3, CE - .05, CE + .02); M.box('wall_ash', FX + .43, 28.90, 90.38, 90.6, CE - .05, F + .05); M.box('gym_grey', XW, XL1, 98.28, 98.34, CE - .05, CE + .02)
    L = [(x, y) for x in (24.6, 27.4, 30.2) for y in (83.6, 87.4)] + [(29.2, 91.0), (30.0, 93.0), (32.3, 92.5), (29.4, 96.4), (32.0, 88.4), (30.0, 101.4), (33.0, 100.6), (30.6, 104.4), (33.0, 104.4)]
    for x, y in L if q < 2 else ():                                                  # 嵌燈：白框與內凹的燈面
        n = (20, 10)[q]; P = lambda r, z: [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)]
        for A, B in ((P(.105, CE - .001), P(.10, CE - .012)), (P(.10, CE - .012), P(.075, CE - .010)), (P(.075, CE - .010), P(.065, CE + .03))): [M.face('white_clean', [A[(i + 1) % n], A[i], B[i], B[(i + 1) % n]], smooth=True) for i in range(n)]
        M.face('porch_lamp', P(.066, CE - .003)[::-1])
    if q: return
    for x, y in ((25.6, 85.4), (29.0, 85.0), (28.6, 89.6), (29.9, 97.2), (31.6, 105.0)): M.tube('white_clean', [(x, y, CE), (x, y, CE - .02), (x, y, CE - .045)], .05, 12, rs=[.055, .052, .028])       # 偵煙器
    for x, y in ((31.9, 84.4), (24.0, 88.6)): M.box('steel_worn', x - .30, x + .30, y - .30, y + .30, CE - .006, CE, 't'); M.box('gym_grey', x - .27, x + .27, y - .27, y + .27, CE - .010, CE - .006, 't')                                                               # 檢修孔
def map_wall(M):
    """北側牆：淺藍大圖、世界地圖、五個時區的時鐘、電視、電箱、捲門凹室；穿堂外接戶外的牆與兩扇捲門（P1070229、235）"""
    q = Q(); y = 81.4; m = 'tile_map'; z1 = 3.09; yb = 81.02
    W = lambda x0, x1, a, b, y1=y, skip='f': M.box(m, x0, x1, yb, y1, a, b, skip)
    W(FX + .422, 31.10, -.6, z1, skip='fl'); W(31.10, 31.34, -.6, z1, y + .16); W(31.34, 32.72, 2.45, z1); W(32.72, 33.40, -.6, z1); W(33.40, 36.0, 2.40, z1); W(36.0, 36.9, -.6, z1); W(36.9, 38.9, 2.40, z1); W(38.9, 39.165, -.6, z1, skip='')
    for x0, x1, z in ((31.34, 32.72, 2.45), (33.40, 36.0, 2.40), (36.9, 38.9, 2.40)): shutter(M, x0, x1, y - .22, FZ if x0 < 33 else -.1, z); M.box('ac_white', x0 + .004, x1 - .004, y - .20, y + (.02 if x0 > 33 else -.1), z - .02, z + (.42 if x0 > 33 else .10))                              # 外側兩扇上方有浅色捲箱
    M.box('gym_grey', 33.0, 39.165, y, y + .10, 3.0, 3.085)
    z = FZ + .10 + 1.015
    for k, x0, x1 in (('map_r', 22.42, 24.13), ('map_c', 24.15, 27.30), ('map_l', 27.32, 29.33)): sign(M, k, (x0 + x1) / 2, y + .024, z, x1 - x0, 2.03, St.SOUTH, 'white_clean')
    zc = FZ + 2.15; sign(M, 'clocks', 25.725, y + .03, zc + .285, 3.15, .57, St.SOUTH, 'black', .028)
    for i, h in enumerate((2, 3, 10, 11, 21)): dial(M, 27.30 - 3.15 * (.17 + i * .165), y + .031, zc + .335, .165, h, 9)
    M.box('black', 27.42, 28.36, y + .03, y + .10, FZ + 2.23, FZ + 2.78); M.box('screen_off' if 'screen_off' in FLAT else 'win_dark', 27.45, 28.33, y + .10, y + .104, FZ + 2.27, FZ + 2.75, 'f'); q < 2 and M.box('steel_dark', 27.7, 28.1, y, y + .03, FZ + 2.35, FZ + 2.65)
    M.box('white_clean', 29.62, 30.12, y, y + .17, FZ + 1.45, FZ + 2.15); M.box('elec_beige', 30.28, 30.98, y, y + .24, FZ + 1.35, FZ + 2.60); sign(M, 'meter', 30.63, y + .262, FZ + 2.18, .58, .46, St.SOUTH, None)
    if q < 2:
        M.box('elec_beige', 30.31, 30.95, y + .24, y + .252, FZ + 1.40, FZ + 1.86); M.tube('chrome', [(30.86, y + .262, FZ + 1.62), (30.86, y + .275, FZ + 1.62)], .022, 10); M.tube('white_clean', [(29.87, y + .10, FZ + 2.15), (29.87, y + .10, CE)], .025, 8); M.tube('elec_beige', [(30.6, y + .12, FZ + 2.60), (30.6, y + .12, CE)], .035, 8)
        M.box('white_clean', 29.70, 29.78, y + .17, y + .176, FZ + 1.62, FZ + 1.70); M.box('white_clean', 29.44, 29.52, y, y + .015, FZ + 1.15, FZ + 1.27); sign(M, 'wc', 31.22, y + .18, FZ + 1.95, .22, .13, St.SOUTH, None)
        M.tube('white_clean', [(33.2, y + .12, -.2), (33.2, y + .12, 2.75), (33.2, y + .06, 2.95), (33.2, y - .1, 3.1)], .055, 12); [M.tube('white_clean', [(33.2, y + .12, h), (33.2, y + .12, h + .07)], .067, 12) for h in (.5, 1.6, 2.6)]
        M.tube('black', [(32.86, y, 2.72), (32.86, y + .16, 2.72), (32.86, y + .30, 2.66)], .038, 12, rs=[.018, .018, .038]); M.box('white_clean', 32.80, 32.92, y, y + .03, 2.66, 2.78)      # 監視器
        M.box('light_iron', 36.36, 36.56, y, y + .12, 2.25, 2.55); M.box('porch_lamp', 36.39, 36.53, y + .12, y + .135, 2.28, 2.52)
def lobby(M):
    """學生事務處門廳：米白後牆與木門、東側鵝黃牆、往東上的樓梯、地上的水桶（P1070820）"""
    q = Q(); c = 'wall_cream'; D = XL1 - 32.3; a, b, t0, t1 = 28.85 + D, 30.75 + D, FZ + 2.15, FZ + 2.72
    for x0, x1, z0, z1 in ((XS_, a, DZ, CE), (b, XL1, DZ, CE), (a, b, t1, CE)): M.face(c, [(x0, YL, z0), (x1, YL, z0), (x1, YL, z1), (x0, YL, z1)])
    for x0, x1, z0, z1 in ((a, a + .07, FZ, t1), (b - .07, b, FZ, t1), (a, b, t1 - .06, t1), (a, b, t0, t0 + .06), ((a + b) / 2 - .025, (a + b) / 2 + .025, t0, t1)): M.box('door_oak', x0, x1, YL - .035, YL + .06, z0, z1, 'b')
    M.face('win_dark', [(a, YL + .03, t0), (b, YL + .03, t0), (b, YL + .03, t1), (a, YL + .03, t1)])
    for s, x0, x1 in ((0, a + .07, (a + b) / 2 - .004), (1, (a + b) / 2 + .004, b - .07)):
        M.box('door_oak', x0, x1, YL - .012, YL + .04, FZ + .01, t0, 'b'); k = x1 - .07 if s == 0 else x0 + .07
        if q < 2: M.tube('chrome', [(k, YL - .012, FZ + 1.0), (k, YL - .06, FZ + 1.0)], .014, 8); M.tube('chrome', [(k, YL - .055, FZ + 1.0), (k, YL - .075, FZ + 1.0), (k, YL - .10, FZ + 1.0)], .03, 14, rs=[.02, .031, .02])
        q == 0 and [M.box('door_oak', x0 + .10, x1 - .10, YL - .020, YL - .012, FZ + u, FZ + v, 'b') for u, v in ((.15, .85), (1.15, 2.0))]
    sign(M, 'luck', 29.30 + D, YL - .024, FZ + 1.55, .24, .36, St.NORTH, None); sign(M, 'affairs', 31.36 + D, YL - .026, FZ + 1.75, 1.05, .35, St.NORTH); sign(M, 'pic_b', 28.35 + D, YL - .030, FZ + 1.55, .46, .60, St.NORTH, 'black', .024); sign(M, 'extin', 27.98 + D, YL - .012, FZ + .42, .30, .52, St.NORTH, 'white_clean', .005) if q < 2 else None
    for x0, x1 in ((XS_ + .05, a), (b, XL1)): M.box('skirt_maroon', x0, x1, YL - .014, YL, FZ, FZ + .12, 'b')
    if q < 2:                                                                       # 標語旗與白鐵架
        yb_ = YL - .55
        for x in (31.33 + D, 31.89 + D): M.tube('chrome', [(x, yb_, FZ + .02), (x, yb_, FZ + 1.95)], .012, 8); M.tube('chrome', [(x, yb_ - .25, FZ + .015), (x, yb_ + .25, FZ + .015)], .014, 8)
        M.tube('chrome', [(31.31 + D, yb_, FZ + 1.93), (31.91 + D, yb_, FZ + 1.93)], .010, 8); M.tube('chrome', [(31.33 + D, yb_, FZ + .16), (31.89 + D, yb_, FZ + .16)], .010, 8)
    sign(M, 'manner', 31.61 + D, YL - .56, FZ + 1.17, .54, 1.45, St.NORTH, 'wall_yellow', .006)
    # 東側鵝黃牆、學務處東牆
    y = 104.95; M.box('wall_yellow', XL0 - .2, XL0, 101.1, y, DZ, 3.3, 'd'); M.box('skirt_maroon', XL0, XL0 + .014, 101.1, y, FZ, FZ + .12, 'l'); M.box('ac_white', XL0, XL0 + .02, 101.2, 101.32, FZ + 1.2, FZ + 1.36, 'l'); sign(M, 'pic_a', XL0 + .026, 101.85, FZ + 1.62, .82, .68, St.WEST, 'black', .024); sign(M, 'pic_c', XL0 + .026, 102.9, FZ + 1.62, .82, .66, St.WEST, 'black', .024)
    # 樓梯：十二階往東，在土黃斜牆後面折返上二樓（lib_entry.py 的 stairwell()；牆後為推估）
    n, r, t = 12, ((F - DZ) / 2 - FZ + DZ) / 12 - .0005, .27; x0 = 29.30; ys, yn = YL - .02, YL - 1.00; zt = FZ + n * r; xe = x0 - n * t; flight(M, (x0, ys, FZ), (-1, 0), .98, n, r, t, 'aggregate_col', None, .20); g = 'rail_grass'
    for yy in (yn + .04, ys - .04): M.tube(g, [(x0 + .12, yy, FZ + .05), (x0 + .12, yy, FZ + .92), (x0 - .1, yy, FZ + 1.0), (xe, yy, zt + .92)], .026, 12); handrail(M, [(x0 + .05, yy, FZ + .10), (xe, yy, zt)], .62, g, .42 if q == 0 else 1.2, False, .016)
    if q < 2:
        for x, k in ((29.05, 'pl_blue'), (28.95, 'pl_blue')): St.bucket(M, x, 104.35 + (x < 29) * .34, .15, .27, k, FZ)
        St.broom(M, 28.90, 104.10, .1)
def ochre(M):
    """補救教學教室的東牆與北牆、西牆（P1070820、814、787）"""
    q = Q(); o = 'tile_amber'; zt = 3.46; g = 'lib_green'; y1 = YL + .2; L = M.edge((XL1, y1), (XL1, OY)); s = lambda y: y1 - y; w0, w1, d0, d1 = s(YL - .25), s(101.05), s(100.82), s(99.78); zb, zw = FZ + 1.0, FZ + 2.86
    punch(M, o, 0, L, -.6, zt, [(w0, w1, zb, zw), (d0, d1, FZ, FZ + 2.72)], .22); M.face('win_dark', [(w0, .10, zb), (w1, .10, zb), (w1, .10, zw), (w0, .10, zw)]); zm = zb + (zw - zb) * .60
    for a, b, c, e in ((w0, w1, zb, zb + .08), (w0, w1, zw - .08, zw), (w0, w1, zm - .06, zm + .06)): M.box(g, a, b, -.03, .10, c, e, 'b')
    for i in range(5): x = mix(w0, w1 - .08, i / 4); M.box(g, x, x + .08, -.025, .10, zb, zw, 'btd')
    if q < 2:
        for i in range(4): a, b = mix(w0, w1 - .08, i / 4) + .08, mix(w0, w1 - .08, (i + 1) / 4); m = (a + b) / 2; M.box('steel_dark', m - .02, m + .02, .05, .10, zb + .08, zm - .06, 'btd'); M.face('curtain', [(a, .09, zm + .06), (b, .09, zm + .06), (b, .09, zw - .08), (a, .09, zw - .08)]) if i % 2 == 0 else None; [M.box('steel_dark', a, b, .055, .10, z, z + .035, 'b') for z in (zb + .08, zm - .095)]
    M.box('door_oak', d0 + .08, d1 - .08, .05, .09, FZ + .01, FZ + 2.12, 'b'); M.face('win_dark', [(d0, .08, FZ + 2.20), (d1, .08, FZ + 2.20), (d1, .08, FZ + 2.72), (d0, .08, FZ + 2.72)])
    for a, b, c, e in ((d0, d0 + .08, FZ, FZ + 2.72), (d1 - .08, d1, FZ, FZ + 2.72), (d0, d1, FZ + 2.12, FZ + 2.20), (d0, d1, FZ + 2.64, FZ + 2.72)): M.box('frame_brown', a, b, -.03, .10, c, e, 'b')
    if q < 2: M.tube('chrome', [(d0 + .17, .05, FZ + 1.0), (d0 + .17, -.02, FZ + 1.0)], .013, 8); M.tube('chrome', [(d0 + .17, -.01, FZ + 1.0), (d0 + .17, -.03, FZ + 1.0), (d0 + .17, -.055, FZ + 1.0)], .03, 14, rs=[.02, .031, .02]); q == 0 and [M.box('red_paper', d0 + .30, d0 + .34, .043, .05, FZ + 1.35 + i * .11, FZ + 1.42 + i * .11, 'b') for i in range(5)]
    M.X = Matrix(); y = (OY + 99.78) / 2 + .02
    for k, z, h in (('door_a', 1.90, .36), ('door_b', 1.55, .30), ('door_c', 1.13, .48)): sign(M, k, XL1 - .025, y, FZ + z, .78, h, St.EAST, 'acrylic', .012)
    if q < 2: M.box('white_clean', XL1 - .04, XL1, 99.02, 99.14, FZ + 2.42, FZ + 2.56, 'r'); M.tube('lens_red', [(XL1 - .04, 99.08, FZ + 2.49), (XL1 - .075, 99.08, FZ + 2.49), (XL1 - .10, 99.08, FZ + 2.49)], .05, 14, rs=[.055, .05, .02]); M.box('white_clean', XL1 - .012, XL1, 99.10, 99.18, FZ + .80, FZ + .93, 'r')
    M.box('skirt_maroon', XL1 - .012, XL1, 100.84, YL - .016, FZ, FZ + .12, 'r')
    L = M.edge((XL1, OY), (OX, OY)); M.face(o, [(0, 0, -.6), (L, 0, -.6), (L, 0, zt), (0, 0, zt)]); L = M.edge((OX, OY), (OX, SW_[3])); M.face(o, [(0, 0, -.6), (L, 0, -.6), (L, 0, zt), (0, 0, zt)]); M.box('aggregate_col', -.02, L, -.03, 0, -.6, .55, 'bd'); M.box('tile_wing', 7.55, 8.25, -.14, 0, -.6, 2.96, 'bd'); q < 2 and pipe(M, 9.6, -.1, 3.4, 0, 'white_clean', .05)
    M.X = Matrix(); sign(M, 'pic_a', OX + .045, 102.4, 1.65, 2.6, 1.35, St.WEST, 'lib_green', .04); sign(M, 'wheel', 39.7, OY - .02, 1.42, .74, .42, St.NORTH)
def wing(M):
    """西南翼架空的通道：直貼磚的方柱與大梁、米黃天花、日光燈（P1070700、787）"""
    q = Q(); m = 'tile_wing'; z0, z1 = 2.95, 3.45; xi, xo = PX - .74, PX - .04
    M.face('wall_cream', [(OX, 109.96, z1 - .012), (xo, 109.96, z1 - .012), (xo, 98.4, z1 - .012), (OX, 98.4, z1 - .012)]); M.box(m, XW + .06, xo, 98.33, 98.93, z0, z1 + .14); M.box(m, xi, xo, 98.93, 109.94, z0 + .001, z1); M.box(m, OX, xi + .03, 109.44, 109.94, z0 + .002, z1); M.box(m, OX, xi + .03, 106.32, 106.86, z0 + .002, z1); M.box(m, OX, xi + .03, 102.4, 102.7, z0 + .20, z1)
    for y in (98.72, 106.6): M.box(m, xi + .01, xo - .01, y - .34, y + .34, -.7, z0 + .05, 't')
    for y in (100.6, 104.5, 108.2) if q < 2 else (): M.box('ac_white', 42.0, 43.3, y - .06, y + .06, z1 - .07, z1 - .012); M.tube('porch_lamp', [(42.05, y, z1 - .095), (43.25, y, z1 - .095)], .018, 8)
def planter(M):
    """土黃花台、無障礙坡道、綠色擋板、木長椅與水龍頭（P1070698、805、819）"""
    q = Q(); x0, x1, y0, y1 = PL; o = 'tile_amber'; g = GZ - CL; t = .24; top = lambda x: mix(1.0, .80, (x - x0) / (x1 - x0)); A, B = rect(x0, x1, y0, y1), rect(x0 + t, x1 - t * 2.2, y0 + t, y1 - t)
    for i in range(4):
        a, b, c, d = A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]; M.face(o, [(*a, g - .5), (*b, g - .5), (*b, top(b[0])), (*a, top(a[0]))]); M.face(o, [(*a, top(a[0])), (*b, top(b[0])), (*c, top(c[0])), (*d, top(d[0]))]); M.face(o, [(*c, .4), (*d, .4), (*d, top(d[0])), (*c, top(c[0]))])
    M.face('soil', [(*p, top(p[0]) - .14) for p in B]); rnd = random.Random(7)
    if q == 0:                                                                      # 盆土上的碎石與長春花
        for _ in range(150): x, y, r = rnd.uniform(B[0][0] + .05, B[1][0] - .05), rnd.uniform(B[0][1] + .05, B[2][1] - .05), rnd.uniform(.015, .035); z = top(x) - .14; a = rnd.uniform(0, 6); P = [(x + r * cos(a + i * 1.571), y + r * sin(a + i * 1.571), z) for i in range(4)]; [M.face('stone_post', [P[i], P[(i + 1) % 4], (x, y, z + r * .9)]) for i in range(4)]
    if q < 2:
        for _ in range(34):
            x, y = rnd.uniform(x0 + .3, x1 - .6), rnd.uniform(y0 - .02, y1 - .1); z = top(x) + rnd.uniform(.12, .42); n = V((rnd.uniform(-.5, .5), rnd.uniform(-1, .1), .7)).normalized(); e = n.orthogonal().normalized(); f = n.cross(e); c = V((x, y, z)); r = rnd.uniform(.020, .028)
            for i in range(5): a = i * 1.2566; u, v = e * cos(a) + f * sin(a), e * -sin(a) + f * cos(a); M.face('periwinkle', [c, c + u * r * .7 - v * r * .45, c + u * r * 1.35 - v * r * .3, c + u * r * 1.35 + v * r * .3, c + u * r * .7 + v * r * .45])
    a = 'aggregate_dk'; z = g + .03; M.face(a, [(x0, y1, FZ), (x1, y1, z), (x1, OY, z), (x0, OY, FZ)]); M.box(a, XW, x0, y1 - .4, OY, g - .4, FZ, 'dbl')
    M.box('panel_green', XW + .04, x0, 96.97, 97.0, -.02, .82); [M.tube('panel_green', [(XW - .02, 96.985, h), (x0, 96.985, h)], .036, 14) for h in (.03, .86)]
    if q < 2: H_ = [(XL1 + .08, OY - .08, mix(FZ, z, (XL1 + .08 - x0) / (x1 - x0)) + .80), (x1 + .1, OY - .08, z + .80)]; M.tube('rail_grass', H_, .024, 12); [M.tube('chrome', [(x, OY, h - .07), (x, OY - .07, h - .07), (x, OY - .08, h - .02)], .012, 8) for x, h in ((34.5, mix(FZ, z, .11) + .8), (35.6, mix(FZ, z, .31) + .8), (37.2, mix(FZ, z, .6) + .8), (39.0, z + .81))]
    b0, b1, zs = 34.15, 35.8, g + .42; n = 5                                          # 懸挑木椅
    for i in range(n): y = y0 - .47 + i * .092; M.box('bench_red', b0, b1, y, y + .082, zs - .045, zs)
    for x in (b0 + .25, (b0 + b1) / 2, b1 - .25): M.box('steel_dark', x - .025, x + .025, y0 - .44, y0, zs - .10, zs - .046); M.box('steel_dark', x - .025, x + .025, y0 - .05, y0, zs - .35, zs - .10)
    if q < 2:
        p = V((x0, y0 + .22, .42)); M.tube('chrome', [p, p + V((-.07, 0, 0)), p + V((-.10, 0, -.01)), p + V((-.105, 0, -.06))], .012, 10); M.tube('chrome', [p + V((-.05, 0, 0)), p + V((-.05, 0, .045))], .008, 8); M.tube('chrome', [p + V((-.05, -.03, .048)), p + V((-.05, .03, .048))], .006, 8)
        H_ = [p + V((-.105, 0, -.06))] + [V((x0 - .30 + .17 * cos(k * .55), y0 + .25 + .17 * sin(k * .55), g + .035 + (.38 if k == 0 else .012 * (k // 11)))) for k in range(0, 34)]; M.tube('yellow', H_, .010, 7)
def curved(M):
    """西北角的弧形洗石子矮牆與末端木椅（P1070151、241、117）"""
    g = GZ - CL; P = arc_(*ARC[:3], ARC[3], ARC[4], 26); sweep(M, 'aggregate_col', P, rim(.40, g - .4, g + 1.10, .025), False); a = radians(ARC[4]); e = V((cos(a), sin(a))); t = V((sin(a), -cos(a))); o = V((ARC[0], ARC[1])) + e * (ARC[2] - .62)
    for i in range(6): c = o + e * (i * .125); P = [c, c + e * .112, c + e * .112 + t * .95, c + t * .95]; M.stack('bench_red', [([tuple(p) for p in ccw([tuple(p) for p in P])], g + .38), ([tuple(p) for p in ccw([tuple(p) for p in P])], g + .43)])
    for k in (.12, .78): c = o + t * k; P = ccw([tuple(p) for p in (c, c + e * .74, c + e * .74 + t * .06, c + t * .06)]); M.stack('steel_dark', [(P, g), (P, g + .379)])
def indoor_pond(M):
    """穿堂東南側的室內水池：洗石子池緣、米色出水格柵、浮葉（P1070324、329）"""
    P = curve(POND_IN, 9); q = Q(); z = FZ + .36; sweep(M, 'aggregate_col', P, rim(.46, DZ - .1, z, .07)); N = len(P); I = []
    for i in range(N): d = (P[(i + 1) % N] - P[i - 1]).normalized(); I.append(P[i] - V((d.y, -d.x)) * .455)
    water(M, I, FZ + .16); pads(M, I, 46, FZ + .16, .03, .055, 3, 'lily', False)
    if q == 2: return
    for x, s in ((29.93, 0), (29.66, 1)):                                              # 兩個圓形格柵貼在池緣內側
        i = min(range(N), key=lambda i: (I[i] - V((x, 94.0 + s * .22))).length); d = (P[(i + 1) % N] - P[i - 1]).normalized(); n = -V((d.y, -d.x, 0)); u = V((d.x, d.y, 0)); c = V((*I[i], FZ + .235)) + n * .012; k = (24, 12)[q]
        for r0, r1 in ((.0, .016), (.028, .042), (.054, .068), (.080, .105)): M.tube('grille_cream', [c + (u * cos(2 * pi * j / k) + V((0, 0, sin(2 * pi * j / k)))) * (r0 + r1) / 2 for j in range(k + 1)], (r1 - r0) / 2, 6, cap=False)
        for j in range(8): a = j * pi / 4; e = u * cos(a) + V((0, 0, sin(a))); M.tube('grille_cream', [c + e * .01, c + e * .10], .005, 6)
def props(M):
    """圓柱上的電視、喇叭，柱旁的愛心捐物桶（P1070303、151）"""
    q = Q(); x, y, *_ = WRAPS[1]; M.box('black', x - CR_ - .17, x - CR_ - .05, y - .47, y + .47, FZ + 2.20, FZ + 2.78); M.box('win_dark', x - CR_ - .174, x - CR_ - .17, y - .43, y + .43, FZ + 2.25, FZ + 2.74, 'r'); M.box('steel_dark', x - CR_ - .06, x - CR_ + .06, y - .15, y + .15, FZ + 2.3, FZ + 2.6)
    n = (32, 16, 8)[q]; c = (31.96, 89.78); r = .27; m, u0, v0, u1, v1 = St.UVS['drum']; p = lambda i, z, r=r: (c[0] + r * cos(2 * pi * i / n), c[1] + r * sin(2 * pi * i / n), z); Z = [(0, r * .97), (.03, r), (.26, r), (.28, r + .010), (.30, r), (.56, r), (.58, r + .010), (.60, r), (.84, r), (.86, r + .012), (.88, r)] if q == 0 else [(0, r), (.88, r)]
    for (a, ra), (b, rb) in zip(Z, Z[1:]):
        for i in range(n): s, t = mix(u0, u1, i / n), mix(u0, u1, (i + 1) / n); M.face(m, [p(i, FZ + a, ra), p(i + 1, FZ + a, ra), p(i + 1, FZ + b, rb), p(i, FZ + b, rb)], [(s, mix(v0, v1, a / .88)), (t, mix(v0, v1, a / .88)), (t, mix(v0, v1, b / .88)), (s, mix(v0, v1, b / .88))], True)
    M.face('white_clean', [p(i, FZ + .87) for i in range(n)])
    for (x, y, *_), s in ((WRAPS[2], (-1, 0)), ((FX + .42, PIL[2]), (1, 0))): M.box('black', *sorted((x + s[0] * CR_, x + s[0] * (CR_ + .16))), y - .11, y + .11, FZ + 2.42, FZ + 2.78)
def hall(M):
    q = Q(); floor(M); ceiling(M); map_wall(M); M.X = Matrix(); lobby(M); ochre(M); indoor_pond(M); props(M)
    for x, y, w, a in WRAPS: round_col(M, x, y, CE + .02, w, a)
    for x, y in BARE: round_col(M, x, y, CE + .02)
    for y, w in zip(PIL, (4, 5, 0)):                                                    # 東側三根：柱身在 lib_school.py，這裡只加包圖
        n = (56, 28, 14)[q]; m, u0, v0, u1, v1 = St.UVS[f'wrap{w}']; r = .434; p = lambda i, h, r=r: (FX + .42 + r * cos(2 * pi * i / n - .6), y + r * sin(2 * pi * i / n - .6), h)
        for i in range(n): a, b = mix(u0, u1, i / n), mix(u0, u1, (i + 1) / n); M.face(m, [p(i, FZ + .03), p(i + 1, FZ + .03), p(i + 1, FZ + 2.15), p(i, FZ + 2.15)], [(a, v0), (b, v0), (b, v1), (a, v1)], True); q < 2 and M.face('white_clean', [p(i, FZ + 2.15), p(i + 1, FZ + 2.15), p(i + 1, FZ + 2.15, .42), p(i, FZ + 2.15, .42)])
    x, y, s = SQ; M.box('aggregate_col', x - s, x + s, y - s, y + s, -.7, CE + .02, 'td')
def outside(M): wing(M); planter(M); curved(M)

# ============ 庭園 ============
def edge_w(y): return lin([(81.5, 41.0), (84, 44.0), (87, 46.4), (90, 47.3), (94, 47.5), (97, 46.6), (98.4, 45.75), (121, 45.75)], y)
def lin(P, x):
    for (a, b), (c, d) in zip(P, P[1:]):
        if x <= c: return mix(b, d, max(0, (x - a) / (c - a)))
    return P[-1][1]
def ground(M):
    """庭園與通道鋪面（在 Ground 網格內，貼地）：灰磚、板岩紋長條磚、洗石子帶、往西的小徑"""
    p, a, s = 'paver_court', 'wash_grey', 'slate_plank'; ys = [81.42 + i * .8 for i in range(22)] + [98.36]
    def quad(m, x0, x1, x2, x3, y0, y1, z, k=None): Q4 = [(x0, y0), (x1, y0), (x2, y1), (x3, y1)]; M.face(m, [(*q, z) for q in Q4], k and [(y * k, x * k) for x, y in Q4])
    for y0, y1 in zip(ys, ys[1:]): quad(p, XW + .01, edge_w(y0), edge_w(y1), XW + .01, y0, y1, .020); quad(a, edge_w(y0), edge_w(y0) + .16, edge_w(y1) + .16, edge_w(y1), y0, y1, .034)
    quad(s, XW + .01, 35.25, 35.25, XW + .01, 88.6, 96.2, .027, 1 / 2.4); quad(a, 35.25, 35.42, 35.42, 35.25, 88.6, 91.7, .030)
    for x0, x1, y0, y1, m, z in ((OX + .03, 44.7, 99.15, 109.4, p, .020), (OX + .03, 45.75, 98.36, 99.15, a, .024), (44.7, 45.75, 99.15, 121.0, a, .024), (OX + .03, 44.7, 109.4, 110.1, a, .024), (OX + .75, 44.7, 110.1, 121.0, p, .020), (47.4, 68.0, 91.35, 93.05, p, .018), (39.4, OX + .03, 97.4, 98.6, p, .024)): quad(m, x0, x1, x1, x0, y0, y1, z)
    for y in (91.35, 93.05): quad(a, 47.62, 68.0, 68.0, 47.62, y - .06, y + .06, .030)
    # 弧形矮牆外側到捲門前：洗石子
    quad(a, XW + .01, 33.75, 33.75, XW + .01, 82.3, 88.55, .026)
def garden(M):
    """魚池、環形座椅、石板水道、竹叢草圃、指標牌、景石（P1070110、117、770）"""
    q = Q(); a = 'wash_grey'; P = curve(POND, 9); N = len(P); sweep(M, a, P, rim(.32, -.3, .17, .03)); I = []
    for i in range(N): d = (P[(i + 1) % N] - P[i - 1]).normalized(); I.append(P[i] - V((d.y, -d.x)) * .315)
    water(M, I, .085); pads(M, I, 54, .085, .07, .15, 11)
    if q == 0:                                                                          # 幾朵睡蓮
        for x, y in ((41.6, 91.2), (42.6, 91.9), (40.4, 92.3)):
            for k in range(3):
                for i in range(8): t = i * pi / 4 + k * .4; r = .085 - k * .022; e, f = V((cos(t), sin(t), 0)), V((-sin(t), cos(t), 0)); c = V((x, y, .10)); up = V((0, 0, .03 + k * .028)); M.face('periwinkle' if k < 2 else 'grille_cream', [c, c + e * r * .6 - f * .018 + up * .5, c + e * r + up, c + e * r * .6 + f * .018 + up * .5])
    cx, cy, r0, r1 = RING; sweep(M, a, arc_(cx, cy, r1, 192, 442, 60), rim(r1 - r0, -.3, .45, .025), False)
    D = [(cx - .30 + 1.5 * cos(2 * pi * i / 40), cy + .75 + 1.5 * sin(2 * pi * i / 40)) for i in range(40)][::(1, 2, 4)[q]]; M.stack(a, [(D, -.2), (D, .055)])
    # 水道：兩道低石緣，中間一條窄水面，跨兩塊石板
    y0, y1 = 91.72, 92.30; xe = 38.95; [M.box(a, 34.6, xe, u, u + .13, -.2, .075, 'd') for u in (y0, y1 - .13)]; M.box(a, 34.47, 34.6, y0, y1, -.2, .075, 'd'); M.face('pond', [(34.6, y0 + .13, .040), (xe, y0 + .13, .040), (xe, y1 - .13, .040), (34.6, y1 - .13, .040)]); [M.box('granite_grey', x, x + .28, y0 - .02, y1 + .02, .072, .12) for x in (35.9, 36.22)]
    # 竹叢草圃：微微隆起
    x, y, r = BED; n = (48, 24, 12)[q]; rs = ((r - .12, .035), (r * .75, .10), (r * .4, .15)); g = lambda k, i: (x + rs[k][0] * cos(2 * pi * i / n), y + rs[k][0] * sin(2 * pi * i / n), rs[k][1])
    sweep(M, a, arc_(x, y, r, 0, 360, 48)[:-1], rim(.14, -.2, .06, .015)); [M.face(('grass', 'soil')[k], [g(k, i), g(k, i + 1), g(k + 1, i + 1), g(k + 1, i)], smooth=True) for k in (0, 1) for i in range(n)]; M.face('soil', [g(2, i) for i in range(n)])
    # 指標牌：黑色燈桿上四片箭頭牌
    x, y = WAY; M.tube('black', [(x, y, 0), (x, y, 2.75)], .038, 14); M.tube('black', [(x, y, 2.75), (x, y, 2.80), (x, y, 2.85)], .05, 14, rs=[.05, .055, .01])
    for i, (z, t) in enumerate(((2.60, .3), (2.42, .3), (2.24, 1.9), (2.06, -1.0))): e = V((cos(t + pi / 2), sin(t + pi / 2))); n_ = V((cos(t), sin(t))) * .045; sign(M, f'way{i}', x + e.x * .42 + n_.x, y + e.y * .42 + n_.y, z, .80, .13, t, 'black', .02)
    rnd = random.Random(23)                                                             # 景石與草地上的踏石
    for x, y, s in ((47.9, 100.6, .55), (48.8, 101.2, .75), (50.4, 97.4, .5), (52.6, 98.6, .8), (51.6, 84.4, .7), (45.2, 82.0, .45), (55.5, 89.2, .6)): rock(M, x, y, s, rnd)
    for i in range(7): x, y = 48.4 + i * .62, 97.7 + .25 * sin(i * .8); M.box('stone_pale', x, x + .46, y - .32, y + .32, -.1, .035, 'd')
def rock(M, x, y, s, rnd):
    n, k = ((18, 9), (10, 5), (6, 3))[Q()]; f = [rnd.uniform(0, 6) for _ in range(6)]; sx, sy, sz = s * rnd.uniform(.8, 1.2), s * rnd.uniform(.6, .9), s * rnd.uniform(.5, .75)
    def p(i, j):
        u, v = 2 * pi * i / n, pi * j / k - pi / 2; d = V((cos(v) * cos(u), cos(v) * sin(u), sin(v))); r = 1 + .16 * sin(d.x * 3 + f[0]) + .13 * sin(d.y * 4 + f[1]) + .10 * sin(d.z * 5 + f[2]) + .06 * sin(d.x * 9 + d.y * 7 + f[3]); g = Tn.H(x, y) - GZ
        return V((x + d.x * sx * r, y + d.y * sy * r, g + sz * .35 + d.z * sz * r))
    for i in range(n):
        for j in range(k): c = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; c = c[1:] if j == 0 else c[:3] if j == k - 1 else c; M.face('stone_pale', c, smooth=True)
def bollard(M):
    """庭園矮燈：深色圓筒、上段橫條燈罩，混凝土座（P1070770）"""
    B = [(rect(-.21, .21, -.21, .21, .02), -.15), (rect(-.21, .21, -.21, .21, .02), .04), (rect(-.15, .15, -.15, .15, .02), .17)]; M.stack('concrete', B); q = Q(); M.tube('light_iron', [(0, 0, .16), (0, 0, .20), (0, 0, .201), (0, 0, .80)], .115, 20, rs=[.135, .135, .115, .115], vs=1)
    for i in range((7, 4, 0)[q]): z = .815 + i * (.022 if q == 0 else .04); M.tube('light_iron', [(0, 0, z), (0, 0, z + .011)], .117, 20, rs=[.117, .108])
    M.tube('porch_lamp', [(0, 0, .80), (0, 0, .965)], .085, 14); M.tube('light_iron', [(0, 0, .965), (0, 0, .985), (0, 0, 1.0), (0, 0, 1.01)], .12, 20, rs=[.122, .122, .112, .05])
    if q == 0: [M.tube('steel', [(.17 * cos(a), .17 * sin(a), .13), (.17 * cos(a), .17 * sin(a), .19)], .010, 6) for a in (.785, 2.356, 3.927, 5.498)]

# ============ 竹叢、垂柳狀的樹 ============
def bamboo():
    """黃綠色竹稈叢生，外圍竹稈往外彎垂，下垂的細長葉（P1070110）"""
    T = Tree('leaf_bamboo', 'bamboo_culm'); C = V((0, 0, 2.2))
    for i in range(30):
        a = R(0, 6.28); r = .42 * math.sqrt(R(0, 1)); e = V((cos(a), sin(a), 0)); h = R(3.3, 4.7) * (1 - .15 * r); o = R(.35, 1.45) * (.5 + r); n = 23; b = e * r; pts = [b + e * o * (t ** 1.9) + V((0, 0, -.12 + h * (t - .10 * t ** 4))) for t in (j / n for j in range(n + 1))]; w = R(.022, .036)
        T.limb(pts, w, w * .3, 10, [w * (1 - .7 * j / n) * (1.13 if j % 2 else 1) for j in range(n + 1)], .85)
        for k in range(14):
            t = mix(.20 if k < 1 else .42, 1, (k + R(0, 1)) / 14); p = at_t(pts, t); u = a + R(-1.5, 1.5); d = V((cos(u), sin(u), R(-.1, .55))); l = R(.25, .75); m = p + d * l * .55 + V((0, 0, .05)); f = p + d * l + V((0, 0, -.18 * l)); T.limb([p, m, f], .006, .003, 4)
            for v in range(6): q = at_t([p, m, f], R(.3, 1)); g = u + R(-1.1, 1.1); T.card(q, (cos(g), sin(g), R(-1.0, .05)), R(.36, .56), C, mix(.52, 1.05, min(1, q.z / 4)) * mix(.75, 1.05, min(1, (q - V((0, 0, q.z))).length / 1.4)) * R(.85, 1.1), roll=.7, droop=.6)
    return T
def willow():
    """枝條下垂的觀賞樹（P1070303、241 右側）"""
    T = Tree('leaf_bamboo'); C = V((0, 0, 3)); tr = [V((0, 0, -.3)), V((.02, 0, .1)), V((.10, .04, .8)), V((.06, .14, 1.6)), V((.16, .10, 2.4)), V((.12, .16, 3.4)), V((.2, .1, 4.5))]; T.limb(tr, .13, .04, 14, flare(7, .13, .04), .75)
    for i in range(17):
        t = mix(.34, 1, i / 16); p = at_t(tr, t); a = i * 2.4 + R(-.3, .3); d = V((cos(a), sin(a), 0)); L = mix(1.9, .9, t) * R(.85, 1.15); pts = [p + d * L * s + V((0, 0, 1.15 * s - .62 * s * s)) for s in (0, .2, .4, .6, .8, 1)]; T.limb(pts, .040, .010, 7)
        for k in range(15):
            s = mix(.22, 1, (k + R(0, 1)) / 15); q = at_t(pts, s); g = a + R(-1.3, 1.3); e = V((cos(g), sin(g), 0)); l = R(.8, 1.9) * min(1, q.z / 3.0); S_ = [q, q + e * .20 + V((0, 0, .05)), q + e * .34 + V((0, 0, -.35 * l)), q + e * .38 + V((0, 0, -l))]; T.limb(S_, .008, .003, 4)
            for j in range(10): u = (j + R(.2, 1)) / 10; c = at_t(S_, u); h = R(0, 6.28); T.card(c, (cos(h) * .5, sin(h) * .5, -1), R(.30, .46), C, mix(.55, 1.05, s) * R(.85, 1.1), roll=1.2, droop=.1)
    return T

# ============ 組裝 ============
def build():
    lods('Campus_CourtHall', hall, 'Scene', .006, lift=CL); lods('Campus_CourtWing', outside, 'Scene', .006, lift=CL); lods('Campus_CourtGarden', garden, 'Scene', .006, lift=GZ); proto('CourtLight', bollard, .003)
    for n, f in (('Bamboo', bamboo), ('Willow', willow)): random.seed(zlib.crc32(n.encode())); T = f(); proto(n, lambda M: T.emit(M))
def low(x0, x1, y0, y1):
    """穿堂內的障礙物只在一樓作用，樓上的走廊不受影響"""
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    St.SOLIDS.append([round(v, 2) for v in (x0, x1, y0, y1, 5.0, CL + 1.9)]) if 22 < x0 and x1 < 33.6 and y1 < 107 else St.solid(x0, x1, y0, y1)
def slices(P, step=.5, grow=0.):
    """把封閉曲線切成一條條的阻擋方塊"""
    S.Q = 0; C = [tuple(p) for p in curve(P, 6)]; x = min(p[0] for p in C); e = max(p[0] for p in C)
    while x < e - .05:
        m = min(e, x + step); ys = [b + (d - b) * ((m + x) / 2 - a) / (c - a) for (a, b), (c, d) in zip(C, C[1:] + C[:1]) if (a > (m + x) / 2) != (c > (m + x) / 2)]
        if len(ys) > 1: low(x, m, min(ys) - grow, max(ys) + grow)
        x = m
def walls(floors):
    s = low; f = lambda *a: floors.append([round(v, 3) for v in a]); z = CL + FZ; g = GZ + .03
    f(FX, XW, 81.42, 98.32, z, z, 0); f(FX, XL1, 98.32, 101.1, z, z, 0); f(XL0, XL1, 101.1, YL, z, z, 0); f(XW, PL[0], PL[3] - .4, OY, z, z, 0); f(PL[0], PL[1], PL[3], OY, z, g, 0)
    for x, y, *_ in WRAPS + BARE: s(x - .43, x + .43, y - .43, y + .43)
    x, y, h = SQ; s(x - h, x + h, y - h, y + h)
    for r in ((XL1, OX, OY, SW_[3]), PL, (XW, PL[0], 96.95, 97.02), (34.15, 35.8, 95.73, 96.2), (31.69, 32.23, 89.51, 90.05), (44.66, 45.36, 98.38, 99.06), (44.66, 45.36, 106.26, 106.94)): s(*r)
    for z0, z1, *q in ((5.0, CL + 1.9, XL0 - .2, XL0, 101.1, 104.95), (5.0, CL + 1.2, XS_, XL1, YL, SW_[3]), (5.0, CL + 1.9, 33.1, 33.8, YL - .8, YL - .3)): St.SOLIDS.append([round(v, 2) for v in (*q, z0, z1)])
    slices(POND_IN); slices(POND); cx, cy, r0, r1 = RING
    for a in range(195, 442, 14): x, y = cx + (r0 + r1) / 2 * cos(radians(a)), cy + (r0 + r1) / 2 * sin(radians(a)); s(x - .22, x + .22, y - .22, y + .22)
    for i in range(12): a = radians(mix(ARC[3], ARC[4], (i + .5) / 12)); x, y = ARC[0] + (ARC[2] - .2) * cos(a), ARC[1] + (ARC[2] - .2) * sin(a); s(x - .22, x + .22, y - .23, y + .23)
    a = radians(ARC[4]); x, y = ARC[0] + 7.3 * cos(a) + .18, ARC[1] + 7.3 * sin(a) + .45; s(x - .38, x + .38, y - .48, y + .48)
    s(BAM[0] - .6, BAM[0] + .6, BAM[1] - .6, BAM[1] + .6); s(WAY[0] - .08, WAY[0] + .08, WAY[1] - .08, WAY[1] + .08); [s(x - .2, x + .2, y - .2, y + .2) for x, y in LAMPS]
def paved(x, y, e=0): return (XW < x + e and x - e < edge_w(y) and 81 < y < 121.5) or (47 < x < 68.5 and 91.2 - e < y < 93.2 + e)
def clear(n, x, y):
    """庭園範圍的樹改由 place() 擺放；鋪面上不長草"""
    if OWN[0] or not (22 < x < 80 and 76 < y < 121.5): return False
    return n.startswith(('Rain', 'Terminalia')) or paved(x, y, .3) and n.startswith(('Grass', 'Shrub', 'Litter', 'Reed', 'Mango', 'RedTree'))
def place(tree):
    OWN[0] = True; rnd = random.Random(77); U = rnd.uniform; L = CL
    for x, y in LAMPS: put('CourtLight', x, y, 0, U(0, 6))
    put('Bamboo', *BAM, .12, 1.0); put('GardenLamp', 50.6, 90.6, 0, 0); St.solid(50.45, 50.75, 90.45, 90.75)
    for x, y, s in ((45.6, 82.6, 1.0), (49.4, 86.0, .85)): put('Willow', x, y, 0, U(0, 6), s)
    for i in range(6): x = 47.6 + i * 2.1; put(f'Juniper_{i % 2}', x, 80.9 + U(-.3, .3), 0, U(0, 6), U(1.0, 1.25)); put('TreeBrace', x, 80.9, 0, U(0, 6), .8) if i % 2 == 0 else None
    T = ((50.8, 95.6, .46), (55.0, 96.6, .52), (56.2, 88.2, .56), (53.0, 83.8, .44), (61.0, 97.0, .60), (62.5, 87.2, .58), (50.6, 104.0, .50), (49.6, 110.5, .55), (55.4, 101.6, .54), (58.6, 107.4, .62), (65.0, 102.2, .60), (67.6, 96.4, .56), (70.4, 86.4, .66), (73.0, 98.0, .66), (68.4, 108.6, .64), (60, 115, .66), (70, 118, .7), (51.4, 116.6, .56), (76, 105, .72), (76, 90, .7), (66, 80.4, .56), (74.6, 81.6, .66))
    for i, (x, y, s) in enumerate(T): put(('Rain_0', 'Mango_0', 'Rain_1', 'Mango_1')[i % 4], x, y, 0, U(0, 6), s * (1.75 if i % 2 else 1.0)); put('TreeBrace', x, y, 0, U(0, 6)) if i < 5 and i % 2 == 0 else None
    for x, y, s in ((47.4, 98.4, .72), (48.9, 102.4, .9), (50.2, 88.0, .8), (52.8, 95.4, .75), (47.0, 103.6, .7), (47.2, 107.8, .85), (54.0, 86.6, .8), (49.4, 97.0, .6), (57.6, 95.0, .9), (43.6, 81.2, .6), (41.2, 80.6, .7)): put(f'Shrub_{rnd.randrange(3)}', x, y, 0, U(0, 6), (s, s, s * U(.95, 1.25)))
    for i in range(13): x = mix(PL[0] + .40, PL[1] - 1.0, i / 12); s = U(.27, .36); put(f'Shrub_{i % 3}', x, 96.8 + (.16 if i % 2 else -.16) + U(-.05, .05), .80, U(0, 6), s, L)          # 花台灌木
    for x, y, s in ((43.2, 91.3, .30), (43.3, 92.1, .26), (40.3, 94.1, .24)): put(f'Reed_{rnd.randrange(3)}', x, y, .02, U(0, 6), (s, s, s * .95), GZ)       # 池邊水草
    for i in range(90): x, y = U(47, 66), U(79, 119); (paved(x, y, .3) or put(f'Grass_{i % 2}', x, y, 0, U(0, 6), U(.8, 1.3)))
    for i in range(26): a, r = U(0, 6.28), U(.7, 2.7); x, y = BED[0] + r * cos(a), BED[1] + r * sin(a); put(f'Litter_{i % 3}', x, y, .10, U(0, 6), U(.8, 1.2)) if i % 3 else put(f'Grass_{i % 2}', x, y, .05, U(0, 6), U(.6, .9))
    OWN[0] = False

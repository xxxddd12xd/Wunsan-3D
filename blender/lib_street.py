"""街道與周邊建築：公車亭、榜單圍牆、計程車招呼站、機車、護欄、長庚停車場，以及到不了的指標建築（長庚、正修）。
座標同 2_build_scene.py。能走到的東西做 L0/L1/L2；到不了的只做一級外觀，物件名不帶 __L，直接放進 base.glb"""
from lib_mesh import *; from lib_vehicles import tyre, lathe, disc, pod
UVS = json.load(open(TEX + 'signs.json', encoding='utf8')); SOLIDS = []; Q = lambda: S.Q; _hei = None
FLATS = (('slab_dark', (.085, .090, .097), .42, .1), ('alu', (.40, .41, .43), .38, .55), ('white_clean', (.74, .74, .72), .6, 0), ('garage_tile', (.64, .51, .38), .7, 0), ('garage_col', (.70, .20, .03), .6, 0), ('fin_warm', (.43, .345, .27), .55, .2),
         ('rail_teal', (.27, .43, .42), .5, .2), ('ward_beige', (.66, .55, .42), .75, 0), ('ward_brown', (.40, .27, .18), .7, 0), ('ward_grey', (.36, .35, .33), .8, 0), ('glass_blue', (.07, .17, .27), .10, 0), ('csu_grey', (.150, .130, .135), .6, 0), ('csu_light', (.33, .35, .39), .55, 0),
         ('letter_plum', (.42, .25, .36), .5, 0), ('pl_red', (.58, .045, .022), .42, 0), ('pl_blue', (.035, .10, .32), .38, 0), ('pl_silver', (.33, .35, .38), .32, .4), ('wood', (.20, .125, .075), .85, 0), ('straw', (.40, .28, .13), .95, 0), ('water', (.02, .035, .035), .1, 0),
         ('rubber', (.020, .020, .021), .86, 0), ('vinyl', (.022, .021, .021), .55, 0), ('plastic_dk', (.026, .026, .028), .58, 0), ('chrome', (.60, .61, .62), .16, 1), ('sc_black', (.010, .010, .012), .20, 0), ('sc_navy', (.014, .022, .070), .20, .1), ('sc_grey', (.16, .175, .21), .26, .35),
         ('sc_white', (.66, .66, .65), .22, 0), ('sc_red', (.30, .018, .020), .22, 0), ('lens_clear', (.52, .54, .55), .10, .45), ('lens_amber', (.62, .20, .015), .14, 0), ('lens_red', (.42, .012, .012), .14, 0), ('post_green', (.014, .155, .036), .42, 0), ('cab_green', (.052, .098, .046), .52, 0), ('board', (.50, .53, .43), .42, 0), ('taxi_green', (.024, .080, .036), .5, 0))
def materials():
    """在 make_flat() 之前呼叫"""
    for n in ('sign_a', 'sign_b'): mat(n, n + '.jpg', rough=.5)
    mat('aggregate', 'aggregate.jpg', rough=.85, scale=.8)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 小工具 ============
def sign(M, key, p, face, w, h, back='steel', t=.015):
    """看板：p 中心、face 朝向 (弧度，看板法線)、w x h 公尺；back 為背板材質"""
    n = V((cos(face), sin(face), 0)); r = V((-n.y, n.x, 0)) * w / 2; u = V((0, 0, h / 2)); p = V(p); m, u0, v0, u1, v1 = UVS[key]
    M.face(m, [p - r - u, p + r - u, p + r + u, p - r + u], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if back:
        c = [p + a * r + b * u - n * t for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; d = [q + n * (t - .002) for q in c]; M.face(back, c[::-1])
        for i in range(4): j = (i + 1) % 4; M.face(back, [c[i], c[j], d[j], d[i]])
SOUTH, NORTH, WEST, EAST = pi / 2, -pi / 2, 0, pi                                # 看板朝向 (+Y 南, +X 西)
def text(M, m, body, size, T, ext=.0, res=2):
    """黑體立體字。T：字面座標 (x 右, y 上, z 朝外) -> 世界"""
    global _hei; _hei = _hei or bpy.data.fonts.load('C:/Windows/Fonts/msjhbd.ttc'); cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = _hei; cu.size = size; cu.extrude = ext; cu.resolution_u = res; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; M._bake(m, cu, T)
def loft(M, m, secs, n=12, p=.72, axis=None):
    """沿 XZ 平面的路徑放樣左右對稱的超橢圓截面。secs = [(x, z, 半寬, 半高)]；axis 固定截面法線，否則取路徑切線"""
    n = max(4, (n, n * 2 // 3, 5)[Q()]); P = [V((x, 0, z)) for x, z, *_ in secs]; se = lambda v: math.copysign(abs(v) ** p, v); rings = []
    for i, (x, z, w, h) in enumerate(secs):
        t = V(axis).normalized() if axis else (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = V((-t.z, 0, t.x)); rings.append([P[i] + V((0, w * se(cos(a)), 0)) + u * (h * se(sin(a))) for a in (2 * pi * k / n for k in range(n))])
    for A, B in zip(rings, rings[1:]):
        for k in range(n): j = (k + 1) % n; M.face(m, [A[k], A[j], B[j], B[k]], smooth=True)
    M.face(m, rings[-1]); M.face(m, rings[0][::-1])
def at(x, y, z=0, r=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z')
def ccw(P): return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
def slab(M, m, P, x0, x1, bev=.012):
    """把 YZ 平面的輪廓 P 沿 X 擠出，兩側倒角"""
    P = ccw(P); cy, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); I = [(y + (cy - y) * bev / max(.02, math.hypot(cy - y, cz - z)), z + (cz - z) * bev / max(.02, math.hypot(cy - y, cz - z))) for y, z in P]; S_ = [(x0, I), (x0 + bev, P), (x1 - bev, P), (x1, I)]
    for (a, A), (b, B) in zip(S_, S_[1:]):
        for i in range(len(P)): j = (i + 1) % len(P); M.face(m, [(a, *A[i]), (a, *A[j]), (b, *B[j]), (b, *B[i])], smooth=True)
    M.face(m, [(x1, *p) for p in I]); M.face(m, [(x0, *p) for p in reversed(I)])
def flower(M, x, z, y, r=.24):
    """圍牆上的梅花磚：九片斜方磚，朝 -Y。y 是牆面位置，斜牆可傳入 z 的函式"""
    f = y if callable(y) else lambda _: y
    if Q() == 2: M.face('orange', [(a, f(b) - .006, b) for a, b in ((x - r, z), (x, z - r), (x + r, z), (x, z + r))]); return
    k = r * .36
    for i in range(-1, 2):
        for j in range(-1, 2): a, b = x + (i + j) * k, z + (i - j) * k; e = k * .86; M.face('garage_col' if (i + j) % 2 else 'orange', [(u, f(v) - .006, v) for u, v in ((a - e, b), (a, b - e), (a + e, b), (a, b + e))])
def solid(x0, x1, y0, y1): SOLIDS.append([round(v, 2) for v in (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1))])

# ============ 機車 ============
def cat(P, k=4):
    """通過各節點的平滑內插 (Catmull-Rom)；近景細分 k 段"""
    k = (k, max(1, k // 2), 1)[Q()]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): t = j / k; o.append(tuple(.5 * (2 * y + (z - x) * t + (2 * x - 5 * y + 4 * z - w) * t * t + (3 * y - x - 3 * z + w) * t ** 3) for x, y, z, w in zip(a, b, c, d)))
    return o + [tuple(P[-1])]
def surf(M, m, G, flip=False):
    """點陣 G[i][j] -> 平滑曲面"""
    for A, B in zip(G, G[1:]):
        for a, b, c, d in zip(A, A[1:], B[1:], B): M.face(m, [a, d, c, b] if flip else [a, b, c, d], smooth=True)
def scooter(body, helmet=None, basket=False, topbox=False, trim='plastic_dk'):
    """125cc 運動款速克達，車頭朝 +X，全長約 1.86 m。
    依「正門(公車站牌)」四台機車：前罩往前下方收成尖嘴蓋過前輪、兩側斜長燈條、把手蓋 V 形頭燈、階梯雙人座墊、上揚車尾"""
    WX, WR = .64, .25
    def fn(M):
        q = Q(); X0 = M.X
        # 輪子：胎紋輪胎、五爪鋁圈、打孔碟盤、卡鉗
        for x in (WX, -WX):
            c = (x, 0, WR); n = (44, 16, 8)[q]
            if q == 2: M.tube('rubber', [(x, -.05, WR), (x, .05, WR)], WR, 16); continue
            tyre(M, WR, .105, .158, n, 'rubber', 40, c); lathe(M, 'steel_dark', [(.172, .042), (.166, .047), (.156, .036), (.146, .030), (.146, -.030), (.156, -.036), (.166, -.047), (.172, -.042)], n, c)
            lathe(M, 'steel_dark', [(.0, -.05), (.040, -.05), (.040, .05), (.0, .05)], (18, 8)[q], c)
            for k in range(5):
                a = 2 * pi * k / 5 + .3; P = lambda r, t, y: (x + r * cos(a) - t * sin(a), y, WR + r * sin(a) + t * cos(a)); R_ = [(.035, .024, .030), (.09, .017, .022), (.150, .026, .026)] if q == 0 else [(.035, .022, .028), (.150, .024, .026)]
                S_ = [[P(r, -w, -h), P(r, -w, h), P(r, 0, h * 1.25), P(r, w, h), P(r, w, -h), P(r, 0, -h * 1.25)] for r, w, h in R_]
                for A, B in zip(S_, S_[1:]):
                    for u in range(6): v = (u + 1) % 6; M.face('steel_dark', [A[u], A[v], B[v], B[u]], smooth=True)
            if x > 0:
                lathe(M, 'steel', [(.055, .050), (.105, .050), (.105, .054), (.055, .054)], (40, 14)[q], c)
                if q == 0:
                    for k in range(30): a = 2 * pi * k / 30; r = .068 + .013 * (k % 3); M.tube('black', [(x + r * cos(a), .053, WR + r * sin(a)), (x + r * cos(a), .0552, WR + r * sin(a))], .0036, 6, raw=True)
                    lathe(M, 'steel_dark', [(.070, .040), (.122, .040), (.122, .072), (.070, .072)], 7, c, a0=radians(140), a1=radians(205))
        # 前叉、內側前土除
        for y in (-.082, .082): M.tube('steel', [(.505, y, .60), (.575, y, .42)], .016, 8); M.tube('steel_dark', [(.560, y, .455), (WX, y, WR - .01)], .023, 9); M.tube('steel', [(WX, y * .75, WR), (WX, y * 1.32, WR)], .013, 6)
        k = (12, 6, 3)[q]; E = lambda t, y, r=.272: (WX + r * cos(t) - .006 * abs(y) / .06, y, WR + r * sin(t)); G = [[E(radians(62 + 92 * u / k), y, .276 - .012 * (y / .062) ** 2) for y in (-.062, -.04, 0, .04, .062)] for u in range(k + 1)]; surf(M, 'plastic_dk', G, True); surf(M, 'plastic_dk', G)
        # 前罩：尖嘴盾形，中央起稜
        B = cat([(.405, .955, .115, .055), (.455, .890, .182, .085), (.530, .790, .212, .110), (.625, .670, .190, .115), (.735, .555, .140, .095), (.830, .465, .078, .060), (.895, .405, .020, .015)], 4); nv = (14, 6, 4)[q]
        def cowl(x, z, w, d, v, o=0): e = abs(v); return (x - d * e ** 1.7 + o * .85, w * v, z - .035 * (1 - e) ** 3 * 0 - .10 * d * e ** 2 + o * .5)
        G = [[cowl(*b, -1 + 2 * j / nv) for j in range(nv + 1)] for b in B]; surf(M, body, G, True); H = [[(x - .030, y * .94, z - .028) for x, y, z in r] for r in G]; surf(M, 'plastic_dk', H)
        for e in (0, -1): surf(M, body, [[g[e] for g in G], [h[e] for h in H]], e == 0)
        M.tube(body, [(x - .008, y, z - .008) for x, y, z in G[-1]], .008, 5)
        A = cat([(.33, .95, .125, .05), (.375, .80, .185, .05), (.405, .60, .185, .055), (.42, .44, .150, .06), (.40, .335, .125, .055)], 3); loft(M, 'plastic_dk', A, 14)                                # 腿部擋板內側
        if q == 0:
            M.box('plastic_dk', .285, .345, -.105, .105, .62, .80); M.tube('steel', [(.30, 0, .845), (.27, 0, .845), (.262, 0, .82), (.275, 0, .80)], .006, 7); lathe(M, 'steel', [(.0, .108), (.016, .108), (.016, .100)], 14, (.335, .0, .885)); M.box('black', .280, .286, -.085, .085, .665, .672)
            for s_ in (-1, 1):                                                                        # 斜長燈條、方向燈、中央 V 飾條
                L_ = [cowl(*b, s_ * .80, .006) for b in B[5:20]]; U_ = [cowl(*b, s_ * (.80 - .30 * sin(pi * i / 14) ** .8), .010) for i, b in enumerate(B[5:20])]; surf(M, 'lens_clear', [L_, U_], s_ > 0); M.tube('chrome', L_, .0045, 5); M.tube('plastic_dk', U_, .004, 5)
                L2 = [cowl(*b, s_ * .80, .009) for b in B[5:11]]; U2 = [cowl(*b, s_ * (.80 - .15 * sin(pi * i / 5)), .012) for i, b in enumerate(B[5:11])]; surf(M, 'lens_amber', [L2, U2], s_ > 0)
                M.tube('chrome' if body != 'sc_white' else 'plastic_dk', [cowl(*b, s_ * (.34 - .30 * i / 6), .006) for i, b in enumerate(B[5:12])], .005, 6)
                for u, v in ((.36, .15), (.40, .13)): M.tube('steel_dark', [(u, s_ * v, .52), (u - .035, s_ * v, .52)], .008, 6)
            lathe(M, 'chrome', [(.0, .0)] * 0 or [(.020, -.004), (.020, .004), (.0, .006)], 16, cowl(*B[4], 0, .008))
        # 把手蓋與 V 形頭燈
        T = cat([(.285, 1.000, .085, .032), (.36, 1.028, .160, .050), (.455, 1.030, .172, .062), (.545, .995, .130, .058), (.600, .955, .060, .036)], 4); loft(M, body, T, 18, .62); loft(M, 'plastic_dk', cat([(.30, .965, .10, .03), (.42, .955, .14, .035), (.53, .935, .09, .03)], 3), 12)
        if q == 2: M.tube('black', [(.38, -.36, 1.02), (.38, .36, 1.02)], .02, 6)
        else:
            def lamp(u, v, o=0): w = mix(.145, .018, v ** 1.15); y = w * u; return (.515 + .092 * v ** .9 - .75 * y * y / .145 + o, y, 1.052 - .122 * v - .10 * abs(u) ** 2 * (1 - v) * -.35)
            k = (12, 6)[q]; G = [[lamp(-1 + 2 * j / k, i / k * 1.0, .020) for j in range(k + 1)] for i in range(k + 1)]; surf(M, 'lens_clear', G, True); rim = [r[0] for r in G] + G[-1] + [r[-1] for r in G[::-1]] + G[0][::-1]; M.tube('plastic_dk', rim, .006, 5, cap=False)
            if q == 0:
                for y in (-.052, .052): M.tube('chrome', [lamp(y / .1 + .22 * cos(t), .34 + .20 * sin(t), .023) for t in (2 * pi * i / 20 for i in range(21))], .0035, 5, cap=False)
                M.tube('chrome', [lamp(0, i / 8, .023) for i in range(9)], .003, 5)
                M.stack('plastic_dk', [([(x, y) for x, y in rect(.295, .405, -.115, .115, .035)], 1.045), (rect(.300, .400, -.108, .108, .035), 1.082)]); M.face('water', [(x, y, 1.0860) for x, y in rect(.308, .392, -.098, .098, .03)])                       # 儀表
                for y in (-.055, .045): M.tube('white_clean', [(.35 + .030 * cos(t), y + .034 * sin(t), 1.0885) for t in (radians(-50 + 280 * i / 14) for i in range(15))], .0018, 4)
            M.tube('steel_dark', [(.31, -.375, .985), (.36, -.25, 1.015), (.40, -.10, 1.02), (.40, .10, 1.02), (.36, .25, 1.015), (.31, .375, .985)], .011, 7)
            for s_ in (-1, 1):
                M.tube('rubber', [(.312, s_ * .372, .985), (.352, s_ * .250, 1.013)], .017, 9)
                if q == 0:
                    for u in range(9): a = V((.312, s_ * .372, .985)).lerp(V((.352, s_ * .250, 1.013)), (u + .5) / 9); M.tube('rubber', [a - V((0, .003, 0)), a + V((0, .003, 0))], .0195, 9)
                    M.tube('steel', [(.308, s_ * .386, .982), (.312, s_ * .374, .985)], .015, 9); M.box('plastic_dk', .335, .385, *sorted((s_ * .20, s_ * .245)), .995, 1.036); M.tube('steel', [(.385, s_ * .225, 1.02), (.415, s_ * .27, 1.012), (.385, s_ * .365, .99)], .006, 6)
                    M.box('red' if s_ < 0 else 'yellow', .328, .336, *sorted((s_ * .214, s_ * .226)), 1.012, 1.022)
                M.tube('black', cat([(.375, s_ * .205, 1.03), (.385, s_ * .245, 1.10), (.375, s_ * .285, 1.19), (.372, s_ * .30, 1.225)], 3), .0065, 6)                                            # 後照鏡
                M.X = X0 @ Matrix.Translation((.375, s_ * .325, 1.262)) @ Matrix.Rotation(s_ * .16, 4, 'Z'); loft(M, 'plastic_dk', cat([(.026, 0, .018, .010), (.018, 0, .052, .030), (.004, 0, .074, .044), (-.010, 0, .076, .046)], 2), 14, .85, axis=(1, 0, 0)); M.face('chrome', [(-.0115, .070 * abs(cos(t)) ** .85 * math.copysign(1, cos(t)), .040 * abs(sin(t)) ** .85 * math.copysign(1, sin(t))) for t in (2 * pi * i / 24 for i in range(24))][::-1]); M.X = X0
            if q == 0:
                for y, z in ((-.10, .985), (.08, .975)): M.tube('black', cat([(.40, y, z), (.47, y * 1.1, .90), (.44, y * .7, .74), (.42, y * .5, .60)], 4), .0055, 6)
        # 腳踏板與橡膠墊
        loft(M, 'plastic_dk', cat([(-.20, .285, .150, .045), (.05, .272, .168, .045), (.26, .285, .160, .048), (.41, .335, .135, .055)], 3), 14, .5)
        if q == 0:
            for i in range(11): x = -.13 + i * .038; M.box('rubber', x, x + .020, -.125, .125, .312, .321)
            for s_ in (-1, 1): M.tube(body, cat([(-.24, s_ * .150, .300), (.04, s_ * .168, .283), (.28, s_ * .160, .297), (.40, s_ * .138, .345)], 4), .011, 7)
        # 車身側蓋：由腳踏後緣斜上揚到車尾
        C = cat([(-.155, .430, .120, .125), (-.24, .520, .148, .165), (-.42, .600, .155, .140), (-.60, .675, .135, .108), (-.76, .752, .098, .070), (-.90, .815, .045, .030)], 4); loft(M, body, C, 20, .66)
        loft(M, trim, cat([(-.17, .335, .128, .060), (-.34, .425, .152, .070), (-.52, .520, .140, .060), (-.70, .625, .105, .045)], 3), 14, .6)
        # 階梯座墊
        loft(M, 'vinyl', cat([(.005, .742, .050, .020), (-.05, .765, .105, .042), (-.20, .775, .140, .050), (-.36, .800, .142, .052), (-.44, .845, .140, .062), (-.58, .872, .125, .056), (-.74, .895, .088, .040), (-.82, .905, .045, .020)], 4), 18, .70)
        if q < 2:
            for s_ in (-1, 1): M.tube('black', cat([(-.03, s_ * .095, .748), (-.20, s_ * .146, .750), (-.38, s_ * .147, .780), (-.56, s_ * .130, .838), (-.76, s_ * .080, .880)], 4), .005, 5)
            M.tube('steel_dark', cat([(-.60, -.130, .800), (-.76, -.135, .860), (-.90, -.085, .900), (-.935, 0, .908), (-.90, .085, .900), (-.76, .135, .860), (-.60, .130, .800)], 4), .013, 8)                       # 後扶手
            # 尾燈：紅色燈殼、兩側黃色方向燈
            loft(M, 'lens_red', cat([(-.935, .770, .030, .018), (-.915, .775, .068, .032), (-.86, .775, .092, .040)], 3), 14, .7, axis=(1, 0, 0))
            for s_ in (-1, 1): M.X = X0 @ Matrix.Translation((0, s_ * .098, 0)); loft(M, 'lens_amber', cat([(-.905, .762, .014, .012), (-.88, .762, .030, .022), (-.81, .760, .030, .026)], 2), 10, .7, axis=(1, 0, 0)); M.X = X0
        # 引擎、傳動箱、空濾、排氣管、避震器
        loft(M, 'steel_dark', cat([(-.06, .300, .085, .070), (-.20, .310, .105, .092), (-.34, .310, .095, .085), (-.46, .290, .060, .060)], 3), 12)
        if q < 2:
            n = (28, 12)[q]; st = [(-.32 - .33 * (.5 - .5 * cos(pi * t)) if 0 else 0, 0) for t in (0,)]; S_ = lambda g: [(-.64 + (.088 + g) * cos(t), WR + .005 + (.088 + g) * sin(t)) for t in (pi / 2 + pi * i / n for i in range(n + 1))] + [(-.26 + (.075 + g) * cos(t), .300 + (.075 + g) * sin(t)) for t in (-pi / 2 + pi * i / n for i in range(n + 1))]
            R_ = [(S_(0), .070), (S_(0), .128), (S_(-.010), .140), (S_(-.028), .144)]
            for (a, y0), (b, y1) in zip(R_, R_[1:]):
                for i in range(len(a)): k = (i + 1) % len(a); M.face('steel', [(a[i][0], y0, a[i][1]), (b[i][0], y1, b[i][1]), (b[k][0], y1, b[k][1]), (a[k][0], y0, a[k][1])], smooth=True)
            M.face('steel_dark', [(x, .144, z) for x, z in R_[-1][0]][::-1])
            loft(M, 'plastic_dk', cat([(-.40, .425, .030, .040), (-.48, .430, .045, .062), (-.62, .430, .045, .060), (-.70, .420, .030, .040)], 2), 10)
            ex = cat([(-.22, -.05, .215), (-.30, -.12, .195), (-.44, -.148, .230), (-.54, -.155, .275)], 4); M.tube('steel', ex, .017, 9); mu = cat([(-.52, -.158, .268), (-.58, -.162, .295), (-.72, -.168, .352), (-.88, -.172, .418), (-.915, -.173, .432)], 3); M.tube('steel_dark', mu, .05, 14, rs=[mix(.030, .056, min(1, i / 4)) if i < len(mu) - 2 else .050 for i in range(len(mu))])
            M.tube('black', [(-.914, -.173, .4315), (-.922, -.1735, .435)], .026, 12)
            for s_ in (-1, 1): M.tube('steel_dark', [(-.655, s_ * .125, .29), (-.560, s_ * .125, .575)], .012, 7)
        if q == 0:
            for i in range(9): x = -.33 - i * .034; M.box('steel_dark', x - .006, x + .006, .1435, .149, .235, .335)                                         # 傳動箱散熱肋
            for x, z in ((-.20, .36), (-.27, .235), (-.42, .355), (-.42, .21), (-.60, .345), (-.70, .30), (-.66, .175)): M.tube('steel', [(x, .138, z), (x, .150, z)], .008, 6)
            M.tube('steel_dark', [(-.33, .150, .29), (-.33, .170, .29)], .012, 8); M.tube('steel_dark', cat([(-.33, .168, .29), (-.42, .172, .31), (-.52, .172, .375)], 3), .009, 6); M.tube('rubber', [(-.52, .165, .375), (-.52, .215, .378)], .013, 8)                     # 踩發桿
            for i in range(7): x = -.60 - i * .035; M.box('chrome', x - .010, x + .010, -.232, -.222, .275 + i * .0147, .345 + i * .0147)                    # 排氣管隔熱片
            for s_ in (-1, 1):                                                                        # 避震彈簧
                a, b = V((-.645, s_ * .125, .325)), V((-.572, s_ * .125, .540)); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); M.tube(('pl_red', 'steel')[body in ('sc_grey', 'sc_white')], [a.lerp(b, i / 72) + (u * cos(i * .61) + w * sin(i * .61)) * .024 for i in range(73)], .0052, 5, raw=True)
            for i in range(6): M.box('steel_dark', -.10 - i * .022, -.092 - i * .022, -.125, -.09, .27, .37)                                                    # 汽缸散熱片
        # 後土除、車牌
        M.box('plastic_dk', -.90, -.80, -.055, .055, .60, .74); surf(M, 'plastic_dk', [[(-WX + .285 * cos(t), y, WR + .285 * sin(t)) for y in (-.055, 0, .055)] for t in (radians(100 + 70 * i / (8, 4, 2)[q]) for i in range((8, 4, 2)[q] + 1))]); surf(M, 'plastic_dk', [[(-WX + .285 * cos(t), y, WR + .285 * sin(t)) for y in (-.055, 0, .055)] for t in (radians(100 + 70 * i / (8, 4, 2)[q]) for i in range((8, 4, 2)[q] + 1))], True)
        M.X = X0 @ Matrix.Translation((-.915, 0, .625)) @ Matrix.Rotation(.22, 4, 'Y'); M.box('plastic_dk', .002, .014, -.140, .140, -.085, .085); M.box('white_clean', -.004, .002, -.130, .130, -.075, .075)
        if q == 0:
            text(M, 'black', PLATES[body], .072, Matrix(((0, 0, -1, -.0055), (-1, 0, 0, 0), (0, 1, 0, -.008), (0, 0, 0, 1))), 0, 2)
            for y in (-.09, .09): M.tube('steel', [(-.009, y, .058), (-.003, y, .058)], .007, 6)
            M.tube('lens_red', [(.0, 0, -.108), (-.010, 0, -.108)], .022, 14)
        M.X = X0
        if q < 2:                                                                                     # 中柱、側柱
            for s_ in (-1, 1): M.tube('steel_dark', cat([(-.22, s_ * .085, .23), (-.29, s_ * .13, .10), (-.325, s_ * .155, .014)], 2), .012, 7); M.tube('steel_dark', [(-.300, s_ * .155, .010), (-.385, s_ * .160, .010)], .010, 6)
            M.tube('steel_dark', [(-.29, -.13, .10), (-.29, .13, .10)], .009, 6)
        if basket and q < 2:                                                                          # 前置物網籃
            for z in (.66, .74, .82, .90): M.tube('steel_dark', [(*p, z) for p in rect(.62, .86, -.17, .17, .04)] + [(*rect(.62, .86, -.17, .17, .04)[0], z)], .004, 5, cap=False)
            for i in range((13, 0)[q]): y = -.17 + i * .0283; M.tube('steel_dark', [(.62, y, .90), (.62, y, .66), (.86, y, .66), (.86, y, .90)], .003, 4)
        if topbox: pod(M, 'plastic_dk', -.92, 0, .200, .205, .925, 1.150, .45, .16); pod(M, body, -.92, 0, .206, .211, 1.075, 1.245, .45, .40); M.box('plastic_dk', -.98, -.80, -.09, .09, .885, .935); M.tube('lens_red', [(-1.118, -.10, 1.05), (-1.121, 0, 1.05), (-1.118, .10, 1.05)], .013, 8)
        if helmet:                                                                                    # 半罩安全帽掛在座墊上，含帽沿、束帶
            c = (-.27, .02, .845); k = (18, 9, 5)[q]; G = [[(c[0] + .128 * cos(a) * cos(b) * 1.10, c[1] + .128 * sin(a) * cos(b), c[2] + .165 * sin(b)) for a in (2 * pi * i / (k * 2) for i in range(k * 2 + 1))] for b in (pi / 2 * j / (k // 2) for j in range(k // 2 + 1))]; surf(M, helmet, G)
            if q == 0:
                M.tube('black', [(c[0] + .142 * cos(t), c[1] + .130 * sin(t), c[2] + .004) for t in (2 * pi * i / 40 for i in range(41))], .007, 6, cap=False); surf(M, 'plastic_dk', [[(c[0] + (.140 + .055 * r * cos(t) ** 2) * cos(t), c[1] + (.128 + .02 * r) * sin(t), c[2] + .040 - .012 * r) for t in (radians(-62 + 124 * i / 16) for i in range(17))] for r in (0, .5, 1)]); M.tube('chrome', [(c[0], c[1] + .13, c[2] + .05), (c[0], c[1] + .138, c[2] + .05)], .012, 10); M.tube('vinyl', cat([(c[0] + .02, c[1] + .125, c[2] + .01), (c[0] + .05, c[1] + .175, c[2] - .10), (c[0] + .01, c[1] + .172, c[2] - .16)], 4), .008, 5)
    return fn
PLATES = {'sc_black': 'MWK-8275', 'sc_navy': 'NAB-3609', 'sc_grey': 'MGT-5182', 'sc_white': '882-KHR', 'sc_red': 'EPD-2063'}                                  # 車牌為虛構
SC = 0
def park_scooter(x, y, r, z=.004, block=True):
    global SC; k = (0, 3, 2, 0, 1, 0, 3, 0, 2, 0, 1, 4, 0, 3)[SC % 14]; SC += 1; put(f'Scooter_{k}', x, y, z, r + R(-.07, .07), R(.97, 1.03))
    if block: c, s = abs(cos(r)), abs(sin(r)); a, b = .88 * c + .28 * s, .88 * s + .28 * c; solid(x - a, x + a, y - b, y + b)

# ============ 公車亭 (見「正門(公車站牌)」) ============
def bus_stop(M):
    q = Q(); P = [(-10.05, .1), (-7.85, .1), (-7.62, 2.5), (-7.25, 3.30), (-10.30, 3.72)]; x0, x1 = -29.55, -28.95
    M.box('slab_dark', -29.7, -23.45, -10.25, -7.35, .08, .19)
    M.face('slab_dark', [(x1, y, z) for y, z in P]); M.face('slab_dark', [(x0, y, z) for y, z in reversed(P)])
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): M.face('slab_dark', [(x0, a, b), (x0, c, d), (x1, c, d), (x1, a, b)])
    if q == 0:                                                                  # 石板縫
        for z in (.98, 1.90, 2.80): e = .24 * z / 3.6; M.box('black', x0 - .002, x1 + .002, -10.07 - e, -7.80 + e * .9, z, z + .008)
    sign(M, 'bus_panel', (x1 + .03, -8.95, 1.55), WEST, .82, 1.20, 'steel', .028)
    M.box('alu', -28.98, -23.30, -10.35, -7.55, 2.66, 2.88); M.box('slab_dark', -28.9, -23.4, -10.2, -7.65, 2.88, 2.91)
    for i in range(1, 6) if q < 2 else (): x = -28.98 + i * .947; M.box('black', x, x + .010, -10.354, -7.546, 2.655, 2.884)
    for x in (-27.6, -25.7, -24.2): M.box('lamp', x - .35, x + .35, -9.1, -8.98, 2.648, 2.662)
    X = [-27.55 + i * .84 for i in range(5)]
    for x in X: M.box('steel_dark', x - .03, x + .03, -8.06, -7.94, .19, 2.67)
    for a, b in zip(X, X[1:]):
        M.box('glass', a + .05, b - .05, -8.085, -8.073, .72, 2.36)
        if q == 0:
            for x in (a + .11, b - .11):
                for z in (.86, 2.22): M.tube('steel', [(x, -8.10, z), (x, -8.0, z)], .024, 8); M.tube('steel', [(x, -8.03, z), (a if x < (a + b) / 2 else b, -8.03, z)], .009, 5)
    if q < 2:                                                                    # 屋簷收邊、天花板格縫與螺絲、燈具外殼、玻璃膠條、柱腳
        for y in (-10.36, -7.54): M.box('steel_dark', -28.98, -23.30, y - .012, y + .012, 2.845, 2.895)
        for x in (-28.99, -23.29): M.box('steel_dark', x - .012, x + .012, -10.35, -7.55, 2.845, 2.895)
        for y in (-9.45, -8.45): M.box('black', -28.98, -23.30, y, y + .008, 2.655, 2.661)
        for x in (-27.6, -25.7, -24.2):
            for a, b, c, d in ((-.38, .38, -9.13, -9.104), (-.38, .38, -8.976, -8.95), (-.38, -.354, -9.104, -8.976), (.354, .38, -9.104, -8.976)): M.box('steel_dark', x + a, x + b, c, d, 2.640, 2.662)
        for a, b in zip(X, X[1:]):
            for z in (.715, 2.355): M.box('steel_dark', a + .05, b - .05, -8.090, -8.068, z, z + .014)
        for x in X:
            M.box('steel_dark', x - .07, x + .07, -8.10, -7.90, .19, .205)
            if q == 0: [M.tube('steel', [(x + u, -8.0 + v, .205), (x + u, -8.0 + v, .222)], .011, 6) for u in (-.05, .05) for v in (-.075, .075)]
    if q == 0:
        for i in range(6):
            for y in (-10.2, -9.55, -9.35, -8.55, -8.35, -7.7): M.tube('steel', [(-28.98 + i * .947 + .06, y, 2.662), (-28.98 + i * .947 + .06, y, 2.655)], .009, 8)
        for z in (.40, .90, 1.10, 1.82, 1.98, 2.72):                              # 側牆石板的隱形螺栓
            for y in (-9.6, -8.3): M.tube('steel_dark', [(x1, y, z), (x1 + .006, y, z)], .014, 10)
        for k in range(3): M.box('black', -27.75, -24.02, -8.70 + k * .16, -8.58 + k * .16, .68, .694)                                                      # 座板條
        for x in (-27.6, -26.5, -25.3, -24.2):
            M.box('steel_dark', x - .10, x + .10, -8.69, -8.27, .19, .202); [M.tube('steel', [(x + u, v, .202), (x + u, v, .218)], .010, 6) for u in (-.085, .085) for v in (-8.64, -8.32)]
        M.tube('steel', [(-23.70, -7.86, 2.66), (-23.70, -7.80, 2.5), (-23.70, -7.80, .25), (-23.70, -7.66, .20)], .03, 10)                                                      # 落水管
    M.box('black', -27.75, -24.02, -8.72, -8.24, .56, .68); M.box('black', -27.70, -24.07, -8.34, -8.28, .36, .56)                      # 長椅
    for x in (-27.6, -26.5, -25.3, -24.2): M.box('black', x - .07, x + .07, -8.66, -8.30, .19, .56)
    M.box('alu', -24.0, -23.68, -8.20, -7.82, .19, 2.66); sign(M, 'nosmoke_s', (-23.84, -8.215, 1.75), NORTH, .20, .25, None)
    for x in (-27.4, -26.0, -24.6) if q < 2 else (): M.box('paint_white', x, x + .05, -9.75, -9.05, .19, .196)
def corner(M):
    """郵筒、變電箱、自來水制水閥 (見「公園路(往東)」)"""
    q = Q(); g = 'post_green'; X, Y = -19.35, -7.8; R4 = lambda a, b, r=.0: rect(X - a, X + a, Y - b, Y + b, r)                       # 郵筒：方柱、底板、圓角屋簷、白框投遞口、側面散熱孔
    M.stack(g, [(R4(.16, .16), .0), (R4(.16, .16), .022)]); M.stack(g, [(R4(.052, .052, .012), .02), (R4(.052, .052, .012), .93)]); M.stack(g, [(R4(.20, .18, .02), .90), (R4(.225, .205, .02), .925), (R4(.225, .205, .02), 1.30), (R4(.250, .230, .03), 1.305), (R4(.250, .230, .03), 1.375), (R4(.235, .215, .04), 1.405), (R4(.17, .15, .05), 1.425)])
    y = Y - .205; sign(M, 'postbox', (X, y - .008, 1.105), NORTH, .40, .30, None)
    M.box('white_clean', X - .165, X + .165, Y - .242, Y - .20, 1.318, 1.366); M.box('black', X - .148, X + .148, Y - .2460, Y - .20, 1.328, 1.356)
    if q < 2:
        M.face(g, [(X - .16, Y - .285, 1.352), (X + .16, Y - .285, 1.352), (X + .16, Y - .242, 1.372), (X - .16, Y - .242, 1.372)], smooth=True); M.box(g, X - .162, X + .162, Y - .287, Y - .240, 1.368, 1.374)                                      # 投遞口雨遮
        for s_ in (-1, 1):
            for v in (-.10, 0, .10):
                for h in range((7, 3)[q]): z = .98 + h * (.042, .098)[q]; M.box(g, *sorted((X + s_ * .224, X + s_ * .233)), Y + v - .032, Y + v + .032, z, z + .018); M.box('black', *sorted((X + s_ * .224, X + s_ * .2262)), Y + v - .030, Y + v + .030, z - .010, z)
        for z in (.98, 1.24): M.tube(g, [(X - .228, y - .004, z - .03), (X - .228, y - .004, z + .03)], .009, 9)
        M.tube('steel', [(X + .19, y - .001, 1.10), (X + .19, y - .012, 1.10)], .012, 12)
        for u in (-.13, .13):
            for v in (-.13, .13): M.tube('steel_dark', [(X + u, Y + v, .020), (X + u, Y + v, .034)], .012, 6)
    a, b, c, d = -22.35, -21.25, -9.55, -8.95; g = 'cab_green'                      # 台電開關箱：黃底座、較窄的下段、外凸的上段、平頂蓋
    M.box('concrete', a - .06, b + .06, c - .06, d + .06, .05, .16); RR = lambda o, r=.0: rect(a - o, b + o, c - o, d + o, r)
    M.stack('yellow', [(RR(.0), .16), (RR(.0), .44), (RR(-.01), .455)]); M.stack(g, [(RR(-.03), .455), (RR(-.03), .80), (RR(.0), .83), (RR(.0), 1.70)]); M.stack(g, [(RR(.03, .02), 1.70), (RR(.045, .02), 1.715), (RR(.045, .02), 1.775), (RR(.02, .02), 1.80)])
    sign(M, 'hv', (b + .012, -9.25, 1.34), WEST, .17, .60, None); sign(M, 'hv', (-21.52, c - .012, 1.34), NORTH, .17, .60, None)
    if q < 2:
        for x0, x1 in ((a + .03, -21.815), (-21.785, b - .03)):                      # 兩扇門：壓邊、百葉、鉸鏈
            for u0, u1, v0, v1 in ((x0, x1, .86, .875), (x0, x1, 1.655, 1.67), (x0, x0 + .015, .875, 1.655), (x1 - .015, x1, .875, 1.655)): M.box(g, u0, u1, c - .010, c, v0, v1)
            for i in range((9, 4)[q]): z = .92 + i * (.030, .066)[q]; M.face('black', [(x0 + .07, c - .002, z), (x0 + .33, c - .002, z), (x0 + .33, c - .002, z + .016), (x0 + .07, c - .002, z + .016)]); M.face(g, [(x0 + .07, c - .013, z + .004), (x0 + .33, c - .013, z + .004), (x0 + .33, c - .002, z + .022), (x0 + .07, c - .002, z + .022)])
        for x in (a + .012, b - .012):
            for z in (.95, 1.27, 1.58): M.tube(g, [(x, c - .010, z - .045), (x, c - .010, z + .045)], .012, 9)
        M.box('black', -21.803, -21.797, c - .003, c, .86, 1.67); M.box('steel_dark', -21.775, -21.735, c - .016, c, 1.20, 1.34); M.tube('steel', [(-21.755, c - .016, 1.30), (-21.755, c - .030, 1.30), (-21.755, c - .034, 1.22)], .008, 8); M.tube('steel', [(-21.755, c - .035, 1.215), (-21.755, c - .035, 1.185)], .017, 10)
        for i in range((9, 4)[q]): z = .92 + i * (.030, .066)[q]; [M.box(g, *sorted((x, x + s_ * .010)), -9.44, -9.36, z, z + .014) for x, s_ in ((a, -1), (b, 1))]
        for x in (a + .10, b - .10): M.tube('steel_dark', [(x, c - .035, .16), (x, c - .035, .185)], .014, 6)
        x, y = -20.30, -4.7                                                     # 藍色制水閥
        M.tube('pl_blue', [(x - .42, y, .05), (x - .42, y, .42), (x - .36, y, .48), (x + .36, y, .48), (x + .42, y, .42), (x + .42, y, .05)], .045, 9)
        for t in (-.24, .05, .28): M.tube('pl_blue', [(x + t - .035, y, .48), (x + t + .035, y, .48)], .085, 10); M.tube('pl_blue', [(x + t, y, .48), (x + t, y, .66)], .02, 6)
        M.tube('pl_blue', [(x - .24 + .09 * cos(2 * pi * i / 12), y + .09 * sin(2 * pi * i / 12), .66) for i in range(13)], .011, 5, cap=False)
def raised_bed(M, P, h=.42, t=.20, m='aggregate'):
    """路樹外圍的洗石子矮牆花台"""
    P = ccw(P); I = off(P, -t); n = len(P)
    M.stack(m, [(P, .05), (P, h - .03), (off(P, -.03), h)], False); M.stack(m, [(off(P, -.03), h), (I, h)], False); M.stack(m, [(I, h), (I, h - .14)], False); M.face('soil', [(*p, h - .10) for p in I])

# ============ 榜單圍牆、擋土牆 (見「牆壁看板放大」「公園路(往西-中段)」) ============
HONOR = (28.7, 40.2, 1.34, 3.49)
def poster_wall(M):
    q = Q(); X0, X1, X2 = 23.6, 44.0, 136.0; PF = lambda z: -3.58 + .30 * min(1, z / .98)
    M.face('aggregate', [(X0, PF(0), 0), (X1, PF(0), 0), (X1, PF(9), .98), (X0 + .55, PF(9), .98)]); M.face('aggregate', [(X0, -2.98, 0), (X0, PF(0), 0), (X0 + .55, PF(9), .98), (X0 + .55, -2.98, .98)]); M.face('aggregate', [(X1, -2.98, 0), (X0, -2.98, 0), (X0 + .55, -2.98, .98), (X1, -2.98, .98)])
    M.box('concrete_dark', X0 + .48, X1, -3.36, -2.94, .98, 1.10)
    for i in range(9): flower(M, 25.2 + i * 2.2, .52, PF)
    for i in range(1, 10) if q < 2 else (): x = X0 + .5 + i * 2.2; M.face('black', [(x, PF(.02) - .003, .02), (x + .012, PF(.02) - .003, .02), (x + .012, PF(.96) - .003, .96), (x, PF(.96) - .003, .96)])
    a, b, c, d = 24.35, 26.95, 1.10, 2.18; sign(M, 'smokefree', ((a + b) / 2, -3.33, (c + d) / 2), NORTH, b - a, d - c, 'white', .05)
    a, b, c, d = HONOR; m = (a + b) / 2
    for key, u in (('honor_l', (a + m) / 2), ('honor_r', (m + b) / 2)): sign(M, key, (u, -3.36, (c + d) / 2), NORTH, m - a, d - c, 'white', .04)
    for i in range(7): x = a + .06 + (b - a - .12) * i / 6; M.box('white', x - .04, x + .04, -3.32, -3.24, 1.08, d)
    for z in (c, (c + d) / 2, d - .05) if q < 2 else (): M.box('white', a, b, -3.32, -3.27, z, z + .05)
    sign(M, 'notice', (42.7, -3.33, 1.68), NORTH, 1.0, 1.0, 'white', .04)
    T_ = lambda x: 2.35 if x <= X2 else mix(2.35, .75, (x - X2) / 28)              # 圍板後方的牆尾，隨校地往大排降低
    for a, b in ((X2 + i * 4, X2 + i * 4 + 4) for i in range(7)):
        for y, f in ((-3.30, 1), (-2.94, -1)): M.face('concrete', [(a, y, 0), (b, y, 0), (b, y, T_(b)), (a, y, T_(a))][::f])
        M.face('concrete_dark', [(a, -3.30, T_(a)), (b, -3.30, T_(b)), (b, -2.94, T_(b)), (a, -2.94, T_(a))])
    M.face('concrete', [(X2 + 28, -3.30, 0), (X2 + 28, -2.94, 0), (X2 + 28, -2.94, .75), (X2 + 28, -3.30, .75)])
    M.box('concrete', X1, X2, -3.30, -2.94, 0, 2.35); M.box('concrete_dark', X1 - .03, X2, -3.36, -2.90, 2.35, 2.47)                    # 清水擋土牆
    for i in range(int((X2 - X1) / 2.6)):
        x = X1 + 1.3 + i * 2.6; flower(M, x, 1.05, -3.306, .22)
        if q < 2: M.box('black', x + 1.29, x + 1.31, -3.303, -3.29, 0, 2.35)
    for z in (2.80, 3.10): M.tube('steel', [(X1 + .1, -3.12, z), (X2, -3.12, z)], .022, 5, raw=q == 2)
    for i in range(int((X2 - X1) / 2)) if q < 2 else (): x = X1 + .1 + i * 2; M.tube('steel', [(x, -3.12, 2.46), (x, -3.12, 3.1)], .020, 5)
def street_signs(M):
    """接送區牌、路名牌、告示"""
    M.X = at(35.9, -5.5, .1, .08) @ Matrix.Rotation(.05, 4, 'Y'); M.tube('steel', [(0, 0, 0), (0, 0, 2.02)], .024, 8); sign(M, 'pickup', (0, -.035, 1.76), NORTH, .98, .55, 'pl_blue', .02); M.X = Matrix()
    for x, y in ((-20.6, -9.4), (16.4, -9.7)):                                  # 路名牌：雙面，平行路口
        for f in (WEST, EAST): sign(M, 'road_gongyuan', (x + .03 * cos(f), y - .52, 3.72 if x < 0 else 4.0), f, .86, .39, 'white', .012)
        M.box('steel', x - .02, x + .02, y - .95, y, 3.9 if x < 0 else 4.18, 3.94 if x < 0 else 4.22)
    sign(M, 'no_scooter', (-20.4 + .16, -8.2, 2.25), WEST, .46, .62, 'steel'); sign(M, 'no_scooter', (16.4 - .16, -9.7, 2.25), EAST, .46, .62, 'steel'); sign(M, 'no_scooter', (56 - .16, -9.7, 2.25), EAST, .46, .62, 'steel')
    for f in (EAST, WEST): sign(M, 'no_parking', (12.5 + .14 * cos(f), -29.2, 3.05), f, .60, .60, 'steel'); sign(M, 'no_parking_t', (12.5 + .14 * cos(f), -29.2, 2.55), f, .60, .30, 'steel')
    M.X = at(-10.55, .75, 0, .5) @ Matrix.Rotation(-.10, 4, 'X'); M.tube('steel', [(-.33, .03, 0), (-.33, .03, 1.95)], .012, 5); M.tube('steel', [(.33, .03, 0), (.33, .03, 1.95)], .012, 5); sign(M, 'flag_logo', (0, 0, 1.05), NORTH, .62, 1.80, 'paper', .006); M.X = Matrix()      # 警衛室旁直立旗
    if Q() == 0:
        ring = lambda x, y, z, r=.10: M.tube('steel', [(x + r * cos(2 * pi * k / 22), y + r * sin(2 * pi * k / 22), z) for k in range(23)], .009, 5, cap=False)
        for x, y, z in ((-20.6, -9.4, 3.92), (-20.6, -9.4, 3.70), (16.4, -9.7, 4.20), (-20.4, -8.2, 2.05), (-20.4, -8.2, 2.45), (16.4, -9.7, 2.05), (16.4, -9.7, 2.45), (56, -9.7, 2.05), (56, -9.7, 2.45), (12.5, -29.2, 2.55), (12.5, -29.2, 3.05)): ring(x, y, z, .138 if y > -9.0 or x in (16.4, 56) else .098)
        for z in (1.62, 1.90): M.tube('steel', [(35.9, -5.52, z + .1), (35.9, -5.55, z + .1)], .014, 8)
        for x, y in ((-20.6, -9.4), (12.5, -29.2)):                               # 監視器：圓筒機身、遮陽蓋、鏡頭
            M.tube('white_clean', [(x + .02, y, 3.31), (x + .34, y, 3.31)], .048, 14); M.tube('black', [(x + .34, y, 3.31), (x + .347, y, 3.31)], .036, 14); M.tube('steel', [(x + .16, y, 3.24), (x + .16, y, 3.27)], .018, 8)
            for k in range(6): M.box('black', x - .13, x + .13, y + .299, y + .302, 1.42 + k * .035, 1.432 + k * .035)
            M.tube('steel', [(x + .12, y + .30, 1.70), (x + .12, y + .315, 1.70)], .014, 8)
    for x, y in ((-20.6, -9.4), (12.5, -29.2)): M.box('steel', x - .28, x + .28, y - .06, y + .06, 3.18, 3.24); M.box('white', x + .06, x + .32, y - .05, y + .05, 3.26, 3.36); M.box('steel_dark', x - .16, x + .16, y + .09, y + .30, 1.35, 1.80)

# ============ 停車場岔路：計程車招呼站 ============
def bucket(M, x, y, r, h, m, z=0, stripe=None, handle=True):
    """塑膠桶（見「計程車招呼站」）：中空、桶口捲邊、加強環、提把耳"""
    n = (44, 18, 9)[Q()]; X0 = M.X; M.X = X0 @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(pi / 2, 4, 'X'); R_ = lambda t: r * mix(.80, 1, t); L = lambda mm, p, k=n: lathe(M, mm, [(a, b) for a, b in p], k)          # 轉成直立：局部 y -> 高度
    if Q() == 2: L(m, [(0, 0), (R_(0), 0), (r, h), (0, h * .97)]); M.X = X0; return
    ring = lambda t, g=.016, w=.012: [(R_(t), h * t), (R_(t) + g * .7, h * t + .002), (R_(t + w / h) + g * .7, h * t + w), (R_(t), h * t + w + .002)]
    out = [(0, .006), (R_(0) * .93, .006), (R_(0) * .95, 0), (R_(0), .004)] + (ring(.80, .010) + ring(.88, .012) if Q() == 0 else []) + [(r * .995, h - .035), (r * 1.055, h - .032), (r * 1.07, h - .016), (r * 1.06, h), (r * 1.0, h + .002), (r * .965, h - .008), (r * .775, .015), (0, .015)]; L(m, out)
    if stripe: lathe(M, stripe, [(R_(.10) + .0015, h * .10), (R_(.68) + .0015, h * .68)], n // 2, a0=radians(38), a1=radians(122))                                                                # 桶身標籤
    if Q() == 0:
        L('soil', [(r * .80, .03), (0, .034)]); M.X = X0
        for s_ in (-1, 1): M.tube(m, [(x + s_ * r * 1.0, y, z + h * .86), (x + s_ * r * 1.10, y, z + h * .86)], .016, 12)
        if handle: M.tube('steel', [(x + r * 1.09 * cos(a), y - r * .62 * sin(a), z + h * (.86 - .30 * sin(a))) for a in (pi * i / 22 for i in range(23))], .0032, 6); M.tube('white_clean', [(x + r * 1.09 * cos(a), y - r * .62 * sin(a), z + h * (.86 - .30 * sin(a))) for a in (pi * (.40 + .2 * i / 8) for i in range(9))], .010, 8)
    M.X = X0
def broom(M, x, y, lean, m='straw'):
    """竹掃把（見「計程車招呼站」）：細竹枝成束，鐵絲綁紮，靠牆倒放"""
    rnd = random.Random(int(x * 100)); a, b = V((x, y, .62)), V((x + lean * .5, y + .22, 1.45)); d = (b - a).normalized(); M.tube('wood', [a - d * .10, a.lerp(b, .5) + V((.004, 0, 0)), b], .013, 9)
    if Q() == 2: M.tube(m, [(x, y, .64), (x - lean * .12, y - .06, .34), (x - lean * .25, y - .12, .02)], .03, 7, rs=[.022, .085, .15]); return
    M.tube(m, [a + d * .03, a - d * .22], .026, 10, .040); tip = V((x - lean * .25, y - .11, .02)); u = d.orthogonal().normalized(); w = d.cross(u)
    for i in range((190, 46)[Q()]):                                             # 竹枝：外圈較散、長短不一
        t, r_ = rnd.uniform(0, 6.283), rnd.random() ** .6; o = u * cos(t) + w * sin(t); p0 = a + o * .022 * r_; p2 = tip + V((cos(t) * .165 * r_, max(-.09, sin(t) * .11 * r_) * .8, rnd.uniform(0, .10))); p1 = p0.lerp(p2, .5) + o * .028 * r_ + V((rnd.gauss(0, .006), 0, 0)); M.tube(m, [p0, p1, p2], .0026 if Q() == 0 else .006, 3, .0012, raw=True, cap=False)
    if Q() == 0:
        for k in (.0, -.05, -.11):
            for j in range(3): c = a + d * (k - j * .006); M.tube('steel_dark', [c + (u * cos(t) + w * sin(t)) * (.030 + .010 * -k * 8) for t in (2 * pi * i / 18 for i in range(19))], .0022, 4, cap=False)
def dustpan(M, x, m):
    """長柄畚箕（見「計程車招呼站」）"""
    q = Q(); y0, y1 = -31.80, -31.46; P = lambda u, v, o=0: (x + u * mix(.150, .115, v), mix(y0, y1, v), .105 + .085 * v ** 1.6 + o); k = (8, 4, 1)[q]; G = [[P(u, v / k) for u in (-1, -.5, 0, .5, 1)] for v in range(k + 1)]; surf(M, m, G); surf(M, m, [[(a, b, c - .004) for a, b, c in r] for r in G], True)
    for s_ in (-1, 1):
        W_ = [[P(s_, v / k), (P(s_, v / k)[0] + s_ * .006, P(s_, v / k)[1], P(s_, v / k)[2] + .10 * (v / k) ** .6 + .004)] for v in range(k + 1)]; surf(M, m, W_); surf(M, m, W_, True)
    B = [[P(u, 1), (P(u, 1)[0], y1 + .012, .30)] for u in (-1, -.5, 0, .5, 1)]; surf(M, m, B); surf(M, m, B, True); M.tube(m, [(P(-1, 1)[0], y1 + .012, .30), (P(1, 1)[0], y1 + .012, .30)], .006, 7)
    if q == 0: [M.box(m, x + u - .003, x + u + .003, y0 + .02, y1 - .03, .110, .122) for u in (-.09, -.045, 0, .045, .09)]
    M.tube(m, [(x, y1 - .01, .24), (x, y1 + .02, .34)], .019, 10); M.tube(m, [(x, y1 + .01, .30), (x + .03, -31.36, .87)], .0125, 10); M.tube('black', [(x + .025, -31.37, .76), (x + .03, -31.36, .88)], .0165, 10)
def stool(M, x, y, z, m='letter_plum'):
    """紅白塑膠椅凳造型的四腳圓凳（照片中的紫色矮凳）"""
    q = Q(); n = (28, 14, 8)[q]; c = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]; R_ = lambda r: [(x + r * a, y + r * b) for a, b in c]; M.stack(m, [(R_(.160), z + .40), (R_(.172), z + .42), (R_(.168), z + .438), (R_(.150), z + .445)]); M.cyl('black', x, y, z + .444, z + .4462, .018, seg=12)
    for a in range(4):
        t = pi / 4 + a * pi / 2; o, i_ = V((cos(t), sin(t), 0)), V((-sin(t), cos(t), 0)); L_ = [V((x, y, z)) + o * mix(.205, .150, v) + V((0, 0, .41 * v)) for v in (0, .5, 1)]
        for p, p2 in zip(L_, L_[1:]):
            for u0, u1, k0, k1 in ((-.045, 0, -.030, 0), (0, .045, 0, -.030)): f = [p + i_ * u0 + o * k0, p + i_ * u1 + o * k1, p2 + i_ * u1 + o * k1, p2 + i_ * u0 + o * k0]; M.face(m, f, smooth=True); M.face(m, f[::-1], smooth=True)
        if q == 0: u = pi / 2; M.tube(m, [V((x, y, z + .17)) + o * .178, V((x, y, z + .17)) + V((cos(t + u), sin(t + u), 0)) * .178], .009, 7)
LANE = -31.2                                                                    # 岔路南緣矮牆
def taxi_stand(M):
    q = Q(); low = lambda x: Tn.H(x, -31.6); M.lift = lambda x, y: low(x) if y < -31.03 else Tn.H(x, y)      # 牆與牆前的東西站在岔路上，牆後的在路樹帶
    for i in range(22):                                                         # 斑駁矮牆：擋住比岔路高約 1 m 的路樹帶，牆墩略高
        x = 12.6 + i * 3; top = max(.52 + .10 * (i * 7 % 3), max(Tn.H(u, -30.9) - low(u) for u in (x, x + 3)) + .16 + .05 * (i * 7 % 3)); hp = max(.92 + .08 * (i % 2), top + .20); M.box('concrete_dark', x, x + 3, LANE - .11, LANE + .11, 0, top); w = .75 + .25 * (i % 3); M.stack('concrete_dark', [(rect(x + .2, x + .2 + w, LANE - .16, LANE + .16, .04), 0), (rect(x + .2, x + .2 + w, LANE - .16, LANE + .16, .04), hp), (rect(x + .24, x + .16 + w, LANE - .12, LANE + .12, .03), hp + .05)])
    M.box('concrete', 24.3, 29.9, -33.05, LANE - .1, -.02, .055)
    for y0, y1 in ((-32.75, -32.10), (-32.07, -31.42)): M.stack('white_clean', [(rect(24.55, 24.80, y0, y1, .02), .05), (rect(24.55, 24.80, y0, y1, .02), 2.42)])             # 白色側牆：兩片，中間有縫
    M.box('black', 24.60, 24.75, -32.10, -32.07, .05, 2.40)
    M.stack('slab_dark', [(rect(24.35, 29.25, -33.0, -31.35), 2.42), (rect(24.35, 29.25, -33.0, -31.35), 2.47)]); M.stack('steel_dark', [(rect(24.30, 29.30, -33.05, -31.30), 2.47), (rect(24.30, 29.30, -33.05, -31.30), 2.53)]); M.box('white_clean', 24.4, 29.2, -31.5, -31.40, 2.30, 2.42)
    M.box('black', 24.95, 28.25, -31.66, -31.50, .80, 2.30); M.box('white_clean', 24.90, 28.30, -31.50, -31.44, .74, 2.34); sign(M, 'taxi_ad', (26.6, -31.672, 1.55), NORTH, 3.14, 1.41, None)
    F_ = (24.95, 28.25, .80, 2.30); y = -31.70                                    # 燈箱鋁框、螺絲、貼上去的公告紙
    for a, b, c, d in ((F_[0], F_[1], F_[2], F_[2] + .05), (F_[0], F_[1], F_[3] - .05, F_[3]), (F_[0], F_[0] + .05, F_[2] + .05, F_[3] - .05), (F_[1] - .05, F_[1], F_[2] + .05, F_[3] - .05)): M.box('steel_dark', a, b, y, -31.66, c, d)
    if q == 0:
        for x in (25.1, 25.9, 26.6, 27.3, 28.1):
            for z in (.825, 2.275): M.tube('steel', [(x, y + .002, z), (x, y - .005, z)], .010, 8)
        for x, z, r, w, h in ((27.02, 1.985, .03, .20, .27), (27.25, 1.99, -.02, .20, .28), (27.60, 1.96, .02, .22, .27), (27.86, 2.02, -.03, .24, .31)):
            M.X = Matrix.Translation((x, -31.678, z)) @ Matrix.Rotation(r, 4, 'Y'); M.face('paper', [(-w / 2, -.001, -h / 2), (w / 2, -.001, -h / 2), (w / 2, -.004, 0), (-w / 2, -.004, 0)]); M.face('paper', [(-w / 2, -.004, 0), (w / 2, -.004, 0), (w / 2, -.001, h / 2), (-w / 2, -.001, h / 2)])
            for k in range(9): M.face('black', [(-w / 2 + .02, -.0062, h / 2 - .035 - k * .025), (w / 2 - .02 - .012 * (k * 5 % 4), -.0062, h / 2 - .035 - k * .025), (w / 2 - .02 - .012 * (k * 5 % 4), -.0062, h / 2 - .030 - k * .025), (-w / 2 + .02, -.0062, h / 2 - .030 - k * .025)])
        M.X = Matrix()
    for x in (25.0, 28.2): M.box('steel_dark', x - .04, x + .04, -31.62, -31.54, .05, .80)
    M.stack('taxi_green', [(rect(28.40, 28.76, -32.30, -31.72, .03), .05), (rect(28.40, 28.76, -32.30, -31.72, .03), 2.42)]); sign(M, 'taxi_leaf', (28.58, -32.312, .98), NORTH, .30, 1.40, None); sign(M, 'taxi_side', (28.58, -32.312, 1.92), NORTH, .30, .42, None)
    for a, b, c, d in ((28.41, 28.43, .26, 2.15), (28.73, 28.75, .26, 2.15), (28.43, 28.73, .26, .28), (28.43, 28.73, 2.13, 2.15)) if q < 2 else (): M.box('steel_dark', a, b, -32.322, -32.30, c, d)
    # 屋頂 TAXI 燈箱：長條字箱與較高的計程車圖示箱 (照片中圖示箱在右、略高)
    for a, b, z0, z1, key in ((27.55, 28.36, 2.60, 2.92, 'taxi_top'), (28.38, 28.86, 2.63, 3.06, 'taxi_icon')):
        M.stack('paper', [(rect(a + .02, b - .02, -32.64, -32.44, .03), z0), (rect(a, b, -32.66, -32.42, .05), z0 + .02), (rect(a, b, -32.66, -32.42, .05), z1 - .02), (rect(a + .02, b - .02, -32.64, -32.44, .03), z1)]); w, h, x, z = b - a - .11, z1 - z0 - .06, (a + b) / 2, (z0 + z1) / 2; sign(M, key, (x, -32.668, z), NORTH, w, h, None); sign(M, key, (x, -32.412, z), SOUTH, w, h, None)
        for x in (a + .12, b - .12): M.tube('steel_dark', [(x, -32.54, 2.52), (x, -32.54, z0 + .01)], .018, 8)
    # 白色長椅：四片圓弧頂的椅腳夾著深色椅面，前緣白色
    k = (9, 5, 2)[q]; leg = [(-32.62, .05), (-32.16, .05), (-32.16, .47)] + [(-32.39 + .23 * cos(t), .47 + .155 * sin(t)) for t in (pi * i / k for i in range(1, k))] + [(-32.62, .47)]
    for x in (25.22, 26.14, 27.06, 27.98): slab(M, 'white_clean', leg, x - .055, x + .055)
    for a, b in ((25.275, 26.085), (26.195, 27.005), (27.115, 27.925)): M.stack('slab_dark', [(rect(a - .01, b + .01, -32.555, -32.20), .43), (rect(a - .01, b + .01, -32.555, -32.20), .475)]); M.stack('white_clean', [(rect(a - .01, b + .01, -32.60, -32.555), .385), (rect(a - .01, b + .01, -32.60, -32.555), .478)]); M.box('white_clean', a - .01, b + .01, -32.20, -32.165, .39, .475)
    y = LANE - .19; M.X = Matrix.Translation((18.1, y, .76)) @ Matrix.Rotation(.035, 4, 'Y') @ Matrix.Rotation(-.10, 4, 'X')                # 白板：鋁框、四角固定片，略歪斜；電線橫過板面
    M.box('board', -.85, .85, -.012, .012, -.33, .33)
    for a, b, c, d in ((-.88, .88, -.355, -.325), (-.88, .88, .325, .355), (-.88, -.85, -.325, .325), (.85, .88, -.325, .325)): M.box('alu', a, b, -.024, .016, c, d)
    if q == 0:
        for sx in (-1, 1):
            for sz in (-1, 1): M.box('plastic_dk', *sorted((sx * .84, sx * .89)), -.028, -.022, *sorted((sz * .315, sz * .365))); M.tube('steel', [(sx * .866, -.027, sz * .34), (sx * .866, -.032, sz * .34)], .007, 8)
        M.tube('black', cat([(-1.0, -.03, .06), (-.4, -.032, .035), (.2, -.032, .02), (.7, -.032, .045), (1.0, -.03, .05)], 5), .005, 5)
    M.X = Matrix(); y = LANE - .13
    M.X = at(19.75, y - .06) @ Matrix.Rotation(.05, 4, 'Y'); sign(M, 'taxi_note', (0, 0, .62), NORTH, .40, 1.10, 'paper'); M.X = Matrix()
    if q < 2:                                                                   # 牆邊三支白鐵管與花瓣形水泥堆 (照片紅桶右側)
        for i, (x, z, m) in enumerate(((22.02, 1.12, 'steel'), (22.09, 1.20, 'pl_silver'), (22.16, 1.16, 'post_green'))): M.tube(m, [(x, y - .10, .02), (x + .03, y - .03, z)], .022, 12); M.tube('black', [(x + .029, y - .032, z - .004), (x + .030, y - .030, z + .001)], .018, 10)
    for z, a, b in ((.68, .95, .32), (.42, .95, .15)):                          # 石桌椅
        for o in ((0,) if z > .5 else (-.55, .55)): M.box('concrete_dark', 15.1 - a, 15.1 + a, -32.25 + o - b, -32.25 + o + b, z - .09, z); [M.box('concrete_dark', 15.1 + s * .6 - .07, 15.1 + s * .6 + .07, -32.25 + o - b * .7, -32.25 + o + b * .7, 0, z - .09) for s in (-1, 1)]
    bucket(M, 17.7, -31.75, .15, .34, 'white', 0, 'cone'); bucket(M, 18.35, -31.72, .15, .33, 'white', 0, 'cone'); bucket(M, 21.4, -31.80, .27, .62, 'pl_red', 0, None, False); bucket(M, 23.2, -31.62, .13, .32, 'white', .10, None); bucket(M, 32.4, -31.78, .36, .40, 'cone', 0, None, False); bucket(M, 33.15, -31.80, .33, .38, 'cone', 0, None, False)
    M.X = Matrix.Translation((21.78, -31.55, .31)) @ Matrix.Rotation(1.35, 4, 'X') @ Matrix.Rotation(pi / 2, 4, 'X'); lathe(M, 'pl_red', [(0, -.012), (.285, -.012), (.302, -.022), (.306, .004), (.290, .014), (.235, .014), (.225, .026), (.10, .030), (.09, .022), (0, .022)], (48, 20, 10)[q]); M.X = Matrix(); [M.tube('pl_red', [(21.72, -31.60, .30), (21.72, -31.64, .31), (21.84, -31.64, .31), (21.84, -31.60, .30)], .010, 8) for _ in range(q < 1)]              # 靠牆的桶蓋
    M.box('concrete', 22.3, 23.4, -31.85, LANE - .12, 0, .10); broom(M, 24.0, -31.75, -.35); broom(M, 24.32, -31.95, .25)
    dustpan(M, 22.5, 'pl_red'); dustpan(M, 22.85, 'rail_teal')
    if q < 2:
        M.box('wood', 20.75, 21.05, LANE + .20, LANE + .47, .1, .55); M.X = at(20.4, LANE + .35, .1) @ Matrix.Rotation(pi / 2, 4, 'X'); lathe(M, 'steel', [(0, 0), (.165, 0), (.172, .015), (.165, .03), (.165, .20), (.171, .21), (.165, .22), (.165, .42), (.171, .43), (.165, .44), (.165, .56), (.12, .615), (.12, .66), (.128, .665), (.128, .69), (0, .70)], (36, 14)[q]); M.X = Matrix()                 # 牆後紙箱、鐵桶
        stool(M, 21.5, LANE + .45, .1)
        for i in range(3): M.tube('black', [(13 + i * .2, y - .02, .30 + i * .1), (15.5, y - .02, .20 + i * .06), (18, y - .02, .34 + i * .05), (20.5, y - .02, .24 + i * .05), (23.9, y - .02, .40)], .009, 4)      # 牆上電線
    M.X = at(35.2, LANE - .30); M.stack('green_box', [(rect(-.35, .35, -.2, .2), 0), (rect(-.35, .35, -.2, .2), 1.35), (rect(-.40, .40, -.25, .25), 1.40)]); M.X = Matrix()

# ============ 洗石子柱護欄 (見「停車場岔路-向東」「長庚醫院(停車場)」) ============
def rail_fence(M, a, b, step=3.2):
    q = Q(); L = M.edge(a, b); n = max(1, round(L / step)); s = L / n; W = .46
    for i in range(n + 1):
        x = i * s; M.stack('aggregate', [(rect(x - W / 2, x + W / 2, -W / 2, W / 2), 0), (rect(x - W / 2, x + W / 2, -W / 2, W / 2), 1.22), (rect(x - W / 2 + .03, x + W / 2 - .03, -W / 2 + .03, W / 2 - .03), 1.25)])
        if q < 2:
            for u, v in ((-.052, .80), (.052, .80), (-.052, .91), (.052, .91)):
                M.box('orange', x + u - .046, x + u + .046, -W / 2 - .008, W / 2 + .008, v - .048, v + .048)
        if i == n: break
        u, v = x + W / 2, x + s - W / 2; M.box('aggregate', u, v, -.13, .13, 0, .50); M.box('concrete_dark', u, v, -.15, .15, .50, .55)
        for z in (.66, 1.08): M.box('rail_teal', u, v, -.025, .025, z - .025, z + .025)
        k = (round((v - u) / .14), round((v - u) / .28), 0)[q]
        for j in range(1, k): t = u + (v - u) * j / k; M.box('rail_teal', t - .010, t + .010, -.010, .010, .66, 1.08, 'td')
        for t in (u + .02, (u + v) / 2, v - .02): M.box('rail_teal', t - .02, t + .02, -.02, .02, .55, 1.08, 'td')
    M.X = Matrix()
FENCES = [((9.0, -108), (9.0, -46.5)), ((14.5, -40.0), (78, -40.0))]
def fences(M):
    for a, b in FENCES: rail_fence(M, a, b)
    for x, y in ((10.3, -42.2), (12.0, -42.4)):                                 # 路口白色 ㄇ 型車阻
        for o in (0, .38): M.tube('white', [(x, y + o, 0), (x, y + o, .72), (x + .06, y + o, .82), (x + .72, y + o, .82), (x + .78, y + o, .72), (x + .78, y + o, 0)], .038, 9)
def garden_lamp(M):
    """長庚側人行道的黑色庭園燈：車製底座、四片玻璃燈籠、鐘形燈帽"""
    q = Q(); M.tube('black', [(0, 0, 0), (0, 0, .03), (0, 0, .05), (0, 0, .20), (0, 0, .24), (0, 0, .28), (0, 0, .35)], .1, 16, rs=[.14, .14, .115, .095, .105, .07, .05]); M.tube('black', [(0, 0, .35), (0, 0, 2.86)], .045, 14, .036)
    M.tube('black', [(0, 0, 2.84), (0, 0, 2.90), (0, 0, 2.94), (0, 0, 3.0), (0, 0, 3.03), (0, 0, 3.06)], .1, 14, rs=[.038, .055, .040, .07, .13, .14]); M.tube('paper', [(0, 0, 3.06), (0, 0, 3.38)], .095, 10, .14); M.tube('black', [(0, 0, 3.37), (0, 0, 3.40), (0, 0, 3.46), (0, 0, 3.53), (0, 0, 3.56), (0, 0, 3.60), (0, 0, 3.64)], .1, 14, rs=[.20, .215, .15, .05, .025, .035, .008])
    if q: return
    for a in range(6): t = a * pi / 3; M.tube('black', [(.100 * cos(t), .100 * sin(t), 3.05), (.146 * cos(t), .146 * sin(t), 3.39)], .008, 6); M.tube('steel', [(.12 * cos(t), .12 * sin(t), .02), (.12 * cos(t), .12 * sin(t), .055)], .010, 6)
    for z in (.9, 1.6, 2.3): M.tube('black', [(0, 0, z), (0, 0, z + .03)], .052, 14)
def street_lamp(M):
    """路燈，燈臂朝 -Y；燈頭為扁橢圓殼（見「公園路(往東)」右上）"""
    q = Q(); M.cyl('concrete', 0, 0, 0, .22, .18, seg=12); M.tube('steel', [(0, 0, .2), (0, 0, 2.2), (0, 0, 6.4)] + cat([(0, 0, 6.4), (0, -.12, 7.1), (0, -.5, 7.75), (0, -1.1, 8.15), (0, -2.0, 8.32)], 4)[1:], .085, 12, .045)
    P = cat([(-1.92, 8.32, .05, .045), (-2.05, 8.335, .10, .065), (-2.30, 8.345, .145, .075), (-2.52, 8.340, .125, .062), (-2.66, 8.328, .05, .030)], 3); n = (20, 12, 6)[q]
    ring = [[(w * cos(t), y, z + h * sin(t) * (1 if sin(t) > 0 else .55)) for t in (2 * pi * i / n for i in range(n + 1))] for y, z, w, h in P]; surf(M, 'pl_silver', ring); M.face('pl_silver', ring[0][:-1][::-1]); M.face('pl_silver', ring[-1][:-1])
    M.stack('lamp', [(rect(-.085, .085, -2.54, -2.14, .04), 8.293), (rect(-.095, .095, -2.56, -2.12, .04), 8.315)]); M.box('steel', -.07, .07, .06, .10, .6, 1.0)
    if q: return
    M.cyl('steel', 0, 0, .22, .245, .17); [M.tube('steel_dark', [(.135 * cos(t), .135 * sin(t), .24), (.135 * cos(t), .135 * sin(t), .285)], .013, 6) for t in (a * pi / 3 for a in range(6))]
    for z in (2.2, 4.4, 6.35): M.tube('steel', [(0, 0, z), (0, 0, z + .05)], .088, 14)
    M.box('steel_dark', -.065, .065, .10, .106, .61, .99); M.tube('steel', [(0, .104, .95), (0, .112, .95)], .012, 8); [M.tube('steel_dark', [(-.05 + k * .05, -2.62, 8.41), (-.05 + k * .05, -2.2, 8.425)], .006, 5) for k in range(3)]
def tree_brace(M):
    for i in range(3):
        a = 2 * pi * i / 3 + .4; p, q_ = V((1.0 * cos(a), 1.0 * sin(a), 0)), V((-.12 * cos(a), -.12 * sin(a), 1.75)); M.tube('wood', [p.lerp(q_, k / 4) + V((.006 * sin(k * 2.1 + i), .006 * cos(k * 1.7), 0)) for k in range(5)], .037, 7, .030)
    if Q() == 0:
        for z in (1.50, 1.525, 1.55, 1.575): M.tube('straw', [((.095 + .012 * cos(3 * t)) * cos(t), (.095 + .012 * cos(3 * t)) * sin(t), z) for t in (2 * pi * k / 24 for k in range(25))], .011, 5, cap=False)          # 綁樹的草繩

# ============ 長庚醫院停車場 ============
GX0, GX1, GY0, GY1, GR = 21, 66, -108, -46, 20
def garage(M):
    """東南角大圓弧包垂直格柵；東面為米色磚帶、橘柱與弧形花台；南面西端是白色波浪陽台"""
    q = Q(); F, fh = 6, 3.3; H = F * fh; n = (28, 16, 8)[q]; arc = [(GX0 + GR + GR * cos(radians(90 + 90 * i / n)), GY1 - GR + GR * sin(radians(90 + 90 * i / n))) for i in range(n + 1)]; P = [(GX0, GY0), (GX1, GY0), (GX1, GY1)] + arc
    M.stack('black', [(off(P, -6.5), -1), (off(P, -6.5), H)], False); M.stack('concrete_dark', [(off(P, -.5), H - .3), (off(P, -.5), H + .1)])
    for f in range(F): z = f * fh; M.stack('concrete_dark', [(off(P, -.45), z - .32), (off(P, -.45), z)])
    # 東面 (臨路)：由南往北
    L = M.edge((GX0, GY1 - GR), (GX0, GY0)); nb = 5; bw = (L - 1.6) / nb; M.stack('aggregate', [(rect(-.2, 1.5, -1.0, 1.2), -1), (rect(-.2, 1.5, -.75, 1.2), H + .7)])
    for f in range(1, F + 1):
        z = f * fh; top = f == F; M.box('garage_tile', 1.5, L, -.35, 0, z - .55, z + (1.35 if top else .95)); M.box('concrete', 1.5, L, -.42, .02, z + (1.35 if top else .95), z + (1.47 if top else 1.03))
        if top: M.box('ward_brown', -1, L + .8, -.95, .2, z + 1.47, z + 1.66)
        else:
            if q < 2: M.tube('steel', [(1.5, -.2, z + 1.16), (L, -.2, z + 1.16)], .025, 5); M.tube('red', [(1.5, .9, z - .75), (L, .9, z - .75)], .03, 5)
            for i in range(nb): x = 1.5 + (i + .22 + .12 * (f % 2)) * bw; k = (10, 6, 3)[q]; A = [(x + 3.0 * t / k, -.35 - .85 * sin(pi * t / k) ** .6) for t in range(k + 1)]; M.stack('garage_tile', [(A, z - .10), (A, z + .78)])
    for i in range(nb + 1):
        x = 1.9 + i * (bw - .1)
        for f in range(F): z = f * fh; M.box('garage_col' if f or i % 2 == 0 else 'concrete', x - .42, x + .42, .30, 1.1, z, z + fh - .3, 'td')
    if q < 2:
        for f in range(F):
            for i in range(nb * 2): x = 3 + i * bw / 2; M.box('lamp', x, x + 1.5, 2.4, 2.5, f * fh + 2.86, f * fh + 2.92)
    M.box('garage_tile', 1.5, 26, -.25, 0, -1, .95); M.box('aggregate', 1.0, 27, -1.6, -.25, -1, .32); M.box('ward_brown', 4, L - .05, -2.6, -.05, 3.02, 3.42); M.box('concrete', 3.9, L + .1, -2.7, -.05, 3.42, 3.52)
    X0 = M.X; T = lambda x, y, z: X0 @ V((x, y, z)); sign(M, 'garage_name', (17.5, -2.72, 3.98), NORTH, 7.0, .93, 'slab_dark', .1)
    M.box('concrete', 29.4, 33.6, -4.4, -2.7, -1, .15); M.box('garage_tile', 29.6, 33.4, -4.2, -2.8, .15, 1.0); M.box('glass_blue', 29.65, 33.35, -4.15, -2.85, 1.0, 2.5); M.box('slab_dark', 29.2, 33.8, -4.6, -2.5, 2.5, 2.66); sign(M, 'garage_dir', (31.5, -4.62, 2.95), NORTH, 3.8, .60, 'slab_dark', .06)
    for x in (30.9, 32.2): M.box('white', x - .03, x + .03, -4.17, -2.83, 1.0, 2.5, 'td')
    for x in (34.8, 37.6): M.box('yellow', x - .15, x + .15, -3.4, -3.0, -1, 1.1); M.box('red', x + .1, x + 2.6, -3.24, -3.16, .95, 1.03)
    M.X = Matrix()
    for a, b in (((GX0, GY0), (GX1, GY0)), ((GX1, GY0), (GX1, GY1))):           # 看不到的北、西兩面只留樓板帶
        L = M.edge(a, b)
        for f in range(1, F + 1): M.box('garage_tile', 0, L, -.3, 0, f * fh - .5, f * fh + .95)
    M.X = Matrix()
    # 圓弧與南面的垂直格柵
    line = [(57.5, GY1)] + arc; O = [V(p) for p in line]; st = (.44, .62, 1.3)[q]; cnt = 0
    C = V((GX0 + GR, GY1 - GR)); out = lambda p: V((0, 1)) if p.x > C.x else (p - C).normalized()
    for a, b in zip(O, O[1:]):
        for z0, z1, d, m in [(f * fh - .30, f * fh + .55, .10, 'garage_tile') for f in range(1, F)] + [(H - .3, H + .45, .62, 'fin_warm'), (-1, .55, .75, 'aggregate')] + [(f * fh + 1.9, f * fh + 2.0, .34, 'fin_warm') for f in range(F)]:
            na, nb_ = out(a) * d, out(b) * d; A, B = a + na, b + nb_; M.face(m, [(*B, z0), (*A, z0), (*A, z1), (*B, z1)], smooth=True); i0, i1 = a + na * .2, b + nb_ * .2; M.face(m, [(*B, z1), (*A, z1), (*i0, z1), (*i1, z1)])
    acc = 0
    for a, b in zip(O, O[1:]):
        L = (b - a).length; e = (b - a) / L
        while acc < L:
            p = a + e * acc; n_ = out(p); t = V((-n_.y, n_.x)); M.X = Matrix(((t.x, n_.x, 0, p.x), (t.y, n_.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1))); w = .055 if q < 2 else .16; M.box('fin_warm', -w, w, .36, .66, .5, H + .3, 'td'); acc += st
        acc -= L
    M.X = Matrix(); M.stack('ward_brown', [(ccw([(p.x + out(p).x * .8, p.y + out(p).y * .8) for p in O] + [(C.x, C.y), (57.5, C.y)]), H + .3), (ccw([(p.x + out(p).x * .8, p.y + out(p).y * .8) for p in O] + [(C.x, C.y), (57.5, C.y)]), H + .5)])
    k = (18, 9, 5)[q]                                                           # 白色波浪陽台
    for f in range(1, F + 1): z = f * fh; W = [(57.6 + 8.4 * i / k, GY1 + 1.5 + .95 * sin(2 * pi * i / k + f * .5)) for i in range(k + 1)]; M.stack('white_clean', [(ccw(W + [(66, GY1 - 1), (57.6, GY1 - 1)]), z - .45), (ccw(W + [(66, GY1 - 1), (57.6, GY1 - 1)]), z + .95)])

# ============ 到不了的指標建築：只做一級 ============
def landmark(name, fn, lift=0):
    S.Q = 1; random.seed(zlib.crc32(name.encode())); M = Mesh(name, 'Surroundings', lift); fn(M); M.X = Matrix(); M.done(); S.Q = 0
def pane(M, x0, x1, z0, z1, y=-.03, m=None): M.face(m or ('win_lit' if R(0, 1) < .3 else 'win_dark'), [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
def hospital_white(M):
    """長庚兒童大樓：白牆、水平分割縫、成組橫窗 (見「公園路(向南)」「往北」「停車場岔路-向東」)"""
    P = rect(-104, -20, -150, -84); H = 45; fh = 3.9; M.stack('white_clean', [(P, -4), (P, H)]); M.stack('white_clean', [(off(P, .25), H), (off(P, .25), H + 1.1), (off(P, -.3), H + 1.1)])
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4])
        for f in range(1, 11):
            z = f * fh; M.box('ward_grey', 0, L, -.012, 0, z + 2.75, z + 2.83)
            if e in (0, 2):                                                     # 北、南面：每組九片小窗加窗台板
                n = int(L // 7.4); g0, g1 = (0, n) if e == 0 else (1, n - 1)
                for i in range(g0, g1): x = 1.2 + i * L / n; pane(M, x, x + 5.6, z + .9, z + 1.95); [M.box('white_clean', x + j * .7 - .05, x + j * .7 + .05, -.09, 0, z + .9, z + 1.95, 'td') for j in range(9)]; M.box('white_clean', x - .3, x + 5.9, -.55, 0, z + .35, z + .62)
            else:                                                               # 東、西端牆只有兩道窄窗
                for x, w in ((L * .20, 5.0), (L * .62, 7.0)): pane(M, x, x + w, z + 1.0, z + 1.9); [M.box('white_clean', x + w * j / 5 - .06, x + w * j / 5 + .06, -.08, 0, z + 1.0, z + 1.9, 'td') for j in range(1, 5)]
        if e in (0, 2): pane(M, 2, L - 2, .6, 3.0, m='win_dark'); M.box('white_clean', 0, L, -1.6, 0, 3.3, 3.8)
    M.X = Matrix()
    L = M.edge(P[0], P[1])
    for i, ch in enumerate('長庚醫院'): text(M, 'letter_plum', ch, 3.6, M_face(20 + i * 14, -.3, H - 1.0), .12)
    M.X = Matrix(); M.box('white_clean', -92, -66, -132, -104, H, H + 5); M.box('white_clean', -40, -28, -118, -108, H, H + 4)
    for x, y in ((-88, -92), (-80, -92), (-34, -90), (-26, -90)): M.cyl('steel', x, y, H + 1.4, H + 4.2, 1.7, seg=14); M.box('steel_dark', x - 1.5, x + 1.5, y - 1.5, y + 1.5, H, H + 1.4)
    for x0, x1, h, y1 in ((-150, -112, 34, -92), (-205, -158, 27, -108)):                      # 東側階梯狀的院區大樓
        B = rect(x0, x1, -146, y1); M.lift = Tn.level(x0, x1, -146, y1); M.stack('white_clean', [(B, -5), (B, h)]); M.box('white_clean', x0 + 8, x0 + 20, -130, -112, h, h + 5)
        for e in range(4):
            L = M.edge(B[e], B[(e + 1) % 4])
            for f in range(1, int(h // fh)):
                for i in range(int(L // 9)): x = 2 + i * 9; pane(M, x, x + 6, f * fh + .9, f * fh + 1.9)
        M.X = Matrix()
def M_face(x, y, z): return Matrix(((1, 0, 0, x), (0, 0, -1, y), (0, 1, 0, z), (0, 0, 0, 1)))          # 文字貼在局部 XZ 立面、朝 -Y
def hospital_ward(M):
    """護理站病房大樓：米色牆、交錯的褐色窗台、藍玻璃直帶、深色裙樓 (見「公園路(往西)」「往西-中段」)"""
    A, B = V((48, -150)), V((152, -52)); d = (B - A).normalized(); n = V((-d.y, d.x)) * 13; P = [tuple(p) for p in (A - n, B - n, B + n, A + n)]; H = 42.5; fh = 3.45; M.stack('ward_beige', [(P, -4), (P, H)]); M.stack('alu', [(off(P, .15), H), (off(P, .15), H + .9), (off(P, 0), H + .9)], False)
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4])
        if e % 2:                                                               # 兩端：灰牆中央一道帷幕玻璃
            M.box('ward_grey', 0, L, -.35, 0, 0, H + .4, 'b'); a, b = L * .30, L * .62; pane(M, a, b, 8, H - .5, -.37, 'glass_blue')
            for f in range(3, 12): M.box('garage_tile', a, b, -.62, -.35, f * fh + .4, f * fh + .95)
            for i in range(1, 6): x = mix(a, b, i / 6); M.box('white', x - .05, x + .05, -.45, -.35, 8, H - .5, 'td')
            continue
        bays = round(L / 4.7); w = L / bays; strip = (round(bays * .30), round(bays * .72))
        for i in range(bays):
            x = i * w
            if i in strip:
                pane(M, x, x + w, 9, H, -.25, 'glass_blue'); [M.box('white', x + w * j / 3 - .05, x + w * j / 3 + .05, -.34, -.25, 9, H, 'td') for j in range(4)]; [M.box('white', x, x + w, -.34, -.25, z * fh, z * fh + .1) for z in range(3, 13)]; continue
            for f in range(3, 12):
                z = f * fh - .6; pane(M, x + .55, x + w - .55, z + 1.0, z + 2.45, -.05); M.box('white', x + w / 2 - .05, x + w / 2 + .05, -.12, -.04, z + 1.0, z + 2.45, 'td'); M.box('white', x + .45, x + w - .45, -.14, -.02, z + 2.42, z + 2.52)
                if (i + f) % 2: M.box('ward_brown', x + .15, x + w - .15, -.75, 0, z - .15, z + .98, 'b'); M.box('ward_beige', x + .10, x + w - .10, -.80, 0, z + .98, z + 1.08, 'b')
            M.box('ward_beige', x - .22, x + .22, -.45, 0, 9, H, 'b')
        pane(M, 0, L, .4, 8.4, -.05, 'win_dark'); M.box('ward_grey', -.2, L + .2, -.9, 0, 8.4, 9.3, 'b')
        for i in range(int(L / 1.5)): M.box('ward_grey', i * 1.5, i * 1.5 + .35, -.6, 0, -3, 8.4, 'tdb')
    M.X = Matrix(); c = (A + B) / 2; M.X = at(c.x, c.y, H, math.atan2(d.y, d.x)); M.box('ward_grey', -30, -18, -7, 7, 0, 4.5); M.box('ward_grey', 24, 34, -6, 6, 0, 4); [M.cyl('steel', x, 0, 0, 3, 1.5, seg=12) for x in (-10, -5, 12)]
def skybridge(M):
    """跨越院區道路的桁架空橋"""
    x0, x1, y0, y1, z0, z1 = -20.3, 20.8, -105, -101, 7.6, 11.4; M.box('ward_grey', x0, x1, y0, y1, z0 - .5, z0); M.box('ward_grey', x0, x1, y0 - .3, y1 + .3, z1, z1 + .35); M.box('win_dark', x0, x1, y0 + .25, y1 - .25, z0 + .9, z1 - .5)
    n = 9
    for y in (y0, y1):
        for i in range(n):
            a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); M.tube('ward_brown', [(a, y, z0 if i % 2 else z1), (b, y, z1 if i % 2 else z0)], .17, 6); M.box('ward_brown', a - .12, a + .12, y - .12, y + .12, z0, z1)
    for y in (y0 + .4, y1 - .4): M.tube('concrete', [(10.6, y, -.4), (18.5, y, z0 - .3)], .42, 9); M.cyl('concrete', 19.4, y, -1, z0 - .3, .5, seg=10); M.cyl('concrete', -9.5, y, -1, z0 - .3, .5, seg=10)
def csu(M):
    """正修科技大學主樓 (見「往西-尾段」)：弧形立面、白色格框、九道筒形屋頂、左側圓塔、金字校名"""
    C = V((302, -32)); RR = 40; pt = lambda a, r=RR: tuple(C + V((cos(radians(a)), sin(radians(a)))) * r); n = 9; A0, A1 = 143, 221; ang = [mix(A0, A1, i / n) for i in range(n + 1)]
    body = [pt(a, RR - 5) for a in ang] + [pt(A1, 14), pt(A0, 14)]; M.stack('csu_grey', [(ccw(body), -4), (ccw(body), 31)])
    for i in range(n):
        L = M.edge(pt(ang[i]), pt(ang[i + 1])); M.box('csu_light', -.05, L + .05, 0, 5, 24.6, 29.6); M.box('black', -.05, L + .05, .8, 5, 29.6, 30.5); M.box('csu_light', -.05, L + .05, -.3, 5, 30.5, 32.2); pane(M, .4, L - .4, 27.9, 28.6, -.03, 'win_dark') if i not in (2, 3, 4, 5) else None
        for f in range(7): pane(M, .5, L / 2 - .2, f * 3.5 + 1, f * 3.5 + 2.8, 4.2); pane(M, L / 2 + .2, L - .5, f * 3.5 + 1, f * 3.5 + 2.8, 4.2); M.box('csu_light', 0, L, 3.7, 4.3, f * 3.5 + .1, f * 3.5 + .5)
        if 1 <= i <= 7:                                                         # 白色格框
            M.box('white_clean', -.45, .45, -.5, .6, -4, 24.6)
            if i == 7: M.box('white_clean', L - .45, L + .45, -.5, .6, 0, 24.6)
            M.box('white_clean', L / 2 - .25, L / 2 + .25, -.2, .4, 0, 24.6)
            for z in (5.4, 11.6, 17.8, 23.9): M.box('white_clean', 0, L, -.45, .5, z, z + .85)
        r = L / 2; k = 9; arch = [(L / 2 - r * cos(pi * j / k), 32.2 + r * .92 * sin(pi * j / k)) for j in range(k + 1)]; inn = [(L / 2 - (r - .5) * cos(pi * j / k), 32.2 + (r - .5) * .92 * sin(pi * j / k)) for j in range(k + 1)]
        M.face('csu_grey', [(x, .5, z) for x, z in reversed(inn)][::-1][::-1]); M.face('csu_grey', [(x, .5, z) for x, z in inn])
        for (a, b), (c, d_), (e, f_), (g, h) in zip(arch, arch[1:], inn, inn[1:]): M.face('csu_light', [(a, -1, b), (e, -1, f_), (g, -1, h), (c, -1, d_)]); M.face('csu_light', [(a, -1, b), (c, -1, d_), (c, 9, d_), (a, 9, b)], smooth=True); M.face('csu_light', [(e, -1, f_), (e, .5, f_), (g, .5, h), (g, -1, h)], smooth=True)
    s = radians(1) * RR; M.X = Matrix()                                         # 校名沿弧面逐字排列
    def on(a, z, size, body_, ext=.12): u = radians(a); o = V((cos(u), sin(u), 0)); r = V((-o.y, o.x, 0)); p = V((*pt(a, RR + .22), z)); text(M, 'gold', body_, size, Matrix(((r.x, 0, o.x, p.x), (r.y, 0, o.y, p.y), (0, 1, 0, p.z), (0, 0, 0, 1))), ext)
    for i, ch in enumerate('正修科技大學'): on(178.5 + i * 4.0, 27.6, 2.7, ch)
    for i, ch in enumerate('CHENG SHIU UNIVERSITY'): on(177.6 + i * 1.08, 25.6, .95, ch, .05) if ch != ' ' else None
    a = 172.6; o = V((cos(radians(a)), sin(radians(a)), 0)); r = V((-o.y, o.x, 0)); p = V((*pt(a, RR + .3), 27.2)); ring = lambda q, w, a0, a1, c=(0, 0): M.tube('gold', [p + r * (c[0] + q * cos(t)) + V((0, 0, c[1] + q * sin(t))) for t in (mix(a0, a1, j / 14) for j in range(15))], w, 6); ring(1.35, .28, .9, 5.6); ring(.62, .24, -1.2, 3.4, (.35, -.35)); M.tube('gold', [p + V((0, 0, 1.2)), p + r * .5 + V((0, 0, 2.3))], .22, 6, .05)
    c = V(pt(137.5, 35)); circ = lambda r_, k=22: [(c.x + r_ * cos(2 * pi * j / k), c.y + r_ * sin(2 * pi * j / k)) for j in range(k)]; T = circ(10.5)
    M.stack('csu_grey', [(T, -4), (T, 34.5)]); M.stack('black', [(circ(10.62), -4), (circ(10.62), 7.2)]); M.stack('csu_light', [(circ(10.75), 34.5), (circ(10.75), 35.1)])
    for j in range(22):
        L = M.edge(T[j], T[(j + 1) % 22]); mid = (V(T[j]) + V(T[(j + 1) % 22])) / 2 - c
        if mid.x > 5: continue
        for z in (9.5, 13.6): pane(M, 0, L, z, z + 1.6, -.04, 'glass_blue'); M.box('csu_light', 0, L, -.3, 0, z - .5, z - .1); M.box('csu_light', L / 2 - .06, L / 2 + .06, -.1, 0, z, z + 1.6, 'td')
        if j % 3 != 2: [pane(M, .5, L - .5, z, z + 2.5, -.04, 'win_dark') for z in (18.2, 21.8, 25.4, 29.4)]; [M.box('csu_light', .4, L - .4, -.12, 0, z - .2, z) for z in (18.2, 21.8, 25.4, 29.4)]
    M.X = Matrix(); M.stack('csu_grey', [(rect(c.x - 3, c.x + 16, c.y + 2, c.y + 12), -4), (rect(c.x - 3, c.x + 16, c.y + 2, c.y + 12), 38.5)])
    c = V(pt(226, 37))
    for f in range(10): z = f * 3.5; D = circ(5.6, 16); M.stack('csu_light', [(D, z + 2.4), (D, z + 3.6)]); E = circ(4.6, 12); M.stack('win_dark', [(E, z), (E, z + 2.4)], False)
def block(M, x0, x1, y0, y1, h, m, fl=3.7, step=4.4, ledge='white_clean'):
    """遠景校舍：窗格加樓板線"""
    P = rect(x0, x1, y0, y1); M.lift = Tn.level(x0, x1, y0, y1); M.stack(m, [(P, -7), (P, h)]); M.stack(ledge, [(off(P, .4), h), (off(P, .4), h + .9)])
    for e in range(4):
        L = M.edge(P[e], P[(e + 1) % 4]); n = int(L // step)
        for f in range(int(h // fl)):
            z = f * fl + .9; M.box(ledge, 0, L, -.35, 0, z - .55, z - .25)
            for i in range(n): x = (i + .5) * L / n; pane(M, x - 1.4, x + 1.4, z, z + 1.8); M.box(ledge, x - .05, x + .05, -.09, 0, z, z + 1.8, 'td')
    M.X = Matrix()
def far_west(M):
    """公園路尾段：正修舊校舍、國際教育圍板、大排護欄、天橋形遠樓"""
    block(M, 206, 244, 10, 26, 19, 'white_wall'); block(M, 208, 232, 34, 48, 15, 'white_wall'); block(M, 262, 300, 22, 48, 30, 'white_wall'); block(M, 250, 292, -132, -96, 20, 'white_wall')
    M.lift = lambda x, y: Tn.H(x, -3.6)
    sign(M, 'intl', (150, -3.4, 1.75), NORTH, 24, 2.35, 'white', .06); [M.box('steel', 138.2 + i * 2.62 - .05, 138.2 + i * 2.62 + .05, -3.34, -3.24, 0, 2.95) for i in range(10)]
    M.lift, M.cut = Tn.H, 'xy'
    for i in range(34): M.face('paint_white', [(138 + i * .72, -10.4, .115), (138.36 + i * .72, -10.4, .115), (138.36 + i * .72, -8.2, .115), (138 + i * .72, -8.2, .115)])
    M.face('paint_green', [(136, -12.9, .016), (190, -12.9, .016), (190, -11.1, .016), (136, -11.1, .016)])
    M.lift, M.cut = lambda x, y: Tn.H(x, -27), 'x'; M.box('concrete', 158, 196, -28.2, -27.8, -.3, 1.0)                                     # 橋上矮牆：路北、路南
    M.lift = lambda x, y: Tn.H(x, -3.6); M.box('concrete', 172, 196, -3.32, -2.92, -.3, 1.0); M.lift, M.cut = 0, None; (c0, c1), b, t = Tn.CANAL, Tn.BED - .3, .25
    for x0, x1, y0, y1, z in ((c0 - .4, c0, -162.4, -28.2, t), (c1, c1 + .4, -162.4, -28.2, t), (c0, c1, -162.4, -162, t), (c0 - .4, c1 + .4, -28.2, -27.82, -1.1), (174, 194, -3.3, -2.94, -1.1)): M.box('concrete', x0, x1, y0, y1, b, z)      # 大排溝壁與橋台
    x = c1 + .2                                                                 # 對岸溝頂的橘色護欄（見「往西-尾段」右側）
    for i in range(64): M.box('garage_col', x - .05, x + .05, -29.05 - i * .75, -28.95 - i * .75, t, t + 1.25, 'd')
    for z in (.35, 1.05): M.box('garage_col', x - .07, x + .07, -76.6, -28.6, t + z, t + z + .14)
def build_landmarks():
    for n, f, h in (('Hospital_White', hospital_white, Tn.LEVEL['white']), ('Hospital_Ward', hospital_ward, Tn.LEVEL['ward']), ('Skybridge', skybridge, Tn.zN(-103)), ('Landmark_CSU', csu, Tn.zZ(-32)), ('Landmark_West', far_west, 0)): landmark(n, f, h)

# ============ 擺放 ============
def build_near():
    """能走近的物件：模型、擺放與碰撞範圍"""
    H = Tn.H; lods('Shelter', bus_stop, 'Props', .006, lift=H(-26.5, -8.8)); lods('StreetCorner', corner, 'Props', .006, lift=H); lods('PosterWall', poster_wall, 'Surroundings', .008, lift=lambda x, y: H(x, -3.6), cut='x'); lods('StreetSigns', street_signs, 'Props', 0, levels=2, lift=H); lods('TaxiStand', taxi_stand, 'Props', .006); lods('Fence', fences, 'Surroundings', 0, lift=H); lods('Garage', garage, 'Surroundings', 0, lift=Tn.LEVEL['garage'])
    solid(-29.6, -28.9, -10.2, -7.4); solid(-27.8, -23.6, -8.75, -7.8); solid(-22.4, -21.2, -9.6, -8.9); solid(24.3, 28.8, -32.75, -31.3); solid(12.6, 78.6, LANE - .2, LANE + .2); solid(14.0, 16.2, -33.0, -31.4); solid(34.8, 35.6, -31.8, -31.3); solid(GX0 - .8, GX1, GY0, GY1 + 1); solid(13.9, 78, -40.3, -39.7)
    for a, b in FENCES[:1]: solid(a[0] - .25, a[0] + .25, a[1], b[1])
    for k, (m, h, o) in enumerate((('sc_black', None, {}), ('sc_white', 'pl_silver', {}), ('sc_grey', None, dict(topbox=True)), ('sc_navy', 'white_clean', {}), ('sc_red', None, dict(basket=True)))): proto(f'Scooter_{k}', scooter(m, h, **o), 0)       # 顏色比例依「往西-中段」：黑、深藍為主
    proto('GardenLamp', garden_lamp, .004); proto('StreetLamp', street_lamp, .006); proto('TreeBrace', tree_brace, 0)
def place_near():
    random.seed(77); up, dn = -pi / 2, pi / 2                                   # 車頭朝北 / 朝南
    for x in (-40.9, -41.8, -43.0, -43.9, -44.8, -46.7, -47.7): park_scooter(x, -11.55, dn if x < -46 else up)
    park_scooter(-15.6, -1.0, .9, .02); park_scooter(29.65, -32.45, 2.7); park_scooter(17.3, -28.9, 2.6, .012); park_scooter(21.8, -28.7, 2.9, .012); park_scooter(-37.0, -6.1, up, .10)
    for i in range(27): park_scooter(41 + i * .80, -32.45, up if i % 6 else dn)
    for i in range(74):
        if i % 11 != 7: park_scooter(80 + i * .76, -26.1 + R(-.1, .1), up + .25, .004, False)
    for i in range(40): park_scooter(81 + i * .95, -41 + R(-.2, .2), dn, .10, False)
    solid(79, 200, -46, -26)
    for x, y in ((14.0, -52), (14.0, -64), (14.0, -76), (14.0, -88), (26, -42.4), (42, -42.4), (58, -42.4)): put('GardenLamp', x, y, .0, 0)
    for x, y, r in ((23, -30.4, pi), (57, -30.4, pi), (91, -30.4, pi), (-34, -28.6, pi), (-68, -28.6, pi), (-102, -28.6, pi), (6.2, -58, -pi / 2), (6.2, -92, -pi / 2)): put('StreetLamp', x, y, .05, r)

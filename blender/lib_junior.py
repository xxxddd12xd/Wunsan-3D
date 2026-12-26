"""國中部大樓：三層樓、外廊朝公園路的中式校舍。座標同 2_build_scene.py，z=0 為 LEVEL['west'] 減 .9 的設計基準。
依「正門(國中部放大).jpg」（東北角：每層綠色琉璃瓦小簷、六角鏤空石欄板與蓮苞望柱、暗紅圓柱與雀替、東山牆書法）、
「公園路(往西-國中部建築放大).jpg」（外廊、六角涼亭、暗紅花台矮牆）、「空拍圖(門口處放大).jpg」（東段粉褐、西段淺綠屋頂，中央攢尖頂與往南的連廊）。
標準開間做成樣板重複擺放（WestBay、WestEnd、WestBack），每一間都能有完整細節；山牆、屋頂、中央樓梯間在 Building_West。
進深 8.5 m（不含走廊）由空拍圖的屋頂深度 12.7 m 扣除走廊與出簷得到，與教室照片的比例相符。BLOCKS 列出教室（真室內，見 lib_class.py），其餘窗後是實心。
東端頭的走廊、山牆上的冷氣與鐵窗、課表牌依「國中部大樓(老榕樹).jpg」；山牆前的榕樹、長椅與車棚見 lib_banyan.py。
看不到的部分（南面、西山牆、中央樓梯間正面）依同一套語彙推估；山牆書法被樹幹與樹葉擋住，只照看得到的筆畫描形，不是可讀的字。"""
from lib_mesh import *; import lib_street as St, lib_class as Cl; from lib_campus import window, pipe, handrail
X0, X1, Y0, Y1 = 19, 112, 29, 37.5; NB = 23; BW = (X1 - X0) / NB; B0, FH, NF = 1.0, 3.5, 3; TOP = B0 + FH * NF; COR = 2.2      # 開間、樓層、外廊深
TW = (10, 13); TX0, TX1 = X0 + TW[0] * BW, X0 + TW[1] * BW; TY = 25.9                                                            # 中央樓梯間佔的開間與正面位置
BLOCKS = ((2, 4), (13, 4))                                                                         # 教室：(由東數第幾個開間起, 連續幾間)，每間佔兩個開間，三層都做；端部房間、樓梯間與剩下的單一開間（1、21）不是教室
ROOMS = [(f, i + 2 * k) for f in range(NF) for i, n in BLOCKS for k in range(n)]
FLATS = (('bracket', (.030, .034, .030), .7, 0), ('stone_rail', (.47, .47, .44), .85, 0), ('stone_post', (.30, .31, .31), .85, 0), ('dado_green', (.016, .085, .048), .55, 0), ('red_paper', (.52, .025, .040), .8, 0), ('wood_tan', (.36, .22, .10), .75, 0), ('door_dark', (.17, .085, .030), .7, 0), ('pole_green', (.27, .36, .27), .6, 0))
Q = lambda: S.Q
def materials():
    for n in ('roof_brown', 'roof_sage'): mat(n, n + '.jpg', scale=1)                                     # 東段粉褐、西段淺綠（空拍圖）
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 構件（局部座標：x 沿立面、y 朝內、z 上） ============
def hexes(M, x0, x1, z0, z1, c, y0, y1, r=.165, m='stone_rail'):
    """開六角孔的石欄板：前後兩面圍著孔分格，孔內側有厚度。c = 孔心 x 清單（由左到右）"""
    zc = (z0 + z1) / 2
    if Q() == 2:
        for y, s in ((y0, 1), (y1, -1)): M.face(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)][::s]); [M.face('black', [(x + r * cos(pi * k / 3), y - .004 * s, zc + r * sin(pi * k / 3)) for k in range(6)][::s]) for x in c]
        return
    e = [x0] + [(a + b) / 2 for a, b in zip(c, c[1:])] + [x1]
    for x, a, b in zip(c, e, e[1:]):
        H = [(x + r * cos(pi * k / 3), zc + r * sin(pi * k / 3)) for k in range(6)]; O = [(b, zc), (b, z1), (a, z1), (a, zc), (a, z0), (b, z0)]                      # 孔的六個角各對到外框一點
        for k in range(6):
            j = (k + 1) % 6; q = [H[k], O[k], O[j], H[j]]
            for y, s in ((y0, -1), (y1, 1)): M.face(m, [(u, y, v) for u, v in (q if s < 0 else q[::-1])])
            M.face(m, [(H[k][0], y0, H[k][1]), (H[j][0], y0, H[j][1]), (H[j][0], y1, H[j][1]), (H[k][0], y1, H[k][1])])
            if Q() == 0:                                                                                     # 孔緣凸線
                R2 = [(x + (r + .022) * cos(pi * t / 3), zc + (r + .022) * sin(pi * t / 3)) for t in (k, k + 1)]; M.face(m, [(*H[k][:1], y0 - .012, H[k][1]), (R2[0][0], y0 - .012, R2[0][1]), (R2[1][0], y0 - .012, R2[1][1]), (H[j][0], y0 - .012, H[j][1])]); M.face(m, [(R2[0][0], y0 - .012, R2[0][1]), (R2[0][0], y0, R2[0][1]), (R2[1][0], y0, R2[1][1]), (R2[1][0], y0 - .012, R2[1][1])]); M.face(m, [(H[j][0], y0 - .012, H[j][1]), (H[j][0], y0, H[j][1]), (H[k][0], y0, H[k][1]), (H[k][0], y0 - .012, H[k][1])])
def newel(M, x, y, z, h=1.28, w=.095):
    """望柱：方身、收頸、蓮苞柱頭"""
    M.box('stone_post', x - w, x + w, y - w, y + w, z, z + h - .24, 'd')
    if Q() == 2: M.box('stone_post', x - w * .7, x + w * .7, y - w * .7, y + w * .7, z + h - .24, z + h, 'd'); return
    P = [(.085, 0), (.060, .018), (.055, .035), (.085, .052), (.094, .09), (.090, .14), (.070, .185), (.040, .220), (.006, .240)] if Q() == 0 else [(.085, 0), (.055, .03), (.092, .09), (.070, .185), (.006, .24)]
    M.tube('stone_post', [(x, y, z + h - .24 + t) for _, t in P], .09, 8 if Q() == 0 else 6, rs=[r for r, _ in P], cap=False)
    if Q() == 0:
        for s in (-1, 1): M.box('stone_post', x - w * .6, x + w * .6, y + s * (w + .006) - .006, y + s * (w + .006) + .006, z + .16, z + h - .38)
def balustrade(M, x0, x1, y, z, n, rail=True, solid=0, ends=(1, 0)):
    """石欄：n 片欄板，每片兩個六角孔；solid = 左起幾片是實心疊石板；rail = 上方白鐵橫桿"""
    w = (x1 - x0) / n; T = .055
    for i in range(n + 1):
        if 0 < i < n or i == 0 and ends[0] or i == n and ends[1]: newel(M, x0 + i * w, y, z)
    for i in range(n):
        a, b = x0 + i * w + .09, x0 + (i + 1) * w - .09; M.box('stone_rail', a, b, y - T - .02, y + T + .02, z, z + .15, 'dlr'); M.box('stone_rail', a, b, y - T - .025, y + T + .025, z + .78, z + .89, 'lr')
        if i < solid:
            M.box('stone_rail', a, b, y - T, y + T, z + .15, z + .78, 'tdlr')
            if Q() == 0: [M.box('stone_rail', a + (b - a) * u + .008, a + (b - a) * v - .008, y - T - .014, y - T, z + .16 + j * .155, z + .16 + j * .155 + .145, 'b') for j in range(4) for u, v in (((0, .5), (.5, 1)) if j % 2 else ((0, .28), (.28, .74), (.74, 1)))]
        else: hexes(M, a, b, z + .15, z + .78, [mix(a, b, .27), mix(a, b, .73)], y - T, y + T)
        if Q() == 0: M.box('black', mix(a, b, .5) - .13, mix(a, b, .5) + .13, y - T - .023, y - T - .019, z + .045, z + .10, 'b')                      # 排水孔
        if rail and Q() < 2:
            for u in (.02, .5, .98): M.tube('white_clean', [(mix(a, b, u), y, z + .88), (mix(a, b, u), y, z + 1.06)], .014, 7, cap=False)
            M.tube('white_clean', [(a, y, z + 1.06), (b, y, z + 1.06)], .019, 8)
def eave(M, L, z, m0=0, m1=0, d=.78, h=.46, y=-2.3, m='roof_green'):
    """琉璃瓦小簷：由欄板腳往外下斜；m0、m1 = 轉角斜接時簷口多出的長度"""
    A = [(-m0, y - d, z - h), (L + m1, y - d, z - h), (L, y, z - .02), (0, y, z - .02)]; roof_face(M, A, .205, .066, True, .29, m); a, b, c, e = map(V, A); dn = V((0, 0, -.07))
    M.face('bracket', [b + dn, a + dn, V((0, y + .02, z - h + .02)), V((L, y + .02, z - h + .02))]); M.face('dado_green', [a + dn, b + dn, b, a])
    if Q() == 0:                                                                                             # 滴水：瓦溝前緣的尖葉形瓦
        n = max(1, int((b - a).length / .205)); w = (b - a).length / n
        for i in range(n + 1): x = -m0 + i * w; q = [(x - w * .36, .005), (x + w * .36, .005), (x + w * .25, -.055), (x, -.115), (x - w * .25, -.055)]; q = [(min(L + m1, max(-m0, u)), v) for u, v in q]; M.face(m, [(u, y - d - .008, z - h + v) for u, v in q[::-1]], [(.4 + u % .2, .1 + v) for u, v in q[::-1]])
def queti(M, x, y, z, s, w=.98, h=.52, axis='x', t=.05, m='bracket'):
    """雀替：柱頭兩側的曲線托木，s = 伸出方向"""
    P = [(0, 0), (1, 0), (.985, -.10), (.86, -.17), (.80, -.27), (.66, -.30), (.56, -.42), (.40, -.47), (.33, -.62), (.20, -.70), (.15, -.90), (0, -1)]; P = P if Q() < 2 else [P[0], P[1], P[4], P[8], P[11]]; F = [(x + s * u * w, z + v * h) if axis == 'x' else (y + s * u * w, z + v * h) for u, v in P]
    pt = (lambda p, o: (p[0], y + o, p[1])) if axis == 'x' else (lambda p, o: (x + o, p[0], p[1])); o = St.ccw(F); f = o if axis == 'x' else o[::-1]
    M.face(m, [pt(p, -t) for p in f]); M.face(m, [pt(p, t) for p in f[::-1]])
    if Q() < 2:
        for p, q in zip(f, f[1:] + f[:1]): M.face(m, [pt(q, -t), pt(p, -t), pt(p, t), pt(q, t)], smooth=True)
    if Q() == 0:                                                                                             # 浮雕捲草線
        for k in (.86, .66): C = [(x + s * u * w * k + (s * .03 if axis == 'x' else 0), z + v * h * k - .02) if axis == 'x' else (y + s * u * w * k, z + v * h * k - .02) for u, v in P[1:-1]]; [M.tube('dado_green', [pt(p, e) for p in C], .012, 5) for e in (-t - .004, t + .004)]
def column(M, x, z0, z1, y=-2.02, r=.155):
    M.tube('maroon', [(x, y, z0 + .16), (x, y, z1)], r, 16, cap=False); P = [(.21, 0), (.215, .05), (.20, .10), (.175, .13), (.165, .17)]; M.tube('stone_post', [(x, y, z0 + t) for _, t in P], .2, 14, rs=[a for a, _ in P], cap=False)
    if Q() == 0: [M.tube('maroon', [(x, y, z), (x, y, z + .05)], r + .014, 16) for z in (z1 - .62, z0 + .20)]
def slab(M, x0, x1):
    """樓板、邊梁、天花與上一層的走廊地面"""
    M.box('wall_cream', x0, x1, -2.26, 0, FH - .16, FH - .012, 'tblr'); M.face('tile_ochre', [(x0, -2.26, FH - .010), (x1, -2.26, FH - .010), (x1, 0, FH - .010), (x0, 0, FH - .010)]); M.box('wall_cream', x0, x1, -2.16, -1.90, 2.98, FH - .16, 'tlr')

# ============ 樣板開間 ============
def gallery(M):
    """走廊的一個開間：樓板、橫梁、柱、雀替、瓦簷、石欄、燈與線管（不含牆面）"""
    q = Q(); slab(M, 0, BW); M.box('wall_cream', -.12, .12, -1.90, 0, 3.02, FH - .16, 'tbf'); column(M, 0, 0, 2.98); z = 2.98; m = BW / 2
    for s in (-1, 1): queti(M, s * .13, -2.02, z, s)
    queti(M, 0, -2.15, z + .02, -1, .74, .40, 'y', .045)
    eave(M, BW, FH, h=.46); balustrade(M, 0, BW, -2.33, FH - .01, 3)
    if q == 2: return
    M.box('lamp', m - .60, m + .60, -1.16, -1.06, FH - .235, FH - .20); M.box('white', m - .63, m + .63, -1.19, -1.03, FH - .20, FH - .165, 't')
    if q == 0:
        M.tube('gym_grey', [(0, -.07, 2.90), (BW, -.07, 2.90)], .016, 7, cap=False); M.tube('gym_grey', [(m, -.07, 2.90), (m, -.07, FH - .16)], .012, 6, cap=False); M.tube('gym_grey', [(m, -.05, FH - .175), (m, -1.05, FH - .175)], .012, 6, cap=False); M.box('gym_grey', m - .05, m + .05, -.11, -.03, 2.85, 2.95)
        for y in (-.45, -1.5): M.box('wall_cream', .12, BW - .12, y - .05, y + .05, FH - .22, FH - .16, 't')
def bay(kind):
    """kind 0：兩樘大窗；1：前門＋窗；2：布告欄＋窗。左側有一根柱"""
    def fn(M):
        q = Q(); gallery(M)
        d = -.006; a, b = .32, BW - .32; m = (a + b) / 2
        if kind == 0: xs = ((a, m - .14), (m + .14, b))
        else: xs = ((m - .35, b),)
        for u, v in xs: window(M, u, v, .92, 2.66, 3 if v - u > 2 else 2, 2, d, sill='stone_rail', t=.08); M.box('wall_cream', u - .05, v + .05, -.03, 0, 2.70, 2.86, 'b')
        if kind == 1:                                                                                        # 黃木門、氣窗、門上紅紙、班牌
            M.box('door_yellow', a, a + .94, -.045, 0, .02, 2.06, 'bd'); M.box('white', a - .06, a, -.08, 0, 0, 2.66, 'bd'); M.box('white', a + .94, a + 1.0, -.08, 0, 0, 2.66, 'bd'); M.box('white', a, a + .94, -.08, 0, 2.06, 2.13, 'b'); M.box('white', a, a + .94, -.08, 0, 2.60, 2.66, 'b'); M.face('win_dark', [(a, d - .006, 2.13), (a + .94, d - .006, 2.13), (a + .94, d - .006, 2.60), (a, d - .006, 2.60)]); M.face('red_paper', [(a + .28, -.049, 1.22), (a + .66, -.049, 1.22), (a + .66, -.049, 1.76), (a + .28, -.049, 1.76)])
            if q == 0:
                for z0, z1 in ((.14, .86), (1.02, 1.12), (1.86, 1.96)): M.box('door_yellow', a + .10, a + .84, -.058, -.045, z0, z1, 'b')
                M.tube('steel', [(a + .84, -.045, 1.0), (a + .84, -.10, 1.0), (a + .74, -.10, 1.0)], .012, 8); M.tube('steel', [(a + .84, -.045, 1.12), (a + .84, -.062, 1.12)], .022, 12)
            if q < 2: M.box('white_clean', a + 1.12, a + 1.15, -.62, -.04, 2.30, 2.56); M.box('steel', a + 1.12, a + 1.15, -.62, 0, 2.56, 2.585)
        if kind == 2:                                                                                        # 走廊布告欄
            M.box('wood', a, a + 1.32, -.06, 0, 1.0, 2.12, 'b'); M.face('drape_green', [(a + .05, -.064, 1.05), (a + 1.27, -.064, 1.05), (a + 1.27, -.064, 2.07), (a + .05, -.064, 2.07)])
            if q < 2:
                for i in range(7): u, v = a + .12 + (i % 4) * .29 + R(-.02, .02), 1.62 if i < 4 else 1.14; w, h = R(.19, .24), R(.27, .36); M.face(random.choice(('paper', 'paper', 'white_clean', 'red_paper', 'peach')), [(u, -.067 - i * .002, v), (u + w, -.067 - i * .002, v), (u + w, -.067 - i * .002, v + h), (u, -.067 - i * .002, v + h)])
    return fn
def end_door(M, x):
    """端部房間只有一樓有門窗：橘黃門、門上深黃氣窗板、紅紙，左側鐵窗；二、三樓是素面白牆（見「正門(國中部放大)」）"""
    F = -.012; M.X = Matrix.Translation((x, Y0, B0)); window(M, .56, 1.46, .95, 2.3, 2, 2, F, sill='stone_rail', bars=True); M.box('door_yellow', 2.46, 3.38, F - .06, F, .04, 2.10, 'bd'); M.box('door_dark', 2.46, 3.38, F - .045, F, 2.10, 2.92, 'b'); M.face('red_paper', [(2.72, F - .064, 1.10), (3.14, F - .064, 1.10), (3.14, F - .064, 1.80), (2.72, F - .064, 1.80)])
    if Q() == 0: M.tube('steel', [(3.28, F - .06, 1.02), (3.28, F - .12, 1.02), (3.18, F - .12, 1.02)], .012, 8); [M.box('door_yellow', 2.55, 3.29, F - .073, F - .06, a, b, 'b') for a, b in ((.14, .84), (.92, 1.04))]; M.box('white', 1.9, 1.98, F - .06, F, .9, 1.16, 'b'); M.box('dado_green', 3.44, 3.52, F - .05, F, 1.3, 1.9, 'b')
    M.X = Matrix()
def end_bay(side):
    """東西兩端：走廊、小簷、石欄都伸到山牆外緣並繞過轉角，端頭是實心欄板；side = -1 東端、1 西端。房間的牆在走廊內側（「國中部大樓(老榕樹)」「正門(國中部放大)」）"""
    def fn(M):
        q = Q(); slab(M, 0, BW); X = M.X.copy(); m0, m1 = (.78, 0) if side < 0 else (0, .78); xe, s = (0, 1) if side < 0 else (BW, -1); xc = xe + s * .18
        M.box('wall_cream', *sorted((xe, xe + s * .24)), -2.16, 0, 2.98, FH - .012, 'tb'); M.box('wall_cream', *sorted((xe, xe + s * .004)), -2.26, -2.16, FH - .16, FH - .012, 't')                             # 走廊端頭的梁
        eave(M, BW, FH, m0, m1); balustrade(M, 0, BW, -2.33, FH - .01, 3, solid=0, ends=(1, side > 0))
        for x in ([xc] if side < 0 else [0, xc]):
            column(M, x, 0, 2.98); M.tube('dado_green', [(x, -2.02, .17), (x, -2.02, .92)], .160, 16, cap=False); queti(M, x, -2.15, 3.0, -1, .74, .40, 'y', .045); queti(M, x, -1.88, 2.98, 1, .74, .40, 'y', .045)
            for d in ((s,) if x == xc else (-1, 1)): queti(M, x + d * .13, -2.02, 2.98, d)
        for a, b in ((.30, 1.72), (2.06, BW - .34)):                                                          # 牆面凹凸線板
            for u, v, t0, t1, o in ((a, b, 2.70, 2.75, .035), (a, a + .05, 2.30, 2.70, .031), (b - .05, b, 2.30, 2.70, .031)): M.box('wall_cream', u, v, -o, 0, t0, t1, 'b')
        if q < 2: m = BW / 2; M.box('lamp', m - .60, m + .60, -1.16, -1.06, FH - .235, FH - .20); M.box('white', m - .63, m + .63, -1.19, -1.03, FH - .20, FH - .165, 't')
        M.X = X @ (Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) if side < 0 else Matrix(((0, -1, 0, BW), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))      # 轉到端頭：x 沿山牆、y 朝內
        L = 2.28                                                                                                # 端頭的小簷與兩片圓角長孔的實心欄板
        if side < 0: M.X = M.X @ Matrix.Translation((.02, 0, 0)); eave(M, L, FH, 0, .78, y=-.02); balustrade(M, 0, L + .03, -.05, FH - .01, 1, solid=1, ends=(0, 0))
        else: M.X = M.X @ Matrix.Translation((-2.30, 0, 0)); eave(M, L, FH, .78, 0, y=-.02); balustrade(M, -.03, L, -.05, FH - .01, 1, solid=1, ends=(0, 0))
        if q == 0:
            for a in (.16, 1.18): P = [(a + .44 + (.32 if c else -.32) + .075 * cos(t), -.115, FH + .30 + .075 * sin(t)) for c, t in [(k < 9, -pi / 2 + pi * k / 8) if k < 9 else (0, pi / 2 + pi * (k - 9) / 8) for k in range(18)]]; M.tube('stone_post', P + P[:1], .008, 5, cap=False)
        M.X = X
    return fn
def back(M):
    """南面（往教學區）：柱到柱的四扇大窗（依教室內部照片）、遮陽小簷、冷氣架、落水管"""
    window(M, *Cl.WS, Cl.SILL, Cl.HEAD, 4, 2, 0, sill='stone_rail'); back_parts(M)
    if Q() == 2: x0, x1 = Cl.WS; zt = mix(Cl.SILL, Cl.HEAD, .66); M.box('white', x0, x1, -.05, 0, zt - .025, zt + .025, 'blr'); M.box('stone_rail', x0 - .08, x1 + .08, -.14, 0, Cl.SILL - .07, Cl.SILL - .002, 'b'); M.box('wall_cream', x0 - .1, x1 + .1, -.10, 0, Cl.HEAD + .06, Cl.HEAD + .14, 'b')
def back_parts(M):
    M.box('wall_cream', 0, BW, -.06, 0, FH - .30, FH - .02, 'blr'); eave(M, BW, FH, d=.52, h=.30, y=-.06); pipe(M, .10, 0, FH - .3)
    if Q() == 0:
        for x in (.72, 1.42): M.tube('steel', [(x, 0, .22), (x, -.52, .22), (x, 0, .02)], .014, 6)
        M.box('wall_cream', .22, BW - .22, -.10, 0, Cl.HEAD + .06, Cl.HEAD + .14, 'b')

# ============ 主體：山牆、屋頂、中央樓梯間 ============
def brush(M, P, z=-.012, m='white_clean'):
    """毛筆筆畫：P = [(x, z, 半寬)]，沿路徑變寬變細"""
    C = St.cat([(a, b, w) for a, b, w in P], 5); L, U = [], []
    for i, (x, h, w) in enumerate(C): a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; t = V((b[0] - a[0], b[1] - a[1])).normalized(); w = max(.006, w); L.append((x + t.y * w, z, h - t.x * w)); U.append((x - t.y * w, z, h + t.x * w))
    for a, b, c, d in zip(L, L[1:], U[1:], U): M.face(m, [a, b, c, d])
def calligraphy(M, L):
    """東山牆：以照片的像素位置換算（右端 = 靠走廊的牆角；4.2 m、7.7 m 兩道小簷定高度）"""
    k = lambda *P: [(L - .15 - (840 - x) / 78, 4.2 + (1430 - y) / 237, w) for x, y, w in P]
    for P in (k((590, 215, .03), (650, 195, .10), (700, 165, .13), (735, 125, .09), (757, 92, .01)), k((700, 170, .08), (690, 225, .22), (640, 262, .24), (606, 290, .05)), k((725, 225, .02), (722, 262, .13), (712, 292, .03)), k((490, 185, .05), (545, 172, .16), (570, 205, .18), (560, 245, .03)),
              k((240, 520, .03), (200, 575, .10), (212, 650, .13), (280, 712, .16), (350, 690, .05)), k((330, 520, .05), (430, 498, .13), (530, 505, .16), (565, 575, .24), (560, 660, .22), (545, 745, .20), (590, 825, .24), (640, 800, .13), (668, 758, .01)), k((300, 600, .02), (400, 580, .12), (470, 640, .12), (400, 720, .10), (330, 760, .02)), k((520, 560, .03), (520, 650, .12), (515, 760, .13), (520, 830, .03)),
              k((370, 960, .04), (470, 945, .16), (590, 968, .24), (575, 1030, .20), (540, 1085, .20), (600, 1140, .22), (665, 1180, .20), (692, 1270, .17), (685, 1340, .11), (670, 1392, .01)), k((345, 1105, .03), (400, 1130, .16), (350, 1190, .13), (250, 1240, .10), (180, 1290, .07), (130, 1325, .02)), k((520, 1170, .04), (572, 1215, .16), (580, 1275, .16), (560, 1330, .10), (520, 1375, .02)),
              k((400, 1510, .03), (388, 1570, .12), (415, 1625, .06))): brush(M, P)
    c = k((600, 1645, 0))[0]; M.tube('white_clean', [(c[0] + .42 * cos(t), -.012, c[1] + .24 * sin(t)) for t in (2 * pi * i / 24 for i in range(25))], .035, 6, cap=False)
    kai = bpy.data.fonts.load('C:/Windows/Fonts/kaiu.ttf', check_existing=True); cu = bpy.data.curves.new('t', 'FONT'); cu.body = '倦'; cu.font = kai; cu.size = 1.02; cu.offset = .012; cu.resolution_u = (4, 2, 1)[Q()]; cu.align_x = cu.align_y = 'CENTER'; M._bake('white_clean', cu, Matrix.Translation((1.08, -.012, 3.40)) @ Matrix.Rotation(pi / 2, 4, 'X'))       # 照片裡看得清楚的一個字
    for x in (170, 235, 290, 355): p = k((x, 1790, 0))[0]; M.face('peach', [(p[0] + .26 * cos(t), -.014, p[1] + .16 * sin(t)) for t in (2 * pi * i / 18 for i in range(18))])
def fittings(M, L):
    """東山牆上的雜項：南端成束的電線與接線盒、一樓鐵窗、課表牌、北端的管線，南側二樓的白底青綠邊挑簷"""
    q = Q(); window(M, 5.2, 6.7, 2.14, 2.98, 3, 1, -.004, sill='maroon', bars=True); M.box('white_clean', L - 1.02, L - .50, -.030, -.004, 2.42, 3.04, 'b'); M.box('pl_blue', L - 1.02, L - .50, -.034, -.030, 2.95, 3.04, 'b')
    if q < 2: [M.box('ward_grey', L - .96, L - (.96 - (.34, .22, .28, .30, .18)[i]), -.032, -.030, 2.86 - i * .085, 2.875 - i * .085, 'b') for i in range(5)]; M.box('yellow', L - .36, L - .28, -.05, -.004, 2.38, 2.66, 'b'); M.box('gym_grey', .28, .62, -.20, -.004, 3.50, 3.74, 'b')
    for x, h in ((.10, TOP), (.17, TOP)): M.tube('maroon', [(L - x, -.045, B0 - .1), (L - x, -.045, h)], .028, 8, cap=False)
    r = random.Random(3); n = (9, 4, 0)[q]
    for i in range(n):                                                                                        # 灰白電線束：沿南緣下來，低處鬆垂後往北拉
        x = .06 + .035 * i; e = -.03 - .032 * i; P = [(x, e, 5.6)] + [(x + r.uniform(-.05, .05) + .10 * max(0, 2.6 - z), e, z) for z in (4.8, 4.1, 3.5, 2.9, 2.4, 2.0)] + [(.75 + .08 * i, e, 1.62 + r.uniform(-.06, .06)), (1.7 + .1 * i, e, 1.70 + r.uniform(-.05, .05))]; M.tube(('white_clean', 'gym_grey', 'black')[i % 3], St.cat(P, 4), .010 + .004 * (i % 2), 6)
        x = L - .24 - .02 * i; i < 5 and M.tube(('gym_grey', 'white_clean')[i % 2], St.cat([(x + u, -.03 - .028 * i, z) for u, z in ((0, 4.6), (.04, 4.1), (-.10, 3.7), (.06, 3.5), (0, 3.0), (0, 1.9), (-.3, 1.75), (-.95, 1.72))], 4), .012, 6)
    X = M.X; M.X = Matrix(); u = X0 + 2.2; M.box('wall_cream', X0, u, Y1 - .1, Y1 + 1.30, B0 + 2.87, B0 + 3.42, 'f'); M.box('eave_teal' if 'eave_teal' in FLAT else 'dado_green', X0 - .02, u + .02, Y1, Y1 + 1.34, B0 + 3.42, B0 + 3.60, 'f'); M.box('maroon', X0, u, Y1, Y1 + 1.30, B0 + 3.60, B0 + 4.02, 'f'); M.X = X
def ridge(M, a, b, h=.34, w=.13, m='roof_green', tip=0):
    """正脊、垂脊：疊瓦斷面，端部起翹"""
    a, b = V(a), V(b); n = (12, 6, 2)[Q()]; P = [a.lerp(b, i / n) + V((0, 0, tip * max(0, i / n - .72) ** 2 * 12)) for i in range(n + 1)]; d = (b - a); s = V((-d.y, d.x, 0)).normalized(); prof = [(-w, -.1), (-w, h * .45), (-w * 1.25, h * .5), (-w * 1.25, h * .62), (-w * .7, h * .7), (-w * .55, h), (w * .55, h), (w * .7, h * .7), (w * 1.25, h * .62), (w * 1.25, h * .5), (w, h * .45), (w, -.1)] if Q() < 2 else [(-w, -.1), (-w, h), (w, h), (w, -.1)]
    G = [[p + s * u + V((0, 0, v)) for u, v in prof] for p in P]; uv = lambda i, j: (.1 + .1 * (j % 5), i * .23)
    for i in range(n): [M.face(m, [G[i][j + 1], G[i][j], G[i + 1][j], G[i + 1][j + 1]], [uv(i, j + 1), uv(i, j), uv(i + 1, j), uv(i + 1, j + 1)]) for j in range(len(prof) - 1)]
    M.face(m, G[-1][::-1], [(.1 + .02 * j, .1) for j in range(len(prof))]); M.face(m, G[0], [(.1 + .02 * j, .1) for j in range(len(prof))])
def hip(M, x0, x1, m, west, y0=Y0 - 2.95, y1=Y1 + 1.2, z=TOP + 1.42, rz=TOP + 4.5):
    """半邊四坡頂：外端為斜坡，內端接中央樓梯間"""
    c = (y0 + y1) / 2; g = 5.4; a, b = (x0 + g, x1) if not west else (x0, x1 - g); roof_face(M, [(x0, y0, z), (x1, y0, z), (b, c, rz), (a, c, rz)], .62, .11, True, 1.7, m); roof_face(M, [(x1, y1, z), (x0, y1, z), (a, c, rz), (b, c, rz)], .62, .11, True, 1.7, m)
    if west: roof_face(M, [(x1, y0, z), (x1, y1, z), (b, c, rz), (b, c, rz)], .62, .11, True, 1.7, m); e = b; q = x1
    else: roof_face(M, [(x0, y1, z), (x0, y0, z), (a, c, rz), (a, c, rz)], .62, .11, True, 1.7, m); e = a; q = x0
    ridge(M, (a, c, rz - .05), (b, c, rz - .05), .46, .15, m); [ridge(M, (e, c, rz - .06), (q, y, z + .02), .27, .11, m, .16) for y in (y0, y1)]
    M.stack('bracket', [([(x0 + .05, y0 + .05), (x1 - .05, y0 + .05), (x1 - .05, y1 - .05), (x0 + .05, y1 - .05)], z - .14), ([(x0 + .05, y0 + .05), (x1 - .05, y0 + .05), (x1 - .05, y1 - .05), (x0 + .05, y1 - .05)], z - .035)])
    if Q() < 2:                                                                                              # 簷下椽子
        n = int((x1 - x0) / (.55 if Q() == 0 else 1.6)); [M.box('bracket', mix(x0, x1, (i + .5) / n) - .05, mix(x0, x1, (i + .5) / n) + .05, y0 + .10, y0 + 1.4, z - .25, z - .14, 't') for i in range(n)]
def tower(M):
    """中央樓梯間：突出的牆面、六角窗花、四柱門廊、攢尖頂"""
    P = rect(TX0, TX1, TY, Y1 + 1.6); ZT = TOP + 4.3; M.stack('wall_cream', [(P, -1.5), (P, ZT)]); L = M.edge(P[0], P[1]); w = L / 3; X = M.X.copy()
    for f in range(NF + 1):
        z = B0 + f * FH
        if f: eave(M, L, z, .5, .5, d=.62, h=.40, y=-.02)
        for i in range(3):
            a, b = i * w + .45, (i + 1) * w - .45; zc0, zc1 = z + .75, z + 2.75
            if f == 0 and i == 1: M.box('black', a - .25, b + .25, -.02, 0, z, z + 2.7, 'b'); M.box('maroon', a - .37, a - .25, -.10, 0, z, z + 2.82, 'b'); M.box('maroon', b + .25, b + .37, -.10, 0, z, z + 2.82, 'b'); M.box('maroon', a - .37, b + .37, -.12, 0, z + 2.7, z + 2.9, 'b'); continue
            M.face('win_dark', [(a, -.012, zc0), (b, -.012, zc0), (b, -.012, zc1), (a, -.012, zc1)]); [M.box('stone_rail', *q, 'b') for q in ((a - .1, b + .1, -.16, 0, zc0 - .12, zc0), (a - .1, b + .1, -.136, 0, zc1, zc1 + .12), (a - .1, a, -.136, 0, zc0, zc1), (b, b + .1, -.136, 0, zc0, zc1))]
            if Q() == 2: continue
            r = .235; hx, hz = r * 1.5, r * math.sqrt(3); nx, nz = int((b - a) / hx) + 1, int((zc1 - zc0) / hz) + 1                                          # 龜甲窗花
            for u in range(nx):
                for v in range(nz):
                    cx, cz = a + r * .6 + u * hx, zc0 + r * .7 + v * hz + (hz / 2 if u % 2 else 0); H = [(cx + r * cos(pi * k / 3), cz + r * sin(pi * k / 3)) for k in range(4)]
                    for (p, q), (s, t) in zip(H, H[1:]):
                        if a <= p <= b and a <= s <= b and zc0 <= q <= zc1 and zc0 <= t <= zc1: M.tube('stone_rail', [(p, -.07, q), (s, -.07, t)], .026, 4 if Q() == 0 else 3, cap=False, raw=True)
        for x in [i * w for i in range(4)]: x = min(L - .2, max(.2, x)); M.tube('maroon', [(x, -.10, z), (x, -.10, z + FH - .48)], .17, 14, cap=False); [queti(M, x + s * .14, -.12, z + FH - .46, s, .85, .46) for s in (-1, 1) if 0 < x + s * .9 < L]
    for x in (w - .1, 2 * w + .1): column(M, x, B0, B0 + 3.0, -1.7); queti(M, x, -1.55, B0 + 2.95, 1, 1.4, .5, 'y')                                                # 入口雨遮
    M.box('wall_cream', w - .5, 2 * w + .5, -2.0, 0, B0 + 3.0, B0 + 3.22, 'b'); M.X = X @ Matrix.Translation((w - .5, 0, 0)); eave(M, w + 1.0, B0 + 3.66, .3, .3, d=.7, h=.42, y=-1.72); M.X = X; M.box('wall_cream', w - .5, 2 * w + .5, -1.72, -.02, B0 + 3.22, B0 + 3.64, 'bd')
    for k in range(3): M.box('stone_post', w - 1.0, 2 * w + 1.0, -2.6 - .34 * (2 - k), -.02, -.6, B0 - .02 - .16 * (2 - k), 'bd')
    M.X = Matrix(); c = off(P, 1.35); cx, cy = (TX0 + TX1) / 2, (TY + Y1 + 1.6) / 2; za, zb = ZT + .1, ZT + 4.2; g = 2.4; t = [(cx, cy - g), (cx, cy + g)]
    for q, uu in (((c[0], c[1]), (t[0], t[0])), ((c[1], c[2]), (t[1], t[0])), ((c[2], c[3]), (t[1], t[1])), ((c[3], c[0]), (t[0], t[1]))): roof_face(M, [(*q[0], za), (*q[1], za), (*uu[0], zb), (*uu[1], zb)], .48, .10, True, 1.3)
    M.stack('bracket', [(off(P, 1.28), za - .16), (off(P, 1.28), za - .04)]); ridge(M, (*t[0], zb - .05), (*t[1], zb - .05), .5, .16)
    for q, s in ((c[0], 0), (c[1], 0), (c[2], 1), (c[3], 1)): ridge(M, (*t[s], zb - .05), (*q, za + .03), .30, .12, 'roof_green', .22)
    for y in (cy - g, cy + g):                                                                               # 脊端的起翹脊飾
        s = -1 if y < cy else 1; M.tube('roof_green', St.cat([(cx, y, zb + .30), (cx, y + s * .28, zb + .52), (cx, y + s * .36, zb + .86), (cx, y + s * .12, zb + 1.10)], 4), .11, 9, .03)
def west(M):
    B = rect(X0, X1, Y0, Y1); hole = lambda f, i: (i * BW, (i + 2) * BW, B0 + f * FH, B0 + (f + 1) * FH)                                  # 教室所在的兩個開間不砌牆，由 ClassFront、ClassBack 補上
    for e, H_ in enumerate(([hole(*r) for r in ROOMS], [], [(X1 - X0 - b, X1 - X0 - a, c, d) for a, b, c, d in (hole(*r) for r in ROOMS)], [])): L = M.edge(B[e], B[(e + 1) % 4]); Cl.cut(M, 'wall_cream', 0, L, -4, TOP, H_, 0)
    M.X = Matrix(); M.face('wall_cream', [(*p, TOP) for p in B]); low = [(i * BW, (i + 2 * n) * BW) for i, n in BLOCKS]; free = lambda a, b: [(u, v) for u, v in zip([a] + [t for _, t in low], [s for s, _ in low] + [b]) if v - u > .01 and abs(u - TW[0] * BW) > .01]
    W = rect(X0, X1, Y0 - 2.26, Y1); M.stack('stone_post', [(rect(X0 - .25, X1 + .25, Y0 - 2.75, Y0), -2.5), (rect(X0 - .25, X1 + .25, Y0 - 2.75, Y0), B0 - .16)]); M.stack('tile_ochre', [(rect(X0, X1, Y0 - 2.45, Y0), B0 - .16), (rect(X0, X1, Y0 - 2.45, Y0), B0)])
    M.stack('bracket', [(off(rect(X0, X1, Y0 - 1.2, Y1), -.6), TOP), (off(rect(X0, X1, Y0 - 1.2, Y1), -.6), TOP + 1.45)], False)                                    # 屋頂下的閣樓：退縮、深色
    # 一樓綠色牆裙
    [M.box('dado_green', X0 + a, X0 + b, Y0 - .012, Y0, B0, B0 + .80, 'bd') for a, b in free(0, X1 - X0)]
    # 山牆：深紅底，東面有白色書法
    end_door(M, X0); end_door(M, X1 - BW)
    L = M.edge((X0, Y1), (X0, Y0)); M.box('maroon', 0, L, -.004, .3, -3, TOP + 1.40, 'bdlr'); calligraphy(M, L); fittings(M, L)
    if Q() == 0:
        for i in range(1, 12): x = L * i / 12; M.box('maroon', x - .010, x + .010, -.008, -.004, B0, TOP + 1.4, 'btd')
        for z in range(1, 9): M.box('maroon', 0, L, -.0075, -.004, B0 + z * 1.35 - .008, B0 + z * 1.35 + .008, 'blr')
    L = M.edge((X1, Y0), (X1, Y1)); M.box('maroon', 0, L, -.004, .3, -3, TOP + 1.40, 'bdlr'); [window(M, 2.4 + i * 3.4, 4.0 + i * 3.4, B0 + f * FH + 1, B0 + f * FH + 2.5, 2, 2, -.004, sill='stone_rail') for f in range(NF) for i in range(2)]
    L = M.edge((X1, Y1), (X0, Y1)); M.box('dado_green', 0, L, -.012, 0, B0 - .3, B0, 'bdt'); [M.box('dado_green', L - b, L - a, -.012, 0, B0, B0 + .80, 'bd') for a, b in free(0, L)]; M.box('wall_cream', 0, L, -.12, 0, TOP - .02, TOP + .95, 'bd'); M.X = Matrix()
    hip(M, X0 - 1.15, TX0 + .02, 'roof_brown', False); hip(M, TX1 - .02, X1 + 1.15, 'roof_sage', True); tower(M)
    # 往南的連廊（空拍圖）
    ZL = TOP + 2.8; P = rect(TX0 + 2.6, TX1 - 2.6, Y1 + 1.4, 49.7); M.stack('wall_cream', [(P, -2), (P, ZL)])
    for a, b in ((P[1], P[2]), (P[3], P[0])):
        L = M.edge(a, b)
        for f in range(1, NF + 1): z = B0 + f * FH + (.7 if f == NF else -.1); [window(M, .6 + i * 3.0, 2.8 + i * 3.0, z + 1.0, z + 2.4, 2, 2, 0, sill='stone_rail') for i in range(int((L - .4) / 3.0))]
    L = M.edge(P[2], P[3])
    for z in (8.67, 12.17):                                                                                  # 南端接天橋的兩個門洞，橋面高度見 lib_row.py（世界 11.4、14.9）
        M.box('black', L / 2 - 1.5, L / 2 + 1.5, -.012, 0, z, z + 2.3, 'bd'); M.box('stone_rail', L / 2 - 1.68, L / 2 + 1.68, -.09, 0, z + 2.3, z + 2.46, 'b')
        for x in (L / 2 - 1.68, L / 2 + 1.5): M.box('stone_rail', x, x + .18, -.09, 0, z, z + 2.3, 'btd')
        for x in (1.0, L - 1.2): window(M, x - .55, x + .75, z + .9, z + 2.2, 2, 2, 0, sill='stone_rail')
    M.X = Matrix(); c = off(P, .55); mx = (P[0][0] + P[1][0]) / 2; z = ZL
    for a, b, q in ((c[1], c[2], 1), (c[3], c[0], 0)): roof_face(M, [(*a, z), (*b, z), (mx, b[1], z + 1.5), (mx, a[1], z + 1.5)], .5, .10, True, 1.3, 'roof_sage')
    ridge(M, (mx, c[0][1], z + 1.45), (mx, c[2][1], z + 1.45), .34, .12); M.face('wall_cream', [(c[2][0], c[2][1] - .03, z), (c[3][0], c[3][1] - .03, z), (mx, c[2][1] - .03, z + 1.5)])

# ============ 前庭 ============
def pavilion(M):
    """六角涼亭：暗紅圓柱、黃褐橫額、深色攢尖瓦頂、石桌椅、抬高的石砌平台"""
    q = Q(); hx = lambda r, a0=pi / 6: [(r * cos(a0 + pi * k / 3), r * sin(a0 + pi * k / 3)) for k in range(6)]; M.stack('stone_post', [(hx(3.45), -1.0), (hx(3.45), .50), (hx(3.52), .52), (hx(3.52), .62)]); M.stack('tile_ochre', [(hx(3.3), .60), (hx(3.3), .632)]); C = hx(2.45); T = 3.55
    for x, y in C: M.X = Matrix.Translation((x, y, 0)); P = [(.24, .63), (.245, .69), (.21, .75), (.18, .80)]; M.tube('stone_post', [(0, 0, z) for _, z in P], .2, 16, rs=[r for r, _ in P], cap=False); M.tube('maroon', [(0, 0, .78), (0, 0, T)], .155, 18, cap=False)
    M.X = Matrix()
    for k in range(6):
        L = M.edge(C[k], C[(k + 1) % 6]); M.box('maroon', 0, L, -.06, .06, T - .10, T + .06); M.box('wood_tan', .16, L - .16, -.035, .035, T - .52, T - .10); M.box('maroon', .1, L - .1, -.05, .05, T - .60, T - .52)
        for s, x in ((1, .13), (-1, L - .13)): queti(M, x, 0, T - .60, s, .62, .40, t=.035)
        if q == 0:
            for a, b in ((.22, .74), (.80, L - .80), (L - .74, L - .22)): [M.box('peach', a, b, y - .003, y + .003, T - .46, T - .16) for y in (-.036, .036)]; [M.tube('bracket', [(mix(a, b, u), y, T - .40 + .10 * (i % 2)), (mix(a, b, u) + .05, y, T - .28 + .05 * (i % 3))], .008, 5) for i, u in enumerate((.2, .36, .5, .64, .8)) for y in (-.042, .042)]
        if k not in (1, 4) and q < 2: M.box('stone_rail', .3, L - .3, -.18, .18, 1.02, 1.10); [M.box('stone_post', x - .12, x + .12, -.13, .13, .63, 1.02, 'td') for x in (.55, L - .55)]                             # 坐凳
    M.X = Matrix(); E = hx(3.55); z0, z1 = T + .05, T + 1.75
    for k in range(6): a, b = E[k], E[(k + 1) % 6]; roof_face(M, [(*a, z0), (*b, z0), (0, 0, z1), (0, 0, z1)], .235, .072, True, .42, 'roof_slate'); ridge(M, (0, 0, z1 - .05), (*a, z0 + .02), .12, .06, 'roof_slate', .30); M.X = Matrix()
    M.stack('bracket', [(hx(3.45), z0 - .10), (hx(3.45), z0 - .02)]); P = [(.26, 0), (.30, .08), (.16, .14), (.24, .26), (.27, .38), (.18, .52), (.07, .62), (.10, .70), (.02, .84)]; M.tube('dado_green', [(0, 0, z1 - .06 + z) for _, z in P], .2, 14, rs=[r for r, _ in P])
    M.tube('stone_post', [(0, 0, .63), (0, 0, .70), (0, 0, 1.28), (0, 0, 1.34)], .2, 16, rs=[.30, .20, .16, .26]); M.tube('stone_rail', [(0, 0, 1.34), (0, 0, 1.37), (0, 0, 1.44), (0, 0, 1.46)], .6, 24, rs=[.58, .62, .62, .59])
    for k in range(4): a = pi / 4 + k * pi / 2; P = [(.17, .63), (.21, .74), (.21, .94), (.17, 1.06)]; M.tube('stone_rail', [(1.05 * cos(a), 1.05 * sin(a), z) for _, z in P], .2, 16, rs=[r for r, _ in P])
    for s, n in ((-1, 6), (1, 3)):                                                                           # 前後踏階與兩側斜石；北側地勢較低，階數多
        for i in range(n): M.box('stone_post', -.95, .95, *sorted((s * 2.9, s * (3.31 + .32 * i))), -1.0, .48 - i * .16, 'd')
        for x in (-1.12, 1.12): P = [(s * 2.95, .62), (s * (3.35 + .32 * (n - 1)), .30 - (n - 1) * .16), (s * (3.35 + .32 * (n - 1)), -1.0), (s * 2.95, -1.0)]; St.slab(M, 'stone_rail', P, x - .13, x + .13, .015)
PAV = (49.2, 19.2)
def garden(M):
    """建築前的暗紅花台矮牆（淺色壓頂）、白鐵欄杆、景石、木長椅、東北角布告欄"""
    q = Q()
    for x0, x1, y in ((21, 34, 24.6), (36.5, 45.2, 23.6), (53.4, 58.0, 23.6), (73.4, 86, 24.4), (89, 109, 24.4)):
        n = max(1, round((x1 - x0) / 2)); [M.box('maroon', mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n), y - .12, y + .12, -.5, .78, 'd' if n == 1 else 'dlr' if 0 < i < n - 1 else 'dr' if i == 0 else 'dl') for i in range(n)]; [M.box('stone_rail', mix(x0, x1, i / n) - (.05 if i == 0 else -.004), mix(x0, x1, (i + 1) / n) + (.05 if i == n - 1 else -.004), y - .19, y + .19, .78, .88) for i in range(n)]
    for a, b in (((20.5, 21.4), (33.5, 21.4)), ((37, 15.6), (45.5, 15.6)), ((53, 15.6), (61, 15.6)), ((75, 16.4), (90, 16.4))):                                            # 橫式白鐵欄杆
        a, b = V(a), V(b); n = round((b - a).length / 1.6)
        for z in (.38, .92): [M.tube('white_clean', [(*a.lerp(b, i / n), z), (*a.lerp(b, (i + 1) / n), z)], .028, 8, cap=False) for i in range(n)]
        for i in range(n + 1): p = a.lerp(b, i / n); M.tube('white_clean', [(*p, -.3), (*p, .95)], .026, 8)
    for x, y, r, h, s in ((27.2, 25.1, .62, 1.0, 3), (30.6, 25.3, .48, .42, 5), (40.3, 20.6, .7, .8, 7), (57.0, 18.2, .55, .6, 11), (80, 20.5, .66, .9, 13)):                      # 景石
        rnd = random.Random(s); k = (18, 10, 6)[q]; m = (9, 5, 3)[q]; ph = [rnd.uniform(0, 6.28) for _ in range(4)]; f = lambda a, t: (1 + .16 * sin(2 * a + ph[0]) + .10 * sin(3 * a + ph[1] + t * 2) + .05 * sin(7 * a + ph[2] + t * 5)) * math.sqrt(max(0, 1 - t ** 2.4)); G = [[(x + r * f(a, t) * cos(a) + .12 * t * h, y + r * .74 * f(a, t) * sin(a), -.15 + (h + .15) * t * (1 + .08 * sin(3 * a + ph[3]))) for a in (2 * pi * i / k for i in range(k + 1))] for t in (j / m for j in range(m + 1))]; St.surf(M, 'aggregate' if s % 2 and s > 5 else 'concrete', G)
    for x, y in ((38.6, 17.4), (55.6, 17.0), (83, 18.2)):                                                    # 木長椅
        for i in range(4 if q < 2 else 1): M.box('wood', x - .8, x + .8, y - .22 + i * .115, y - .22 + i * .115 + (.10 if q < 2 else .44), .42, .465)
        for i in range(3 if q < 2 else 1): M.box('wood', x - .8, x + .8, y + .26 + i * .02, y + .295 + i * .02, .56 + i * .125, .66 + i * .125)
        for s in (-.62, .62): M.box('steel_dark', x + s - .03, x + s + .03, y - .2, y + .24, -.1, .42); M.tube('steel_dark', [(x + s, y + .24, .30), (x + s, y + .345, .95)], .02, 6)
    x, y = 17.6, 24.2                                                                                          # 東北角：玻璃布告欄與藍色告示牌（見「正門(國中部放大)」左下）
    for a in (-.9, .9): M.box('steel', x + a - .03, x + a + .03, y - .03, y + .03, -.3, 2.05)
    M.box('alu', x - .95, x + .95, y - .07, y + .07, .92, 2.10); [M.face('board', [(x - .87, y - s * .073, .99), (x + .87, y - s * .073, .99), (x + .87, y - s * .073, 2.03), (x - .87, y - s * .073, 2.03)][::s]) for s in (1, -1)]
    if q < 2:
        for i in range(8): u, v = x - .80 + (i % 4) * .42, 1.52 if i < 4 else 1.04; M.face(('paper', 'white_clean', 'paper', 'peach')[i % 4], [(u, y - .077, v), (u + .32, y - .077, v), (u + .32, y - .077, v + .42), (u, y - .077, v + .42)])
    x -= 1.75; [M.box('wood', x + a - .03, x + a + .03, y - .03, y + .03, -.3, 1.95) for a in (-.45, .45)]; M.box('pl_blue', x - .42, x + .42, y - .03, y + .02, 1.05, 1.92)
def build(lods, lift):
    for k in (1, 2): proto(f'WestBay_{k}', bay(k), .004)
    proto('WestEnd_E', end_bay(-1), .004); proto('WestEnd_W', end_bay(1), .004); proto('WestBack', back, .004); lods('Building_West', west, 'Buildings', .010, lift=lift); proto('WestPavilion', pavilion, .006); lods('WestGarden', garden, 'Props', .006, lift=Tn.H)
    Cl.build(gallery, back_parts); taken = {(f, i + k) for f, i in ROOMS for k in (0, 1)}
    for f in range(NF):
        for i in range(NB):
            x, z = X0 + i * BW, B0 + f * FH
            if i in (0, NB - 1): put('WestEnd_E' if i == 0 else 'WestEnd_W', x, Y0, z, 0, 1, lift)
            elif not TW[0] <= i < TW[1] and (f, i) not in taken: put(f'WestBay_{1 + (i + f) % 2}', x, Y0, z, 0, 1, lift)
            if not TW[0] <= i < TW[1] and (f, i) not in taken: put('WestBack', X0 + (i + 1) * BW, Y1, z, pi, 1, lift)
            if not TW[0] <= i < TW[1] and (i * 3 + f) % 4 == 1: aircon(X0 + (i + 1) * BW - 1.07, Y1 + .30, z + .24, pi, .85, lift)
    put('WestPavilion', *PAV, 0); aircon(X0 - .27, 31.3, 3.35, -pi / 2, .85, lift)                               # 東山牆的室外機
def walls(floors, lift):
    """障礙物與可走上去的地坪：一樓外廊與教室開放，其餘整塊擋住。回傳教室的排列（見 Cl.place_block）"""
    s = St.solid; f = lambda *a: floors.append([round(v, 3) for v in a]); z = lift + B0; out = [Cl.place_block(X0 + i * BW, Y0, B0, lift, s, f, n, NF) for i, n in BLOCKS]
    e = [X0] + [X0 + v for i, n in BLOCKS for v in (i * BW, (i + 2 * n) * BW)] + [X1]; [s(a, b, Y0, Y1) for a, b in zip(e[::2], e[1::2]) if b - a > .01]
    s(X0 - .1, X0, Y0, Y1); s(X1, X1 + .1, Y0, Y1); [s(x - .17, x + .17, Y0 - 2.18, Y0 - 1.86) for x in (X0 + .18, X1 - .18, X1 - BW)]; s(TX0, TX1, TY - .1, Y1 + 1.6); s(TX0 + 2.6, TX1 - 2.6, Y1, 49.7)                     # 兩端房間、中央樓梯間、往南的連廊
    [s(X0 + i * BW - .16, X0 + i * BW + .16, Y0 - 2.18, Y0 - 1.86) for i in range(1, NB) if not TW[0] <= i <= TW[1]]; [s(a, b, y - .14, y + .14) for a, b, y in ((21, 34, 24.6), (36.5, 45.2, 23.6), (53.4, 58.0, 23.6), (73.4, 86, 24.4), (89, 109, 24.4))]
    f(X0, X1, Y0 - 2.45, Y0 + .001, z, z, 0); return out

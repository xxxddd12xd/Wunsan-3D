"""前排校舍（圖書資訊大樓北側的長棟）與通往國中部的兩層天橋。座標同 2_build_scene.py。
平面由「空拍圖(門口處放大).jpg」換算：一棟三段相連（東段青綠浪板、中段平屋頂有四座水塔、西段米色浪板），中段往北以天橋接國中部中央樓梯間的連廊。
高度與立面依「國中部大樓.jpg」（由東端沿北側步道向西看）：中、西段比東段高 2.2 m，步道盡頭以粉紅磚階梯接上平台；
深青簷板、暗紅圓柱、黑色雀替、半六角孔白石欄板。南面與西端沒有清楚的照片，依同棟語彙推估；教室格局與北棟相同，進深依這棟的 9.8 m 拉長。"""
from lib_mesh import *; import lib_street as St, lib_junior as Jr, lib_class as Cl; from lib_campus import window, pipe, handrail, corr, lathe_up; from lib_plants import Tree, flare
Q = lambda: S.Q
YN, YW, YS, FH, H1 = 59.4, 61.6, 71.4, 3.5, 10.5                               # 走廊外緣、教室北牆、南牆
ZE, ZM = 5.7, 7.9                                                              # 東段、中西段一樓地坪的世界高度
SEC = {'E': (19.6, 53.9, ZE, 8), 'M': (54.6, 77.6, ZM, 5), 'W': (78.2, 110.0, ZM, 7)}; W0 = 34.3 / 8
ROOMS = {'E': (0, 4), 'M': (1, 2), 'W': (0, 3)}                               # 教室（真室內，見 lib_class.py）：(由東數第幾個開間起, 連續幾間)，每間佔兩個開間，三層都做；剩下的單一開間不是教室
BX0, BX1, BY0, BY1 = 61.6, 69.0, 49.7, 59.39; PIERS = (50.25, 54.5, 58.55)      # 天橋橋面範圍與三對柱
SX0, SX1, SY0, SY1, NST = 53.55, 58.0, 52.2, 56.8, 14                            # 步道盡頭的粉紅磚階梯
BEDS = ((21.0, 31.6, 56.9), (32.4, 43.0, 56.35), (43.8, 53.1, 56.9))             # 建築前的花台：x0、x1、北緣
FLATS = (('eave_teal', (.058, .165, .195), .55, 0), ('mint_panel', (.44, .60, .63), .7, 0))
def materials():
    mat('roof_teal', 'roof_teal.jpg', scale=1); mat('tile_blush', 'tile_blush.jpg', scale=.5); mat('bark_royal', 'bark_royal.jpg', scale=1); [mat(n, n + '.jpg', scale=.3) for n in ('wall_blue', 'wall_pink')]
    mat('leaf_juniper', 'leaf_juniper.png', rough=.7, cutout=True)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 構件（局部座標：x 沿立面、y 朝內、z 上，牆面 y=0） ============
def post(M, x, y, z, h=1.22, w=.085):
    """望柱：方身、細頸、刻線的圓筒柱頭"""
    M.box('stone_rail', x - w, x + w, y - w, y + w, z, z + h - .30, 'd')
    if Q() == 2: M.tube('stone_rail', [(x, y, z + h - .30), (x, y, z + h - .06), (x, y, z + h)], .09, 8, rs=[.085, .092, .05], cap=False); return
    P = [(.080, 0), (.058, .02), (.058, .045), (.092, .06), (.094, .10), (.084, .112), (.084, .20), (.094, .212), (.092, .255), (.060, .285), (.006, .30)]
    M.tube('stone_rail', [(x, y, z + h - .30 + t) for _, t in P], .09, 18 if Q() == 0 else 12, rs=[r for r, _ in P], cap=False)
def rail(M, x0, x1, y, z, n, ends=(1, 0)):
    """石欄板：每片上緣兩個半六角孔、下方兩道圓端線刻、底部排水孔，上面一根白鐵橫桿"""
    q = Q(); w = (x1 - x0) / n; T = .05; m = 'stone_rail'; r, zb, zt = .215, z + .12, z + .74
    for i in range(n + 1):
        if 0 < i < n or i == 0 and ends[0] or i == n and ends[1]: post(M, x0 + i * w, y, z)
    for i in range(n):
        a, b = x0 + i * w + .08, x0 + (i + 1) * w - .08; M.box(m, a, b, y - T - .02, y + T + .02, z, zb, 'dlr'); M.box(m, a, b, y - T - .025, y + T + .025, zt, z + .84, 'lr'); c = [mix(a, b, .27), mix(a, b, .73)]; zh = zt - r * .87
        for s, yy in ((1, y - T), (-1, y + T)):
            if q == 2: M.face(m, [(a, yy, zb), (b, yy, zb), (b, yy, zt), (a, yy, zt)][::s]); [M.face('black', [(x - r / 2, yy - .004 * s, zh), (x + r / 2, yy - .004 * s, zh), (x + r, yy - .004 * s, zt), (x - r, yy - .004 * s, zt)][::s]) for x in c]; continue
            for x, l, k in ((c[0], a, (a + b) / 2), (c[1], (a + b) / 2, b)):
                for f in ([(l, zb), (x - r / 2, zb), (x - r / 2, zh), (x - r, zt), (l, zt)], [(x - r / 2, zb), (x + r / 2, zb), (x + r / 2, zh), (x - r / 2, zh)], [(x + r / 2, zb), (k, zb), (k, zt), (x + r, zt), (x + r / 2, zh)]): M.face(m, [(u, yy, v) for u, v in f][::s])
        if q == 2: continue
        for x in c:
            for (u, v), (s, t) in zip([(x - r, zt), (x - r / 2, zh), (x + r / 2, zh)], [(x - r / 2, zh), (x + r / 2, zh), (x + r, zt)]): M.face(m, [(u, y - T, v), (s, y - T, t), (s, y + T, t), (u, y + T, v)])
        for u in (.02, .5, .98): M.tube('white_clean', [(mix(a, b, u), y, z + .83), (mix(a, b, u), y, z + 1.02)], .014, 6, cap=False)
        M.tube('white_clean', [(a, y, z + 1.02), (b, y, z + 1.02)], .020, 7)
        if q == 0:
            M.box('black', mix(a, b, .5) - .13, mix(a, b, .5) + .13, y - T - .023, y - T - .019, z + .03, z + .085, 'b')
            for h, l in ((.22, .40), (.37, .28)): cx, e = (a + b) / 2, (b - a) * l; P = [(cx + s * (e - .05) + s * .05 * cos(t), z + h + s * .05 * sin(t)) for s in (1, -1) for t in [(-90 + 45 * j) * pi / 180 for j in range(5)]]; P += P[:1]; M.tube('stone_post', [(u, y - T, v) for u, v in P], .009, 4, cap=False)
def eave(M, x0, x1, z):
    """樓板外緣：一排青綠短瓦、深青簷板與灰白簷底"""
    roof_face(M, [(x0, -2.60, z - .19), (x1, -2.60, z - .19), (x1, -2.18, z - .02), (x0, -2.18, z - .02)], .165, .055, True, .14, 'roof_teal'); M.box('eave_teal', x0, x1, -2.57, -2.50, z - .52, z - .20, 'lr'); M.box('eave_teal', x0, x1, -2.585, -2.57, z - .52, z - .47, 'blr')
    M.face('wall_white', [(x0, -2.50, z - .46), (x0, 0, z - .46), (x1, 0, z - .46), (x1, -2.50, z - .46)]); M.face('wall_grey', [(x0, -2.2, z - .006), (x1, -2.2, z - .006), (x1, 0, z - .006), (x0, 0, z - .006)])
def column(M, x):
    """暗紅圓柱：柱腳刷青綠，四向黑色雀替，走廊橫梁靠牆端也有一片；旁邊一根白色落水管"""
    y = -1.88; M.tube('maroon', [(x, y, .34), (x, y, 3.04)], .17, 16, cap=False); M.tube('eave_teal', [(x, y, 0), (x, y, .34)], .178, 16)
    M.box('wall_white', x - .12, x + .12, y, 0, 2.90, 3.045, 'tfb')
    for s in (-1, 1): Jr.queti(M, x + s * .13, y, 3.03, s, .80, .42)
    Jr.queti(M, x, y - .12, 3.03, -1, .46, .36, 'y'); Jr.queti(M, x, y + .13, 2.90, 1, .62, .34, 'y'); Jr.queti(M, x, 0, 2.90, -1, .52, .30, 'y')
    if Q() < 2: M.tube('white_clean', [(x + .29, y + .02, 0), (x + .29, y + .02, 3.04)], .045, 9, cap=False)
    if Q() == 0: [M.tube('maroon', [(x, y, z), (x, y, z + .05)], .182, 16) for z in (2.46, .345)]; [M.tube('steel', [(x + .29, y + .02, z), (x + .29, y + .02, z + .05)], .056, 9) for z in (.5, 1.6, 2.7)]
def gallery(M, w=Cl.BW):
    """走廊的一個開間：柱、簷、日光燈與線管（不含牆面與欄板）"""
    column(M, 0); eave(M, 0, w, FH)
    if Q() == 2: return
    for x in (w * .30, w * .74): M.box('lamp', x - .60, x + .60, -1.10, -1.00, 2.955, 2.99); M.box('white', x - .63, x + .63, -1.13, -.97, 2.99, 3.035, 't')
    if Q() == 0: M.tube('gym_grey', [(0, -.05, 2.97), (w, -.05, 2.97)], .016, 7, cap=False); [M.tube('gym_grey', [(x, -.05, 3.01), (x, -.98, 3.01)], .012, 6, cap=False) for x in (w * .30, w * .74)]
def bay(kind):
    """不是教室的開間。kind 0：兩樘四格窗；1：門與窗"""
    def fn(M):
        q = Q(); gallery(M, W0); rail(M, 0, W0, -2.10, FH - .006, 3)
        M.box('wall_blue', 0, W0, -.012, 0, 0, 1.0, 'bdlr'); M.box('wall_white', 0, W0, -.008, 0, 1.0, 3.04, 'btdlr'); d = -.008
        for a, b in (((.36, 2.02), (2.27, W0 - .36)) if kind == 0 else ((1.52, 3.55),)): window(M, a, b, 1.04, 2.74, 4, 2, d, sill='stone_rail', t=.08); M.box('wall_white', a - .06, b + .06, -.05, d, 2.78, 2.88, 'b')
        if kind == 1:
            a, b = .36, 1.30; M.box('wood_tan', a, b, -.045, 0, .02, 2.08, 'bd'); [M.box('white', *e, -.08, 0, *h, 'b') for e, h in (((a - .06, a), (0, 2.74)), ((b, b + .06), (0, 2.74)), ((a, b), (2.08, 2.15)), ((a, b), (2.68, 2.74)))]; M.face('win_dark', [(a, -.014, 2.15), (b, -.014, 2.15), (b, -.014, 2.68), (a, -.014, 2.68)])
            if q == 0:
                for s, t in ((.14, .92), (1.06, 1.92)): M.box('wood_tan', a + .10, b - .10, -.058, -.045, s, t, 'b')
                M.tube('steel', [(b - .10, -.045, 1.0), (b - .10, -.10, 1.0), (b - .22, -.10, 1.0)], .012, 8)
            if q < 2: M.box('white_clean', b + .10, b + .13, -.60, -.04, 2.32, 2.58); M.box('door_dark', 3.66, 3.98, -.05, -.012, 1.25, 1.75, 'b')
    return fn
def back_parts(M):
    """教室南面（推估）：窗下紅磚、窗頂小簷、冷氣架、落水管；樓板帶與扶壁在 row()"""
    M.box('brick_bldg', .35, Cl.BW - .35, -.05, 0, .1, Cl.SILL - .08, 'b'); M.box('wall_white', .22, Cl.BW - .22, -.16, 0, Cl.HEAD + .06, Cl.HEAD + .15, 'b'); pipe(M, .26, 0, FH - .3, m='white_clean')
    if Q() == 0:
        for x in (.92, 1.62): M.tube('steel', [(x, 0, .30), (x, -.52, .30), (x, 0, .10)], .014, 6)
        M.tube('white_clean', [(1.98, -.035, .34), (1.98, -.075, .30), (1.98, -.075, .06), (1.92, -.075, .02), (.36, -.075, .0)], .016, 12); M.tube('white_clean', [(1.98, 0, .38), (1.98, -.035, .34)], .016, 12)      # 冷氣排水管接到落水管
        for z in (.45, 1.25, 1.95, 2.85): M.tube('steel', [(.26, -.09, z), (.26, -.09, z + .035)], .063, 18); M.box('steel', .235, .285, -.04, 0, z, z + .035, 'b')
        for i in range(9): x = mix(.40, Cl.BW - .40, i / 8); M.box('stone_rail', x - .02, x + .02, -.150, -.02, Cl.HEAD + .03, Cl.HEAD + .06, 'bt')      # 窗簷下的托肋

# ============ 主體 ============
def short(M, a, b, k=.95):
    """屋緣短柱欄杆"""
    L = M.edge(a, b); n = max(3, int(L / 1.5)); e = lambda i: .09 if i == 0 else -.09 if i == n else 0
    for i in range(n + 1): M.box('wall_white', i * L / n - .07 + e(i), i * L / n + .07 + e(i), .04, .20, H1 + .20, H1 + k, 'd')
    M.box('wall_white', 0, L, .02, .22, H1 + k, H1 + k + .12)
    if Q() < 2: M.box('wall_white', 0, L, .08, .16, H1 + .55, H1 + .62)
def row(M):
    q = Q()
    for k, (x0, x1, lift, nb) in SEC.items():
        M.lift = lift; P = rect(x0, x1, YW, YS); w = (x1 - x0) / nb; i0, n0 = ROOMS[k]; cls = range(i0, i0 + 2 * n0); hole = [((i0 + 2 * i) * w, (i0 + 2 * i + 2) * w, f * FH, (f + 1) * FH) for f in range(3) for i in range(n0)]
        for e, h in enumerate((hole, [], [(x1 - x0 - b, x1 - x0 - a, c, d) for a, b, c, d in hole], [])): L = M.edge(P[e], P[(e + 1) % 4]); Cl.cut(M, 'wall_cream', 0, L, -5, H1 - .02, h, 0)      # 教室所在的開間不砌牆，由 RowFront、RowBack 補上
        M.X = Matrix(); M.face('wall_cream', [(*p, H1 - .02) for p in P]); M.box('concrete', x0, x1, YN, YW, -5, -.01, 'db'); M.face('wall_grey', [(x0, YN, 0), (x1, YN, 0), (x1, YW, 0), (x0, YW, 0)]); M.box('wall_grey', x0, x1, YN - .06, YN, -.22, 0, 'b')
        for f in range(3): M.X = Matrix.Translation((x1, YW, f * FH)); column(M, 0)
        for e in (1, 2):                                                        # 西端、南面：窗下紅磚、白色樓板帶與扶壁
            if e == 1 and k != 'W': continue
            L = M.edge(P[e], P[e + 1]); n = nb if e == 2 else max(2, int(L // 4.3)); w = L / n
            for f in range(3):
                z = f * FH; M.box('wall_white', 0, L, -.12, 0, z + FH - .3, z + FH - .02, 'b')
                for i in range(n):
                    if e == 2 and nb - 1 - i not in cls or e == 1 and (0 < i < n - 1 or f): x = i * w; window(M, x + .7, x + w - .7, z + 1.0, z + 2.6, 5, 2, 0, None, None); M.box('brick_bldg', x + .35, x + w - .35, -.05, 0, z + .1, z + .92, 'b')
            for i in range(n + 1): x = min(L - .15, max(.15, i * w)); M.box('wall_white', x - .15, x + .15, -.2, 0, -5, H1, 'bt')
        if k == 'E': L = M.edge(P[3], P[0]); M.box('wall_yellow', 0, L, -.05, 0, -5, H1 - .02, 'b')                                    # 東端淺黃山牆；室外梯在 lib_school.py
        M.X = Matrix(); a, b = x0 - (.25 if k == 'E' else 0), x1 + (.25 if k == 'W' else 0); O = rect(a, b, YW - .02, YS + .25); M.stack('wall_white', [(O, H1 - .02), (O, H1 + .20)])
        short(M, O[2], O[3]); [short(M, (x, u), (x, v)) for x, u, v in ((b, YN - .1, YS + .25), (a, YS + .25, YN - .1))]; M.X = Matrix()
        if k == 'M':                                                            # 中段平屋頂：四座不鏽鋼水塔與管線（空拍圖）
            for x, y in ((61.6, 66.4), (64.6, 66.6), (68.0, 66.3), (71.0, 66.5)):
                for u in (-.6, .6): M.box('wall_grey', x + u - .12, x + u + .12, y - .75, y + .75, H1 + .20, H1 + .62, 'd')
                M.box('steel_dark', x - .82, x + .82, y - .82, y + .82, H1 + .62, H1 + .70); lathe_up(M, 'chrome', [(0, 2.22), (.22, 2.20), (.26, 2.12), (.62, 2.02), (.86, 1.80), (.88, 1.72), (.86, 1.64), (.88, 1.20), (.86, 1.12), (.88, .70), (.86, .62), (.88, .10), (.84, 0)][::-1], (32, 16, 8)[q], x, y, H1 + .70)
                if q < 2: M.tube('steel', [(x + .92, y, H1 + .85), (x + 1.15, y, H1 + .85), (x + 1.15, y, H1 + .32), (x + 1.15, y + 2.6, H1 + .32)], .035, 9)
            if q < 2: M.tube('steel', [(60.6, 69.1, H1 + .32), (73.4, 69.1, H1 + .32)], .04, 9)
        else:                                                                   # 浪板雙坡
            mt = 'gym_teal' if k == 'E' else 'metal_cream'; ym = (YN + YS) / 2 + .6; u, v, s, t = x0 + .4, x1 - .4, YN + .75, YS - .35
            for A in ([(v, t, H1 + .35), (u, t, H1 + .35), (u, ym, H1 + 1.7), (v, ym, H1 + 1.7)], [(u, s, H1 + .35), (v, s, H1 + .35), (v, ym, H1 + 1.7), (u, ym, H1 + 1.7)]): corr(M, mt, A, .42, .022)
            for x in (u, v): f = [(x, s, H1 + .05), (x, t, H1 + .05), (x, t, H1 + .35), (x, ym, H1 + 1.7), (x, s, H1 + .35)]; M.face(mt, f if x == v else f[::-1])
            M.tube(mt, [(u, ym, H1 + 1.72), (v, ym, H1 + 1.72)], .09, 8)
    for x0, x1, lift in ((53.905, 54.595, ZE), (77.605, 78.195, ZM)):              # 段與段之間凸出的白色翼牆與落水管（「國中部大樓」中央）
        M.lift = lift; M.box('wall_white', x0, x1, YN - .75, YS + .1, -5, H1 + .30); M.box('wall_grey', x0 - .05, x1 + .05, YN - .80, YS + .15, H1 + .30, H1 + .40)
        for i, x in enumerate((.16, .36, .54)): x += x0; M.tube('white_clean', [(x, YN - .83, -2), (x, YN - .83, H1 - .3 - i * FH * .5), (x, YN - .70, H1 - .1 - i * FH * .5)], .05, 9); [M.box('steel', x - .08, x + .08, YN - .84, YN - .75, z, z + .04, 'b') for z in (.6, 2.4, 4.2, 5.9)] if q == 0 else None

# ============ 天橋 ============
def bridge(M):
    """兩層天橋：接中段二、三樓走廊與國中部連廊；粉紅方柱與欄杆、淺青欄板、綠瓦小簷，上層露天"""
    q = Q(); pk = 'wall_pink'; R4 = rect(BX0, BX1, BY0, BY1)
    for x in (BX0 + .42, BX1 - .42):
        for y in PIERS:
            M.box(pk, x - .22, x + .22, y - .22, y + .22, -5, 6.52, 'td'); M.box('eave_teal', x - .235, x + .235, y - .235, y + .235, -5, .36, 'd')
            for z in (3.08, 6.58): M.box(pk, x - .30, x + .30, y - .30, y + .30, z - .74, z - .62)
    for z in (3.5, 7.0):
        M.box('wall_white', BX0, BX1, BY0, BY1, z - .42, z - .01, 't'); M.face('wall_grey', [(*p, z) for p in R4])
        for y in PIERS: M.box(pk, BX0 + .2, BX1 - .2, y - .16, y + .16, z - .80, z - .42, 't')
        for x in (BX0 + .42, BX1 - .42): M.box(pk, x - .14, x + .14, BY0, BY1 - .02, z - .72, z - .42, 't')
        for a, b in ((R4[1], R4[2]), (R4[3], R4[0])):
            L = M.edge(a, b); n = 4; w = L / n; M.box(pk, .01, L - .01, -.02, .30, z - .10, z + .10, 'd')
            roof_face(M, [(0, -.72, z - .52), (L, -.72, z - .52), (L, -.02, z - .12), (0, -.02, z - .12)], .20, .064, True, .24, 'roof_sage'); M.face('wall_white', [(0, -.70, z - .56), (0, .02, z - .43), (L, .02, z - .43), (L, -.70, z - .56)]); M.box('wall_white', 0, L, -.70, -.64, z - .62, z - .54, '')
            for i in range(n + 1):                                              # 方柱、深色柱頭、淺青實心欄板、一根粗橫桿（照片裡欄板與橫桿之間是空的）
                x = min(L - .10, max(.10, i * w)); M.box(pk, x - .10, x + .10, .04, .24, z + .10, z + 1.12, 'd')
                lathe_up(M, 'bracket', [(.075, 0), (.050, .025), (.078, .05), (.078, .17), (.060, .20), (0, .215)] if q < 2 else [(.07, 0), (.07, .17), (0, .215)], (16, 8, 5)[q], x, .14, z + 1.12)
                if i == n: continue
                s, t = i * w + .10, (i + 1) * w - .10; M.box('mint_panel', s, t, .09, .19, z + .10, z + .64, 'dlr'); M.box('mint_panel', s, t, .07, .21, z + .64, z + .70, 'lr'); M.box(pk, s, t, .06, .22, z + .92, z + 1.06, 'lr')
                if q < 2: M.box('black', (s + t) / 2 - .08, (s + t) / 2 + .08, .084, .088, z + .125, z + .165, 'b')
                if q == 0:                                                      # 欄板正反面的框線
                    for y in (.084, .190):
                        for u, v, g, h in ((s + .10, t - .10, .20, .222), (s + .10, t - .10, .53, .552), (s + .10, s + .122, .222, .53), (t - .122, t - .10, .222, .53)): M.box('mint_panel', u, v, y, y + .006, z + g, z + h, '')
            M.X = Matrix()
    if q < 2:
        for y in (52.4, 56.6): M.box('lamp', 64.7, 65.9, y - .05, y + .05, 2.99, 3.03); M.box('white', 64.67, 65.93, y - .08, y + .08, 3.03, 3.08, 't')
        for y in rib(BY0 + .1, PIERS[1] - .25, (34, 17)[q]): M.tube('white_clean', [(BX0 + .42, y, -.2), (BX0 + .42, y, 2.75)], .014, 6, cap=False)        # 連廊口的直條鐵窗
        for z in (.05, 1.4, 2.72): M.box('white_clean', BX0 + .40, BX0 + .44, BY0, PIERS[1] - .22, z, z + .04, '')
        for x in (BX0 + .70, BX1 - .70): pipe_ = [(x, PIERS[2], -2), (x, PIERS[2], 6.55)]; M.tube('white_clean', pipe_, .05, 9)
    for f in (0, 1): M.X = Matrix.Translation((0, YW, f * FH)); rail(M, 59.2, BX0 - .10, -2.10, FH - .006, 2, (1, 1)); rail(M, BX1 + .10, SEC['M'][1], -2.10, FH - .006, 6, (1, 1))      # 橋口沒有欄板，只補兩側
    M.X = Matrix()
rib = lambda a, b, n: [mix(a, b, (i + .5) / n) for i in range(n)]

# ============ 北側步道：花台、階梯、坡道 ============
def kerb(M, P, h=.30):
    """混凝土塊花台：下層略內縮、上層壓頂，每塊約 1 m"""
    for a, b in zip(P, P[1:]):
        a, b = V((*a, 0)), V((*b, 0)); n = max(1, round((b - a).length / (1.05, 1.05, 4)[Q()])); e = (b - a).normalized(); w = V((-e.y, e.x, 0)); g = e * .006
        for i in range(n):
            p, r = a.lerp(b, i / n) + g, a.lerp(b, (i + 1) / n) - g; F = lambda d: [tuple(v)[:2] for v in (p - w * d, r - w * d, r + w * d, p + w * d)]
            M.stack('concrete', [(F(.09), -.35), (F(.09), h * .55)]); M.stack('wall_grey', [(F(.13), h * .55), (F(.14), h * .60), (F(.14), h * .95), (F(.12), h)])
def garden(M):
    q = Q(); M.lift = Tn.H
    for x0, x1, y in BEDS: kerb(M, [(x0, 59.2), (x0, y + .8), (x0 + .8, y), (x1 - .8, y), (x1, y + .8), (x1, 59.2)]); M.face('soil', [(x0, 59.3, .17), (x0, y + .8, .17), (x0 + .8, y, .17), (x1 - .8, y, .17), (x1, y + .8, .17), (x1, 59.3, .17)])
    kerb(M, [(20.5, 51.1), (50.5, 51.1)], .22)
    handrail(M, [(SX0 - .2, SY0 - .32, 0), (SX1 + .3, SY0 - .32, 0)], .95, 'steel', 1.1); z0, z1 = Tn.H(SX0 - .3, 54.5), Tn.H(SX1 + .3, 54.5) + .02; M.lift = 0
    # 粉紅磚階梯與兩側青綠磚斜牆
    n, run, rise = NST, (SX1 - SX0) / NST, (z1 - z0) / NST
    for i in range(n):
        a, z = SX0 + i * run, z0 + (i + 1) * rise; M.box('tile_blush', a, SX1 + .02 if i == n - 1 else a + run + .02, SY0, SY1, z - rise - (.3 if i == 0 else .02), z, 'dfb')
        if q == 0: M.box('stone_rail', a - .012, a + .045, SY0 + .02, SY1 - .02, z + .002, z + .010, 'd')
    for y0, y1 in ((SY0 - .22, SY0), (SY1, SY1 + .22)):
        B = [(SX0 - .25, z0 - .4), (SX1 + .1, z0 - .4), (SX1 + .1, z1 + .42), (SX1 - .2, z1 + .42), (SX0 - .25, z0 + .42)]; M.face('tile_teal', [(x, y0, z) for x, z in B]); M.face('tile_teal', [(x, y1, z) for x, z in B][::-1])
        for (a, u), (b, v) in ((B[1], B[2]), (B[2], B[3]), (B[3], B[4]), (B[4], B[0])): M.face('stone_rail', [(a, y0, u), (b, y0, v), (b, y1, v), (a, y1, u)][::-1])
    # 平台邊緣（階梯與校舍之間）的擋土牆，坡道口的綠色鐵網門
    M.box('concrete', SX1 - .02, SX1 + .22, SY1 + .22, YN - .02, z0 - .5, z1 + .10, 'd'); g = 'rail_teal'; x = SX0 + .05; h = Tn.H(x, 50.8)
    for y in (49.85, 51.75): M.box(g, x - .04, x + .04, y - .04, y + .04, h - .4, h + 1.95)
    for z in (.12, 1.0, 1.82): M.box(g, x - .025, x + .025, 49.9, 51.7, h + z, h + z + .05, '')
    if q < 2:
        k = (24, 12)[q]; [M.tube(g, [(x, y, h + .15), (x, y, h + 1.84)], .006, 4, cap=False) for y in rib(49.9, 51.7, k)]; [M.tube(g, [(x, 49.9, h + .17 + 1.64 * i / k), (x, 51.7, h + .17 + 1.64 * i / k)], .006, 4, cap=False) for i in range(k)]
    if q < 2: handrail(M, [(SX1 + .35, SY0 - .3, z1), (SX1 + .35, 49.9, Tn.H(SX1 + .35, 49.9))], .95, 'steel', 1.1)

# ============ 植栽 ============
def juniper(h, r, n):
    """修剪過的龍柏：由下往上的火焰狀枝團"""
    T = Tree('leaf_juniper'); T.limb([V((0, 0, -.3)), V((.02, 0, .1)), V((.05, .03, h * .3)), V((0, .04, h * .7))], .055, .02, 8, flare(4, .055, .02))
    for i in range(n):
        t = (i + .5) / n; a = i * 2.4 + R(-.3, .3); k = min(1, t * 5) ** .6 * (1 - t) ** .62 * 1.18; c = V((cos(a) * r * k * .80, sin(a) * r * k * .80, h * (.10 + .84 * t)))
        for j in range(20):
            b = a + R(-1.3, 1.3); o = V((cos(b) * R(.05, .30), sin(b) * R(.05, .30), R(-.16, .20))) * r; T.card(c + o, V((cos(b) * .55, sin(b) * .55, R(.7, 1.5))), R(.26, .42) * r * .74, V((0, 0, h * .4)), mix(.45, .92, t) * R(.72, 1.05), (0, 1, 2, 3, 2, 3), .5, .4, .10)
    return T
def ixora(n, rx, rz):
    """矮仙丹綠籬：綠葉間夾紅花"""
    T = Tree('leaf_red')
    for _ in range(n): a = R(0, 6.28); h = R(0, 1); r = math.sqrt(1 - h * h * .9) * R(.25, .85); T.card((cos(a) * r * rx, sin(a) * r * rx, h * rz * .8 - .05), V((cos(a) * .7, sin(a) * .7, R(.4, 1.1))), R(.34, .52) * rx, V((0, 0, -.3)), mix(.5, 1.1, h ** .8), (0, 1), .8, .45, .2)
    return T
def royal(M, H):
    """大王椰子：灰白光滑樹幹、綠色葉鞘、羽狀葉"""
    M.rich = True; q = Q(); K = [(0, .30), (.04, .25), (.12, .215), (.30, .22), (.50, .235), (.72, .20), (1, .155)]; M.tube('bark_royal', [(0, 0, -.3 if t == 0 else H * t) for t, _ in K], .2, (16, 9, 5)[q], cap=False, vs=1, rs=[r for _, r in K], raw=True, col=[(.95, 0, 0)] * 7)
    M.tube('leaf_stem', [(0, 0, H), (0, 0, H + .5), (0, 0, H + 1.35)], .16, (12, 7, 4)[q], cap=False, vs=1, rs=[.165, .15, .07], raw=True, col=[(1, .02, 0)] * 3); nf = (17, 15, 10)[q]
    for i in range(nf):
        a = i * 2.4 + R(-.15, .15); el = mix(1.35, -.10, i / (nf - 1)); d = V((cos(a), sin(a), 0)); L = R(2.7, 3.2); ph = R(0, 1); up = V((0, 0, 1)); s = d.cross(up); o = V((0, 0, H + 1.15 - .25 * i / nf)); sh = mix(1.0, .60, i / nf)
        P = lambda t: o + d * (L * t * mix(cos(el), 1, t * .55)) + up * (L * (sin(el) * t - 1.00 * t * t)); m = (7, 4, 3)[q]
        M.tube('leaf_stem', [P(k / m) for k in range(m + 1)], .030, (5, 3, 3)[q], .006, False, vs=1, raw=True, col=[(sh, .5 * k / m, ph) for k in range(m + 1)]); n = (46, 18, 7)[q]
        for j in range(n):
            t = .16 + .83 * (j + .5) / n; p = P(t); e = (P(min(1, t + .02)) - P(t - .02)).normalized(); l = .74 * (1 - abs(t - .5) ** 2 * 2.4) * (1, 1.05, 1.15)[q]; w = e * ((.024, .058, .15)[q])
            for g in (-1, 1): D = (s * g + e * .45 + up * R(-.15, .22)).normalized() * l; k = p + D * .55; z = p + D + up * (-.55 * l); c = [(sh * .8, .5 * t, ph)] * 2 + [(sh, .5 * t + .25, ph)] * 2; nr = [V((d.x * .4, d.y * .4, .9)).normalized()] * 4; uv = lambda f, h: (mix(.5, .472, f) + h * .0075, mix(.52, .93, f)); M.face('leaf_palm', [p - w, p + w, k + w * 1.25, k - w * 1.25], [uv(0, -1), uv(0, 1), uv(.55, 1), uv(.55, -1)], True, nr, c); M.face('leaf_palm', [k - w * 1.25, k + w * 1.25, z], [uv(.55, -1), uv(.55, 1), uv(.97, 0)], True, nr[:3], c[1:])      # 取扇葉貼圖上的一片小葉

# ============ 輸出、障礙物、擺放 ============
def build():
    for k in (0, 1): proto(f'RowBay_{k}', bay(k), .003)
    dp = Cl.T / 2 * (YS - YW) / Cl.D; proto('RowRail', lambda M: rail(M, 0, 2 * W0, -2.10, -.006, 6), .003); proto('RowFront', Cl.front(gallery, 'wall_white', ('wall_blue', .90), 'wood_tan', dp), .003); proto('RowBack', Cl.rear(back_parts, None, dp), .004)
    lods('Campus_Row', row, 'Buildings', 0); lods('Campus_Bridge', bridge, 'Buildings', .008, lift=ZM); lods('RowGarden', garden, 'Props', .006, lift=Tn.H)
    for i, (h, r) in enumerate(((2.7, .82), (2.2, .95))): random.seed(50 + i); T = juniper(h, r, 46); proto(f'Juniper_{i}', lambda M: T.emit(M))
    random.seed(60); X = ixora(95, .75, .80); proto('Ixora', lambda M: X.emit(M)); proto('RoyalPalm', lambda M: royal(M, 8.4))
    for k, (x0, x1, lift, nb) in SEC.items():
        w = (x1 - x0) / nb; i0, n0 = ROOMS[k]; one = lambda i, f: put('RowRail', x0 + i * w, YW, f * FH, 0, (w / W0, 1, 1), lift)        # 欄板兩個開間一組
        for f in range(3):
            for i in range(nb):
                if not i0 <= i < i0 + 2 * n0: put(f'RowBay_{f % 2}', x0 + i * w, YW, f * FH, 0, (w / W0, 1, 1), lift)
            if k != 'M' or f == 2: [one(i0 + 2 * i, f + 1) for i in range(n0)]                 # 中段二、三樓由天橋銜接，欄板在 bridge()
        if k == 'W': [one(i, 0) for i in (1, 3, 5)]                               # 西段地勢往西降，一樓走廊離地 0.3～1.2 m，補欄板（推估）
def walls(floors):
    """障礙物與地坪。回傳教室的排列（見 Cl.place_block）"""
    s = St.solid; f = lambda *a: floors.append([round(v, 3) for v in a]); out = []; s(19.6, 110.25, YS, YS + .25); s(53.9, 54.6, YN - .75, YS); s(77.6, 78.2, YN - .75, YS); s(61.9, 69.1, 43, 49.7)                          # 南面扶壁、翼牆、國中部連廊
    for k, (x0, x1, lift, nb) in SEC.items():                                   # 一樓走廊與教室開放，單一開間與柱子擋住
        w = (x1 - x0) / nb; i, n = ROOMS[k]; out.append(Cl.place_block(x0 + i * w, YW, 0, lift, s, f, n, 3, kind='Row', L=2 * w, W=YS - YW)); f(x0, x1, YN - .06, YW + .001, lift, lift, 0)
        for a, b in ((x0, x0 + i * w), (x0 + (i + 2 * n) * w, x1)): b - a > .01 and s(a, b, YW, YS)
        [s(x0 + j * w - .17, x0 + j * w + .17, YW - 2.05, YW - 1.71) for j in range(nb + 1)]
    s(78.2 + w, 110.25, YN - .15, YN + .15); s(110.0, 110.25, YN, YS)            # 西段走廊的欄板與西端
    for x in (BX0 + .42, BX1 - .42): [s(x - .24, x + .24, y - .24, y + .24) for y in PIERS]
    s(BX0 + .37, BX0 + .47, BY0, PIERS[1])
    for x0, x1, y in BEDS: s(x0 - .15, x1 + .15, y - .15, YN)
    s(20.4, 50.6, 50.95, 51.25); s(SX0 - .25, SX1 + .1, SY0 - .36, SY0); s(SX0 - .25, SX1 + .1, SY1, SY1 + .22); s(SX1 - .1, SX1 + .25, SY1 + .2, YN); s(SX0, SX0 + .1, 49.8, 51.8)
    z0, z1 = Tn.H(SX0 - .3, 54.5), Tn.H(SX1 + .3, 54.5) + .02; floors.append([SX0, SX1, SY0, SY1, round(z0 + .1, 3), round(z1, 3), 0]); return out
CLEAR = ((17.8, 81.5, 48.6, 59.3), (60.5, 70.5, 43, 59.3))
def place():
    """清掉步道與天橋範圍內隨機散布的樹，種上花台綠籬、龍柏與步道北側的大王椰子"""
    for n, I in INST.items():
        if n.startswith(('Rain', 'Terminalia', 'Shrub', 'Grass', 'Litter')): e = 2.6 if n[0] in 'RT' else .1; I[:] = [i for i in I if not any(a - e < i[0] < b + e and c - e < i[1] < d + e for a, b, c, d in CLEAR)]
    rnd = random.Random(77); u = rnd.uniform; put_ = lambda n, x, y, s, z=.15: put(n, x, y, z, u(0, 6.28), s)
    for k, (x0, x1, y) in enumerate(BEDS):
        n = round((x1 - x0 - 1.0) / .62)
        for i in range(n + 1): x = mix(x0 + .5, x1 - .5, i / n); red = (i + k * 5) % 13 > 7 if k else False; put_('Ixora' if red else f'Shrub_{i % 2 * 2}', x, y + .52 + u(-.06, .06), (u(.66, .78), u(.60, .70), u(.72, .86)) if red else (u(.52, .62), u(.46, .55), u(.62, .74)))
        for i in range(3): x = mix(x0 + 1.7, x1 - 1.7, i / 2); put_(f'Juniper_{(i + k) % 2}', x + u(-.2, .2), y + 1.18, u(.9, 1.1))
        for i in range(8): put_(f'Shrub_{i % 3}', mix(x0 + .6, x1 - .6, (i + .5) / 8), 58.85, (.42, .36, u(.42, .56)))
    for x, y, k in ((54.9, 57.6, 0), (55.8, 57.5, 2), (56.8, 57.6, 0), (55.2, 58.5, 2), (56.3, 58.6, 0), (57.3, 58.5, 2), (54.8, 58.9, 0)): put_(f'Shrub_{k}', x, y, (.62, .58, u(.62, .8)), .02)
    for x, y in ((59.0, 57.9), (60.0, 57.8), (59.5, 58.4)): put_('Shrub_1', x, y, (.42, .42, .5), .02)
    for i in range(6): put('RoyalPalm', 23.5 + i * 5.2 + u(-.2, .2), 49.9 + u(-.2, .2), 0, u(0, 6), u(.92, 1.10)); x, y = INST['RoyalPalm'][-1][:2]; St.solid(x - .28, x + .28, y - .28, y + .28)
    for i in range(34): put_(f'Shrub_{i % 3}', 21.2 + i * .86 + u(-.1, .1), 50.6 + u(-.12, .1), (.42, .42, u(.38, .5)), .02)
def grounds(sheet):
    sheet('wall_grey', 17.8, SX0, 51.2, 59.4, .024); sheet('wall_grey', SX0, SX1, 49.8, SY0, .024); sheet('wall_grey', SX1, 78.2, 50.6, 59.4, .024)

"""公園路往東：宿舍立面、花台矮牆、YouBike 站、學校後門、草坡與波浪木柵、對街機車列與小葉欖仁，以及路底的白色大樓。
座標同 2_build_scene.py；x 的絕對值就是沿公園路的里程。照片依據：「公園路(往東-宿舍／中段／中段-學校後門／尾段)」與兩張向西回看；
大樓、醫院附屬建築的輪廓與位置取自 OpenStreetMap，以路的直線段方向旋轉到模型座標（見 lib_terrain.straight）。
能走到的東西做 L0/L1/L2；走不到的只做一級外觀（landmark）"""
from lib_mesh import *; from lib_plants import Tree, flare; import lib_plants
from lib_street import sign, solid, cat, ccw, surf, landmark, pane, lathe, park_scooter, NORTH, SOUTH, EAST, WEST
Q = lambda: S.Q; H = Tn.H; RL = lambda x, y: H(x, -12)                             # RL：沿路物件以路緣高度為準
FLATS = (('bar_brown', (.050, .035, .028), .62, .15), ('louvre_green', (.205, .245, .185), .6, .1), ('glassblock', (.34, .40, .38), .18, 0), ('yb_orange', (.72, .125, .022), .42, 0), ('yb_yellow', (.80, .36, .020), .42, 0), ('tile_rose', (.44, .245, .195), .6, 0), ('dorm_rail', (.205, .135, .110), .7, 0))
def materials():
    """在 make_flat() 之前呼叫；接在 lib_street 之後"""
    for n in ('leaf_reed', 'leaf_red'): mat(n, n + '.png', rough=.7, cutout=True)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

GATE_X = -78.4                                                                   # 後門東側門柱；以東是緊貼路邊的木柵
APRON = -53.8                                                                    # 人行道在此結束，改為與路面同高的柏油空地
END = -262                                                                       # 木柵矮牆盡頭

# ============ 宿舍 (Building_Main) ============
def dorm(M, MB, FH, NB, win):
    q = Q(); HH = FH * 4 + .8; M.stack('brick_bldg', [(MB, -4), (MB, HH)]); L = M.edge(MB[0], MB[1]); bw = L / NB
    def band(x0, x1, z):                                                        # 樓板處的菱形砌磚花紋
        if q: return
        n = max(1, round((x1 - x0) / .27))
        for k in range(n): c = x0 + (k + .5) * (x1 - x0) / n; M.face('tile_pink', [(c - .11, -.008, z), (c, -.008, z - .11), (c + .11, -.008, z), (c, -.008, z + .11)])
    for i in range(NB + 1):
        x = i * bw
        if i and i % 2 == 0: continue                                           # 磚柱每兩個陽台一支（見「往東-宿舍」）
        M.box('brick_bldg', x - .30, x + .30, -.62, 0, -.6, HH - .35)
        if q < 2 and 0 < i < NB:                                                # 白色落水管與每層的橫接管
            M.tube('white', [(x + .40, -.10, 0), (x + .40, -.10, HH - .2)], .052, 10)
            for f in range(1, 4): M.tube('white', [(x + .40, -.10, f * FH - .4), (x + .85, -.10, f * FH - .46)], .030, 8); (M.tube('steel', [(x + .40, -.10, f * FH + 1.2), (x + .40, -.10, f * FH + 1.24)], .066, 10) if q == 0 else None)
    for i in range(NB):
        x = i * bw; a, b = x + .50, x + 2.45; Y = -1.25
        M.box('concrete', x + .30, x + bw - .30, -.14, 0, -.6, .35, 'b')
        # 一樓：水泥門框、灰綠直條格柵、白色牆基
        M.box('concrete', a, b, Y, 0, -.6, .62, 'b')
        for s, t in ((a, a + .16), (b - .16, b)): M.box('concrete', s, t, Y, 0, .62, FH - 1.0, 'tb')
        n = (17, 11, 0)[q]
        for k in range(n): u = a + .22 + k * (b - a - .44) / (n - 1); M.box('louvre_green', u - .028, u + .028, Y + .05, Y + .13, .62, 2.75, 'td')
        if q == 2: M.face('louvre_green', [(a + .16, Y + .08, .62), (b - .16, Y + .08, .62), (b - .16, Y + .08, 2.75), (a + .16, Y + .08, 2.75)])
        else: M.face('black', [(a + .16, -.02, .62), (b - .16, -.02, .62), (b - .16, -.02, 2.75), (a + .16, -.02, 2.75)])
        for z in (.70, 1.70, 2.66) if q == 0 else (): M.box('louvre_green', a + .16, b - .16, Y + .13, Y + .17, z, z + .05)
        win(M, x + 2.55, x + 2.95, 1.0, 2.5, 1)
        for f in range(1, 4):
            z = f * FH + .05; rail = z + .78; bot = z - (1.05 if f == 1 else .28)
            win(M, x + .58, x + 1.46, z + .30, z + 2.72, 1); win(M, x + 1.60, x + 2.02, z + .95, z + 2.72, 1); win(M, x + 2.55, x + 2.95, z + .60, z + 2.62, 1)
            M.box('glassblock', x + 2.09, x + 2.41, -.03, 0, z + .95, z + 2.72, 'b')
            if q == 0:
                for k in range(1, 9): M.box('white', x + 2.09, x + 2.41, -.036, -.03, z + .95 + k * .197 - .006, z + .95 + k * .197 + .006)
                M.box('white', x + 2.245, x + 2.257, -.037, -.03, z + .95, z + 2.72); M.box('brick_red', x + 2.50, x + 3.0, -.02, 0, z + .42, z + .54)
            band(x + 2.48, x + bw - .34, z + .20)
            top = rail if f < 3 else z + .30                                    # 陽台箱：清水灰泥，下緣中段挖空成倒 U 形
            M.box('concrete', a, b, Y, 0, bot, top, 'b')
            if f > 1:
                for s, t in ((a, a + .50), (b - .50, b)): M.box('concrete', s, t, Y, 0, z - 1.12, bot, 'tb')
                if q < 2: M.tube('steel', [(b, Y + .25, z - .95), (b + .50, Y + .25, z - 1.0)], .022, 6)
            if q == 0: M.box('concrete_dark', a - .02, b + .02, Y - .02, 0, top, top + .05)
            if f == 3: continue
            n = (22, 14, 0)[q]                                                  # 高低參差的褐色欄杆，三面
            for k in range(n): u = a + .04 + k * (b - a - .13) / (n - 1); M.box('dorm_rail', u, u + .052, Y + .03, Y + .075, top, top + .52 + .17 * ((k * 5 + i) % 7 in (0, 2, 3)) + .08 * (k % 2), 'd')
            for k in range(n // 2):
                y = Y + .16 + k * 1.0 / max(1, n // 2)
                for u in (a + .02, b - .06): M.box('dorm_rail', u, u + .04, y, y + .05, top, top + .52 + .12 * (k % 2), 'd')
            M.box('dorm_rail', a, b, Y + .075, Y + .105, top + .34, top + .39)
            if q == 2: M.face('dorm_rail', [(a, Y + .05, top), (b, Y + .05, top), (b, Y + .05, top + .6), (a, Y + .05, top + .6)])
    band(.3, L - .3, HH - .62)
    # 西側端牆：樓梯間格柵與小陽台（見「正門(正面)」左後方）
    L = M.edge(MB[1], MB[2]); M.box('louvre', 2.4, 2.52, -.45, 0, 4.6, HH - .8); M.box('louvre', 4.8, 4.92, -.45, 0, 4.6, HH - .8)
    for i in range(44): z = 4.7 + i * .21; M.box('louvre', 2.5, 4.82, -.40, -.28, z, z + .10)
    for f in range(4):
        z = f * FH + .9
        for x in (5.3, 7.1): M.face('black', [(x, -.02, z), (x + 1.4, -.02, z), (x + 1.4, -.02, z + 2.0), (x, -.02, z + 2.0)]); M.box('white_wall', x - .05, x + 1.45, -.14, 0, z - .12, z); M.box('picket', x, x + 1.4, -.08, -.03, z + .75, z + .82)
        M.box('tile_teal', .3, 2.2, -.03, 0, z - .7, z - .4)
        if f: win(M, .5, 2.0, z, z + 1.8, 2)
    # 南側（校園面）與東側
    L = M.edge(MB[2], MB[3])
    for i in range(NB):
        x = i * bw; M.box('brick_bldg', x - .25, x + .25, -.35, 0, -.6, HH - .35)
        for f in range(4): z = f * FH + .95; win(M, x + .42, x + 1.52, z, z + 1.75, 2); win(M, x + 1.80, x + 2.90, z, z + 1.75, 2); M.box('concrete', x + .3, x + bw - .3, -.45, 0, z + 1.95, z + 2.08)
    L = M.edge(MB[3], MB[0])
    for f in range(4):
        z = f * FH + .95
        if f == 3: win(M, 1.9, 3.1, z + 1.0, z + 2.3, 2); win(M, 4.6, 5.8, z + 1.0, z + 2.3, 2)                      # 樓下被樓梯塔擋住
    M.X = Matrix(); hexagon(M, MB, FH, HH, win); stair(M, win)
    # 綠琉璃瓦兩坡屋頂：東西兩端是磚砌山牆（空拍圖只有一條貫通的屋脊，沒有斜脊）
    M.stack('tile_teal', [(off(MB, .05), HH - .05), (off(MB, 1.25), HH + .25), (off(MB, 1.3), HH + .45)]); p = [(*c, HH + .47) for c in off(MB, 1.3)]; ym = (MB[0][1] + MB[2][1]) / 2; zr = HH + 3.6; rl, rr = (p[0][0], ym, zr), (p[1][0], ym, zr)
    for F in ([p[0], p[1], rr, rl], [p[2], p[3], rl, rr]): roof_face(M, F, .46, .085, False, .55)
    x0, x1, y0, y1 = MB[0][0], MB[1][0], MB[0][1], MB[2][1]; zg = HH + .47 + (zr - HH - .47) * 1.3 / (ym - y0 + 1.3) - .12
    for x, s in ((x0, -1), (x1, 1)):
        g = [(x, y0, HH + .3), (x, y1, HH + .3), (x, y1, zg), (x, ym, zr - .12), (x, y0, zg)]; M.face('brick_bldg', g if s > 0 else g[::-1]); e = x + s * 1.3
        for yy, a, b in ((y0 - 1.3, HH + .47, zr), (y1 + 1.3, HH + .47, zr)):                                    # 出簷底面與封簷板
            u = [(x, yy, a - .06), (e, yy, a - .06), (e, ym, b - .06), (x, ym, b - .06)]; M.face('roof_green', u if (s > 0) == (yy > ym) else u[::-1])
            o = e + s * .03; w = [(o, yy, a - .22), (o, ym, b - .22), (o, ym, b + .06), (o, yy, a + .06)]; M.face('tile_teal', w if (s > 0) == (yy < ym) else w[::-1]); M.face('tile_teal', [(px - s * .08, py, pz) for px, py, pz in (w[::-1] if (s > 0) == (yy < ym) else w)])
    M.tube('roof_green', [rl, rr], .16, 8)
def hexagon(M, MB, FH, HH, win):
    """西南角的六角形突出（位置、輪廓與屋頂依空拍圖；校內側沒有照片，立面沿用南側的窗與樓板線）"""
    q = Q(); y = MB[2][1]; P = [(-24.9, y - .4), (-24.2, 16.9), (-25.7, 19.2), (-30.1, 19.2), (-31.6, 16.9), (-30.9, y - .4)]; M.stack('brick_bldg', [(P, -4), (P, HH - .3)])
    for i in range(1, 4):
        L = M.edge(P[i], P[i + 1]); [M.box('brick_bldg', u, v, -.12, 0, -.6, HH - .5, 'b') for u, v in ((.02, .34), (L - .34, L - .02))]
        for f in range(4):
            z = f * FH + .95; w = (L - .9) / (2 if L > 4 else 1); M.box('concrete', .36, L - .36, -.30, 0, z + 1.90, z + 2.03, 'b'); M.box('tile_pink', .36, L - .36, -.02, 0, z - .42, z - .28, 'b')
            for k in range(2 if L > 4 else 1): win(M, .45 + k * w + .08, .45 + (k + 1) * w - .08, z, z + 1.7, 3)
        if q < 2: M.tube('white', [(L - .18, -.19, 0), (L - .18, -.19, HH - .4)], .05, 10)
    M.X = Matrix(); e = [(-24.4, 14.6), (-23.1, 17.0), (-25.2, 20.1), (-30.6, 20.1), (-32.7, 17.0), (-31.4, 14.6)]; z = HH - .28; M.face('tile_teal', [(*p, z) for p in e][::-1])
    for a, b in zip(e, e[1:]): M.face('tile_teal', [(*a, z), (*b, z), (*b, z + .30), (*a, z + .30)])
    a, b, c, d, f, g = [(*p, z + .32) for p in e]; rl, rr = (-29.8, 17.0, HH + 2.0), (-26.0, 17.0, HH + 2.0)                    # 中央一條東西向短脊
    for F in ([b, c, rr, rr], [c, d, rl, rr], [d, f, rl, rl], [a, b, rr, rr], [f, g, rl, rl], [g, a, rr, rl]): roof_face(M, F, .46, .085, False, .55)
    M.tube('roof_green', [rl, rr], .13, 8); [M.tube('roof_green', [p, r], .10, 8) for p, r in ((c, rr), (d, rl), (b, rr), (f, rl))]
def stair(M, win):
    """東北角較低的樓梯塔：轉角大開口裝深色水平百葉，三層；南端接一座高出一截、往東凸的方塔（平面依空拍圖）"""
    q = Q(); x0, x1, y0, y1, h = -51.6, -47.0, 6.4, 14.0, 12.7; P = rect(x0, x1, y0, y1); M.stack('brick_bldg', [(P, -4), (P, h)]); M.stack('concrete', [(off(P, .05), h), (off(P, .05), h + .12), (off(P, -.12), h + .12)])
    B = rect(-52.4, -46.4, 13.8, 19.0); hb = h + 1.7; M.stack('brick_bldg', [(B, -4), (B, hb)]); M.stack('concrete', [(off(B, .05), hb), (off(B, .05), hb + .12), (off(B, -.12), hb + .12)])
    for e, W in ((1, ((1.0, 1.6), (2.8, 3.4))), (2, ((.9, 2.2), (3.6, 4.9))), (3, ((1.0, 1.6), (3.3, 3.9)))):                        # 方塔的西、南、東面：每層小窗與砌磚花帶
        L = M.edge(B[e], B[(e + 1) % 4])
        for f in range(4):
            z = f * 3.6 + .9; M.box('tile_pink', .1, L - .1, -.02, 0, z - .42, z - .28, 'b')
            for a, b in W: win(M, a, b, z + .2, z + 1.5, 1)
        if q < 2: M.tube('white', [(L - .5, -.09, 0), (L - .5, -.09, hb - .2)], .05, 10)
    M.X = Matrix()
    N = M.edge(P[0], P[1])                                                     # 北面：左端是東北轉角
    FL = [(1.35, 3.65), (5.05, 7.15), (8.6, 10.75)]; n = (13, 9, 0)[q]
    def louvre(a, b, z0, z1):
        M.face('black', [(a, -.012, z0), (b, -.012, z0), (b, -.012, z1), (a, -.012, z1)])
        for k in range(n): z = z0 + .06 + k * (z1 - z0 - .12) / (n - 1); c = [(a, -.10, z - .045), (b, -.10, z - .045), (b, -.03, z + .045), (a, -.03, z + .045)]; M.face('steel_dark', c); M.face('steel_dark', [(x, y + .012, w) for x, y, w in c][::-1]); M.face('steel_dark', [(a, -.10, z - .06), (b, -.10, z - .06), (b, -.10, z - .045), (a, -.10, z - .045)])
        for u in ((a, a + .05), (b - .05, b), ((a + b) / 2 - .02, (a + b) / 2 + .02)): M.box('steel_dark', *u, -.115, -.012, z0 - .03, z1 + .03)
    for z0, z1 in FL: louvre(.02, 2.55, z0, z1); louvre(3.0, 3.75, z0 + .2, z0 + 1.35); M.box('concrete', 0, 2.7, -.05, 0, z0 - .16, z0 - .04)
    M.box('steel_dark', 3.45, 4.45, -.05, 0, -.2, 2.15) if q == 2 else [M.box('steel_dark', 3.45 + k * .125, 3.56 + k * .125, -.055, 0, -.2, 2.15) for k in range(8)]          # 一樓鐵門
    for x in (2.78, 3.12): M.tube('white', [(x, -.09, 0), (x, -.09, h - .3)], .048, 10); [M.box('steel', x - .07, x + .07, -.10, 0, z, z + .035) for z in (1.6, 4.6, 7.6, 10.6)] if q == 0 else None
    if q < 2:
        M.tube('black', cat([(.1, -.03, 4.35), (1.4, -.03, 4.22), (2.8, -.05, 4.38), (4.5, -.03, 4.25)], 4), .014, 5)
        M.box('steel', 4.05, 4.1, -.55, 0, 3.0, 3.05); M.box('steel', 4.5, 4.55, -.55, 0, 3.0, 3.05)
    E_ = M.edge(P[3], P[0])                                                    # 東面：局部 x 由南往北，右端是轉角
    for z0, z1 in FL: louvre(E_ - 2.75, E_ - .02, z0, z1); win(M, 1.2, 1.75, z0 + .5, z0 + 1.7, 1); win(M, 3.1, 3.65, z0 + .5, z0 + 1.7, 1); M.box('concrete', E_ - 2.9, E_, -.05, 0, z0 - .16, z0 - .04)
    M.tube('white', [(E_ - 3.3, -.09, 0), (E_ - 3.3, -.09, h - .3)], .048, 10); M.X = Matrix()

# ============ 南側矮牆與柵欄 ============
def bars(M, x0, x1, y, z0, top, step=.16, w=.05, d=.085, m='bar_brown'):
    """直條木色柵欄，top(x) 是頂緣高度"""
    q = Q(); step = step * (1, 1.5, 3.2)[q]; w = w * (1, 1.45, 3.4)[q]; n = max(1, round((x1 - x0) / step))
    for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; M.box(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, top(x), 'd')
def coping(M, a, b, y0, y1, z0, z1, m='concrete_dark', step=1.2):
    """分塊的壓頂，近看有接縫"""
    n = max(1, round((b - a) / step)) if Q() < 2 else 1; g = .004 if Q() < 2 else 0
    for k in range(n): M.box(m, a + (b - a) * k / n + g, a + (b - a) * (k + 1) / n - g, y0, y1, z0, z1)
def weep(M, a, b, y, z, step=1.8):
    """擋土牆洩水孔：塑膠管頭與水漬"""
    for k in range(int((b - a) / step)):
        x = a + (k + .5) * step; M.tube('ac_white', [(x, y + .05, z), (x, y - .022, z - .006)], .026, 12, cap=False); M.tube('black', [(x, y + .05, z), (x, y - .004, z - .003)], .020, 10)
def planter_wall(M):
    """宿舍前的洗石子花台：牆面前後錯落，粉紅磚帶隨牆階梯升降，前方再一道低階"""
    q = Q(); y1 = -2.92
    seg = [(-57.0, -50.6, -3.45, 1.16, .80), (-50.6, -46.4, -3.45, 1.16, .95), (-46.4, -41.2, -4.30, .98, .62), (-41.2, -36.6, -3.62, 1.02, .78), (-36.6, -32.6, -4.30, .92, .50), (-32.6, -28.0, -3.45, .92, .66)]      # x0, x1, 牆面 y, 高, 磚帶高
    for i, (a, b, y, h, s) in enumerate(seg):
        M.box('aggregate', a, b, y, y1, -.1, h, 'dt'); coping(M, a - .02, b + .02, y - .03, y + .26, h, h + .06, step=.9); M.face('soil', [(a, y + .26, h + .018), (b, y + .26, h + .018), (b, y1, h + .018), (a, y1, h + .018)])
        n = max(1, round((b - a) / (.20, .40, 9)[q]))
        for k in range(n): M.box('tile_rose', a + (b - a) * k / n + .003, a + (b - a) * (k + 1) / n - .003, y - .014, y + .01, s, s + .095)
        if q < 2: weep(M, a, b, y, .22)
        if i: p = seg[i - 1]; u, v = sorted((s, p[4])); M.box('tile_rose', a - .05, a + .05, max(y, p[2]) - .014, max(y, p[2]), u, v + .095)
        for x in (a, b): M.box('tile_rose', x - .012, x + .012, y, y + .3, s, s + .095) if y < -4 else None
        if q == 0:
            for k in range(1, int((b - a) / 1.8)): x = a + k * 1.8; M.box('black', x - .006, x + .006, y - .004, y, .0, h - .02, 'tdb')
    for a, b in ((-53.2, -39.4), (-29.6, -28.2)):                               # 前方低階：花圃收邊
        M.box('aggregate', a, b, -5.30, -5.08, 0, .40, 'dt'); coping(M, a - .015, b + .015, -5.32, -5.06, .40, .445, step=.9); M.face('soil', [(a, -5.08, .33), (b, -5.08, .33), (b, -3.4, .33), (a, -3.4, .33)])
        for x, s in ((a, 1), (b, -1)): M.box('aggregate', min(x, x + s * .2), max(x, x + s * .2), -5.08, -3.5, 0, .40, 'dt')
def tall_wall(M):
    """YouBike 站後方：洗石子擋土牆＋高直條木柵＋細鐵欄"""
    q = Q(); a, b = -74.4, -57.0; M.box('aggregate', a, b, -3.42, -2.92, -.1, 1.62, 'dt'); coping(M, a, b, -3.46, -2.88, 1.62, 1.70, step=1.2)
    if q < 2: weep(M, a, b, -3.42, .35); weep(M, a + .9, b, -3.42, .95)
    bars(M, -66.0, b, -3.02, 1.70, lambda x: 4.05 + .05 * sin(x * 9), .15, .065, .05); [M.box('bar_brown', -66.0, b, -3.0, -2.93, z, z + .07) for z in (2.0, 3.7)]
    n = (70, 60, 0)[q]
    for i in range(n): x = -66 + (i + .5) * 9 / n; M.box('steel_dark', x - .009, x + .009, -3.309, -3.291, 1.70, 2.42, 'td'); (M.tube('steel_dark', [(x, -3.30, 2.40), (x, -3.30, 2.425), (x, -3.30, 2.44), (x, -3.30, 2.46), (x, -3.30, 2.55)], .014, 8, rs=[.010, .018, .012, .021, .002]) if q == 0 else None)
    for z in (1.82, 2.34): M.box('steel_dark', -66, b, -3.315, -3.285, z, z + .025)
    if q < 2:
        for x in range(-73, -57, 2): M.box('black', x - .006, x + .006, -3.424, -3.42, 0, 1.6, 'tdb')
def wave(x): return 1.93 + .20 * sin(x * .62) + .09 * sin(x * 1.37 + 1.1)
def wave_fence(M):
    """後門以東：抿石矮牆上的直條柵欄，頂緣成波浪（見「往東-尾段」）"""
    q = Q(); a, b = END, GATE_X - .62
    M.box('granite_grey', a, b, -10.30, -9.92, -.1, .84, 'dt'); M.box('concrete_dark', a, b, -10.33, -9.89, .84, .885, 'd')
    bars(M, a, b, -10.10, .97, wave)
    for z in (.93, 1.52): M.box('bar_brown', a, b, -10.05, -9.99, z, z + .07)
    n = round((b - a) / 2.6)
    for i in range(n + 1): x = a + .06 + i * (b - a - .12) / n; M.box('bar_brown', x - .055, x + .055, -10.19, -10.01, .885, wave(x) + .02, 'd'); (M.box('black', x - .006, x + .006, -10.303, -10.30, .0, .83, 'tdb') if q == 0 else None)

# ============ 學校後門 ============
def back_gate(M):
    q = Q(); y0, y1 = -10.42, -9.80; X = GATE_X; piers = (X - .62, X + 3.55, X + 5.35)              # 三支抿石方柱；其間為雙開鐵柵門與小門
    for x in piers:
        P = rect(x, x + .62, y0, y1); M.stack('granite_grey', [(P, -.1), (P, 1.52)], False); M.stack('concrete_dark', [(off(P, -.012), 1.52), (off(P, -.012), 1.545)], False); M.stack('granite_grey', [(P, 1.545), (P, 1.78), (off(P, -.02), 1.80)])
        if q == 0: M.stack('concrete_dark', [(off(P, .003), .74), (off(P, .003), .752)], False)
    y = -10.1
    def leaf(a, b, h, board=False):
        M.box('steel_dark', a + .02, b - .02, y - .022, y + .022, .06, .36); M.box('steel', a, b, y - .03, y + .03, h - .05, h); M.box('steel', a, b, y - .025, y + .025, .80, .87)
        for u in (a, b - .055): M.box('steel', u, u + .055, y - .03, y + .03, .06, h)
        n = max(2, round((b - a) / (.13, .17, .36)[q])); r = (.013, .015, .03)[q]
        for i in range(1, n): u = a + (b - a) * i / n; M.box('steel', u - r, u + r, y - .013, y + .013, .36, h - .05, 'td')
        if q == 0:
            for z in (.45, 1.25): M.tube('steel_dark', [(a - .01, y, z), (a - .01, y, z + .13)], .020, 10)
    a, c, b = X + .02, X + 1.785, X + 3.53; leaf(a, c - .012, 1.50); leaf(c + .012, b, 1.50); M.box('orange', c + .7, b, y - .034, y + .034, 1.50, 1.535)
    if q == 0:
        M.tube('steel', [(c - .09, y - .05, .95), (c - .09, y - .05, 1.12)], .013, 8); M.tube('steel', [(c - .20, y - .05, 1.03), (c + .20, y - .05, 1.03)], .012, 8); M.box('bronze', c - .035, c + .035, y - .085, y - .055, .93, 1.0); M.tube('steel', [(c + .07, y - .04, .02), (c + .07, y - .04, .62)], .011, 8)
    a, b = X + 4.19, X + 5.33; leaf(a, b, 1.55); sign(M, 'gate_notice', ((a + b) / 2, y - .055, 1.19), NORTH, b - a - .04, .80, 'white', .02); M.box('steel_dark', a + .02, b - .02, y - .04, y + .04, .70, .78)
    # 白漆斑駁的水泥圍牆，往後轉與擋土牆相接，轉角有一扇深色鐵門
    a, b = X + 5.97, -66.0; M.box('concrete', a, b, -10.32, -10.06, -.1, 1.56, 'dt'); M.box('concrete_dark', a, b, -10.35, -10.03, 1.56, 1.64); M.box('concrete', b - .26, b, -10.06, -3.42, -.1, 1.56, 'dt'); M.box('concrete_dark', b - .29, b + .03, -10.06, -3.42, 1.56, 1.64)
    M.box('concrete', b - .30, b + .04, -5.2, -4.9, 0, 2.2); M.box('bar_brown', b - .02, b + .05, -4.9, -3.46, .05, 2.05); M.box('bar_brown', b - .34, b + .065, -4.9, -3.46, 2.05, 2.15)
    sign(M, 'peel', ((a + b) / 2 - .3, -10.323, .86), NORTH, b - a - .9, 1.30, None); sign(M, 'peel2', (b + .003, -7.6, .85), WEST, 3.6, 1.30, None)
    M.box('steel_dark', X + 3.7, X + 4.9, -10.95, -10.55, 0, .012) if q == 2 else [M.box('steel_dark', X + 3.7 + k * .075, X + 3.74 + k * .075, -10.95, -10.55, 0, .014) for k in range(16)]                     # 門前水溝蓋
def lane_wall(M):
    """後門坡道西緣：紅磚牆與水泥柱，隨坡階梯升高；牆後鐵皮棚"""
    q = Q(); x0, x1 = -74.68, -74.42; Y = [-9.8 + i * 3.0 for i in range(48)]
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        lo = min(H(-75.2, a), H(-75.2, b), H(-74.0, a), H(-74.0, b)); hi = max(H(x, y) for x in (-75.2, -73.9) for y in (a, b)); t = hi + 1.30
        M.box('concrete_dark', x0 - .03, x1 + .03, a, b, lo - .4, hi + .16); M.box('brick_red', x0, x1, a + .16, b - .16, hi + .16, t, 'tdfb'); M.box('concrete', x0 - .04, x1 + .04, a - .16, a + .16, lo - .45, t + .10); M.box('concrete', x0 - .03, x1 + .03, a + .16, b - .16, t, t + .09)
        if q == 0:
            for z in (.45, .85): M.box('concrete', x0 - .006, x1 + .006, a + .16, b - .16, hi + z, hi + z + .02)
    n = (52, 20, 1)[q]; ya, yb = 5.0, 20.5; z0 = H(-72, 12) + 2.7                 # 鐵皮棚：波浪板
    for i in range(n):
        a, b = ya + (yb - ya) * i / n, ya + (yb - ya) * (i + 1) / n; k = .03 * (1 if i % 2 else -1) * (q < 2)
        for s in (1, -1): M.face('steel_dark', [(-74.3, a, z0 + k), (-69.6, a, z0 + .55 + k), (-69.6, b, z0 + .55 - k), (-74.3, b, z0 - k)][::s], smooth=True)
    for y in (ya + .1, (ya + yb) / 2, yb - .1):
        for x, z in ((-74.1, z0 - .05), (-69.8, z0 + .5)): M.tube('steel', [(x, y, H(x, y) - .1), (x, y, z)], .038, 8)
        M.tube('steel', [(-74.1, y, z0 - .08), (-69.8, y, z0 + .46)], .030, 6)

# ============ YouBike ============
def bike(col):
    """YouBike 2.0：白色低跨車架、前置物籃、彩色後擋泥板與裙板。車頭朝 +X"""
    def f(M):
        q = Q(); WR, xr, xf = .325, -.53, .55; ring = lambda x, r, w, m, n, seg: M.tube(m, [(x + r * cos(2 * pi * k / n), 0, WR + r * sin(2 * pi * k / n)) for k in range(n + 1)], w, seg, cap=False)
        for x in (xr, xf):
            n = (40, 16, 8)[q]; ring(x, WR - .021, .021, 'rubber', n, 8); (ring(x, WR - .050, .011, 'steel', n, 6) if q < 2 else None); M.tube('steel_dark', [(x, -.055, WR), (x, .055, WR)], .032, 10)
            for k in range((28, 10, 0)[q]): t = 2 * pi * k / (28, 10, 1)[q]; s = .03 * (-1) ** k; M.tube('steel', [(x + .03 * cos(t + s * 9), s, WR + .03 * sin(t + s * 9)), (x + .275 * cos(t), 0, WR + .275 * sin(t))], .0022, 3, cap=False, raw=True)
        w = 'white_clean'; bb = (-.06, 0, .30); st = (-.23, 0, .74); hd = (.36, 0, .80); hb = (.405, 0, .64)
        M.tube(w, cat([hb, (.28, 0, .50), (.12, 0, .37), bb], 4), .034, 12); M.tube(w, cat([(hd[0] - .004, 0, hd[2] - .03), (.24, 0, .62), (.09, 0, .49), (-.10, 0, .44)], 4), .026, 10); M.tube(w, [bb, st], .024, 12); M.tube(w, [hb, hd], .030, 12)
        for s in (-1, 1): M.tube(w, [(bb[0], s * .03, bb[2]), (xr + .10, s * .062, WR), (xr, s * .062, WR)], .014, 8); M.tube(w, [(-.165, s * .02, .58), (xr, s * .062, WR)], .011, 8); M.tube(w, cat([(.425, s * .02, .60), (.45, s * .055, .57), (xf - .015, s * .058, .42), (xf, s * .058, WR)], 3), .015, 8)
        # 座墊、座管、龍頭
        M.tube('steel', [st, (-.275, 0, .90)], .0145, 10); G = [[(x, y * wd, z + .012 * (1 - abs(y)) - .035 * abs(y) ** 3) for y in (-1, -.6, 0, .6, 1)] for x, wd, z in cat([(-.41, .055, .945), (-.38, .095, .955), (-.29, .088, .95), (-.20, .045, .948), (-.12, .022, .945)], 3)]
        surf(M, 'vinyl', G); surf(M, 'plastic_dk', [[(x, y, z - .035) for x, y, z in r] for r in G], True); M.tube('vinyl', [r[0] for r in G], .016, 6); M.tube('vinyl', [r[-1] for r in G], .016, 6)
        M.tube('steel', [hd, (.325, 0, .98)], .015, 10); B = cat([(.16, -.30, 1.03), (.25, -.24, 1.035), (.325, -.09, .995), (.325, .09, .995), (.25, .24, 1.035), (.16, .30, 1.03)], 3); M.tube('steel', B, .011, 8)
        for s in (-1, 1): M.tube('black', [(.10, s * .325, 1.028), (.20, s * .275, 1.034)], .017, 10); (M.tube('steel_dark', [(.24, s * .235, 1.02), (.17, s * .33, .995)], .006, 6) if q < 2 else None)
        # 前籃：深色網籃，前緣掛彩色飾板
        z0, z1 = .72, .97; lo = [(.41, -.13), (.60, -.13), (.60, .13), (.41, .13)]; hi = [(.39, -.18), (.68, -.18), (.68, .18), (.39, .18)]; loop = lambda P, z: [(x, y, z) for x, y in P + P[:1]]
        for t in ((0, .25, .5, .75, 1), (0, .5, 1), (1,))[q]: M.tube('plastic_dk', loop([(mix(a, c, t), mix(b, d, t)) for (a, b), (c, d) in zip(lo, hi)], mix(z0, z1, t)), .0055 if t < 1 else .009, 5)
        if q < 2:
            for (a, b), (c, d), (e, g), (h, i) in zip(lo, lo[1:] + lo[:1], hi, hi[1:] + hi[:1]):
                n = (9, 4)[q]; [M.tube('plastic_dk', [(mix(a, c, k / n), mix(b, d, k / n), z0), (mix(e, h, k / n), mix(g, i, k / n), z1)], .0035, 4, cap=False, raw=True) for k in range(n)]
        M.box('plastic_dk', .41, .60, -.13, .13, z0 - .008, z0); M.box(col, .672, .690, -.12, .12, .84, .945); M.tube('lens_clear', [(.63, 0, .70), (.66, 0, .70)], .030, 12)
        # 彩色後擋泥板＋兩側裙板；前擋泥板
        n = (18, 8, 4)[q]; R0 = .352; A = [mix(-.10, pi * .93, k / n) for k in range(n + 1)]
        G = [[(xr + (R0 + .012 * (1 - v * v)) * cos(t), .052 * v, WR + (R0 + .012 * (1 - v * v)) * sin(t)) for v in (-1, -.5, 0, .5, 1)] for t in A]; surf(M, col, G); surf(M, 'plastic_dk', [[(x * 1, y, z - .004) for x, y, z in r] for r in G], True)
        for s in (-1, 1):
            K = [[(xr + r * cos(t), s * (.056 + .006 * j), WR + r * sin(t)) for j, r in enumerate((R0, .25 - .05 * sin(t * 2) * (t < pi / 2)))] for t in A[:int(n * .74) + 1]]; surf(M, col, K, s < 0); surf(M, col, [[(x, y - s * .005, z) for x, y, z in r] for r in K], s > 0)
        G = [[(xf + .350 * cos(t), .036 * v, WR + .350 * sin(t) + .008 * (1 - v * v)) for v in (-1, 0, 1)] for t in (mix(.25, 2.75, k / n) for k in range(n + 1))]; surf(M, w, G); surf(M, w, [[(x, y, z - .004) for x, y, z in r] for r in G], True)
        M.box('lens_red', xr - R0 - .030, xr - R0 - .010, -.035, .035, WR + .10, WR + .16); M.box('plastic_dk', -.42, -.33, -.035, .035, .66, .72)
        # 曲柄、踏板、鏈蓋、側柱、智慧車機
        lathe(M, 'steel_dark', [(.0, -.045), (.085, -.045), (.095, -.035), (.085, -.028), (.0, -.028)], (26, 10, 6)[q], (bb[0], 0, bb[2])); M.tube('plastic_dk', [(bb[0], -.045, bb[2] + .055), (xr, -.045, WR + .035)], .016, 6); M.tube('plastic_dk', [(bb[0], -.045, bb[2] - .055), (xr, -.045, WR - .035)], .016, 6)
        for s in (-1, 1): e = (bb[0] + s * .12, s * .085, bb[2] - s * .11); M.tube('steel', [(bb[0], s * .06, bb[2]), e], .011, 8); M.box('black', e[0] - .045, e[0] + .045, min(e[1], e[1] + s * .10), max(e[1], e[1] + s * .10), e[2] - .013, e[2] + .013)
        M.tube('steel_dark', [(-.13, .05, .29), (-.18, .16, .012)], .010, 8); M.box('plastic_dk', .30, .37, -.055, .055, .985, 1.075); M.face('glass_blue', [(.302, -.040, 1.079), (.366, -.040, 1.079), (.366, .040, 1.079), (.302, .040, 1.079)])
        if q == 0:
            for s in (-1, 1): M.tube('black', cat([(.21, s * .25, 1.02), (.36, s * .12, .96), (.44, s * .03, .80), (.47, s * .05, .60)], 5), .0045, 5)
    return f
def dock(M):
    """車柱：矮方柱，頂面斜、有感應面板"""
    q = Q(); P = rect(-.075, .075, -.10, .10, .025); M.stack('steel_dark', [(rect(-.12, .12, -.15, .15, .02), 0), (rect(-.12, .12, -.15, .15, .02), .025)]); M.stack('alu', [(P, .02), (P, .66), (off(P, -.01), .69)]); M.box('white_clean', -.082, -.074, -.07, .07, .34, .62); M.box('yb_yellow', -.084, -.080, -.055, .055, .52, .60)
    if q: return
    M.X = Matrix.Translation((-.085, 0, .44)) @ Matrix.Rotation(-pi / 2, 4, 'Y')
    for r0, r1, m, z in ((.045, .040, 'black', .002), (.026, .022, 'glass_blue', .006), (.012, .008, 'lamp', .010)): M.tube(m, [(0, 0, -.02 - z), (0, 0, z)], r0, 24, r1)
    M.X = Matrix(); M.tube('steel', [(-.10, 0, .30), (-.075, 0, .30)], .022, 20)
    for x in (-.095, .095):
        for y in (-.125, .125): M.tube('steel', [(x, y, .024), (x, y, .040)], .012, 12)
    for k in range(6): M.box('steel_dark', -.03, .03, .100, .103, .10 + k * .03, .115 + k * .03)
    for z in (.20, .60): M.tube('steel_dark', [(c[0], c[1], z) for c in P + P[:1]], .004, 6, cap=False)

# ============ 沿路小物 ============
def props(M):
    q = Q(); M.lift = H
    # 家長接送區指示牌、黃黑警示桿上的號誌控制箱（見「往東-中段」右側）
    M.tube('steel', [(-50.4, -9.6, 0), (-50.4, -9.6, 2.95)], .038, 12); sign(M, 'pickup_e', (-50.4, -9.66, 2.55), NORTH, 1.62, .92, 'steel', .02)
    M.hazard((-55.2, -9.5, .70), (-55.2, -9.5, 1.75), .046, 14); M.tube('steel', [(-55.2, -9.5, 0), (-55.2, -9.5, 2.75)], .043, 14)
    M.stack('steel', [(rect(-55.48, -54.92, -9.72, -9.44, .03), 1.95), (rect(-55.48, -54.92, -9.72, -9.44, .03), 2.72), (rect(-55.44, -54.96, -9.69, -9.47, .03), 2.76)])
    if q == 0:
        M.box('steel_dark', -55.46, -54.94, -9.726, -9.722, 2.32, 2.33); [M.tube('steel', [(x, -9.63, 2.45 + s), (x, -9.58, 2.45 + s)], .010, 8) for x in (-50.44, -50.36) for s in (0, .28)]; M.tube('black', cat([(-55.2, -9.44, 1.98), (-55.2, -9.40, 1.6), (-55.21, -9.445, .9), (-55.2, -9.45, 0)], 5), .012, 6)
        for x in (-50.4, -55.2): M.tube('concrete', [(x, -9.55, -.02), (x, -9.55, .02)], .13, 18); [M.tube('steel_dark', [(x + .09 * cos(t), -9.55 + .09 * sin(t), .015), (x + .09 * cos(t), -9.55 + .09 * sin(t), .045)], .009, 6) for t in (k * pi / 2 + .4 for k in range(4))]
    # 對街：學校路段黃牌、停車收費箱、候車亭
    M.tube('steel', [(-45.5, -28.4, 0), (-45.5, -28.4, 3.4)], .038, 12); [sign(M, 'school_zone', (-45.5 + .045 * cos(f), -28.4, 2.9), f, .62, 1.05, 'steel', .012) for f in (EAST, WEST)]
    x, y = -139.2, -28.0; P = rect(x - .21, x + .21, y - .16, y + .16, .04); M.tube('white', [(x, y, 0), (x, y, .9)], .075, 16); M.stack('white', [(P, .78), (P, 2.02), (off(P, -.02), 2.05)]); M.stack('concrete', [(rect(x - .35, x + .35, y - .3, y + .3, .04), 0), (rect(x - .35, x + .35, y - .3, y + .3, .04), .17)]); sign(M, 'pay', (x, y + .168, 1.55), SOUTH, .34, .62, None)
    if q == 0:
        for z in (.86, 1.16): M.box('steel_dark', x - .15, x + .15, y + .160, y + .165, z, z + .015)
        M.tube('steel', [(x + .13, y + .16, 1.05), (x + .13, y + .18, 1.05)], .016, 14); [M.box('steel_dark', x - .215, x - .208, y - .1, y + .1, 1.7 + k * .04, 1.715 + k * .04) for k in range(5)]
    x0, x1, yb, yf = -30.6, -25.4, -30.05, -28.65                              # 往西方向的簡易候車亭：單排柱、深綠薄頂
    for x in (x0 + .5, (x0 + x1) / 2, x1 - .5):
        M.tube('green_box', [(x, yb + .2, 0), (x, yb + .2, 2.45)], .055, 14); M.tube('green_box', cat([(x, yb + .2, 2.2), (x, yb + .45, 2.42), (x, yf + .1, 2.55)], 4), .035, 10)
        if q == 0: M.tube('steel', [(x, yb + .2, 0), (x, yb + .2, .02)], .12, 18)
    n = (24, 10, 2)[q]
    for i in range(n):
        a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); k = .012 * (-1) ** i * (q < 2)
        for s, d in ((1, 0), (-1, -.018)): M.face('green_box', [(a, yb, 2.50 + k + d), (b, yb, 2.50 - k + d), (b, yf + .2, 2.66 - k + d), (a, yf + .2, 2.66 + k + d)][::s], smooth=True)
    M.box('green_box', x0, x1, yb - .02, yb, 2.44, 2.56); M.box('green_box', x0, x1, yf + .2, yf + .22, 2.56, 2.70)
    M.box('white_clean', -29.4, -26.6, -29.5, -29.08, .42, .47); [M.box('concrete', x - .1, x + .1, -29.44, -29.14, 0, .42) for x in (-29.0, -27.0)]
    M.box('steel', -25.2, -25.1, -29.6, -29.0, 0, 2.1); [sign(M, 'bus_panel', (-25.15 + .055 * cos(f), -29.3, 1.45), f, .54, .80, None) for f in (EAST, WEST)]
    M.lift = 0

# ============ 植物 ============
def canopy(T, n, c, rx, rz, s0, s1, cells, lo=-.35, power=.45):
    """橢球樹冠：葉卡集中在外殼"""
    for _ in range(n):
        a = R(0, 6.28); h = R(lo, 1); r = math.sqrt(max(0, 1 - h * h)); k = R(0, 1) ** power * R(.92, 1.06); bump = 1 + .13 * sin(a * 3 + h * 4 + c[0]) + .08 * sin(a * 7)
        p = V((c[0] + cos(a) * r * rx * k * bump, c[1] + sin(a) * r * rx * k * bump, c[2] + h * rz * k)); d = V((cos(a) * r, sin(a) * r, h * .8 + .25)) + V((R(-.6, .6), R(-.6, .6), R(-.5, .5))); T.card(p, d, R(s0, s1), V((c[0], c[1], c[2] - rz * .5)), mix(.36, 1.05, min(1, max(0, (h - lo) / (1 - lo))) ** .7) * mix(.55, 1.05, k), cells, .7, .5, .25)
def limb(T, a, b, r, r1, wob=.18, n=7, seg=9):
    a, b = V(a), V(b); L = (b - a).length; T.limb([a.lerp(b, i / n) + V((R(-1, 1), R(-1, 1), R(-.6, .6))) * wob * L * .12 * sin(pi * i / n) + V((0, 0, L * .10 * sin(pi * i / n))) for i in range(n + 1)], r, r1, seg)
def banyan():
    """牆內老榕：多股幹、氣根、濃密外傾的樹冠"""
    T = Tree('leaf_shrub')
    for i in range(6): a = i * 1.05; T.limb([V((.34 * cos(a) * (1 - t * .5), .34 * sin(a) * (1 - t * .5), -.4 + t * 3.3)) + V((R(-.05, .05), R(-.05, .05), 0)) for t in (0, .2, .4, .6, .8, 1)], .24, .16, 11, flare(6, .22, .15, .9))
    for i in range(9):
        a = i * .7 + R(-.2, .2); L = R(3.0, 5.0); e = (cos(a) * L, sin(a) * L, R(4.4, 6.2)); limb(T, (0, 0, R(2.3, 3.2)), e, .15, .05)
        for _ in range(3): t = R(.4, .9); limb(T, V((0, 0, 2.9)).lerp(V(e), t), V(e) + V((R(-1.4, 1.4), R(-1.4, 1.4), R(.3, 1.6))), .055, .015, n=5, seg=6)
        for _ in range(4): t = R(.35, .95); p = V((0, 0, 2.9)).lerp(V(e), t); l = R(.8, 2.2); T.limb([p, p + V((R(-.05, .05), R(-.05, .05), -l * .5)), p + V((R(-.1, .1), R(-.1, .1), -l))], .014, .005, 4)
    canopy(T, 2700, (0, 0, 5.6), 5.6, 3.2, .85, 1.35, (0, 1)); canopy(T, 500, (1.6, -1.8, 4.6), 3.4, 2.0, .8, 1.2, (0, 1, 2)); return T
def bush_tree(h, r):
    """山坡果樹：短幹、渾圓的濃綠樹冠"""
    T = Tree('leaf_shrub'); T.limb([V((0, 0, -.4)), V((0, 0, .1)), V((.05, .03, h * .16)), V((.12, -.05, h * .32))], .20, .15, 12, flare(4, .19, .14))
    for i in range(7): a = i * .9; limb(T, (.1, 0, h * .28), (cos(a) * r * .62, sin(a) * r * .62, h * R(.5, .78)), .10, .03)
    canopy(T, 2900, (0, 0, h * .56), r, h * .44, .75, 1.15, (0, 1), -.55); return T
def red_tree():
    """路邊轉紅的落葉樹（見「往東-尾段」），樹冠疏、露枝"""
    T = Tree('leaf_red'); T.limb([V((0, 0, -.35)), V((0, 0, .1)), V((.05, 0, .9)), V((.1, .06, 1.9)), V((.08, .1, 2.5))], .13, .09, 12, flare(5, .125, .085))
    for i in range(10):
        a = i * .66; e = V((cos(a) * R(1.4, 2.5), sin(a) * R(1.4, 2.5), R(3.6, 5.2))); limb(T, (.08, .08, R(1.8, 2.5)), e, .055, .014)
        for _ in range(4): limb(T, V((.08, .08, 2.3)).lerp(e, R(.4, .9)), e + V((R(-1, 1), R(-1, 1), R(0, .9))), .020, .006, n=4, seg=5)
    canopy(T, 2500, (0, 0, 4.1), 2.7, 1.9, .55, .85, (0, 1, 2, 3), -.6, .7); return T
def reed(n, s, cells):
    C = [(2 * pi * i / n + R(-.5, .5), R(0, .34), R(.72, 1.15) * s, R(.72, 1.05), random.choice(cells), R(-.4, .4), R(0, 1), R(.25, .7)) for i in range(n)]
    def f(M):
        M.rich = True; q = Q(); seg = (8, 3, 1)[q]
        for a, r, h, sh, cell, roll, ph, lean in C[:(n, 11, 6)[q]]:
            h *= (1, 1.08, 1.12)[q]; w = V((-sin(a + roll), cos(a + roll), 0)) * h * (.42, .55, .62)[q]; o = V((cos(a), sin(a), 0)); u0, v0 = (cell % 2) / 2, 1 - (cell // 2 + 1) / 2; P = lambda t: o * (r + lean * h * .38 * t * t) + V((0, 0, h * (t - .10 * lean * t * t) - .06)); nr = (V((0, 0, 1)) + o * .55).normalized()
            for k in range(seg):
                t, e = k / seg, (k + 1) / seg; col = lambda t: (min(1, sh * (.50 + .55 * t)), t, ph); M.face('leaf_reed', [P(t) - w, P(t) + w, P(e) + w, P(e) - w], [(u0 + .004, v0 + t / 2), (u0 + .496, v0 + t / 2), (u0 + .496, v0 + e / 2), (u0 + .004, v0 + e / 2)], True, [nr] * 4, [col(t), col(t), col(e), col(e)])
    return f

# ============ 遠景：路底大樓、醫院附屬建築 ============
TOWERS = [([(-394.6, -20.7), (-423.7, 5.0), (-408.5, 22.2), (-379.3, -3.5)], 19), ([(-420.0, 21.1), (-447.0, 45.7), (-428.8, 65.4), (-401.8, 40.9)], 19), ([(-449.8, 39.5), (-475.6, 11.7), (-496.0, 30.4), (-470.2, 58.2)], 18), ([(-462.6, -10.8), (-488.0, -38.1), (-508.2, -19.6), (-482.7, 7.8)], 18)]
def towers(M):
    """路底的白色住宅大樓。輪廓取自 OSM，樓層數由「往東-尾段」照片中的窗列與視角推算"""
    fh = 3.05
    for P, n in TOWERS:
        P = ccw(P); c = V([sum(p[k] for p in P) / 4 for k in (0, 1)]); M.lift = H(*c); h = n * fh; I = off(P, -2.0); M.stack('white_clean', [(I, -5), (I, h)])
        for e in range(4):
            L = M.edge(I[e], I[(e + 1) % 4]); W = [(-.0, .30), (.42, .58), (.70, 1.0)]
            for a, b in W:                                                     # 外凸的翼牆，白牆小方窗
                a, b = a * L, b * L; M.box('white_clean', a, b, -2.0, 0, -5, h + (1.6 if b - a > 7 else .6)); k = max(2, round((b - a) / 3.1))
                for f in range(n):
                    z = f * fh + 1.0
                    for j in range(k): x = a + (j + .5) * (b - a) / k; w = .62 if j % 2 else .85; pane(M, x - w, x + w, z, z + 1.35, -2.03); M.box('ac_white', x + w - .2, x + w + .45, -2.35, -2.0, z - .55, z - .1) if (j + f) % 3 == 0 else None
                    M.face('csu_light', [(a, -2.012, z + 1.80), (b, -2.012, z + 1.80), (b, -2.012, z + 1.88), (a, -2.012, z + 1.88)])
            for a, b in ((.30, .42), (.58, .70)):                               # 內凹的陽台直列
                a, b = a * L, b * L; M.face('win_dark', [(a, -.05, 0), (b, -.05, 0), (b, -.05, h - .6), (a, -.05, h - .6)])
                for f in range(n): z = f * fh; M.box('white_clean', a, b, -1.25, -.06, z - .12, z + .95 if f else z + .05); M.box('csu_light', (a + b) / 2 - .1, (a + b) / 2 + .1, -.3, -.06, z + .95, z + 2.9)
        M.X = Matrix(); e = V((P[1][0] - P[0][0], P[1][1] - P[0][1])).normalized(); g = V((-e.y, e.x)); B = lambda u, v, a, b: ccw([tuple(c + e * s * a + g * t * b + e * u + g * v) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for q, z0, z1 in ((B(0, 0, 7, 5.5), h, h + 3.6), (B(-2.5, 0, 3.6, 4.2), h + 3.7, h + 7.0), (B(9, 3, 2, 2), h, h + 2.8)): M.stack('white_clean', [(q, z0), (q, z1)]); M.stack('csu_light', [(off(q, .18), z1), (off(q, .18), z1 + .3)])
        M.stack('ward_grey', [(off(P, 5), -5), (off(P, 5), 4.2)]); M.stack('white_clean', [(off(P, 5.3), 4.2), (off(P, 5.3), 5.0)])                       # 基座
        for u in off(P, 5.05): M.tube('steel', [(*u, 5), (*u, 5.9)], .06, 5)
    M.lift = 0
def poly_block(M, P, h, m, fl=3.6, step=3.8, ledge='white_clean', roof='ward_grey'):
    P = ccw(P); c = [sum(p[k] for p in P) / len(P) for k in (0, 1)]; M.lift = min(H(*p) for p in P); M.stack(m, [(P, -3), (P, h)]); M.stack(ledge, [(off(P, .25), h), (off(P, .25), h + .7)])
    for e in range(len(P)):
        L = M.edge(P[e], P[(e + 1) % len(P)]); n = int(L // step)
        for f in range(max(1, int(h // fl))):
            z = f * fl + .9; M.box(ledge, 0, L, -.18, 0, z - .4, z - .2)
            for i in range(n): x = (i + .5) * L / n; pane(M, x - 1.3, x + 1.3, z, z + 1.7); [M.box('alu', x + u - .04, x + u + .04, -.08, 0, z, z + 1.7, 'td') for u in (-1.3, 0, 1.3)]; M.box(ledge, x - 1.45, x + 1.45, -.30, 0, z + 1.78, z + 1.9)
    M.X = Matrix()
def annex(M):
    """長庚東側的附屬建築，輪廓取自 OSM；往北的距離依模型壓縮比例縮短。樓層為估計"""
    poly_block(M, [(-205.2, -33.2), (-233.4, -34.5), (-241.0, -44.6), (-226.2, -55.6), (-219.5, -48.4), (-195.2, -70.7), (-183.9, -58.4), (-207.5, -35.1)], 7.6, 'white_wall')
    poly_block(M, [(-142.1, -92.7), (-151.7, -103.2), (-184.3, -73.9), (-174.8, -63.4)], 5.4, 'csu_light', 5, 5)
    P = ccw([(-219.8, -71.2), (-272.7, -127.9), (-286.7, -115.6), (-241.3, -66.3)]); M.lift = H(-255, -95)              # 員工機車停車場：鋼構棚
    M.stack('csu_light', [(P, 3.6), (off(P, .2), 3.75), (off(P, .2), 3.95)])
    for i in range(12):
        for a, b in ((P[0], P[1]), (P[2], P[3])): t = i / 11; M.tube('steel', [(mix(a[0], b[0], t), mix(a[1], b[1], t), -2), (mix(a[0], b[0], t), mix(a[1], b[1], t), 3.6)], .12, 6)
    M.lift = 0

# ============ 地面 ============
ROAD = [(-272, -18.7), (-283.7, -18.6), (-297, -15.8), (-310.7, -11.0), (-323, -3.8), (-336.0, 5.9), (-351, 21.5), (-365.9, 39.5), (-385.7, 62.7), (-407.4, 77.2), (-436.5, 83.7), (-462.4, 78.9), (-485.2, 69.4), (-499.1, 53.6), (-513.3, 37.4), (-520.5, 14), (-524.7, -6.4), (-531.3, -44.1), (-532.1, -64.0), (-536, -110), (-539.2, -152.8)]      # 公園路 272 m 以東的彎道 (OSM)
def far_ground(M, sheet):
    """300 m 以外的地面與彎道，只供遠望"""
    sheet(M, 'grass', -620, -300, -400, 400, -.02, slope=False); sheet(M, 'grass', -300, -290, -27.2, -9.9, .05, slope=False); P = [V(p) for p in cat(ROAD, 3)]
    def ribbon(m, a, b, z, skip=0):
        for i, (p, r) in enumerate(zip(P, P[1:])):
            if skip and i % skip: continue
            t = lambda k: (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized(); n, s = t(i), t(i + 1); n, s = V((n.y, -n.x)), V((s.y, -s.x)); c = [p + n * a, r + s * a, r + s * b, p + n * b]; c = [(*u, z) for u in c]; M.face(m, c if (V(c[1][:2]) - V(c[0][:2])).cross(V(c[2][:2]) - V(c[1][:2])) > 0 else c[::-1])
    ribbon('paving', -11.5, 11.5, .075); ribbon('asphalt', -8.2, 8.2, .10)
    for a in (-3.9, 3.7): ribbon('paint_white', a, a + .16, .125)
    ribbon('paint_yellow', -.07, .07, .125, 2)
def far_road(): return [V(p) for p in cat(ROAD, 3)]

# ============ 擺放 ============
def build(sheet):
    E = 'East'
    lods('EastPlanter', planter_wall, E, .005, lift=RL, cut='x'); lods('EastWall', tall_wall, E, .005, lift=RL, cut='x'); lods('EastFence', wave_fence, E, 0, lift=RL, cut='x'); lods('BackGate', back_gate, E, .006, lift=H(-75, -10.2)); lods('LaneWall', lane_wall, E, 0); lods('EastProps', props, E, .004)
    proto('YouBike_0', bike('yb_orange'), 0); proto('YouBike_1', bike('yb_yellow'), 0); proto('BikeDock', dock, .004)
    landmark('Towers_East', towers); landmark('Hospital_Annex', annex); M = Mesh('GroundFar', 'Ground', H, 'xy'); far_ground(M, sheet); M.done()
    solid(-51.8, -47, 6.2, 14.2); solid(-52.6, -46.4, 13.8, 19.2); solid(-31.6, -24.2, 14.8, 19.3); solid(-57, -28, -4.35, -2.9); solid(-53.2, -39.4, -5.35, -4.3); solid(-74.4, -57, -3.5, -2.9); solid(END, GATE_X + 3.5, -10.45, -9.8); solid(GATE_X + 3.5, -65.9, -10.45, -9.8); solid(-66.3, -65.9, -10.4, -3.4); solid(-74.8, -74.3, -10, 131)
    solid(-50.5, -50.3, -9.7, -9.5); solid(-55.5, -54.9, -9.75, -9.4); solid(-139.6, -138.8, -28.4, -27.6); solid(-45.6, -45.4, -28.5, -28.3); solid(-30.6, -25.1, -30.1, -29.0)
def make_plants():
    def add(n, f): random.seed(zlib.crc32(n.encode())); T = f(); proto(n, lambda M: T.emit(M))
    add('Banyan', banyan); add('Mango_0', lambda: bush_tree(6.2, 3.5)); add('Mango_1', lambda: bush_tree(5.2, 3.9)); add('RedTree', red_tree)
    for i, (n, s, c) in enumerate(((20, 1.9, (0, 1)), (19, 2.2, (1, 2, 3)), (20, 1.45, (0, 1)))): random.seed(90 + i); proto(f'Reed_{i}', reed(n, s, c), 0)
def place(tree, scatter):
    random.seed(4242); up, dn = -pi / 2, pi / 2
    for i in range(15): x = -58.2 - i * .50; put(f'YouBike_{(0b010011101100100 >> i) & 1}', x, -4.62 + R(-.03, .03), .02, dn + R(-.05, .05)); put('BikeDock', x, -3.62, .02, dn)
    for i in range(9): x = -61.4 - i * .47; put(f'YouBike_{int(i in (2, 3, 4, 5))}', x, -8.45 + R(-.03, .03), .02, up + R(-.05, .05)); put('BikeDock', x, -9.45, .02, up)
    solid(-65.6, -57.8, -5.7, -3.4); solid(-65.5, -61.1, -9.8, -7.4)
    for i in range(4): park_scooter(-54.4 - i * .82, -4.9 - .1 * i, dn + .15, .02)
    for i in range(108):                                                       # 對街緣石邊的機車長龍
        if i % 13 != 9 and not 11 < i < 14: park_scooter(-33.0 - i * .78, -25.95 + R(-.08, .08), up + .22, .004, False)
    solid(-117.6, -32.4, -27.0, -24.9)
    # 宿舍前的花台、牆內榕樹與灌木
    for i in range(20): x = -29.0 - i * 1.38; put(f'Shrub_{i % 3}', x, -2.75 + R(-.2, .15) if i % 5 else -4.75, 0, R(0, 6), R(.6, .95) if i % 5 else R(.35, .5), Tn.zP(x) + (.95 if i % 5 else .30))
    for x, y, s in ((-31.5, -1.2, .52), (-44.6, -.6, .60), (-35.8, 1.0, .5)): tree('Terminalia_1', x, y, s, .05)
    put('Banyan', -62.2, .4, 0, .4, 1.0); put('Banyan', -55.2, 1.6, 0, 2.6, .92); put('Banyan', -68.4, -.4, 0, 4.4, (.62, .62, .74))
    for x, y, s in ((-71.4, 1.5, .50), (-68.6, -6.6, .52), (-64.8, 8.5, .55), (-75.8, 25, .42), (-75.6, 36, .40)): put('Mango_0' if s > .7 else 'Mango_1', x, y, 0, R(0, 6), s)
    for i in range(26): put(f'Shrub_{i % 3}', R(-73.4, -66.6), R(-9.2, -4.2), 0, R(0, 6), R(.7, 1.15))
    for i in range(22): put(f'Shrub_{i % 3}', R(-73.6, -58), R(-2.2, 1.6), 0, R(0, 6), R(.9, 1.6))
    for i in range(7): put(f'Shrub_{1 + i % 2}', -72.0 + i * .75, -9.85, .9 * (i % 2), R(0, 6), R(.45, .75))           # 白牆上緣垂下的藤蔓
    # 草坡：近路密、往上疏；坡道淨空
    clear = lambda x, y: -86.4 < x < -74 and y > -9.5
    for zone, n in (((-128, -80, -9.3, -3), 330), ((-200, -128, -9.3, -3), 420), ((END, -200, -9.3, -3), 200), ((-150, -87, -3, 14), 420), ((-215, -150, -3, 12), 260), ((-170, -88, 14, 40), 240)):
        for _ in range(n):
            x, y = R(zone[0], zone[1]), R(zone[2], zone[3])
            if not clear(x, y): put(f'Reed_{random.choice((0, 0, 1, 2) if y > -7 else (0, 2, 2, 1))}', x, y, 0, R(0, 6.28), (R(.8, 1.15),) * 2 + (R(.75, 1.15),))
    for i in range(60): x = random.choice((-87.0, -78.6)) + R(-.7, .7); put('Grass_0', x, R(-6, 40), .05, R(0, 6), R(.8, 1.3))
    k = 0
    for i in range(12):                                                        # 坡上果園
        for j in range(9):
            x, y = -97 - i * 9.6 + R(-2, 2), 20 + j * 11.5 + R(-2.5, 2.5) + (i % 3) * 2; k += 1
            if R(0, 1) < .86: put(f'Mango_{k % 2}', x, y, 0, R(0, 6), R(.75, 1.25))
    for x, y, s in ((-92, 6, .9), (-95.5, 13, 1.05), (-110, 7, .8), (-128, 9, .95), (-147, 5, .7), (-89.6, 30, 1.0)): put('Mango_0', x, y, 0, R(0, 6), s)
    for x, y, s in ((-164, -8.7, .72), (-172.5, -8.4, .95), (-181, -8.8, .80), (-193, -8.4, 1.0), (-205, -8.6, .88)): put('RedTree', x, y, 0, R(0, 6), s)
    for x, s in ((-93, .62), (-100.5, .55), (-107, .6)): tree('Terminalia_2', x, -7.6, s, 0)
    # 對街小葉欖仁林向東延續；遠處沿彎道兩側與大樓腳下
    for i in range(17, 32):
        for j in range(6 if i < 27 else 3): x, y = -12.5 - i * 5.4 + R(-.9, .9), -33.5 - j * 5.6 + R(-.9, .9); tree(f'Terminalia_{(i * 2 + j) % 3}', x, y, R(.82, 1.06), .12)
    for i in range(32, 47): tree(f'Terminalia_{i % 3}', -12.5 - i * 5.4, -30.6 + R(-.4, .4), R(.8, 1.0), .1)
    P = far_road(); S_ = [0]
    for a, b in zip(P, P[1:]): S_.append(S_[-1] + (b - a).length)
    for k in range(int(S_[-1] // 9)):
        i = next(i for i in range(len(S_) - 1) if S_[i + 1] >= k * 9); p, t = P[i].lerp(P[i + 1], (k * 9 - S_[i]) / (S_[i + 1] - S_[i])), (P[i + 1] - P[i]).normalized(); n = V((t.y, -t.x))
        for s in (-1, 1): q = p + n * s * R(13, 16); tree(f'Terminalia_{k % 3}' if s > 0 else f'Rain_{k % 2}', q.x, q.y, R(.62, .95) if s > 0 else R(.55, .8), 0)
    for i in range(70):
        a = R(0, 6.28); x, y = -437 + cos(a) * R(75, 150), 22 + sin(a) * R(75, 150)
        if x > -300 or min((V((x, y)) - p).length for p in P) < 14: continue
        put(f'Mango_{i % 2}', x, y, 0, R(0, 6), R(1.2, 2.0))
    for x in (-121, -156, -193, -229): put('StreetLamp', x, -28.6, .05, pi)                   # 沿路位置依高雄市路燈資料；後兩支缺資料，按前後燈號等距內插
# 路邊停車 [車種, x, y, 車頭方向, 車色]：南側朝東、北側朝西；以白車、休旅車為主（見「往東-尾段」）
_W, _S, _K, _B = (.66, .66, .65), (.40, .41, .42), (.022, .024, .028), (.03, .09, .30)
PARKED = [['altis', -47.4, -12.35, pi, _W], ['sienta', -72.6, -11.95, pi - .02, (.075, .085, .10)]]
PARKED += [[m, x, -12.0, pi + (-.02, 0, .015)[i % 3], c] for i, (m, x, c) in enumerate((('taxi', -98, (.80, .38, .015)), ('altis', -104.4, _B), ('cross', -111, _B), ('altis', -117.2, _S), ('sienta', -123.8, _W), ('altis', -130.2, _W), ('cross', -142.6, _W), ('cross', -149.2, _W), ('sienta', -161.4, _W), ('altis', -167.6, _K), ('cross', -174, _S), ('altis', -186.2, _W), ('sienta', -192.6, _K), ('cross', -205, _W), ('altis', -217.4, _S)))]
PARKED += [[m, x, -25.0, (.015, 0, -.02)[i % 3], c] for i, (m, x, c) in enumerate((('cross', -145.6, _W), ('sienta', -152.0, (.10, .11, .12)), ('truck', -158.6, _W), ('altis', -165.2, _S), ('altis', -177.4, _K), ('cross', -184, _B), ('altis', -196.4, _W), ('sienta', -208.8, _W)))]

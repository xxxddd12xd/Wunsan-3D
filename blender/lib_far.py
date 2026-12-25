"""公園路尾段：正修科技大學主樓、舊校舍、濱山街／正修路口、圍牆，以及文山高中西側舊校門。座標同 2_build_scene.py。
都走不到，只做一級外觀（物件名不帶 __L，放進 base.glb）。
參考：公園路(往西-尾段正修濱山街岔路).jpg（主樓、圓塔、舊校舍、路口）、公園路(往西-尾段正修科技大學).jpg（主樓全高、對岸護欄、電線）、
公園路(往西-尾段向東回看).jpg（舊校門、大排矮牆、路口標線）、空拍圖.jpg（路口兩側是空地與停車場，沒有校舍）。
主樓高度由「往西-尾段正修科技大學」以每兩層樓 7.4 m 換算；照片外的背面與屋頂設備為推估。"""
from lib_mesh import *; import lib_street as St; from lib_street import pane, sign, text, block, at, M_face, NORTH, EAST, WEST, SOUTH
from lib_campus import window
FLATS = (('csu_mauve', (.185, .150, .158), .6, 0), ('csu_base', (.040, .043, .064), .55, 0), ('csu_slab', (.098, .095, .098), .65, 0), ('csu_panel', (.255, .315, .385), .38, .15), ('csu_arch', (.36, .40, .34), .5, .1), ('stone_tile', (.45, .40, .365), .7, 0), ('spandrel', (.105, .055, .060), .7, 0), ('graffiti', (.10, .20, .36), .8, 0))
def materials():
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)
FL = 3.7; C = V((307, -32)); RR = 40                                    # 樓高；主樓弧面的圓心與半徑
rad = lambda a, r=RR: (C.x + r * cos(radians(a)), C.y + r * sin(radians(a)))
def shell(M, m, c, r, a0, a1, z0, z1, n=None, inward=False):
    """圓柱面的一段（角度遞增 = 由外側看從左到右）"""
    n = n or max(1, round((a1 - a0) / 5)); P = [(c[0] + r * cos(radians(mix(a0, a1, i / n))), c[1] + r * sin(radians(mix(a0, a1, i / n)))) for i in range(n + 1)]
    for p, q in zip(P, P[1:]): f = [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]; M.face(m, f[::-1] if inward else f, smooth=True)
def ring(M, m, c, r0, r1, a0, a1, z0, z1, n=None):
    """弧形實心帶：外徑 r1、內徑 r0"""
    n = n or max(2, round((a1 - a0) / 4)); e = lambda r, i: (c[0] + r * cos(radians(mix(a0, a1, i / n))), c[1] + r * sin(radians(mix(a0, a1, i / n)))); shell(M, m, c, r1, a0, a1, z0, z1, n); shell(M, m, c, r0, a0, a1, z0, z1, n, True)
    for i in range(n): a, b, d, f = e(r1, i), e(r1, i + 1), e(r0, i + 1), e(r0, i); M.face(m, [(*a, z1), (*b, z1), (*d, z1), (*f, z1)]); M.face(m, [(*f, z0), (*d, z0), (*b, z0), (*a, z0)])
    a, b = e(r1, 0), e(r0, 0); M.face(m, [(*b, z0), (*a, z0), (*a, z1), (*b, z1)]); a, b = e(r1, n), e(r0, n); M.face(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
def radial(M, a, c=C, r=RR):
    """局部座標：x 沿切線（由外側看往右）、y 朝圓心、z 上，原點在弧面 a 度"""
    u = radians(a); o = V((cos(u), sin(u))); t = V((-o.y, o.x)); M.X = Matrix(((t.x, -o.x, 0, c[0] + o.x * r), (t.y, -o.y, 0, c[1] + o.y * r), (0, 0, 1, 0), (0, 0, 0, 1)))
def ac(M, x, z, y=0, s=1): M.box('ac_white', x - .42 * s, x + .42 * s, y - .62, y - .28, z, z + .62, 'b'); M.face('black', [(x - .36 * s, y - .625, z + .08), (x + .10 * s, y - .625, z + .08), (x + .10 * s, y - .625, z + .54), (x - .36 * s, y - .625, z + .54)]); M.box('steel', x - .4 * s, x + .4 * s, y - .6, y, z - .05, z, 'b')
def office(M, x0, x1, z, y=0, seed=0, lights=True):
    """一間研究室：帶框的橫拉窗、窗台、冷氣"""
    window(M, x0 + .25, x1 - .25, z + 1.0, z + 2.75, max(2, round((x1 - x0) / 1.3)), 2, y, sill='csu_light')
    if seed % 3 != 1: ac(M, x0 + .8 if seed % 2 else x1 - .8, z + .22, y)
def csu(M):
    A0, A1 = 150.6, 213; F = [150.6, 168.4, 179.6, 190.8, 202.0, 213]                                  # 立面範圍；直立薄板的角度（最左一格較寬）
    BZ = (3.2, 10.6, 18.0, 25.4); SOF, B1, S1, U1 = 29.6, 36.4, 37.7, 41.1                             # 弧形橫梁；挑簷底、看板頂、窗縫頂、上層頂
    # 凹入的實際外牆：兩層一格的走廊與研究室
    RB = RR - 8.2; body = [rad(a, RB) for a in (A0, *(mix(A0 + 1.2, A1 - 1.2, i / 10) for i in range(11)), A1)]; M.stack('csu_slab', [(St.ccw(body + [rad(A1, 12), rad(A0, 12)]), -4), (St.ccw(body + [rad(A1, 12), rad(A0, 12)]), U1 - .02)])
    for i in range(10):
        a = mix(A0 + 1.2, A1 - 1.2, (i + .5) / 10); radial(M, a, C, RB * cos(radians(3.0))); w = RB * radians((A1 - A0 - 2.4) / 10) / 2
        for f in range(8):
            z = f * FL + .1; M.box('csu_mauve', -w, w, -1.25, 0, z - .30, z, 'b'); M.box('csu_mauve' if f > 1 else 'csu_base', -w, w, -1.27, -1.12, z, z + .92, 'd'); office(M, -w + .1, w - .1, z, -.0, i * 3 + f)
            if (i + f) % 3 == 0: ac(M, w - 1.0, z + .1, -1.27)
            if (i * f) % 5 == 2: M.tube('steel', [(-w, -1.2, z + 1.15), (w, -1.2, z + 1.15)], .03, 6)
        M.box('csu_slab', -w - .22, -w + .22, -1.35, 0, -4, SOF, 'tdb')
    M.X = Matrix(); ring(M, 'wood_tan', C, RB, RR + .3, A0, A1, SOF - .12, SOF - .02)                      # 挑簷底：木色格子梁
    for i in range(31): radial(M, mix(A0 + 1, A1 - 1, i / 30)); M.box('wood_tan', -.13, .13, .2, 8.0, SOF - .55, SOF - .12, 't')
    M.X = Matrix(); [ring(M, 'wood_tan', C, RR - r - .22, RR - r, A0, A1, SOF - .50, SOF - .121) for r in (1.6, 3.6, 5.6)]
    # 白色格框：薄而深的直板（側面偏灰）、四道弧形橫梁
    for k, a in enumerate(F[1:]):
        radial(M, a); d = 3.6; M.box('white_clean', -.30, .30, -.45, .30, -4, SOF, 'td'); M.box('csu_light', -.27, .27, .30, d, -4, SOF, 'tdf')
        for z in BZ: M.box('white_clean', -.36, .36, -.50, -.44, z - .06, z + 1.0)
    M.X = Matrix(); [ring(M, 'white_clean', C, RR - .55, RR + .42, A0 + .4, A1 + 2.6, z, z + .92) for z in BZ]
    ring(M, 'white_clean', C, RR - 3.4, RR + 1.5, A0 + .4, A1 + 1.0, BZ[0] - .9, BZ[0] - .02)                 # 一樓雨遮與燈
    for a in (171, 181, 193, 204): radial(M, a); M.box('steel_dark', -.25, .25, -1.95, -1.5, BZ[0] + .05, BZ[0] + .16); M.tube('steel_dark', [(0, -1.4, BZ[0] - .02), (0, -1.7, BZ[0] + .1)], .03, 6)
    # 看板：淺藍灰金屬板分格、下緣深色收邊；上方窗縫與上層帶窗
    M.X = Matrix(); a0, a1 = A0 - .8, A1 + 1.2; ring(M, 'csu_panel', C, RB, RR + 1.0, a0, a1, SOF, B1, 22); ring(M, 'slab_dark', C, RR + .6, RR + 1.12, a0 - .02, a1 + .02, SOF - .30, SOF + .12, 22); ring(M, 'black', C, RB, RR + .1, a0, a1, B1, S1, 22); ring(M, 'csu_panel', C, RB, RR + .75, a0, a1, S1, U1, 22); ring(M, 'csu_light', C, RR + .3, RR + 1.05, a0 - .02, a1 + .02, U1 - .02, U1 + .30, 22)
    for i in range(23):
        radial(M, mix(a0, a1, i / 22), C, RR + 1.0); M.box('slab_dark', -.025, .025, -.012, .1, SOF + .12, B1, 'tdb'); radial(M, mix(a0, a1, i / 22), C, RR + .75); M.box('slab_dark', -.02, .02, -.012, .1, S1, U1, 'tdb')
        if i % 4 == 0: M.box('csu_slab', -.35, .35, -.02, .8, B1, S1, 'tdb')
    M.X = Matrix(); [shell(M, 'slab_dark', C, RR + 1.012, a0, a1, z, z + .035, 22) for z in (SOF + 1.9, SOF + 3.6, SOF + 5.2)]; shell(M, 'slab_dark', C, RR + .762, a0, a1, S1 + 2.1, S1 + 2.14, 22)
    for g in range(4):
        for i in range(4): a = a0 + 5.5 + g * 16 + i * 2.1; radial(M, a, C, RR + .78); M.box('win_dark', -.55, .55, -.02, .1, S1 + 1.0, S1 + 1.55, 'b'); M.box('white', -.6, .6, -.05, -.01, S1 + .92, S1 + 1.0, 'b')
    # 屋頂筒拱：由塔後方一路排到右端
    n = 8; aw = (A1 + 1.4 - 131.5) / n; K = 14
    for i in range(n):
        a = 131.5 + (i + .5) * aw; radial(M, a, C, RR + 1.2); r = (RR + 1.2) * sin(radians(aw / 2)); arc = lambda q, h: [(-q * cos(pi * j / K), h + q * .93 * sin(pi * j / K)) for j in range(K + 1)]; O, I = arc(r, U1 + .25), arc(r - .42, U1 + .25)
        for (x, z), (u, v), (s, t), (p, q) in zip(O, O[1:], I, I[1:]): M.face('csu_arch', [(x, -.7, z), (s, -.7, t), (p, -.7, q), (u, -.7, v)]); M.face('csu_arch', [(x, -.7, z), (u, -.7, v), (u * .62, 13, v), (x * .62, 13, z)], smooth=True); M.face('csu_arch', [(p, -.7, q), (s, -.7, t), (s, 1.2, t), (p, 1.2, q)], smooth=True)
        M.face('csu_panel', [(x, 1.2, z) for x, z in ([(I[0][0], U1), (I[-1][0], U1)] + I[::-1][1:-1])]); M.box('win_dark', -r * .5, r * .5, 1.14, 1.2, U1 + .9, U1 + 1.8, 'b')
        for j in (4, 7, 10): x, z = O[j]; M.tube('csu_arch', [(x * 1.004, -.7, z + .02), (x * .62, 13, z + .02)], .06, 5)
        M.tube('csu_arch', [(-r, -.75, U1 + .25), (-r, -.75, U1 - .55)], .16, 8, .05)                          # 拱腳收尖
    # 左側端牆：深灰薄牆板，前緣每層一塊白方塊；朝凹面的一側成排窗與冷氣
    radial(M, A0 - 1.6); M.box('csu_slab', -1.25, .55, -1.9, 22, -4, 38.6, 'd'); M.box('csu_base', -1.29, .59, -1.94, 21.9, -4, 7.4, 'td'); [M.box('white_clean', x0, x1, -1.99, -1.0, z, z + .75) for z in (11.2 + FL * i for i in range(7)) for x0, x1 in ((-.10, .62),)]; X = M.X.copy()
    M.X = X @ Matrix(((0, -1, 0, .55), (1, 0, 0, -1.0), (0, 0, 1, 0), (0, 0, 0, 1)))                            # 面向凹面（右側）
    for f in range(1, 8):
        for i in range(2): office(M, 1.0 + i * 3.2, 3.9 + i * 3.2, f * FL, 0, i + f); ac(M, 4.05 + i * 3.2, f * FL + 1.8, 0, .8)
    csu_tower(M); csu_wing(M, A1)
    M.X = Matrix(); c = rad(140, 24); B = St.ccw([rad(131.5, 8)] + [rad(131.5 + i * 3.6, 40.7) for i in range(6)] + [rad(149.5, 8)]); M.stack('csu_slab', [(B, -4), (B, 41.0)]); M.stack('csu_light', [(off(B, .25), 41.0), (off(B, .25), 41.36)])
    for x, y, h in ((-3, -2, 1.6), (0, 1, 2.4), (3.4, -1, 1.2), (5, 2, 1.9)): M.cyl('steel', c[0] + x, c[1] + y, 41.3, 41.3 + h, .7, seg=12)                                                                   # 屋頂水塔
    # 金字校名與標誌
    def on(a, z, size, body_, ext=.14): u = radians(a); o = V((cos(u), sin(u), 0)); r = V((-o.y, o.x, 0)); p = V((*rad(a, RR + 1.18), z)); text(M, 'gold', body_, size, Matrix(((r.x, 0, o.x, p.x), (r.y, 0, o.y, p.y), (0, 1, 0, p.z), (0, 0, 0, 1))), ext)
    M.X = Matrix(); [on(181.4 + i * 3.62, 34.15, 2.55, ch) for i, ch in enumerate('正修科技大學')]; [on(180.2 + i * 1.0, 31.75, .98, ch, .06) for i, ch in enumerate('CHENG SHIU UNIVERSITY') if ch != ' ']
    a = 175.4; o = V((cos(radians(a)), sin(radians(a)), 0)); r = V((-o.y, o.x, 0)); p = V((*rad(a, RR + 1.2), 33.3)); g = lambda P: M.tube('gold', [p + r * x + V((0, 0, z)) + o * .05 for x, z, _ in P], .2, 10, rs=[w for *_, w in P])
    g(St.cat([(-.55, 2.1, .05), (-1.15, 1.1, .30), (-1.45, 0, .44), (-1.05, -1.15, .46), (0, -1.60, .42), (1.0, -1.05, .38), (1.25, -.10, .34), (.70, .62, .28), (-.10, .45, .16), (-.35, .1, .05)], 4)); g(St.cat([(-.10, .75, .10), (.10, 1.55, .20), (.45, 2.0, .20), (1.25, 2.15, .10)], 4))
TWC = V((280.4, 3.6)); TR = 10.5                                        # 左側圓塔：中心、半徑
def csu_tower(M):
    """面磚圓塔。角度由照片換算（206 度正對路口）：兩道弧形凸窗、下段小方窗、上段成對長窗、頂樓一排拱頂窗、右側弧形陽台"""
    c = TWC; circ = lambda r: [(c.x + r * cos(2 * pi * j / 72), c.y + r * sin(2 * pi * j / 72)) for j in range(72)]; M.X = Matrix(); H = 34.6
    for m, r, z0, z1 in (('csu_base', TR + .02, -4, 7.4), ('csu_mauve', TR, 7.4, H)): P = circ(r); [M.face(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], smooth=True) for a, b in zip(P, P[1:] + P[:1])]
    M.stack('csu_light', [(circ(TR + .22), H), (circ(TR + .22), H + .42)]); M.stack('csu_slab', [(circ(TR - 2), H + .42), (circ(TR - 2), H + 2.2)]); [shell(M, 'csu_slab', c, TR + .035, 100, 300, z, z + .05, 48) for z in (11.0, 14.7, 18.4, 22.1, 25.8, 29.5)]
    def win(a, z0, z1, w, m='win_dark', arch=False):
        radial(M, a + 8, c, TR); y = -.06; M.box('csu_slab', -w / 2 - .10, w / 2 + .10, y - .04, .3, z0 - .12, z1 + .10, 'b'); M.face(m, [(-w / 2, y - .055, z0), (w / 2, y - .055, z0), (w / 2, y - .055, z1), (-w / 2, y - .055, z1)])
        for x in (-w / 2, -.03, w / 2 - .06): M.box('white', x, x + .06, y - .13, y - .05, z0, z1, 'btd')
        for z in (z0, mix(z0, z1, .62), z1 - .06): M.box('white', -w / 2, w / 2, y - .12, y - .05, z, z + .06, 'b')
        M.box('csu_light', -w / 2 - .14, w / 2 + .14, y - .22, y, z0 - .16, z0 - .08, 'b')
        if arch: M.box('csu_light', -w / 2 - .18, -w / 2 - .06, -.2, 0, z0 - .2, z1 + .1, 'b'); M.box('csu_light', w / 2 + .06, w / 2 + .18, -.2, 0, z0 - .2, z1 + .1, 'b'); M.tube('csu_light', [(-w / 2 - .12 + (w + .24) * (.5 - .5 * cos(pi * i / 10)), -.10, z1 + .05 + .42 * sin(pi * i / 10)) for i in range(11)], .10, 7)
    for z0, A in ((8.6, (193, 210, 227, 246)), (12.3, (208, 224, 241)), (16.1, (220, 238))): [win(a, z0, z0 + 1.55, 1.35) for a in A]
    for z0 in (19.6, 23.3, 27.0): [win(a, z0, z0 + 2.45, 1.25) for a in (219, 235)]
    for z0 in (.9, 4.3): [win(a, z0, z0 + 2.3, 1.35) for a in (219, 236)]
    for a in (126, 145, 188, 203, 218, 233, 248): win(a, 30.7, 33.1, 1.35, 'curtain', True)
    M.X = Matrix()
    for z0, a0, a1 in ((15.5, 132, 221), (12.0, 140, 207), (8.4, 160, 190)):                                 # 弧形凸窗：淺色厚框、玻璃、上方鋼構雨遮
        ring(M, 'csu_light', c, TR - .1, TR + .75, a0, a1, z0 - .32, z0, 24); ring(M, 'csu_light', c, TR - .1, TR + .75, a0, a1, z0 + 1.75, z0 + 2.0, 24); shell(M, 'glass_blue', c, TR + .48, a0, a1, z0, z0 + 1.75, 24); k = round((a1 - a0) / 5.2)
        for i in range(k + 1): radial(M, mix(a0, a1, i / k), c, TR + .5); w = .22 if i in (0, k) else .045; M.box('csu_light' if i in (0, k) else 'white', -w, w, -.24 if i in (0, k) else -.07, .5, z0 - .01, z0 + 1.76, 'tdb'); i % 3 and M.X and M.box('curtain', .1, .62, .035, .05, z0 + .05, z0 + 1.7, 'btd')
        M.X = Matrix(); shell(M, 'white', c, TR + .55, a0, a1, z0 + .52, z0 + .58, 24); [M.tube('steel', [(c.x + r * cos(radians(mix(a0, a1, i / 24))), c.y + r * sin(radians(mix(a0, a1, i / 24))), z0 + 2.3 + (r - TR) * .12) for i in range(25)], .035, 5, cap=False) for r in (TR + .5, TR + .9, TR + 1.3)]
        for i in range(13): a = radians(mix(a0, a1, i / 12)); M.tube('steel', [(c.x + r * cos(a), c.y + r * sin(a), z) for r, z in ((TR + .1, z0 + 2.12), (TR + 1.4, z0 + 2.46))], .03, 5)
    for f in range(9):                                                                                         # 右側（靠主樓）弧形陽台與白欄杆
        z = f * FL + .2; ring(M, 'csu_mauve' if f > 1 else 'csu_base', c, TR - .5, TR + 1.55, 262, 292, z - .45, z + .10, 9); shell(M, 'black', c, TR + .06, 263, 291, z + .10, z + FL - .46, 8)
        for h in (.35, .60, .85, 1.10): M.tube('white_clean', [(c.x + (TR + 1.45) * cos(radians(mix(262, 292, i / 9))), c.y + (TR + 1.45) * sin(radians(mix(262, 292, i / 9))), z + h) for i in range(10)], .032, 5)
        for i in range(6): a = radians(mix(262, 292, i / 5)); M.tube('white_clean', [(c.x + (TR + 1.45) * cos(a), c.y + (TR + 1.45) * sin(a), z + h) for h in (.1, 1.1)], .032, 5)
def csu_wing(M, A1):
    """右翼：深灰牆板、嵌淺色窗面的樓梯間、只剩梁柱透空的陽台架、最外側弧形陽台"""
    radial(M, A1 + 2.2); M.box('csu_slab', -1.0, 2.2, -1.6, 20, -4, 39.6, 'd'); [M.box('white_clean', -1.05, -.40, -1.7, -.9, z - .02, z + .75) for z in (7.4 + FL * i for i in range(8))]
    for f in range(9): window(M, .35, 1.45, f * FL + 1.0, f * FL + 2.7, 2, 2, -1.6, sill='white_clean')
    M.box('csu_slab', 2.2, 8.4, .4, 18, -4, 34.4, 'd'); M.box('csu_slab', 2.2, 8.4, .1, 18, 34.4, 36.6)
    for f in range(9):
        z = f * FL + .2; M.box('csu_grey', 2.9, 7.7, .28, .4, z + .3, z + 3.1, 'b'); [M.box('csu_light' if (i + f) % 3 else 'ac_white', 3.0 + i * 1.18, 4.1 + i * 1.18, .22, .28, z + .5, z + 2.9, 'b') for i in range(4)]; M.box('csu_slab', 2.2, 8.4, -.1, .4, z - .28, z + .12, 'b')
    for x in (2.6, 8.1): M.box('csu_slab', x - .35, x + .35, -.35, .4, -4, 34.4, 'tdb')
    for x in (8.6, 13.2):
        for y in (.4, 5.6): M.box('csu_light', x - .32, x + .32, y - .32, y + .32, -4, 31.6, 'td')
    for f in range(1, 10):
        z = f * FL - 1.6; [M.box('csu_light', 8.4, 13.4, y - .22, y + .22, z - .5, z) for y in (.4, 5.6)]; [M.box('csu_light', x - .22, x + .22, .4, 5.6, z - .5, z) for x in (8.6, 13.2)]
        if f < 9: M.box('csu_light', 8.6, 10.2, .5, 5.5, z - .12, z)
    X = M.X.copy(); M.X = Matrix(); c = X @ V((9.0, 9.5, 0))
    for f in range(10): z = f * FL; ring(M, 'csu_light', (c.x, c.y), 4.4, 6.6, 150, 285, z + 2.3, z + 3.5, 18); shell(M, 'win_dark', (c.x, c.y), 5.0, 150, 285, z - .2, z + 2.3, 16)
    P = [(c.x + 6.9 * cos(2 * pi * j / 36), c.y + 6.9 * sin(2 * pi * j / 36)) for j in range(36)]; M.stack('csu_slab', [(P, 36.8), (P, 39.6)])
def old_a(M):
    """舊校舍甲棟：東端白牆大窗，北面深褐窗間帶、白色直柱、挑出的斜板屋頂"""
    x0, x1, y0, y1 = 267, 303, 42, 56; P = rect(x0, x1, y0, y1); h = 17.2; M.lift = Tn.level(262, 285, 42, 56) + .9; M.stack('white_wall', [(P, -7), (P, h)])
    L = M.edge(P[0], P[1]); n = 8; w = L / n                                                                 # 北面
    for f in range(4):
        z = f * 3.75 + .6; M.box('spandrel', .5, L - .3, -.25, 0, z + 2.5, z + 3.72, 'b') if f < 3 else None; M.box('black', .5, L - .3, -.006, 0, z + .95, z + 2.5, 'b'); M.box('spandrel' if f else 'white_wall', .5, L - .3, -.24, 0, z - .02, z + .95, 'b')
        for i in range(n): window(M, i * w + .35 + (.3 if not i else 0), (i + 1) * w - .35, z + 1.0, z + 2.45, 4, 1, -.01, sill='white_clean'); (i * 3 + f) % 4 == 0 and ac(M, (i + .5) * w, z + .3, -.24)
    for i in range(n + 1): x = min(L - .3, max(.3, i * w)); M.box('white_clean', x - .17, x + .17, -.75, 0, -4, h - 1.6, 'bd')
    M.box('white_wall', -.4, L + .4, -.05, 0, h - 1.7, h, 'b'); [window(M, i * w + .6, (i + 1) * w - .6, h - 1.55 - .9, h - .5 - .4, 3, 1, -.05, sill=None) for i in range(n)]
    L = M.edge(P[3], P[0])                                                                                   # 東端
    for f in range(4): z = f * 3.75 + .6; [window(M, a, b, z + .7, z + 2.8, 4, 2, 0, sill='white_clean') for a, b in ((1.0, 6.2), (7.4, 12.8))]; M.box('white_clean', 0, L, -.32, 0, z - .35, z - .05, 'b')
    M.box('dado_green', -.10, .22, -.40, 0, -4, h, 'bd'); M.X = Matrix(); a, b, c, d = [(x, y) for x, y in off(P, 1.1)]; M.stack('white_clean', [([a, b, c, d], h), ([a, b, c, d], h + .32)])
def old_b(M):
    """乙棟：淺灰石材面磚五層樓，斜切的女兒牆、挑高門廊、窗型冷氣"""
    x0, x1, y0, y1 = 304, 322, 20, 40; M.lift = Tn.level(285, 300, 20, 40) + .4; P = rect(x0, x1, y0, y1); h = 19; M.stack('stone_tile', [(P, -8), (P, h)]); L = M.edge(P[3], P[0]); w = L / 7
    for f in range(5):
        z = f * 3.7 + .3
        if f < 2: continue
        for i in range(7):
            if f == 4 and i in (2, 5): continue
            window(M, i * w + .5, (i + 1) * w - .5, z + .9, z + 2.5, 2, 2, 0, sill='stone_tile'); (i + f) % 2 and ac(M, (i + .5) * w, z + .25)
    M.face('stone_tile', [(0, 0, h), (L * .62, 0, h), (L * .62, 0, h + 1.2), (L * .18, 0, h + 3.4), (0, 0, h + 3.4)]); M.face('stone_tile', [(L * .62, .1, h), (L, .1, h), (L, .1, h + 1.0), (L * .75, .1, h + 2.6), (L * .62, .1, h + 2.6)]); M.box('stone_tile', 0, L * .3, .02, 4, h, h + 3.38, 'fd')
    for z in range(1, 21): M.box('fin', 0, L, -.004, 0, z * .92 - .012, z * .92 + .012, 'blr')                 # 石材分割縫
    for i in range(1, 17): M.box('fin', L * i / 17 - .012, L * i / 17 + .012, -.0065, 0, -2, h, 'btd')
    M.box('stone_tile', 3, L - 1.5, -5.6, 0, 7.0, 8.5, 'b'); M.box('stone_tile', 2.6, L - 1.1, -5.9, 0, 8.5, 8.9, 'b'); M.box('stone_tile', 3, L - 1.5, -4.6, 0, 3.6, 4.1, 'b')                                              # 門廊
    for x in (3.6, 9.6, L - 2.2): M.box('stone_tile', x - .4, x + .4, -5.4, -4.6, -3, 7.0, 'td')
    M.face('glass_blue', [(4, -.03, 4.2), (L - 2, -.03, 4.2), (L - 2, -.03, 6.9), (4, -.03, 6.9)]); M.face('black', [(4, -.03, -1), (L - 2, -.03, -1), (L - 2, -.03, 3.6), (4, -.03, 3.6)]); [M.box('steel_dark', mix(4, L - 2, i / 9) - .04, mix(4, L - 2, i / 9) + .04, -.12, -.03, -1, 6.9, 'tdb') for i in range(10)]
    L = M.edge(P[0], P[1]); [window(M, 1.5 + i * 4, 4.2 + i * 4, f * 3.7 + 1.2, f * 3.7 + 2.8, 3, 2, 0, sill='stone_tile') for f in range(5) for i in range(4)]; M.X = Matrix()
FX, FY0, FY1 = 262.2, -66, 72                                            # 濱山街西側的圍牆
def fence_wall(M):
    """洗石子擋土牆、紅磚柱、黑鐵欄、布條；南段牆上的塗鴉"""
    H = lambda x, y: Tn.H(259.5, y); M.lift = H; n = round((FY1 - FY0) / 3.4); T = lambda y: 1.35 + .75 * sstep(-10, 30, y); Y = lambda i: mix(FY1, FY0, i / n)
    M.X = Matrix(((0, 1, 0, FX), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                                   # 局部 x = -Y（由街上看往右）、y 朝內
    for i in range(n):
        a, b = -Y(i), -Y(i + 1); ta, tb = T(Y(i)), T(Y(i + 1)); M.face('aggregate', [(a, 0, -.4), (b, 0, -.4), (b, 0, tb), (a, 0, ta)]); M.face('concrete', [(a, -.05, ta), (b, -.05, tb), (b, .45, tb), (a, .45, ta)]); M.face('concrete', [(a, -.05, ta - .12), (b, -.05, tb - .12), (b, -.05, tb), (a, -.05, ta)])
        M.box('brick_red', a - .24, a + .24, -.02, .46, ta, ta + 1.75, 'd'); M.stack('concrete', [(rect(a - .30, a + .30, -.08, .52), ta + 1.75), (rect(a - .30, a + .30, -.08, .52), ta + 1.85), (rect(a - .10, a + .10, .12, .32), ta + 2.02)])
        for z in (.12, 1.30): M.tube('black', [(a + .24, .22, ta + z), (b - .24, .22, tb + z)], .022, 4)
        for k in range(1, 22): x = mix(a, b, k / 22); t = mix(ta, tb, k / 22); M.box('black', x - .011, x + .011, .21, .232, t + .04, t + 1.52, 'td')
        y = Y(i)
        if 14 < y < 62 and i % 4 != 3:                                                                       # 塗鴉：白底與幾道色塊
            rnd = random.Random(i)
            for k in range(7): u, w = rnd.uniform(a + .2, b - .9), rnd.uniform(.7, 1.9) * (1.3 if k < 3 else .6); z = rnd.uniform(.45, 1.1); q = [(min(b - .02, max(a + .02, u + w * .5 * (1 + rnd.uniform(.6, 1.15) * cos(t)))), -.006 - k * .003, max(.05, min(1.5, z + rnd.uniform(.35, .75) * (1 if k < 3 else .55) * sin(t)))) for t in (2 * pi * j / 11 for j in range(11))]; M.face(('white_clean', 'csu_light', 'white_clean', 'graffiti', 'letter_plum', 'white_clean', 'graffiti')[k], q)
        elif i % 3 == 0 and -42 < y < 14: m = ('pl_blue', 'white_clean', 'red_paper')[i // 3 % 3]; M.face(m, [(a + .35, .195, ta + .40), (b - .35, .195, tb + .40), (b - .35, .195, tb + 1.22), (a + .35, .195, ta + 1.22)]); m == 'pl_blue' and text(M, 'white_clean', '正修科技大學', .36, M_face((a + b) / 2, .188, (ta + tb) / 2 + .82)); m == 'white_clean' and [M.face(q, [(a + .5 + k * .7, .190, ta + .52), (a + .95 + k * .7, .190, ta + .52), (a + 1.1 + k * .7, .190, ta + 1.08), (a + .65 + k * .7, .190, ta + 1.08)]) for k, q in enumerate(('pl_blue', 'orange', 'pl_blue'))]
    M.X = Matrix(); x = 260.3; y = -20.5                                                                      # 對著公園路的黃黑雙向箭頭牌
    for s in (-.75, .75): M.tube('yellow', [(x, y + s, -.1), (x, y + s, 1.55)], .045, 8)
    M.box('black', x - .04, x + .02, y - 1.15, y + 1.15, .95, 1.75)
    for s in (-1, 1):
        for k in range(3): u = y + s * (.12 + k * .36); M.face('yellow', [(x - .046, p, z) for p, z in ([(u, .98), (u + s * .18, .98), (u + s * .36, 1.35), (u + s * .18, 1.72), (u, 1.72), (u + s * .18, 1.35)][::-s])])
def junction(M):
    """路口標線：機車待轉與自行車道的青綠鋪面、斑馬線、停止線、紅線、雙黃線"""
    M.lift, M.cut = Tn.H, 'xy'; B = 245; q = lambda m, x0, x1, y0, y1, z: M.face(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
    q('paint_teal', 238.4, 242.8, -26.4, -11.2, .0215); q('paint_teal', 246.2, 251.6, -9.0, -2.6, .0215); q('paint_teal', 252.4, 257.8, -35.0, -29.0, .0215); q('paint_green', 257.0, 258.6, -110, 66, .011); q('paint_green', 190.2, 238.2, -12.6, -11.2, .011)
    for i in range(11): y = -26.0 + i * 1.36; q('paint_white', 238.7, 242.5, y, y + .62, .0255)
    for y0 in (-34.4, -8.6):
        for i in range(9): x = 246.4 + i * 1.28; q('paint_white', x, x + .62, y0, y0 + 3.4, .0255)
    q('paint_white', 236.4, 236.8, -26.2, -18.8, .0225); q('paint_white', 252.2, 257, -36.6, -36.2, .0225); q('paint_white', 246, 251.8, -3.4 + 0.9, -2.1, .0255)
    for s in (-.10, .06): q('paint_yellow', 252 + s, 252.05 + s + .04, -180, -37, .0225); q('paint_yellow', 252 + s, 252.05 + s + .04, -1.8, 68, .0225)
    q('paint_red', 245.5, 245.6, -160, -33, .0225); q('paint_red', 245.5, 245.6, 0, 68, .0225); q('paint_red', 258.75, 258.85, -180, 68, .0225); [q('paint_white', 256.7, 256.8, a, b, .0225) for a, b in ((-110, -36.8), (-2, 66))]
    for y in (-52, -84, 24): q('paint_white', 254.35, 254.55, y - 1.6, y + 1.2, .0225); M.face('paint_white', [(254.0, y - 1.6, .0225), (254.45, y - 2.7, .0225), (254.9, y - 1.6, .0225)])
    # 門牆前人行空間的斜紋、舊校門前黃色網狀線與斑馬線（見「往西-尾段向東回看」）
    q('paint_green', 112.3, 135.8, -12.6, -11.12, .011)
    for x0 in (114.2, 138.9):
        for i in range(11): y = -26.0 + i * 1.36; q('paint_white', x0, x0 + 3.2, y, y + .55, .0225)
    a, b, c, d, w = 122.2, 137.6, -26.5, -19.0, .12                                                          # 北側岔路口前的大黃網線：外框加兩向斜線
    for u in ((a, b, c, c + w), (a, b, d - w, d), (a, a + w, c + w, d - w), (b - w, b, c + w, d - w)): q('paint_yellow', *u, .0225)
    for i in range(-3, 8):
        for k, z in ((1, .0245), (-1, .0265)):                                                                # 斜線裁在框內
            f = lambda y: a + 1.6 + i * 2.2 + (y - c if k > 0 else d - y); L = sorted(y for y in (c + w, d - w, *((x - (a + 1.6 + i * 2.2) + c if k > 0 else d - (x - (a + 1.6 + i * 2.2))) for x in (a + w, b - w - .14))) if c + w - 1e-6 <= y <= d - w + 1e-6 and a + w - 1e-6 <= f(y) <= b - w - .14 + 1e-6)
            if len(L) > 1 and L[-1] - L[0] > .4: y0, y1 = L[0], L[-1]; M.face('paint_yellow', [(f(y0), y0, z), (f(y0) + .14, y0, z), (f(y1) + .14, y1, z), (f(y1), y1, z)])
    a, b, c, d = 118.2, 125.6, -14.9, -11.3; [M.face('paint_yellow', p) for p in ([(a, c, .0225), (b, c, .0225), (b, c + .14, .0225), (a, c + .14, .0225)], [(a, d - .14, .0225), (b, d - .14, .0225), (b, d, .0225), (a, d, .0225)], [(a, c + .14, .0225), (a + .14, c + .14, .0225), (a + .14, d - .14, .0225), (a, d - .14, .0225)], [(b - .14, c + .14, .0225), (b, c + .14, .0225), (b, d - .14, .0225), (b - .14, d - .14, .0225)])]
    for i in range(3): u, v = mix(a, b, i / 3) + .16, mix(a, b, (i + 1) / 3) - .02; M.face('paint_yellow', [(u, c + .16, .0245), (u + .1, c + .16, .0245), (v, d - .16, .0245), (v - .1, d - .16, .0245)]); M.face('paint_yellow', [(v - .1, c + .16, .0265), (v, c + .16, .0265), (u + .1, d - .16, .0265), (u, d - .16, .0265)])
    M.cut = None
def old_gate(M):
    """西側舊校門：弧形洗石子矮牆、白鐵門、銅字校名牆、嵌圓片的鐵欄"""
    M.lift = lambda x, y: Tn.H(x, -3.7); y = -3.52
    # 由東往西：弧形降低的矮牆（圓孔）、門柱、白鐵門、校名牆、鐵欄
    top = lambda x: 2.75 - 1.25 * sstep(112.4, 118.2, x); n = 14
    for i in range(n):
        a, b = mix(112.4, 118.2, i / n), mix(112.4, 118.2, (i + 1) / n); M.face('aggregate', [(a, y, -.2), (b, y, -.2), (b, y, top(b)), (a, y, top(a))]); M.face('concrete', [(a, y, top(a)), (b, y, top(b)), (b, -3.31, top(b)), (a, -3.31, top(a))])
    for x in (112.9, 113.7, 114.5, 115.3): M.tube('steel_dark', [(x, y - .005, top(x) - .42), (x, y - .02, top(x) - .42)], .10, 16)
    M.box('aggregate', 118.2, 119.1, y - .22, -3.31, -.2, 2.25); M.box('concrete', 118.15, 119.15, y - .27, -3.31, 2.25, 2.33)
    for z in (.32, 1.0, 1.72): M.box('white', 119.15, 124.3, y - .02, y + .03, z, z + .07)                        # 雙開白鐵門
    for i in range(37): x = 119.2 + i * .14; M.box('white', x - .014, x + .014, y - .012, y + .018, .14, 1.96, 'd')
    for x in (119.16, 121.68, 121.76, 124.28): M.box('white', x - .035, x + .035, y - .03, y + .04, .06, 2.0)
    M.box('aggregate', 124.4, 128.6, y - .24, -3.31, -.2, 2.35); M.box('concrete', 124.34, 128.66, y - .30, -3.31, 2.34, 2.44); [M.box('concrete_dark', x - .01, x + .01, y - .245, y - .23, 0, 2.35, 'btd') for x in (125.45, 126.5, 127.55)]
    for t, z, s in (('高雄市立', 1.92, .40), ('文山高級中學', 1.30, .52)): [text(M, 'bronze', ch, s, M_face(126.5 + (i - (len(t) - 1) / 2) * s * 1.22, y - .25, z), .03) for i, ch in enumerate(t)]
    M.box('aggregate', 128.6, 137.4, y - .02, -3.31, -.2, .82); M.box('concrete', 128.6, 137.4, y - .06, -3.31, .82, .90)
    for z in (1.02, 2.02): M.tube('steel_dark', [(128.6, y + .08, z), (137.4, y + .08, z)], .022, 6)
    for i in range(1, 62): x = 128.6 + i * .142; M.tube('steel_dark', [(x, y + .08, .9), (x, y + .08, 2.04)], .013, 5)
    for x, z in ((129.8, 1.62), (131.1, 1.32), (132.0, 1.42), (133.4, 1.70), (134.5, 1.30), (136.0, 1.55)): M.tube('bronze', [(x, y + .05, z), (x, y + .11, z)], .21, 20)
    M.box('concrete', 137.4, 137.8, y - .1, -3.31, -.2, 2.2)
def creek(M):
    """大排：溝壁、橋上洗石子矮牆與白鐵欄、對岸的木色護欄（見「往西-尾段正修科技大學」右側、「向東回看」左側）"""
    (c0, c1), b, t = Tn.CANAL, Tn.BED - .3, .25; M.lift = 0
    for x0, x1, y0, y1, z in ((c0 - .4, c0, -162.4, -28.2, t), (c1, c1 + .4, -162.4, -28.2, t), (c0, c1, -162.4, -162, t), (c0 - .4, c1 + .4, -28.16, -27.84, -1.1), (174, 194, -3.3, -2.94, -1.1)): M.box('concrete', x0, x1, y0, y1, b, z)
    M.lift, M.cut = lambda x, y: Tn.H(x, -27), 'x'; M.box('aggregate', 158, 196, -28.2, -27.8, -.3, .62, 'lr'); M.box('concrete', 158, 196, -28.24, -27.76, .62, .70, 'lr'); M.cut = None
    for i in range(14):
        x = 158.2 + i * 2.89; M.box('aggregate', x - .24, x + .24, -28.27, -27.73, -.3, 1.72); M.box('concrete', x - .27, x + .27, -28.30, -27.70, 1.72, 1.80)
        if i == 13: continue
        u, v = x + .24, x + 2.65
        for z in (.86, 1.52): M.tube('white_clean', [(u, -28, z), (v, -28, z)], .026, 6)
        for k in range(1, 20): M.tube('white_clean', [(mix(u, v, k / 20), -28, .70), (mix(u, v, k / 20), -28, 1.55)], .012, 4)
    M.lift = lambda x, y: Tn.H(x, -3.6); M.box('aggregate', 172, 196, -3.32, -2.92, -.3, 1.0); M.box('concrete', 171.95, 196.05, -3.38, -2.86, 1.0, 1.08); M.lift = 0
    x = c1 + .2
    for i in range(24): y = -29 - i * 2.05; M.box('orange', x - .07, x + .07, y - .07, y + .07, t, t + 1.32, 'd'); M.box('orange', x - .085, x + .085, y - .085, y + .085, t + 1.32, t + 1.36)
    for z in (.16, 1.12): M.box('orange', x - .04, x + .04, -76.2, -29, t + z, t + z + .10)
    for i in range(235): y = -29.1 - i * .2; M.box('orange', x - .018, x + .018, y - .035, y + .035, t + .05, t + 1.18, 'd')
def far_west(M):
    M.lift = lambda x, y: Tn.H(x, -3.6); sign(M, 'intl', (150, -3.4, 1.75), NORTH, 24, 2.35, 'white', .06); [M.box('steel', 138.2 + i * 2.62 - .05, 138.2 + i * 2.62 + .05, -3.34, -3.24, 0, 2.95) for i in range(10)]
    M.lift, M.cut = Tn.H, 'xy'; [M.face('paint_white', [(143.4 + i * .72, -10.4, .115), (143.76 + i * .72, -10.4, .115), (143.76 + i * .72, -8.2, .115), (143.4 + i * .72, -8.2, .115)]) for i in range(27)]; M.face('paint_green', [(136, -12.9, .011), (190, -12.9, .011), (190, -11.1, .011), (136, -11.1, .011)]); M.cut = None
    creek(M); M.X = Matrix(); old_gate(M); M.X = Matrix(); old_a(M); old_b(M); M.lift = 0; block(M, 326, 356, -30, 30, 24, 'white_wall'); M.lift = 0; block(M, 268, 300, -132, -100, 20, 'white_wall'); M.lift = 0
def build(): 
    for n, f, h in (('Landmark_CSU', csu, Tn.zZ(-32)), ('Landmark_West', far_west, 0), ('West_Junction', lambda M: (fence_wall(M), junction(M)), 0)): St.landmark(n, f, h)
def place(tree):
    """尾段的植栽：舊校舍前的大王椰子、圍牆內的樹、路口東側空地的樹叢"""
    for i in range(6): put(f'Palm_{i % 2}', 271 + i * 5.2, 38.6, .3, i * 1.1, (1.5, 1.5, 2.25 + .12 * (i % 3)))
    for x, y in ((265.4, -28), (266, -40), (265, -47)): put('Palm_0', x, y, .2, x * y, (1.25, 1.25, 1.2))
    for x, y, s in ((268.5, 10.5, .82), (264.6, -24, .42), (265.6, -34, .46), (264.8, -53, .55), (266, -62, .6), (283, 30, .5), (222, 14, .8), (232, 22, .72), (210, 22, .7), (238.5, 10, .6), (228, 36, .75), (240, 34, .66), (214, 40, .8), (236, 50, .7), (222, 54, .75)): put(f'Rain_{int(x) % 2}', x, y, 0, R(0, 6.28), s)
    for i in range(16): put(f'Shrub_{i % 3}', 264.4 + R(-.3, .5), -58 + i * 3.6, .9, R(0, 6.28), R(.8, 1.3))

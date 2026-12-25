"""校門口路口：路側排水（溝蓋、洩水孔）、北側兩個轉角、行人號誌桿、雞蛋花行道樹。座標同 2_build_scene.py。
參考：公園路(往東-Ubike租借站).jpg（水泥側溝、鑄鐵溝蓋、一整排圓形洩水孔）、
  長庚醫院(停車場-側門).jpg 與 公園路(停車場岔路-向西).jpg（西北角：綠底人行道、斜退的圍籬、車阻、號誌桿、島頭）、
  長庚醫院(兒童大樓-人行道).jpg（東北角：緣石轉角、與路面同高的水泥帶、有缺口的矮牆、支架撐著的雞蛋花、行人號誌桿）。
位置由照片反算：以兩條路的消失點求相機姿態，把地面上的點投影回來，再乘上模型側路寬與實際路寬的比例 (0.85)。
行人號誌的燈組：PE 橫越公園路與岔路（與側路車流同一時相），PN 橫越側路（與公園路車流同一時相），見 web/src/traffic/signals.js。"""
from lib_mesh import *; import lib_street as St
from lib_plants import Tree, flare
Q = lambda: S.Q
def materials(): mat('leaf_plumeria', 'leaf_plumeria.png', rough=.6, cutout=True); mat('paving_grey', 'paving_grey.jpg', scale=1 / 2.4); mat('cast_iron', color=(.040, .037, .036), rough=.72, metal=.4); mat('hole_dark', color=(.0025, .0025, .0028), rough=.95); mat('brace_dark', color=(.030, .025, .020), rough=.8)
def arc(cx, cy, r, a0, a1, n=12): return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cy + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

# ============ 路側排水 ============
GUT = (-11.17, -10.6); HOLE_Y, GRATE_Y = -10.78, -10.90                         # 校門側水泥側溝：紅線以內、緣石以外
SIDE = (4.72, 5.50)                                                          # 側路西緣（長庚停車場圍籬前）的側溝
def grate(M):
    """鑄鐵溝蓋：外框、三排各八個圓角方孔、孔間止滑凸點、兩個勾孔。孔底是一片黑，不必真的挖開地面"""
    q = Q(); w, d, nx, ny = .78, .46, 8, 3; n = (32, 8, 4)[q]; top, low = .022, .0165; cx, cy = w / nx, d / ny; m = 'cast_iron'
    se = lambda a: 1 / (abs(cos(a) / .031) ** 3.4 + abs(sin(a) / .040) ** 3.4) ** (1 / 3.4)                                              # 圓角方孔的半徑
    M.box('hole_dark', -w / 2, w / 2, -d / 2, d / 2, -.02, low, 'dlrfb')
    for i in range(nx):
        for j in range(ny):
            x, y = -w / 2 + (i + .5) * cx, -d / 2 + (j + .5) * cy; t0 = math.atan2(cy, cx); A = sorted([t0, pi - t0, pi + t0, 2 * pi - t0] + ([2 * pi * k / (n - 4) for k in range(n - 4)] if n > 4 else [])); A.append(A[0] + 2 * pi); k_ = lambda a: min(cx / 2 / max(abs(cos(a)), 1e-9), cy / 2 / max(abs(sin(a)), 1e-9))
            H_ = [(x + se(a) * cos(a), y + se(a) * sin(a)) for a in A]; B = [(x + k_(a) * cos(a), y + k_(a) * sin(a)) for a in A]
            for a, b, c, e in zip(H_, H_[1:], B[1:], B): M.face(m, [(*a, top), (*e, top), (*c, top), (*b, top)]); q == 0 and M.face(m, [(*a, low), (*a, top), (*b, top), (*b, low)])
    for a, b, c, e in ((-w / 2 - .035, w / 2 + .035, -d / 2 - .035, -d / 2), (-w / 2 - .035, w / 2 + .035, d / 2, d / 2 + .035), (-w / 2 - .035, -w / 2, -d / 2, d / 2), (w / 2, w / 2 + .035, -d / 2, d / 2)): M.box(m, a, b, c, e, -.02, .025, 'd')
    if q: return
    for i in range(1, nx):
        for j in range(ny * 2 + 1): x, y = -w / 2 + i * cx, -d / 2 + .012 + j * (d - .024) / (ny * 2); M.stack(m, [(rect(x - .010, x + .010, y - .010, y + .010, .003), top), (rect(x - .006, x + .006, y - .006, y + .006, .002), top + .004)])
    for s in (-1, 1): M.box('hole_dark', s * (w / 2 - .016) - .006, s * (w / 2 - .016) + .006, -.030, .030, top, top + .002, 'd')
def hole(M):
    """側溝蓋板上的圓形洩水孔：孔緣磨圓、略有缺角，孔內全黑"""
    q = Q(); n = (46, 14, 10)[q]; k = (11, 2, 1)[q]; j = lambda a: 1 + .05 * sin(a * 3 + 1) + .035 * sin(a * 7)
    P = lambda r, z, i: (r * j(2 * pi * i / n) * cos(2 * pi * i / n), r * j(2 * pi * i / n) * sin(2 * pi * i / n), z)
    for s in range(k):
        (r0, z0), (r1, z1) = ((.070 - .015 * t, .0085 + .0045 * sin(pi / 2 * t)) for t in (s / k, (s + 1) / k))
        for i in range(n): M.face('concrete_dark', [P(r0, z0, i), P(r0, z0, i + 1), P(r1, z1, i + 1), P(r1, z1, i)], smooth=True)
    M.face('hole_dark', [P(.0552, .0128, i) for i in range(n)])
def gutter(M):
    """水泥側溝與蓋板。M：Ground"""
    y0, y1 = GUT
    for a, b, c in ((-92, -78.4, y1 + .2), (-78.4, -53.9, -10.0), (-53.9, -22.9, y1), (-22.9, 9.9, -10.42), (9.9, 240, y1)): M.box('concrete_dark', a, b, y0, c, -.05, .008, 'dlr')
    for a, b in ((-150, -100.5), (-80.5, -41.8)): M.box('concrete_dark', SIDE[0], 6.05, a, b, -.05, .008, 'd')                      # 側路西緣，連同圍籬底座
def place_gutter():
    rnd = random.Random(31); G = []; x = -90.5
    while x < 238: (abs(x + 74) > 2.2) and G.append(x + rnd.uniform(-.3, .3)); x += 4.6 if x < 66 else 8.5
    for x in G: put('GutterGrate', x, GRATE_Y, 0)
    n = 0
    while -91.5 + n * .66 < 112:
        x = -91.5 + n * .66 + rnd.uniform(-.03, .03); n += 1
        if abs(x + 74) > 1.3 and min(abs(x - g) for g in G) > .62: put('GutterHole', x, HOLE_Y + rnd.uniform(-.015, .015), 0, rnd.uniform(0, 6))
    for y in (-43.6, -52.4, -61.2, -70, -78.8, -103.4, -112.2, -121, -129.8, -138.6): put('GutterGrate', 5.10, y, 0, pi / 2)
    for x, y, r in ((-8.3, -27.75, 0), (-13.3, -27.95, 0), (-19.6, -27.95, 0)): put('GutterGrate', x, y, .004, r)               # 東北角水泥面上的溝蓋
# 圓形人孔蓋；小的是制水閥，四周有一圈方形水泥
COVERS = [(44.5, -20.9), (69.5, -16.2), (103.5, -20.2), (-46.5, -21.6), (-70.5, -16.1), (-87.5, -21.4), (2.4, -56.4), (-2.4, -88.5), (2.2, -118), (22.4, -34.3), (47.6, -34.5)]
VALVES = [(-7.3, -25.75), (8.4, -12.3), (-31.6, -12.7), (31.6, -23.0), (55.4, -12.9), (-57.0, -21.0), (1.4, -57.6)]
def valve_pads(M):
    for x, y in VALVES: M.face('concrete_dark', [(p[0], p[1], .0095) for p in rect(x - .42, x + .42, y - .36, y + .36)])
def place_covers(z):
    for i, (x, y) in enumerate(COVERS): put('Manhole', x, y, z, i * 1.3)
    for i, (x, y) in enumerate(VALVES): put('Manhole', x, y, z * .52 + .008, i * .9, (.52, .52, .52))

# ============ 東北角（兒童大樓） ============
KC, KR = (-8.5, -31.1), 2.5; RC, RR = (-7.1, -28.0), 1.1                       # 緣石圓弧、路緣（紅線）圓弧；公園路側兩者相距約 1.7 m，中間是與路面同高的水泥帶
CURB = [(-6, -160), (-6, -60), (-6, -31.1)] + arc(*KC, KR, 0, 90, 9)[1:] + [(-21.5, -28.6), (-23.2, -26.9), (-272, -26.9)]
# 樹林前的矮牆分兩段，轉角北側留 2.8 m 的缺口可以走進樹林；東端隨緣石內外錯開一段
WALLS = [[(-44, -30.7), (-23.6, -30.7), (-21.8, -31.85), (-16.0, -31.9), (-12.95, -32.8), (-11.3, -34.1)], [(-11.05, -36.9), (-11.1, -65.8), (-9.5, -66.9)]]
def _kerb(y): return -6 if y <= KC[1] else KC[0] + math.sqrt(max(0, KR ** 2 - (y - KC[1]) ** 2))
def _edge(y): return -6 if y <= RC[1] else RC[0] + math.sqrt(max(0, RR ** 2 - (y - RC[1]) ** 2))
def _wall(y): return Tn.lin([(-66.4, -11.1), (-36.9, -11.05), (-34.1, -11.3), (-32.8, -12.95), (-31.9, -16.0), (-31.85, -21.8), (-30.7, -23.6)], y)
def ground_ne(M, strip_y, curb):
    yw = [-66.4, -36.9, -34.1, -32.8, -31.9, -31.85]; yk = [KC[1] + KR * sin(radians(a)) for a in (0, 14, 28, 42, 55, 67, 78, 84)] + [-28.6]
    strip_y(M, 'paving_grey', [-160, -66.4], lambda y: -9.2, lambda y: -6, .12); strip_y(M, 'paving_grey', sorted(yw + yk + [-30.7]), lambda y: _wall(y) - .15, _kerb, .12)
    strip_y(M, 'paving_grey', [-30.7, -28.6], lambda y: -272, lambda y: -23.75, .12); strip_y(M, 'paving_grey', [-28.6, -27], lambda y: -272, lambda y: mix(-21.5, -23.1, (y + 28.6) / 1.6), .12)
    curb(M, CURB, 'concrete', .2, .15)
    strip_y(M, 'concrete_dark', yk, _kerb, _edge, .012); strip_y(M, 'concrete_dark', [-28.6, -28.0] + [RC[1] + RR * sin(radians(a)) for a in (20, 38, 54, 68, 80)] + [-26.92], lambda y: mix(-21.4, -23.0, (y + 28.6) / 1.7), _edge, .012)      # 水泥帶
    strip_y(M, 'soil', [-66, -48, *yw[1:], -30.9], lambda y: -180, _wall, .16)
    for a, b in [q for W in WALLS for q in zip(W, W[1:])] + [((-118, -30.7), (-214, -30.7))]:         # 中段沒有矮牆，草地直接連到人行道（見「往東-中段」左側）
        a, b = V(a), V(b); L = (b - a).length; e = (b - a) / L; n = max(1, round(L / 3)); s = L / n
        for i in range(n):
            p, q = a + e * (i * s + .02), a + e * ((i + 1) * s - .02); w = V((-e.y, e.x)) * .2; c = St.ccw([tuple(v) for v in (p - w, q - w, q + w, p + w)]); M.stack('concrete', [(c, .05), (c, .52), (off(c, .03), .53), (off(c, .03), .62)])
    for x, y, *_ in TREES: M.face('soil', [(x + r * cos(t), y + r * sin(t), .128) for t, r in ((2 * pi * i / 14, .80 + .07 * sin(i * 2.6)) for i in range(14))])                     # 樹穴
#        x, y, 樹形, 大小, 轉向
TREES = [(-9.7, -31.9, 0, 1.0, .4), (-8.7, -34.6, 1, .98, 2.1), (-8.7, -37.5, 2, .94, 4.0), (-9.0, -40.3, 1, .92, 5.2), (-9.4, -43.5, 2, .97, 1.0), (-9.3, -46.8, 0, .90, 3.3), (-9.4, -50.4, 2, .92, 2.6), (-9.1, -54.2, 1, .95, .2), (-9.3, -58.0, 0, 1.02, 5.7), (-9.2, -61.8, 2, .95, 3.0)]

# ============ 西北角（長庚停車場側門） ============
CORNER, PILLAR = (5.75, -41.5), (9.55, -39.85); RW, LW, LP = (12.3, -39.3), (14.7, -38.0), (17.2, -37.52)         # 圍籬轉角柱、圍籬端柱；入口右側矮牆角、左側矮牆角、岔路圍籬端柱
RED = [(4.62, -80.4), (4.62, -43.0), (4.72, -41.4), (4.95, -40.0), (5.35, -38.8), (5.95, -37.95), (6.8, -37.4), (8.0, -37.15), (10, -37.08), (78, -37.05)]
def _fence_y(y): return lin([(-41.5, 5.75), (-39.85, 9.55), (-39.3, 12.3), (-38.0, 14.7), (-37.52, 17.1), (-37, 17.1)], y)
lin = Tn.lin
def fill(M, m, ys, xl, xr, z):
    for a, b in zip(ys, ys[1:]): M.face(m, [(xl(a), a, z), (xr(a), a, z), (xr(b), b, z), (xl(b), b, z)])
def ground_nw(M, strip_y, curb, sheet, paint, line, flat):
    sheet(M, 'asphalt', 4.92, 20.8, -100.4, -80.6, .012, slope=False)                                                 # 停車場車道與路面同高
    strip_y(M, 'paving', [-160, -150.4], lambda y: 5, lambda y: 8.8, .12); curb(M, [(5, -160), (5, -150.3)], 'concrete', .2, .15)
    Y = [-41.5, -40.7, -39.85, -39.3, -38.7, -38.0]; edge = lambda y: lin([(-38.0, 5.9), (-37.4, 6.8), (-37.1, 8.6)], y)
    fill(M, 'asphalt', [*Y, -37.52, -37.05], lambda y: 4.7, _fence_y, .003); fill(M, 'paint_green', Y, lambda y: 4.98, _fence_y, .010); fill(M, 'paint_green', [-38.0, -37.52, -37.4, -37.1], edge, _fence_y, .010)                    # 綠底人行道，與路面齊平
    for ch, x, y in (('人', 10.5, -38.0), ('行', 9.35, -38.2), ('道', 8.2, -38.4)): St.text(M, 'paint_white', ch, .92, flat(x, y, (.12, -1)))
    paint([(6.45, -38.72), (7.35, -38.62), (7.35, -38.50), (6.45, -38.60)]); paint([(7.32, -38.80), (7.75, -38.53), (7.32, -38.32)])
    line(RED[:1] + RED[1:], .10, 'paint_red'); line([(4.62, -150), (4.62, -100.5)], .10, 'paint_red')
    # 入口鋪面（往停車場步道）與兩側植栽
    a, b = RW, LW; M.face('paving', [(*p, .04) for p in St.ccw([a, b, (18.4, -45.9), (15.4, -45.9)])])
    fill(M, 'soil', [-45.9, -41.5], lambda y: 6.05, lambda y: mix(15.1, 13.0, (y + 45.9) / 4.4), .03); fill(M, 'soil', [-41.5, -39.95], lambda y: mix(6.2, 9.6, (y + 41.5) / 1.55), lambda y: mix(13.0, 12.35, (y + 41.5) / 1.55), .03)
    fill(M, 'soil', [-45.9, -38.0], lambda y: mix(18.7, 15.0, (y + 45.9) / 7.9), lambda y: 20.4, .03)
    # 岔路口島頭：平的水泥端、白色 U 形標線；行人由此接上公園路旁的綠底步道
    c, r = (6.2, -30.38), .78; ys = [c[1] + r * sin(radians(a)) for a in (-90, -60, -30, 0, 30, 60, 90)]; strip_y(M, 'concrete', ys, lambda y: c[0] - math.sqrt(max(0, r * r - (y - c[1]) ** 2)), lambda y: 9.7, .03)
    line([(6.5, -31.44)] + [(5.55 - 1.4 * sin(t), -30.38 - 1.06 * cos(t)) for t in (pi * i / 16 for i in range(17))] + [(6.35, -29.32)], .16)
    for x, a, b in ((4.72, -30.92, -29.98), (5.16, -31.10, -29.80)): line([(x - .14, a), (x + .14, b)], .16)                  # 島頭斜紋
    # 行人穿越道：橫越側路的在岔路北側，橫越岔路的接綠底轉角與島頭
    paint([(-5.62, -40.95), (4.98, -40.95), (4.98, -37.85), (-5.62, -37.85)], 'paint_green', .010)
    for i in range(9): x = -5.38 + i * 1.18; paint([(x, -40.85), (x + .5, -40.85), (x + .5, -37.95), (x, -37.95)])
    paint([(6.5, -37.02), (9.5, -37.02), (9.5, -31.25), (6.5, -31.25)], 'paint_green', .010)
    for i in range(5): y = -36.55 + i * 1.18; paint([(6.6, y), (9.4, y), (9.4, y + .5), (6.6, y + .5)])
    line([(-.05, -42.35), (4.5, -42.35)], .35); line([(10.5, -34.9), (10.5, -31.75)], .30)                             # 停止線：側路南下、岔路東行（靠右）
    for x in (-.3, -.5): line([(x, -42.4), (x, -157)], .10, 'paint_yellow')
    for ch, y in (('庚', -43.2), ('長', -45.35), ('往', -47.5)): St.text(M, 'paint_white', ch, 1.25, flat(-3.1, y, (0, -1), 1.5))
    paint([(-3.2, -51.0), (-3.0, -51.0), (-3.0, -49.4), (-3.2, -49.4)]); paint([(-3.1, -52.3), (-2.68, -50.95), (-3.52, -50.95)])
def low_wall(M, a, b, h=.46, w=.34):
    L = M.edge(a, b); M.box('wash_grey', 0, L, -w / 2, w / 2, -.25, h); M.box('concrete', -.02, L + .02, -w / 2 - .025, w / 2 + .025, h, h + .055); M.X = Matrix()
def bollard(M, x, y, r):
    """白鐵車阻：中間高的門形管，兩側各一個半高的耳圈"""
    q = Q(); M.X = St.at(x, y, 0, r); s = (6, 3, 1)[q]; bend = lambda P: St.cat(P, s) if s > 1 else P; t = .030
    M.tube('white_clean', bend([(-.20, 0, -.03), (-.20, 0, .50), (-.20, 0, .92), (-.13, 0, 1.03), (.13, 0, 1.03), (.20, 0, .92), (.20, 0, .50), (.20, 0, -.03)]), t, 12)
    for k in (-1, 1): M.tube('white_clean', bend([(k * .20, 0, .46), (k * .38, 0, .47), (k * .46, 0, .55), (k * .46, 0, .72), (k * .38, 0, .80), (k * .20, 0, .81)]), t * .9, 12)
    if q == 0:
        for u in (-.20, .20): M.tube('steel', [(u, 0, 0), (u, 0, .012)], .062, 14); [M.tube('steel_dark', [(u + .045 * cos(a), .045 * sin(a), .010), (u + .045 * cos(a), .045 * sin(a), .024)], .007, 6) for a in (.8, 2.4, 3.9, 5.5)]
    M.X = Matrix()
def props(M):
    """入口矮牆與車阻、樹林前的解說牌、東北角的綠色立牌"""
    q = Q(); low_wall(M, (PILLAR[0] + .25, PILLAR[1] + .05), RW); low_wall(M, RW, (15.1, -45.6)); low_wall(M, (LP[0] - .3, LP[1] - .08), LW); low_wall(M, LW, (18.55, -45.6)); d = V(LW) - V(RW); r = math.atan2(d.y, d.x)
    for t in (.27, .73): p = V(RW).lerp(V(LW), t); bollard(M, p.x, p.y, r)
    M.X = St.at(*PANEL, .16, -.87)                                                 # 解說牌：兩支白腳、斜板；照片看不清內容，只畫線條
    for u in (-.32, .32): M.tube('white_clean', [(u, 0, -.02), (u, 0, .70), (u, .02, .92)], .026, 12); q == 0 and M.box('steel', u - .06, u + .06, -.06, .06, 0, .012)
    M.X = M.X @ Matrix.Translation((0, 0, .96)) @ Matrix.Rotation(-.62, 4, 'X'); M.box('white_clean', -.45, .45, -.31, .31, -.018, .018); M.box('board', -.41, .41, -.27, .27, .018, .022, 'd')
    if q == 0:
        for i in range(8): M.box('steel', -.36, .04 + .05 * (i * 5 % 4), .20 - i * .055, .215 - i * .055, .022, .026, 'd')
        M.box('lib_green', .20, .37, -.20, .20, .022, .026, 'd')
    x, y = SIGN; M.X = St.at(x, y, .012); M.tube('steel', [(0, 0, 0), (0, 0, 4.55)], .050, 16, .042); M.tube('steel', [(0, 0, 0), (0, 0, .02)], .13, 18)          # 綠色立牌：兩張照片都只拍到背光的素面
    M.box('post_green', -.018, .018, -.30, .30, 3.50, 4.45); [M.box('steel_dark', -.060, .060, -.075, .075, z, z + .035) for z in (3.66, 4.26)]
    if q == 0:
        for a in range(6): t = a * pi / 3; M.tube('steel_dark', [(.10 * cos(t), .10 * sin(t), .018), (.10 * cos(t), .10 * sin(t), .05)], .010, 6)
        M.tube('post_green', [(0, u, z) for u, z in ((-.30, 3.50), (.30, 3.50), (.30, 4.45), (-.30, 4.45), (-.30, 3.50))], .020, 8); M.tube('steel', [(0, 0, 4.55), (0, 0, 4.58)], .046, 14); [M.tube('steel', [(0, 0, z), (0, 0, z + .03)], .054, 16) for z in (1.2, 2.4)]
    M.X = Matrix()
SIGN, PANEL = (-20.6, -27.75), (-14.3, -36.9)                                 # 綠色立牌；解說牌在樹林裡，正對矮牆缺口

# ============ 行人號誌桿 ============
def ped_pole(stripe):
    """獨立的行人號誌桿：法蘭底座與螺栓、加勁板、檢修孔、管夾；stripe 為島上貼黃黑警示帶的那種"""
    def f(M):
        q = Q(); n = 16; M.stack('concrete', [(rect(-.20, .20, -.20, .20, .03), -.05), (rect(-.20, .20, -.20, .20, .03), .05), (rect(-.18, .18, -.18, .18, .03), .065)])
        P = [(0, 0, .06), (0, 0, .9), (0, 0, 2.1), (0, 0, 3.22)]; M.tube('pl_silver', P, .056, n, .050); M.tube('steel', [(0, 0, 3.22), (0, 0, 3.24), (0, 0, 3.262)], .05, n, rs=[.056, .056, .020])
        if stripe: M.hazard((0, 0, .75), (0, 0, 2.1), .0585, n)
        for z in (2.56, 3.06): M.tube('steel', [(0, 0, z + .005), (0, 0, z + .035)], .064, n)
        M.box('steel', -.11, .11, -.11, .11, .065, .080)
        if q: return
        for a in range(4):
            t = pi / 4 + a * pi / 2; x, y = .118 * cos(t), .118 * sin(t); M.tube('steel_dark', [(x, y, .078), (x, y, .092)], .015, 6); M.tube('steel', [(x, y, .09), (x, y, .125)], .008, 8)
            t += pi / 4; c, s = cos(t), sin(t); w = .004; M.stack('steel', [([(c * .05 - s * w, s * .05 + c * w), (c * .05 + s * w, s * .05 - c * w), (c * .105 + s * w, s * .105 - c * w), (c * .105 - s * w, s * .105 + c * w)], .08), ([(c * .05 - s * w, s * .05 + c * w), (c * .05 + s * w, s * .05 - c * w), (c * .056 + s * w, s * .056 - c * w), (c * .056 - s * w, s * .056 + c * w)], .22)])
        M.stack('steel', [(rect(-.032, .032, -.066, -.040, .008), .42), (rect(-.032, .032, -.066, -.040, .008), .60)]); [M.tube('steel_dark', [(0, -.066, z), (0, -.071, z)], .007, 8) for z in (.44, .58)]
        M.tube('black', St.cat([(.03, .052, .3), (.03, .054, 1.2), (.03, .054, 2.2), (.02, .056, 2.62), (0, .09, 2.74)], 5), .009, 8)                          # 電纜
        for z in (.95, 1.55, 2.15): M.tube('steel', [(0, 0, z), (0, 0, z + .014)], .0665, n)
    return f

def brace(M):
    """黑色長支架：四支細桿在樹幹上交叉綁住（見「兒童大樓-人行道」）"""
    q = Q(); n = (12, 6, 3)[q]; m = (10, 2, 1)[q]
    for i in range(4):
        a = pi / 2 * i + .35 + .2 * (i % 2); h = 1.75 + .12 * (i % 3); p, e = V((.52 * cos(a), .52 * sin(a), -.03)), V((-.10 * cos(a), -.10 * sin(a), h)); s = V((-sin(a), cos(a), 0)) * .055; M.tube('brace_dark', [p.lerp(e, k / m) + s + V((.004 * sin(k * 1.9 + i), .004 * cos(k * 2.3), 0)) for k in range(m + 1)], .021, n, .018)
    if q == 0:
        for z in (1.40, 1.415, 1.43, 1.445): M.tube('straw', [((.098 + .008 * cos(4 * t)) * cos(t), (.098 + .008 * cos(4 * t)) * sin(t), z) for t in (2 * pi * k / 28 for k in range(29))], .008, 5, cap=False)

# ============ 雞蛋花 ============
class Plumeria:
    """粗短的肉質枝，每次分成二到三叉，枝端圓鈍，葉子只長在枝端。冬天葉子稀疏（照片為一月）。leafy：長葉的枝端比例"""
    def __init__(t, h, leafy):
        t.limbs, t.tips = [], []; r = R(.058, .066); p = V((0, 0, -.2)); top = V((R(-.07, .07), R(-.07, .07), h * R(.27, .32))); t.limbs.append(([p, V((0, 0, .04)), V((top.x * .3, top.y * .3, top.z * .4)), V((top.x * .8, top.y * .6, top.z * .75)), top], [r * 1.5, r * 1.22, r, r * .95, r * .98])); t.grow(top, V((0, 0, 1)), h * .27, r * .80, 1, R(0, 6.28)); t.leaves = []
        for p, d in t.tips:
            if R(0, 1) > leafy: continue
            n = random.randrange(8, 12)
            for i in range(n): a = 2.4 * i + R(-.3, .3); el = mix(1.05, .05, i / (n - 1)) + R(-.12, .12); s = d.orthogonal().normalized(); u = d.cross(s); o = s * cos(a) + u * sin(a); t.leaves.append((p - d * R(0, .05), (o * cos(el) + d * sin(el)).normalized(), R(.20, .30) * mix(.72, 1, i / (n - 1)), random.randrange(4), R(0, 1), R(.35, .8)))
    def grow(t, p, d, L, r, dep, a0):
        n = 3 if dep <= 2 or R(0, 1) < .35 else 2
        for i in range(n):
            a = a0 + 2 * pi * i / n + R(-.35, .35); s = d.orthogonal().normalized(); u = d.cross(s); k = R(.62, .92) * (1 if dep < 3 else .85); e = (d * cos(k) + (s * cos(a) + u * sin(a)) * sin(k)).normalized(); l = L * R(.78, 1.15); P = [p - d * r * .5]; q = p
            for j in range(1, 6): e = (e + V((0, 0, .15 if dep < 4 else .10))).normalized(); q = q + e * l / 5; P.append(q)
            r1 = r * .74; t.limbs.append((P, [r * 1.02, r * .90, r * .82, r * .78, r * .80, r1 * 1.10]))
            if dep >= 4: t.tips.append((q + e * r1 * .8, e)); t.limbs[-1][0].append(q + e * r1 * .9); t.limbs[-1][1].append(r1 * .55)
            else: t.grow(q, e, L * .74, r1, dep + 1, a0 + 1.1)
    def emit(t, M):
        M.rich = True; q = Q(); seg = (14, 7, 3)[q]
        for P, rs in t.limbs:
            if q: idx = [0, 2, 4, len(P) - 1] if q == 1 and len(P) > 5 else [0, len(P) // 2, len(P) - 1] if q == 1 else [0, len(P) - 1]; P, rs = [P[i] for i in idx], [rs[i] for i in idx]
            M.tube('bark_royal', P, rs[0], seg, cap=len(P) > 6 and q == 0, vs=1, rs=rs, raw=True, col=[(.50, 0, 0)] * len(P))
        for i, (p, d, l, c, ph, dr) in enumerate(t.leaves):
            if q == 2 and i % 2: continue
            k = 1.35 if q == 2 else 1; w = d.cross(V((0, 0, 1))); w = w.normalized() if w.length > .05 else V((1, 0, 0)); up = w.cross(d); up = -up if up.z < 0 else up; m = (4, 2, 1)[q]; hw = l * .5 * k; u0, v0 = c % 2 / 2, 1 - (c // 2 + 1) / 2
            C = lambda b: p + d * (l * k * b) - V((0, 0, 1)) * (l * dr * .55 * b * b); nr = (up + V((0, 0, .5))).normalized(); col = lambda b: (.80 + .2 * b, .10 + .5 * b, ph)
            for j in range(m):
                a, b = j / m, (j + 1) / m
                for s in (-1, 1) if q == 0 else (0,):                              # 近景沿中肋對摺成 V 形
                    if s: e0, e1 = sorted((0, s)); L_ = lambda x, b: C(b) + w * (hw * x) + up * (abs(x) * l * .10)
                    else: e0, e1 = -1, 1; L_ = lambda x, b: C(b) + w * (hw * x)
                    U_ = lambda x, b: (u0 + (.5 + .5 * x) / 2, v0 + b / 2); M.face('leaf_plumeria', [L_(e0, a), L_(e1, a), L_(e1, b), L_(e0, b)], [U_(e0, a), U_(e1, a), U_(e1, b), U_(e0, b)], True, [nr] * 4, [col(a), col(a), col(b), col(b)])
def build():
    proto('GutterGrate', grate, 0); proto('GutterHole', hole, 0); proto('BraceDark', brace, 0); proto('PedPole', ped_pole(False), .002); proto('PedPoleY', ped_pole(True), .002); lods('CornerProps', props, 'Props', .006, lift=Tn.H)
    for i, (h, leafy) in enumerate(((3.3, .62), (3.1, .22), (3.0, .10))): random.seed(700 + i); T = Plumeria(h, leafy); proto(f'Plumeria_{i}', lambda M: T.emit(M), 0)
    for a, b in [q for W in WALLS for q in zip(W, W[1:])]:
        n = max(1, round(abs(b[0] - a[0]) / .8))
        for i in range(n): p, q = V(a).lerp(V(b), i / n), V(a).lerp(V(b), (i + 1) / n); St.solid(p.x - .25, q.x + .25, p.y, q.y) if p.x < q.x else St.solid(q.x - .25, p.x + .25, p.y, q.y)
    for a, b in ((CORNER, PILLAR), (PILLAR, RW), (RW, (15.1, -45.6)), (LP, LW), (LW, (18.55, -45.6))):
        n = max(1, round((V(b) - V(a)).length / .7))
        for i in range(n): p, q = V(a).lerp(V(b), i / n), V(a).lerp(V(b), (i + 1) / n); x0, x1 = sorted((p.x, q.x)); y0, y1 = sorted((p.y, q.y)); St.solid(x0 - .12, x1 + .12, y0 - .12, y1 + .12)
    for t in (.27, .73): p = V(RW).lerp(V(LW), t); St.solid(p.x - .4, p.x + .4, p.y - .25, p.y + .25)
    for x, y, *_ in TREES: St.solid(x - .12, x + .12, y - .12, y + .12)
    St.solid(PANEL[0] - .4, PANEL[0] + .4, PANEL[1] - .35, PANEL[1] + .35)
def place(tree):
    random.seed(909)
    for x, y, k, s, r in TREES:
        put(f'Plumeria_{k}', x, y, .12, r, s); put('BraceDark', x, y, .12, r + .5)
        for _ in range(9): a, d = R(0, 6.28), R(.15, .72); put('Grass_0', x + d * cos(a), y + d * sin(a), .125, R(0, 6.28), R(.28, .5))
    for x, y, s in ((8.6, -43.8, .36), (12.0, -42.0, .38), (11.4, -45.0, .34), (17.4, -40.9, .37), (19.3, -43.9, .35)): tree('Terminalia_1', x, y, s, .0); put('BraceDark', x, y, .02, R(0, 6), (1.15, 1.15, 1.05))      # 入口兩側的小樹
    for _ in range(60): x, y = R(6.6, 12.4), R(-45.6, -41.8); put('Grass_0', x, y, .03, R(0, 6.28), R(.45, .8))
    put('GardenLamp', 16.5, -39.6, 0, 0)
def off_paving(n, x, y):
    if n.startswith(('Grass', 'Shrub')) and -15.2 < x < -10.8 and -38.2 < y < -33.6 and not any(math.hypot(x - t[0], y - t[1]) < .85 for t in TREES): return True      # 矮牆缺口進樹林的走道
    """東北角人行道、水泥角加寬後，原本撒在樹林裡的草與落葉不能落在鋪面上"""
    return n.startswith(('Grass', 'Litter', 'Shrub')) and ((-66 < y < -30.9 and _wall(y) - .5 < x < -5.5) if n[0] != 'G' or min(math.hypot(x - t[0], y - t[1]) for t in TREES) > .85 else False) or n.startswith('Litter') and -23.5 < x < -6 and -28.8 < y < -26.8
CLEAR.append(off_paving)

"""電桿、路燈桿之間的電線與通訊線。座標同 2_build_scene.py。
每一條線的兩端都要指定固定點（SUP：桿子；WALL：牆上的接線盒），由程式算出端點，不能直接填座標，就不會出現浮空的線；
web/tools/terrain-test.mjs 會再用 scene.json 的 wires 與實際擺放的桿子核對一次。
接法參考：公園路(望向停車場與長庚).jpg（電信線直接綁在路燈桿中段）、公園路(往西-尾段向東回看).jpg（線沿桿綁下、留一大圈餘線、監視器）、
公園路(往北).jpg（路口上空多條線高低不一地橫越）、公園路(往西-尾段正修科技大學).jpg（右側兩條長線沿路燈桿往正修）。
線一律黑色（使用者決定；照片裡有少數藍線，不做）。
照片拍不到另一端的線（例如往長庚院區的那幾條）接到下一支看得到的桿子，屬合理推估。"""
from lib_mesh import *; import lib_street as St
POLES = [(16.4, -9.7), (-20.4, -8.2), (56, -9.7), (98, -9.7), (134.5, -9.9), (164, -9.9), (200, -9.9), (236, -9.9), (260.4, -2.6)]      # 前四支有路燈照明（main.js 只取前四支）
LAMPS = {'J': (11.2, -29.95, pi), 'N1': (18, -30.4, pi), 'N2': (59, -30.4, pi), 'N3': (90, -30.4, pi), 'N4': (125, -28.55, pi), 'N5': (164.6, -28.75, pi), 'N7': (192, -28.75, pi), 'N8': (237, -28.75, pi), 'W1': (260.4, -40, pi / 2), 'S1': (6.5, -58, -pi / 2), 'S2': (6.5, -78.6, -pi / 2), 'E1': (-16, -28.6, pi), 'E2': (-52, -28.6, pi), 'E3': (-87, -28.6, pi)}      # 沿路位置依高雄市路燈資料；J、N5、W1 與離路心的距離依照片（見 README）
NEW = ('J', 'N4', 'N5', 'N7', 'N8', 'W1')                               # 其餘路燈由 lib_street.place_near 擺放
BANK = (184.6, -29.1)                                                   # 大排岸邊的綠色細電桿（見「往西-尾段正修科技大學」）
SUP = {**{f'P{i}': (x, y, .1, .10) for i, (x, y) in enumerate(POLES)}, **{k: (x, y, .05, .078) for k, (x, y, r) in LAMPS.items()}, 'G': (*BANK, 0, .10)}      # 名稱 -> x, y, 底座離地高, 桿半徑
WALL = {}; WIRES = []                                                   # WALL：名稱 -> (點, 牆面法線)；WIRES：匯出給網頁測試與鳥的停棲點
def base(k): x, y, z, r = SUP[k]; return V((x, y, Tn.H(x, y) + z))
def arm(k, i): return base(k) + V((0, (-.6, -.2, .2, .6)[i], 8.435))     # 橫擔上第 i 個礙子
def curve(a, b, sag, n): return [a.lerp(b, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
def end(k, h, to):
    """綁在桿身 h 公尺高處、朝對方那一側"""
    if k in WALL: p, n = WALL[k]; return p + n * .10 + V((0, 0, h))
    p = base(k); d = V((to.x - p.x, to.y - p.y, 0)).normalized(); return p + d * (SUP[k][3] + .018) + V((0, 0, h))
def span(M, a, b, ha, hb, sag, m='black', r=.012, arms=None):
    ref = lambda k: WALL[k][0] if k in WALL else base(k); p, q = (arm(a, arms), arm(b, arms)) if arms is not None else (end(a, ha, ref(b)), end(b, hb, ref(a))); P = curve(p, q, sag, (18, 10, 6)[S.Q]); M.tube(m, P, r, 5 if S.Q == 0 else 4 if S.Q == 1 else 3, cap=False, raw=True)
    if S.Q == 0: WIRES.append(dict(a=a, b=b, r=r, p=[[round(c, 3) for c in v] for v in curve(p, q, sag, 16)]))
    return p, q
def splice(M, a, b, sag, t):
    """線上的接續盒"""
    P = curve(a, b, sag, 40); i = round(t * 40); d = (P[i + 1] - P[i]).normalized(); M.tube('black', [P[i] - d * .24 - V((0, 0, .075)), P[i] - d * .20 - V((0, 0, .075)), P[i] + d * .20 - V((0, 0, .075)), P[i] + d * .24 - V((0, 0, .075))], .05, 10, rs=[.03, .055, .055, .03]); [M.tube('steel', [P[i] + d * s - V((0, 0, .10)), P[i] + d * s + V((0, 0, .02))], .012, 6) for s in (-.17, .17)]
def coil(M, k, h, a, m='black', r=.19, n=5):
    """收在桿上的餘線圈：每圈大小略有出入"""
    if S.Q == 2: return
    p = base(k) + V((0, 0, h)); d = V((cos(a), sin(a), 0)); s = V((-d.y, d.x, 0)); c = p + d * (SUP[k][3] + .05); seg = (22, 10)[S.Q]; P = []
    for i in range(n * seg + 1): t = 2 * pi * i / seg; rr = r * (1 + .10 * sin(i / seg * 2.4 + h)); P.append(c + s * rr * cos(t) + V((0, 0, rr * 1.12 * sin(t))) + d * (.010 * i / seg + .012 * sin(t * 1.5)))
    M.tube(m, P, .008, 5, cap=False, raw=True); [M.tube('steel', [c - d * .05 + V((0, 0, z)), c + d * .07 + V((0, 0, z))], .009, 5) for z in (r * 1.1,)]
def strap(M, k, z0, z1, a, lines=(('black', 0), ('black', .03), ('black', .055))):
    """沿桿身綁下來的線束與束帶"""
    p = base(k); r = SUP[k][3]; n = (9, 5, 2)[S.Q]
    for m, o in lines[:3 if S.Q < 2 else 1]: M.tube(m, [p + V((cos(a + o * 9) * (r + .014), sin(a + o * 9) * (r + .014), mix(z1, z0, i / n))) + V((sin(i * 2.3 + o * 50), cos(i * 1.7 + o * 30), 0)) * .007 for i in range(n + 1)], .010, 5, cap=False, raw=True)
    if S.Q == 2: return
    for i in range(int((z1 - z0) / .85) + 1): z = z0 + .1 + i * .85; M.tube('steel', [p + V((0, 0, z)), p + V((0, 0, z + .022))], r + .042, 14, cap=True)
def loop(M, k, h, a, drop=1.25, m='black'):
    """沒收好的一大圈餘線（見「往西-尾段向東回看」左上）"""
    if S.Q == 2: return
    p = base(k); d = V((cos(a), sin(a), 0)); M.tube(m, St.cat([p + d * .10 + V((0, 0, h)), p + d * .55 + V((0, 0, h + .05)), p + d * .80 + V((0, 0, h - .30)), p + d * .62 + V((0, 0, h - .72)), p + d * .95 + V((0, 0, h - drop * .85)), p + d * .85 + V((0, 0, h - drop * 1.05)), p + d * .10 + V((0, 0, h - drop))], 7), .010, 5, cap=False, raw=True)
def guy(M, k, h, x, y):
    """末端桿的拉線與黃黑護套"""
    a = end(k, h, V((x, y, 0))); b = V((x, y, Tn.H(x, y) + .05)); M.tube('steel', [a, b], .008, 5, cap=False, raw=True)
    if S.Q < 2: M.hazard(b.lerp(a, .02), b.lerp(a, .28), .028, 8, .24)
    M.box('concrete', x - .15, x + .15, y - .15, y + .15, b.z - .2, b.z + .06); M.tube('steel_dark', [b.lerp(a, .32), b.lerp(a, .36)], .022, 8)
def boxes(M):
    for p, n in WALL.values():
        t = V((-n.y, n.x, 0)); M.X = Matrix(((t.x, n.x, 0, p.x), (t.y, n.y, 0, p.y), (0, 0, 1, p.z), (0, 0, 0, 1))); M.box('plastic_dk', -.14, .14, -.04, .10, -.20, .20); M.X = Matrix()
        if S.Q == 0: M.tube('black', [p + n * .05 + t * .06 + V((0, 0, -.2)), p + n * .03 + t * .06 + V((0, 0, -1.2))], .011, 6)
def gate_wires(M):
    boxes(M)
    for a, b in (('P1', 'P0'), ('P0', 'P2')):
        for i in range(4 if S.Q < 2 else 2): span(M, a, b, 0, 0, .85 + .10 * i, arms=i * (1 if S.Q < 2 else 3))
        for h, g, s, m in ((6.25, 6.2, .75, 'black'), (6.0, 6.05, 1.05, 'black'), (5.72, 5.9, 1.35, 'black')): q = span(M, a, b, h, g, s, m, .014)
        if S.Q == 0: splice(M, *q, 1.35, .045)
    # 門前電桿到對街路燈：照片裡路口上空那一把高低不齊的線
    for h, g, s, m, r in ((7.75, 6.15, .35, 'black', .013), (7.35, 5.95, .62, 'black', .012), (6.45, 5.80, .30, 'black', .013), (6.10, 5.62, .74, 'black', .011), (5.55, 5.35, .52, 'black', .010)): q = span(M, 'P0', 'J', h, g, s, m, r)
    if S.Q == 0: splice(M, *q, .52, .90)
    for h, g, s in ((7.55, 6.1, .55), (5.9, 5.7, .9)): span(M, 'P0', 'N1', h, g, s)
    for h, g, s, m in ((7.6, 6.1, .6, 'black'), (6.4, 5.85, .85, 'black'), (5.8, 5.5, .55, 'black')): span(M, 'P1', 'E1', h, g, s, m)
    for a, b in (('J', 'N1'), ('N1', 'N2'), ('J', 'S1'), ('S1', 'S2')):
        for h, g, s, m in ((6.2, 6.1, .30, 'black'), (5.9, 5.95, .52, 'black'), (5.6, 5.7, .80, 'black')): span(M, a, b, h, g, s, m, .012)
    span(M, 'P1', 'guard', 6.0, 0, .45); span(M, 'P1', 'guard', 5.6, -.08, .85, 'black', .009); span(M, 'P1', 'dorm', 7.0, 0, .55); span(M, 'P2', 'west', 6.4, 0, .9); span(M, 'P2', 'west', 6.0, -.1, 1.3, 'black', .009); span(M, 'S1', 'garage', 5.6, 0, .4); span(M, 'S1', 'garage', 5.3, -.08, .7, 'black', .009)
    guy(M, 'P1', 7.4, -24.6, -9.35); coil(M, 'P0', 5.35, 2.6); coil(M, 'P0', 6.02, 1.2, 'black', .16, 4); coil(M, 'P1', 5.30, 2.2, 'black', .22, 6); coil(M, 'J', 4.95, .6, 'black', .20, 6); coil(M, 'J', 5.45, -1.2, 'black', .15, 4); coil(M, 'N1', 5.25, .8); coil(M, 'N2', 5.2, 2.4); coil(M, 'P2', 5.4, 2.0); coil(M, 'S1', 5.1, 2.8)
    strap(M, 'J', 1.1, 5.5, 2.2); strap(M, 'P0', 2.1, 6.0, 2.0); strap(M, 'P1', 2.1, 5.8, 1.1); strap(M, 'N1', 2.4, 5.6, 1.9, (('black', 0), ('black', .04))); strap(M, 'P2', 2.1, 5.9, 2.2); loop(M, 'J', 5.6, -.5, 1.1)
def west_wires(M):
    for a, b in zip(('P2', 'P3', 'P4', 'P5', 'P6', 'P7'), ('P3', 'P4', 'P5', 'P6', 'P7', 'P8')):
        for i in range(4 if S.Q < 2 else 2): span(M, a, b, 0, 0, .80 + .12 * i, arms=i * (1 if S.Q < 2 else 3), r=.014)
        for h, g, s, m in ((6.2, 6.25, .8, 'black'), (5.95, 6.0, 1.15, 'black'), (5.8, 5.75, 1.4, 'black')): q = span(M, a, b, h, g, s, m, .015)
        if S.Q == 0: splice(M, *q, 1.4, .06)
    for a, b in zip(('N2', 'N3', 'N4', 'N5', 'G', 'N7', 'N8', 'N8'), ('N3', 'N4', 'N5', 'G', 'N7', 'N8', 'W1', 'P8')):
        for h, g, s, m in ((6.2, 6.15, .45, 'black'), (6.0, 5.9, .75, 'black'), (5.6, 5.65, 1.0, 'black')): span(M, a, b, h, g, s, m, .014)
    span(M, 'P8', 'W1', 6.3, 6.1, .5); span(M, 'P8', 'W1', 5.9, 5.8, .8, 'black')
    for k, a in (('N3', .6), ('N4', 2.4), ('N5', 2.6), ('G', .4), ('N7', 2.2), ('N8', .7), ('P3', 2.0), ('P4', 1.0), ('P6', 2.2), ('P8', 3.0)): coil(M, k, 5.25 + .3 * sin(a * 7), a, 'black' if k in ('N4', 'G', 'P4') else 'black')
    for k, a in (('N4', 2.0), ('N5', 1.2), ('N7', 2.6), ('N8', 1.4), ('P3', 2.1), ('P6', 1.4)): strap(M, k, 1.4, 5.7, a)
    loop(M, 'N5', 5.9, 2.9, 1.6); loop(M, 'N8', 5.7, .3, 1.2)
def east_wires(M):
    for a, b in (('E1', 'E2'), ('E2', 'E3')):
        for h, g, s, m in ((6.1, 6.15, .55, 'black'), (5.85, 5.8, .9, 'black'), (5.5, 5.6, 1.1, 'black')): span(M, a, b, h, g, s, m, .013)
    coil(M, 'E1', 5.15, .9, 'black', .20, 6); coil(M, 'E2', 5.3, 2.3, 'black'); coil(M, 'E3', 5.2, 1.6); strap(M, 'E1', 2.0, 5.6, 2.0); strap(M, 'E3', .9, 5.6, 1.4)          # 最後一支：線沿桿往下進到地下
def bank_pole(M):
    p = V((*BANK, 0)); M.cyl('pole_green', 0, 0, -.4, 8.6, .115, .085, 16); M.cyl('concrete', 0, 0, -.4, .12, .24, .20, 16)
    for z in (1.2, 5.4, 5.7, 6.1, 8.1): M.tube('steel', [(0, 0, z), (0, 0, z + .05)], .118 - z * .0025, 16)
    M.box('steel', -.045, .045, -.45, .45, 8.1, 8.18); M.box('steel_dark', -.10, .10, -.19, -.10, 1.4, 1.75)
    for y in (-.38, .38): M.tube('ac_white', [(0, y, 8.18 + z) for z in (0, .01, .04, .055, .07, .095, .12)], .04, 14, rs=[.02, .05, .05, .028, .046, .046, .016])
    if S.Q < 2: [M.tube('steel_dark', [(-.10 if i % 2 else .10, 0, 2.2 + i * .42), (-.24 if i % 2 else .24, 0, 2.2 + i * .42), (-.24 if i % 2 else .24, 0, 2.245 + i * .42)], .011, 8) for i in range(14)]
    if S.Q == 0:
        M.hazard((0, 0, .30), (0, 0, 1.20), .1175, 14)                                     # 防撞色帶
        for s in (-1, 1): M.tube('steel', [(0, s * .09, 7.72), (0, s * .36, 8.11)], .013, 8); M.tube('steel', [(0, s * .38, 8.05), (0, s * .38, 8.20)], .011, 8)      # 橫擔斜撐與礙子螺栓
        M.box('white_clean', -.05, .05, -.128, -.110, 1.95, 2.15); [M.box('black', -.032, .032, -.131, -.127, 1.98 + i * .045, 2.0 + i * .045, 'b') for i in range(4)]     # 桿號牌
        for x in (-.07, .07): M.tube('black', [(x, .118, .1), (x, .114, 2.0), (x, .108, 5.6)], .014, 8, cap=False); M.tube('steel', [(x, .13, 1.0), (x, .13, 1.03)], .022, 10)
def build(lods, walls):
    """walls：名稱 -> (牆上一點, 朝外法線)"""
    WALL.update({k: (V(p), V(n).normalized()) for k, (p, n) in walls.items()}); lods('Wires_Gate', gate_wires, 'Props', 0); lods('Wires_West', west_wires, 'Props', 0); lods('Wires_East', east_wires, 'Props', 0); proto('BankPole', bank_pole, 0)
def place():
    for k in NEW: x, y, r = LAMPS[k]; put('StreetLamp', x, y, .05, r)
    put('BankPole', *BANK, 0); St.solid(LAMPS['J'][0] - .1, LAMPS['J'][0] + .1, LAMPS['J'][1] - .1, LAMPS['J'][1] + .1)
def supports(): return {k: [*(round(c, 3) for c in base(k)), r[3]] for k, r in SUP.items()} | {k: [round(c, 3) for c in p] for k, (p, _) in WALL.items()}

"""圖書資訊大樓前的斜坡：米黃色 S 形矮牆（東側是球場旁的低路，西側往上接大樓平台）、大台階北端的花台、身障車位與斜格線、不鏽鋼 U 型欄、黑色細桿。座標同 2_build_scene.py，物件用絕對高度。
照片對照：圖書資訊大樓前坡道.jpg（以大樓轉角、圓柱、雨遮、排球柱與球場邊線反算相機，量矮牆頂高、路面高、U 型欄與斜格）、空拍圖(門口處放大).jpg（矮牆的平面）、
圖書資訊大樓空拍1、3、4（矮牆接台階北端的方式、花台、斜格與身障車位）、圖書資訊大樓2（矮牆外側的拼圖彩繪）、圖書資訊大樓前2（花台的草與兩棵樹）。
矮牆在路口端的頂高、身障車位的西緣被遮住，是推估。地面高低在 lib_terrain.py 的 RWALL、UP。"""
from lib_mesh import *; import lib_street as St, lib_slope as Sl; from lib_terrain import lin, RWALL, UP, rwall_x
Q = lambda: S.Q; SC = 6.5                                                         # 教學區地坪 (lib_campus.CL)
W = .24; TOPZ = [(52.3, 5.58), (55.5, 6.02), (57, 6.08), (58.2, 6.28), (59.5, 6.52), (61, 6.66), (63, 6.72), (68.7, 6.78)]      # 牆厚、頂高（依 y）
PX0, PX1, PY0, PY1, PT, SOIL = 11.02, 13.65, 68.60, 82.30, 6.80, 6.62              # 花台外緣、頂高、土面
EDGE = [(57.0, 17.8), (59.4, 17.8), (59.401, 18.75), (66.75, 18.75), (66.751, 17.35), (69.45, 14.0), (69.72, 13.65)]                # 柏油與鋪面的分界 (y, x)
BARS = ((14.40, 69.02), (15.68, 67.99), (16.88, 67.02)); BA = math.atan2(-.627, .779)                                               # U 型欄
HO, HA, HL, HW, PW = (15.10, 67.15), .12, 4.55, 1.35, 2.10                         # 斜格：西北角、轉角、長、寬；身障車位寬
POLE = (9.32, 60.2)
up = lambda y: lin(UP, y)
def path(d):
    """矮牆中線，每 d 公尺一點"""
    P = [V(p) for p in RWALL]; o = []
    for a, b in zip(P, P[1:]): n = max(1, round((b - a).length / d)); o += [a.lerp(b, i / n) for i in range(n)]
    return o + [P[-1]]
def offs(P, k):
    o = []
    for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); o.append(p + V((t.y, -t.x)) * k)      # k>0 往上坡側
    return o
def wall(M):
    q = Q(); P = path((.085, .26, 1.0)[q]); L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]
    # 粉刷面有輕微起伏，牆頂兩側抹成圓角；斷面由低路側牆腳繞過牆頂到上坡側牆腳
    nz, nc = ((6, 5), (3, 3), (1, 1))[q]; r = .035; k = SCALE['wall_yellow']; N = [(o - p).normalized() for o, p in zip(offs(P, 1), P)]; R_ = []
    for i, p in enumerate(P):
        T = lin(TOPZ, p.y); C = [(-W / 2, mix(4.5, T - r, j / nz)) for j in range(nz + 1)] + [(-W / 2 + r - r * cos(pi / 2 * j / nc), T - r + r * sin(pi / 2 * j / nc)) for j in range(1, nc + 1)]; C += [(-o, z) for o, z in C[::-1]]; row = []; d = 0
        for j, (o, z) in enumerate(C):
            d += math.dist(C[j - 1], (o, z)) if j else 0; e = .0022 * (sin(L[i] * 2.3 + z * 1.7) + sin(L[i] * 5.1 - z * 3.9)) * (1 if o > 0 else -1) if q < 2 else 0; row.append(((*(p + N[i] * (o + e)), z), (L[i] * k, d * k)))
        R_.append(row)
    for u, v in zip(R_, R_[1:]):
        for j in range(len(u) - 1): f = [u[j], u[j + 1], v[j + 1], v[j]]; M.face('wall_yellow', [t[0] for t in f], [t[1] for t in f], smooth=True)
    for f, s_ in ((R_[0], -1), (R_[-1], 1)): M.face('wall_yellow', [t[0] for t in f][::s_])
    # 牆頂壓頂的細縫與低路側的洩水孔
    F = offs(P, -W / 2 - .008); G = offs(P, W / 2 + .008)
    if q == 0:
        for i in range(24, len(P) - 62, 25):
            t = (P[i + 1] - P[i]).normalized() * .004; [M.face('gym_grey', [(*(f[i] - t * s), 5.0), (*(f[i] + t * s), 5.0), (*(f[i] + t * s), lin(TOPZ, P[i].y) - .045), (*(f[i] - t * s), lin(TOPZ, P[i].y) - .045)]) for f, s in ((F, -1), (G, 1))]
    if q < 2:
        for y in (59.0, 61.0, 63.0, 65.0): i = min(range(len(P)), key=lambda k: abs(P[k].y - y)); p, n = P[i], (P[i] - F[i]).normalized(); M.tube('concrete_dark', [(*(p - n * (W / 2 - .02)), 5.32), (*(p - n * (W / 2 + .035)), 5.31)], .028, (14, 8)[q])
    # 拼圖彩繪：低路側，由花台往北 1.2 m 起
    m, u0, v0, u1, v1 = St.UVS['puzzle']; a, b = L[-1] - 1.2, L[-1] - 4.7; K = sorted({a, b} | {l for l in L if b < l < a}); C = []
    for l in K: i = max(0, min(len(L) - 2, sum(x < l for x in L) - 1)); C.append(F[i].lerp(F[i + 1], (l - L[i]) / (L[i + 1] - L[i])))
    for (l0, c0), (l1, c1) in zip(zip(K, C), zip(K[1:], C[1:])):
        U = [mix(u0, u1, (a - l) / (a - b)) for l in (l1, l0)]; M.face(m, [(*c1, 5.12), (*c0, 5.12), (*c0, 6.60), (*c1, 6.60)], [(U[0], v0), (U[1], v0), (U[1], v1), (U[0], v1)])
    # 牆邊的柏油：地形格線在這裡有落差，用貼牆的面蓋住
    A, B = offs(P, W / 2 - .02), offs(P, 1.18); A += [V((12.3, PY0 + .02)), V((PX1, PY0 + .02))]; B[-1] = V((11.75, PY0 - 1.18)); B += [V((12.3, PY0 - 1.18)), V((PX1, PY0 - 1.18))]
    for (a0, b0), (a1, b1) in zip(zip(A, B), zip(A[1:], B[1:])): M.face('asphalt', [(*p, up(p.y) + .026) for p in (a0, b0, b1, a1)][::1 if (b0 - a0).cross(a1 - a0) > 0 else -1], smooth=True)
def planter(M):
    """花台：洗石子灰牆，朝台階的一面在 lib_school.terrace"""
    q = Q(); g = 'wall_grey'; M.box(g, PX0 + .24, PX1, PY0, PY0 + .24, 4.6, PT, 'd'); M.box(g, PX1 - .16, PX1, PY0 + .24, PY1 - .02, 5.6, PT, 'df'); M.face('grass', [(PX0 + .24, PY0 + .24, SOIL), (PX1 - .16, PY0 + .24, SOIL), (PX1 - .16, PY1, SOIL), (PX0 + .24, PY1, SOIL)])
    for y in rib(PY0 + 1.7, PY1 - 1.7, 6) if q < 2 else (): M.box('gym_grey', PX1 - .001, PX1 + .003, y - .005, y + .005, 6.2, PT - .01, 'dl'); M.box('gym_grey', PX1 - .155, PX1 - .005, y - .005, y + .005, PT, PT + .003, 'd')
def pole(M):
    q = Q(); x, y = POLE; z = up(y); s = (20, 10, 6)[q]; M.tube('black', [(x, y, z - .3), (x, y, z + 2.62)], .036, s); M.tube('black', [(x, y, z + 2.62), (x, y, z + 2.66)], .046, s); M.tube('black', [(x, y, z + .02), (x, y, z + .05)], .095, s)
    if q == 0: [M.tube('steel', [(x + .07 * cos(a), y + .07 * sin(a), z + .05), (x + .07 * cos(a), y + .07 * sin(a), z + .075)], .009, 6) for a in (.8, 2.37, 3.94, 5.5)]
def rib(a, b, n): return [mix(a, b, i / (n - 1)) for i in range(n)]
def ground(M, line):
    """M：Ground（貼地）。高度：面層 .022、標線 .040"""
    def rows(m, L, dz):
        for (y0, a, b), (y1, c, d) in zip(L, L[1:]):
            P = [(a, y0, dz), (b, y0, dz), (d, y1, dz), (c, y1, dz)]; P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]; len(P) > 2 and y1 - y0 > .01 and M.face(m, P, smooth=True)
    e = lambda y: lin(EDGE, y); left = lambda y: rwall_x(y) + .35 if y <= 68 else mix(10.7, PX1, (y - 68) / .55) if y < 68.55 else PX1; Y = sorted({52.4 + .5 * i for i in range(35)} | {57.0, 59.4, 59.401, 66.75, 66.751, 68.0, 68.55, 69.45, 69.72})
    rows('asphalt', [(y, left(y), e(y)) for y in Y], .022)
    p = 'wall_ash'; rows(p, [(59.401, 18.75, 19.5), (66.75, 18.75, 19.5)], .024); rows(p, [(y, e(y), 19.5) for y in (66.751, 68.3)], .024); rows(p, [(68.301, e(68.301), 22.05), (69.45, 14.0, 22.05), (69.72, PX1, 22.05), (71.45, PX1, 22.05)], .024); rows(p, [(71.451, PX1, 30), (74.38, PX1, 30)], .024); rows(p, [(74.381, PX1, 22.3), (80.0, PX1, 22.3)], .024)
    rows(p, [(59.401, 19.5, 22.05), (68.3, 19.5, 22.05)], .024)
    for i in range(4): y = 70.6 + i * 2.88; M.face('granite_grey', [(PX1 + .02, y - .06, .032), (22.0, y - .06, .032), (22.0, y + .06, .032), (PX1 + .02, y + .06, .032)])
    # 斜格與身障車位
    c, s = cos(HA), sin(HA); T = lambda u, v: (HO[0] + u * c + v * s, HO[1] + u * s - v * c); w = 'paint_white'; Z = .040
    line([T(0, 0), T(HW, 0), T(HW, HL), T(0, HL), T(0, -.05)], .10, w, Z)
    for i in range(10): v = .18 + i * .44; line([T(.05, min(HL, v + .36)), T(HW - .05, v - .10)], .10, w, Z - .003)
    line([T(HW, .95), T(HW + PW, .95), T(HW + PW, HL), T(HW, HL)], .10, w, Z + .003); k = .50; o = (HW + PW / 2, 2.9); q = lambda *L: [T(o[0] + a * k, o[1] + b * k) for a, b in L]
    line(q((.1, .62), (.1, -.05), (.62, -.05), (.82, -.62), (1.05, -.55)), .09, w, Z); line(q(*[(-.02 + .78 * cos(radians(a)), -.30 + .78 * sin(radians(a))) for a in range(100, 341, 15)]), .08, w, Z + .003); line(q((.12, .30), (.55, .30)), .08, w, Z + .006); M.face(w, [(*T(o[0] + .06 * k * 2 * cos(2 * pi * i / 14) + .05, o[1] + .47 + .12 * sin(2 * pi * i / 14)), Z + .003) for i in range(14)])
    # 花圃廣場接到排水帶：北側斜切（空拍圖），路邊一條長草的植草磚
    rows('concrete', [(48.9, -5.9, -3.4), (56.5, -5.9, 5.47), (60, -5.9, 5.47)], .0205); rows('concrete', [(60, 3.5, 5.47), (70.38, 3.5, 5.47)], .0205); rows('paver_yard', [(57.6, 4.45, 5.46), (69.6, 4.45, 5.46)], .026)
def build():
    lods('Campus_RampWall', lambda M: (wall(M), planter(M), pole(M)), 'Buildings', 0); proto('URailS', Sl.u_rail('steel', 1.08, .44, .030), 0)
def walls(floors):
    s = St.solid; P = path(.3); [s(min(a.x, b.x) - W / 2, max(a.x, b.x) + W / 2, min(a.y, b.y) - W / 2, max(a.y, b.y) + W / 2) for a, b in zip(P, P[1:])]; s(PX0, PX1, PY0, PY1); x, y = POLE; s(x - .06, x + .06, y - .06, y + .06)
    for x, y in BARS: s(x - .45, x + .45, y - .10, y + .10); s(x - .12, x + .12, y - .36, y + .36)
    y = 53.0
    while y < 68.4: b = min(y + .5, 68.6); x0 = min(rwall_x(y), rwall_x(b)); floors.append([round(v, 3) for v in (x0, max(rwall_x(y), rwall_x(b)) + (1.3 if y < 65 else 2.2), y, b, up(y) + .02, up(b) + .02)] + [1, 1]); y = b
def clear(n, x, y): return n.startswith(('Grass', 'Shrub', 'Litter', 'Rain', 'Terminalia', 'Mango', 'Palm')) and (5.4 < x < 19.4 and 50 < y < 82.4)
def place():
    """花台的草與兩棵樹（「圖書資訊大樓前2」）、U 型欄、植草磚縫的草"""
    for n, I in INST.items(): I[:] = [i for i in I if not clear(n, i[0], i[1])]
    r = random.Random(61); u = r.uniform; [put('URailS', x, y, .02, BA) for x, y in BARS]
    for i, y in enumerate((78.6, 72.6)): INST[f'Terminalia_{i}'].append([12.38, y, SOIL - .05, 1.3 + i * 2, .46, .46, .46])
    for i in range(300): INST[f'Grass_{i % 2}'].append([round(v, 4) for v in (u(PX0 + .4, PX1 - .3), u(PY0 + .4, PY1 - .3), SOIL - .01, u(0, 6.28), *(lambda k: (k, k, k * u(.4, .75)))(u(.28, .55)))])
    for i in range(130): k = u(.22, .46); put(f'Grass_{i % 2}', 4.5 + .92 * r.random() ** .5, u(57.8, 69.4), 0, u(0, 6.28), (k, k, k * u(.35, .7)))

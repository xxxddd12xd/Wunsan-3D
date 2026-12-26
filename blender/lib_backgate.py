"""操場後方小門與周邊：跑道南緣發黑的擋土牆與白鐵柵欄、橫牆上的小門、門外的巷道與黃黑矮牆、護欄外的住宅。座標同 2_build_scene.py，牆與房屋用絕對高度。
照片對照：操場後方小門.jpg（擋土牆、柵欄、小門）、操場後方小門(通道與建物1).jpg（巷道、三棟米黃透天、紅磚大樓、遠處白色大樓）、操場後方小門(通道與建物2).jpg（白色公寓、米黃四樓、白色鐵皮屋）。
三張都在同一點拍攝：由校園建築與住宅的方位角聯立求得 (4.1, 236.2)，誤差約 2 m。平面見 lib_terrain.py 的 BACK_W（跑道側牆面）、BACK_K（巷道外緣）、BACK_T（小門橫牆）。
門後與照片外的立面是推估，見 README"""
from lib_mesh import *; import lib_street as St, lib_road as Rd, lib_campus as Cp; from lib_terrain import BACK_W, BACK_K, BACK_T, BACK_Z, PLAZA, lin, side, back_z; ccw = St.ccw
Q = lambda: S.Q; up = lambda p, z: (p[0], p[1], z); GROUND = -4.0                    # 住宅區地面
S0, S1 = 5.8, 66.0                                                               # 沿牆里程：小門牆角、柵欄終點（之後落差小於 0.4 m，接回白色矮欄）
PANEL = (20.0, 25.6)                                                              # 浪板圍籬的里程範圍
GX0, GX1, GTOP_ = 10.02, 11.24, 5.20                                              # 小門開口
FLATS = (('frame_rose', (.150, .060, .044), .6, 0), ('awning_green', (.24, .47, .26), .6, .1), ('vine_dead', (.125, .056, .042), .95, 0), ('steel_worn', (.36, .355, .335), .42, .75), ('glass_teal', (.10, .19, .20), .12, .1))
def materials():
    """在 make_flat() 之前呼叫"""
    mat('wall_black', 'wall_black.jpg', scale=1 / 5.12); mat('kerb_stripe', 'kerb_stripe.jpg', scale=1 / 4.8); mat('tile_apt', 'tile_apt.jpg', rough=.5, scale=1 / 2.4); mat('tile_house', 'tile_house.jpg', rough=.6, scale=.5)
    for n, c, r, m in FLATS: mat(n, color=c, rough=r, metal=m)

# ============ 折線工具 ============
def walk(P, a, b, step):
    """沿折線取樣：[(里程, 點, 外法線)]，轉角一定取到"""
    s, C = 0, []
    for p, q in zip(P, P[1:]): C.append((s, V(p))); s += math.dist(p, q)
    C.append((s, V(P[-1]))); b = min(b, s); S_ = sorted({a, b, *(c for c, _ in C if a < c < b)}); out = []
    for u, v in zip(S_, S_[1:]): n = max(1, round((v - u) / step)); out += [u + (v - u) * i / n for i in range(n)]
    out.append(b); return [(t, *at_(P, t)) for t in out]
def at_(P, s):
    """折線里程 s 的點與外法線；轉角前後各 1.2 m 內平滑過渡"""
    def raw(s):
        c = 0
        for p, q in zip(P, P[1:]):
            l = math.dist(p, q)
            if s <= c + l or q == P[-1]: return V(p).lerp(V(q), min(1, max(0, (s - c) / l))), (V(q) - V(p)).normalized()
            c += l
    p, _ = raw(max(0, s)); t = (raw(s + 1.2)[1] + raw(max(0, s - 1.2))[1]).normalized() if s > 7.2 else raw(s)[1]; return p, V((t.y, -t.x))
def wtop(s): return lin([(0, 5.62), (1.4, 5.34), (4.5, 5.26), (S0, 5.20), (40, 5.18), (S1, 5.20)], s)
def lz(s): return lin(BACK_Z, s)
strip_w = lambda x: 3.1 if x > -14 else 4.8

# ============ 地面 ============
def ground(M):
    """巷道柏油、護欄邊的草皮帶。M：Ground（貼地）"""
    rnd = random.Random(161); W = walk(BACK_W, S0 - .3, 92, 1.5); K = walk(BACK_K, 5.4, 200, .5); kp = [p for _, p, _ in K]
    def out(p, n):                                                                # 由牆面朝外射線碰到護欄的距離
        best = 9.
        for a, b in zip(kp, kp[1:]):
            d, e = b - a, a - p; den = n.x * d.y - n.y * d.x
            if abs(den) < 1e-6: continue
            t, u = (e.x * d.y - e.y * d.x) / den, (e.x * n.y - e.y * n.x) / den
            if t > .3 and 0 <= u <= 1: best = min(best, t)
        return best
    E = [(p + n * .02, p + n * (out(p, n) - .02)) for _, p, n in W]
    for (a, b), (c, d) in zip(E, E[1:]): M.face('asphalt', [(*a, .022), (*b, .022), (*d, .022), (*c, .022)])
    M.face('asphalt', [(9.95, 224.95, .0215), (13.3, 225.15, .0215), (13.6, 226.8, .0215), (10.7, 227.4, .0215), (9.0, 226.6, .0215)][::1])
    # 靠護欄一側的草：由路邊燈桿往東漸窄（「通道與建物1」右下）
    G = [(8.0, 234.4), (6.7, 237.4), (5.5, 239.9), (4.1, 241.5), (2.0, 242.6), (-1.4, 244.1), (-1.2, 243.75), (1.2, 242.1), (2.6, 240.6), (4.2, 238.5), (5.9, 236.0), (7.4, 233.9)]
    n = 5
    for i in range(n): a, b, c, d = G[i], G[i + 1], G[10 - i], G[11 - i]; M.face('grass', [(*a, .030), (*b, .030), (*c, .030), (*d, .030)][::-1])
    for P in ([(-60, 262), (125, 262), (125, 330), (-60, 330)], [(4, 262), (12.5, 252), (34, 238), (125, 238), (125, 262)], [(62, 222), (125, 215), (125, 238), (38, 238)]): M.face('concrete', [(*p, .012) for p in P])                    # 住宅區的水泥空地
    for P in ([(-60, 285.8), (-3.5, 285.8), (-3.5, 289), (-60, 289)], [(-60, 290), (125, 290), (125, 296), (-60, 296)], [(62, 222), (125, 215), (125, 220), (63, 226)]): M.face('asphalt_old', [(*p, .020) for p in P])
    for x, y, a, b, r, m in ((1.8, 238.6, 1.3, 2.6, .7, 'asphalt_old'), (8.6, 228.6, .8, 1.8, -.6, 'asphalt_old'), (-6.5, 245.0, 2.4, 1.0, -.4, 'asphalt_new'), (-19, 247.8, 3.2, 1.0, 0, 'asphalt_old')): M.face(m, [(*p, .026) for p in Rd.rag(Rd.box(x, y, a, b, r))])
def decals(M):
    random.seed(162)
    for a, b, k in (((8.2, 228.8), (2.0, 240.2), .5), ((4.0, 238.4), (-9, 246.2), .4), ((-9, 246.0), (-24, 248.0), .4)): Rd.chain(M, (0, 1, 2, 3), a, b, 2.8, 1.8, .034, k)
    for _ in range(18): s = R(9, 60); p, n = at_(BACK_W, s); p = p + n * R(1.2, 3.0); Rd.quad(M, random.choice((0, 1, 2, 3, 4, 5, 10, 11, 12)), p.x, p.y, R(1.6, 2.8), R(1.0, 2.0), R(0, 6.28), .034)

# ============ 擋土牆、橫牆、黃黑矮牆 ============
_d = lambda s, z: .018 * sin(s * 2.1 + 1.7 * sin(z * 2.6)) + .012 * sin(s * 6.3 + z * 4.7) + .008 * sin(s * 14.7 - z * 9.1)
def panel_wall(M, P, zb, zt, m='wall_black', nz=4, u0=0, k=1):
    """直立牆面：上緣對齊貼圖頂端，水漬才會由牆頂流下。P=[(里程, 點, 外法線)]"""
    for (s, p, n), (t, q, o) in zip(P, P[1:]):
        f = lambda s, p, n, j: (lambda a, b: (lambda z: (*(p + n * (_d(s, z) * k if 0 < j < nz and Q() < 2 else 0)), z))(mix(b, a, j / nz)))(zb(s), zt(s))
        for j in range(nz):
            A = [f(s, p, n, j), f(s, p, n, j + 1), f(t, q, o, j + 1), f(t, q, o, j)]; uv = [((u0 + a) / 5.12, .995 - (zt(a) - z) / 2.56) for a, z in zip((s, s, t, t), (v[2] for v in A))]; v = q - p; ok = v.x * n.y - v.y * n.x < 0; M.face(m, A if ok else A[::-1], uv if ok else uv[::-1], smooth=True)      # 折線走向不同時面朝向要反過來
def cope(M, P, zt, w, m='concrete_dark', out=.05):
    """粗糙的牆頂：外緣缺角、中間微凸"""
    q = Q(); e = lambda s, k: (.020 * sin(s * 3.3 + k) + .014 * sin(s * 11.3 + 2 * k)) if q < 2 else 0
    R_ = lambda s, p, n: [(*(p + n * (out - .02)), zt(s) - .11), (*(p + n * (out + e(s, 0) * .6)), zt(s) - .035 + e(s, 1) * .4), (*(p + n * (out - .05 + e(s, 2) * .6)), zt(s)), (*(p - n * w * .5), zt(s) + .012 + e(s, 3) * .4), (*(p - n * w), zt(s) - .01)]
    for a, b in zip(P, P[1:]):
        A, B = R_(*a), R_(*b); v = b[1] - a[1]
        if v.x * a[2].y - v.y * a[2].x < 0: a, b, A, B = b, a, B, A
        for i in range(4): M.face(m, [A[i], A[i + 1], B[i + 1], B[i]], smooth=True)
        M.face(m, [(*a[1], zt(a[0]) - .11), A[0], B[0], (*b[1], zt(b[0]) - .11)])
def walls(M):
    q = Q(); P = walk(BACK_W, 0, S1 + 4, (.45, 1.6, 6)[q]); panel_wall(M, P, lambda s: lz(s) - .6, lambda s: wtop(s) - .10, nz=(9, 3, 1)[q]); cope(M, P, wtop, .50)
    for (s, p, n), (t, r_, o) in zip(P, P[1:]):                                       # 牆頂內側的草帶，蓋住地形在牆後的落差
        w0, w1 = strip_w(p.x), strip_w(r_.x); g = lambda s, p, n, k, w: (*(p - n * mix(.48, w, k)), mix(wtop(s) - .012, PLAZA + .012, sstep(0, 1, k)))
        for i in range(3): a, b = i / 3, (i + 1) / 3; M.face('grass', [g(t, r_, o, a, w1), g(t, r_, o, b, w1), g(s, p, n, b, w0), g(s, p, n, a, w0)], smooth=True)
    if q < 2:
        for s in [8.6 + i * 2.44 for i in range(23)]:                               # 洩水管
            p, n = at_(BACK_W, s); z = lz(s) + .62; M.tube('gym_grey', [(*(p - n * .05), z), (*(p + n * .055), z - .01)], .030, 12); M.tube('hole_dark', [(*(p + n * .050), z), (*(p + n * .058), z - .001)], .022, 12)
            for h in (.55, 1.20) if q == 0 else (): M.tube('hole_dark', [(*(at_(BACK_W, s + 1.2)[0] - n * .03), lz(s) + h), (*(at_(BACK_W, s + 1.2)[0] + n * .012), lz(s) + h)], .014, 7)
    # 小門所在的橫牆：開口上方一道楣樑，西段折向西南
    tz, th = 5.43, .30; T = BACK_T; z0 = 3.4; step = (.4, 1.5, 6)[q]
    L = M.edge((GX1, 224.8), T[0]); M.X = Matrix()                                   # 外側朝巷道（南）
    def seg(a, b, zb, zt, u):
        a, b = V(a), V(b); l = (b - a).length; e = (b - a) / l; n = V((e.y, -e.x)) * -1; k = max(1, round(l / step)); pts = [(l * i / k, b.lerp(a, i / k), n) for i in range(k + 1)]
        panel_wall(M, [(s, p, n) for s, p, n in pts], lambda s: zb, lambda s: zt, nz=(6, 2, 1)[q] if zt - zb > 1 else 1, u0=u, k=.6); inner = [(s, p - n * th, -n) for s, p, n in pts][::-1]; panel_wall(M, inner, lambda s: zb, lambda s: zt, 'wall_stain', nz=1, k=0)
        M.face('concrete_dark', [(*b, zb), (*a, zb), (*(a - n * th), zb), (*(b - n * th), zb)])
        for r_ in (0,): cope(M, pts, lambda s: tz, th + .03)
        for p, sgn in ((a, 1), (b, -1)): f = [(*p, zb), (*(p - n * th), zb), (*(p - n * th), zt), (*p, zt)]; M.face('wall_black', f[::-1] if sgn > 0 else f, [((v[0] + v[1]) / 5.12, .99 - (zt - v[2]) / 2.56) for v in (f[::-1] if sgn > 0 else f)])
    y = lambda x: mix(224.8, 225.0, (x - 9.95) / 3.15)
    for a, b, c in zip(T, T[1:], T[2:]): b = V(b); d, e = (b - V(a)).normalized(), (V(c) - b).normalized(); b = b + (V((d.y, -d.x)) + V((e.y, -e.x))) * .02; W_ = [tuple(b), tuple(b + V((d.y, -d.x)) * (th - .025)), tuple(b + V((e.y, -e.x)) * (th - .025))]; W_ = ccw(W_); M.stack('wall_stain', [(W_, z0 - 1), (W_, tz - .03)])      # 轉折處的楔形
    seg((9.95, 224.8), (GX1, y(GX1)), GTOP_, tz - .02, 0); seg((GX1, y(GX1)), T[1], z0, tz - .02, 1.4); seg(T[1], T[2], z0 - .6, tz - .02, 3.6); seg(T[2], T[3], z0 - 1.2, tz - .02, 6.3)
    a, b = V(T[1]).lerp(V(T[2]), .60), V(T[1]).lerp(V(T[2]), .18); L = M.edge(a, b); M.box('gym_grey', 0, L, -.035, .02, z0 + .30, z0 + 1.75, 'b'); M.box('alu', .05, L - .05, -.05, -.034, z0 + .36, z0 + 1.70, 'b'); M.X = Matrix()             # 牆面上的淺灰鐵門
    # 黃黑矮牆
    K = walk(BACK_K, 5.4, 78, (.34, 1.3, 5)[q]); kz = lambda p: Tn.H(p.x, p.y); H_ = .44; w = .26
    for (s, p, n), (t, r_, o) in zip(K, K[1:]):                                       # 法線 n 朝外（下坡側）
        zp, zr = kz(p - n * .30), kz(r_ - o * .30); tp, tr = zp + H_ + (.012 * sin(s * 5.1) if q < 2 else 0), zr + H_ + (.012 * sin(t * 5.1) if q < 2 else 0); I, J = p - n * .02, r_ - o * .02; O, U = p + n * w, r_ + o * w; m = 'kerb_stripe'; k = 2 if q == 0 else 1
        for j in range(k):
            f = lambda c, nn, s, z0, z1, j: (*(c - nn * (.012 * sin(s * 9 + j * 2.2) if 0 < j < k else 0)), mix(z0, z1, j / k)); A = [f(J, o, t, zr - .12, tr - .03, j), f(J, o, t, zr - .12, tr - .03, j + 1), f(I, n, s, zp - .12, tp - .03, j + 1), f(I, n, s, zp - .12, tp - .03, j)]; M.face(m, A[::-1], [(a / 4.8, (j + b) / k * .92 + .04) for a, b in ((s, 0), (s, 1), (t, 1), (t, 0))], smooth=True)
        M.face(m, [(*I, tp - .03), (*(I + n * .04), tp), (*(J + o * .04), tr), (*J, tr - .03)], [(s / 4.8, .90), (s / 4.8, .97), (t / 4.8, .97), (t / 4.8, .90)], smooth=True); M.face('concrete_dark', [(*(J + o * .04), tr), (*(U - o * .03), tr - .004), (*(O - n * .03), tp - .004), (*(I + n * .04), tp)][::-1], smooth=True)
        M.face('concrete_dark', [(*(O - n * .03), tp - .004), (*(U - o * .03), tr - .004), (*U, tr - .04), (*O, tp - .04)][::-1], smooth=True); M.face('wall_black', [(*O, tp - .04), (*U, tr - .04), (*U, zr - 2.0), (*O, zp - 2.0)][::-1], [(s / 5.12, .24), (t / 5.12, .24), (t / 5.12, .99), (s / 5.12, .99)])
    for (s, p, n), g in ((K[0], 1), (K[-1], -1)): z = kz(p - n * .3); f = [(*(p - n * .02), z - 1), (*(p + n * w), z - 1), (*(p + n * w), z + H_ - .03), (*(p - n * .02), z + H_ - .03)]; M.face('concrete_dark', f[::g])
    if q == 2: return
    for s in [6.2 + i * 6.1 for i in range(12)]: p, n = at_(BACK_K, s); z = kz(p - n * .3); M.tube('hole_dark', [(*(p - n * .01), z + .12), (*(p - n * .034), z + .12)], .028, 10)

# ============ 白鐵柵欄、浪板、護欄 ============
def fence(M):
    """跑道側牆頂的不鏽鋼柵欄：方柱高出上橫桿，扁方橫桿、圓直桿；拍攝點以東改為浪板圍籬"""
    q = Q(); m = 'steel_worn'; n_ = round((S1 - S0 - .3) / 2.3); X = [S0 + .3 + (S1 - S0 - .3) * i / n_ for i in range(n_ + 1)]
    def base(s): p, n = at_(BACK_W, s); return p - n * .30, n, wtop(s)
    for s in X:
        if PANEL[0] + .5 < s < PANEL[1] - .5: continue
        p, n, z = base(s); t = V((-n.y, n.x)); c = [p + t * a * .042 + n * b * .042 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c = ccw([tuple(v) for v in c]); i = off(c, -.008)
        M.stack(m, [(c, z - .25), (c, z + 1.79), (i, z + 1.80)]) if q < 2 else M.stack(m, [(c, z - .1), (c, z + 1.8)])
        if q == 0: [M.stack(m, [(off(c, .004), z + h), (off(c, .004), z + h + .012)], False) for h in (.262, .352, 1.292, 1.382)]
    for a, b in zip(X, X[1:]):
        if a > PANEL[0] - 1.2 and b < PANEL[1] + 1.2: continue
        (p, n, z), (r_, o, y) = base(a), base(b); L = M.edge(p, r_); lo, hi = .27, 1.30; k = 8; X0 = M.X
        for h, t in ((lo, .075), (hi, .075)):
            if q == 2: M.face(m, [(L, -.02, z + h), (0, -.02, z + h), (0, -.02, z + h + t), (L, -.02, z + h + t)][::-1]); M.face(m, [(0, .02, z + h), (L, .02, z + h), (L, .02, z + h + t), (0, .02, z + h + t)][::-1]); continue
            M.stack(m, [(rect(.042, L - .042, -.020, .020), z + h), (rect(.042, L - .042, -.023, .023), z + h + .006), (rect(.042, L - .042, -.023, .023), z + h + t - .006), (rect(.042, L - .042, -.020, .020), z + h + t)])
        for i in range(1, k + 1) if q < 2 else range(1, k + 1, 2):
            x = L * i / (k + 1)
            if q == 2: M.box(m, x - .03, x + .03, -.004, .004, z + lo, z + hi, 'td')
            else: M.tube(m, [(x, 0, z + lo + .07), (x, 0, z + hi + .003)], .019, (9, 5)[q], cap=False)
            if q == 0: M.tube(m, [(x, 0, z + lo + .072), (x, 0, z + lo + .080)], .024, 9)
        M.X = Matrix()
    # 浪板圍籬：灰白鋼浪板、方管立柱
    a, b = PANEL; P = [base(s) for s in (a, (a + b) / 2, b)]
    for (p, n, z), (r_, o, y) in zip(P, P[1:]):
        L = M.edge(p, r_); k = max(4, round(L / (.095, .19, .7)[q])); f = lambda i: (L * i / k, -.022 if i // 2 % 2 else .022) if q < 2 else (L * i / k, 0); h0, h1 = z + .06, z + 1.44
        for i in range(k): (u, v), (s, t) = f(i), f(i + 1); Cp.both(M, 'metal_cream', [(u, v, h0), (s, t, h0), (s, t, h1), (u, v, h1)], d=.006)
        for h in (h0 + .1, (h0 + h1) / 2, h1 - .08) if q < 2 else (): M.box('steel', 0, L, .036, .07, h, h + .05)
        for x in (0, L / 2, L): M.box('gym_grey', x - .05, x + .05, .03, .13, z - .2, h1 + (.32 if x != L / 2 else .1), 'd')
        if q == 0: [M.tube('steel', [(L * i / 14, -.026, h), (L * i / 14, -.036, h)], .012, 8) for i in range(1, 14) for h in (h0 + .12, (h0 + h1) / 2 + .02, h1 - .06)]
        M.X = Matrix()
    # 巷道外緣護欄：兩道鋼管，立柱埋在矮牆背面
    K = walk(BACK_K, 5.6, 74, (.9, 1.8, 5)[q]); kz = lambda p, n: Tn.H(*(p - n * .30)); w = .20
    for h, r in ((.60, .024), (.90, .030)): M.tube(m, [(*(p + n * w), kz(p, n) + h) for _, p, n in K], r, 10)
    for s in [5.7 + i * 1.98 for i in range(35)]: p, n = at_(BACK_K, s); z = kz(p, n); q < 2 and (M.tube(m, [(*(p + n * w), z + .30), (*(p + n * w), z + .90)], .020, 8, cap=False), q == 0 and M.tube(m, [(*(p + n * w), z + .43), (*(p + n * w), z + .455)], .042, 10))
def gate(M):
    """橫牆上的小門：外框、成對直桿下端彎成 U 形、四道橫扁鐵，內襯淺色鋼板（「操場後方小門」左側）"""
    q = Q(); y = 224.98; x0, x1 = GX0 + .015, GX1 - .015; z0 = Tn.H(10.6, 225.6) + .03; z1 = GTOP_ - .02; L = M.edge((x1, y), (x0, y)); M.X = Matrix.Translation((0, 0, 0)) @ Matrix(((-1, 0, 0, x1), (0, -1, 0, y - .16), (0, 0, 1, 0), (0, 0, 0, 1))); m = 'steel_worn'; f = .045      # 局部 x 由西往東，-y 朝巷道
    M.box('csu_light', f, L - f, .050, .056, z0 + .02, z1 - .03); [M.box(m, f, L - f, .056, .080, z, z + .035, 'flr') for z in (z0 + .04, mix(z0, z1, .5), z1 - .09)]; [M.box(m, x, x + .035, .056, .076, z0 + .08, z1 - .09, 'ftd') for x in (f, L / 2, L - f - .035)]
    for a, b in ((0, f), (L - f, L)): M.box(m, a, b, -.01, .05, z0, z1)
    for a, b in ((z0, z0 + .04), (z1 - f, z1)): M.box(m, f, L - f, -.01, .05, a, b, 'lr')
    H = [mix(z0, z1, t) for t in (.22, .44, .64, .84)]; n = 5; w = (L - 2 * f) / n; seg = (14, 7, 3)[q]
    for i in range(n):                                                             # U 形直桿
        a = f + (i + .22) * w; b = f + (i + .78) * w; r = (b - a) / 2; c = (a + b) / 2; zc = z0 + .07 + r; M.tube(m, [(a, .012, z1 - .04), (a, .012, zc)] + [(c - r * cos(pi * k / seg), .012, zc - r * sin(pi * k / seg)) for k in range(1, seg)] + [(b, .012, zc), (b, .012, z1 - .04)], .0125, 11, cap=False)
        q < 2 and M.tube(m, [(f + i * w if i else f + .004, .012, z0 + .04), (f + i * w if i else f + .004, .012, z1 - .04)], .0125, 9, cap=False)
    for z in H: M.box('steel_dark', f, L - f, -.006, .002, z, z + .028, 'lr')
    if q < 2:
        M.box(m, L - .16, L - .05, -.035, -.008, z0 + .52, z0 + .70); M.tube('bronze', [(L - .105, -.05, z0 + .50), (L - .105, -.05, z0 + .44)], .022, 12); [M.box('steel_dark', a, a + .05, .03, .07, z, z + .12) for a in (.0,) for z in (z0 + .12, z1 - .26)]
        M.box('steel_dark', -.02, L + .02, .055, .10, z1 + .005, z1 + .04)
    if q == 0: [M.tube('steel_bright' if 'steel_bright' in FLAT else 'alu', [(a, -.010, z + .014), (a, -.006, z + .014)], .006, 7) for z in H for a in [f + (i + k) * w for i in range(n) for k in (.22, .78)]]
    M.X = Matrix()
def props(M):
    """牆頂的灰色管線、垂到牆面的枯藤、橫牆上的鐵絲網框"""
    q = Q(); rnd = random.Random(163); W = lambda s, d, z: (lambda p, n: (*(p + n * d), wtop(s) + z))(*at_(BACK_W, s))
    A = [(6.0, -.05, .30), (7.4, -.18, .05), (9.0, -.22, .22), (10.6, -.24, .27), (12.2, -.20, .26), (13.8, -.10, .15), (15.4, -.02, .06), (17.5, .0, .035), (19.8, .02, .035), (22, -.04, .04)]; M.tube('gym_grey', Rd_cat([W(*a) for a in A], (6, 2, 1)[q]), .024, 9)
    B = [(14.4, -.34, .05), (16.4, -.16, .04), (18.6, -.06, .035), (21, -.10, .035)]; M.tube('gym_grey', Rd_cat([W(*a) for a in B], (5, 2, 1)[q]), .019, 8)
    for i in range((46, 20, 0)[q]):                                                # 枯藤
        s = rnd.choice((7.4, 9.2, 13.2, 14.6, 15.8, 16.9, 18.6)) + rnd.uniform(-.7, .7); l = rnd.uniform(.25, 1.25) * (1 if i % 3 else 1.3); l = min(l, wtop(s) - lz(s) - .3); dx = rnd.uniform(-.5, .5); n = 8; P = [W(s - dx * .3, -.25, .03), W(s, .03, .035)] + [W(s + dx * (k / n) ** 1.3 + .022 * sin(k * 1.5 + i), .055 + .012 * sin(k * 1.4 + i) + .02, -l * k / n) for k in range(1, n + 1)]; M.tube('vine_dead', St.cat(P, 3) if q == 0 else P, rnd.uniform(.003, .0055), 5, .0014)
        if q == 0:
            for k in range(3): j = rnd.randrange(2, n); a = V(P[j]); M.tube('vine_dead', [a, a + V((rnd.uniform(-.10, .10), rnd.uniform(-.10, .10), rnd.uniform(-.05, .06))), a + V((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), rnd.uniform(-.28, -.05)))], .003, 4, .0012)
    y = lambda x: mix(224.8, 225.0, (x - 9.95) / 3.15) - .15; z = 5.43; a, b = 11.0, 13.05                                                                          # 鐵絲網框
    M.tube('gym_grey', [(a, y(a), z + .02), (a, y(a), z + .62), (b, y(b), z + .62), (b, y(b), z + .02)], .018, 10); M.tube('gym_grey', [(a, y(a), z + .05), (b, y(b), z + .05)], .014, 8)
    if q == 0:
        for g in (1, -1):
            for i in range(-12, 42):                                                # 菱形網：兩組斜線裁在框內
                u0, u1 = i * .05 * 1.0, i * .05 + .57; t0, t1 = (0, 1); lo, hi = max(0, -u0 / .57), min(1, (b - a - u0) / .57)
                if hi - lo < .05: continue
                f = lambda t: (lambda x, h: (a + x, y(a + x), z + .05 + h))((u0 + .57 * t) if g > 0 else (b - a) - (u0 + .57 * t), .57 * t); M.tube('steel', [f(lo), f(hi)], .0022, 3, cap=False, raw=True)
    else: Cp.net(M, (a, y(a), z + .05), (b, y(b), z + .05), (b, y(b), z + .62), (a, y(a), z + .62), .05)
def Rd_cat(P, k): return St.cat(P, k) if k > 1 else P
def lane_pole(M):
    """巷道邊的鍍鋅圓錐燈桿（「通道與建物1」）：底座法蘭、維修孔、反光貼紙與編號貼紙；燈臂在畫面外，依一般路燈推估"""
    q = Q(); m = 'gym_grey'; M.tube(m, [(0, 0, 0), (0, 0, 2.4), (0, 0, 5.0), (0, 0, 7.6)] + St.cat([(0, 0, 7.6), (0, -.10, 8.1), (0, -.45, 8.5), (0, -1.2, 8.72)], (6, 3, 1)[q])[1:], .088, 18, .042); M.stack('concrete', [(rect(-.24, .24, -.24, .24, .04), -.25), (rect(-.24, .24, -.24, .24, .04), .03), (rect(-.21, .21, -.21, .21, .04), .05)])
    P = [(-1.1, .04, .03), (-1.25, .085, .055), (-1.55, .115, .065), (-1.80, .09, .05), (-1.92, .03, .02)]; k = (20, 10, 6)[q]; St.surf(M, 'pl_silver', [[(w * cos(2 * pi * i / k), y, 8.73 + h * sin(2 * pi * i / k)) for i in range(k + 1)] for y, w, h in P]); M.stack('lamp', [(rect(-.07, .07, -1.75, -1.3, .03), 8.665), (rect(-.08, .08, -1.77, -1.28, .03), 8.69)])
    if q == 2: return
    M.tube('paint_white', [(0, 0, 1.62), (0, 0, 1.69)], .0915, 18, cap=False); M.box('pl_red', -.045, .045, -.0905, -.080, 1.36, 1.48, 'b'); M.box('paper', -.030, .030, -.0945, -.0905, 1.40, 1.45, 'b')
    M.tube(m, [(0, 0, .05), (0, 0, .07)], .19, 20); M.box('steel', -.050, .050, .076, .092, .55, .95)
    for a in range(4): t = pi / 4 + a * pi / 2; M.tube('steel_dark', [(.15 * cos(t), .15 * sin(t), .06), (.15 * cos(t), .15 * sin(t), .12)], .012, 8); M.stack(m, [(ccw([(.10 * cos(t) - .006 * sin(t), .10 * sin(t) + .006 * cos(t)), (.10 * cos(t) + .006 * sin(t), .10 * sin(t) - .006 * cos(t)), (.17 * cos(t) + .006 * sin(t), .17 * sin(t) - .006 * cos(t)), (.17 * cos(t) - .006 * sin(t), .17 * sin(t) + .006 * cos(t))]), .07), (ccw([(.09 * cos(t) - .006 * sin(t), .09 * sin(t) + .006 * cos(t)), (.09 * cos(t) + .006 * sin(t), .09 * sin(t) - .006 * cos(t)), (.105 * cos(t) + .006 * sin(t), .105 * sin(t) - .006 * cos(t)), (.105 * cos(t) - .006 * sin(t), .105 * sin(t) + .006 * cos(t))]), .22)])
    for z in (2.35, 5.0, 7.55): M.tube(m, [(0, 0, z), (0, 0, z + .04)], .080 if z < 3 else .066 if z < 6 else .048, 18)
def curve_lamp(M):
    """小門後方的鵝頸燈（「操場後方小門」左側）"""
    q = Q(); m = 'white_clean'; A = St.cat([(0, 0, 3.3), (0, -.16, 3.85), (0, -.60, 4.25), (0, -1.25, 4.42), (0, -1.75, 4.40)], (8, 3, 1)[q]); M.tube(m, [(0, 0, 0), (0, 0, 1.5), (0, 0, 3.3)] + A[1:], .055, 14, .030); k = (18, 10, 6)[q]
    St.surf(M, 'pl_silver', [[(w * cos(2 * pi * i / k), y, 4.385 + h * sin(2 * pi * i / k)) for i in range(k + 1)] for y, w, h in ((-1.68, .03, .03), (-1.80, .085, .05), (-2.05, .105, .058), (-2.25, .07, .04), (-2.33, .02, .015))]); M.stack('lamp', [(rect(-.07, .07, -2.2, -1.85, .03), 4.33), (rect(-.075, .075, -2.21, -1.84, .03), 4.35)])
    if q == 2: return
    M.stack('concrete', [(rect(-.2, .2, -.2, .2, .03), -.3), (rect(-.2, .2, -.2, .2, .03), .06), (rect(-.18, .18, -.18, .18, .03), .08)]); M.tube(m, [(0, 0, .08), (0, 0, .10)], .13, 20)
    for a in range(4): t = pi / 4 + a * pi / 2; M.tube('steel_dark', [(.10 * cos(t), .10 * sin(t), .09), (.10 * cos(t), .10 * sin(t), .14)], .010, 8)
    for z in (1.5, 3.28): M.tube(m, [(0, 0, z), (0, 0, z + .04)], .060, 16)
    M.box('steel', -.04, .04, .048, .060, .5, .82)

# ============ 住宅立面零件（M.edge 座標：x 由左到右、-y 朝外） ============
def wn(M, x0, x1, z0, z1, n=2, d=0., fm='alu', tr=.66, box=None, grille=None, awn=None, sill=None, glass=None, cur=.5):
    """鋁窗。box=(材質, 寬, 凸出) 是外凸的窗框；grille：'bars' 直條鐵窗、'mesh' 菱格、'cage' 凸出的鐵窗籠；awn：遮雨板材質；tr：氣窗橫料的高度比例"""
    q = Q(); g = glass or ('win_lit' if R(0, 1) < .3 else 'win_dark'); y = d - .012; M.face(g, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); f = .045; zt = mix(z0, z1, tr) if tr else z1
    if box:
        m, w, o = box
        for a, b, c, e in ((x0 - w, x0, z0 - w, z1 + w), (x1, x1 + w, z0 - w, z1 + w), (x0, x1, z0 - w, z0), (x0, x1, z1, z1 + w)): M.box(m, a, b, d - o, d, c, e, 'b')
    if q == 2: return
    for a, b in ((z0, z0 + f), (z1 - f, z1)): M.box(fm, x0, x1, d - .06, d, a, b, 'b')
    for i in range(n + 1): x = mix(x0, x1 - f, i / n); M.box(fm, x, x + f, d - .06 * (1 if i in (0, n) else .8), d, z0 + f, z1 - f, 'btd')
    if tr: M.box(fm, x0 + f, x1 - f, d - .05, d, zt - f / 2, zt + f / 2, 'blr')
    if sill: M.box(sill, x0 - .06, x1 + .06, d - .12, d, z0 - .06, z0 - .002, 'b')
    if awn:
        o = .42; a, b = x0 - .1, x1 + .1; Cp.both(M, awn, [(a, d - o, z1 + .02), (b, d - o, z1 + .02), (b, d, z1 + .20), (a, d, z1 + .20)], d=.01)
        for x in (a, b): M.tube('alu', [(x, d - o + .02, z1 + .02), (x, d, z1 - .12)], .010, 5)
        if q == 0:
            for i in range(1, max(2, int((b - a) / .16))): x = a + i * .16; M.box(awn, x - .008, x + .008, d - o, d - .01, z1 + .034, z1 + .046, 'd') if 0 else M.tube(awn, [(x, d - o, z1 + .030), (x, d, z1 + .210)], .010, 5)
    if q: grille and M.box('alu', x0, x1, d - .11, d - .10, zt - .02, zt + .02); return
    for i in range(n):                                                          # 窗簾、每扇各自決定
        if R(0, 1) < cur and not glass: a, b = mix(x0, x1, i / n) + f, mix(x0, x1, (i + 1) / n) - .01; k = R(.4, 1); M.face('curtain', [(a, y - .004, mix(z1, z0, k)), (b, y - .004, mix(z1, z0, k)), (b, y - .004, z1 - f), (a, y - .004, z1 - f)])
    if grille in ('bars', 'mesh'):
        e = d - (box[2] if box else .10) + .01; k = max(2, round((x1 - x0) / (.12 if grille == 'bars' else .11)))
        for i in range(k + 1): x = mix(x0, x1, i / k); M.tube('alu', [(x, e, z0), (x, e, z1)], .007, 4, cap=False)
        for z in [mix(z0, z1, j / (3 if grille == 'bars' else 14)) for j in range((3 if grille == 'bars' else 14) + 1)]: M.tube('alu', [(x0, e, z), (x1, e, z)], .007, 4, cap=False)
    if grille == 'cage': cage(M, x0 - .08, x1 + .08, z0 - .12, z1 + .1, d, .42)
def pane(M, x0, x1, z0, z1, *a, **k): M.face('win_lit' if R(0, 1) < .3 else 'win_dark', [(x0, -.02, z0), (x1, -.02, z0), (x1, -.02, z1), (x0, -.02, z1)])      # 遠看只留玻璃
def cage(M, x0, x1, z0, z1, d, o, m='white_clean', top=None):
    """凸窗鐵籠：直條密排、上下框"""
    if Q() == 2: return
    P = [(x0, d), (x0, d - o), (x1, d - o), (x1, d)]
    for z in (z0, mix(z0, z1, .5), z1): M.tube(m, [(*p, z) for p in P], .014, 5)
    for (a, b), (c, e) in zip(P, P[1:]):
        k = max(2, round(math.dist((a, b), (c, e)) / (.12 if Q() == 0 else .4)))
        for i in range(k + 1): t = i / k; M.tube(m, [(mix(a, c, t), mix(b, e, t), z0), (mix(a, c, t), mix(b, e, t), z1)], .008, 4, cap=False)
    M.box('alu', x0, x1, d - o, d, z0 - .02, z0, ''); top and Cp.both(M, top, [(x0 - .05, d - o - .1, z1 + .03), (x1 + .05, d - o - .1, z1 + .03), (x1 + .05, d, z1 + .16), (x0 - .05, d, z1 + .16)], d=.012)
def wac(M, x, z, d=0, hood='frame_rose'):
    """窗型冷氣：水泥遮板夾著機身"""
    M.box(hood, x - .10, x + .82, d - .52, d, z + .50, z + .57); M.box(hood, x - .10, x + .82, d - .48, d, z - .10, z - .03)
    if R(0, 1) < .75:
        M.box('ac_white', x, x + .70, d - .40, d, z, z + .44)
        if Q() == 0: [M.box('mat_dark', x + .05, x + .42, d - .405, d - .40, z + .05 + i * .045, z + .068 + i * .045, 'b') for i in range(8)]; M.box('gym_grey', x + .47, x + .66, d - .404, d - .40, z + .05, z + .38, 'b')
    else: M.box('hole_dark', x + .02, x + .68, d - .012, d, z, z + .46, 'b')
def sac(M, x, z, d=0, w=.82):
    """分離式室外機與角鐵架：格柵、扇葉、冷媒管"""
    q = Q(); M.box('ac_white', x, x + w, d - .42, d - .12, z, z + .58)
    if q == 2: return
    c = (x + w * .40, z + .29); n = (20, 10)[q]; ring = lambda r, y: [(c[0] + r * cos(2 * pi * i / n), y, c[1] + r * sin(2 * pi * i / n)) for i in range(n)]; M.face('mat_dark', ring(.235, d - .424)[::1]); M.box('steel_dark', x - .03, x + w + .03, d - .42, d, z - .05, z - .004)
    if q == 0:
        for r in (.07, .13, .19, .24): p = ring(r, d - .432); M.tube('ac_white', p + p[:1], .005, 4, cap=False)
        for i in range(8): a = pi * i / 8; M.tube('ac_white', [(c[0] + .24 * cos(a), d - .431, c[1] + .24 * sin(a)), (c[0] - .24 * cos(a), d - .431, c[1] - .24 * sin(a))], .004, 4)
        M.tube('white_clean', [(x + w, d - .25, z + .15), (x + w + .08, d - .22, z + .12), (x + w + .10, d - .05, z + .02), (x + w + .10, d - .04, z - .9)], .022, 7)
def rail(M, P, h=1.0, m='black', step=.14, r=.009, post=1.6, bars=()):
    """鐵欄杆：方頭立柱、上下橫桿、密排直桿。P 為底部折線（含高度）"""
    q = Q(); P = [V(p) for p in P]; Z = V((0, 0, h))
    for a, b in zip(P, P[1:]):
        L = (b - a).length; [M.tube(m, [a + Z * k, b + Z * k], .018 if k == 1 else .012, 5, cap=False) for k in ((1, .12, *bars) if q < 2 else (1,))]
        for i in range(max(1, round(L / post)) + 1): p = a.lerp(b, i / max(1, round(L / post))); M.tube(m, [p, p + Z * 1.04], .020, 5)
        if q == 0 and step: [M.tube(m, [a.lerp(b, i / k) + Z * .12, a.lerp(b, i / k) + Z], r, 4, cap=False) for k in (max(1, round(L / step)),) for i in range(1, k)]
        elif q == 1 and step: [M.tube(m, [a.lerp(b, i / k) + Z * .12, a.lerp(b, i / k) + Z], r * 1.6, 3, cap=False, raw=True) for k in (max(1, round(L / .45)),) for i in range(1, k)]
def tank(M, x, y, z, r=.62, h=1.5):
    """不鏽鋼水塔：波紋桶身、圓頂、角鐵架與管線"""
    q = Q(); n = (30, 14, 7)[q]; pr = [(r * .96, .5)] + ([(r * (1 if i % 2 else .955), .5 + h * (i + .5) / 14) for i in range(14)] if q == 0 else []) + [(r, .5 + h), (r * .72, .5 + h + .16), (r * .24, .5 + h + .24), (.12, .5 + h + .30), (0, .5 + h + .30)]; Cp.lathe_up(M, 'chrome', pr, n, x, y, z); M.box('steel', x - r * .8, x + r * .8, y - r * .8, y + r * .8, z + .42, z + .5)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): M.box('steel', x + a * r * .72 - .03, x + a * r * .72 + .03, y + b * r * .72 - .03, y + b * r * .72 + .03, z, z + .42, 'td')
    q < 2 and M.tube('steel', [(x + r, y, z + .7), (x + r + .25, y, z + .7), (x + r + .25, y, z + .05)], .022, 7)
def solar_heater(M, X, z):
    """太陽能熱水器：橫臥儲水桶、斜置集熱板"""
    q = Q(); X0 = M.X; M.X = X; M.tube('chrome', [(-1.0, .55, z + 1.25), (-.96, .55, z + 1.25), (.96, .55, z + 1.25), (1.0, .55, z + 1.25)], .27, 18, rs=[.20, .27, .27, .20]); f = [(-1.0, -1.1, z + .35), (1.0, -1.1, z + .35), (1.0, .35, z + 1.05), (-1.0, .35, z + 1.05)]; Cp.both(M, 'solar', f, d=.05)
    for a, b in zip(f, f[1:] + f[:1]): M.tube('alu', [a, b], .025, 6)
    for x in (-.85, .85): M.tube('steel', [(x, -1.0, z), (x, -1.0, z + .36)], .02, 6); M.tube('steel', [(x, .55, z), (x, .55, z + 1.0)], .02, 6); q < 2 and M.tube('steel', [(x, -.9, z + .05), (x, .5, z + .7)], .014, 5)
    M.X = X0
def slab_roof(M, P, z, m, h=.35, t=.18, floor='concrete'):
    """女兒牆與屋面"""
    P = ccw(P); M.stack(m, [(P, z), (P, z + h), (off(P, -t), z + h), (off(P, -t), z + .05)], False); M.face(floor, [(*p, z + .05) for p in off(P, -t)])

# ============ 三棟米黃透天（「通道與建物1」） ============
HU, HV, HC = V((-.8605, .5095)), V((.5095, .8605)), V((3.2, 253.3))              # 沿正面往左、往屋後、第一棟右前角
hp = lambda s, t: tuple(HC + HU * s + HV * t)
def box_st(M, m, s0, s1, t0, t1, z0, z1): P = [hp(s1, t0), hp(s0, t0), hp(s0, t1), hp(s1, t1)]; M.stack(m, [(P, z0), (P, z1)]); return P
def houses(M):
    """三樓挑出的方盒、暗紅窗框，二樓以下內縮；屋頂黑鐵欄杆、水塔與太陽能熱水器"""
    q = Q(); m = 'tile_house'; Z3, ZR = 3.38, 6.55; G = GROUND; rose = ('frame_rose', .16, .16)
    for k in range(3):
        o = 7.8 * k; W_ = 5.45; D0, D1 = 5.2, 15.4; w = 2.4 if k < 2 else 2.2
        A = box_st(M, m, o, o + W_, 0, D0 + .05, Z3, ZR); B = box_st(M, m, o - w, o + W_, D0, D1, Z3, ZR); i = .55; box_st(M, 'wall_cream', o + i, o + W_ - i * .8, i, D0 + .5, G - .6, Z3); box_st(M, 'wall_cream', o - w + i * .6, o + W_ - i * .8, D0 + i * .6, D1 - .2, G - .6, Z3)
        q < 2 and [M.stack('concrete_dark', [(off(ccw(P), .012), Z3 - .015), (off(ccw(P), .012), Z3 + .03)], False) for P in (A, B)]
        # 正面三樓
        L = M.edge(hp(o + W_, 0), hp(o, 0)); a, b = L * .15, L * .68
        if k == 0: wn(M, a, b, 4.32, 5.86, 4, 0, 'alu', .0, rose, 'mesh', cur=.2)
        else: wn(M, a, b, 4.32, 5.72, 4, 0, 'alu', 0, rose, 'bars', 'awning_green')
        pipe_(M, L * .13, 1.0 if k else -1, 4.1); L = M.edge(hp(o, 0), hp(o, D0)); wn(M, L * .24, L * .96, 4.30, 5.84, 4, 0, 'alu', .64, rose, cur=.6)                         # 右側面
        if k == 0: M.box('concrete', L * .02, L * .98, -.02, 0, Z3, Z3 + .05, 'b')
        L = M.edge(hp(o, D0), hp(o - w, D0)); wn(M, L * .12, L * .62, 4.40, 5.80, 2, 0, 'alu', .64, rose, cur=.8)                                                       # 內凹處朝前的短面
        L = M.edge(hp(o - w, D0), hp(o - w, D1)); [wn(M, a, a + 1.7, 4.36, 5.80, 3, 0, 'alu', .64, rose) for a in (.5, 4.2, 7.6)]
        L = M.edge(hp(o + W_, D1), hp(o + W_, 0)); [wn(M, a, a + 1.6, 4.36, 5.80, 3, 0, 'alu', .64, rose) for a in (3.0, 8.0, 11.5)]; L = M.edge(hp(o - w, D1), hp(o + W_, D1)); [wn(M, a, a + 1.8, 4.36, 5.80, 3, 0, 'alu', .64, rose) for a in (1.0, 4.6)]
        # 二樓與一樓：窗型冷氣遮板、小窗、室外機、百葉門
        L = M.edge(hp(o + W_ - i * .8, i), hp(o + i, i)); wac(M, L * .24, 1.55); wn(M, L * .55, L * .88, -2.6, -1.2, 3, 0, 'alu', .64, None, 'bars')
        L = M.edge(hp(o + i, i), hp(o + i, D0 + i * .6)); sac(M, L * .38, 1.62); k and wn(M, L * .55, L * .82, .55, 2.35, 2, 0, 'alu', .7); wn(M, L * .2, L * .7, -2.6, -1.2, 3, 0, 'alu', .64)
        L = M.edge(hp(o + i, D0 + i * .6), hp(o - w + i * .6, D0 + i * .6)); sac(M, .05, 1.72, 0, .9); M.box('louvre', .06, .62, -.05, 0, .2, 1.55, 'b'); wn(M, L * .55, L * .95, 1.0, 1.95, 2, 0, 'alu', .5)
        L = M.edge(hp(o - w + i * .6, D0 + i * .6), hp(o - w + i * .6, D1 - .2)); wac(M, 1.0, 1.55); [wn(M, a, a + 1.4, z, z + 1.3, 2, 0, 'alu', .64, None, 'bars' if z < 0 else None) for a in (3.2, 6.6) for z in (.7, -2.6)]
        L = M.edge(hp(o + W_ - i * .8, D1 - .2), hp(o + W_ - i * .8, i)); [wn(M, a, a + 1.3, z, z + 1.3, 2, 0, 'alu', .64, None, None) for a in (2.4, 6.5, 10.5) for z in (.7, -2.6)]; M.X = Matrix()
        # 屋頂
        P = [hp(o + W_, 0), hp(o, 0), hp(o, D0), hp(o - w, D0), hp(o - w, D1), hp(o + W_, D1)]; slab_roof(M, P, ZR, m, .22, .16, 'concrete'); I = off(P, -.10); rail(M, [(*p, ZR + .22) for p in I + I[:1]], .92, 'black' if k == 0 else 'gym_grey', .15)
        c = hp(o + 1.6, 10.6); C = [hp(o + 3.4, 9.2), hp(o - .4, 9.2), hp(o - .4, 12.8), hp(o + 3.4, 12.8)]; M.stack('white_wall', [(C, ZR), (C, ZR + 1.9)]); M.stack('concrete', [(off(C, .22), ZR + 1.9), (off(C, .22), ZR + 2.04)]); L = M.edge(C[0], C[1]); M.box('alu', .5, 1.4, -.04, 0, ZR + .05, ZR + 1.85, 'b'); wn(M, 2.0, 3.2, ZR + .8, ZR + 1.6, 2, 0, 'alu', 0); M.X = Matrix()
        if k == 0: [tank(M, *hp(s, t), ZR + 2.04, .54, 1.3) for s, t in ((.5, 10.0), (2.6, 11.6))]; e = hp(-1.2, 8.0); solar_heater(M, Matrix.Translation((e[0], e[1], 0)) @ Matrix.Rotation(-.53, 4, 'Z'), ZR + .05)
        else: tank(M, *hp(o + 1.4, 11.0), ZR + 2.04, .54, 1.3)
        if q < 2:                                                                  # 頂樓雜物：曬衣桿、花盆
            for s in (o + 1.0, o + 4.2): M.tube('steel', [(*hp(s, 3.0), ZR + .05), (*hp(s, 3.0), ZR + 1.9)], .02, 6)
            M.tube('steel', [(*hp(o + 1.0, 3.0), ZR + 1.8), (*hp(o + 4.2, 3.0), ZR + 1.8)], .014, 6); [Cp.lathe_up(M, ('orange', 'plastic_dk', 'pl_blue')[j % 3], [(.12, 0), (.17, .26), (.15, .26), (.13, .20), (0, .20)], 12, *hp(o + .5 + j * .55, 1.0), ZR + .05) for j in range(6)]
def pipe_(M, x, z0, z1, d=0, m='white_clean', r=.028):
    if Q() < 2: M.tube(m, [(x, d - .04, z1), (x + .02, d - .05, mix(z0, z1, .6)), (x + .10, d - .045, mix(z0, z1, .3)), (x + .08, d - .04, z0)], r, 7)

# ============ 紅磚大樓（「通道與建物1」後方） ============
RL, RR = V((-3, 285)), V((13.5, 275.5)); RV = V((.5095, .8605))
def red_house(M):
    """深紅面磚、大小不一的小窗、西端凸出屋頂的樓梯間與直條深色玻璃"""
    q = Q(); m = 'brick_gym'; zr, zt = 14.7, 17.0; D = 14.5; P = [tuple(RL), tuple(RR), tuple(RR + RV * D), tuple(RL + RV * D)]; M.stack(m, [(P, -5), (P, zr)]); slab_roof(M, P, zr, m, .9, .2); L = M.edge(P[0], P[1]); e = (RR - RL).normalized()
    M.box('concrete', 0, L - 4.4, -.03, 0, zr - .62, zr - .50, 'b'); M.box('concrete_dark', -.02, L + .02, -.05, .22, zr + .86, zr + .94, 'd')
    for f in range(6):                                                           # 由上往下數；窗的位置依照片，上面兩層以外被透天擋住，沿用
        z = zr - 2.5 - f * 3.15
        for x0, x1, h, n in (((10.6, 12.5, 1.05, 3), (6.9, 8.1, .95, 2), (4.1, 5.0, .85, 2), (2.0, 2.6, .55, 1)), ((10.2, 11.8, .8, 2), (6.0, 8.0, 1.0, 3), (2.6, 4.2, 1.0, 2), (.6, 1.4, .8, 1)))[f % 2]: wn(M, x0, x1, z + .35, z + .35 + h, n, 0, 'alu', 0, None, None if f % 3 else 'bars', None, 'concrete')
        if f % 2: wac(M, 8.7, z + .5, 0, 'concrete'); sac(M, 4.5, z + .05)
        else: M.box('gym_grey', 9.2, 9.5, -.02, 0, z + .8, z + 1.1, 'b')
    q < 2 and [M.tube('white_clean', [(x, -.07, -4), (x, -.07, zr - .7)], .05, 8) for x in (9.7, 1.7)]
    L = M.edge(P[1], P[2]); M.box('glass_teal', 1.4, 2.5, -.05, 0, -2, zr + .3, 'b')
    for k in range(18 if q < 2 else 0): M.box('steel_dark', 1.4, 2.5, -.085, -.05, -1.6 + k * .9, -1.55 + k * .9, 'b')
    for f in range(5): z = zr - 2.6 - f * 3.15; [wn(M, a, a + 1.8, z, z + 1.4, 3, 0, 'alu', .66, None, 'cage' if (f + int(a)) % 3 == 0 else None) for a in (4.0, 7.6, 11.0)]
    for a, b in ((P[2], P[3]), (P[3], P[0])):
        L = M.edge(a, b)
        for f in range(5): z = zr - 2.6 - f * 3.15; [wn(M, x, x + 1.8, z, z + 1.4, 3) for x in Cp_rng(1.2, L - 2.6, 3.4)]
    M.X = Matrix(); C = [tuple(RR - e * 4.3 - RV * .25), tuple(RR + e * .25 - RV * .25), tuple(RR + e * .25 + RV * 5.2), tuple(RR - e * 4.3 + RV * 5.2)]; M.stack(m, [(C, zr - 1.2), (C, zt)]); slab_roof(M, C, zt, m, .35, .2); L = M.edge(C[0], C[1]); M.box('concrete', 0, L, -.03, 0, zt - .05, zt + .05, 'b'); wn(M, .5, 1.6, zr + .75, zr + 1.55, 2, 0, 'alu', 0)
    L = M.edge(C[1], C[2]); n = (26, 14, 8)[q]; M.face('win_dark', [(2.7 + .55 * cos(2 * pi * i / n), -.02, zr + 1.3 + .55 * sin(2 * pi * i / n)) for i in range(n)]); M.tube('concrete', [(2.7 + .57 * cos(2 * pi * i / n), -.03, zr + 1.3 + .57 * sin(2 * pi * i / n)) for i in range(n + 1)], .05, 6, cap=False); M.X = Matrix()
    c = RR - e * 2.0 + RV * 2; M.tube('steel', [(*c, zt), (*c, zt + 2.6)], .03, 6); [M.tube('steel', [(*(c - e * .4), zt + h), (*(c + e * .4), zt + h)], .012, 5) for h in (1.7, 2.0, 2.3)]; [tank(M, *(RL + e * s + RV * t), zr + .05, .8, 1.8) for s, t in ((4, 8), (7, 8.6))]
def Cp_rng(a, b, d): n = max(1, int((b - a) / d) + 1); return [a + (b - a) * i / max(1, n - 1) for i in range(n)]

# ============ 白色公寓（「通道與建物2」） ============
FA = 2.86; ZA = 14.35                                                             # 樓高（由照片中各層凸窗的間距推算）與屋頂高
AP = [(14, 251), (23, 245.5), (32, 260.5), (23, 265.5)]
def ledge(M, m, x0, x1, z, h, o, d=0): M.box(m, x0, x1, d - o, d, z, z + h, 'b')
def plants(M, x0, x1, y, z, n, sc=1.):
    """陽台花台的植物：每株由多片折葉組成"""
    if Q() == 2: M.box('leaf_stem', x0, x1, y - .22, y + .16, z, z + .42 * sc); return
    for i in range(n if Q() == 0 else n // 3):
        c = V((R(x0, x1), y + R(-.18, .12), z)); a, l = R(0, 6.28), R(.28, .85) * sc; u = V((cos(a), sin(a) * .7 - .25, R(.1, 1.0))).normalized(); w = u.cross(V((0, 0, 1))).normalized() * l * .16; p1, p2 = c + u * l * .5 + V((0, 0, .04)), c + u * l + V((0, 0, -l * .30)); Cp.both(M, 'leaf_stem', [c, p1 - w, p2, p1 + w], d=.003)
def bay(M, x0, x1, z, o=.75, h=1.42, kind=0):
    """轉角凸窗：上下磁磚腰板、三面玻璃、深色鋁框、雨遮"""
    q = Q(); m = 'tile_apt'; M.box(m, x0, x1, -o, 0, z - .95, z, 'b'); M.box(m, x0, x1, -o, 0, z + h, z + h + .42, 'b'); M.box('concrete_dark', x0 - .06, x1 + .06, -o - .06, 0, z - .07, z + .008, 'b'); M.box('concrete_dark', x0 - .05, x1 + .05, -o - .05, 0, z + h - .008, z + h + .06, 'b'); M.box('win_dark', x0 + .02, x1 - .02, -o + .02, 0, z, z + h, 'btd')
    if q == 2: return
    X = M.X; f = 'bronze' if kind % 2 else 'alu'
    for i in range(5): x = mix(x0 + .015, x1 - .065, i / 4); M.box(f, x, x + .05, -o - .005, -o + .05, z, z + h, 'td')
    for zz in (z, z + h - .05): M.box(f, x0, x1, -o - .005, -o + .05, zz, zz + .05); M.box(f, x0 - .005, x0 + .05, -o, 0, zz, zz + .05, 'b'); M.box(f, x1 - .05, x1 + .005, -o, 0, zz, zz + .05, 'b')
    if q == 0:
        for i in range(4): a, b = mix(x0 + .1, x1 - .1, i / 4) + .03, mix(x0 + .1, x1 - .1, (i + 1) / 4) - .02; R(0, 1) < .8 and M.face('curtain', [(a, -o + .012, z + .06), (b, -o + .012, z + .06), (b, -o + .012, z + h - .05), (a, -o + .012, z + h - .05)])
    if kind == 2: cage(M, x0 - .15, x1 + .10, z - .25, z + h + .05, -o, .38, 'white_clean', 'awning_green'); cage(M, x0 - .4, x0 - .02, z - .2, z + h, 0, o, 'white_clean')
    if kind == 3: cage(M, x0 - .04, x1 + .04, z - .035, z + h, -o, .12, 'gym_grey')
    if kind in (1, 3): Cp.both(M, 'metal_cream', [(x0 - .1, -o - .4, z + h - .02), (x1 + .1, -o - .4, z + h - .02), (x1 + .1, -o, z + h + .14), (x0 - .1, -o, z + h + .14)], d=.012)
def apt_a(M):
    """六樓公寓：橫貼二丁掛、轉角凸窗、窗型冷氣、鐵窗；東側方盒陽台；頂樓加蓋鐵皮"""
    q = Q(); m = 'tile_apt'; P = AP; M.stack(m, [(P, -5), (P, ZA)]); L = M.edge(P[0], P[1])
    for f in range(6):                                                           # f=0 為頂樓
        z = ZA - 2.04 - f * FA; bay(M, .15, 4.1, z, .78, 1.42, (2, 0, 0, 1, 3, 1)[f]); wac(M, 4.85, z + .72, 0, 'concrete'); f and wn(M, 6.5, 7.35, z + .55, z + 1.18, 2, 0, 'steel_dark', 0, None, 'mesh' if f in (3, 4) else None, None, 'concrete')
        if f == 0: wn(M, 5.9, 7.4, z + .72, z + 1.48, 3, 0, 'steel_dark', 0, None, None, None, 'concrete', 'win_dark')
        wn(M, 8.25, 10.25, z + .05, z + 1.32, 4, 0, 'steel_dark', .68, None, ('cage', None, None, 'bars', 'mesh', 'cage')[f], (None, None, 'metal_cream', 'metal_cream', None, 'metal_cream')[f], 'concrete')
        if f == 0: cage(M, 8.1, 10.4, z - .15, z + 1.5, 0, .40, 'white_clean', 'awning_green')
        if f == 1: sac(M, 9.55, z - .62)
        if f == 3: M.box('ac_white', 8.35, 8.95, -.42, 0, z + .05, z + .42)
    for k in range(1, 6) if q < 2 else (): M.box('concrete_dark', 4.4, L, -.014, 0, ZA - k * FA - .10, ZA - k * FA - .06, 'b')
    q < 2 and (M.tube('white_clean', [(10.45, -.07, -4), (10.45, -.07, ZA - .5)], .05, 8), M.tube('white_clean', [(4.5, -.05, -4), (4.5, -.05, ZA - 1)], .035, 7), [M.tube('black', [(4.6, -.03, ZA - 1.9 - f * FA), (6.0, -.05, ZA - 2.25 - f * FA), (8.2, -.03, ZA - 1.7 - f * FA)], .008, 4) for f in range(4)])
    L = M.edge(P[3], P[0]); n = 6                                                   # 東面：方盒陽台，靠北角的一座在照片中央
    for f in range(6):
        z = ZA - 2.85 - f * FA
        for a, b in ((L - 5.6, L - 1.9), (1.2, 5.4)):
            M.box(m, a, b, -1.35, 0, z - .28, z + .95, 'bt'); M.box('concrete', a - .03, b + .03, -1.38, 0, z + .95, z + 1.01, 'b'); M.face('concrete_dark', [(a, 0, z - .28), (b, 0, z - .28), (b, -1.35, z - .28), (a, -1.35, z - .28)]); M.box('win_dark', a + .5, b - .3, -.03, 0, z, z + 2.1, 'b'); q < 2 and [M.box('alu', x, x + .05, -.07, -.03, z, z + 2.1, 'b') for x in Cp_rng(a + .5, b - .35, .9)]
            (f in (1, 2, 3, 4) or q == 2 and f == 0) and plants(M, a + .2, b - .2, -1.18, z + 1.0, 26 if f != 3 else 40, .8)
        wn(M, 7.0, 8.6, z + .9, z + 2.2, 3, 0, 'steel_dark', .66, None, 'bars'); sac(M, L - 1.5, z + .8)
    for a, b in ((P[2], P[3]),):                                                 # 西面緊貼隔壁，沒有窗
        L = M.edge(a, b)
        for f in range(6): z = ZA - 2.0 - f * FA; [wn(M, x, x + 1.9, z, z + 1.35, 4, 0, 'steel_dark', .66, None, 'bars' if (f + i) % 2 else None, None, 'concrete') for i, x in enumerate(Cp_rng(1.0, L - 3.0, 3.6))]
    M.X = Matrix(); slab_roof(M, P, ZA, m, 1.0, .18)
    I = off(P, -.35); e = [(*p, ZA + (3.0 if i in (2, 3) else 2.45)) for i, p in enumerate(off(P, .55))]; Cp.corr(M, 'roof_red', e, .42, .02); M.face('gym_grey', [(x, y, z - .03) for x, y, z in e[::-1]])           # 頂樓加蓋
    for a, b in zip(I, I[1:] + I[:1]):
        n = 5
        for i in range(n): t = i / n; p = V(a).lerp(V(b), t); M.box('steel', p.x - .04, p.x + .04, p.y - .04, p.y + .04, ZA, ZA + 2.5, 'd')
    J = [tuple(V(P[k]).lerp(V((sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)), t)) for k, t in ((0, .30), (1, .30), (2, .12), (3, .12))]; M.stack('white_wall', [(J, ZA), (J, ZA + 2.4)]); L = M.edge(J[0], J[1]); [wn(M, x, x + 1.4, ZA + .9, ZA + 2.0, 2) for x in (.6, 3.0)]; M.X = Matrix()
    L = M.edge(P[0], P[1]); sac(M, 9.4, ZA + 1.02, .5); rail(M, [(0, .1, ZA + 1.0), (L, .1, ZA + 1.0)], .5, 'gym_grey', 0); M.X = Matrix()
BP = [(15.5, 270), (23.5, 265.8), (31.5, 279.5), (24, 284)]
def apt_b(M):
    """後棟七樓：左側窗列、右側滿是植栽的內凹陽台，頂樓鐵皮棚"""
    q = Q(); m = 'tile_apt'; P = BP; zr = 13.9; FB = 2.98; M.stack(m, [(P, -5), (P, zr)]); L = M.edge(P[0], P[1])
    M.box(m, .10, 2.35, -.42, 0, -5, zr + .2, 'b'); M.box(m, 2.7, L + .6, -1.5, 0, zr - .35, zr + .75, 'b')
    for f in range(6):
        z = zr - 2.35 - f * FB; wn(M, .55, 1.95, z + .35, z + 1.55, 2, -.42, 'white', .62, None, None, None, 'concrete'); (f % 3 == 1) and sac(M, 1.7, z - .55, -.42, .7)
        M.box('win_dark', 2.8, L + .3, -.04, 0, z - .45, z + 1.75, 'b'); M.box(m, 2.6, L + .6, -1.45, -.05, z - .75, z - .45, ''); M.box(m, 2.6, L + .6, -1.45, -1.30, z - .45, z + (.25 if f % 2 else .55), 'd'); M.box('concrete', 2.55, L + .65, -1.50, -1.26, z + (.25 if f % 2 else .55), z + (.31 if f % 2 else .61))
        if q < 2: [M.box('alu', x, x + .05, -.08, -.04, z - .45, z + 1.75, 'b') for x in Cp_rng(2.9, L + .2, .95)]; rail(M, [(2.7, -1.38, z + .3), (L + .5, -1.38, z + .3)], .62, 'steel_dark', .16) if f % 2 else None
        plants(M, 2.8, L + .4, -1.40, z + (.35 if f % 2 else .60), 60, 1.15)
    for a, b in ((P[1], P[2]), (P[2], P[3]), (P[3], P[0])):
        L = M.edge(a, b)
        for f in range(6): z = zr - 2.3 - f * FB; [wn(M, x, x + 1.5, z, z + 1.3, 3, 0, 'white', .62, None, None, None, 'concrete') for x in Cp_rng(1.0, L - 2.4, 3.2)]
    M.X = Matrix(); slab_roof(M, P, zr, m, .8, .18); L = M.edge(P[0], P[1]); Cp.corr(M, 'metal_cream', [(-.4, -1.7, zr + 2.3), (L + .6, -1.7, zr + 2.3), (L + .6, 4.4, zr + 2.7), (-.4, 4.4, zr + 2.7)], .35, .02); M.face('gym_grey', [(L + .6, -1.7, zr + 2.27), (-.4, -1.7, zr + 2.27), (-.4, 4.4, zr + 2.67), (L + .6, 4.4, zr + 2.67)]); M.box('awning_green', -.4, L + .6, -1.74, -1.70, zr + 2.1, zr + 2.34)
    [M.box('steel', x - .04, x + .04, y - .04, y + .04, zr, zr + 2.3, 'd') for x in (.0, L / 2, L) for y in (-1.3, 4.0)]; plants(M, .2, L, -1.2, zr + .8, 70, 1.1); sac(M, 1.6, zr + .8, .3); M.X = Matrix()

# ============ 米黃色四、五樓住宅與白色鐵皮屋 ============
def beige(M):
    """「通道與建物2」右半：兩棟粗格框立面的米黃磁磚住宅、後方白色鐵皮與水泥加蓋"""
    q = Q(); m = 'tile_sand'; zr = 12.9; P = [(23.5, 245.2), (29, 242), (46.5, 271.5), (41, 275)]; M.stack(m, [(P, -5), (P, zr)]); slab_roof(M, P, zr, m, .55, .2); L = M.edge(P[0], P[1])
    def frame(x0, x1, z0, z1, o=.22): [M.box(m, a, b, -o, 0, c, e, 'b') for a, b, c, e in ((x0 - .35, x0, z0 - .2, z1 + .2), (x1, x1 + .35, z0 - .2, z1 + .2), (x0, x1, z0 - .2, z0), (x0, x1, z1, z1 + .2))]
    for f in range(6):
        z = zr - 3.0 - f * 2.95; frame(1.75, L - .4, z + .1, z + 2.6)
        if f == 0: wn(M, 3.2, 4.5, z + .35, z + 2.3, 2, 0, 'steel_dark', .22, None, None, None, None, 'win_dark'); wn(M, 1.85, 2.15, z + 1.0, z + 2.4, 1, 0, 'steel_dark', 0, None, None, None, None, 'win_dark')
        else: M.box('hole_dark', 1.85, 2.2, -.012, 0, z + .35, z + .75, 'b'); M.box('concrete', 1.80, 2.25, -.05, 0, z + .28, z + .35, 'b'); q == 0 and M.box('steel_dark', 1.86, 2.19, -.03, -.012, z + .53, z + .56, 'b')
        q == 0 and M.box('concrete_dark', .1, 1.35, -.012, 0, z - .06, z - .02, 'b')
    q < 2 and [M.tube('concrete_dark', [(.9 + i * .9, .1, zr + .55), (.9 + i * .9, .1, zr + .75)], .035, 7) for i in range(6)]
    for a, b in ((P[1], P[2]), (P[2], P[3])):
        L = M.edge(a, b)
        for f in range(5): z = zr - 2.3 - f * 2.95; [wn(M, x, x + 1.8, z, z + 1.4, 3, 0, 'steel_dark', .66, None, 'bars' if (i + f) % 3 == 0 else None, None, 'concrete') for i, x in enumerate(Cp_rng(1.2, L - 3, 4.2))]
    # 第二棟：左半陽台、右半格框
    M.X = Matrix(); zr = 12.4; P = [(31, 240.5), (39.5, 235.5), (53.5, 258.5), (45, 263.5)]; M.stack(m, [(P, -5), (P, zr)]); slab_roof(M, P, zr, m, .5, .2); L = M.edge(P[0], P[1])
    M.box(m, -.1, L + .1, -.62, 0, zr - .15, zr + .45, 'b')
    for x in (4.75, L - .35): M.box(m, x, x + .42, -.55, 0, -5, zr - .15, 'b')
    for f in range(6):
        z = zr - 3.05 - f * 2.95; M.box(m, 0, 4.75, -1.2, 0, z - .22, z, ''); M.box('win_dark', 1.0, 4.3, -.03, 0, z + .02, z + 2.3, 'b'); q < 2 and [M.box('alu', x, x + .05, -.07, -.03, z, z + 2.3, 'b') for x in (1.0, 1.8, 2.65, 3.45, 4.25)]
        rail(M, [(.05, -.03, z), (.05, -1.12, z), (4.7, -1.12, z)], .95, 'steel_dark', 0, bars=(.30, .48, .66, .84)); frame(5.5, L - .7, z + .15, z + 2.55, .20)
        if f == 0: wn(M, 6.3, 7.5, z + .6, z + 2.3, 2, 0, 'steel_dark', .3, None, None, None, None, 'win_dark')
        else: M.box('hole_dark', L - 1.5, L - 1.1, -.012, 0, z + .5, z + .9, 'b')
    for a, b in ((P[1], P[2]), (P[2], P[3]), (P[3], P[0])):
        L = M.edge(a, b)
        for f in range(5): z = zr - 2.3 - f * 2.95; [wn(M, x, x + 1.8, z, z + 1.4, 3, 0, 'steel_dark', .66) for x in Cp_rng(1.2, L - 3, 4.4)]
    M.X = Matrix(); C = [(36, 243), (40.2, 240.5), (43, 245.2), (38.8, 247.7)]; M.stack('white_wall', [(C, zr), (C, zr + 2.7)]); slab_roof(M, C, zr + 2.7, 'white_wall', .2, .12)
    # 白色鐵皮屋與後方加蓋
    P = [(40.5, 234.5), (53, 227), (61.5, 241), (49, 248.5)]; zr = 9.4; M.stack('white_wall', [(P, -5), (P, zr)]); L = M.edge(P[0], P[1]); n = (round(L / .30), round(L / .9), 1)[q]
    for i in range(n if q < 2 else 0): x = L * i / n; M.box('white_clean', x, x + .10, -.03, 0, -4, zr, 'b')
    M.box('gym_grey', -.1, L + .1, -.35, 0, zr - .12, zr + .05, 'b')
    for x, w in ((4.4, .8), (8.6, .8), (11.4, .8)): wn(M, x, x + w, zr - 2.0, zr - .8, 1, -.03, 'steel_dark', 0, None, None, None, None, 'win_dark')
    M.box('glass_teal', 5.6, 12.6, -1.1, -.03, -2.5, zr - 3.1, 'b')
    for f in range(3): z = zr - 3.6 - f * 2.7; [M.box('metal_cream', x, x + 2.0, -2.0, -1.1, z, z + .08, 'b') for x in (5.7, 9.4)]; wn(M, 1.4, 2.2, z - .9, z + .5, 1, -.03, 'steel_dark', 0); q < 2 and [M.box('alu', x, x + .04, -1.14, -1.10, z - 2.4, z + .4, 'b') for x in Cp_rng(5.6, 12.5, 1.15)]
    M.X = Matrix(); C = [(44.0, 235.0), (53.6, 229.2), (59.6, 239.0), (50, 244.8)]; M.stack('concrete', [(C, zr), (C, zr + 2.4)]); slab_roof(M, C, zr + 2.4, 'white_wall', .5, .15); L = M.edge(C[0], C[1]); [wn(M, x, x + 1.5, zr + .8, zr + 1.9, 2) for x in (1.2, 5.0, 8.4)]; M.X = Matrix(); tank(M, 50.5, 236.5, zr + 2.4, .7, 1.6)

# ============ 其餘街屋與遠處大樓 ============
# 街區其他房屋的大致量體：(中心 x, y, 寬, 深, 轉角, 樓層數, 牆面)。位置與大小取整，不是實測輪廓
BLOCKS = [(-8, 299, 14, 11, 60, 5, 'white_wall'), (17, 305, 16, 21, 60, 8, 'tile_sand'), (-33, 305, 17, 14, 45, 3, 'white_wall'), (-44, 316, 14, 18, 45, 4, 'beige'),
    (39, 282, 11, 9, 60, 7, 'white_wall'), (57, 280, 7, 9, 45, 5, 'white_wall'), (72, 280, 7, 18, 70, 5, 'tile_sand'),
    (53, 299, 22, 17, 50, 5, 'white_wall'), (101, 285, 29, 27, 20, 7, 'white_wall'), (71, 232, 25, 11, 35, 5, 'beige'), (78, 250, 19, 12, 25, 10, 'white_wall'),
    (100, 219, 16, 18, 10, 3, 'white_wall'), (105, 246, 32, 20, 80, 5, 'tile_sand')]
def blocks(M, sel):
    """護欄外住宅區的其他房屋：只看得到遠觀，量體簡化成矩形，立面是通用的窗列"""
    for x, y, w, d, a, nf, m in [b for b in BLOCKS if sel(b[0])]:
        fh = 3.15; zr = GROUND + nf * fh; a = radians(a); P = ccw([(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in rect(-w / 2, w / 2, -d / 2, d / 2)]); M.stack(m, [(P, -6), (P, zr)]); slab_roof(M, P, zr, m, .9, .25); c = V([sum(p[k] for p in P) / len(P) for k in (0, 1)])
        for e in range(len(P)):
            L = M.edge(P[e], P[(e + 1) % len(P)]); n = max(1, int(L // 3.6))
            for f in range(int((zr - GROUND) // fh)):
                z = zr - fh + .55 - f * fh; Q() == 0 and M.box('concrete', 0, L, -.05, 0, z - .62, z - .50, 'b')
                for i in range(n): x = (i + .5) * L / n; w = 1.0 if (i + e) % 3 else .55; (wn if Q() == 0 else pane)(M, x - w, x + w, z, z + 1.45, 3 if w > .8 else 2, 0, 'alu', 0 if Q() else .66, None, None, None, None if Q() else 'concrete', cur=.3); Q() < 2 and (i * 3 + f * 5 + e) % 6 == 0 and M.box('ac_white', x + w + .1, x + w + .75, -.40, 0, z - .1, z + .4, 'b')
        M.X = Matrix(); C = [tuple(c + (V(p) - c) * .36) for p in P]; M.stack('white_wall', [(C, zr), (C, zr + 2.8)]); M.stack('concrete', [(off(C, .15), zr + 2.8), (off(C, .15), zr + 3.0)]); Q() < 2 and tank(M, c.x, c.y, zr + 3.0, .7, 1.5)
TOWERS = [(-94.5, 329, 13, 14, 35.6, .5), (-94, 311, 17, 17, 37.6, .5), (-107, 336, 15, 15, 35.6, .5), (-79, 354.5, 14, 13, 36.2, .5), (-63.5, 353, 18, 17, 37.6, .5), (-75, 372, 24, 18, 38, .5), (-52, 384, 20, 16, 35, .3)]
def towers(M):
    """東南方的白色住宅大樓群（「通道與建物1」中央、「田徑場全景」左側）：凹凸的窗列與陽台、頂上斜切的尖帽"""
    q = Q(); fh = 3.05
    for k, (x, y, w, d, zr, a) in enumerate(TOWERS):
        c = V((x, y)); u, v = V((cos(-a), sin(-a))), V((sin(a), cos(a))); pt = lambda s, t: tuple(c + u * s + v * t); P = ccw([pt(-w / 2, -d / 2), pt(w / 2, -d / 2), pt(w / 2, d / 2), pt(-w / 2, d / 2)]); m = 'csu_light' if k < 5 else 'ward_grey'; I = off(P, -1.0); M.stack(m, [(I, -8), (I, zr)])
        for e in range(4):
            L = M.edge(P[e], P[(e + 1) % 4]); nf = int((zr + 4) // fh)
            for p, r_ in ((0, .30), (.40, .60), (.70, 1.0)):
                p, r_ = p * L, r_ * L; M.box(m, p, r_, 0, 1.0, -8, zr + (.9 if p else .4), 'b'); n = max(1, round((r_ - p) / 2.2))
                for f in range(nf):
                    z = zr - 2.1 - f * fh; [(wn if q == 0 else pane)(M, xx - .72, xx + .72, z, z + 1.35, 2, 0, 'alu', 0, cur=.3) for xx in (p + (i + .5) * (r_ - p) / n for i in range(n))]; q == 0 and M.box('white_clean', p, r_, -.04, 0, z - .52, z - .42, 'b')
            for p, r_ in ((.30, .40), (.60, .70)):                                  # 內凹的工作陽台
                p, r_ = p * L, r_ * L
                for f in range(nf): z = zr - 3.05 - f * fh; M.face('win_dark', [(p, .98, z + .2), (r_, .98, z + .2), (r_, .98, z + 2.6), (p, .98, z + 2.6)]); M.box(m, p, r_, .15, .98, z - .12, z + .95 if f % 2 == 0 else z + .1, 'b')
        M.X = Matrix(); C = [tuple(c + (V(p) - c) * .55) for p in P]; h = 3.2 + k % 3; M.stack(m, [(C, zr), (C, zr + h)]); a_, b_ = [(V(C[i]) + V(C[(i + 1) % 4])) / 2 for i in (1, 3)]; O = [(*p, zr + h) for p in off(C, .3)]; r0, r1 = (*(a_), zr + h + 3.4), (*(b_), zr + h + 3.4)          # 山形尖帽
        for f in ([O[0], O[1], r0, r1], [O[2], O[3], r1, r0]): M.face('ward_grey' if k < 5 else 'gym_grey', f)
        for f in ([O[1], O[2], r0], [O[3], O[0], r1]): M.face(m, f)
        for p in P: s = V(p).lerp(c, .16); B = rect(s.x - 1.3, s.x + 1.3, s.y - 1.3, s.y + 1.3); M.stack(m, [(B, zr), (B, zr + 2.4)]); [M.face('ward_grey', [(*B[i], zr + 2.4), (*B[(i + 1) % 4], zr + 2.4), (s.x, s.y, zr + 4.6)]) for i in range(4)]

# ============ 輸出、擺放、碰撞 ============
def build():
    lods('Back_Walls', walls, 'Surroundings', 0); lods('Back_Fence', fence, 'Surroundings', 0); lods('Back_Gate', gate, 'Surroundings', .002); lods('Back_Props', props, 'Props', 0); proto('LanePole', lane_pole, .002); proto('CurveLamp', curve_lamp, .002)
    lods('Back_Houses', houses, 'Buildings', 0); lods('Back_Red', red_house, 'Buildings', 0); lods('Back_AptA', apt_a, 'Buildings', 0); lods('Back_AptB', apt_b, 'Buildings', 0); lods('Back_Beige', beige, 'Buildings', 0); lods('Back_BlocksS', lambda M: blocks(M, lambda x: x < 30), 'Buildings', 0); lods('Back_BlocksW', lambda M: blocks(M, lambda x: x >= 30), 'Buildings', 0); lods('Back_Towers', towers, 'Surroundings', 0)
def runs(P, w, d=.7):
    for a, b in zip(P, P[1:]): x0, x1, y0, y1 = min(a[0], b[0]) - w, max(a[0], b[0]) + w, min(a[1], b[1]) - w, max(a[1], b[1]) + w; St.solid(x0, x1, y0, y1)
def solids(floors):
    """柵欄、矮牆的碰撞盒，以及牆頂草帶的地坪（地形在牆後有落差）"""
    P = walk(BACK_W, .0, S1 + 1.5, .7); runs([tuple(p - n * .22) for _, p, n in P], .16); K = walk(BACK_K, 5.4, 78, .7); runs([tuple(p + n * .1) for _, p, n in K], .10); runs([tuple(V(a).lerp(V(b), i / 5)) for a, b in zip(BACK_T, BACK_T[1:]) for i in range(5)] + [BACK_T[-1]], .14)
    floors.append([8.6, 9.76, 217.4, 219.7, PLAZA + .02, PLAZA + .02, 0])
    for (s, p, n), (t, r_, o) in zip(P, P[1:]):
        w = strip_w(p.x); A = [p - n * .45, p - n * w, r_ - o * .45, r_ - o * w]; cx, cy = sum(v.x for v in A) / 4, sum(v.y for v in A) / 4; L = 6
        for i in range(L): c = p.lerp(r_, .5) - n * mix(.60, w, i / (L - 1)); floors.append([round(v, 3) for v in (c.x - .5, c.x + .5, c.y - .5, c.y + .5, PLAZA + .02, PLAZA + .02, 0)])
def on_lane(x, y, e=0): d, s = side(BACK_W, x, y); return S0 < s < 92 and -d > -e and side(BACK_K, x, y)[0] > -e and y > 224.6
def clear(n, x, y):
    """巷道、房屋與牆頂不長樹"""
    if not (-72 < x < 60 and y > 214): return False
    if n.startswith(('Rain', 'Terminalia', 'Mango', 'Banyan', 'Palm')): return on_lane(x, y, .7)
    return n.startswith(('Grass', 'Shrub')) and on_lane(x, y, -.55) and not on_grass(x, y)
def on_grass(x, y): return -1.5 < x < 8.2 and 233.6 < y < 244.4 and side(BACK_K, x, y)[0] < 1.9
def place(tree):
    rnd = random.Random(164); U = rnd.uniform; random.seed(164); nz = lambda s, d: (lambda p, n: p + n * d)(*at_(BACK_W, s))
    put('LanePole', 4.95, 240.05, 0, pi * .15); St.solid(4.83, 5.07, 239.93, 240.17); put('LanePole', -14.4, 249.6, 0, pi * .12); St.solid(-14.55, -14.25, 249.45, 249.75); put('CurveLamp', 14.6, 222.4, 0, pi * .62); St.solid(14.5, 14.7, 222.3, 222.5)
    # 牆頂草帶與牆腳、矮牆腳的草；柵欄內兩叢灌木
    for _ in range(1500): s = U(6.2, 52); p = nz(s, -U(.14, 2.8)); put(rnd.choice(('Grass_0', 'Grass_0', 'Grass_1')), p.x, p.y, 0, U(0, 6), (*(U(.34, .60),) * 2, U(.16, .34)), wtop(s) - .02)
    for _ in range(150): s = U(6.2, 50); p = nz(s, U(.06, .30) * (1.8 if s < 16 else 1)); INST['Grass_0'].append([round(v, 5) for v in (p.x, p.y, Tn.H(p.x, p.y) + .02, U(0, 6), *(U(.28, .45),) * 2, U(.22, .42))])
    for _ in range(420): s = U(16.5, 34); p, n = at_(BACK_K, s); p = p - n * abs(rnd.gauss(0, .75)); on_grass(p.x, p.y) and side(BACK_K, p.x, p.y)[0] > .1 and put('Grass_0', p.x, p.y, .02, U(0, 6), (*(U(.3, .5),) * 2, U(.16, .36)))
    for s, k in ((9.6, .52), (11.6, .58)): p = nz(s, -1.15); [put(f'Shrub_{i % 3}', p.x + U(-.25, .25), p.y + U(-.25, .25), i * .30, U(0, 6), k, PLAZA + .05) for i in range(4)]
    for i in range(46): x = U(10.0, 14.6); y = mix(224.85, 225.05, (x - 9.95) / 3.15) + (max(0, x - 13.1) * .74) + U(.05, .22); INST['Grass_0'].append([round(v, 5) for v in (x, y, Tn.H(x, y) + .02, U(0, 6), *(U(.18, .32),) * 2, U(.12, .30))])      # 橫牆腳的雜草
    # 護欄外的草坡：濃密的闊葉灌木、檳榔類棕櫚
    for i in range(1050):
        s = U(6.5, 25.5); d = U(.75 if s < 21 else 1.6, 9.5); p, n = at_(BACK_K, s); p = p + n * d; k = U(.75, 1.25) * (1 if d > 1.8 else .75) * (1 if s < 21.5 else .78); in_house(p.x, p.y, .5) or put(f'Shrub_{i % 3}', p.x, p.y, -.08, U(0, 6), (k, k, k * U(.75, 1.15)))
    for i in range(90): s, d = U(25.5, 46), U(3.2, 9); p, n = at_(BACK_K, s); p = p + n * d; k = U(.7, 1.1); in_house(p.x, p.y, .4) or put(f'Shrub_{i % 3}', p.x, p.y, -.08, U(0, 6), (k, k, k))
    for x, y, n, s in ((14.5, 244.0, 'Mango_0', .42), (10.0, 249.0, 'Mango_1', .40), (17.5, 238.6, 'Mango_1', .50), (24.0, 233.0, 'Mango_0', .72), (31.5, 229.5, 'Rain_0', .72), (27.0, 236.0, 'Mango_1', .55), (-22, 257, 'Mango_0', 1.2)): put(n, x, y, 0, U(0, 6), s)
    for x, y, n, s, h in ((-13.8, 253.2, 0, .76, 1.45), (-17.6, 254.6, 1, .80, 1.25), (-11.6, 257.6, 2, .74, 1.30)): put(f'Terminalia_{n}', x, y, 0, U(0, 6), (s, s, s * h))      # 轉彎處高瘦、枝葉分層的大樹
    for x, y, s in ((13.0, 254.6, .80), (10.6, 255.0, .98)): put('RoyalPalm', x, y, 0, U(0, 6), s)
    # 小門後方、巷道兩側的大樹
    for x, y, n, s in ((18.0, 221.8, 'Rain_1', .50), (21.6, 218.8, 'Rain_0', .46), (24.6, 223.0, 'Rain_1', .60), (-24.6, 254.8, 'Rain_0', .95), (-15.8, 259.0, 'Rain_1', .85), (-32, 254.6, 'Rain_1', 1.0), (-40.5, 252.6, 'Rain_0', .95), (-49.5, 248.0, 'Rain_1', 1.0), (-58, 239.8, 'Rain_0', 1.0), (-64.4, 228.4, 'Rain_1', 1.0), (-11.4, 239.2, 'Rain_1', .84), (-17.8, 241.2, 'Rain_0', 1.02), (-26.0, 241.4, 'Rain_1', 1.0), (-35.0, 240.4, 'Rain_0', .80), (-44.0, 236.0, 'Rain_1', .76), (-30, 262, 'Rain_0', .9), (-44, 262, 'Rain_1', .9), (-58, 256, 'Rain_0', .95), (-70, 246, 'Rain_1', .95)): tree(n, x, y, s); y < 243 and x < 0 and St.solid(x - .35, x + .35, y - .35, y + .35)
    for _ in range(45): s = U(8, 88); p = nz(s, U(.2, 4.6)); put(f'Litter_{rnd.randrange(3)}', p.x, p.y, .028, U(0, 6), U(.6, 1.1))
HOUSE = None
def in_house(x, y, e):
    global HOUSE
    if HOUSE is None: HOUSE = [ccw([hp(o + 5.45, 0), hp(o - 2.4, 0), hp(o - 2.4, 15.4), hp(o + 5.45, 15.4)]) for o in (0, 7.8, 15.6)] + [ccw(P) for P in (AP, BP)]
    return any(all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > -e * math.dist(a, b) for a, b in zip(P, P[1:] + P[:1])) for P in HOUSE)

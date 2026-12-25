"""地形高度場：把實測高程 (terrain_data.json) 對應到拉直後的模型座標，再依照片補上 20 m 網格看不出的擋土牆、矮牆、大排溝壁。
H(x, y)：相對「平面設計圖」的抬升量，校門口路心為 0（實際海拔約 18.5 m）。整張圖是固定網格上的三角面，地面各圖層沿同一組格線切開，
所以標線與路面永遠平行，不會打架；網頁端 web/src/terrain.js 用同一張網格與同一種內插。"""
import json, math, os
from bisect import bisect_right
import numpy as np
D = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/terrain_data.json', encoding='utf8')); _Z = np.array(D['z'])
def sstep(a, b, x): t = min(1., max(0., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def lin(P, x):
    """折線內插 P=[(x, z)…]，兩端取端點值"""
    if x <= P[0][0]: return P[0][1]
    for (a, p), (b, q) in zip(P, P[1:]):
        if x <= b: return mix(p, q, (x - a) / (b - a))
    return P[-1][1]
def smooth(P, x):
    """同 lin，但節點間為平滑曲線"""
    if x <= P[0][0]: return P[0][1]
    for (a, p), (b, q) in zip(P, P[1:]):
        if x <= b: return mix(p, q, sstep(a, b, x))
    return P[-1][1]

# ============ 實測資料：模型座標 -> 真實位置 ============
def dtm(x, y):
    u, v = (x - D['x0']) / D['step'], (y - D['y0']) / D['step']; u, v = min(D['nx'] - 1.001, max(0, u)), min(D['ny'] - 1.001, max(0, v)); i, j = int(u), int(v); f, g = u - i, v - j
    return float((_Z[j, i] * (1 - f) + _Z[j, i + 1] * f) * (1 - g) + (_Z[j + 1, i] * (1 - f) + _Z[j + 1, i + 1] * f) * g)
class Way:
    """道路中心線，以里程取點"""
    def __init__(s, k): s.P = D['roads'][k]; s.S = [0]; [s.S.append(s.S[-1] + math.dist(a, b)) for a, b in zip(s.P, s.P[1:])]
    def at(s, d):
        i = min(len(s.P) - 2, max(0, bisect_right(s.S, d) - 1)); k = (d - s.S[i]) / (s.S[i + 1] - s.S[i]); (a, b), (c, e) = s.P[i], s.P[i + 1]; return a + (c - a) * k, b + (e - b) * k
WAY = {k: Way(k) for k in D['roads']}; AXIS, NORTH = -18.6, -177.                       # 模型中公園路、大埤路的中心線 y
def _dapi(x): return (WAY['dapi_w'] if x > 0 else WAY['dapi_e']).at(abs(x))
_a, _b = D['roads']['park_e'][0], D['roads']['park_e'][4]; _l = math.dist(_a, _b); EAST = ((_b[0] - _a[0]) / _l, (_b[1] - _a[1]) / _l)         # 公園路東段 0～284 m 是直線，取它的方向
def straight(x, y): d, n = -x, y - AXIS; return _a[0] + EAST[0] * d + EAST[1] * n, _a[1] + EAST[1] * d - EAST[0] * n
def real(x, y):
    """模型把兩條路拉直、南北距離由 197 m 壓成 158 m；這裡還原。東段遠處（路開始轉彎以後）改為整體旋轉，大樓與彎道的位置不變形"""
    if x < -285: return straight(x, y)
    if x < -240: k = sstep(240, 285, -x); p, q = _near(x, y), straight(x, y); return mix(p[0], q[0], k), mix(p[1], q[1], k)
    return _near(x, y)
def _near(x, y):
    px, py = (WAY['park_w'] if x > 0 else WAY['park_e']).at(abs(x))
    if y >= AXIS: return px, py + y - AXIS
    qy = _dapi(x)[1]; return px, mix(py, qy, (AXIS - y) / (AXIS - NORTH)) + min(0, y - NORTH)
def profile(f, a, b, sigma=12, skip=()):
    """沿路每 4 m 取樣並平滑；skip 區間（橋下的大排）改由兩端內插"""
    n = round((b - a) / 4); X = [a + (b - a) * i / n for i in range(n + 1)]; Z = np.array([dtm(*f(x)) for x in X]); k = np.array([not any(p < x < q for p, q in skip) for x in X]); Z = np.interp(X, np.array(X)[k], Z[k])
    W = np.exp(-.5 * (np.subtract.outer(X, X) / sigma) ** 2); Z = (W @ Z) / W.sum(1); return list(zip(X, Z.tolist()))
_P = profile(lambda x: real(x, AXIS), -300, 300, skip=[(162, 202)]); BASE = lin(_P, 0)
_N = profile(lambda y: WAY['north'].at((AXIS - y) / (AXIS - NORTH) * 197.1), -205, -18); _DA = profile(_dapi, -300, 300); _ZH = profile(lambda y: WAY['zheng'].at((AXIS - y) / (AXIS - NORTH) * 319) if y < AXIS else WAY['binshan'].at(y - AXIS), -200, 120)
zP = lambda x: lin(_P, x) - BASE                                                    # 公園路
zD = lambda x: lin(_DA, x) - BASE                                                   # 大埤路
zZ = lambda y: lin(_ZH, y) - BASE                                                   # 正修路、濱山街
def zN(y): return mix(lin(_N, y) - BASE, zP(0), sstep(-54, -28, y))                 # 長庚兩棟之間的路：路口處與公園路齊平
GATE = .80                                                                          # 校門地坪（DTM 在校門一帶為 +0.3～+1.5，照片中校門前鋪面朝馬路下斜）
DRIVE = [(3, GATE), (10, 1.45), (20, 2.30), (30, 3.20), (40, 4.20), (48, 4.85), (56, 5.10)]; PLAZA = 5.10        # 校內車道：DTM +1.5 (y=6)、+2.8 (26)、+5.1 (46)；坡頂見「正門-入口」
LANE = [(5, -.18), (12.5, -.50), (25, -.95), (40, -1.20), (60, -1.30), (80, -1.20)]                              # 停車場岔路，比公園路低約 1 m（見「停車場岔路-向東」）
WALL_Y, BANK_Y = (-3.25, -3.0), (-31.3, -31.1); BED = -4.0; CANAL = (168, 182)     # 擋土牆、岔路矮牆的厚度範圍：高差藏在牆體裡
GULLY = [(184, -3), (188, 1), (202, 13), (196, 36), (177, 52), (142, 90), (131, 139), (126, 200)]                # 大排南段（由 OSM「二山圳」換算）
GATE_E = -78.3; WALL_E, LANE_W = (-10.2, -10.0), (-74.7, -74.4)                    # 後門以東沒有人行道，木柵矮牆緊貼路邊；後門坡道與校園之間的磚牆（見「往東-中段-學校後門」）
RAMP = [(-10, 1.0), (-4, 1.25), (10, 3.0), (25, 4.9), (42, 6.3), (60, 7.0), (100, 7.3)]                          # 後門坡道：DTM +2.1 (y=-10)、+6.9 (25)、+7.4 (50)；坡頂比鏡頭高約 3 m
def zW(x): return lin([(-262, .75), (GATE_E, 1.5), (-57.4, 1.5), (-56.6, 1.0), (-47, 1.0), (-29, .8), (0, .8)], x) if x < 0 else lin([(-29, .8), (23.6, 0), (28, .85), (44, .85), (52, 2.0), (136, 2.0), (164, 0)], x)       # 牆後地面比公園路高多少

# ============ 設計高度 ============
def _box(x, y, x0, x1, y0, y1, m): return 1 - sstep(0, m, math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)))
def _seg(x, y, P):
    b = 1e9
    for (a, c), (d, e) in zip(P, P[1:]): t = min(1, max(0, ((x - a) * (d - a) + (y - c) * (e - c)) / ((d - a) ** 2 + (e - c) ** 2))); b = min(b, math.hypot(x - a - (d - a) * t, y - c - (e - c) * t))
    return b
def survey(x, y): return dtm(*real(x, y)) - BASE
def _south(x, y):
    """校園側（牆後）"""
    h = survey(x, y)
    for r, z in PADS_S: h = mix(h, z, _box(x, y, *r))
    h = mix(h, PLAZA, _box(x, y, -62, 10, 68, 241, 9)); h = mix(h, smooth(DRIVE, y), _box(x, y, *((-5.5, 5.5) if y < 24 else (mix(-5.5, -9.5, sstep(24, 30, y)), mix(5.5, 15.5, sstep(24, 30, y)))), -9, 68, 8))
    if x < 166 and not -17 < x < 14: b = zP(x) + (zW(x) if x > 28 or x < 0 else .85); d = y - WALL_Y[1]; h = min(h, b + .5 * max(0, d)); h = max(h, mix(b, h, sstep(3, 14, d)))
    if x < LANE_W[1]: h = mix(_hill(x, y), h, max(0, (x - LANE_W[0]) / (LANE_W[1] - LANE_W[0])))
    return mix(h, GATE, _box(x, y, -19, 14.3, -4, 4.2, 4))
def _hill(x, y):
    """後門坡道與以東的草坡：從路邊矮牆後開始升高，接到實測的山坡"""
    h, d = survey(x, y), y - WALL_E[1]; b = zP(x) + .75; h = min(h, b + .42 * max(0, d)); h = max(h, mix(b, h, sstep(3, 14, d)))
    return mix(h, smooth(RAMP, y), _box(x, y, -86, -74, -12, 300, 6))
def _front(x, y):
    """公園路與校門前鋪面"""
    a = sstep(-24, -18.5, x) * (1 - sstep(14, 23, x)); return mix(zP(x), GATE, a * min(1, max(0, (y + 10.4) / 9.4)))
def _north(x, y):
    h = survey(x, y)
    for r, z in PADS_N: h = mix(h, z, _box(x, y, *r))
    h = mix(h, -.6, _box(x, y, 156, 194, -160, -30, 10)); h = mix(h, zN(y), 1 - sstep(9.7, 20, abs(x + .2))); h = mix(h, zZ(y), _box(x, y, 243, 261, -400, 400, 10)); h = mix(h, zD(x), _box(x, y, -400, 400, -189.6, -164.4, 14))
    wide = 1 - sstep(9, 12.5, x); edge = 1 - min(1, max(0, (y - mix(BANK_Y[0], -36, wide)) / (mix(BANK_Y[1], -28, wide) - mix(BANK_Y[0], -36, wide))))
    p = zP(x); near = mix(p, h, sstep(0, 1, (-y - 27.2) / (3.8 if -9.4 < x < 9 else 14)))
    if x < 5.1 or x > 95: return near
    k = sstep(5, 9, x) * (1 - sstep(79, 94, x)); low = mix(lin(LANE, x), h, sstep(40.8, 47, -y)); high = mix(p, near, sstep(62, 95, x)); return mix(near, mix(high, low, edge), k)
def design(x, y):
    if CANAL[0] <= x <= CANAL[1] and -162 <= y <= -28.2: return BED
    if y <= -27: return _north(x, y)
    if x <= -300: return survey(x, y)
    if x < GATE_E: f = zP(x); h = f if y <= WALL_E[0] else mix(f, _hill(x, y), min(1, (y - WALL_E[0]) / (WALL_E[1] - WALL_E[0]))); return mix(h, survey(x, y), sstep(262, 290, -x))
    f, s = _front(x, y), None
    if y > -4: s = _south(x, y)
    if y <= WALL_Y[0]: return mix(f, zZ(y), _box(x, y, 245, 259, -400, 400, 3))
    if x <= -28 or 23.6 <= x < 164: t = min(1, (y - WALL_Y[0]) / (WALL_Y[1] - WALL_Y[0]))
    elif x < -19: t = mix(sstep(-3, 3, y), sstep(-1.6, 0, y), sstep(-22, -19, x))
    elif x < 14.3: t = sstep(-1.6, 0, y)
    elif x < 23.6: t = sstep(-3, 3, y)
    else: t = min(1, (y - WALL_Y[0]) / (WALL_Y[1] - WALL_Y[0])) if 176 <= x <= 192 else sstep(-3.2, 7, y)
    h = mix(f, s, t)
    if x > 110 and y > -3.1: h = min(h, BED + .5 + .62 * max(0, _seg(x, y, GULLY) - 3.2)) if y > -2.9 or 176 <= x <= 192 else h
    return mix(h, zZ(y), _box(x, y, 243, 261, -400, 400, 12))
PADS_N = PADS_S = ()
def level(x0, x1, y0, y1, q=.5):
    """基地範圍內實測高程的分位數"""
    return float(np.quantile([survey(mix(x0, x1, i / 6), mix(y0, y1, j / 6)) for i in range(7) for j in range(7)], q))
_r = lambda n, *r, m=5: ((*r, m), level(*r))
SITE = {'main': (-47, -14.5, 10, 22), 'gym': (-68, -12.5, 27, 58), 'west': (19, 112, 29, 41), 'back_w': (18, 110, 60, 72), 'back_s': (22, 45, 76, 118), 'garage': (21, 66, -108, -46.5), 'white': (-104, -20, -150, -84), 'ward': (56, 140, -146, -60)}
LEVEL = {k: level(*r) for k, r in SITE.items()}
PADS_S = [((r[0] - 1, r[1] + 1, r[2] - 1, r[3] + 1, 6), LEVEL[k]) for k, r in SITE.items() if r[2] > 0]; PADS_N = [((*SITE[k], 7), LEVEL[k]) for k in ('garage', 'white')]

# ============ 三角網 ============
def _axis(*S):
    """[(起, 迄, 間距)…] 加上必要的精確分界線；分界線旁太近的格線略去"""
    *S, must = S; L = [a + (b - a) * i / max(1, round((b - a) / d)) for a, b, d in S for i in range(max(1, round((b - a) / d)))] + [S[-1][1]]; return sorted([v for v in L if all(abs(v - m) > .45 for m in must)] + list(must))
XS = _axis((-620, -300, 40), (-300, -132, 8), (-132, -24, 4), (-24, 24, 2), (24, 132, 4), (132, 264, 4), (264, 300, 9), [-620, -300, -286, -78.4, -78.2, *LANE_W, -57.4, -56.6, -28.2, -28, 12.4, 12.6, 23.4, 23.6, 167.6, 168, 182, 182.4, 300])
YS = _axis((-400, -190, 15), (-190, -50, 5), (-50, 0, 1.6), (0, 64, 2), (64, 130, 5.5), (130, 226, 6), (226, 400, 14.5), [-400, -185, -169, -162.4, -162, -40.6, -37.2, *BANK_Y, -31.6, -29.6, -28.2, -27.8, -27, -10.4, *WALL_E, -3.6, *WALL_Y, 6, 400])
ZS = np.round([[design(x, y) for x in XS] for y in YS], 3)
def H(x, y):
    x, y = min(XS[-1], max(XS[0], x)), min(YS[-1], max(YS[0], y)); i, j = min(len(XS) - 2, bisect_right(XS, x) - 1), min(len(YS) - 2, bisect_right(YS, y) - 1); u, v = (x - XS[i]) / (XS[i + 1] - XS[i]), (y - YS[j]) / (YS[j + 1] - YS[j]); a, b, c, d = ZS[j, i], ZS[j, i + 1], ZS[j + 1, i], ZS[j + 1, i + 1]
    return float(a + u * (b - a) + v * (d - b) if v <= u else a + v * (c - a) + u * (d - c))
def grad(x, y, e=.6): return (H(x + e, y) - H(x - e, y)) / (2 * e), (H(x, y + e) - H(x, y - e)) / (2 * e)
def _split(P, f):
    """以 f(p)=0 把凸多邊形切成兩塊；P 的每點為 (x, y, z, u, v)"""
    d = [f(p) for p in P]; A, B = [], []
    for k, p in enumerate(P):
        q, a, b = P[k - 1], d[k - 1], d[k]
        if (a > 1e-7 and b < -1e-7) or (a < -1e-7 and b > 1e-7): t = a / (a - b); c = tuple(m + (n - m) * t for m, n in zip(q, p)); A.append(c); B.append(c)
        if b > -1e-7: A.append(p)
        if b < 1e-7: B.append(p)
    return A if len(A) > 2 and max(d) > 1e-7 else None, B if len(B) > 2 and min(d) < -1e-7 else None
def cut(P, mode='xy'):
    """沿格線（xy 時再加每格對角線）切開多邊形"""
    out = [P]
    for ax, L in ((0, XS), (1, YS)) if mode == 'xy' else ((0, XS),):
        nxt = []
        for Q in out:
            lo, hi = min(p[ax] for p in Q), max(p[ax] for p in Q)
            for c in L[bisect_right(L, lo + 1e-6):]:
                if c >= hi - 1e-6: break
                up, dn = _split(Q, lambda p: p[ax] - c)
                if dn: nxt.append(dn)
                if not up: Q = None; break
                Q = up
            if Q: nxt.append(Q)
        out = nxt
    if mode != 'xy': return out
    fin = []
    for Q in out:
        cx, cy = sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q); i, j = bisect_right(XS, cx) - 1, bisect_right(YS, cy) - 1
        if not (0 <= i < len(XS) - 1 and 0 <= j < len(YS) - 1): fin.append(Q); continue
        a, b, c, d = XS[i], XS[i + 1] - XS[i], YS[j], YS[j + 1] - YS[j]; fin += [q for q in _split(Q, lambda p: (p[0] - a) / b - (p[1] - c) / d) if q] or [Q]
    return fin
def export(): return dict(source=D['source'], base=round(BASE, 2), gate=GATE, xs=[round(v, 4) for v in XS], ys=[round(v, 4) for v in YS], z=[[round(float(v), 3) for v in r] for r in ZS])
if __name__ == '__main__':
    import sys; sys.stdout.reconfigure(encoding='utf8'); print(f'{len(XS)} x {len(YS)} 格，海拔基準 {BASE:.2f} m', {k: round(v, 2) for k, v in LEVEL.items()})
    print('公園路', *[f'{x}:{H(x, AXIS):+.2f}' for x in range(-240, 245, 20)]); print('往大埤路', *[f'{y}:{H(0, y):+.2f}' for y in range(-20, -180, -12)]); print('校內', *[f'{y}:{H(0, y):+.2f}' for y in range(-12, 72, 6)])

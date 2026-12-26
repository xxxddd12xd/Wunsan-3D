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
def curve(P, x):
    """通過各節點的單調三次曲線：坡度連續，不會像 smooth 在每個節點變平"""
    if x <= P[0][0]: return P[0][1]
    if x >= P[-1][0]: return P[-1][1]
    k = bisect_right([p[0] for p in P], x) - 1; s = lambda i: (P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]); g = lambda i: 0 if i in (0, len(P) - 1) or s(i - 1) * s(i) <= 0 else 2 * s(i - 1) * s(i) / (s(i - 1) + s(i))
    (a, p), (b, q) = P[k], P[k + 1]; h = b - a; t = (x - a) / h; return p * (1 + 2 * t) * (1 - t) ** 2 + h * g(k) * t * (1 - t) ** 2 + q * t * t * (3 - 2 * t) + h * g(k + 1) * t * t * (t - 1)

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
DRAIN, DRAIN_D, GARDEN = (20.8, 167.2), 2.3, -.10                                   # 岔路北側的排水溝：東西端、溝深（推估）、溝北側綠地的高度
GATE_E = -78.3; WALL_E, LANE_W = (-10.2, -10.0), (-74.7, -74.4)                    # 後門以東沒有人行道，木柵矮牆緊貼路邊；後門坡道與校園之間的磚牆（見「往東-中段-學校後門」）
ROW_Z = [(53.5, 5.6), (58, 7.8), (78, 7.8), (86, 7.1), (110, 6.7)]; ROW_N = [(53.5, 51.5), (58, 51), (70, 51), (74, 53), (80, 55.5), (88, 59)]    # 前排校舍：東段低、中段平台高 2.2 m（「國中部大樓」階梯；DTM 在 x=66～90 也有 +7～7.5 的土丘），與整平範圍的北緣
RAMP = [(-10, 1.0), (-4, 1.25), (10, 3.0), (25, 4.9), (42, 6.3), (60, 7.0), (100, 7.3)]                          # 後門坡道：DTM +2.1 (y=-10)、+6.9 (25)、+7.4 (50)；坡頂比鏡頭高約 3 m
def zW(x): return lin([(-262, .75), (GATE_E, 1.5), (-57.4, 1.5), (-56.6, 1.0), (-47, 1.0), (-29, .8), (0, .8)], x) if x < 0 else lin([(-29, .8), (23.6, 0), (28, .85), (44, .85), (52, 2.0), (136, 2.0), (164, 0)], x)       # 牆後地面比公園路高多少
# 圖書資訊大樓前到高年級大樓的柏油路。DTM 沿路為 +5.0 (y=100)、+5.7 (124)、+5.1 (146)、+4.0 (170 往西)，坡頂與下坡的位置和照片一致，但 20 m 網格把路與跑道間的牆抹平了；
# 牆兩側的高差由照片中牆高、行人與車輛的比例補上：坡頂高出球場約 0.9 m（「排球場」），過缺口後低於跑道約 1～2 m（「操場旁柏油路」），跨照片誤差約 0.3 m
SLOPE = [(100, 5.10), (104, 5.12), (108, 5.24), (112, 5.52), (116, 5.80), (120, 5.96), (124, 6.00), (130, 5.92), (138, 5.66), (146, 5.30), (155, 4.86), (161.5, 4.42), (170, 3.92), (185, 3.45), (200, 3.10), (208, 3.18), (216, 3.62), (224.8, 4.02), (234, 4.02)]
YWALL = [(107, 5.45), (118.5, 5.45), (122.6, 6.9), (127.6, 10.2), (131, 11.4), (144, 11.5), (155, 11.5)]      # 米黃矮牆中線 (y, x)：先貼著球場往南，再隨跑道彎道斜向西南
GAP, GWALL = (155.0, 161.5), (9.75, 10.70); FORE, TOWER = (31.5, 169.5, 12.0, 3.95), (37.0, 175.0, 9.4)                                  # 往跑道的缺口、灰色擋土牆的厚度；圓塔樓前廣場的圓心、半徑、高度，圓塔樓的圓心、半徑
TRACK = (-25.2, 204.8, 35.6)                                                                                   # 跑道南端圓弧：圓心、欄杆半徑
# 操場後方小門與門外的巷道（「操場後方小門」三張街景）。平面由三張照片的方位角聯立求出拍攝點 (4.1, 236.2) 後反推，誤差約 2 m；高差以拍攝高度 2.65 m（由路人身高校正）換算：
# 巷道比跑道低約 2 m，往小門升高 1 m；護欄外側的住宅區再低約 7 m（DTM 在 y=270 為 -4.5）
BACK_W = [(10.70, 219.0), (9.95, 224.8), (3.1, 233.2), (-2.6, 240.2), (-11.5, 243.6), (-21, 244.7), (-31.2, 244.3), (-43.2, 240.2), (-53.3, 230.3), (-60.4, 215.6), (-62.4, 203), (-62.4, 190)]      # 跑道側擋土牆的外牆面
BACK_T = [(9.95, 224.8), (13.1, 225.0), (15.0, 226.4), (19.0, 227.2)]                                   # 小門所在的橫牆
BACK_K = [(19.0, 227.2), (13.6, 226.9), (10.9, 227.7), (9.95, 231.2), (8.8, 235.3), (7.6, 238.5), (6.3, 241.0), (4.8, 242.7), (2.2, 243.8), (-8.8, 247.9), (-16, 250.2), (-26, 251.0), (-36, 249.8), (-47, 245.2), (-57.5, 235.2), (-65.4, 219.6), (-67.6, 204), (-67.6, 190)]      # 巷道外緣的矮牆
BACK_Z = [(5.8, 4.02), (10, 3.72), (15, 3.18), (19, 2.96), (28, 2.88), (42, 3.0), (54, 3.7), (66, 4.6), (80, 5.0), (120, 5.1)]         # 巷道路面高：沿外牆面的里程
def road_z(y): return curve(SLOPE, y)
def side(P, x, y):
    """點到折線的帶號距離（沿行進方向的左側為正）與最近點的里程"""
    b, o, s = 1e9, 0, 0
    for (a, c), (d, e) in zip(P, P[1:]):
        u, v = d - a, e - c; L = math.hypot(u, v); t = min(1, max(0, ((x - a) * u + (y - c) * v) / L / L)); p, q = x - a - u * t, y - c - v * t; h = math.hypot(p, q)
        if h < b - 1e-6: b, o = h, (s + L * t, u * (y - c) - v * (x - a))
        s += L
    return math.copysign(b, o[1]), o[0]
def back_z(x, y): return lin(BACK_Z, side(BACK_W, x, y)[1])
def _back(x, y, h):
    """跑道南緣以外：擋土牆、巷道、往住宅區的草坡。牆體落差放在牆面後方 1.5～2.4 m（格線的對角線長），上面由 lib_backgate 的草帶蓋住"""
    if not (-76 < x < 34 and 219 <= y < 300) and not (-76 < x < -52 and y > 190): return h
    d, s = side(BACK_W, x, y); d = -d; r0 = 1.45 if x > -14 else 2.3
    if y < 225.2 and x > 9.0: return h if x > 11 else road_z(y) if x > (9.9 if y > 219.5 else 10.4) else PLAZA                         # 牆內、小門北側：校內車道
    if d < -r0: return mix(h, PLAZA, 1 - sstep(8, 20, -d)) if y > 236 else PLAZA if x > -60 else h
    z = lin(BACK_Z, s); k = -side(BACK_K, x, y)[0]
    if k <= .5 and x < 15: return z
    v = survey(x, y); low = mix(mix(min(v, -3.9), v, sstep(-20, -46, x)), v, sstep(236, 226, y) * sstep(12, 18, x)); return mix(mix(z - .12, min(low, z - .12), sstep(.5, 8.5, k)), min(h, z), sstep(15, 21, x) * (1 - sstep(232, 244, y)))
def ywall_x(y): return curve(YWALL, y)
def _verge(y):
    """球場、跑道的平地到路面之間，高差發生的 x 範圍"""
    if y <= 118.5: return 5.34, 5.56
    if y < GAP[0]: r = ywall_x(y) - .03; return r - lin([(118.5, .22), (121, .9), (127, 1.8)], y), r
    if y < GAP[1] - .01: return 9.3, 13.2
    return 10.0, 10.5
def _slope(x, y, h):
    """把柏油路、廣場疊到校園側的地面 h 上"""
    if y <= 100 or not 3 < x < 52: return h
    h = mix(h, road_z(y), (1 - sstep(17, 24, x)) * (1 - sstep(232, 240, y))); h = mix(h, FORE[3], 1 - sstep(.5, 7, min(math.hypot(x - FORE[0], y - FORE[1]) - FORE[2], math.hypot(x - TOWER[0], y - TOWER[1]) - TOWER[2]))); a, b = _verge(y); return mix(PLAZA, h, min(1, max(0, (x - a) / (b - a)))) if y < 236 else h

# 國中部東側（「國中部大樓(老榕樹)」）：樹座比山牆腳高約 .5 m；腳踏車棚南側是約 1.8 m 高的卵石擋土牆，牆上接前排校舍北側的綠地
TREE, YWALL_S = (14.8, 33.2), (45.98, 46.24)                                       # 老榕樹中心；擋土牆的厚度範圍
def _yard(x, y, h):
    if not (4 < x < 65 and 25 < y < 51): return h
    w = LEVEL['west']; h = mix(h, max(h, w - .01 + .54 * (1 - sstep(3.0, 6.8, math.hypot(x - TREE[0], y - TREE[1])))), _box(x, y, 7.4, 19.5, 28.2, 38.4, 2.3)); k = sstep(17.5, 21, x)
    if y <= YWALL_S[0]: return mix(h, min(h, w + .02), k) if y > 38 else h
    return mix(h, max(h, w + 1.78), k * (1 - sstep(49, 51, y)))

# 圖書資訊大樓前的斜坡（「圖書資訊大樓前坡道」）：S 形矮牆以東是球場旁的低路，以西由校內車道升到大樓平台，坡頂高出低路約 1.5 m。矮牆平面由空拍圖量得、依照片中看得到遠段外側的程度把 y=58～65 往西修 .3 m，路面高由照片反算的相機量得，誤差約 .15 m
def _smooth(P, n=6):
    o = []
    for i in range(len(P) - 1):
        a, b, c, d = (P[max(0, min(len(P) - 1, i + k))] for k in (-1, 0, 1, 2)); o += [tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)) for t in (j / n for j in range(n))]
    return o + [P[-1]]
RWALL = _smooth([(6.26, 52.37), (7.45, 53.70), (8.45, 55.87), (8.94, 58.20), (8.78, 60.50), (8.46, 62.87), (8.56, 64.87), (9.25, 66.75), (10.20, 67.80), (11.14, 68.62)])      # 矮牆中線，北端到花台轉角
UP = [(52.3, 4.98), (54.3, 5.20), (57, 5.42), (60, 5.75), (63, 6.00), (66, 6.20), (69, 6.34), (76, 6.50), (80, 6.576)]                      # 斜坡路面高
ROW_X = 22.1                                                                       # 前排校舍東端牆
def rwall_x(y): return lin([(b, a) for a, b in RWALL], y)
def _ramp(x, y, h):
    """落差留在矮牆與花台底下；貼牆 1 m 內由 lib_ramp 的面蓋住"""
    if not (4 < x < 33 and 52 < y <= 80.01): return h
    if x >= 13.6: k = 1
    elif y > 68.62: k = min(1, max(0, (x - 11.5) * 2))
    else: k = min(1, max(0, (-side(RWALL + [(13.65, 68.62)], x, y)[0] - .5) * 10))
    if 59.45 < y < 68.25: k *= 1 - min(1, max(0, (x - 19.3) / .3))                 # 室外梯底下維持校舍的地坪
    elif 68.25 <= y < 71.6: k *= 1 - min(1, max(0, (x - 22.0) / .1))
    elif y >= 71.6: k *= 1 - sstep(26, 33, x)
    elif x > 19.3: k *= 1 - sstep(20, 24, x)
    return mix(h, max(h, lin(UP, y)), k)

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
    h = mix(h, lin(ROW_Z, x), _box(x, y, 21, 111, lin(ROW_N, x), 72.4, 6.5))
    h = mix(h, PLAZA, _box(x, y, -62, 10, 68, 241, 9)); h = mix(h, smooth(DRIVE, y), _box(x, y, *((-5.5, 5.5) if y < 24 else (mix(-5.5, -9.5, sstep(24, 30, y)), mix(5.5, 15.5, sstep(24, 30, y)))), -9, 68, 8)); h = _yard(x, y, _ramp(x, y, _back(x, y, _slope(x, y, h))))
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
    h = mix(h, -.6, _box(x, y, 156, 194, -160, -30, 10)); h = mix(h, zN(y), 1 - sstep(9.7, 20, abs(x + .2))); h = mix(h, zZ(y), _box(x, y, 243, 262.6, -400, 400, 10)); h = mix(h, zD(x), _box(x, y, -400, 400, -189.6, -164.4, 14))
    wide = 1 - sstep(9, 12.5, x); edge = 1 - min(1, max(0, (y - mix(BANK_Y[0], -36, wide)) / (mix(BANK_Y[1], -28, wide) - mix(BANK_Y[0], -36, wide))))
    p = mix(zP(x), zZ(y), _box(x, y, 243, 262.6, -400, 400, 10)); near = mix(p, h, sstep(0, 1, (-y - 27.2) / (3.8 if -9.4 < x < 9 else 14)))
    if x < 5.1 or x > 95: return near
    k = sstep(5, 9, x) * (1 - sstep(79, 94, x)); low = mix(lin(LANE, x), h, sstep(40.8, 47, -y)); high = mix(p, near, sstep(62, 95, x)); return mix(near, mix(high, low, edge), k)
def _drain(x, y):
    """排水溝剖面：路面 → 溝底 → 平台 → 綠地，高差都藏在 lib_hospital.drain() 的牆體裡"""
    z = _north(x, -36.9)
    if y > -37.64: return z
    if y >= -41.51: return z - DRAIN_D
    return z - .2 if y >= -42.91 else mix(_north(x, y), GARDEN, _box(x, y, 24, 158, -62, -43, 6))
def design(x, y):
    if CANAL[0] <= x <= CANAL[1] and -162 <= y <= -28.2: return BED
    if DRAIN[0] - .01 <= x <= DRAIN[1] + .01 and -42.91 <= y <= -36.9: return _drain(x, y)
    if 14 <= x <= 167.7 and -75 < y < -42.91: return mix(_north(x, y), GARDEN, _box(x, y, 24, 158, -62, -43, 6))
    if y <= -27: return _north(x, y)
    if x <= -300: return survey(x, y)
    if x < GATE_E: f = zP(x); h = f if y <= WALL_E[0] else mix(f, _hill(x, y), min(1, (y - WALL_E[0]) / (WALL_E[1] - WALL_E[0]))); return mix(h, survey(x, y), sstep(262, 290, -x))
    f, s = _front(x, y), None
    if y > -4: s = _south(x, y)
    if y <= WALL_Y[0]: return mix(f, zZ(y), _box(x, y, 243, 262.6, -400, 400, 10))
    if x <= -28 or 23.6 <= x < 164: t = min(1, (y - WALL_Y[0]) / (WALL_Y[1] - WALL_Y[0]))
    elif x < -19: t = mix(sstep(-3, 3, y), sstep(-1.6, 0, y), sstep(-22, -19, x))
    elif x < 14.3: t = sstep(-1.6, 0, y)
    elif x < 23.6: t = sstep(-3, 3, y)
    else: t = min(1, (y - WALL_Y[0]) / (WALL_Y[1] - WALL_Y[0])) if 176 <= x <= 192 else sstep(-3.2, 7, y)
    h = mix(f, s, t)
    if x > 110 and y > -3.1: h = min(h, BED + .5 + .62 * max(0, _seg(x, y, GULLY) - 3.2)) if y > -2.9 or 176 <= x <= 192 else h
    return mix(h, zZ(y), _box(x, y, 243, 262.6, -400, 400, 12))
PADS_N = PADS_S = ()
def level(x0, x1, y0, y1, q=.5):
    """基地範圍內實測高程的分位數"""
    return float(np.quantile([survey(mix(x0, x1, i / 6), mix(y0, y1, j / 6)) for i in range(7) for j in range(7)], q))
_r = lambda n, *r, m=5: ((*r, m), level(*r))
SITE = {'main': (-47, -23.8, 5.8, 14.8), 'gym': (-71.5, -16, 27, 58), 'west': (19, 112, 29, 41), 'back_s': (22, 45, 76, 118), 'garage': (21, 66, -106, -48.5), 'white': (-112, -30, -138, -74), 'ward': (56, 140, -146, -60)}
LEVEL = {k: level(*r) for k, r in SITE.items()}
PADS_S = [((r[0] - 1, r[1] + 1, r[2] - (k != 'main'), r[3] + 1, 2.5 if k == 'main' else 6), LEVEL[k]) for k, r in SITE.items() if r[2] > 0]; PADS_N = [((*SITE[k], 7), LEVEL[k]) for k in ('garage', 'white')]
COURT_Z = round(LEVEL['back_s'] - .15, 2); PADS_S.append(((32, 49, 82, 112, 6), COURT_Z))                                 # 圖書資訊大樓後方魚池庭園：比穿堂低一階

# ============ 三角網 ============
def _axis(*S):
    """[(起, 迄, 間距)…] 加上必要的精確分界線；分界線旁太近的格線略去"""
    *S, must = S; L = [a + (b - a) * i / max(1, round((b - a) / d)) for a, b, d in S for i in range(max(1, round((b - a) / d)))] + [S[-1][1]]; return sorted([v for v in L if all(abs(v - m) > .45 for m in must)] + list(must))
XS = _axis((-620, -300, 40), (-300, -132, 8), (-132, -24, 4), (-24, -14, 2), (-14, 16, 1), (16, 24, 2), (24, 132, 4), (132, 264, 4), (264, 300, 9), [-620, -300, -286, -78.4, -78.2, *LANE_W, -57.4, -56.6, -28.2, -28, 5.34, 5.56, 10.0, 10.5, 12.4, 12.6, 23.4, 23.6, 53.5, 58, 78, 167.6, 168, 182, 182.4, 300, 20.4, 20.8, 167.2, *(6.25 + .25 * i for i in range(15)), 10.25, 10.75, 11.0, 11.25, 11.5, 12.0, 13.0, 13.6, 19.3, 19.6, 22.0, 22.1])
YS = _axis((-400, -190, 15), (-190, -50, 5), (-50, 0, 1.6), (0, 64, 2), (64, 104, 5), (104, 132, 1.4), (132, 168, 2.4), (168, 208, 5), (208, 218, 2.5), (218, 254, 1), (254, 274, 2.5), (274, 400, 14), [-400, -185, -169, -162.4, -162, -43.1, -42.9, -41.7, -41.5, -37.65, -37.4, -36.9, *BANK_Y, -31.6, -29.6, -28.2, -27.8, -27, -10.4, *WALL_E, -3.6, *WALL_Y, 6, *YWALL_S, *GAP, 400, *(52 + .5 * i for i in range(37)), 59.45, 68.25, 71.4, 71.6, 80])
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

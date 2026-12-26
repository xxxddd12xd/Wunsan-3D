"""把官方三維建物與路燈換算到模型座標，列出和模型的差異。只列出，不改模型，也不會讓測試失敗。
用法: python check_survey.py     讀 build/survey.json（先跑 fetch_survey.py）、build/*.glb、dsm_data.json；結果同時存成 build/survey_diff.md。-a 連小型建物也列出
- 校園在模型裡沒有變形，只是和拉直的公園路接在一起，所以先整體平移、旋轉對到官方輪廓，再以 1 m 方格逐棟比較。lib_terrain.real 會把校園沿路斜拉，只適合道路，這裡只用在路燈
- 「可靠度」：H_EXTRAC 為 3 的高度全都剛好是樓層數 x 3.5 m，判斷是推算值，只能看樓層數；其餘視為量測值（官方沒有附代碼說明，這是推論）。量測值可能是簷口而不是屋脊。DSM 是 20 m 一點的地表高程（含樹），點數少時僅供參考
- 位移：在 8 m 內平移模型輪廓，找和官方輪廓重疊最多的位置；範圍內所有建物一起對，輪廓形狀差很多時不準
- 官方輪廓是航測的屋頂外緣，誤差約 1 m；路燈是現場調查座標，誤差可達數公尺"""
import json, math, os, sys
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import lib_terrain as T
from check_overlap import load
from check_heights import inverse
PICK = ('Building_', 'Campus_', 'Hospital_', 'Garage', 'Landmark_', 'GuardHouse'); AREA = (-300, 360, -260, 390); LOW, REACH = 2.2, 8
NAME = {'Building_Main': '宿舍', 'Building_Gym': '活動中心', 'Building_West': '國中部北棟', 'Campus_Row': '國中部南棟', 'Campus_L': '教學大樓', 'Campus_Lib': '圖書資訊大樓', 'Campus_South': '田徑場西側校舍', 'Campus_West': '最西側校舍', 'Campus_Yard': '棚架與廚房一帶', 'Campus_Bridge': '國中部天橋', 'Campus_Stair': '室外梯', 'Garage': '長庚停車場', 'Hospital_White': '兒童大樓', 'Hospital_Ward': '復健大樓', 'Hospital_East': '長庚東側大樓', 'Hospital_Annex': '長庚附屬建築', 'Landmark_CSU': '正修主樓', 'Landmark_West': '正修舊校舍一帶', 'Landmark_South': '路底住宅大樓', 'GuardHouse': '警衛室'}
def raster(P, x0, y0, nx, ny, s=1.):
    """(三角形 n,3,3) 往下投影到方格，回傳每格中心被哪些三角形蓋到：(格號, 三角形號, 高度)"""
    A = P[..., :2]; lo = np.ceil((A.min(1) - (x0, y0)) / s - .5).astype(int).clip(0, (nx, ny)); hi = np.floor((A.max(1) - (x0, y0)) / s - .5).astype(int).clip(-1, (nx - 1, ny - 1)); w = (hi - lo + 1).clip(0); n = w[:, 0] * w[:, 1]; t = np.repeat(np.arange(len(P)), n); k = np.arange(len(t)) - np.repeat(np.cumsum(n) - n, n)
    i, j = lo[t, 0] + k % np.maximum(1, w[t, 0]), lo[t, 1] + k // np.maximum(1, w[t, 0]); q = np.stack([x0 + (i + .5) * s, y0 + (j + .5) * s], 1); a, b, c = P[t, 0], P[t, 1], P[t, 2]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-9, np.nan, d)
    u = ((q[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (q[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (q[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (q[:, 0] - a[:, 0])) / d
    ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); return (j * nx + i)[ok], t[ok], (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[ok]
def model(X0, Y0, NX, NY):
    """每格的模型屋頂高與物件；用中間那級 LOD，屋頂和最細那級相同"""
    names, tri, own = [], [], []
    for f in ('base', 'base2', 'detail', 'detail2', 'detail3'):
        for n, _, P, _ in load(f'build/{f}.glb'):
            n, _, l = n.partition('__L')
            if l in ('', '1') and n.startswith(PICK):
                if n not in names: names.append(n)
                tri.append(np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)); own.append(np.full(len(P), names.index(n)))
    c, t, z = raster(np.concatenate(tri), X0, Y0, NX, NY); own = np.concatenate(own); o = np.argsort(z, kind='stable'); top = np.full(NX * NY, np.nan); who = np.full(NX * NY, -1); top[c[o]] = z[o]; who[c[o]] = own[t[o]]; return top.reshape(NY, NX), who.reshape(NY, NX), names
def shift(M, G, box):
    """box 範圍內，模型要再平移多少（西、南為正）才和官方輪廓最合；回傳位移與前後的重疊率"""
    x0, x1, y0, y1 = box; g = G[y0:y1, x0:x1]; best = []
    for dy in range(-REACH, REACH + 1):
        for dx in range(-REACH, REACH + 1): m = M[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; best.append(((m & g).sum() / max(1, (m | g).sum()), -abs(dx) - abs(dy), dx, dy))
    b = max(best); return b[2], b[3], next(q[0] for q in best if q[2] == q[3] == 0), b[0]
class Frame:
    """模型 -> 真實位置的剛體變換：繞 PIV 轉 a 度再平移"""
    PIV = np.array([30., 100.])
    def __init__(s, a, dx, dy): s.a, s.d = a, np.array([dx, dy], float); c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); s.R = np.array([[c, -n], [n, c]])
    def real(s, P): return (np.asarray(P) - s.PIV) @ s.R.T + s.PIV + s.d
    def model(s, P): return (np.asarray(P) - s.PIV - s.d) @ s.R + s.PIV
def fit(P, hit):
    """找讓模型屋頂格 P 落在官方輪廓裡最多的剛體變換；先粗後細"""
    q = P[::5]; score = lambda f, p: hit(f.real(p)).mean(); b = max(((score(Frame(a, dx, dy), q), a, dx, dy) for a in range(-6, 7, 2) for dx in range(-20, 21, 2) for dy in range(0, 41, 2)))
    for sa, sd in ((1, 1), (.5, .5), (.25, .25)): _, a, x, y = b; b = max(((score(Frame(a + i * sa, x + j * sd, y + k * sd), P), a + i * sa, x + j * sd, y + k * sd) for i in (-1, 0, 1) for j in range(-2, 3) for k in range(-2, 3)))
    return Frame(*b[1:]), b[0]
def buildings(D):
    X0, X1, Y0, Y1 = AREA; NX, NY = X1 - X0, Y1 - Y0; top, who, names = model(X0, Y0, NX, NY); gx, gy = np.arange(NX) + X0 + .5, np.arange(NY) + Y0 + .5
    ground = np.array([[T.H(x, y) for x in gx[::3]] for y in gy[::3]]).repeat(3, 0).repeat(3, 1)[:NY, :NX]; tall = top - ground; mask = tall > LOW
    S, N = .5, 1800; B = D['buildings']; own = np.repeat(np.arange(len(B)), [len(b['roof']) for b in B]); tri = np.concatenate([np.array(b['roof']) for b in B]); hs = np.array([b['h'] for b in B]); c, t, _ = raster(np.concatenate([tri, np.zeros((*tri.shape[:2], 1))], -1), -N * S / 2, -N * S / 2, N, N, S)
    o = np.argsort(hs[own[t]], kind='stable'); off = np.full(N * N, -1); off[c[o]] = own[t[o]]; off = off.reshape(N, N)
    def look(P): ij = np.floor(np.asarray(P) / S + N / 2).astype(int); ok = ((ij >= 0) & (ij < N)).all(-1); ij = ij.clip(0, N - 1); return np.where(ok, off[ij[..., 1], ij[..., 0]], -1)
    Q = json.load(open('dsm_data.json', encoding='utf8')); dsm, at = {}, {}
    for j in range(Q['ny']):
        for i in range(Q['nx']):
            a, b = (round((v + N * S / 2) / S) for v in (Q['x0'] + i * Q['step'], Q['y0'] + j * Q['step']))
            if 4 < a < N - 4 and 4 < b < N - 4 and off[b, a] >= 0 and (off[b - 3:b + 4, a - 3:a + 4] == off[b, a]).all(): dsm.setdefault(int(off[b, a]), []).append(Q['z'][j][i] - T.D['z'][j][i]); at.setdefault(int(off[b, a]), []).append((Q['x0'] + i * Q['step'], Q['y0'] + j * Q['step'], Q['z'][j][i] - T.BASE))      # 離輪廓邊緣 1.5 m 以上的點
    # 校園：整體剛體對位，再逐棟看剩下的誤差
    camp = np.isin(who, [i for i, n in enumerate(names) if n.startswith(('Building_', 'Campus_'))]) & mask; ys, xs = np.nonzero(camp); F, sc = fit(np.stack([gx[xs], gy[ys]], 1), lambda P: look(P) >= 0)
    RX, RY, W, L = -80, -10, 230, 260; rx, ry = np.arange(W) + RX + .5, np.arange(L) + RY + .5; G = look(np.stack(np.meshgrid(rx, ry), -1)); p = np.floor(F.model(np.stack(np.meshgrid(rx, ry), -1)) - (X0, Y0)).astype(int); M = camp[p[..., 1], p[..., 0]]; MW, MT = who[p[..., 1], p[..., 0]], tall[p[..., 1], p[..., 0]]; rows, miss, near = [], [], M.copy()
    for _ in range(25): near[1:] |= near[:-1].copy(); near[:-1] |= near[1:].copy(); near[:, 1:] |= near[:, :-1].copy(); near[:, :-1] |= near[:, 1:].copy()
    def same(L):
        """DSM 點對位後，同一點的模型屋頂比 DSM 高多少；3 m 內模型高低差超過 1.5 m 或沒有屋頂的不算"""
        out = []
        for x, y, z in L:
            i, j = np.floor(F.model([x, y]) - (X0, Y0)).astype(int); w, q = camp[j - 1:j + 2, i - 1:i + 2], top[j - 1:j + 2, i - 1:i + 2]
            if w.all() and np.ptp(q) < 1.5: out.append(float(top[j, i] - z))
        return out
    for k in np.unique(G[G >= 0]):
        g = G == k; n = int(g.sum()); b = B[k]; ys, xs = np.nonzero(g)
        if n < 25 or not near[g].all(): continue
        m = g & M; r = dict(b=b, n=n, at=F.model([rx[xs].mean(), ry[ys].mean()]), cov=m.sum() / n, est=b['hext'] == '3', dsm=dsm.get(int(k), []), same=same(at.get(int(k), [])))
        if r['cov'] < .25: miss.append(r); continue
        w = Counter(MW[m].tolist()).most_common(1)[0][0]; r['name'] = names[w]; r['h'] = float(np.median(MT[m & (MW == w)])); e = REACH; r['shift'] = shift(M, G >= 0, (max(e, xs.min() - e), min(W - e, xs.max() + e + 1), max(e, ys.min() - e), min(L - e, ys.max() + e + 1))); rows.append(r)
    alone = [(names[w], int((M & (MW == w)).sum()), float((M & (MW == w) & (G < 0)).sum() / (M & (MW == w)).sum())) for w in range(len(names)) if (M & (MW == w)).any()]
    # 院區與正修：平面刻意壓縮過，只比主屋頂的高度
    far = []
    for n, P in {'Hospital_Ward': (82.7, -71.7), 'Hospital_White': (-66, -97), 'Landmark_CSU': T.real(282, -32)}.items():      # 屋頂上一點的真實位置
        k = int(look(P)); assert k >= 0, n; v = tall[mask & (who == names.index(n))]; far.append((n, B[k], dsm.get(k, []), float(np.median(v[v > .6 * np.quantile(v, .9)]))))
    return F, sc, rows, miss, alone, far
def lamps(D):
    C = json.load(open('../web/public/models/scene.json', encoding='utf8')); M = [('路燈', p[0], p[1]) for p in C['instances']['StreetLamp']] + [('電桿附燈', p[0], p[1]) for p in C['poles'][:4]]; L = []
    for r in D['lamps']:
        p = inverse(r['x'], r['y'])
        if p and -285 < p[0] < 275 and -165 < p[1] < 260: L.append((r, *p))
    E = sorted((math.dist((x, y), m[1:]), i, j) for i, (r, x, y) in enumerate(L) for j, m in enumerate(M)); I, J, pair = set(), set(), []
    for d, i, j in E:
        if d < 25 and i not in I and j not in J: I.add(i); J.add(j); pair.append((L[i], M[j], d))
    return pair, [v for i, v in enumerate(L) if i not in I], [v for j, v in enumerate(M) if j not in J]
def main():
    D = json.load(open('build/survey.json', encoding='utf8')); F, sc, rows, miss, alone, far = buildings(D); d0 = F.d + F.PIV - F.R @ F.PIV; ds = lambda d: f'{np.median(d):.1f}（{len(d)} 點）' if d else '—'
    O = [f"# 官方圖資與模型的差異\n\n來源：{D['source']}，{D['fetched']} 下載。位置都是模型座標（x 向西、y 向南，公尺）。\n\n## 校園建物\n", f'整體對位：模型校園旋轉 {F.a:+.2f}°、原點移到真實 ({d0[0]:.1f}, {d0[1]:.1f}) 時最合，{sc:.0%} 的模型屋頂落在官方輪廓內。「再位移」是整體對位以後，那一帶還要移動多少。\n', '| 模型 | 位置 | 官方高 | 樓層 | 可靠度 | 模型離地高 | 模型−官方 | 模型−DSM（同一點） | 輪廓被模型蓋到 | 再位移（重疊率前→後） |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: (r['name'], r['at'][0])):
        b = r['b']; dx, dy, a, z = r['shift']; s = ' '.join(f'{w}{abs(v)}' for v, w in ((dx, '西' if dx > 0 else '東'), (dy, '南' if dy > 0 else '北')) if v) or '無'
        O.append(f"| {NAME.get(r['name'], r['name'])} | {r['at'][0]:.0f}, {r['at'][1]:.0f} | {b['h']:.1f} | {b['floors']} | {'推算' if r['est'] else '量測 ' + b['date'][:4]} | {r['h']:.1f} | {r['h'] - b['h']:+.1f} | {f'{np.median(r['same']):+.1f}（{len(r['same'])} 點）' if r['same'] else '—'} | {r['cov']:.0%} | {s}（{a:.0%}→{z:.0%}） |")
    O += ['\n### 校園周邊 25 m 內，官方有、模型沒有的\n', '| 位置 | 官方高 | 樓層 | 面積 m² | DSM 離地高 |', '|---|---|---|---|---|'] + [f"| {r['at'][0]:.0f}, {r['at'][1]:.0f} | {r['b']['h']:.1f} | {r['b']['floors']} | {r['n']} | {ds(r['dsm'])} |" for r in sorted(miss, key=lambda r: r['at'][1])]
    O += ['\n### 模型有、官方沒有輪廓的比例\n', '| 模型 | 模型佔地 m² | 沒有對應 |', '|---|---|---|'] + [f'| {NAME.get(n, n)} | {a} | {p:.0%} |' for n, a, p in sorted(alone, key=lambda v: -v[2])]
    O += ['\n## 院區與正修（平面壓縮過，只比主屋頂高度）\n', '| 模型 | 官方高 | 樓層 | DSM 離地高 | 模型離地高 | 模型−官方 |', '|---|---|---|---|---|---|'] + [f"| {NAME[n]} | {b['h']:.1f} | {b['floors']} | {ds(d)} | {h:.1f} | {h - b['h']:+.1f} |" for n, b, d, h in far]
    O.append('')
    pair, extra, lone = lamps(D); O += ['\n## 路燈\n', '| 編號 | 官方位置 | 官方桿 | 模型位置 | 模型 | 沿路差 | 橫向差 | 距離 |', '|---|---|---|---|---|---|---|---|']
    for (r, x, y), m, d in sorted(pair, key=lambda p: p[0][1]): O.append(f"| {r['id']} | {x:.0f}, {y:.0f} | {r['mat']} {r['h'][:4]} m | {m[1]:.0f}, {m[2]:.0f} | {m[0]} | {m[1] - x:+.1f} | {m[2] - y:+.1f} | {d:.1f} |")
    O += ['\n### 官方有、模型 25 m 內沒有對應的\n', '| 編號 | 位置 | 桿 | 地點 |', '|---|---|---|---|'] + [f"| {r['id']} | {x:.0f}, {y:.0f} | {r['mat']} {r['h'].split()[0] if r['h'] else '?'} m | {r['place'][-14:]} |" for r, x, y in sorted(extra, key=lambda v: v[1])]
    O += ['\n### 模型有、官方沒有的\n'] + [f'- {n} ({x:.0f}, {y:.0f})' for n, x, y in lone]; s = '\n'.join(O) + '\n'; open('build/survey_diff.md', 'w', encoding='utf8', newline='\n').write(s); print(s)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main()

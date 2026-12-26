"""找出會閃爍 (z-fighting) 的面：同方向、相距不到 GAP 而且範圍重疊，又看得出差別（材質不同，或同材質但貼圖對不上）。
用法: python check_overlap.py [-a] [名稱…]     讀 build/*.glb 與 scene.json；有找到就列出位置並以代碼 1 結束。-a 連看不到的也列出；給名稱就只列出含該字的物件
- 樣板依 scene.json 擺到世界座標，和周圍的物件、和別的 LOD 都比；數量很多的桌椅、機車只取前幾件 (CAP)。車輛與會動的門只查自己
- 雙面材質的背面、朝下的面（天花、簷底）都算；埋在實體內部、貼在另一面後方、地面以下的不算
- 相接的兩塊在接縫處疊到不足 SEAM 寬的不算（遠看不到一個像素）
- 貼花有 polygonOffset，與表面同高沒關係，陷進去 SINK 以上才列"""
import json, math, os, struct, sys
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
GAP, SINK, MIN, TOTAL, SEAM = .0016, (.0015, .008), .0002, .001, .002   # 公尺、平方公尺（單一處、整組）、接縫寬。網頁端座標以 16 位元量化，100 m 的網格誤差約 1.5 mm
CAP = {'ClassDesk': 60, 'Scooter': 60, 'ClassFan': 20}
PLANT = ('leaf_', 'bark')                                               # 植物本來就交錯
BOTH = ('glass', 'net', 'flag', 'cloth_green')                          # 網頁端 materials.js 設為 DoubleSide 的材質
BIAS = ('decals', 'desk_ao'); CLEAR = BIAS + ('glass', 'net')           # 有 polygonOffset 的；不寫入深度的，彼此不會打架
MOVE = ('Boom_Arm', 'SG_Head', 'SG_Rail', 'I_SG_', 'I_GateLeaf', 'I_Veh_', 'I_Wheel_', 'I_BusLeaf')
TILE, CELL = 16., 4.
TYPE = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
MODELS = '../web/public/models/'
read = lambda n: json.load(open(MODELS + n, encoding='utf8'))

def load(path):
    """(節點名, 材質, 三角形頂點, uv)，glTF 座標"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = WIDTH[a['type']]; assert not v.get('byteStride'); return np.frombuffer(b, TYPE[a['componentType']], a['count'] * w, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            m = j['materials'][p['material']]['name']
            if m.startswith(PLANT): continue
            P = acc(p['attributes']['POSITION']).astype('f8') * nd.get('scale', [1, 1, 1]); I = acc(p['indices']).reshape(-1, 3)
            if 'rotation' in nd: P = turn(np.array(nd['rotation']), P)
            yield nd['name'], m, (P + nd.get('translation', [0, 0, 0]))[I], acc(p['attributes']['TEXCOORD_0']).astype('f8')[I]
def turn(q, P): return P + 2 * np.cross(q[:3], np.cross(q[:3], P) + q[3] * P)
def put(T, p):
    """與網頁端 main.js 相同的實例矩陣：[x, y, z, 轉角, 縮放 x3, 坡度 x2]"""
    x, y, z, r, a, b, c, gx, gy = (list(p) + [0, 0])[:9]; up = np.array([-gx, 1., gy]); up /= np.linalg.norm(up); q = np.array([up[2], 0, -up[0], 1 + up[1]])
    return turn(q / np.linalg.norm(q), turn(np.array([0, np.sin(r / 2), 0, np.cos(r / 2)]), T * [a, c, b])) + [x, z, -y]

# ============ 組出整個場景 ============
def scene():
    """T 頂點、N 法線、O 物件、L LOD（3 = 不分級）、M 材質、U uv、F 是否為雙面材質的背面。座標為 Blender 的 (x, y, z)"""
    cfg = read('scene.json'); pal = {'flat': (256, cfg['paletteNames']), 'veh': (64, read('vehicles.json')['paletteNames'])}; names, mats, far = {}, {}, {}; out = [[] for _ in range(7)]; ix = lambda d, k: d.setdefault(k, len(d))
    for f in ('base', 'base2', 'detail', 'detail2', 'detail3', 'props', 'vehicles'):
        for n, m, T, uv in load(f'build/{f}.glb'):
            n, _, l = n.partition('__L'); l = int(l) if l else 3; k = n[2:] if n.startswith('I_') else None
            M = np.full(len(T), ix(mats, m)) if m not in pal else np.array([ix(mats, f'{m}:{pal[m][1][i]}') for i in range(len(pal[m][1]))])[np.floor(uv[:, 0, 0] * pal[m][0]).astype(int).clip(0, len(pal[m][1]) - 1)]
            if n.startswith(MOVE): at = [[1000 + 40 * ix(far, n), 0, 500, 0, 1, 1, 1]]
            else: at = [None] if k is None else cfg['instances'].get(k, [])[:next((v for c, v in CAP.items() if k.startswith(c)), None)]
            for i, p in enumerate(at):
                X = T if p is None else put(T, p); X = np.stack([X[..., 0], -X[..., 2], X[..., 1]], -1); o = ix(names, f'{k or n}#{i}')
                for back in (0, 1) if m.startswith(BOTH) else (0,):
                    Y = X[:, ::-1] if back else X; N = np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]); A = np.linalg.norm(N, axis=1); g = A / 2 > MIN; c = int(g.sum())
                    for q, v in zip(out, (Y[g], N[g] / A[g][:, None], np.full(c, o, 'i4'), np.full(c, l, 'i1'), M[g].astype('i2'), (uv[:, ::-1] if back else uv)[g].astype('f4'), np.full(c, back, 'i1'))): q.append(v)
    return [np.concatenate(v) for v in out], [n.split('#')[0] for n in names], list(mats)
def tiles(T):
    """切成 TILE 見方的工作區塊：(三角形編號, 角落)"""
    a, b = (np.floor((f(T[:, :, :2], 1) + s) / TILE).astype(int) for f, s in ((np.min, -.02), (np.max, .02))); D = defaultdict(list); one = (a == b).all(1); w = np.nonzero(one)[0]
    k = (a[w, 0] + 5000) * 10000 + a[w, 1] + 5000; o = np.argsort(k, kind='stable'); w, k = w[o], k[o]; u, s = np.unique(k, return_index=True)
    for c, q in zip(u.tolist(), np.split(w, s[1:])): D[c // 10000 - 5000, c % 10000 - 5000].append(q)
    for i in np.nonzero(~one)[0].tolist():
        for x in range(a[i, 0], b[i, 0] + 1):
            for y in range(a[i, 1], b[i, 1] + 1): D[x, y].append([i])
    return sorted(((np.concatenate(v).astype(int), np.array(c) * TILE) for c, v in D.items()), key=lambda t: -len(t[0]))

# ============ 幾何 ============
def clip(a, b):
    """兩個 2D 三角形的交集面積、平均寬度與中心"""
    area = lambda t: (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
    out = a if area(a) > 0 else a[::-1]; b = b if area(b) > 0 else b[::-1]
    for i in range(3):
        (px, py), (qx, qy) = b[i], b[(i + 1) % 3]; s = [(qx - px) * (y - py) - (qy - py) * (x - px) for x, y in out]; src, out = out, []
        for k, c in enumerate(src):
            x, y, d = s[k - 1], s[k], src[k - 1]
            if (x >= 0) != (y >= 0): t = x / (x - y); out.append((d[0] + (c[0] - d[0]) * t, d[1] + (c[1] - d[1]) * t))
            if y >= 0: out.append(c)
        if len(out) < 3: return 0, 0, None
    s = abs(sum(out[k - 1][0] * c[1] - c[0] * out[k - 1][1] for k, c in enumerate(out))) / 2; return s, 2 * s / (sum(math.dist(out[k - 1], c) for k, c in enumerate(out)) + 1e-9), (sum(p[0] for p in out) / len(out), sum(p[1] for p in out) / len(out))
def uv_at(T, U, p):
    a, b, r = T[1] - T[0], T[2] - T[0], p - T[0]; aa, ab, bb, ra, rb = a @ a, a @ b, b @ b, r @ a, r @ b; d = aa * bb - ab * ab; v, w = (bb * ra - ab * rb) / d, (aa * rb - ab * ra) / d; return U[0] * (1 - v - w) + U[1] * v + U[2] * w
def ground(x, y):
    g = TERRAIN; i, j = (min(max(int(np.searchsorted(g[k], c, 'right')) - 1, 0), len(g[k]) - 2) for k, c in (('xs', x), ('ys', y))); return min(g['z'][j][i], g['z'][j][i + 1], g['z'][j + 1][i], g['z'][j + 1][i + 1])
def init():
    global G, NAMES, MATS, TERRAIN, clear, bias, both, plain
    G = {k: np.load(f'build/overlap_{k}.npy', mmap_mode='r') for k in 'TNOLMUF'}; NAMES, MATS = json.load(open('build/overlap.json', encoding='utf8')); TERRAIN = read('terrain.json'); has = lambda p: np.array([m.startswith(p) for m in MATS]); clear, bias, both, plain = has(CLEAR), has(BIAS), has(BOTH), has(('flat:', 'veh:'))

def candidates(T, N, O, L, M, F, lo, hi, org):
    """平面相同、外框相交的三角形對。以小格的中心為原點算平面距離，離場景原點再遠也不會有誤差"""
    out = []
    for cx, cy in np.ndindex(int(TILE / CELL), int(TILE / CELL)):
        a = org + np.array([cx, cy]) * CELL; w = np.nonzero(((hi[:, :2] >= a - .01) & (lo[:, :2] <= a + CELL + .01)).all(1))[0]
        if not len(w): continue
        for cz in range(int(lo[w, 2].min() // CELL), int(hi[w, 2].max() // CELL) + 1):
            s = w[(hi[w, 2] >= cz * CELL - .01) & (lo[w, 2] <= (cz + 1) * CELL + .01)]
            if len(s) < 2: continue
            d = ((T[s, 0] - [*(a + CELL / 2), (cz + .5) * CELL]) * N[s]).sum(1); k = np.abs(d) < CELL; s, d = s[k], d[k]; q = N[s] * 50; r = np.round(q); near = np.abs(q - r) > .45; alt = r + np.where(q > r, 1, -1); E, K = [], []
            for bits in np.ndindex(2, 2, 2):                                   # 法線靠近分界的，鄰格也放一份
                b = np.array(bits, bool); g = (near | ~b).all(1)
                if g.any(): E.append(np.nonzero(g)[0]); K.append(np.where(b, alt[g], r[g]))
            if not E: continue
            e = np.concatenate(E); k = np.concatenate(K).astype('i8') + 60; key = ((k[:, 0] * 128 + k[:, 1]) * 128 + k[:, 2]) * 8192 + np.floor(d[e] / .01).astype('i8') + 4096; e = np.concatenate([e, e]); key = np.concatenate([key, key + 1]); x = lo[s[e], 0]; o = np.lexsort((x, key)); key, e, x = key[o], s[e[o]], x[o]; X = hi[e, 0]; act = np.arange(len(e)); j = 1
            while len(act):                                                      # 依 x 排序後，一次比對相隔 j 個的所有組合
                act = act[act + j < len(e)]; act = act[(key[act] == key[act + j]) & (x[act + j] <= X[act])]; p, q = e[act], e[act + j]; j += 1
                g = (p != q) & ((O[p] != O[q]) & (np.abs(L[p] - L[q]) < 2) | (L[p] == L[q]) | (L[p] == 3) | (L[q] == 3)) & ~(clear[M[p]] & clear[M[q]]) & ~((M[p] == M[q]) & plain[M[p]]) & (F[p] + F[q] < 2) & (lo[p, 1:] < hi[q, 1:] + .002).all(1) & (hi[p, 1:] + .002 > lo[q, 1:]).all(1) & ((N[p] * N[q]).sum(1) > .9998)
                if g.any(): out.append(np.stack([np.minimum(p[g], q[g]), np.maximum(p[g], q[g])], 1))
    return np.unique(np.concatenate(out), axis=0).tolist() if out else []
def work(job):
    idx, org = job; T, N, O, L, M, U, F = (np.array(G[k][idx]) for k in 'TNOLMUF'); L = L.astype(int); lo, hi = T.min(1), T.max(1); found = defaultdict(list); hit = {}
    for i, j in candidates(T, N, O, L, M, F, lo, hi, org):
        n = N[i]; k = int(np.abs(n).argmax()); t = [x for x in range(3) if x != k]; s, wide, c = clip(*([tuple(v) for v in T[q][:, t].tolist()] for q in (i, j))); s /= abs(n[k])
        if s < MIN or wide < SEAM: continue
        p = np.zeros(3); p[t] = c; p[k] = T[i, 0, k] - (p[t] - T[i, 0, t]) @ n[t] / n[k]; g = float((p - T[j, 0]) @ N[j])                 # i 在 j 前方多少；坡面上兩面的法線略有不同，要在重疊處量
        if (p[:2] < org).any() or (p[:2] >= org + TILE).any(): continue
        if bias[M[i]] or bias[M[j]]:
            if not SINK[0] < (-g if bias[M[i]] else g) < SINK[1]: continue
        elif abs(g) > GAP: continue
        if M[i] == M[j]: d = uv_at(T[i], U[i], p) - uv_at(T[j], U[j], p); d -= np.round(d); d = np.abs(d).max(); s = 0 if not d > .004 else s
        if s and not (n[2] < -.5 and p[2] < ground(*p[:2]) + .25): a, b = sorted(((NAMES[O[q]], MATS[M[q]], int(L[q])) for q in (i, j))); found[a, b].append((s, i, j, p, g))
    solid = ~clear[M] & (F == 0)
    def seen(i, j, p):
        """往法線與四個斜方向看：至少兩個方向沒有先碰到單面材質的背面，也沒有緊貼的遮蔽"""
        n = N[i]; u = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); own = (O == O[i]) & (L == L[i]) | (O == O[j]) & (L == L[j]); l = min(L[i], L[j]) % 3
        w = np.nonzero(solid & ((L == 3) | own | (O != O[i]) & (O != O[j]) & (L == l)) & (lo < p + 8).all(1) & (hi > p - 8).all(1))[0]; A, a, b, r = T[w, 0], T[w, 1] - T[w, 0], T[w, 2] - T[w, 0], None; r = p - A; q = np.cross(r, a); open_ = 0
        for d in (n, n + .8 * u, n - .8 * u, n + .8 * v, n - .8 * v):
            c = np.cross(d, b); det = (a * c).sum(1)
            with np.errstate(all='ignore'): x, y, z = (r * c).sum(1) / det, q @ d / det, (b * q).sum(1) / det; h = np.nonzero((x >= 0) & (y >= 0) & (x + y <= 1) & (z > .003))[0]
            if not len(h): open_ += 1; continue
            m = h[z[h].argmin()]; open_ += bool(both[M[w[m]]] or N[w[m]] @ d < 0 and z[m] > .02)
        return open_ > 1
    for (a, b), H in found.items():
        H.sort(key=lambda h: -h[0]); vis = next((h for h in H[:4] + H[4::max(1, len(H) // 6)] if seen(*h[1:4])), None); s, i, j, p, g = vis or H[0]
        hit[a, b] = [bool(vis), sum(h[0] for h in H), len(H), min(abs(h[4]) for h in H), s, p.round(3).tolist(), N[i].round(3).tolist()]
    return hit

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); every = '-a' in sys.argv; only = [a for a in sys.argv[1:] if a[0] != '-']; data, names, mats = scene()
    for k, v in zip('TNOLMUF', data): np.save(f'build/overlap_{k}.npy', v)
    json.dump([names, mats], open('build/overlap.json', 'w', encoding='utf8')); jobs = tiles(data[0]); pick = np.isin(data[2], [i for i, n in enumerate(names) if any(o in n for o in only)]) if only else None; jobs = [j for j in jobs if pick is None or pick[j[0]].any()]; del data; tot = {}
    with Pool(min(8, os.cpu_count()), init) as pool:
        for r in pool.imap_unordered(work, jobs):
            for (a, b), h in r.items():
                q = tot.setdefault((h[0], a[:2], b[:2]), [0, 0, 9, 0, None, None, defaultdict(float)]); q[1] += h[2]; q[2] = min(q[2], h[3]); q[6][a[2], b[2]] += h[1]; q[3:6] = h[4:] if h[4] > q[3] else q[3:6]
    for k in 'TNOLMUF': os.remove(f'build/overlap_{k}.npy')
    os.remove('build/overlap.json'); bad = hid = 0; nl = lambda l: '' if l == 3 else str(l)
    for (vis, a, b), (_, n, g, _, p, d, by) in sorted(tot.items(), key=lambda t: (-t[0][0], -max(t[1][6].values()))):
        s = max(by.values())
        if s < TOTAL or only and not any(o in a[0] + ' ' + b[0] for o in only): continue
        bad += vis; hid += not vis
        if vis or every: print(f'{"" if vis else "(看不到) "}{a[0]}:{a[1].split(":")[-1]} × {b[0]}:{b[1].split(":")[-1]}  {s:.3f} m²，共 {n} 處，距離 {g * 1000:.1f} mm，LOD {" ".join(sorted({nl(x) + ("-" + nl(y) if x != y and 3 not in (x, y) else "") + (nl(y) if x == 3 else "") for x, y in by}))}，例 {p} 朝 {d}')
    print((f'{bad} 組看得到的重疊' if bad else '沒有看得到的重疊') + f'；另有 {hid} 組看不到'); sys.exit(bad > 0)

"""找出會閃爍 (z-fighting) 的面：不同材質、同方向、相距不到 GAP 而且範圍重疊。
用法: python check_overlap.py [-a]     讀 build/*.glb；有找到就列出位置並以代碼 1 結束。-a 連藏在實體內部、看不到的也列出"""
import json, struct, sys
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
GAP, MIN = .0016, .0006                                                 # 公尺、平方公尺。網頁端座標以 16 位元量化，100 m 的網格誤差約 1.5 mm
SKIP = ('decals', 'leaf_', 'bark')                                      # 貼花有 polygonOffset；植物本來就交錯
C = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def load(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = W[a['type']]; assert not v.get('byteStride'); return np.frombuffer(b, C[a['componentType']], a['count'] * w, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            m = j['materials'][p['material']]['name']
            if m.startswith(SKIP): continue
            P = acc(p['attributes']['POSITION']).astype('f8'); P = P * nd.get('scale', [1, 1, 1])
            if 'rotation' in nd: q = np.array(nd['rotation']); u = q[:3]; P = P + 2 * np.cross(u, np.cross(u, P) + q[3] * P)
            P = P + nd.get('translation', [0, 0, 0]); I = acc(p['indices']).reshape(-1, 3)
            tint = np.floor(acc(p['attributes']['TEXCOORD_0'])[I[:, 0], 0] * (128 if m == 'flat' else 64)).astype(int) if m in ('flat', 'veh') else np.zeros(len(I), int)
            yield nd['name'], m, np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)[I], tint          # 回到 Blender 座標

def overlap(a, b):
    """兩個 2D 三角形的交集面積與中心"""
    s = lambda t: t if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else t[::-1]
    out, b = [tuple(p) for p in s(a)], s(b)
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]; side = lambda r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); src, out = out, []
        for k, c in enumerate(src):
            d = src[k - 1]; x, y = side(d), side(c)
            if (x >= 0) != (y >= 0): t = x / (x - y); out.append((d[0] + (c[0] - d[0]) * t, d[1] + (c[1] - d[1]) * t))
            if y >= 0: out.append(c)
        if len(out) < 3: return 0, None
    return abs(sum(out[k - 1][0] * c[1] - c[0] * out[k - 1][1] for k, c in enumerate(out))) / 2, np.mean(out, 0)

def buried(p, n, T, N):
    """從 p 沿法線看出去，最先碰到的是背面 -> 在實體內部，看不到"""
    d = -(N @ n); k = np.abs(d) > 1e-6; e1, e2, s = T[k, 1] - T[k, 0], T[k, 2] - T[k, 0], p - T[k, 0]; c = np.cross(n, e2); det = (e1 * c).sum(1); det[det == 0] = 1e-20
    u = (s * c).sum(1) / det; q = np.cross(s, e1); v = q @ n / det; t = (e2 * q).sum(1) / det; h = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > GAP * 1.5)
    return bool(h.any()) and d[k][h][t[h].argmin()] < 0

def check(parts):
    names = sorted({p[0] for p in parts}); mats = sorted({(p[1], t) for p in parts for t in set(p[3].tolist())}); mi = {m: i for i, m in enumerate(mats)}
    T = np.concatenate([p[2] for p in parts]); O = np.concatenate([np.full(len(p[2]), names.index(p[0])) for p in parts]); M = np.concatenate([np.array([mi[p[1], t] for t in p[3].tolist()]) for p in parts])
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2; k = A > MIN; k &= N[:, 2] > -A; T, O, M, N, A = T[k], O[k], M[k], N[k], A[k]; N = N / (2 * A[:, None])   # 朝下的面看不到
    D = (N * T.mean(1)).sum(1); key = np.round(N * 200).astype(int); H = GAP * 2; bins = defaultdict(list)
    for i, (a, b, c), d in zip(range(len(D)), key.tolist(), np.floor(D / H).astype(int).tolist()): bins[a, b, c, d].append(i); bins[a, b, c, d + 1].append(i)
    seen, hit = set(), {}
    for I in bins.values():
        I = np.array(I)
        if len(I) < 2 or len(set(M[I].tolist())) < 2: continue
        n = N[I[0]]; u = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); Q = np.stack([T[I] @ u, T[I] @ v], 2); lo, hi = Q.min(1), Q.max(1); o = np.argsort(lo[:, 0]); end = np.searchsorted(lo[o, 0], hi[o, 0])
        for r, i in enumerate(o):
            c = o[r + 1:end[r]]; c = c[(M[I[c]] != M[I[i]]) & (np.abs(D[I[c]] - D[I[i]]) < GAP) & (lo[c, 1] < hi[i, 1]) & (hi[c, 1] > lo[i, 1])]
            for j in c:
                a, b = sorted((int(I[i]), int(I[j])))
                if (a, b) in seen: continue
                seen.add((a, b)); s, w = overlap(Q[i], Q[j])
                if s < MIN: continue
                c3 = T[a][0] + u * (w[0] - T[a][0] @ u) + v * (w[1] - T[a][0] @ v); gap = abs(N[b] @ (c3 - T[b][0]))                  # 坡面上兩面的法線略有不同，要在重疊處量實際距離
                if gap > GAP: continue
                near = (np.abs(T[:, 0] - c3) < 60).all(1)
                h = hit.setdefault((buried(c3, N[a], T[near], N[near]), *sorted(((names[O[a]], *mats[M[a]]), (names[O[b]], *mats[M[b]])))), [0, 0, 0, 0, None, None]); h[0] += s; h[1] += 1; h[2] = max(h[2], gap)
                if s > h[3]: h[3:] = [s, c3.round(2).tolist(), n.round(2).tolist()]
    return hit

def level(L):
    every = [p for f in ('base', 'detail', 'vehicles') for p in load(f'build/{f}.glb')]; pal = json.load(open('../web/public/models/scene.json', encoding='utf8'))['paletteNames']; veh = json.load(open('../web/public/models/vehicles.json', encoding='utf8'))['paletteNames']; bad = hid = 0; lines = []
    nm = lambda k: k[0].split('__')[0] + ':' + ({'flat': pal, 'veh': veh}[k[1]][k[2]] if k[1] in ('flat', 'veh') else k[1]); tag = lambda n: n.endswith(f'__L{L}') or '__L' not in n
    sets = [[p for p in every if not p[0].startswith('I_') and tag(p[0])]] + [[p for p in every if p[0] == n] for n in sorted({p[0] for p in every if p[0].startswith('I_') and p[0].endswith(f'__L{L}')})]      # 固定物件一起比，樣板各自比
    for S in sets:
        for (inner, a, b), h in sorted(check(S).items(), key=lambda t: (t[0][0], -t[1][0])):
            if inner: hid += 1
            else: bad += 1
            if not inner or '-a' in sys.argv: lines.append(f'L{L} {"(內部) " if inner else ""}{nm(a)} × {nm(b)}  {h[0]:.3f} m² {h[1]} 處，距離 {h[2] * 1000:.1f} mm，例 {h[4]} 朝 {h[5]}')
    return lines, bad, hid

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    with Pool(3) as pool: out = pool.map(level, range(3))                                # 三級 LOD 同時檢查
    for lines, *_ in out: print(*lines, sep='\n', end='\n' if lines else '')
    bad, hid = (sum(o[k] for o in out) for k in (1, 2)); print((f'{bad} 組看得到的重疊' if bad else '沒有看得到的重疊') + f'；另有 {hid} 組藏在實體內部'); sys.exit(bad > 0)

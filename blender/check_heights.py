"""用內政部 DSM（含建物與樹木的地表高程，20 m 一點）核對模型的屋頂高度。
用法: python check_heights.py [-a] [名稱…]     讀 build/*.glb、dsm_data.json、terrain_data.json，不需要 Blender；要先跑 2_build_scene.py
- 高度以校門口路心為 0。每個 DSM 點換算回模型座標，往下找屋頂；3 m 見方內模型高低差超過 1.5 m 的是牆邊或女兒牆旁，標「邊」，不列入中位數
- 只有 MUST 裡的建築差太多會失敗（代碼 1）。其他建築點太少，或平面位置是推估、壓縮過的，差異可能來自位置而不是高度，只供參考
- 校園的點只供參考：lib_terrain.real() 是沿著路換算的，在校園裡會偏 8～19 m；校園的平面對位看 check_survey.py
- 看不出屋頂形狀，樹冠遮住的點也分不出來；改高度前要對照照片數樓層。-a 逐點列出"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import lib_terrain as T
from check_overlap import load
MUST = {'Garage': .5, 'Hospital_White': .5, 'Hospital_Ward': .5}      # 已依 DSM 核對過的主屋頂，中位數容許差（公尺）
PICK = ('Building_', 'Campus_', 'Hospital_', 'Garage', 'Landmark_'); SKIP = ('Campus_Stair', 'Campus_Bridge')
FLAT, LOW = 1.5, 3.0                                                            # 邊緣判定；DSM 比地面高不到 LOW 的點沒有打在建物上
def inverse(rx, ry):
    """真實位置 -> 模型座標（lib_terrain.real 的反函數）"""
    x, y = rx, ry
    for _ in range(60):
        a, b = T.real(x, y); x += (rx - a) * .7; y += (ry - b) * .7
        if abs(rx - a) + abs(ry - b) < .02: return x, y
def points(D):
    G = T.D; assert all(D[k] == G[k] for k in ('x0', 'y0', 'step', 'nx', 'ny')), 'DSM 與 DTM 的網格不一致'; out = []
    for j in range(D['ny']):
        for i in range(D['nx']):
            rx, ry = D['x0'] + i * D['step'], D['y0'] + j * D['step']
            if max(abs(rx), abs(ry)) < 330 and (p := inverse(rx, ry)): out.append((*p, D['z'][j][i] - T.BASE, G['z'][j][i] - T.BASE))
    return out
def top(P, x, y):
    """(x, y) 正上方往下看到的第一個面"""
    a, b, c = P[:, 0], P[:, 1], P[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(d) > 1e-9
    with np.errstate(all='ignore'): u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / d
    u, v = np.where(ok, u, -1), np.where(ok, v, -1); h = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); return float((a[h, 2] + u[h] * (b[h, 2] - a[h, 2]) + v[h] * (c[h, 2] - a[h, 2])).max()) if h.any() else None
def main():
    every = '-a' in sys.argv; only = [a for a in sys.argv[1:] if a[0] != '-']; pts = points(json.load(open('dsm_data.json', encoding='utf8'))); B = {}; bad = []
    for f in ('base', 'base2', 'detail', 'detail2', 'detail3'):
        for n, _, P, _ in load(f'build/{f}.glb'):
            n, _, l = n.partition('__L')
            if l in ('', '0') and n.startswith(PICK) and n not in SKIP and (not only or any(o in n for o in only)): B.setdefault(n, []).append(np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1))
    for n in sorted(B):
        P = np.concatenate(B[n]); lo, hi = P.min((0, 1)), P.max((0, 1)); R = []
        for x, y, s, t in pts:
            if not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]): continue
            q = P[(P[..., 0].min(1) <= x + 2) & (P[..., 0].max(1) >= x - 2) & (P[..., 1].min(1) <= y + 2) & (P[..., 1].max(1) >= y - 2)]; L = [top(q, x + a, y + b) for a in (-1.5, 0, 1.5) for b in (-1.5, 0, 1.5)]
            if None in L: continue
            R.append((x, y, L[4], s, '地面' if s - t < LOW else '邊' if max(L) - min(L) > FLAT else ''))
        d = [m - s for _, _, m, s, k in R if not k]
        if not d: print(f'  {n:16} 沒有可用的點'); m = None
        else: m = float(np.median(d)); fail = n in MUST and abs(m) > MUST[n]; fail and bad.append(n); print(f'{"✗" if fail else "✓" if n in MUST else " "} {n:16} 模型比 DSM {"高" if m > 0 else "低"} {abs(m):.1f} m（{len(d)} 點）' + ('' if n in MUST else '　僅供參考'))
        if every: [print(f'      ({x:6.0f},{y:5.0f})  模型 {a:5.1f}  DSM {b:5.1f}  差 {a - b:+5.1f}  {k}') for x, y, a, b, k in R]
    for n in MUST:
        if n not in B and not only: bad.append(n); print(f'✗ {n} 不在模型裡')
    print(f'{len(bad)} 棟的屋頂高度與 DSM 不符' if bad else '核對過的屋頂高度都與 DSM 相符'); return bool(bad)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); sys.exit(main())

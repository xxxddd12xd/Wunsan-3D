"""下載校門周邊的官方三維建物與路燈，裁切後存成 build/survey.json，給 check_survey.py 核對模型。平常不需要重跑，不需要 Blender。
用法: python fetch_survey.py
來源: 內政部國土測繪中心「高雄市建物模型」3D Tiles（非加值型使用，裁切結果不要放進 git 或網頁，所以存在 build/）；
      高雄市政府工務局「公園處路燈資訊(鳥松區)」（政府資料開放授權條款第1版）
座標: 同 terrain_data.json，以校門口路口為原點的公尺值，x 向西、y 向南（尚未拉直）"""
import csv, gzip, io, json, math, os, ssl, struct, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from fetch_terrain import HERE, LAT, LON, tm2
HALF = 400                                                                      # 裁切範圍（公尺），涵蓋模型裡所有建築
TILES = 'https://3dtiles.nlsc.gov.tw/building/tiles3d/4/tileset.json'
LAMPS = 'https://data.kcg.gov.tw/File/directDownload/449a340c-68c4-4113-bbe7-5e4222bc21df'
A, F = 6378137., 1 / 298.257222101; E2 = F * (2 - F); E0, N0 = tm2(LAT, LON)
TLS = ssl.create_default_context(); TLS.verify_flags &= ~ssl.VERIFY_X509_STRICT      # 政府憑證缺少識別欄位，過不了 Python 3.13 新增的格式檢查；憑證鏈與網域照常驗證
def get(u):
    for k in range(5):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40, context=TLS).read(); return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        except OSError:
            if k == 4: raise
            time.sleep(1 + 2 * k)
def local(X):
    """地心座標 (n, 3) -> 本地 x、y、橢球高"""
    x, y, z = X.T; p = np.hypot(x, y); la = np.arctan2(z, p * (1 - E2))
    for _ in range(5): n = A / np.sqrt(1 - E2 * np.sin(la) ** 2); h = p / np.cos(la) - n; la = np.arctan2(z, p * (1 - E2 * n / (n + h)))
    P = np.array([tm2(math.degrees(a), math.degrees(b)) for a, b in zip(la, np.arctan2(y, x))]); return np.stack([E0 - P[:, 0], N0 - P[:, 1], h], 1)
def ecef(la, lo, h):
    la, lo = math.radians(la), math.radians(lo); n = A / math.sqrt(1 - E2 * math.sin(la) ** 2); return np.array([(n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo), (n * (1 - E2) + h) * math.sin(la)])
def leaves(root, base):
    """範圍內最細一級的圖磚"""
    P = ecef(LAT, LON, 40); out = []; R = HALF * 1.42 + 30
    def walk(t, M):
        if 'transform' in t: M = M @ np.array(t['transform'], float).reshape(4, 4).T
        b = t['boundingVolume']
        if 'region' in b:
            w, s, e, n = b['region'][:4]; d = math.radians(HALF / 100000); la, lo = math.radians(LAT), math.radians(LON)
            if lo < w - d or lo > e + d or la < s - d or la > n + d: return
        else:
            v = b.get('box') or b['sphere']; r = np.linalg.norm(np.array(v[3:]).reshape(3, 3), axis=0) if 'box' in b else [v[3]]; c = (M @ np.array([*v[:3], 1.]))[:3]
            if np.linalg.norm(c - P) > math.sqrt(sum(q * q for q in (np.linalg.norm(np.array(v[3:]).reshape(3, 3), axis=1) if 'box' in b else r))) + R: return
        if t.get('children'): [walk(k, M) for k in t['children']]
        elif t.get('content'): out.append((urllib.parse.urljoin(base, t['content'].get('uri') or t['content']['url']), M))
    walk(root, np.eye(4)); return out
def buildings(b, M):
    """一塊圖磚裡的每棟：屬性與朝上的面（屋頂）"""
    n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; m = j['extensions']['EXT_structural_metadata']; t = m['propertyTables'][0]; V = j['bufferViews']; C = {}
    def view(i): v = V[i]; o = v.get('byteOffset', 0); return B[o:o + v['byteLength']]
    for k, p in t['properties'].items():
        raw = view(p['values']); O = np.frombuffer(view(p['stringOffsets']), {'UINT8': 'u1', 'UINT16': '<u2', 'UINT32': '<u4', 'UINT64': '<u8'}[p.get('stringOffsetType', 'UINT32')])[:t['count'] + 1]; C[k] = [raw[a:c].decode('utf8', 'replace') for a, c in zip(O, O[1:])]
    def acc(i):
        a = j['accessors'][i]; v = V[a['bufferView']]; T = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]); w = {'SCALAR': 1, 'VEC3': 3}[a['type']]; s = v.get('byteStride', T.itemsize * w); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.ndarray((a['count'], w), T, B, o, (s, T.itemsize))
    G = {}
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        assert not set(nd) & {'rotation', 'scale', 'matrix'}, nd
        for p in j['meshes'][nd['mesh']]['primitives']:
            X = acc(p['attributes']['POSITION']).astype(float) + nd.get('translation', [0, 0, 0]); X = np.stack([X[:, 0], -X[:, 2], X[:, 1], np.ones(len(X))], 1) @ M.T; L = local(X[:, :3])      # glTF 的 y 向上轉回 z 向上
            I = acc(p['indices']).reshape(-1, 3).astype(int); f = acc(p['attributes']['_FEATURE_ID_0'])[:, 0].astype(int)
            for i in range(t['count']): G.setdefault(i, []).append(L[I[f[I[:, 0]] == i]])
    for i in range(t['count']):
        T = np.concatenate(G[i]) if i in G else np.zeros((0, 3, 3)); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(N, axis=1); roof = T[(l > 1e-6) & (np.abs(N[:, 2]) > .5 * l)]
        if not len(roof): continue
        top = roof[roof[..., 2].mean(1) > (T[..., 2].min() + T[..., 2].max()) / 2]                                   # 底面捨去
        yield {k: C[k][i] for k in C}, top, float(np.ptp(T[..., 2]))
def main():
    L = leaves(json.loads(get(TILES))['root'], TILES); print(len(L), '塊圖磚'); S = {}
    with ThreadPoolExecutor(8) as E:
        D = E.submit(get, LAMPS)
        for (u, M), b in zip(L, E.map(lambda q: get(q[0]), L)):
            for r, T, dz in buildings(b, M):
                if not len(T) or np.abs(T[..., :2].reshape(-1, 2).mean(0)).max() > HALF: continue
                S[r['BUILD_ID']] = dict(id=r['BUILD_ID'], h=float(r['BUILD_H']), dz=round(dz, 2), floors=r['BUILD_NO'], lod=r['MODEL_LOD'], date=r['MDATE'], hsrc=r['H_SOURCE'], hext=r['H_EXTRAC'], roof=np.round(T[..., :2], 2).tolist())
        rows = list(csv.DictReader(io.StringIO(D.result().decode('utf-8-sig')))); P = []
    for r in rows:
        try: e, n = tm2(float(r['緯度N']), float(r['經度E']))
        except ValueError: continue
        x, y = E0 - e, N0 - n
        if max(abs(x), abs(y)) < HALF: P.append(dict(id=r['路燈編號'], x=round(x, 2), y=round(y, 2), h=r['高度'], mat=r['材質'], type=' '.join(r['燈具型式'].split()), date=r['建檔日期'], place=r['實際位置'], photo=[r['近照'], r['遠照']]))
    os.makedirs(HERE + '/build', exist_ok=True); json.dump(dict(source='內政部國土測繪中心三維建物模型（非加值型）；高雄市政府工務局路燈資訊(鳥松區)', fetched=time.strftime('%Y-%m-%d'), buildings=list(S.values()), lamps=P), open(HERE + '/build/survey.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(len(S), '棟建物、', len(P), '支路燈')
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main()

"""把校門周邊的實測高程與道路中心線存成 terrain_data.json（已在 git 內，平常不需要重跑）。
用法: python fetch_terrain.py [--zip 高雄市20MDEM.zip] [--osm overpass.json]     沒有給檔案就自動下載（約 44 MB）
      python fetch_terrain.py --dsm [--zip 高雄市20MDSM.zip]     改抓數值地表模型（含建物與樹木），存成 dsm_data.json，給 check_heights.py 核對屋頂高度
來源: 內政部「2025年版全臺灣20公尺網格數值地形模型DTM資料」、「2026年版…DSM資料」(政府資料開放授權條款第1版)；道路 © OpenStreetMap contributors (ODbL)
座標: 以校門口路口為原點的公尺值，x 向西、y 向南（與模型同向，尚未拉直）"""
import sys, os, io, csv, json, math, zipfile, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); LAT, LON, HALF = 22.64867, 120.35351, 640
INDEX = 'https://opdadm.moi.gov.tw/api/v1/no-auth/resource/api/dataset/A964612F-0D64-4C81-BFE5-6C1F2BA61DED/resource/A0B94F67-8ADF-48A1-8DF0-C60719AD2B28/download'
INDEX_DSM = 'https://opdadm.moi.gov.tw/api/v1/no-auth/resource/api/dataset/BEE1800A-0CFB-47D2-A118-3186C482393F/resource/BFA411F6-ADDF-48B2-A4B7-6C942B6239DA/download'
WAYS = {'park_w': [-826433518, -826433519, -131901418], 'park_e': [310315452], 'north': [-200922102], 'dapi_w': [-243921556], 'dapi_e': [310315453], 'zheng': [-207462324], 'binshan': [-207462328], 'canal': [-586093869]}      # 負號：反向
def get(u, data=None): return urllib.request.urlopen(urllib.request.Request(u, data, {'User-Agent': 'Mozilla/5.0'}), timeout=180).read()
def tm2(la, lo):
    """經緯度 -> TWD97 二度分帶 (中央經線 121)"""
    a, f, k = 6378137., 1 / 298.257222101, .9999; e = f * (2 - f); ep = e / (1 - e); p = math.radians(la); N = a / math.sqrt(1 - e * math.sin(p) ** 2); T = math.tan(p) ** 2; C = ep * math.cos(p) ** 2; A = math.radians(lo - 121) * math.cos(p)
    M = a * ((1 - e / 4 - 3 * e * e / 64 - 5 * e ** 3 / 256) * p - (3 * e / 8 + 3 * e * e / 32 + 45 * e ** 3 / 1024) * math.sin(2 * p) + (15 * e * e / 256 + 45 * e ** 3 / 1024) * math.sin(4 * p) - 35 * e ** 3 / 3072 * math.sin(6 * p))
    return 250000 + k * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep) * A ** 5 / 120), k * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24))
def arg(n): return open(sys.argv[sys.argv.index(n) + 1], 'rb').read() if n in sys.argv else None
def grid(index):
    """下載（或讀 --zip）高雄市的 20 m 網格，裁出校門周邊 HALF 公尺"""
    z = arg('--zip')
    if z is None:
        u = next(next(c for c in r if c.startswith('http')) for r in csv.reader(io.StringIO(get(index).decode('utf-8-sig'))) if '高雄' in r[0]); s, h = u.split('://'); assert urllib.parse.urlsplit(u).hostname.endswith('.tgos.tw'), u; z = get(s + '://' + urllib.parse.quote(h, safe='/:'))
    E0, N0 = tm2(LAT, LON); P = {}; Z = zipfile.ZipFile(io.BytesIO(z))
    for n in Z.namelist():
        if not n.endswith('.grd'): continue
        with Z.open(n) as f: f.readline(); e, m, _ = map(float, f.readline().split()[:3])
        if abs(e - E0) > 6000 or abs(m - N0) > 6000: continue                       # 一幅約 2.6 km
        v = list(map(float, Z.read(n).split()))
        for e, m, q in zip(v[::3], v[1::3], v[2::3]):
            if abs(e - E0) < HALF and abs(m - N0) < HALF: P[round(e), round(m)] = q
    X, Y = sorted({k[0] for k in P}, reverse=True), sorted({k[1] for k in P}, reverse=True); assert len(X) * len(Y) == len(P), '網格有缺'
    return E0, N0, dict(x0=round(E0 - X[0], 2), y0=round(N0 - Y[0], 2), step=20, nx=len(X), ny=len(Y), z=[[P[x, y] for x in X] for y in Y])
def save(name, **d): json.dump(d, open(f'{HERE}/{name}', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(name, d['nx'], 'x', d['ny'], '點')
def main():
    if '--dsm' in sys.argv: save('dsm_data.json', source='內政部 2026年版20公尺網格DSM (TWD97/TWVD2001, 光達 2024)', **grid(INDEX_DSM)[2]); return
    E0, N0, D = grid(INDEX)
    o = arg('--osm') or get('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': f'[out:json];way(id:{",".join(str(abs(i)) for w in WAYS.values() for i in w)});out geom;'}).encode())
    G = {e['id']: [tm2(p['lat'], p['lon']) for p in e['geometry']] for e in json.loads(o)['elements'] if e['type'] == 'way'}; R = {}
    for k, ids in WAYS.items():
        L = [q for i in ids for q in (G[abs(i)][::-1] if i < 0 else G[i])]; L = [q for a, q in zip([None] + L, L) if q != a]; R[k] = [[round(E0 - e, 1), round(N0 - n, 1)] for e, n in L]
    save('terrain_data.json', source='內政部 2025年版20公尺網格DTM (TWD97/TWVD2001, 光達 2024)；道路 © OpenStreetMap contributors', **D, roads=R); print({k: len(v) for k, v in R.items()})
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main()

"""模型規範檢查 (規則在 model_spec.json，說明在 MODEL_SPEC.md)。用法：python check_models.py [-a 列出全部]
 1. 每種物件都要登記類別、對照的參考照片；類別訂有 L0/L1/L2 最低面數，低於就失敗
 2. 只用色票上色的物件，色票一定要有表面細節參數 (顆粒／刮痕／灰塵／纖維)，不准純單色
 3. 色票與貼圖的顏色直接從參考照片取樣比對：有彩度的比色相，無彩度的比彩度"""
import sys, os, json, struct, re, fnmatch, colorsys
import numpy as np; from PIL import Image
sys.stdout.reconfigure(encoding='utf8'); H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); ALL = '-a' in sys.argv; err, warn = [], []
spec = json.load(open(H + '/model_spec.json', encoding='utf8')); CL, TY = spec['classes'], spec['types']
def glb(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def entry(n): return TY.get(n) or next((v for k, v in TY.items() if '*' in k and fnmatch.fnmatchcase(n, k)), None)
# ---------- 1. 面數：讀網頁實際載入的檔案 ----------
tri = {}
for f in ('base', 'base2', 'detail', 'detail2', 'detail3', 'vehicles', 'props', 'birds'):
    j, _ = glb(f'{R}/web/public/models/{f}.glb')
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        a = re.fullmatch(r'(?:I_)?(.+?)(?:__L(\d))?', nd['name']); t = tri.setdefault(a[1], [0, 0, 0]); t[int(a[2] or 0)] += sum(j['accessors'][p.get('indices', p['attributes']['POSITION'])]['count'] // 3 for p in j['meshes'][nd['mesh']]['primitives'])
for c in json.load(open(f'{R}/web/public/models/scene.json', encoding='utf8'))['cloths']: tri['Cloth_' + c['kind']] = [c['nx'] * c['ny'] * 2, 0, 0]      # 旗面由網頁端產生
rows = []
for n, t in sorted(tri.items(), key=lambda x: -x[1][0]):
    e = entry(n)
    if not e: err.append(f'{n}：未登記。請在 model_spec.json 的 types 填類別與參考照片'); continue
    if e['class'] not in CL: err.append(f'{n}：沒有「{e["class"]}」這個類別'); continue
    if e['class'] == 'simple' and not e.get('why'): err.append(f'{n}：simple 類別必須寫 why')
    if not e.get('ref') or not os.path.exists(f'{R}/{e["ref"]}'): err.append(f'{n}：找不到參考照片 {e.get("ref")}')
    low = [f'L{i} {t[i]:,} < {m:,}' if t[i] else f'缺 L{i}' for i, m in enumerate(CL[e['class']]['min']) if m and t[i] < m]; rows.append((n, e['class'], t, low))
    if low: err.append(f'{n}（{e["class"]}）面數不足：' + '、'.join(low))
for k in TY:
    if not any(fnmatch.fnmatchcase(n, k) for n in tri): warn.append(f'{k}：規範有登記，但場景裡沒有這個物件')
if ALL:
    for n, c, t, low in rows: print(f'{"✗" if low else "✓"} {n:16}{c:15}' + ''.join(f'{v:>9,}' for v in t) + '   下限 ' + ' / '.join(f'{m:,}' if m else '—' for m in CL[c]['min']))
# ---------- 2. 色票的表面細節 ----------
src = open(R + '/web/src/materials.js', encoding='utf8').read(); src = src[src.index('const SURFACE'):]; src = src[:src.index('\n];')]
SURF = [(re.compile(a), [float(v) for v in b.split(',')]) for a, b in re.findall(r'\[/(.+?)/, ([\d., ]+)\]', src)]; assert len(SURF) > 5, 'materials.js 的 SURFACE 表格式變了'
def surf(n): return next((v for r, v in SURF if r.search(n)), None)
pal = {}; used = {}; NP = 256                                                                # 色票寬度，同 lib_mesh.py 的 NPAL
for f, key in (('scene', 'flat'), ('vehicles', 'veh')):
    j = json.load(open(f'{R}/web/public/models/{f}.json', encoding='utf8')); pal[key] = dict(zip(j['paletteNames'], j['palette']))
if os.path.exists(H + '/build/detail.glb'):                                      # 未壓縮的中間檔才讀得到 UV
    for f, key in (('base', 'flat'), ('base2', 'flat'), ('detail', 'flat'), ('detail2', 'flat'), ('detail3', 'flat'), ('vehicles', 'veh')):
        j, b = glb(f'{H}/build/{f}.glb'); names = list(pal[key])
        for nd in j['nodes']:
            if 'mesh' not in nd: continue
            for p in j['meshes'][nd['mesh']]['primitives']:
                if j['materials'][p['material']]['name'] != key: continue
                a = j['accessors'][p['attributes']['TEXCOORD_0']]; v = j['bufferViews'][a['bufferView']]; uv = np.frombuffer(b, np.float32, a['count'] * 2, v.get('byteOffset', 0) + a.get('byteOffset', 0))[::2]
                for i in np.unique((uv * (NP if key == 'flat' else 64)).astype(int)): used.setdefault((key, names[i]), set()).add(re.sub(r'^I_|__L\d$', '', nd['name']))
else: warn.append('blender/build 沒有中間檔，略過「哪些物件用了哪些色票」；先跑 2_build_scene.py')
for (key, n), who in sorted(used.items()):
    s = surf(n)
    if s is None or sum(s) == 0: err.append(f'色票 {n} 沒有表面細節 (SURFACE)，用在：' + '、'.join(sorted(who)[:4]))
# ---------- 3. 顏色對照參考照片 ----------
hsv = lambda c: (lambda h, s, v: (h * 360, s, v))(*colorsys.rgb_to_hsv(*(float(x) / 255 for x in c))); dh = lambda a, b: abs((a - b + 180) % 360 - 180); srgb = lambda c: [255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) for x in c[:3]]
def photo(c): return np.median(np.asarray(Image.open(f'{R}/{c["ref"]}').convert('RGB').crop(c['box'])).reshape(-1, 3), 0)
for c in spec['colors']:
    p = pal['flat'].get(c['name']) or pal['veh'].get(c['name'])
    if not p: err.append(f'顏色 {c["name"]}：色票不存在'); continue
    m, q = srgb(p), photo(c); a, b = hsv(m), hsv(q); d = dh(a[0], b[0]); bad = d > 25 if b[1] > .25 else a[1] > .35 or (b[1] > .12 and d > 45)          # 照片受光影影響，明度只供參考
    if ALL or bad: print(f'{"✗" if bad else "✓"} 顏色 {c["name"]:12}{c["what"]}  模型 {[round(x) for x in m]}  照片 {[round(x) for x in q]}  色相差 {d:.0f}°')
    if bad: err.append(f'顏色 {c["name"]}（{c["what"]}）與照片不符，色相差 {d:.0f}°')
for c in spec['textures']:
    f = f'{H}/textures/{c["file"]}'
    if not os.path.exists(f): warn.append(f'{c["file"]} 尚未產生，略過比對'); continue
    q = photo(c); b = hsv(q); im = np.asarray(Image.open(f).convert('RGB').resize((512, 512)).convert('HSV')).reshape(-1, 3).astype(float); hit = (np.abs((im[:, 0] / 256 * 360 - b[0] + 180) % 360 - 180) < 15) & (im[:, 1] > 255 * b[1] * .6); share = hit.mean(); bad = share < .004
    if ALL or bad: print(f'{"✗" if bad else "✓"} 貼圖 {c["file"]:12}{c["what"]}  照片 {[round(x) for x in q]}  貼圖中同色相佔 {share:.1%}')
    if bad: err.append(f'貼圖 {c["file"]} 找不到「{c["what"]}」的顏色')
for w in warn: print('提醒：' + w)
for e in err: print('✗ ' + e)
print(f'{len(tri)} 種物件、{len(used)} 組色票、{len(spec["colors"]) + len(spec["textures"])} 個照片顏色：' + (f'{len(err)} 項不合規範' if err else '全部符合規範')); sys.exit(bool(err))

"""下載 Poly Haven 的 CC0 掃描素材到 blender/assets（已存在就略過）。用法: python 0_fetch_assets.py"""
import os, json, urllib.request, concurrent.futures as cf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'); os.makedirs(OUT, exist_ok=True)
TEX = 'asphalt_04 asphalt_02 pavement_03 concrete_wall_008 concrete_wall_006 dirty_concrete concrete_wall_003 painted_plaster_wall beige_wall_001 japanese_camphor_bark bark_platanus palm_tree_bark brown_mud_leaves_01 leafy_grass granite_tile_03'.split()
SKY = 'kloofendal_48d_partly_cloudy_puresky kloppenheim_06_puresky qwantani_dusk_2_puresky qwantani_night_puresky'.split()
MODEL = 'covered_car exterior_aircon_unit water_manhole_cover utility_box_01'.split()
LEAF = 'jacaranda_tree searsia_lucida shrub_04 pachira_aquatica_01 grass_bermuda_01 fern_02'.split()     # 只取葉片貼圖，樹形由 2_build_scene.py 產生
def get(url, tries=4):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=20).read()
        except OSError:
            if k == tries - 1: raise
jobs = []
def files(i): return json.loads(get(f'https://api.polyhaven.com/files/{i}'))
def add(i, kind):
    f = files(i); r = []
    if kind == 't':
        for k, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm'), ('Displacement', 'disp')):
            if k in f: r.append((f[k]['2k']['jpg']['url'], f'{OUT}/{i}/{n}.jpg'))
            else: print('缺', i, k, list(f))
    elif kind == 'l':
        for a, b, n, e in (('Diffuse','leaves_diff','diff','jpg'), ('nor_gl','leaves_nor_gl','nor','jpg'), ('Alpha','leaves_alpha','alpha','png')): r.append((f[a if a in f else b]['2k'][e]['url'], f'{OUT}/leaf/{i}_{n}.{e}'))
    elif kind == 's': r.append((f['hdri']['4k']['hdr']['url'], f'{OUT}/sky/{i}.hdr'))
    else:
        g = f['gltf']['1k']['gltf']; r.append((g['url'], f'{OUT}/{i}/{i}.gltf')); r += [(v['url'], f'{OUT}/{i}/{p}') for p, v in g['include'].items()]
    return r
def dl(j):
    u, p = j
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); d = get(u); open(p, 'wb').write(d)
    return os.path.getsize(p)
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(lambda a: add(*a), [(i, 't') for i in TEX] + [(i, 's') for i in SKY] + [(i, 'm') for i in MODEL] + [(i, 'l') for i in LEAF]): jobs += r
    print(len(jobs), '個檔案', sum(ex.map(dl, jobs)) // 2**20, 'MB')
open(OUT + '/LICENSE.txt', 'w', encoding='utf8').write('以下素材來自 https://polyhaven.com ，授權 CC0（可自由使用，無須標註）：\n' + '\n'.join(TEX + SKY + MODEL + LEAF) + '\n')

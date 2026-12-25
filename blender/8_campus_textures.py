"""校園內部的貼圖：紅陶瓦、白色小磚、球網、草皮枯斑，以及活動中心的布條與告示。用法: python 8_campus_textures.py
要先跑過 1_make_textures.py（紅陶瓦與白磚由琉璃瓦、粉紅磚換色而來，法線與粗糙度沿用）
輸出 textures/roof_clay、tile_white、sign_c、net、decals_field 與 campus_signs.json"""
import json, os, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); FD = 'C:/Windows/Fonts/'; HEI, KAI = FD + 'msjhbd.ttc', FD + 'kaiu.ttf'
rng = np.random.default_rng(12); random.seed(12); SS = 2

# ============ 換色：保留原貼圖的逐片色差與污漬 ============
def recolor(src, dst, col, k, floor=0.):
    """以原圖亮度調變新底色；k 為對比，floor 讓髒污處不會全黑"""
    a = np.asarray(Image.open(f'{OUT}/{src}.jpg').convert('RGB'), float) / 255; l = a @ [.3, .59, .11]; l = l / np.median(l); m = np.clip(1 + (l - 1) * k, floor, 1.45)[..., None]
    Image.fromarray((np.clip(np.array(col) / 255 * m, 0, 1) * 255).astype('uint8')).save(f'{OUT}/{dst}.jpg', quality=90)
    for s in ('_n', '_arm'): shutil.copyfile(f'{OUT}/{src}{s}.jpg', f'{OUT}/{dst}{s}.jpg')
recolor('roof_green', 'roof_clay', (206, 96, 66), .62, .45)                      # 門廊與北側小樓的紅陶瓦（「文山學生活動中心」）
recolor('tile_pink', 'tile_white', (206, 204, 198), .85, .4)                     # 花台外牆的白色小磚

recolor('roof_green', 'roof_slate', (88, 112, 100), .62, .45)                    # 教學大樓的灰綠瓦（「操場空拍1」）
recolor('white_wall', 'wall_white', (212, 207, 200), .42, .55)                   # 教學大樓白牆
recolor('white_wall', 'wall_cream', (206, 190, 160), .42, .55)                   # 其他校舍的奶油色外牆
recolor('tile_teal', 'tile_gym', (116, 148, 146), .60, .45)                     # 活動中心外牆的青綠小磚（「花壇後方…」日照面）
recolor('brick_red', 'brick_gym', (146, 82, 64), .75, .4)                       # 活動中心的紅磚
recolor('tile_teal', 'tile_ochre', (214, 152, 84), .50, .5)                    # 教學大樓南側附屬樓的土黃磁磚（「操場空拍3」）
recolor('concrete', 'wall_grey', (166, 165, 160), .55, .5)                       # 門廊端塊、鋪面的淺色混凝土
recolor('grass', 'grass_field', (92, 112, 48), .95, .3)                          # 操場草皮，比路邊草地翠綠

# ============ 球網：線條寬度依格距縮放，遠看由 mipmap 自動變淡 ============
n = 256; a = np.zeros((n, n)); y, x = np.mgrid[0:n, 0:n]; g = n // 4; d = np.minimum(np.minimum(x % g, g - x % g), np.minimum(y % g, g - y % g)); a = np.clip(1.9 - d * .62, 0, 1)
Image.fromarray(np.dstack([np.full((n, n, 3), 226), a * 255]).astype('uint8'), 'RGBA').save(f'{OUT}/net.png')

# ============ 草皮枯斑（「田徑場全景」球門與中場磨損處），2x2 圖集 ============
def noise(n, c):
    g = rng.random((c, c)); t = np.arange(n) * c / n; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % c; a = g[i][:, i] * (1 - f) + g[i][:, j] * f; b = g[j][:, i] * (1 - f) + g[j][:, j] * f; return a * (1 - f[:, None]) + b * f[:, None]
fbm = lambda n, c, o=6: sum(noise(n, c * 2 ** k) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
m = 512; A = np.zeros((m * 2, m * 2, 4)); yy, xx = np.mgrid[-1:1:m * 1j, -1:1:m * 1j]
for k in range(4):
    r = np.hypot(xx, yy * (1.0 + .25 * (k % 2))); f = np.clip((1 - r) * 1.5 + (fbm(m, 4) - .5) * 2.6 - .25, 0, 1); f *= np.clip((1 - np.maximum(abs(xx), abs(yy))) * 8, 0, 1); s = fbm(m, 8)[..., None]
    blades = rng.random((m, m)); f = f * (.55 + .45 * (blades > .35)); c = np.array([168, 156, 104]) * (.78 + .4 * s) + rng.normal(0, 7, (m, m, 1)); i, j = divmod(k, 2); A[i * m:(i + 1) * m, j * m:(j + 1) * m] = np.dstack([c, f * 215])
Image.fromarray(np.clip(A, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/decals_field.png')

# ============ 布條與告示 ============
N = 2048; UV = {}; sheet = Image.new('RGB', (N, N), (120, 120, 120)); cur = [0, 0, 0]
class Cell:
    def __init__(s, w, h, bg): s.w, s.h = w, h; s.im = Image.new('RGB', (w * SS, h * SS), bg); s.d = ImageDraw.Draw(s.im)
    def rect(s, x0, y0, x1, y1, c=None, r=0, line=None, lw=1): s.d.rounded_rectangle([v * SS for v in (x0, y0, x1, y1)], r * SS, fill=c, outline=line, width=int(lw * SS))
    def poly(s, p, c): s.d.polygon([(a * SS, b * SS) for a, b in p], fill=c)
    def dot(s, x, y, r, c): s.d.ellipse([v * SS for v in (x - r, y - r, x + r, y + r)], fill=c)
    def text(s, x, y, t, size, c, font=HEI, a='mm', edge=None, ew=0): s.d.text((x * SS, y * SS), t, c, ImageFont.truetype(font, int(size * SS)), anchor=a, stroke_width=int(ew * SS), stroke_fill=edge)
def add(key, c):
    if cur[0] + c.w > N: cur[0] = 0; cur[1] += cur[2] + 6; cur[2] = 0
    assert cur[1] + c.h <= N, key; sheet.paste(c.im.resize((c.w, c.h), Image.LANCZOS), (cur[0], cur[1])); e = .75
    UV[key] = ['sign_c', (cur[0] + e) / N, 1 - (cur[1] + c.h - e) / N, (cur[0] + c.w - e) / N, 1 - (cur[1] + e) / N]; cur[0] += c.w + 6; cur[2] = max(cur[2], c.h)

W, Hh = 1100, 520; c = Cell(W, Hh, 0)                                             # 平台外牆的賀布條 3.8 x 1.8 m。人物只畫成剪影
t = np.linspace(0, 1, Hh * SS)[:, None]; u = np.linspace(0, 1, W * SS)[None]; k = np.clip(t * 1.25 - .28 + .16 * np.sin(u * 5 + 1), 0, 1)[..., None]; c.im = Image.fromarray((np.array([250, 246, 232]) * (1 - k) + np.array([246, 158, 24]) * k).astype('uint8')); c.d = ImageDraw.Draw(c.im)
for i in range(5): c.d.arc([(560 + i * 40) * SS, (-120 + i * 30) * SS, (1240 + i * 20) * SS, (420 + i * 34) * SS], 100, 300, fill=(250, 206, 70), width=9 * SS)
c.text(150, 118, '文山之光', 76, (60, 52, 50), KAI); c.text(520, 104, '許淑淨', 138, (34, 32, 36), HEI, edge=(255, 255, 255), ew=5)
c.text(110, 268, '20', 104, (222, 50, 150), HEI, edge=(255, 240, 250), ew=4); c.text(110, 386, '12', 104, (222, 50, 150), HEI, edge=(255, 240, 250), ew=4); c.text(470, 270, '2012倫敦奧運', 78, (214, 50, 140), HEI, edge=(255, 255, 255), ew=4)
c.text(360, 408, '舉重', 88, (44, 40, 44), HEI, edge=(255, 255, 255), ew=4); c.text(590, 408, '銀牌', 100, (226, 226, 232), HEI, edge=(120, 100, 60), ew=5)
c.dot(905, 176, 48, (74, 50, 44)); c.poly([(850, 235), (962, 235), (990, 330), (985, 520), (830, 520), (822, 330)], (74, 50, 44)); c.poly([(850, 240), (770, 90), (800, 76), (880, 214)], (74, 50, 44)); c.poly([(950, 240), (1040, 96), (1066, 114), (985, 270)], (74, 50, 44)); c.rect(690, 64, 1096, 80, (120, 120, 126), 6)
for x in (700, 724, 1064, 1088): c.rect(x - 9, 14, x + 9, 130, (190, 40, 50), 5)
add('banner_2012', c)

c = Cell(1100, 84, (172, 26, 40)); c.rect(6, 6, 1093, 77, None, 0, (232, 200, 190), 2); c.text(550, 42, '高雄市立文山高級中學　學生活動中心', 50, (244, 240, 236), HEI); add('stage_banner', c)
for i, (bg, fg, ln, t) in enumerate((((40, 96, 170), (246, 246, 240), (250, 210, 60), '團結'), ((236, 236, 230), (40, 110, 80), (220, 70, 60), '文山'), ((34, 130, 104), (250, 236, 120), (240, 240, 236), '必勝'), ((60, 170, 190), (30, 40, 70), (240, 120, 160), '活力'))):
    c = Cell(240, 330, bg)                                                        # 看台欄杆上的班旗，照片看不清字，內容為示意
    for q in range(26): x, y, r = random.uniform(0, 240), random.uniform(0, 330), random.uniform(5, 26); c.dot(x, y, r, tuple(int(v * random.uniform(.75, 1.2)) if v * 1.2 < 255 else v for v in random.choice((bg, ln))))
    c.rect(26, 96, 214, 234, bg, 24, ln, 6); c.text(120, 164, t, 82, fg, HEI, edge=ln, ew=2); add(f'flag{i}', c)
c = Cell(300, 420, (52, 92, 172))                                                 # 門廊佈告欄海報
c.rect(16, 16, 284, 404, (236, 238, 240)); c.rect(28, 28, 272, 130, (60, 116, 190)); c.text(150, 78, '活動公告', 50, (250, 250, 246))
for i in range(4): x, y = 32 + i % 2 * 120, 144 + i // 2 * 126; c.rect(x, y, x + 112, y + 116, random.choice([(246, 214, 110), (190, 214, 236), (240, 196, 180), (200, 226, 190)])); [c.rect(x + 10, y + 14 + r * 14, x + random.randint(50, 100), y + 20 + r * 14, (110, 116, 130)) for r in range(6)]
add('poster', c)
c = Cell(150, 200, (244, 243, 238)); c.text(75, 30, '場地規則', 24, (60, 60, 66)); [c.rect(16, 54 + r * 13, random.randint(80, 134), 59 + r * 13, (150, 150, 156)) for r in range(10)]; add('rules', c)
c = Cell(300, 110, (240, 244, 240)); c.text(150, 54, '出口 EXIT', 50, (20, 140, 84)); c.rect(3, 3, 296, 106, None, 6, (20, 140, 84), 5); add('exit', c)
c = Cell(110, 110, (196, 30, 34)); c.text(55, 38, '消防栓', 28, (246, 244, 240)); c.dot(55, 76, 18, (240, 236, 230)); add('hydrant', c)
c = Cell(520, 300, (26, 30, 34)); c.rect(5, 5, 514, 294, None, 8, (150, 154, 158), 6)      # 計分板
for i, (x, t_, v) in enumerate(((120, '主隊', '00'), (400, '客隊', '00'))): c.text(x, 52, t_, 38, (236, 236, 230)); c.rect(x - 80, 92, x + 80, 204, (8, 8, 10), 6); c.text(x, 148, v, 96, (230, 50, 30))
c.rect(214, 120, 306, 176, (8, 8, 10), 5); c.text(260, 148, '00:00', 30, (240, 170, 30)); c.text(260, 250, '節　數　　犯　規', 26, (200, 200, 196)); add('score', c)
sheet.save(f'{OUT}/sign_c.jpg', quality=93); json.dump(UV, open(f'{OUT}/campus_signs.json', 'w')); print('sign_c 使用高度', cur[1] + cur[2], list(UV))

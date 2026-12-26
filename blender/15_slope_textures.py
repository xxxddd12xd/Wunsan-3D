"""圖書資訊大樓前往高年級大樓坡道的貼圖。用法: python 15_slope_textures.py
顏色取樣自「操場旁柏油路」「高年級大樓1～3」「排球場」；圖案重新繪製，照片本身不進貼圖
輸出 textures/wall_stain（跑道旁斑駁的擋土牆，5.12 x 2.56 m，上緣就是牆頂）、tile_tower（圓塔樓外牆小磚）、tile_plaza（廣場白磚）、tile_rose（廣場的粉紅／深灰磚）、tile_brown（圓筒、簷帶與門廊的褐色小磚）、
decals_slope（塗鴉、落葉泥沙）、sign_d 與 slope_signs.json"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); FD = 'C:/Windows/Fonts/'; HEI = FD + 'msjhbd.ttc'; rng = np.random.default_rng(15); random.seed(15)
def noise(w, h, a, b):
    """可左右、上下接續的亂數雲；a x b 格"""
    g = np.pad(rng.random((b, a)), 3, mode='wrap'); sx, sy = w // a, h // b; im = Image.fromarray((g * 255).astype('uint8')).resize((sx * (a + 6), sy * (b + 6)), Image.BICUBIC).crop((3 * sx, 3 * sy, 3 * sx + sx * a, 3 * sy + sy * b)); return np.asarray(im.resize((w, h)), float) / 255
def fbm(w, h, a, b, o): return sum(noise(w, h, min(w, a * 2 ** k), min(h, b * 2 ** k)) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(name, col, h, rough, k=1., ao=None):
    """h：高度（公厘），k：法線強度"""
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * k, gy * k, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); f = lambda a: np.clip(a, 0, 255).astype('uint8')
    Image.fromarray(f(col)).save(f'{OUT}/{name}.jpg', quality=92); Image.fromarray(f(N * 127.5 + 127.5)).save(f'{OUT}/{name}_n.jpg', quality=92); Image.fromarray(f(np.dstack([(np.ones_like(h) if ao is None else ao) * 255, rough * 255, h * 0]))).save(f'{OUT}/{name}_arm.jpg', quality=90); print(name, col.reshape(-1, 3).mean(0).round())
C = lambda *c: np.array(c, float)

# ============ 斑駁擋土牆：淡黃舊漆、由牆頂流下的黑色水漬、剝落見底的灰色水泥 ============
w, h = 2048, 1024; y = np.linspace(0, 1, h)[:, None]; big, mid, fine = fbm(w, h, 4, 2, 5), fbm(w, h, 16, 8, 5), fbm(w, h, 128, 64, 3)
col = C(204, 203, 172) * (.86 + .26 * big)[..., None] * (.93 + .14 * fine)[..., None]; hgt = fine * .9 + mid * 1.2
form = np.exp(-((np.linspace(0, 1, h)[:, None] * 2.56 % .90 - .45) / .010) ** 2) * (.4 + .6 * mid); col *= (1 - .16 * form)[..., None]; hgt -= form * 1.3                         # 模板接縫
peel = ss(.52, .60, mid * .62 + big * .38 + .10 * (y - .35)); grey = C(136, 134, 124) * (.80 + .36 * fine)[..., None]; col = col * (1 - peel[..., None] * .82) + grey * peel[..., None] * .82; hgt -= peel * 1.6
run = np.zeros((h, w)); x = np.arange(w)
for _ in range(330):                                                              # 水漬：寬窄、長短不一，邊緣由雜訊咬碎
    c, wd, ln = rng.random() * w, rng.uniform(2.5, 26) * rng.random() ** .4 + 2, rng.uniform(.10, 1.0) ** 1.25; d = np.abs((x - c + w / 2) % w - w / 2) / wd; a = np.exp(-d ** 2) * np.clip((ln - y) / (ln * .55 + .02), 0, 1) ** .8; run = np.maximum(run, a * rng.uniform(.45, 1))
run = ss(.30, .80, run * (.50 + .95 * noise(w, h, 256, 16)) * (.62 + .72 * mid)); lip = ss(.10, 0, y + (mid - .5) * .16); foot = ss(.80, 1.02, y + (mid - .5) * .30); dark = np.clip(run * .86 + lip * .85, 0, .93)[..., None]
col = col * (1 - dark) + C(52, 50, 41) * (.72 + .6 * fine)[..., None] * dark; col = col * (1 - foot[..., None] * .55) + C(84, 82, 60) * foot[..., None] * .55
moss = ss(.60, .72, big * .5 + noise(w, h, 32, 16) * .5)[..., None] * .35; col = col * (1 - moss) + C(96, 100, 64) * moss
for _ in range(9):                                                                # 裂縫
    px, py = rng.random() * w, rng.random() * h * .5; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); a = rng.uniform(1.1, 2.0)
    for _ in range(rng.integers(18, 50)): qx, qy = px + math.cos(a) * 14, py + math.sin(a) * 14; d.line([(px, py), (qx, qy)], fill=255, width=2); px, py, a = qx, qy, a + rng.uniform(-.45, .45) + (1.5 - a) * .1
    m = np.asarray(im, float) / 255; col *= (1 - m * .7)[..., None]; hgt -= m * 2
save('wall_stain', col, hgt, .82 + .12 * fine, .9)

# ============ 小磚：k 欄 x r 列；gap 單位為磚寬的比例 ============
def tiles(name, n, k, r, base, joint, gap, var, bev=3., dirt=.22, tint=None):
    y, x = np.mgrid[0:n, 0:n]; fx, fy = (x + .5) / n * k, (y + .5) / n * r; i, j = fx.astype(int), fy.astype(int); px, py = n / k, n / r; d = np.minimum(np.minimum(fx - i, 1 - fx + i) * px, np.minimum(fy - j, 1 - fy + j) * py); g = gap * px / 2
    m = np.clip((d - g) / 1.6, 0, 1); b = np.clip((d - g) / bev, 0, 1); rnd, rn2 = rng.random((r, k))[j, i], rng.random((r, k))[j, i]; g1, g2 = fbm(n, n, 4, 4, 4), fbm(n, n, 64, 64, 3); B = base(i, j) if callable(base) else C(*base)
    c = B * (1 - var / 2 + var * rnd)[..., None] * (1 + (rn2[..., None] - .5) * C(.03, 0, -.04)) * (.90 + .14 * g1 + .08 * g2)[..., None]; q = ss(.54, .78, g1 * .6 + g2 * .4)[..., None] * dirt; c = c * (1 - q) + C(110, 106, 92) * q; c = c * m[..., None] + C(*joint) * (.78 + .4 * g2)[..., None] * (1 - m[..., None])
    save(name, c, b * 5 + rnd * .9 + g2 * .5, np.where(m > .5, .36 + .22 * g2 + .1 * rn2, .9), .5, .6 + .4 * m)
tiles('tile_tower', 2048, 20, 40, (216, 208, 190), (160, 152, 136), .045, .06)               # 2 m 見方：10 x 5 公分
tiles('tile_plaza', 2048, 16, 16, (198, 198, 197), (82, 80, 76), .075, .10, dirt=.40)          # 2.4 m 見方：15 公分方磚，深色寬縫
tiles('tile_rose', 1024, 16, 16, lambda i, j: np.where((i < 8)[..., None], C(178, 126, 130), C(108, 110, 118)), (74, 70, 68), .075, .14, dirt=.30)      # 左半粉紅、右半深灰

# ============ 貼花：2x2 格。塗鴉佔上排，下排是沿牆腳與路邊堆積的落葉泥沙、踩踏的黃土 ============
n = 1024; im = Image.new('RGBA', (n, n // 2), (186, 206, 226, 0)); d = ImageDraw.Draw(im)
def stroke(P, wd, c):
    for a, b in zip(P, P[1:]): d.line([a, b], fill=c, width=wd); d.ellipse([b[0] - wd / 2, b[1] - wd / 2, b[0] + wd / 2, b[1] + wd / 2], fill=c)
for _ in range(58):                                                               # 噴漆：成團的弧線，內容無法辨認
    cx, cy, r = rng.normal(500, 190), rng.normal(256, 74), rng.uniform(24, 110); a0, a1 = rng.uniform(0, 6.28), rng.uniform(1.2, 4.6); P = [(cx + r * 1.2 * math.cos(a0 + a1 * t / 20), cy + r * .8 * math.sin(a0 + a1 * t / 20)) for t in range(21)]; stroke(P, int(rng.uniform(9, 26)), random.choice([(188, 208, 228, 235), (206, 216, 224, 235), (160, 188, 220, 235), (218, 224, 222, 230)]))
a = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), float).copy(); wy, wx = np.mgrid[0:n // 2, 0:n]; worn = ss(.40, .56, fbm(n, n // 2, 16, 8, 5)); a[..., 3] *= (.25 + .75 * worn) * np.clip(np.minimum(np.minimum(wx, n - wx), np.minimum(wy, n // 2 - wy)) / 30, 0, 1); A = np.zeros((n, n, 4)); A[:n // 2] = a
m = n // 2; yy, xx = np.mgrid[0:m, 0:m] / m; f1, f2 = fbm(m, m, 8, 8, 6), fbm(m, m, 64, 64, 3); al = ss(.42, .62, f1 * .6 + .55 * (1 - np.abs(yy - .5) * 2) - .22 + (f2 - .5) * .5) * np.clip(np.minimum(xx, 1 - xx) * 14, 0, 1); grit = rng.random((m, m, 1)); A[m:, :m] = np.dstack([C(118, 100, 70) * (.6 + .6 * f2[..., None]) * (.8 + .4 * grit), al * 220])
r = np.hypot(xx - .5, yy - .5) * 2; al = ss(.30, .75, (1 - r) + (f1[::-1] - .5) * 1.5) * np.clip((1 - r) * 5, 0, 1); A[m:, m:] = np.dstack([C(150, 122, 86) * (.75 + .5 * f2[::-1][..., None]), al * 120]); Image.fromarray(np.clip(A, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/decals_slope.png')

# ============ 標誌與公布欄 ============
N, S = 1024, 2; sheet = Image.new('RGB', (N * S, N * S), (120, 120, 120)); D = ImageDraw.Draw(sheet); UV = {}
def cell(key, x, y, w, h, bg): D.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], fill=bg); UV[key] = ['sign_d', (x + .75) / N, 1 - (y + h - .75) / N, (x + w - .75) / N, 1 - (y + .75) / N]; return x, y
def text(x, y, t, s, c): D.text((x * S, y * S), t, c, ImageFont.truetype(HEI, int(s * S)), anchor='mm')
def box(a, b, c, d, f, r=0): D.rounded_rectangle([a * S, b * S, c * S, d * S], r * S, fill=f)
x, y = cell('no_park', 0, 0, 240, 384, (14, 122, 100)); [text(x + 176, y + 52 + i * 92, c, 80, (236, 242, 236)) for i, c in enumerate('請勿停車')]; [text(x + 66, y + 52 + i * 92, c, 80, (236, 242, 236)) for i, c in enumerate('非停車格')]
x, y = cell('yield', 250, 0, 256, 256, (176, 176, 172)); D.polygon([(p * S, q * S) for p, q in ((x + 4, y + 12), (x + 252, y + 12), (x + 128, y + 252))], fill=(196, 34, 40)); D.polygon([(p * S, q * S) for p, q in ((x + 52, y + 40), (x + 204, y + 40), (x + 128, y + 188))], fill=(238, 238, 232)); text(x + 128, y + 82, '讓', 74, (30, 30, 34))
def chair(cx, cy, k, c, s=S):
    q = lambda *p: [((cx + a * k) * s, (cy + b * k) * s) for a, b in p]; D.ellipse([*q((-8, -58))[0], *q((12, -38))[0]], fill=c); D.line(q((0, -34), (4, 2), (34, 2), (46, 36), (58, 32)), fill=c, width=int(9 * k * s), joint='curve'); D.line(q((2, -20), (28, -18)), fill=c, width=int(7 * k * s)); D.arc([*q((-36, -16))[0], *q((32, 52))[0]], 20, 262, fill=c, width=int(8 * k * s))
x, y = cell('disabled', 516, 0, 128, 256, (24, 84, 164)); chair(x + 56, y + 78, .95, (240, 244, 246)); text(x + 64, y + 172, '身障', 40, (240, 244, 246)); text(x + 64, y + 218, '專用', 40, (240, 244, 246))
x, y = cell('notice', 0, 400, 1000, 210, (12, 62, 48)); box(x, y, x + 1000, y + 210, (70, 72, 72)); W_ = 1000 / 4
for i in range(4):                                                                # 門廊公布欄：四塊綠絨板，紙張只畫字塊
    a = x + i * W_ + 8; box(a, y + 8, a + W_ - 16, y + 202, (14, 74, 58))
    for (u, v, w_, h_, c) in {0: [(20, 34, 52, 74, (222, 224, 218))], 1: [], 2: [(66, 16, 100, 150, (226, 218, 190))], 3: [(14, 24, 74, 66, (120, 190, 170)), (100, 24, 80, 60, (90, 140, 186)), (14, 104, 78, 62, (206, 214, 214)), (104, 100, 78, 74, (184, 206, 226))]}[i]:
        box(a + u, y + 8 + v, a + u + w_, y + 8 + v + h_, c); [box(a + u + 7, y + 20 + v + r * 12, a + u + 7 + (w_ - 14) * random.uniform(.5, 1), y + 25 + v + r * 12, tuple(int(q * .55) for q in c), 1) for r in range(int((h_ - 16) // 12))]
x, y = cell('harbor', 0, 620, 1000, 200, (160, 198, 222))                          # 公布欄下方的港灣風景大圖輸出：遠看是天空、建築群與海面，內容為示意
for i in range(200): t = i / 199; c = np.array((150, 192, 224)) * (1 - t) + np.array((214, 226, 230)) * t if t < .56 else np.array((58, 122, 172)) * (1 - (t - .56) / .44) + np.array((20, 66, 128)) * (t - .56) / .44; D.rectangle([x * S, (y + i) * S, (x + 1000) * S - 1, (y + i + 1) * S], fill=tuple(int(v) for v in c))
for k in range(26): u = random.uniform(120, 420); g_ = random.uniform(8, 46); box(x + u, y + 112 - g_, x + u + random.uniform(10, 34), y + 114, random.choice(((196, 150, 112), (214, 188, 156), (176, 120, 92), (222, 214, 200))))
for k in range(12): u = random.uniform(560, 960); g_ = random.uniform(14, 78); box(x + u, y + 112 - g_, x + u + random.uniform(10, 26), y + 114, random.choice(((120, 146, 164), (146, 164, 176), (98, 128, 150))))
D.polygon([((x + a) * S, (y + b) * S) for a, b in ((0, 112), (40, 84), (110, 74), (180, 96), (220, 112))], fill=(92, 128, 112)); [box(x + a, y + b, x + a + random.uniform(20, 80), y + b + 2, (168, 204, 224), 1) for a, b in ((random.uniform(0, 920), random.uniform(120, 194)) for _ in range(46))]; box(x + 60, y + 128, x + 128, y + 138, (232, 236, 236), 3); box(x + 84, y + 118, x + 112, y + 128, (220, 226, 228), 2)
x, y = cell('lintel', 0, 830, 700, 76, (92, 34, 34)); [box(x + 60 + i * 84, y + 16, x + 118 + i * 84, y + 60, (196, 150, 122), 8) or [box(x + 66 + i * 84 + random.randint(0, 20), y + 22 + r * 12, x + 90 + i * 84 + random.randint(0, 22), y + 26 + r * 12, (92, 34, 34)) for r in range(3)] for i in range(7)]          # 橫匾七個字看不清，只畫字塊
x, y = cell('poster_t', 720, 830, 120, 180, (232, 236, 238)); box(x + 8, y + 8, x + 112, y + 60, (70, 160, 200)); [box(x + 12, y + 74 + r * 14, x + random.uniform(60, 108), y + 80 + r * 14, (130, 140, 150), 1) for r in range(7)]
sheet.resize((N, N), Image.LANCZOS).save(f'{OUT}/sign_d.jpg', quality=93); json.dump(UV, open(f'{OUT}/slope_signs.json', 'w'))
tiles('tile_brown', 1024, 20, 40, (134, 108, 90), (96, 82, 72), .045, .08)                    # 2 m 見方：10 x 5 公分；顏色取樣自「高年級大樓3」左上的水塔與「操場後方小門」的簷帶

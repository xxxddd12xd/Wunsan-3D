"""國中部教室內部的貼圖 -> textures/class_wood*.jpg、terrazzo*.jpg、class_art.jpg 與 class_art.json。用法: python 13_classroom_textures.py（約 10 秒，只需 numpy、Pillow）
顏色取自「教室內部(國中部大樓).jfif」：桌椅的橘黃木紋、深灰磨石子地、墨綠黑板、藍框時鐘。照片只有 640x480，所以紋理是照著重畫的，不是裁切。
公布欄的紙張只有標題與示意的線條，不代表真實內容。"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); HEI = 'C:/Windows/Fonts/msjhbd.ttc'; rng = np.random.default_rng(31); N = 1024
def noise(cy, cx, n=N):
    """可無縫拼接的雜訊，cy、cx 為直向與橫向的格數"""
    g = rng.random((cy, cx)); f = lambda c: (lambda t: (t.astype(int), (t % 1) ** 2 * (3 - 2 * (t % 1))))(np.arange(n) * c / n); (i, a), (j, b) = f(cy), f(cx); I, J = (i + 1) % cy, (j + 1) % cx; a = a[:, None]
    return (g[i][:, j] * (1 - b) + g[i][:, J] * b) * (1 - a) + (g[I][:, j] * (1 - b) + g[I][:, J] * b) * a
def fbm(cy, cx, o=5): return sum(noise(min(N, cy * 2 ** k), min(N, cx * 2 ** k)) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
def save(n, c): Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(f'{OUT}/{n}.jpg', quality=92)
def maps(n, h, k, rough, ao=None):
    """高度 -> 法線與 ARM"""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.dstack([-gx, gy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True); save(n + '_n', (v * .5 + .5) * 255); save(n + '_arm', np.dstack([np.full_like(h, 255) if ao is None else ao * 255, rough * 255, np.zeros_like(h)]))

# ============ 桌椅木紋：拼板，木紋沿 u；每公尺重複一次 ============
yy, xx = np.mgrid[0:N, 0:N]; P = 8; pl = yy * P // N; shift = rng.integers(0, N, P); tone = rng.uniform(.88, 1.10, P); warp = fbm(6, 2) * 1.6; ring = np.zeros((N, N)); fine = noise(N // 2, 12) * .6 + noise(N, 24) * .4; pore = noise(N // 2, 40)
for p in range(P): m = pl == p; w = np.roll(warp, shift[p], 1); ring[m] = (np.sin((yy / N * 34 + w * 7 + p * 1.7) * 2 * np.pi * .5) * .5 + .5)[m]
seam = np.minimum(yy % (N // P), N // P - 1 - yy % (N // P)); seam = np.clip(seam / 2.2, 0, 1); L = (.80 + .20 * ring ** .7) * (.90 + .20 * fine) * tone[pl] * (.72 + .28 * seam); L[pore > .86] *= .86
L = L.mean() + (L - L.mean()) * .62; wear = np.clip((fbm(4, 4) - .52) * 3, 0, 1); base = np.array([202, 140, 84]); C = base * L[..., None] * np.array([1, .985, .95]) ** (1 - L)[..., None]; save('class_wood', C * (1 - wear[..., None] * .10) + 14 * wear[..., None]); maps('class_wood', L, 2.2, np.clip(.40 + .18 * (1 - ring) + .22 * wear, 0, 1))

# ============ 磨石子：深灰底、大小不一的石粒，1.2 m 一格的分隔銅條由模型處理 ============
n = 5200; img = Image.new('RGB', (N * 2, N * 2), (0, 0, 0)); d = ImageDraw.Draw(img); cols = [(150, 148, 138), (108, 108, 102), (74, 75, 72), (52, 53, 52), (128, 118, 100), (92, 96, 92), (176, 172, 160)]
bed = np.array([82, 82, 77]) * (.86 + .28 * fbm(6, 6))[..., None]; mask = Image.new('L', img.size, 0); dm = ImageDraw.Draw(mask)
for _ in range(n):
    x, y = rng.uniform(0, N * 2, 2); r = rng.gamma(2.2, 3.2) + 3; k = rng.integers(5, 8); a = np.sort(rng.uniform(0, 2 * np.pi, k)); q = np.stack([x + np.cos(a) * r * rng.uniform(.7, 1.2, k), y + np.sin(a) * r * rng.uniform(.7, 1.2, k)], 1); c = cols[rng.choice(7, p=[.13, .2, .22, .18, .1, .12, .05])]
    for ox in (-2 * N, 0, 2 * N):
        for oy in (-2 * N, 0, 2 * N):
            if -20 < x + ox < 2 * N + 20 and -20 < y + oy < 2 * N + 20: t = [(u + ox, v + oy) for u, v in q]; d.polygon(t, fill=c); dm.polygon(t, fill=255)
s = np.asarray(img.resize((N, N), Image.LANCZOS), float); m = np.asarray(mask.resize((N, N), Image.LANCZOS), float)[..., None] / 255; stain = fbm(3, 3)[..., None]; save('terrazzo', (bed * (1 - m) + s * m) * (.74 + .42 * stain)); maps('terrazzo', m[..., 0] * .5 + fbm(8, 8) * .3, .5, np.clip(.34 + .26 * (1 - stain[..., 0]) + .10 * (1 - m[..., 0]), 0, 1))

# ============ 圖集 2048²：黑板、時鐘、書背、公布欄紙張 ============
W = 2048; sheet = Image.new('RGB', (W, W), (120, 120, 116)); UV = {}; SS = 2
def put(key, im, x, y): sheet.paste(im, (x, y)); e = 1.5; UV[key] = [(x + e) / W, 1 - (y + im.height - e) / W, (x + im.width - e) / W, 1 - (y + e) / W]
def cell(w, h, bg): im = Image.new('RGB', (w * SS, h * SS), bg); return im, ImageDraw.Draw(im)
fin = lambda im: im.resize((im.width // SS, im.height // SS), Image.LANCZOS); F = lambda s: ImageFont.truetype(HEI, int(s * SS))
w, h = 2048, 560; g = np.asarray(Image.fromarray((fbm(3, 5)[:560, :] * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255; sm = np.asarray(Image.fromarray((np.clip(fbm(40, 5)[:560] - .42, 0, 1) * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255      # 板擦橫向抹過的粉筆灰
put('board', Image.fromarray(np.clip(np.array([28, 57, 50]) * (.90 + .18 * g)[..., None] + (sm * .16 + np.clip(g - .55, 0, 1) * .16)[..., None] * np.array([120, 128, 124]), 0, 255).astype('uint8')), 0, 0)
im, d = cell(300, 300, (44, 78, 150)); d.rounded_rectangle([4, 4, 596, 596], 90, fill=(34, 66, 140)); d.ellipse([44, 44, 556, 556], fill=(48, 84, 158)); c = 300
for i in range(60): a = i * np.pi / 30; r0 = 222 if i % 5 else 206; d.line([(c + np.sin(a) * r0, c - np.cos(a) * r0), (c + np.sin(a) * 238, c - np.cos(a) * 238)], fill=(206, 216, 232), width=9 if i % 5 == 0 else 3)
for i in range(1, 13): a = i * np.pi / 6; d.text((c + np.sin(a) * 172, c - np.cos(a) * 172), str(i), (206, 216, 232), F(23), anchor='mm')
for a, l, t in ((10.15 / 12 * 2 * np.pi, 110, 14), (9 / 60 * 2 * np.pi, 172, 9)): d.line([(c, c), (c + np.sin(a) * l, c - np.cos(a) * l)], fill=(232, 236, 242), width=t)
d.ellipse([286, 286, 314, 314], fill=(232, 236, 242)); put('clock', fin(im), 0, 566)
im, d = cell(1200, 180, (28, 27, 26)); x = 0; pal = [(176, 60, 52), (52, 92, 150), (222, 206, 170), (64, 122, 88), (236, 236, 228), (210, 150, 50), (92, 70, 120), (60, 64, 70), (120, 170, 190), (196, 120, 130)]
while x < 2400:
    t = int(rng.integers(18, 66)); hh = int(rng.integers(230, 350)); c = np.array(pal[rng.integers(10)]) * rng.uniform(.75, 1.05); d.rectangle([x, 360 - hh, x + t - 2, 360], fill=tuple(int(v) for v in c)); d.line([(x + 2, 360 - hh), (x + 2, 360)], fill=tuple(int(min(255, v * 1.25)) for v in c), width=3)
    if t > 26: b = int(rng.integers(20, 60)); d.rectangle([x + t * .28, 360 - hh + b, x + t * .72, 360 - hh * .35], fill=tuple(int(v) for v in (c * .35 + 160)))
    x += t + (int(rng.integers(6, 40)) if rng.random() < .10 else 0)
put('books', fin(im), 306, 566)
def sheet_(key, t, bg, hd, x, y, w=236, h=330, grid=None):
    im, d = cell(w, h, bg); d.rectangle([0, 0, w * SS, 52 * SS], fill=hd); d.text((w * SS // 2, 27 * SS), t, (250, 250, 244), F(26), anchor='mm')
    if grid:
        r, k = grid; x0, y0, cw, ch = 14, 66, (w - 28) / k, (h - 80) / r
        for i in range(r + 1): d.line([(x0 * SS, (y0 + i * ch) * SS), ((w - 14) * SS, (y0 + i * ch) * SS)], fill=(110, 112, 116), width=2)
        for i in range(k + 1): d.line([((x0 + i * cw) * SS, y0 * SS), ((x0 + i * cw) * SS, (h - 14) * SS)], fill=(110, 112, 116), width=2)
        for i in range(r):
            for j in range(k): e = cw * rng.uniform(.3, .7); cx, cy = x0 + (j + .5) * cw, y0 + (i + .5) * ch; d.line([((cx - e / 2) * SS, cy * SS), ((cx + e / 2) * SS, cy * SS)], fill=(84, 88, 98), width=5)
    else:
        for i in range(int((h - 84) / 17)): d.line([(20 * SS, (74 + i * 17) * SS), ((20 + (w - 40) * rng.uniform(.45, 1)) * SS, (74 + i * 17) * SS)], fill=(112, 114, 120), width=4)
    put(key, fin(im), x, y)
for i, a in enumerate((('課表', (246, 244, 234), (52, 92, 150), (8, 6)), ('值日生', (240, 246, 238), (52, 122, 84), (6, 5)), ('座位表', (246, 242, 232), (170, 90, 60), (5, 6)), ('公告', (250, 246, 226), (184, 60, 54), None), ('榮譽榜', (252, 236, 226), (206, 126, 40), None), ('競賽', (232, 240, 248), (90, 76, 140), None), ('防災', (250, 250, 246), (200, 70, 50), None), ('衛生', (236, 246, 246), (40, 130, 140), None))): sheet_(f'paper_{i}', a[0], a[1], a[2], i * 244, 880, grid=a[3])
sheet.save(f'{OUT}/class_art.jpg', quality=92); json.dump(UV, open(f'{OUT}/class_art.json', 'w')); print('class_wood、terrazzo、class_art', list(UV))

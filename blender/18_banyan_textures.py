"""國中部東側（老榕樹、腳踏車棚）的貼圖。用法: python 18_banyan_textures.py（約 15 秒，只需 numpy、Pillow）
顏色取樣自「國中部大樓(老榕樹).jpg」，紋理重新繪製，照片本身（尤其是入鏡的人）不進貼圖
輸出 textures/cobble_moss（卵石擋土牆的青苔底）、paver_yard（樹下的灰褐地磚）、bark_banyan（榕樹灰褐樹皮）、leaf_nest（山蘇葉）、sign_access（無障礙標誌）"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.dirname(os.path.abspath(__file__)) + '/textures'; rng = np.random.default_rng(18); C = lambda *c: np.array(c, float); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); over = lambda c, m, k: c * (1 - m[..., None]) + k * m[..., None]; u8 = lambda a: np.clip(a, 0, 255).astype('uint8')
def noise(w, h, a, b):
    """可左右、上下接續的亂數雲；a x b 格"""
    g = np.pad(rng.random((b, a)), 3, mode='wrap'); sx, sy = w // a, h // b; im = Image.fromarray((g * 255).astype('uint8')).resize((sx * (a + 6), sy * (b + 6)), Image.BICUBIC).crop((3 * sx, 3 * sy, 3 * sx + sx * a, 3 * sy + sy * b)); return np.asarray(im.resize((w, h)), float) / 255
def fbm(w, h, a, b, o): return sum(noise(w, h, min(w, a * 2 ** k), min(h, b * 2 ** k)) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
def normal(h, k): gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * k, gy * k, np.ones_like(h)]); return u8(N / np.linalg.norm(N, axis=2, keepdims=True) * 127.5 + 127.5)
def save(name, col, h, rough, k=1., ao=None):
    Image.fromarray(u8(col)).save(f'{OUT}/{name}.jpg', quality=92); Image.fromarray(normal(h, k)).save(f'{OUT}/{name}_n.jpg', quality=92); Image.fromarray(u8(np.dstack([(np.ones_like(h) if ao is None else ao) * 255, rough * 255, h * 0]))).save(f'{OUT}/{name}_arm.jpg', quality=90); print(name, col.reshape(-1, 3).mean(0).round())
def cells(n, k):
    J = rng.random((k, k, 2)) * .8 + .1; y, x = (np.mgrid[0:n, 0:n] + .5) / n * k; i, j = x.astype(int), y.astype(int); a = np.full((n, n), 9.); b = a.copy(); w = np.zeros((n, n), int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): p, q = (i + di) % k, (j + dj) % k; d = np.hypot(i + di + J[q, p, 0] - x, j + dj + J[q, p, 1] - y); m = d < a; b = np.where(m, a, np.minimum(b, d)); w = np.where(m, q * k + p, w); a = np.minimum(a, d)
    return a, b - a, w
# 卵石擋土牆：2 m 見方，黃綠青苔底嵌灰白小卵石（較大的石頭是立體的，見 lib_banyan.py）
n = 1024; a, e, w = cells(n, 18); r = rng.uniform(.26, .46, 324)[w]; g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 64, 64, 4); m = ss(0, .09, r - a) * ss(.02, .1, e); stone = C(176, 168, 146) * rng.uniform(.62, 1.12, 324)[w][..., None] * (.82 + .32 * g2)[..., None]
c = over(C(124, 116, 26) * (.55 + .9 * g2)[..., None], ss(.45, .62, g1), C(74, 70, 30) * (.6 + .8 * g2)[..., None]); c = over(c, m * (1 - .55 * ss(.5, .68, g1)), stone); save('cobble_moss', c, m * np.sqrt(np.clip(1 - (a / r) ** 2, 0, 1)) * 9 + g2 * 4, .90 - .12 * m, .5, .55 + .45 * np.clip(m + e, 0, 1))
# 地磚：1.2 m 見方，10 x 20 公分錯縫，灰、褐、土黃混色
n = 1024; y, x = np.mgrid[0:n, 0:n]; fy = (y + .5) / n * 12; j = fy.astype(int); fx = ((x + .5) / n * 6 + (j % 2) * .5) % 6; i = fx.astype(int); d = np.minimum(np.minimum(fx - i, 1 - fx + i) * n / 6, np.minimum(fy - j, 1 - fy + j) * n / 12); g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 128, 128, 3); m = ss(2, 6, d + (g2 - .5) * 4)
base = np.array(((132, 126, 122), (120, 113, 108), (146, 130, 112), (164, 138, 106), (128, 118, 112)), float)[rng.integers(0, 5, (12, 6))][j, i]; c = base * (.84 + .30 * g2)[..., None] * (.86 + .24 * g1)[..., None]; J = over(C(78, 72, 62) * (.7 + .6 * g2)[..., None], ss(.48, .64, g1), C(92, 100, 52) * (.7 + .6 * g2)[..., None]); save('paver_yard', c * m[..., None] + J * (1 - m[..., None]), m * 6 + g2 * 1.4 + rng.random((12, 6))[j, i], .84 + .1 * g2, .5, .55 + .45 * m)
# 榕樹皮：直向的淺溝、橫向皮孔、褐色氣根痕
n = 1024; g1, g2, v1, v2, hz = fbm(n, n, 4, 4, 5), fbm(n, n, 64, 64, 4), fbm(n, n, 16, 2, 5), fbm(n, n, 64, 4, 3), fbm(n, n, 8, 64, 3); c = C(134, 124, 116) * (.66 + .34 * v1 + .30 * v2)[..., None] * (.88 + .24 * g2)[..., None]; c = over(c, ss(.52, .70, v1 * .6 + g1 * .4) * .55, C(92, 70, 54)); c = over(c, ss(.64, .76, hz) * .16, C(172, 162, 150)); save('bark_banyan', c, v1 * 14 + v2 * 8 + hz * 1.2 + g2 * 2, .90 - .08 * g2, .55, .6 + .4 * ss(.3, .6, v1))
# 山蘇葉：長帶形、波浪邊、深色中肋；上端為葉尖
W, H = 512, 1024; y, x = np.mgrid[0:H, 0:W]; t = 1 - (y + .5) / H; g1, g2 = fbm(W, H, 4, 4, 4), fbm(W, H, 32, 64, 3); half = W * .47 * np.clip(np.minimum(ss(-.12, .30, t), 1) * np.sqrt(np.clip(1 - np.maximum(0, (t - .62) / .375) ** 2.2, 0, 1)), 0, 1) * (1 + .045 * np.sin(t * 31 + (x > W / 2) * 1.7) + .03 * np.sin(t * 73)); q = (x - W / 2) / np.maximum(half, 1); A = ss(1.0, .985, np.abs(q)) * (t < .995)
vein = .5 + .5 * np.sin((t * 1.0 - np.abs(q) * .06) * 420); rib = np.exp(-(np.abs(x - W / 2) / (5 + 6 * (1 - t))) ** 2); c = over(C(150, 166, 54) * (.80 + .34 * g1 + .10 * vein)[..., None], ss(.35, 1, np.abs(q)) * .5, C(196, 196, 92)); c = over(c, ss(.35, 0, t) * .5, C(112, 132, 40)); c = over(c, rib * .8, C(92, 78, 40)); Image.fromarray(np.dstack([u8(c), u8(A * 255)]), 'RGBA').save(OUT + '/leaf_nest.png'); Image.fromarray(normal(vein * 1.5 + rib * 10 + np.sin(t * 31) * np.abs(q) * 5, .3)).save(OUT + '/leaf_nest_n.jpg', quality=92)
# 無障礙標誌：藍底白色輪椅圖案
im = Image.new('RGB', (1024, 1024), (22, 116, 214)); D = ImageDraw.Draw(im); w_ = (236, 242, 248); ln = lambda P, w: (D.line(P, fill=w_, width=w, joint='curve'), [D.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=w_) for x, y in P]); D.ellipse([382, 128, 494, 240], fill=w_); ln([(446, 290), (466, 560), (668, 560), (762, 780), (836, 746)], 66); ln([(456, 410), (640, 410)], 52); D.arc([246, 440, 686, 880], 38, 262, fill=w_, width=62); im = im.resize((512, 512), Image.LANCZOS); a = np.asarray(im, float) * (.93 + .1 * fbm(512, 512, 4, 4, 4))[..., None]; Image.fromarray(u8(a)).save(OUT + '/sign_access.jpg', quality=92)

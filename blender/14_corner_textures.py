"""路口轉角的植物貼圖：雞蛋花的葉（長橢圓、中肋明顯、羽狀平行側脈）。用法: python 14_corner_textures.py
四片：兩片濃綠、一片偏黃、一片帶褐斑（冬天將落的葉）。每片由下（葉柄）往上長，見 lib_corner.Plumeria"""
import os
import numpy as np
from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); n = 512; rng = np.random.default_rng(14)
noise = lambda k: np.asarray(Image.fromarray((rng.random((k, k)) * 255).astype('uint8')).resize((n, n), Image.BICUBIC), float) / 255
A, M = np.zeros((2 * n, 2 * n, 4)), np.zeros((2 * n, 2 * n, 3))
for c, (a, b, spot) in enumerate((((44, 78, 30), (74, 112, 46), 0), ((38, 70, 30), (66, 104, 44), .02), ((96, 112, 38), (140, 146, 58), .10), ((70, 84, 34), (112, 116, 52), .34))):
    y, x = np.mgrid[0:n, 0:n]; v = 1 - (y + .5) / n; u = ((x + .5) / n - .5) * 2 + .05 * np.sin(v * 3 + c)
    w = np.where(v < .13, .032, .50 * np.sin(np.pi * np.clip((v - .07) / .925, 0, 1)) ** 1.05 * (.80 + .34 * v)); w = np.maximum(w, .032 * (v < .5)); s = np.abs(u) / np.maximum(w, 1e-3); alpha = np.clip((w - np.abs(u)) * n / 2 + .5, 0, 1) * (v > .004) * (v < .995)
    ph = (v - np.abs(u) * .42) * 23; vein = np.exp(-((ph - np.round(ph)) / .085) ** 2) * (s < .93) * (v > .14); mid = np.exp(-(u / (.020 * (1.25 - v))) ** 2); rim = np.exp(-((s - .95) / .035) ** 2)
    puff = np.cos((ph - np.round(ph)) * 2 * np.pi) * .5 + .5; h = -.5 * vein + .35 * puff - 1.1 * mid * .6 + .08 * noise(60)
    t = np.clip(.35 + .45 * (noise(7) - .5) + .25 * puff + .2 * (noise(90) - .5), 0, 1)[..., None]; col = np.array(a) * (1 - t) + np.array(b) * t; k = np.clip(vein * .38 + mid * .85 + rim * .25, 0, 1)[..., None]; col = col * (1 - k) + np.array([158, 166, 98]) * k
    sp = np.clip((noise(16) * .6 + noise(48) * .4 + .25 * np.clip(s - .5, 0, 1) - (1 - spot) * .82) * 9, 0, 1)[..., None] * (spot > 0); col = col * (1 - sp) + np.array([92, 64, 34]) * sp
    gx, gy = np.gradient(np.asarray(Image.fromarray(np.clip(h * 90 + 128, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)), float) / 90)[::-1]; N = np.dstack([-gx * 5 + np.sign(u) * -.10, gy * 5, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    q = np.s_[c // 2 * n:(c // 2 + 1) * n, c % 2 * n:(c % 2 + 1) * n]; A[q] = np.dstack([col, alpha * 255]); M[q] = N * 127.5 + 127.5
Image.fromarray(np.clip(A, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/leaf_plumeria.png'); Image.fromarray(np.clip(M, 0, 255).astype('uint8')).save(f'{OUT}/leaf_plumeria_n.jpg', quality=92); print('leaf_plumeria 覆蓋率', round(float((A[..., 3] > 128).mean()), 2))

# ---------- 兒童大樓側人行道：灰褐色小磚，夾著錯開排列的淺色方塊。一張涵蓋 2.4 m 見方 ----------
n = 2048; u = 24; y, x = np.mgrid[0:n, 0:n]; fy = y / n * u; row = fy.astype(int); fx = x / n * u            # 單位 10 cm：磚 20 x 10，淺色塊 10 x 10
nz = lambda k: np.asarray(Image.fromarray((rng.random((k, k)) * 255).astype('uint8')).resize((n, n), Image.BICUBIC), float) / 255
def tile(k): a = rng.random((k, k)); a = np.pad(a, 3, mode='wrap'); s = n // k; im = Image.fromarray((a * 255).astype('uint8')).resize((s * (k + 6),) * 2, Image.BICUBIC); return np.asarray(im.crop((3 * s, 3 * s, 3 * s + n, 3 * s + n)).resize((n, n)), float) / 255       # 可重複鋪貼
ins = row % 4 == 1; sh = np.where(ins, np.where(row % 8 == 1, 0, 3), np.where(row % 2 == 0, 0, 1)); v = (fx + sh) % u; m = v % 6
lt = ins & (m < 1); st = np.where(ins, np.where(m < 1, 0, np.where(m < 5, 1 + ((m - 1) // 2) * 2, 5)), (v // 2) * 2); wd = np.where(ins, np.where((m < 1) | (m >= 5), 1, 2), 2); a = np.where(ins, m - st, v - st)
idn = (row * 977 + np.where(ins, (v // 6) * 31 + st, v // 2) * 53).astype(int) % 4093; rn = rng.random(4093)[idn]; rm = rng.random(4093)[idn]
d = np.minimum(np.minimum(a, wd - a), np.minimum(fy - row, 1 - (fy - row))) * 100; j = np.clip((d - 2.0) / 2.2, 0, 1); bev = np.clip((d - 2) / 7, 0, 1) ** .6                     # 單位 mm：縫 4 mm、倒角
g1, g2, g3 = tile(8), tile(64), tile(512); col = (np.array([112, 104, 91]) * (.88 + .22 * rn)[..., None]) * (1 + (rm[..., None] - .5) * np.array([.07, 0, -.08])); col = np.where(lt[..., None], np.array([158, 151, 136]) * (.90 + .16 * rn)[..., None], col)
col = col * (.80 + .22 * g1 + .14 * g2 + .16 * g3)[..., None]; dirt = np.clip((g1 * .55 + g2 * .45 - .50) * 2.4, 0, .45)[..., None]; col = col * (1 - dirt) + np.array([72, 68, 56]) * dirt; col = col * j[..., None] + np.array([54, 51, 42]) * (.7 + .5 * g2)[..., None] * (1 - j[..., None])
h = bev * 5 + rn * 1.2 + g3 * 1.1 + g2 * .8; gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * .55, gy * .55, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
Image.fromarray(np.clip(col, 0, 255).astype('uint8')).save(f'{OUT}/paving_grey.jpg', quality=93); Image.fromarray((N * 127.5 + 127.5).astype('uint8')).save(f'{OUT}/paving_grey_n.jpg', quality=93)
Image.fromarray(np.clip(np.dstack([(.55 + .45 * j) * 255, (.80 + .14 * g2 - .06 * rn) * 255, np.zeros_like(h)]), 0, 255).astype('uint8')).save(f'{OUT}/paving_grey_arm.jpg', quality=90); print('paving_grey 平均色', col.reshape(-1, 3).mean(0).round())

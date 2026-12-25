"""公園路往東的植物貼圖：甜根子草（草坡）與轉紅的落葉樹葉。用法: python 9_east_textures.py（在 1_make_textures.py 之後）
草葉逐片畫出，顏色取自「公園路(往東-尾段-向西回看).jpg」；紅葉由 leaf_shrub 改色，紅綠混雜的比例依「往東-尾段」"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); n, SS = 512, 2; random.seed(9); U = random.uniform
PH = np.asarray(Image.open(os.path.join(OUT, '..', '..', '公園路(往東-尾段-向西回看).jpg')).convert('RGB').crop((60, 425, 420, 470))).reshape(-1, 3).astype(float); PH = PH[PH[:, 1].argsort()]; BL = [PH[int(len(PH) * q)] * k for q, k in ((.25, (.52, .74, .42)), (.5, (.62, .84, .46)), (.72, (.70, .98, .48)), (.9, (.80, 1.0, .62)))]          # 照片是逆光，壓回漫反射色
print('草葉取樣', [b.round().tolist() for b in BL])


def card(blades, plumes):
    N = n * SS; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); nm = Image.new('RGB', (N, N), (128, 128, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(nm)
    def strip(P, w, col, tilt):
        L, R_ = [], []
        for i, (x, y) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; t = math.atan2(b[1] - a[1], b[0] - a[0]); k = w * (1 - (i / (len(P) - 1)) ** 2.2) + .5; L.append((x - math.sin(t) * k, y + math.cos(t) * k)); R_.append((x + math.sin(t) * k, y - math.cos(t) * k))
        d.polygon(L + R_[::-1], fill=(*col, 255)); d.line(P, fill=tuple(min(255, int(v * 1.22)) for v in col) + (255,), width=2); e.polygon(L + P[::-1], fill=(int(128 - 60 + tilt), 128, 215)); e.polygon(R_ + P[::-1], fill=(int(128 + 60 + tilt), 128, 215))
    def arc(x, a, h, bend, m=16):
        P = [(x, N)]
        for i in range(m): x, y = P[-1]; P.append((x + math.sin(a) * h / m, y - math.cos(a) * h / m)); a += bend / m * (1 + i / m)
        return P
    for lay in range(3):
        for _ in range(blades // 3):
            a = U(-.42, .42); g = (.62, .85, 1.12)[lay] * U(.85, 1.15); c = random.choice(BL); c = tuple(int(min(255, v * g)) for v in c); c = c if random.random() > .12 else (int(150 * g), int(128 * g), int(78 * g)); strip(arc(N * U(.30, .70), a, N * U(.55, .97), a * U(1.0, 2.8) + U(-.3, .3)), U(3, 6.5), c, U(-20, 20))
        for _ in range(plumes // 3 + (lay == 2 and plumes % 3)):                 # 花穗
            P = arc(N * U(.38, .62), U(-.22, .22), N * U(.80, .96), U(-.35, .35)); strip(P, 3, (150, 132, 84), 0)
            for i in range(9, len(P)):
                for _ in range(16): x, y = P[i]; l = U(14, 40) * (1.25 - i / len(P)); a = U(-.9, .9); g = U(.8, 1.12); d.line([(x, y), (x + math.sin(a) * l, y - math.cos(a) * l * .8)], fill=(int(196 * g), int(166 * g), int(128 * g), 255), width=3)
    A = np.asarray(im.resize((n, n), Image.LANCZOS), float); return A, np.asarray(nm.resize((n, n), Image.LANCZOS))
def spread(A):
    """顏色外擴，避免黑邊"""
    a = A[..., 3:] / 255; c = A[..., :3]; out = np.where(a > .35, c, 0); w = (a > .35).astype(float)
    for r in (2, 4, 8, 16, 48):
        f = lambda v: np.asarray(Image.fromarray(np.clip(v, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), float); b, k = f(out * (w > 0)), f(np.repeat(w * 255, 3, 2)) / 255; out = np.where(w > 0, out, np.where(k > .02, b / np.maximum(k, .02), 0)); w = np.where((w > 0) | (k[..., :1] > .02), 1., 0)
    out = np.where(w > 0, out, c[a[..., 0] > .5].mean(0)); return np.dstack([out, A[..., 3]])
A, M = np.zeros((2 * n, 2 * n, 4)), np.zeros((2 * n, 2 * n, 3))
for k, (b, p) in enumerate(((96, 0), (90, 1), (78, 5), (70, 8))): c, m = card(b, p); s = np.s_[k // 2 * n:(k // 2 + 1) * n, k % 2 * n:(k % 2 + 1) * n]; A[s] = spread(c); M[s] = m
Image.fromarray(np.clip(A, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/leaf_reed.png'); Image.fromarray(M.astype('uint8')).save(f'{OUT}/leaf_reed_n.jpg', quality=92); print('leaf_reed 覆蓋率', round(float((A[..., 3] > 128).mean()), 2))

S = np.asarray(Image.open(f'{OUT}/leaf_shrub.png').convert('RGBA').resize((1024, 1024), Image.LANCZOS), float); rng = np.random.default_rng(3); l = S[..., :3] @ [.3, .5, .2]
g = np.asarray(Image.fromarray((rng.random((26, 26)) * 255).astype('uint8')).resize((1024, 1024), Image.BICUBIC), float) / 255; k = np.clip((g - .50) * 3.0, 0, .85)[..., None]; h = np.asarray(Image.fromarray((rng.random((40, 40)) * 255).astype('uint8')).resize((1024, 1024), Image.BICUBIC), float)[..., None] / 255
red = np.clip(l[..., None] / 90, .25, 1.9) * (np.array([150, 52, 34]) * (1 - h) + np.array([168, 96, 44]) * h); Image.fromarray(np.dstack([np.clip(S[..., :3] * (1 - k) + red * k, 0, 255), S[..., 3]]).astype('uint8'), 'RGBA').save(f'{OUT}/leaf_red.png'); Image.open(f'{OUT}/leaf_shrub_n.jpg').resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/leaf_red_n.jpg', quality=92); print('leaf_red')

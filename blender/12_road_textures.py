"""路面做舊與國中部屋頂的貼圖 -> textures/grunge_road.jpg、decals_road.png、roof_brown*.jpg、roof_sage*.jpg。用法: python 12_road_textures.py（約 20 秒，只需 numpy、Pillow）
grunge_road（可拼接，網頁端著色器用）：R = 龜裂與長裂縫，G = 標線塗料剝落，B = 大片色差
decals_road（4x4 圖集，lib_road.py 用）：
  0-3 長裂縫（左右端點都在中線上，可以首尾相接）  4-5 龜裂  6 灌縫膠（可相接）  7 圓形補丁  8-9 補丁接縫的碎屑（可相接）
  10-11 骨材外露  12 深色滲水  13 坑洞  14-15 施工單位的噴漆記號
參考：正門(行穿線).jpg（裂縫穿過標線、新舊柏油交界）、公園路(往北).jpg（路口的長裂縫與修補）"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); rng = np.random.default_rng(31)

def fbm(n, beta, seed, lo=1, stretch=1):
    """週期性的分形雜訊，0..1"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(f[:, None], f[None] * stretch); k[k < lo] = 1e9
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) / k ** beta).real; s = np.argsort(np.argsort(a.ravel())).reshape(n, n); return s / (n * n - 1)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def voronoi(n, cells, seed, warp):
    """週期性 Voronoi 的邊緣距離（像素）；warp 為座標扭曲量，讓裂縫不是直線"""
    g = n / cells; J = np.random.default_rng(seed).uniform(.1, .9, (cells, cells, 2)).astype(np.float32); y, x = np.mgrid[:n, :n].astype(np.float32); x = x + (fbm(n, 1.7, seed + 1) - .5) * warp; y = y + (fbm(n, 1.7, seed + 2) - .5) * warp
    ci, cj = np.floor(x / g).astype(int), np.floor(y / g).astype(int); d1 = np.full((n, n), 1e9, np.float32); d2 = d1.copy()
    for i in (-1, 0, 1):                                                 # 只看鄰近九格，不必和每個種子點比
        for j in (-1, 0, 1): q = J[(ci + i) % cells, (cj + j) % cells]; d = np.hypot((ci + i + q[..., 0]) * g - x, (cj + j + q[..., 1]) * g - y); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return d2 - d1

# ============ grunge_road ============
n = 1024; zone = ss(.56, .74, fbm(n, 1.6, 5)); fine = fbm(n, .75, 6)
allig = ss(3.2, .6, voronoi(n, 26, 7, 60)) * zone * ss(.15, .5, fine); big = ss(2.6, .4, voronoi(n, 4, 9, 170)) * ss(.30, .55, fbm(n, 1.3, 10)) * .95; mid = ss(1.8, .3, voronoi(n, 11, 12, 90)) * ss(.60, .78, fbm(n, 1.5, 13)) * .8
R = np.maximum(np.maximum(allig, big), mid)
flake = .62 * fbm(n, .95, 21) + .38 * fbm(n, .35, 22); flake = np.argsort(np.argsort(flake.ravel())).reshape(n, n) / (n * n - 1); B = .7 * fbm(n, 1.9, 23) + .3 * fbm(n, 1.1, 24)
Image.fromarray((np.dstack([R, flake, B]) * 255).clip(0, 255).astype('uint8')).save(f'{OUT}/grunge_road.jpg', quality=93, subsampling=0)

# ============ decals_road ============
C, SS = 512, 2; N = C * SS; atlas = np.zeros((C * 4, C * 4, 4), np.float32); yy, xx = np.mgrid[:C, :C] / C; NZ = [fbm(C, .8, 40 + i) for i in range(6)]
def put(i, rgb, a): r, c = divmod(i, 4); atlas[r * C:(r + 1) * C, c * C:(c + 1) * C, :3] = rgb; atlas[r * C:(r + 1) * C, c * C:(c + 1) * C, 3] = np.clip(a, 0, 1)
def layer(f): im = Image.new('L', (N, N), 0); f(ImageDraw.Draw(im)); return np.asarray(im.resize((C, C), Image.LANCZOS)).astype(np.float32) / 255
def blur(a, r): return np.asarray(Image.fromarray((a * 255).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
def path(x0, y0, x1, y1, amp, k=7, r=rng):
    """中點位移法的折線"""
    P = [(x0, y0), (x1, y1)]
    for _ in range(k):
        Q = [P[0]]
        for (a, b), (c, d) in zip(P, P[1:]): L = math.hypot(c - a, d - b); t = r.normal(0, amp) * L; Q += [((a + c) / 2 - (d - b) / L * t, (b + d) / 2 + (c - a) / L * t), (c, d)]
        P = Q
    return P
def crack(d, P, w0, w1):
    for i, (a, b) in enumerate(zip(P, P[1:])): w = (w0 + (w1 - w0) * i / len(P)) * rng.uniform(.55, 1.5); d.line([a, b], fill=255, width=max(1, round(w))); d.ellipse([b[0] - w / 2, b[1] - w / 2, b[0] + w / 2, b[1] + w / 2], fill=255)
for i in range(4):                                                       # 長裂縫：主線加分岔，縫緣有磨白的碎屑
    def f(d):
        P = path(-4, N / 2, N + 4, N / 2, .085); crack(d, P, 7, 7)
        for _ in range((3, 6, 9, 5)[i]): a = P[rng.integers(8, len(P) - 8)]; s = rng.choice((-1, 1)); crack(d, path(*a, a[0] + rng.uniform(-.25, .25) * N, a[1] + s * rng.uniform(.08, .34) * N, .10, 5), 5, 1)
    m = layer(f); m = m * ss(.02, .3, NZ[i]); halo = blur(m, 5) * 1.6; edge = np.minimum(1, ss(0, .05, yy) * ss(1, .95, yy)); a = np.maximum(m * .96, halo * .34 * NZ[4]) * edge; k = np.clip(m * 1.5, 0, 1)[..., None]; put(i, k * np.array([16, 16, 16]) + (1 - k) * np.array([96, 94, 90]), a)
for i in (4, 5):                                                         # 龜裂：中央密、外圍淡出，裂塊略下陷所以顏色較深
    e = voronoi(C, 15 if i == 4 else 11, 60 + i, 34); r = np.hypot((xx - .5) * 1.0, (yy - .5) * 1.15) + (NZ[2] - .5) * .22; mask = ss(.47, .26, r); m = ss(2.6, .5, e) * mask * ss(.08, .4, NZ[3]); k = np.clip(m * 1.3, 0, 1)[..., None]
    put(i, k * np.array([13, 13, 13]) + (1 - k) * np.array([44, 44, 44]), np.maximum(m * .95, mask * .30 * (.5 + NZ[1] * .5)))
def snake(d):
    crack(d, path(-6, N / 2, N + 6, N / 2, .05, 6), 34, 34)
    for _ in range(3): x = rng.uniform(.2, .8) * N; crack(d, path(x, N / 2, x + rng.uniform(-.2, .2) * N, N / 2 + rng.choice((-1, 1)) * rng.uniform(.15, .38) * N, .07, 5), 30, 24)
m = layer(snake); put(6, np.array([17, 17, 18]) + NZ[0][..., None] * 12, m * (.80 + .2 * NZ[1]) * ss(0, .04, yy) * ss(1, .96, yy))
r = np.hypot(xx - .5, yy - .5) + (NZ[2] - .5) * .05; m = ss(.44, .415, r); rim = ss(.030, .0, np.abs(r - .43)); put(7, (np.array([34, 34, 35]) + (NZ[0][..., None] - .5) * 34) * (1 - rim * .55)[..., None], np.maximum(m * .93, rim * .9))
for i in (8, 9):                                                         # 補丁邊緣：中線一條深縫，兩旁散落碎石
    d0 = np.abs(yy - .5 + (blur(np.repeat(NZ[i - 8][:1], C, 0), 3) - .5) * .06); m = ss(.045, .012, d0) * ss(.05, .35, NZ[2]); band = ss(.36, .05, d0) * ss(.60, .92, NZ[i - 5]); k = np.clip(m, 0, 1)[..., None]; put(i, k * np.array([15, 15, 15]) + (1 - k) * np.array([88, 86, 82]), np.maximum(m * .93, band * .42))
for i in (10, 11):                                                       # 骨材外露：細料磨掉，露出淺色石子
    st = voronoi(C, 74, 70 + i, 5); r = np.hypot(xx - .5, (yy - .5) * (1.1 if i == 10 else 1.7)) + (NZ[2] - .5) * .30; mask = ss(.46, .20, r); peb = ss(1.0, 3.4, st); put(i, (62 + 66 * peb * (.45 + .55 * NZ[0]))[..., None] * np.array([1, .985, .95]), mask * (.20 + .45 * peb))
r = np.hypot((xx - .5) * .95, (yy - .5) * 1.25) + (blur(NZ[4], 8) - .5) * .5; put(12, np.array([15, 15, 15]) * np.ones((C, C, 1)), ss(.46, .12, r) * .42)
r = np.hypot((xx - .5) * 1.1, (yy - .5) * 1.3) + (blur(NZ[5], 5) - .5) * .26; inn = ss(.29, .24, r); lip = ss(.08, 0, np.abs(r - .28)); st = ss(1.2, 4.0, voronoi(C, 40, 88, 6)); put(13, (22 + 46 * st * NZ[0] + 60 * lip * (r > .27) - 14 * lip * (r < .28))[..., None] * np.array([1, .97, .92]), np.maximum(inn * .97, ss(.42, .26, r) * .45 * (.4 + st * .6)))
def spray(f, col, w): m = layer(f); s = blur(m, 1.4) * ss(.10, .55, NZ[1]) + blur(m, 9) * .22 * ss(.55, .9, NZ[0]); return np.array(col) * np.ones((C, C, 1)), s * w
def arrow(d): d.line([(.14 * N, .5 * N), (.84 * N, .47 * N)], fill=255, width=26); d.line([(.70 * N, .36 * N), (.85 * N, .47 * N), (.72 * N, .60 * N)], fill=255, width=26); d.line([(.16 * N, .40 * N), (.15 * N, .60 * N)], fill=255, width=22)
def box(d): d.line([(.2 * N, .22 * N), (.8 * N, .2 * N), (.79 * N, .78 * N), (.21 * N, .8 * N), (.2 * N, .22 * N)], fill=255, width=22); d.line([(.34 * N, .36 * N), (.66 * N, .64 * N)], fill=255, width=22); d.line([(.66 * N, .35 * N), (.35 * N, .65 * N)], fill=255, width=22)
put(14, *spray(arrow, (214, 212, 204), .72)); put(15, *spray(box, (206, 150, 40), .62))
Image.fromarray(np.dstack([atlas[..., :3], atlas[..., 3:] * 255]).clip(0, 255).astype('uint8')).save(f'{OUT}/decals_road.png', optimize=True); 
# ============ 國中部屋頂：由綠色琉璃瓦換色（空拍圖：東段粉褐、西段淺綠） ============
import shutil
for name, col in (('roof_brown', (150, 124, 114)), ('roof_sage', (136, 158, 128))):
    g = np.asarray(Image.open(f'{OUT}/roof_green.jpg').convert('L')).astype(float); g = g / g.mean(); Image.fromarray((np.clip(.35 + .65 * g, .3, 1.5)[..., None] * np.array(col)).clip(0, 255).astype('uint8')).save(f'{OUT}/{name}.jpg', quality=92); [shutil.copyfile(f'{OUT}/roof_green_{k}.jpg', f'{OUT}/{name}_{k}.jpg') for k in ('n', 'arm')]
print('grunge_road.jpg、decals_road.png、roof_brown.jpg、roof_sage.jpg 完成')

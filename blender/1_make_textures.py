"""產生場景用的無縫貼圖與招牌（Pillow + numpy）。用法: python 1_make_textures.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7); random.seed(7)
KAI, HEI = 'C:/Windows/Fonts/kaiu.ttf', 'C:/Windows/Fonts/msjhbd.ttc'
F = lambda p, s: ImageFont.truetype(p, s)

def noise(n, cells):
    """無縫 value noise, 0..1"""
    g = rng.random((cells, cells)); t = np.arange(n) * cells / n
    i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    a = g[i][:, i] * (1 - f) + g[i][:, j] * f
    b = g[j][:, i] * (1 - f) + g[j][:, j] * f
    return a * (1 - f[:, None]) + b * f[:, None]
def fbm(n, c=4, o=5):
    r = 0; s = 0
    for k in range(o):
        if c * 2 ** k > n: break
        r = r + noise(n, c * 2 ** k) * .5 ** k; s += .5 ** k
    return r / s
def save(a, name, q=88): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{OUT}/{name}.jpg', quality=q)
def normal(h, name, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    v = np.dstack([-dx, dy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    save(v * 127.5 + 127.5, name + '_n', 90)

# ================= 表面材質：程式圖樣 + Poly Haven 掃描 (CC0) =================
# 每種材質輸出 name.jpg(顏色) / name_n.jpg(法線, OpenGL) / name_arm.jpg(R=AO G=粗糙度 B=金屬度)
AS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
def load(f, n=None, gray=False):
    im = Image.open(f'{AS}/{f}'); im = im.convert('L' if gray else 'RGB')
    if n: im = im.resize((n, n), Image.LANCZOS)
    return np.asarray(im, float) / 255
lum = lambda a: a @ np.array([.3, .59, .11])
def blur(a, r):
    """無縫高斯模糊 (FFT)"""
    f = np.fft.rfft2(a, axes=(0, 1)); u = np.fft.fftfreq(a.shape[0])[:, None]; v = np.fft.rfftfreq(a.shape[1])[None]; g = np.exp(-2 * (np.pi * r) ** 2 * (u * u + v * v))
    return np.fft.irfft2(f * (g if a.ndim == 2 else g[..., None]), a.shape[:2], axes=(0, 1))
def norm01(a, lo=2, hi=98): p, q = np.percentile(a, (lo, hi)); return np.clip((a - p) / (q - p + 1e-9), 0, 1)
def out(name, col, h=None, k=1.6, ao=None, rough=.8, metal=0, nor=None, q=90):
    n = col.shape[0]; save(col * 255, name, q); o = np.ones((n, n))
    if nor is not None: Image.fromarray((np.clip(nor, 0, 1) * 255).astype('uint8')).save(f'{OUT}/{name}_n.jpg', quality=92)
    elif h is not None: normal(h, name, k)
    save(np.dstack([o if ao is None else ao, o * rough, o * metal]) * 255, name + '_arm', 88)
# 共用污漬素材：高頻斑點、垂直水痕
STAIN = lum(load('concrete_wall_003/diff.jpg', 2048)); STAIN = norm01(blur(np.clip(.78 - STAIN, 0, 1), 1.5), 5, 99.5)          # 霉斑
SPECK = lum(load('dirty_concrete/diff.jpg', 2048)); SPECK = norm01(SPECK - blur(SPECK, 40), 1, 99)
def streaks(n, seed=0):
    g = np.random.default_rng(seed).random((n, n)) ** 3; f = np.fft.rfft2(g); u = np.fft.fftfreq(n)[:, None]; v = np.fft.rfftfreq(n)[None]
    r = 0
    for w, l, k in ((3, 90, .4), (9, 130, .6), (28, 160, 1.0)): r = r + k * norm01(np.fft.irfft2(f * np.exp(-2 * (np.pi * l) ** 2 * u * u - 2 * (np.pi * w) ** 2 * v * v), (n, n)))
    return norm01(r, 8, 99)

def tiles(name, col, grout, nx, ny, var, stagger=False, n=2048, gw=5, dirt=.5, rough=.38, bump=1.9, round_=3.0, seed=1, sat=.78):
    """2m x 2m：逐塊色差、傾斜、倒角、缺角、溝縫積垢"""
    rs = np.random.default_rng(seed); nx *= 2; ny *= 2; y, x = np.mgrid[0:n, 0:n].astype(float); h = n / ny; w = n / nx
    wob = (fbm(n, 8, 5) - .5) * 5; row = (y // h).astype(int) % ny; xs = (x + (row % 2) * w / 2 * stagger) % n; c = (xs // w).astype(int) % nx
    T = lambda s=1: (rs.normal(0, s, (ny, nx)))[row, c]
    fx, fy = xs % w, y % h; jx, jy = np.clip(T(.9), -1.6, 1.6), np.clip(T(.7), -1.4, 1.4)
    d = np.minimum(np.minimum(fx - jx, w - fx + jx), np.minimum(fy - jy, h - fy + jy)) + wob * .22
    chip = np.clip((SPECK - .86) * 7, 0, 1) * np.clip(1 - (d - gw) / 9, 0, 1)
    m = np.clip((d - gw / 2) / 1.6, 0, 1) * (1 - chip * .85); edge = np.clip((d - gw / 2) / (gw * round_ / 2), 0, 1); H = np.sqrt(np.clip(1 - (1 - edge) ** 2, 0, 1)) * (1 - chip * .6)
    tilt = T(.35) * (fx / w - .5) + T(.35) * (fy / h - .5); H = H + tilt * .55 + (fbm(n, 64, 4) - .5) * .12
    odd = (rs.random((ny, nx)) < .045)[row, c] * T(.10); v = T(var) + odd; hue = T(var * .4)
    fine = (fbm(n, 24, 6) - .5) * .16 + (SPECK - .5) * .05
    base = np.array(col, float) / 255; base = base[None, None] * (1 + v + fine)[..., None] + hue[..., None] * np.array([.5, -.05, -.35])
    big = fbm(n, 2, 5); grime = np.clip(STAIN * .35 + (1 - edge) * .6 * big + streaks(n, seed) * .22 + (big - .5) * .5, 0, 1) * dirt
    gcol = np.array(grout, float) / 255 * (.55 + .45 * fbm(n, 6, 5))[..., None]
    img = base * m[..., None] + gcol * (1 - m[..., None]); img = img * (1 - grime[..., None] * np.array([.62, .66, .72]))
    img = lum(img)[..., None] * (1 - sat) + img * sat; ao = np.clip(.45 + .55 * blur(m, 5), 0, 1); r = np.clip((rough + T(.05) + fine * .5 + grime * .55) * m + .93 * (1 - m), .12, 1)
    out(name, img, blur(H, .8), bump * 2.6, ao, r)
tiles('tile_orange', (152, 80, 62), (150, 130, 118), 10, 16, .055, seed=1)
tiles('brick_red', (150, 70, 56), (150, 122, 110), 5, 16, .085, True, seed=2)
tiles('tile_pink', (172, 122, 112), (172, 146, 138), 10, 20, .032, dirt=.42, seed=3)
tiles('brick_bldg', (184, 106, 72), (176, 148, 128), 5, 16, .09, True, dirt=.5, rough=.5, seed=4)
tiles('tile_teal', (92, 138, 126), (142, 158, 150), 10, 10, .07, seed=5)

def scan(name, src, n=2048, tint=(1, 1, 1), sat=1, gain=1, gamma=1, dirt=0, moss=0, st=0, rough=1, mix=None):
    """掃描素材重新調色，可疊加霉斑/青苔/水痕"""
    a = load(src + '/diff.jpg', n); g = lum(a)[..., None]; a = np.clip(g + (a - g) * sat, 0, 1) ** gamma * gain * np.array(tint); arm = load(src + '/arm.jpg', n); r = arm[..., 1] * rough
    S = STAIN[::2048 // n, ::2048 // n]; big = fbm(n, 3, 6)
    if dirt: a = a * (1 - (S * dirt * (.4 + .9 * big))[..., None] * np.array([.8, .8, .82]))
    if st: a = a * (1 - (streaks(n, len(name)) * st * (.3 + big))[..., None])
    if moss: k = np.clip((big - .52) * 5, 0, 1) * moss; a = a * (1 - k[..., None]) + np.array([.17, .19, .11]) * (.6 + .8 * g) * k[..., None]; r = r * (1 - k * .1)
    if mix is not None: a, r = mix(a, r, n)
    Image.open(f'{AS}/{src}/nor.jpg').convert('RGB').resize((n, n), Image.LANCZOS).save(f'{OUT}/{name}_n.jpg', quality=92)
    save(a * 255, name, 90); save(np.dstack([arm[..., 0], np.clip(r, 0, 1), arm[..., 2] * 0]) * 255, name + '_arm', 88)
scan('asphalt', 'asphalt_04', sat=.15, gain=.60, gamma=1.25, tint=(1, 1, 1.01), dirt=.18)
scan('paving', 'pavement_03', sat=.85, gain=.80, tint=(1.06, .95, .90), dirt=.25, moss=.25)
scan('concrete', 'dirty_concrete', 1024, sat=.5, gain=.98, tint=(1, .98, .94), dirt=.3, st=.12)
scan('concrete_dark', 'dirty_concrete', 1024, sat=.4, gain=.80, dirt=.7, moss=.45, st=.25)
scan('white_wall', 'painted_plaster_wall', 1024, sat=.4, gain=1.10, tint=(1.0, .985, .95), dirt=.30, st=.14)
scan('beige', 'beige_wall_001', 1024, sat=.75, gain=1.08, dirt=.32, st=.16)
scan('bark', 'japanese_camphor_bark', 1024, sat=.55, gain=.70, tint=(1, .97, .93), moss=.22)
scan('soil', 'brown_mud_leaves_01', sat=.68, gain=.66, tint=(.92, .95, .9))
scan('grass', 'leafy_grass', sat=.75, gain=.70, tint=(.90, 1, .86))
im = Image.open(f'{AS}/palm_tree_bark/diff.jpg'); print('palm bark', im.size)
for a, b in (('diff', ''), ('nor', '_n'), ('arm', '_arm')): Image.open(f'{AS}/palm_tree_bark/{a}.jpg').convert('RGB').resize((512, 1024), Image.LANCZOS).save(f'{OUT}/bark_palm{b}.jpg', quality=90)

def granite(name, cols, w, rough, n=1024, joint=0):
    """多尺度晶粒：Voronoi 近似，不是單純雜訊"""
    rs = np.random.default_rng(len(name)); a = np.zeros((n, n, 3)); lay = [fbm(n, c, 3) for c in (90, 130, 170, 220)]; idx = np.argmax(np.stack([l + np.log(p) * .10 for l, p in zip(lay, w)]), 0); a = np.array(cols, float)[idx] / 255
    a = a * (1 + (fbm(n, 200, 2) - .5) * .35)[..., None]; a = np.clip(blur(a, .6), 0, 1) * (.90 + .2 * fbm(n, 3, 5))[..., None]; S = STAIN[::2, ::2]; a *= (1 - S * .16 - streaks(n, 9) * .12)[..., None]
    out(name, a, fbm(n, 128, 3), .5, None, np.clip(rough + (lay[0] - .5) * .25 + S * .3, .15, 1))
granite('granite_pink', [(170,128,110),(140,100,88),(196,164,146),(74,60,56)], [.42,.28,.2,.10], .40)
granite('granite_grey', [(142,140,136),(112,110,108),(172,170,166),(66,64,64)], [.4,.28,.2,.12], .62)
# 琉璃瓦：釉面 + 積垢，v 方向每 1/4 一節
n = 1024; y, x = np.mgrid[0:n, 0:n]; seg = (y % (n // 4)) / (n // 4); big = fbm(n, 4, 6); S = STAIN[::2, ::2]
lapse = np.clip(1 - seg / .10, 0, 1); lapse2 = np.clip((seg - .93) / .07, 0, 1); g = np.clip(lapse * .8 + S * .45 + (big - .45) * 1.1, 0, 1)
col = np.array([.085, .285, .175])[None, None] * (.65 + .75 * big)[..., None] * (1 + rng.normal(0, .02, (n, n)))[..., None]; per = rng.normal(0, .13, (4, 8))[(y // (n // 4)), (x // (n // 8))]; col *= (1 + per)[..., None]
col = col * (1 - g[..., None] * .75) + np.array([.12, .125, .09]) * g[..., None] * .75
out('roof_green', col, blur(1 - lapse * .7 - lapse2 * .3 + big * .1, 1.2), 5, 1 - lapse * .55, np.clip(.20 + g * .62 + (big - .5) * .15, .08, 1))
# 共用細節貼圖：R=污斑 G=細刮痕/顆粒 B=大尺度變化 (網頁以世界座標取樣，打破重複)
save(np.dstack([STAIN[::2, ::2], norm01(SPECK[::2, ::2]), norm01(fbm(1024, 2, 7))]) * 255, 'grunge', 92)

# ================= 樹葉：掃描單葉 -> 樹枝卡片 (顏色+透明 / 法線) =================
def sprites(src, n=2048, amin=900, keep=None):
    """把掃描圖集拆成一片片葉子，統一成葉基在下、葉尖在上"""
    im = Image.open(f'{AS}/leaf/{src}_alpha.png'); al = np.asarray(im).astype(float); al = al if al.ndim == 2 else al[..., 0]; al = al / (65535 if al.max() > 255 else 255)
    n = al.shape[0]; dif = np.asarray(Image.open(f'{AS}/leaf/{src}_diff.jpg').convert('RGB').resize((n, n)), float) / 255; nor = np.asarray(Image.open(f'{AS}/leaf/{src}_nor.jpg').convert('RGB').resize((n, n)), float) / 255
    q = n // 512; lab = np.asarray(Image.fromarray((al * 255).astype('uint8')).resize((512, 512), Image.BOX)) > 60; seen = np.zeros_like(lab); R_ = []
    for sy, sx in np.argwhere(lab):
        if seen[sy, sx]: continue
        st = [(sy, sx)]; seen[sy, sx] = True; P = []
        while st:
            cy, cx = st.pop(); P.append((cy, cx))
            for yy in range(max(0, cy-1), min(512, cy+2)):
                for xx in range(max(0, cx-1), min(512, cx+2)):
                    if lab[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
        if len(P) * q * q < amin: continue
        P = np.array(P); y0, x0 = np.maximum(P.min(0) - 2, 0) * q; y1, x1 = np.minimum(P.max(0) + 3, 512) * q
        mk = np.zeros((512, 512), bool); mk[P[:, 0], P[:, 1]] = True; mk = np.asarray(Image.fromarray(mk).convert('L').filter(ImageFilter.MaxFilter(3)).resize((n, n)), float)[y0:y1, x0:x1] / 255
        R_.append((np.dstack([dif[y0:y1, x0:x1], al[y0:y1, x0:x1] * (mk > .3)]), nor[y0:y1, x0:x1], P * q - [y0, x0]))
    return R_
def rot(im, a, s): return im.rotate(a, Image.BICUBIC, expand=True).resize
def orient(sp, H=512, upright=False):
    O = []
    for c, nr, P in sp:
        Q = P - P.mean(0); w, v = np.linalg.eigh(Q.T @ Q); ax = v[:, 1]; t = Q @ ax; L = t.max() - t.min()
        if (t < t.min() + .15 * L).sum() > (t > t.max() - .15 * L).sum(): ax = -ax        # 較窄的一端當葉基
        ang = 0 if upright else math.degrees(math.atan2(ax[1], -ax[0]))
        C = Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8'), 'RGBA').rotate(ang, Image.BICUBIC, expand=True); N_ = Image.fromarray((nr * 255).astype('uint8')).rotate(ang, Image.BICUBIC, expand=True, fillcolor=(128, 128, 255))
        bb = C.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox(); C, N_ = C.crop(bb), N_.crop(bb); k = H / C.height; sz = (max(1, int(C.width * k)), H)
        A = np.asarray(C.resize(sz, Image.LANCZOS), float) / 255; m = np.asarray(N_.resize(sz, Image.LANCZOS), float) / 127.5 - 1; r = math.radians(ang); m = np.dstack([m[..., 0] * math.cos(r) - m[..., 1] * math.sin(r), m[..., 0] * math.sin(r) + m[..., 1] * math.cos(r), m[..., 2]]); O.append((A, m))
    return O
class Card:
    def __init__(s, n): s.n = n; s.c = np.zeros((n, n, 3)); s.a = np.zeros((n, n)); s.m = np.zeros((n, n, 3)); s.m[..., 2] = 1
    def put(s, sp, x, y, ang, L, shade=1, tint=(1, 1, 1), squash=1):
        """葉基放在 (x,y) (0..1, y 向上)，ang=0 朝上，順時針為正；L=葉長(相對卡片)"""
        A, m = sp; k = L * s.n / A.shape[0]; w, h = max(2, int(A.shape[1] * k * squash)), max(2, int(A.shape[0] * k)); q = lambda a, mode=None: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).resize((w, h), Image.LANCZOS).rotate(-ang, Image.BICUBIC, expand=True), float) / 255
        C = q(A); r = math.radians(-ang); mm = q(m * .5 + .5); mm = mm * 2 - 1; H, W = C.shape[:2]
        cx = x * s.n + math.sin(-r) * h / 2; cy = (1 - y) * s.n - math.cos(r) * h / 2; X, Y = int(cx - W / 2), int(cy - H / 2); x0, y0, x1, y1 = max(0, X), max(0, Y), min(s.n, X + W), min(s.n, Y + H)
        if x1 <= x0 or y1 <= y0: return
        C, mm = C[y0-Y:y1-Y, x0-X:x1-X], mm[y0-Y:y1-Y, x0-X:x1-X]; a = np.clip(C[..., 3] * 1.15, 0, 1)[..., None]
        tx, ty = random.gauss(0, .28), random.gauss(0, .28); N3 = np.dstack([mm[..., 0] * math.cos(r) - mm[..., 1] * math.sin(r) + tx, mm[..., 0] * math.sin(r) + mm[..., 1] * math.cos(r) + ty, np.maximum(mm[..., 2], .2)])
        S = np.s_[y0:y1, x0:x1]; s.c[S] = s.c[S] * (1 - a) + C[..., :3] * shade * np.array(tint) * a; s.m[S] = s.m[S] * (1 - a) + N3 * a; s.a[S] = s.a[S] * (1 - a[..., 0]) + a[..., 0]
    def twig(s, P, w0, w1, col=(.30, .24, .18)):
        S = 2; im = Image.new('L', (s.n * S,) * 2); d = ImageDraw.Draw(im); n = len(P)
        for i in range(n - 1): w = (w0 + (w1 - w0) * i / n) * s.n * S; d.line([(P[i][0] * s.n * S, (1 - P[i][1]) * s.n * S), (P[i+1][0] * s.n * S, (1 - P[i+1][1]) * s.n * S)], fill=255, width=max(2, int(w)))
        a = np.asarray(im.resize((s.n, s.n), Image.LANCZOS), float)[..., None] / 255; s.c = s.c * (1 - a) + np.array(col) * a; s.m = s.m * (1 - a) + np.array([0, 0, 1]) * a; s.a = s.a * (1 - a[..., 0]) + a[..., 0]
def atlas(name, cards, grid, n):
    N = n * grid; A = np.zeros((N, N, 4)); M = np.zeros((N, N, 3)); M[..., 2] = 1
    for k, c in enumerate(cards):
        S = np.s_[k // grid * n:(k // grid + 1) * n, k % grid * n:(k % grid + 1) * n]; w = c.a[..., None]; col = c.c / np.maximum(w, 1e-3) * (w > .02)
        for r in (2, 4, 8, 16, 32, 64): b = blur(c.c * (w > .3), r); bw = blur((w[..., 0] > .3).astype(float), r)[..., None]; col = np.where((w > .3) | (col.sum(2, keepdims=True) > 0), col, np.where(bw > .02, b / np.maximum(bw, 1e-4) / np.maximum(1, 1), 0))   # 顏色外擴，避免黑邊
        mean = (c.c.sum((0, 1)) / max(1, c.a.sum())); col = np.where(col.sum(2, keepdims=True) > 0, col, mean); A[S] = np.dstack([col, c.a]); M[S] = c.m
    M /= np.linalg.norm(M, axis=2, keepdims=True); Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8'), 'RGBA').save(f'{OUT}/{name}.png'); Image.fromarray((M * 127.5 + 127.5).astype('uint8')).save(f'{OUT}/{name}_n.jpg', quality=92)
    print(name, N, '覆蓋率', [round(float((c.a > .5).mean()), 2) for c in cards])
U = random.uniform
def path(x, y, a, L, bend, n=8):
    P = [(x, y)]
    for i in range(n): x += math.sin(a) * L / n; y += math.cos(a) * L / n; a += bend / n; P.append((x, y))
    return P
at = lambda P, t: tuple(P[int(t * (len(P) - 1) * .999)][k] * (1 - (t * (len(P) - 1) * .999) % 1) + P[int(t * (len(P) - 1) * .999) + 1][k] * ((t * (len(P) - 1) * .999) % 1) for k in (0, 1))
leafy = lambda S, a0, a1, f0, f1: [q for q in S if a0 < q[0].shape[1] / q[0].shape[0] < a1 and f0 < (q[0][..., 3] > .5).mean() < f1 and np.mean(q[0][..., 1][q[0][..., 3] > .5]) > np.mean(q[0][..., 2][q[0][..., 3] > .5]) + .03]     # 依長寬比/填滿率排除枝條與樹皮
SEA = leafy(orient(sprites('searsia_lucida'), 256), .3, .75, .5, .88); print('searsia', len(SEA))
JAC = orient(sprites('jacaranda_tree', amin=20000), 1024); print('jacaranda', len(JAC)); SH4 = leafy(orient(sprites('shrub_04'), 256), .22, .62, .42, .85); print('shrub', len(SH4)); PAC = leafy(orient(sprites('pachira_aquatica_01', amin=20000), 512), .72, 1.4, .2, .7); print('pachira', len(PAC))
def c_terminalia(n=1024):
    c = Card(n); mp = path(.5, 0, U(-.08, .08), .80, U(-.25, .25), 12); subs = []
    for i in range(15):
        t = .08 + .9 * i / 14; x, y = at(mp, t); sg = 1 if i % 2 else -1; L = (.46 - .30 * abs(t - .35)) * U(.75, 1.05) * (1 if t < .8 else .7); subs.append(path(x, y, sg * U(.75, 1.15), L, -sg * U(.2, .6), 8))
    for lay, sh in ((0, .55), (1, .80), (2, 1.0)):
        for P in subs + [mp]:
            for t in np.arange(.22, 1.01, .115 if P is not mp else .09):
                if random.random() < .30: continue
                x, y = at(P, min(t, .999)); x += U(-.012, .012); y += U(-.012, .012); a0 = U(0, 360); k = random.randint(4, 7)
                for j in range(k): g = U(.82, 1.15); c.put(random.choice(SEA), x, y, a0 + j * 360 / k + U(-18, 18), U(.050, .078), sh * U(.85, 1.1), (.74 * g, .92 * g, .50 * g) if random.random() > .04 else (1.1, .85, .35), U(.6, 1))
        if lay == 0:
            c.twig(mp, .010, .003)
            for P in subs: c.twig(P, .005, .002)
    return c
def c_rain(n=1024):
    c = Card(n); mp = path(.5, 0, U(-.1, .1), .62, U(-.5, .5), 10)
    for lay, sh in ((0, .55), (1, .78), (2, 1.0)):
        for i in range(8):
            t = .18 + .82 * i / 7 * U(.94, 1); x, y = at(mp, min(t, .999)); sg = 1 if (i + lay) % 2 else -1; g = U(.85, 1.12); c.put(random.choice(JAC), x, y, sg * (95 - 80 * t) + U(-22, 22), U(.30, .42), sh * U(.9, 1.08), (.70 * g, .84 * g, .50 * g), U(.75, 1))
        if lay == 0: c.twig(mp, .011, .003)
    return c
def c_shrub(n=1024, S=None, L=(.13, .19), tint=(.80, 1.0, .55), num=26):
    c = Card(n); tw = [path(.5 + U(-.08, .08), 0, a, U(.68, .84), -a * U(.2, .7), 9) for a in (-.62, -.3, 0, .3, .62)]
    for sh in (.45, .72, 1.0):
        for P in tw:
            for i in range(num // 3 + 3): t = U(.15, 1); x, y = at(P, min(t, .999)); g = U(.8, 1.15); c.put(random.choice(S), x, y, (1 if i % 2 else -1) * U(25, 85) * (1.1 - t * .6), U(*L), sh * U(.85, 1.1), tuple(v * g for v in tint), U(.65, 1))
        if sh < .5: [c.twig(P, .008, .003) for P in tw]
    return c
random.seed(5); atlas('leaf_terminalia', [c_terminalia() for _ in range(4)], 2, 1024); atlas('leaf_rain', [c_rain() for _ in range(4)], 2, 1024)
atlas('leaf_shrub', [c_shrub(S=SH4) for _ in range(2)] + [c_shrub(S=PAC, L=(.30, .42), num=9, tint=(.95, 1.02, .85)) for _ in range(2)], 2, 1024)
# 落葉 (4x2 片放進 4x4 格)
ca = []
for i in range(16): c = Card(256); g = U(.7, 1.1); c.put((SEA + SH4)[i % (len(SEA) + len(SH4))], .5, .06, 0, .88, 1, random.choice([(1.05*g,.70*g,.36*g),(.85*g,.52*g,.32*g),(1.15*g,.95*g,.35*g),(.62*g,.42*g,.30*g)])); ca.append(c)
atlas('leaf_litter', ca, 4, 256)
# 草叢 / 蕨
G_ = orient(sprites('grass_bermuda_01', amin=2500), 512, True); G_ = [g for g in G_ if g[0].shape[1] < g[0].shape[0] * 1.9]; FE = orient(sprites('fern_02', amin=8000), 512); print('grass', len(G_), 'fern', len(FE)); ca = []
for i in range(4):
    c = Card(512)
    for sh in (.55, .78, 1):
        for _ in range(13 if i < 3 else 4): g = U(.8, 1.2); c.put(random.choice(G_ if i < 3 else FE), U(.22, .78) if i < 3 else .5, 0, U(-26, 26) if i < 3 else U(-65, 65), U(.45, .95) if i < 3 else U(.6, .9), sh, (.95 * g, 1.0 * g, .68 * g) if i < 3 else (.8*g, .95*g, .7*g), 1)
    ca.append(c)
atlas('leaf_grass', ca, 2, 512)
# 蒲葵扇葉：放射狀摺葉，含摺線明暗與下垂裂片
n = 1024; y, x = np.mgrid[0:n, 0:n] / n; dx, dy = x - .5, .52 - y; ang = np.degrees(np.arctan2(dx, dy)); r = np.hypot(dx, dy); sg = 7.4; k = np.floor(ang / sg); f = ang / sg - k; rs = np.random.default_rng(3); ln = (.455 + rs.normal(0, .014, 60))[(k + 30).astype(int) % 60] * (1 - .20 * np.clip(np.abs(ang) - 95, 0, 60) / 60); split = .24
wd = np.where(r < split, .5, .5 * np.clip((ln - r) / (ln - split), 0, 1) ** .6); a = np.clip((wd - np.abs(f - .5)) * r * np.radians(sg) * n / 1.4 + .4, 0, 1) * (np.abs(ang) < 142) * (r < ln); a = np.maximum(a, (np.abs(dx) < .008) * (dy < 0) * (dy > -.48)); fold = np.where(f < .5, 1, -1); fib = fbm(n, 60, 3); sh = (.80 + .20 * fold + .22 * (fib - .5)) * (.75 + .6 * r) * (1 + rs.normal(0, .07, 60)[(k + 30).astype(int) % 60]); tip = np.clip((r / ln - .82) * 5, 0, 1)[..., None]
col = (np.array([.20, .30, .11]) * (1 - tip) + np.array([.42, .34, .17]) * tip) * sh[..., None]; c = Card(n); c.a = a; c.c = np.clip(col, 0, 1) * a[..., None]; t = np.radians(ang); c.m = np.dstack([fold * .55 * np.cos(t), -fold * .55 * np.sin(t), np.ones_like(t)]); atlas('leaf_palm', [c], 1, n)

# ================= 貼花 (4x4 格，含透明)：裂縫、修補、油漬、水漬、輪胎痕 =================
def cell(f, n=512): col, a = f(n); return np.dstack([np.broadcast_to(np.array(col, float), (n, n, 3)) if np.ndim(col) < 3 else col, np.clip(a, 0, 1)])
def fade(n, p=.08): t = np.linspace(0, 1, n); e = np.clip(np.minimum(t, 1 - t) / p, 0, 1); return e[None] * e[:, None]
def crack(seed):
    def f(n):
        rs = random.Random(seed); im = Image.new('L', (n * 2, n * 2)); d = ImageDraw.Draw(im)
        def go(x, y, a, L, w, dep):
            while L > 0 and 0 < x < 2 * n and 0 < y < 2 * n:
                a += rs.gauss(0, .24); s = rs.uniform(8, 26); u, v = x + math.cos(a) * s, y + math.sin(a) * s; d.line([(x, y), (u, v)], fill=255, width=max(1, int(w * rs.uniform(.6, 1.5)))); x, y = u, v; L -= s
                if dep < 3 and rs.random() < .09: go(x, y, a + rs.choice((-1, 1)) * rs.uniform(.6, 1.3), L * rs.uniform(.2, .6), w * .6, dep + 1)
        go(30, rs.uniform(.3, .7) * 2 * n, rs.uniform(-.2, .2), 2.4 * n, 5, 0); a = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255; soft = np.asarray(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)), float) / 255
        return (.045, .045, .048), (a * .92 + soft * .5) * fade(n)
    return f
def blob(col, lo, hi, amt, c=3, seed=0):
    def f(n): b = fbm(n, c, 6); yy, xx = np.mgrid[-1:1:n*1j, -1:1:n*1j]; return col, np.clip((b * 1.1 - np.hypot(xx, yy) ** 2 * .62 - lo) / (hi - lo), 0, 1) * amt * (.75 + .5 * fbm(n, 30, 4))
    return f
def patch(seed):
    def f(n): e = np.linspace(-1, 1, n); w = (fbm(n, 6, 4) - .5) * .06; d = np.maximum(np.abs(e[None]) - .86, np.abs(e[:, None]) - .86) + w; a = np.clip(-d * 60, 0, 1); rim = np.exp(-(d * 45) ** 2); g = (.135 + .06 * fbm(n, 40, 4))[..., None] * np.ones(3); return g * (1 - rim[..., None] * .6), np.clip(a * .62 + rim * .6, 0, 1)
    return f
def tyre(n): e = np.linspace(-1, 1, n); r = np.exp(-(np.abs(np.abs(e) - .55) / .14) ** 4)[None] * np.ones((n, 1)); return (.05, .05, .052), r * (.35 + .6 * fbm(n, 5, 6)) * np.clip((1 - np.abs(e)) * 2, 0, 1)[:, None] * .22
def leak(seed):
    def f(n): s = streaks(n, seed); t = np.linspace(1, 0, n)[:, None]; e = np.clip((1 - np.abs(np.linspace(-1, 1, n))) * 4, 0, 1)[None]; return (.075, .072, .058), np.clip(s * 1.5 - .35, 0, 1) * t ** 1.4 * e * .72
    return f
def moss(n): e = np.linspace(1, 0, n)[:, None]; return np.array([.10, .125, .06]) * (.6 + .9 * fbm(n, 40, 4))[..., None], np.clip(fbm(n, 5, 6) * 1.6 - .55 - np.linspace(0, .9, n)[::-1][:, None], 0, 1) * np.clip((1 - np.abs(np.linspace(-1, 1, n))) * 5, 0, 1)[None]
cs = [crack(1), crack(2), crack(3), crack(4), patch(1), patch(2), blob((.03,.03,.034), .30, .62, .62), blob((.035,.034,.036), .34, .55, .5, 5), tyre, tyre, blob((.10,.085,.06), .25, .7, .55, 4), blob((.30,.29,.27), .32, .6, .35, 6), leak(1), leak(2), leak(3), moss]
A = np.zeros((2048, 2048, 4))
for k, f in enumerate(cs): A[k // 4 * 512:(k // 4 + 1) * 512, k % 4 * 512:(k % 4 + 1) * 512] = cell(f)
Image.fromarray((A * 255).clip(0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/decals.png')

# ---- 匯入的掃描物件貼圖 (冷氣、人孔蓋、配電箱、罩著的車) ----
for a, src, nm in (('exterior_aircon_unit', 'exterior_aircon_unit_01', 'ph_aircon'), ('water_manhole_cover', 'water_manhole_cover', 'ph_manhole'), ('utility_box_01', 'utility_box_01', 'ph_utilbox')):
    for k, e in (('diff', ''), ('nor_gl', '_n'), ('arm', '_arm')): Image.open(f'{AS}/{a}/textures/{src}_{k}_1k.jpg').convert('RGB').save(f'{OUT}/{nm}{e}.jpg', quality=90)
# 太陽能板：6x10 電池片
n = 512; y, x = np.mgrid[0:n, 0:n]; cx, cy = x % (n / 6), y % (n / 10); ln = (np.minimum(cx, n / 6 - cx) < 1.6) | (np.minimum(cy, n / 10 - cy) < 1.6); fr = (np.minimum(np.minimum(x, n - x), np.minimum(y, n - y)) < 7); fine = (cx % 9 < 1) * .03
col = np.where(ln[..., None], .32, np.array([.030, .050, .115]) * (.85 + .3 * fbm(n, 6, 3))[..., None] + fine[..., None]); col = np.where(fr[..., None], .62, col); out('solar', col, None, 1, None, np.where(fr, .4, .14))

# ---- 招牌 ----
def kid(d, x, y, s, c):
    d.ellipse([x-s, y-s*2.2, x+s, y-s*.2], fill=(255, 224, 200)); d.pieslice([x-s*1.1, y-s*2.4, x+s*1.1, y-s*.4], 180, 360, fill=c)
    d.rounded_rectangle([x-s*.7, y-s*.2, x+s*.7, y+s*1.3], int(s*.3), fill=c); d.line([x-s*.7, y+s*.2, x-s*1.5, y-s*.6], fill=(255,224,200), width=int(s*.3)); d.line([x+s*.7, y+s*.2, x+s*1.5, y-s*.6], fill=(255,224,200), width=int(s*.3))
    for q in (-.35, .35): d.ellipse([x+q*s-3, y-s*1.2-3, x+q*s+3, y-s*1.2+3], fill=(50, 40, 40))
def grad(w, h, a, b):
    t = np.linspace(0, 1, w)[None, :, None]; return Image.fromarray(np.repeat(np.array(a)*(1-t) + np.array(b)*t, h, 0).astype('uint8'))
im = grad(2048, 384, (150,160,205), (112,140,200)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 300, 384], fill=(238, 128, 62)); d.ellipse([60, 90, 240, 270], outline=(255,236,210), width=16); d.ellipse([105, 135, 195, 225], fill=(255,236,210))
for x, t, e in [(340,'人文','Humanity'), (690,'科技','Technology'), (1230,'國際觀','International perception')]:
    d.text((x, 70), t, font=F(HEI, 120), fill=(44, 52, 92)); d.text((x, 235), e, font=F(HEI, 46), fill=(245, 248, 255))
for x, y, r in [(1010,150,52),(1070,120,60),(1130,165,48),(1080,200,40)]: d.ellipse([x-r, y-r*.7, x+r, y+r*.7], fill=(62, 104, 122))
kid(d, 1770, 200, 58, (226,104,60)); kid(d, 1930, 200, 58, (206,70,84)); im.save(f'{OUT}/banner_main.jpg', quality=90)
im = grad(1024, 420, (30,150,205), (84,200,232)); d = ImageDraw.Draw(im)
d.text((50, 30), '創意', font=F(HEI, 150), fill=(18, 58, 92)); d.text((50, 205), '多元', font=F(HEI, 150), fill=(18, 58, 92)); d.text((440, 340), 'Multi-Creativity', font=F(HEI, 58), fill='white')
kid(d, 600, 190, 62, (240,190,60)); kid(d, 830, 190, 62, (214,64,72)); im.save(f'{OUT}/banner_multi.jpg', quality=90)
im = Image.new('RGB', (1024, 800), (222, 28, 52)); d = ImageDraw.Draw(im)
d.text((512, 150), '歡迎蒞臨', font=F(HEI, 190), fill='white', anchor='mm')
for i, t in enumerate(['高雄市立文山高級中學', '人文 ‧ 科技 ‧ 國際觀', '創意多元  適性揚才']): d.text((512, 370 + i * 140), t, font=F(HEI, 88), fill=(255, 226, 90) if i == 0 else 'white', anchor='mm')
a = np.array(im); a[::8] = a[::8] * .8; a[:, ::8] = a[:, ::8] * .8; Image.fromarray(a).save(f'{OUT}/led.jpg', quality=88)
def vert(name, t, w, h, bg, fg, font=HEI, k=.8):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); s = h / len(t)
    for i, c in enumerate(t): d.text((w/2, s*(i+.5)), c, font=F(font, int(min(w, s) * k)), fill=fg, anchor='mm')
    im.save(f'{OUT}/{name}.jpg', quality=90)
vert('sign_visitor', '會客請登記', 128, 640, (248,248,248), (26,40,120), KAI)
# 路燈旗：照「正門-入口」「正門-警衛室」。看不清的字只畫筆畫，人物與狗畫成示意圖案
def flag(name, paint):
    W, H = 512, 1464; im = Image.new('RGB', (W * 2, H * 2), (232,230,224)); d = ImageDraw.Draw(im); r = random.Random(name); P = lambda *q: [v * 2 * (W if i % 2 == 0 else H) for i, v in enumerate(q)]
    def glyph(x, y, s, c, w=9):                                             # 一個字大小的筆畫，x、y 為中心，s 為佔旗寬的比例
        k = s * W / H
        for _ in range(3): v = y + r.uniform(-.42, .42) * k; d.line(P(x - s * .4, v, x + s * .4, v), fill=c, width=w)
        for _ in range(2): u = x + r.uniform(-.34, .34) * s; d.line(P(u, y - k * .44, u + r.uniform(-.1, .1) * s, y + k * .44), fill=c, width=w)
    paint(im, d, P, glyph, r); navy = (34,40,84); d.polygon(P(0, .815, .25, .835, .5, .842, .75, .835, 1, .815, 1, 1, 0, 1), fill=navy)
    for i in range(11): glyph(.10 + i * .08, .873, .062, (226,226,232), 5)
    for i in range(3): x = .38 + i * .12; d.ellipse(P(x - .045, .908 - .0157, x + .045, .908 + .0157), outline=(226,226,232), width=9); glyph(x, .908, .035, (226,226,232), 5)
    for a, b in ((0, .038), (.945, 1)): d.rectangle(P(0, a, 1, b), fill=(228,227,222))                 # 上下車縫的白色桿套
    for y in (.040, .943): d.line(P(0, y, 1, y), fill=(176,174,170), width=4)
    im.resize((W, H), Image.LANCZOS).save(f'{OUT}/{name}.jpg', quality=92)
def flag_defense(im, d, P, glyph, r):
    d.polygon(P(0, .04, .80, .04, .90, .10, .80, .165, .45, .19, .28, .235, .22, .27, 0, .27), fill=(178,34,44)); d.ellipse(P(.02, .055, .20, .118), fill=(196,212,226))
    for x, t in ((.33, '全'), (.64, '民')): d.ellipse(P(x - .155, .135 - .0542, x + .155, .135 + .0542), fill=(238,188,66)); d.text(P(x, .134), t, font=F(HEI, 210), fill=(96,58,30), anchor='mm')
    d.text(P(.5, .295), '挺', font=F(HEI, 700), fill=(34,36,34), anchor='mm', stroke_width=8, stroke_fill=(34,36,34)); d.text(P(.5, .475), '國防', font=F(HEI, 370), fill=(44,50,112), anchor='mm', stroke_width=6, stroke_fill=(44,50,112))
    for row, (y, n) in enumerate(((.585, 2), (.635, 4), (.690, 5))):         # 一群揮手的人
        for i in range(n):
            x = .5 + (i - (n - 1) / 2) * .165 + r.uniform(-.02, .02); c = r.choice(((206,70,72),(236,170,150),(240,196,120),(88,96,120),(224,120,120),(196,214,200))); d.ellipse(P(x - .085, y + .012, x + .085, y + .085), fill=c); d.ellipse(P(x - .055, y - .020, x + .055, y + .020), fill=(238,196,166)); d.chord(P(x - .058, y - .023, x + .058, y + .016), 180, 360, fill=r.choice(((58,42,38),(96,58,40),(208,170,70)))); [d.ellipse(P(x + s * .022 - .007, y + .002, x + s * .022 + .007, y + .007), fill=(40,30,30)) for s in (-1, 1)]
    for i in range(9): glyph(.30 + i * .05, .795, .038, (120,118,116), 3)
def flag_rabies(im, d, P, glyph, r):
    a = np.linspace(0, 1, im.height)[:, None, None] ** 1.2; im.paste(Image.fromarray((np.array([[[214,92,58]]]) * (1 - a) + np.array([[[246,190,40]]]) * a).repeat(im.width, 1).astype('uint8')))
    d.rectangle(P(0, .04, 1, .062), fill=(188,36,40))
    for k, y in enumerate((.085, .255, .420)):                              # 三格示意圖：狗，下方黑底白字
        d.rectangle(P(.07, y, .49, y + .098), fill=(240,240,236)); d.rectangle(P(.07, y + .098, .49, y + .140), fill=(38,34,36)); u, v = .27, y + .056; ink = (44,40,42)
        d.ellipse(P(u - .10, v - .012, u + .09, v + .013), fill=ink); d.ellipse(P(u + .06, v - .030, u + .14, v - .004), fill=ink); [d.line(P(u + q, v, u + q + (.02 if k == 1 else -.01), v + .034), fill=ink, width=13) for q in (-.08, -.05, .04, .07)]; d.line(P(u - .09, v - .004, u - .14, v - .024), fill=ink, width=10)
        for i in range(3): d.rectangle(P(.115 + i * .12, y + .106, .205 + i * .12, y + .132), fill=(236,236,232)); glyph(.16 + i * .12, y + .119, .06, (50,46,48), 5)
    for i in range(12): glyph(.575, .085 + i * .036, .062, (252,226,170), 6)
    for i in range(5): y = .100 + i * .054; d.rectangle(P(.69, y - .025, .92, y + .025), fill=(222,228,238)); glyph(.805, y, .15, (56,66,126), 11)
    d.text(P(.80, .435), '3', font=F(HEI, 330), fill=(204,54,34), anchor='mm', stroke_width=12, stroke_fill=(250,220,120))
    for i in range(2): y = .545 + i * .062; d.rectangle(P(.69, y - .028, .92, y + .028), fill=(222,228,238)); glyph(.805, y, .16, (56,66,126), 11)
    d.polygon(P(.42, .60, .60, .60, .66, .79, .46, .79), fill=(92,100,124)); d.polygon(P(.74, .62, .92, .62, .84, .79, .66, .79), fill=(112,112,140)); d.ellipse(P(.40, .775, .68, .822), fill=(132,52,40)); d.ellipse(P(.62, .775, .90, .822), fill=(132,52,40))      # 大人的腿與腳邊的狗
    d.ellipse(P(.12, .735, .36, .790), fill=(150,88,44)); d.ellipse(P(.10, .700, .24, .748), fill=(166,98,50)); [d.polygon(P(x, .690, x + .05, .712, x - .01, .722), fill=(116,62,34)) for x in (.12, .20)]
flag('flag_a', flag_defense); flag('flag_b', flag_rabies)
im = Image.new('RGB', (256, 320), (246,246,246)); d = ImageDraw.Draw(im); d.ellipse([48,16,208,176], outline=(214,24,36), width=20); d.rectangle([84,88,172,106], fill=(30,30,30)); d.line([74,42,182,150], fill=(214,24,36), width=18)
d.rectangle([0,200,256,320], fill=(214,24,36)); d.text((128,260), '全面禁菸', font=F(HEI, 56), fill='white', anchor='mm'); im.save(f'{OUT}/nosmoke.jpg', quality=90)
# 圍牆海報 (抽象榜單與照片)
im = Image.new('RGB', (2048, 256), (236,238,242)); d = ImageDraw.Draw(im); x = 0
while x < 2048:
    w = random.choice([200, 260, 320]); c = random.choice([(52,84,150),(226,120,70),(70,150,130),(196,60,80),(240,190,70)])
    d.rectangle([x+6, 8, x+w-6, 248], fill=(250,250,250)); d.rectangle([x+6, 8, x+w-6, 52], fill=c)
    if random.random() < .5:
        for r in range(9):
            for q in range(x+20, x+w-40, 48): d.rectangle([q, 66+r*20, q+random.randint(18, 38), 75+r*20], fill=(110,116,140))
    else:
        for r in range(3):
            for q in range(x+16, x+w-60, 64): d.rectangle([q, 64+r*60, q+56, 116+r*60], fill=tuple(random.randint(90, 215) for _ in range(3)))
    x += w
im.save(f'{OUT}/posters.jpg', quality=88)
print(len(os.listdir(OUT)), 'textures', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')

# ---- 立柱金字輪廓：標楷體的筆畫靠 hinting 定位，Blender 不支援，所以在此用 FreeType 描邊 ----
import json
def outline(ch, S=320, pad=40, font=KAI):
    f = F(font, S); im = Image.new('L', (S + 2*pad, S + 2*pad)); ImageDraw.Draw(im).text((pad, pad), ch, font=f, fill=255)
    a = np.asarray(im, float) / 255 - .5; a[a == 0] = 1e-6; link = {}
    P = a > 0; act = np.argwhere(~((P[:-1,:-1] == P[1:,:-1]) & (P[:-1,:-1] == P[:-1,1:]) & (P[:-1,:-1] == P[1:,1:])))
    for y, x in act:                                     # marching squares，實心側固定在同一邊
        c = [(x,y),(x+1,y),(x+1,y+1),(x,y+1)]; v = [a[q[1], q[0]] for q in c]; ins = []; outs = []
        for i in range(4):
            j = (i+1) % 4
            if (v[i] > 0) != (v[j] > 0): (outs if v[i] > 0 else ins).append((min(c[i], c[j]), max(c[i], c[j])))
        for s, e in zip(ins, outs if len(outs) == 1 else outs[::-1]): link[s] = e
    def pos(k): (p, q) = k; u, w = a[p[1], p[0]], a[q[1], q[0]]; t = u / (u - w); return (p[0] + (q[0]-p[0])*t, p[1] + (q[1]-p[1])*t)
    def dp(L, tol):
        if len(L) < 3: return L
        (x0,y0),(x1,y1) = L[0], L[-1]; n = math.hypot(x1-x0, y1-y0) or 1e-9
        d = [abs((x-x0)*(y1-y0) - (y-y0)*(x1-x0)) / n if n > 1e-6 else math.hypot(x-x0, y-y0) for x, y in L]; i = int(np.argmax(d))
        return [L[0], L[-1]] if d[i] < tol else dp(L[:i+1], tol)[:-1] + dp(L[i:], tol)
    out = []
    while link:
        s, e = link.popitem(); L = [pos(s)]
        while e in link: L.append(pos(e)); e = link.pop(e)
        if len(L) < 8: continue
        h = len(L)//2; L = dp(L[:h+1], .45)[:-1] + dp(L[h:] + L[:1], .45)[:-1]
        out.append([(round((x-pad)/S - .5, 4), round(.5 - (y-pad)/S, 4)) for x, y in L])
    return {'adv': f.getlength(ch) / S, 'loops': out}
G = {c: outline(c) for c in dict.fromkeys('高雄市立文山高級中學縣長楊秋興題高雄市鳳山區文衡路51號生活動心圖書資訊大樓館')}
G.update({'H' + c: outline(c, font=HEI) for c in '公園路慢'})      # 路面標字用黑體
json.dump(G, open(f'{OUT}/glyphs.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(G), 'glyphs', sum(len(l) for g in G.values() for l in g['loops']), 'pts')

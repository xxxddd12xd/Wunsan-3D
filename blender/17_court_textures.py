"""圖書資訊大樓下方穿堂與後方魚池庭園的貼圖。用法: python 17_court_textures.py（約 40 秒；第一次會下載世界地圖輪廓）
顏色取樣自「圖資大樓穿堂參考」的 2014 年照片；圖案重新繪製，照片本身（尤其是入鏡的人）不進貼圖。國界與海岸線用 Natural Earth 1:110m（公有領域）
輸出 textures/tile_court（淺灰地磚）、aggregate_dk（地坪的褐灰洗石子帶）、aggregate_col（圓柱、池緣的黑白洗石子）、tile_map（地圖牆的橫貼小磚）、tile_amber（花台與補救教學教室的土黃長磚）、tile_wing（方柱、大梁的直貼磚）、
slate_plank（庭園邊的板岩紋鋪面）、paver_court（人字鋪的灰磚夾小石磚）、wall_strip（天花的條板）、sign_map（世界地圖牆）、sign_wrap（五洲圓柱）、sign_e 與 court_signs.json（門牌、畫框、旗子）、leaf_bamboo"""
import json, math, os, random, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/textures'; FD = 'C:/Windows/Fonts/'; HEI, KAI, LAT = FD + 'msjhbd.ttc', FD + 'kaiu.ttf', FD + 'segoeui.ttf'; rng = np.random.default_rng(17); random.seed(17)
C = lambda *c: np.array(c, float); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); over = lambda c, m, k: c * (1 - m[..., None]) + k * m[..., None]; U = random.uniform
def noise(w, h, a, b):
    """可左右、上下接續的亂數雲；a x b 格"""
    g = np.pad(rng.random((b, a)), 3, mode='wrap'); sx, sy = w // a, h // b; im = Image.fromarray((g * 255).astype('uint8')).resize((sx * (a + 6), sy * (b + 6)), Image.BICUBIC).crop((3 * sx, 3 * sy, 3 * sx + sx * a, 3 * sy + sy * b)); return np.asarray(im.resize((w, h)), float) / 255
def fbm(w, h, a, b, o): return sum(noise(w, h, min(w, a * 2 ** k), min(h, b * 2 ** k)) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
def save(name, col, h, rough, k=1., ao=None):
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * k, gy * k, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); f = lambda a: np.clip(a, 0, 255).astype('uint8')
    Image.fromarray(f(col)).save(f'{OUT}/{name}.jpg', quality=92); Image.fromarray(f(N * 127.5 + 127.5)).save(f'{OUT}/{name}_n.jpg', quality=92); Image.fromarray(f(np.dstack([(np.ones_like(h) if ao is None else ao) * 255, rough * 255, h * 0]))).save(f'{OUT}/{name}_arm.jpg', quality=90); print(name, col.reshape(-1, 3).mean(0).round())
def cells(n, k):
    """可接續的泰森多邊形：n 像素見方分成 k x k 個小石子。回傳 (到最近中心的距離, 次近 - 最近, 編號)，距離以格為單位"""
    J = rng.random((k, k, 2)) * .8 + .1; y, x = (np.mgrid[0:n, 0:n] + .5) / n * k; i, j = x.astype(int), y.astype(int); a = np.full((n, n), 9.); b = a.copy(); w = np.zeros((n, n), int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): p, q = (i + di) % k, (j + dj) % k; d = np.hypot(i + di + J[q, p, 0] - x, j + dj + J[q, p, 1] - y); m = d < a; b = np.where(m, a, np.minimum(b, d)); w = np.where(m, q * k + p, w); a = np.minimum(a, d)
    return a, b - a, w

# ============ 洗石子：1 m 見方 ============
def pebbles(name, k, cement, stones, share, var, size=(.30, .62), n=1024, dirt=.12):
    a, e, w = cells(n, k); r = rng.uniform(*size, k * k)[w]; keep = (rng.random(k * k) < share)[w]; m = ss(0, .10, r - a) * ss(.02, .12, e) * keep; S = C(*stones[0]) * 0 + np.array(stones, float)[rng.integers(0, len(stones), k * k)][w] * rng.uniform(1 - var, 1 + var, k * k)[w][..., None]
    g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 128, 128, 3); c = C(*cement) * (.86 + .28 * g2)[..., None]; c = over(c, m, S * (.88 + .24 * g2)[..., None]); c = c * (1 - dirt + 2 * dirt * g1)[..., None]; h = m * np.sqrt(np.clip(1 - (a / r) ** 2, 0, 1)) * 3.2 + g2 * .8; save(name, c, h, .86 - .22 * m, .55, .72 + .28 * np.clip(m + e, 0, 1))
pebbles('aggregate_col', 104, (196, 197, 196), ((92, 95, 100), (128, 130, 133), (164, 160, 152), (146, 137, 124), (108, 111, 116)), .60, .16)                       # 1 cm 左右的黑、灰、褐色小石子嵌在白水泥裡（P1070819）
pebbles('aggregate_dk', 96, (143, 142, 141), ((160, 161, 166), (126, 125, 124), (184, 183, 181), (146, 138, 126), (106, 107, 111)), .92, .12, (.42, .74), dirt=.18)

# ============ 地磚、牆磚 ============
def tiles(name, n, k, r, base, joint, gap, var, dirt, bond=0., rough=.42, tilt=.0, bump=5.):
    y, x = np.mgrid[0:n, 0:n]; fy = (y + .5) / n * r; j = fy.astype(int); fx = ((x + .5) / n * k + (j % 2) * bond) % k; i = fx.astype(int); px, py = n / k, n / r; d = np.minimum(np.minimum(fx - i, 1 - fx + i) * px, np.minimum(fy - j, 1 - fy + j) * py); g = gap / 2
    m, b = np.clip((d - g) / 1.4, 0, 1), np.clip((d - g) / 3, 0, 1); rnd, rn2 = rng.random((r, k))[j, i], rng.random((r, k))[j, i]; g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 64, 64, 4)
    c = C(*base) * (1 - var / 2 + var * rnd)[..., None] * (1 + (rn2[..., None] - .5) * C(.03, 0, -.04)) * (.90 + .12 * g1 + .08 * g2)[..., None]; c = over(c, ss(.50, .80, g1 * .6 + g2 * .4) * dirt, C(104, 100, 92)); c = c * m[..., None] + C(*joint) * (.75 + .45 * g2)[..., None] * (1 - m[..., None])
    save(name, c, b * bump + rnd * tilt + g2 * .6, np.where(m > .5, rough + .22 * g2 + .08 * rn2, .92), .5, .6 + .4 * m)
tiles('tile_court', 1024, 2, 2, (179, 180, 185), (118, 117, 116), 4, .05, .22, rough=.46, bump=2.5)              # 1.2 m 見方：60 公分霧面地磚
tiles('tile_map', 2048, 10, 40, (170, 165, 155), (150, 146, 138), 5, .06, .14, .5)                                # 2.4 m 見方：24 x 6 公分橫貼
tiles('tile_amber', 2048, 10, 40, (208, 160, 102), (214, 200, 172), 5, .07, .12, rough=.5)                       # 2.4 m 見方：土黃長磚橫貼、淺色縫（P1070698、805）
tiles('tile_wing', 2048, 40, 10, (178, 166, 148), (140, 131, 118), 5, .07, .16)                                   # 2.4 m 見方：6 x 24 公分直貼
n = 1024; y, x = (np.mgrid[0:n, 0:n] + .5) / n; f = (y * 10) % 1; rib = ss(.0, .05, f) * ss(.88, .83, f); g1, g2 = fbm(n, n, 4, 4, 4), fbm(n, n, 64, 64, 3); s = (np.floor(y * 10) * .37 + x * .5) % 1; seam = 1 - ss(.0, .003, np.minimum(s, 1 - s))
save('wall_strip', C(186, 186, 181) * (.90 + .12 * g1 + .06 * g2)[..., None] * (.66 + .34 * rib)[..., None] * (1 - .35 * seam)[..., None], rib * 7 - seam * 1.5, .50 + .1 * g2, .8, .45 + .55 * rib)          # 1 m 見方：10 公分條板，板間凹縫

# ============ 板岩紋鋪面：1.2 x .30 m 長條，表面鑿成順長向的粗溝 ============
n = 2048; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2.4; j = (y / .30).astype(int); u = (x + (j % 2) * .6) % 2.4; i = (u / 1.2).astype(int); fx, fy = u - i * 1.2, y - j * .30; d = np.minimum(np.minimum(fx, 1.2 - fx), np.minimum(fy, .30 - fy)) * n / 2.4; m = ss(3, 8, d + (fbm(n, n, 64, 64, 3) - .5) * 6)
rnd = rng.random((8, 2))[j, i]; ph = rng.random((8, 2, 1))[j, i, 0] * 9; run = noise(n, n, 16, 256); r2 = noise(n, n, 32, 512); g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 128, 128, 3); gr = ss(.30, .72, .5 + .5 * np.sin(fy * 210 + ph + (run - .5) * 7)) * .6 + r2 * .4
col = C(126, 126, 128) * (.72 + .26 * rnd + .16 * g1)[..., None] * (.70 + .42 * gr)[..., None] * (.92 + .16 * g2)[..., None]; col = over(col, ss(.55, .8, g1) * .25, C(96, 90, 78)); col = col * m[..., None] + C(52, 50, 46) * (.7 + .6 * g2)[..., None] * (1 - m[..., None]); save('slate_plank', col, m * 7 + gr * 4 * m + g2, .82 + .1 * g2, .5, .5 + .5 * m)

# ============ 灰磚人字鋪：1.6 m 見方，單元 20 x 10 公分；部分磚是兩塊 10 公分的小石磚（P1070777） ============
n = 2048; k = 16; q = n // k; y, x = np.mgrid[0:n, 0:n]; i, j = x // q, y // q; fx, fy = (x % q + .5) / q, (y % q + .5) / q; t = (i - j) % 4
bi, bj = np.where(t == 1, i - 1, i) % k, np.where(t == 2, j - 1, j) % k; lo = np.where(t == 1, 1., 0.); peb = ((t == 0) | (t == 1)) & (bj % 4 == (bi // 4) % 2 * 2)                # 橫磚裡每隔幾列一塊小石磚
L_ = np.where((t == 1) & ~peb, 9, fx); R_ = np.where((t == 0) & ~peb, 9, 1 - fx); T_ = np.where(t == 2, 9, fy); B_ = np.where(t == 3, 9, 1 - fy); d = np.minimum(np.minimum(L_, R_), np.minimum(T_, B_)) * q; g1, g2, g3 = fbm(n, n, 4, 4, 5), fbm(n, n, 128, 128, 4), rng.random((n, n)); m = ss(4, 9, d + (g2 - .5) * 5)
rnd = rng.random((k, k))[bj, bi]; a, e, w = cells(n, 190); st = np.array(((176, 174, 168), (120, 118, 114), (92, 90, 88), (150, 142, 130)), float)[rng.integers(0, 4, 190 * 190)][w] * ss(.02, .20, e)[..., None]; col = C(124, 122, 121) * (.82 + .30 * rnd)[..., None] * (.84 + .30 * g2)[..., None] * (.92 + .16 * g3)[..., None]
col = np.where(peb[..., None], st * (.8 + .3 * g2)[..., None], col) * (.86 + .24 * g1)[..., None]; moss = ss(.50, .66, fbm(n, n, 16, 16, 4)); J = over(C(74, 68, 56) * (.7 + .6 * g2)[..., None], moss, C(78, 92, 44) * (.7 + .6 * g2)[..., None]); col = col * m[..., None] + J * (1 - m[..., None]); save('paver_court', col, m * 7 + np.where(peb, ss(0, .4, e) * 3, g2 * 1.2) + rnd, .80 + .12 * g2, .5, .55 + .45 * m)

# ============ 世界地圖 ============
NE = HERE + '/assets/ne_110m_countries.json'
if not os.path.exists(NE): os.makedirs(os.path.dirname(NE), exist_ok=True); urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson', NE)
LAND = []                                                                          # (洲, 國家編號, 外環)
for a, f in enumerate(json.load(open(NE, encoding='utf8'))['features']): g = f['geometry']; LAND += [(f['properties']['CONTINENT'], a, p[0]) for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']])]
merc = lambda b: math.log(math.tan(math.pi / 4 + math.radians(max(-80, min(83.5, b))) / 2)); Y0, Y1 = merc(80), merc(-58)
def world(D, x, y, w, h, west, fill, line=None, lw=1):
    """把各國畫進 (x, y, w, h)；west 為左緣經度"""
    for cont, a, P in LAND:
        if cont == 'Antarctica': continue
        for sh in (-360, 0, 360):
            Q = [(x + (lo + sh - west) / 360 * w, y + (merc(la) - Y0) / (Y1 - Y0) * h) for lo, la in P]
            if max(p[0] for p in Q) < x or min(p[0] for p in Q) > x + w: continue
            Q = [(min(x + w, max(x, p)), min(y + h, max(y, q))) for p, q in Q]; D.polygon(Q, fill=fill(cont, a)); line and D.line(Q + Q[:1], fill=line, width=lw)
def grad(im, box, stops):
    a, b, c, d = map(int, box); t = np.linspace(0, 1, d - b); A = np.dstack([np.interp(t, [s for s, _ in stops], [k[i] for _, k in stops])[:, None].repeat(c - a, 1) for i in range(3)]); im.paste(Image.fromarray(np.clip(A + rng.normal(0, 2.5, A.shape), 0, 255).astype('uint8')), (a, b))
font = lambda f, s: ImageFont.truetype(f, max(6, int(s)))
def scenic(w, h, k):
    """小風景示意圖：天空、地平線、地標剪影"""
    im = Image.new('RGB', (w, h)); sky = random.choice((((26, 62, 140), (120, 164, 214)), ((70, 120, 190), (206, 220, 232)), ((36, 30, 70), (220, 130, 80)), ((90, 140, 200), (226, 214, 190)))); grad(im, (0, 0, w, h), ((0, sky[0]), (.65, sky[1]), (1, sky[1]))); D = ImageDraw.Draw(im); g = h * U(.62, .8); land = random.choice(((58, 88, 44), (150, 116, 72), (36, 70, 110), (96, 92, 84), (150, 66, 40))); dk = tuple(int(c * U(.25, .5)) for c in land); s = random.choice(((206, 190, 160), (232, 228, 218), (176, 84, 60), (120, 112, 104), dk)); X = w * U(.4, .6)
    if k % 8 == 0: D.polygon([(X - w * .3, g), (X, g - h * .46), (X + w * .3, g)], fill=s); D.polygon([(X, g - h * .46), (X + w * .3, g), (X + w * .06, g)], fill=tuple(int(c * .7) for c in s))
    elif k % 8 == 1: [D.rectangle([X + i * w * .085 - 2, g - h * .4, X + i * w * .085 + w * .03, g], fill=s) for i in range(-3, 4)]; D.polygon([(X - w * .32, g - h * .4), (X, g - h * .56), (X + w * .34, g - h * .4)], fill=s)
    elif k % 8 == 2: D.polygon([(X - w * .16, g), (X - w * .02, g - h * .58), (X + w * .02, g - h * .58), (X + w * .16, g)], fill=s); D.polygon([(X - w * .07, g), (X, g - h * .2), (X + w * .07, g)], fill=sky[1])
    elif k % 8 == 3: [D.pieslice([X + i * w * .17 - w * .1, g - h * (.42 - abs(i) * .12), X + i * w * .17 + w * .1, g + h * .2], 180, 360, fill=s) for i in range(-2, 3)]
    elif k % 8 == 4: D.polygon([(0, g), (w * .2, g - h * .3), (w * .42, g - h * .12), (w * .66, g - h * .5), (w, g - h * .1), (w, g)], fill=dk); D.polygon([(w * .58, g - h * .37), (w * .66, g - h * .5), (w * .76, g - h * .39)], fill=(236, 240, 244))
    elif k % 8 == 5: [D.rectangle([w * i / 9, g - h * U(.15, .5), w * (i + .8) / 9, g], fill=tuple(int(c * U(.7, 1)) for c in s)) for i in range(9)]
    elif k % 8 == 6: D.rectangle([X - w * .04, g - h * .5, X + w * .04, g], fill=s); D.ellipse([X - w * .08, g - h * .62, X + w * .08, g - h * .42], fill=s); D.rectangle([X - w * .2, g - h * .12, X + w * .2, g], fill=s)
    else: D.rounded_rectangle([w * .12, g - h * .32, w * .88, g + 4], h * .14, fill=s)
    D.rectangle([0, g, w, h], fill=land); [D.line([(U(0, w), v := U(g, h)), (U(0, w), v)], fill=tuple(int(c * U(.8, 1.25)) for c in land), width=1) for _ in range(14)]; return im
FLAGS = [((0, 122, 61), (255, 255, 255), (206, 17, 38)), ((0, 38, 84), (255, 255, 255), (206, 17, 38)), ((0, 0, 0), (221, 0, 0), (255, 206, 0)), ((255, 205, 0), (0, 48, 135), (200, 16, 46)), ((198, 12, 48), (255, 255, 255), (198, 12, 48)), ((0, 106, 167), (254, 204, 0), (0, 106, 167)), ((0, 114, 206), (255, 255, 255), (0, 114, 206)), ((206, 17, 38), (255, 255, 255), (0, 0, 0))]
W, H = 4096, 2048; K = W / 6.93; im = Image.new('RGB', (W, H), (90, 90, 90)); D = ImageDraw.Draw(im); PH = round(2.03 * K)
for x0, x1, nr in ((0, round(2.03 * K), 25), (round(5.18 * K), W, 21)):              # 兩側的淺藍大圖：散貼的地標照片、一排排小圖示
    grad(im, (x0, 0, x1, PH), ((0, (74, 176, 216)), (.5, (58, 164, 210)), (1, (84, 184, 220)))); w = x1 - x0; cx, cy = x0 + w * .8, PH * .12; [D.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(104, 194, 226), width=3) for r in (60, 130, 190, 250)]; [D.line([(cx, cy), (cx + 250 * math.cos(a), cy + 250 * math.sin(a))], fill=(104, 194, 226), width=2) for a in np.arange(0, 6.28, .52)]
    for r in range(9):
        for i in range(random.randint(8, 15)): u, v = x0 + w * U(.05, .93), PH * (.09 + r * .102) + U(-6, 6); s = U(9, 17); D.polygon(random.choice(([(u, v), (u + s, v - s * 1.6), (u + 2 * s, v)], [(u, v), (u, v - s), (u + s, v - s * 1.7), (u + 2 * s, v - s), (u + 2 * s, v)])), fill=(150, 212, 234))
    rows = 7; per = math.ceil(nr / rows); c = 0
    for r in range(rows):
        for i in range(per):
            if c >= nr: break
            tall = random.random() < .28; pw, ph = (round(.155 * K), round(.21 * K)) if tall else (round(.235 * K), round(.165 * K)); u, v = x0 + w * (.05 + (i + (r % 2) * .22) * .9 / per) + U(0, 12), PH * (.10 + r * .122) + U(-14, 14)
            if u + pw > x1 - 14: continue
            D.rectangle([u - 4, v - 4, u + pw + 4, v + ph + 4], fill=(240, 244, 246)); im.paste(scenic(pw, ph, c + r), (int(u), int(v))); c += 1
mx, mw = round(2.03 * K), round(3.15 * K); D.rectangle([mx, 0, mx + mw, PH], fill=(244, 244, 240)); b = 66
for e in range(2):                                                                 # 外框：一圈各國國旗（色塊示意）
    for i in range(int((mw - 40) / 66)): u = mx + 24 + i * 66; F = random.choice(FLAGS); v = 14 if not e else PH - 48; [D.rectangle([u + t * 18, v, u + t * 18 + 17, v + 34], fill=F[t]) if i % 3 else D.rectangle([u, v + t * 12, u + 53, v + t * 12 + 11], fill=F[t]) for t in range(3)]
    for i in range(int((PH - 160) / 58)): v = 78 + i * 58; F = random.choice(FLAGS); u = mx + 12 if not e else mx + mw - 58; [D.rectangle([u, v + t * 11, u + 46, v + t * 11 + 10], fill=F[t]) if i % 3 else D.rectangle([u + t * 16, v, u + t * 16 + 15, v + 32], fill=F[t]) for t in range(3)]
D.rectangle([mx + mw * .40, 6, mx + mw * .60, 60], fill=(250, 250, 248)); D.text((mx + mw / 2, 34), 'WORLD MAP', (24, 24, 24), font(FD + 'timesbd.ttf', 50), anchor='mm'); ox, oy, ow, oh = mx + b, b, mw - 2 * b, PH - 2 * b; grad(im, (ox, oy, ox + ow, oy + oh), ((0, (112, 192, 220)), (.5, (92, 180, 214)), (1, (108, 190, 220))))
[D.line([(ox, oy + oh * t), (ox + ow, oy + oh * t)], fill=(132, 204, 228), width=2) for t in np.linspace(.08, .95, 9)]; [D.line([(ox + ow * t, oy), (ox + ow * t, oy + oh)], fill=(132, 204, 228), width=2) for t in np.linspace(.04, .96, 13)]
PAL = [(208, 204, 84), (222, 214, 120), (238, 196, 196), (226, 160, 160), (236, 232, 224), (196, 200, 96), (240, 214, 170)]; world(D, ox, oy, ow, oh, -25, lambda c, a: (206, 202, 86) if a in (18, 3, 29, 137) else PAL[a * 5 % 7], (150, 96, 130), 3)
[D.line([(ox + ow * U(0, .97), v := oy + oh * U(.05, .97)), (ox + ow * U(0, .97), v)][:1] * 2, fill=(40, 60, 90)) for _ in range(2)]; [D.rectangle([u := ox + ow * U(.01, .96), v := oy + oh * U(.02, .97), u + U(12, 46), v + 4], fill=random.choice(((60, 92, 140), (74, 74, 80), (130, 60, 70)))) for _ in range(700)]       # 地名只畫字塊
for u, v, t, s in ((.24, .24, '俄 羅 斯', 30), (.345, .425, '中 國', 28), (.42, .80, '澳洲', 26), (.75, .26, '加 拿 大', 28), (.785, .45, '美 國', 28), (.925, .70, '巴 西', 26)): D.text((ox + ow * u, oy + oh * v), t, (40, 40, 46), font(HEI, s), anchor='mm')
u = ox + ow * (180 + 25) / 360; D.line([(u, oy), (u, oy + oh * .16), (u - 40, oy + oh * .27), (u, oy + oh * .33), (u, oy + oh)], fill=(196, 60, 60), width=4); D.rectangle([ox + 30, oy + oh * .81, ox + ow * .22, oy + oh * .97], fill=(236, 240, 238)); [D.rectangle([ox + 40 + c * 62, oy + oh * .82 + r * 13, ox + 40 + c * 62 + U(20, 50), oy + oh * .82 + r * 13 + 6], fill=(110, 116, 124)) for c in range(6) for r in range(11)]
for u, s in ((.36, 58), (.76, 58), (.85, 34)): c, v = ox + ow * u, oy + oh * .89; D.ellipse([c - s, v - s, c + s, v + s], fill=(226, 236, 240), outline=(80, 90, 110), width=3); [D.arc([c - s * r, v - s * r, c + s * r, v + s * r], U(0, 180), U(200, 360), fill=(140, 150, 170), width=3) for r in (.35, .65)]
cy0, ch = PH + 24, round(.57 * K); D.rectangle([0, cy0, mw, cy0 + ch], fill=(26, 26, 28))                                                            # 時鐘牌：鐘面在模型裡，這裡只有城市名
for i, t in enumerate(('London', 'Paris', 'Taiwan', 'Tokyo', 'New York')): D.text((mw * (.17 + i * .165), cy0 + ch * .83), t, (214, 214, 214), font(LAT, 62), anchor='mm')
cx, cy, r = mw + 300, cy0 + 170, 150; D.rectangle([mw + 100, cy0, mw + 500, cy0 + 340], fill=(236, 236, 232)); [D.line([(cx + r * (.86 if h_ % 5 else .78) * math.sin(h_ * math.pi / 30), cy - r * (.86 if h_ % 5 else .78) * math.cos(h_ * math.pi / 30)), (cx + r * .93 * math.sin(h_ * math.pi / 30), cy - r * .93 * math.cos(h_ * math.pi / 30))], fill=(30, 30, 32), width=5 if h_ % 5 == 0 else 2) for h_ in range(60)]; [D.text((cx + r * .64 * math.sin(h_ * math.pi / 6), cy - r * .64 * math.cos(h_ * math.pi / 6)), str(h_), (24, 24, 26), font(LAT, 40), anchor='mm') for h_ in range(1, 13)]
UV = {}; uv = lambda k, tex, W, H, x, y, w, h: UV.__setitem__(k, [tex, (x + 1) / W, 1 - (y + h - 1) / H, (x + w - 1) / W, 1 - (y + 1) / H])
uv('map_l', 'sign_map', W, H, 0, 0, mx, PH); uv('map_c', 'sign_map', W, H, mx, 0, mw, PH); uv('map_r', 'sign_map', W, H, round(5.18 * K), 0, W - round(5.18 * K), PH); uv('clocks', 'sign_map', W, H, 0, cy0, mw, ch); uv('dial', 'sign_map', W, H, cx - 160, cy - 160, 320, 320); im.resize((2048, 1024), Image.LANCZOS).save(f'{OUT}/sign_map.jpg', quality=93)

# ============ 五洲圓柱：每幅 2.83 x 2.2 m，繞柱一圈 ============
w, h = 2048, 1592; k = w / 2.83; sheet = Image.new('RGB', (w * 2, h * 3), (230, 232, 230)); INK = [(232, 92, 40), (214, 44, 62), (120, 52, 146), (40, 160, 190), (74, 176, 96), (240, 176, 40), (196, 40, 120)]
def poly(D, P, c, o=(0, 0), s=1): D.polygon([(o[0] + a * s, o[1] + b * s) for a, b in P], fill=c)
def wrap(cell, name, eng, conts, scene):
    im = Image.new('RGB', (w, h)); grad(im, (0, 0, w, h), ((0, (226, 230, 230)), (.4, (236, 238, 234)), (1, (214, 222, 224)))); D = ImageDraw.Draw(im)
    for i in range(15): y0 = h * (.12 + i * .032); D.line([(x, y0 + 46 * math.sin(x / w * 12.566 + i * .16) + 22 * math.sin(x / w * 25.13 + i * .3)) for x in range(0, w + 1, 16)], fill=(222, 208, 130), width=3)
    for s in (0, 1): X = s * w / 2; world(D, X + w * .02, h * .17, w * .46, h * .36, -170, lambda c, a: (62, 160, 74) if c in conts else (172, 172, 154)); [D.ellipse([X + u * w - r, v * h - r, X + u * w + r, v * h + r], fill=(228, 196, 84)) for u, v, r in ((.06, .44, 15), (.30, .47, 20), (.41, .20, 12))]; name and (D.text((X + w * .05, h * .40), name, (40, 44, 48), font(HEI, 52)), D.text((X + w * .05, h * .44), eng, (70, 74, 78), font(LAT, 32)))
    if scene: L = im.copy(); scene(L, ImageDraw.Draw(L)); m = np.zeros((h, w)); m[:] = np.linspace(0, 1, h)[:, None]; im.paste(L, (0, 0), Image.fromarray((ss(.50, .60, m) * 255).astype('uint8'))); D = ImageDraw.Draw(im)
    for s in (0, 1):                                                              # 上緣斜刷的色帶與彩帶字
        for i in range(24): c = random.choice(INK); x, l, t = s * w / 2 + U(0, w * .5), U(80, 250), U(26, 62); poly(D, [(0, 0), (t, 0), (t - l, l), (-l, l)], c, (x + l * .4, -8)); random.random() < .4 and [D.ellipse([x + (q := U(-160, 60)), v := U(120, 330), x + q + (r := U(5, 16)), v + r], fill=c) for _ in range(5)]
        T = Image.new('RGBA', (430, 74), (0, 0, 0, 0)); d = ImageDraw.Draw(T); d.rectangle([0, 0, 430, 74], fill=(108, 46, 140, 255)); d.text((215, 34), ('Technology', 'International')[s], (246, 246, 246), font(LAT, 60), anchor='mm'); T = T.rotate(42, expand=True, resample=Image.BICUBIC); im.paste(T, (int(s * w / 2 + w * .27), 30), T)
    D.rectangle([0, h * .930, w, h * .944], fill=(30, 30, 32)); [poly(D, [(0, h * .944), (90, h * .944), (30, h), (-60, h)], INK[i * 3 % 7], (i * 84 - 60, 0)) for i in range(27)]; r, c = divmod(cell, 2); sheet.paste(im, (c * w, r * h)); uv('wrap%d' % cell, 'sign_wrap', w * 2, h * 3, c * w, r * h, w, h)
Yh = lambda t: h * t
def asia(im, D):
    grad(im, (0, Yh(.5), w, Yh(.76)), ((0, (222, 214, 200)), (.6, (176, 168, 160)), (1, (120, 124, 120)))); grad(im, (0, Yh(.76), w, h), ((0, (84, 92, 88)), (1, (52, 58, 58))))
    for X in (w * .25, w * .78):
        for i, (o, t) in enumerate(((-280, .13), (-150, .17), (0, .22), (150, .17), (280, .13))): P = [(X + o + s * (62 - 58 * j / 9) * (1 if j % 2 else .86), Yh(.76) - h * t * (.35 + .65 * j / 9)) for s in (-1, 1) for j in (range(10) if s < 0 else range(9, -1, -1))]; D.polygon([(X + o - 62, Yh(.76))] + P + [(X + o + 62, Yh(.76))], fill=(70, 62, 58)); D.rectangle([X - 380, Yh(.725), X + 380, Yh(.762)], fill=(82, 74, 68))
        [D.line([(X + o, Yh(.765)), (X + o + U(-5, 5), Yh(U(.79, .84)))], fill=(62, 58, 56), width=14) for o in range(-370, 380, 36)]
    for X in (w * .30, w * .83): D.ellipse([X - 380, Yh(.80), X + 260, Yh(.935)], fill=(178, 92, 52)); D.ellipse([X + 170, Yh(.765), X + 330, Yh(.875)], fill=(206, 196, 178)); [D.arc([X - 370 + i * 44, Yh(.80), X - 200 + i * 60, Yh(.95)], 190, 300, fill=(134, 62, 36), width=9) for i in range(8)]; D.rectangle([X - 440, Yh(.905), X + 420, Yh(.935)], fill=(214, 208, 198))
    for i, c in enumerate(((206, 60, 60), (40, 60, 110), (230, 150, 170), (52, 100, 170), (208, 70, 64), (60, 70, 120))): X, v = w * (.10 + (i % 3) * .10 + (i // 3) * .5), h * (.545 + (i % 3) * .032); D.polygon([(X, v), (X + 220, v + 34), (X + 262, v + 12), (X + 250, v + 66), (X + 214, v + 54), (X, v + 40)], fill=c); D.ellipse([X + 10, v + 8, X + 34, v + 32], fill=(250, 250, 250))
def oceania(im, D):
    D.rectangle([0, Yh(.66), w, h], fill=(44, 26, 24)); D.polygon([(0, Yh(.70))] + [(x, Yh(.565) + 26 * math.sin(x / 90) + 12 * math.sin(x / 31) + (90 if x % 1024 < 60 or x % 1024 > 960 else 0)) for x in range(0, w + 1, 20)] + [(w, Yh(.70))], fill=(184, 56, 34)); [D.line([(x, Yh(U(.575, .60))), (x + U(-26, 26), Yh(U(.64, .695)))], fill=random.choice(((132, 36, 24), (206, 78, 48), (112, 30, 22))), width=int(U(4, 12))) for x in np.arange(0, w, 22)]; grad(im, (0, Yh(.80), w, h), ((0, (40, 74, 122)), (1, (18, 40, 78)))); D.rectangle([0, Yh(.775), w, Yh(.805)], fill=(34, 34, 44))
    for X in (w * .12, w * .62): [D.pieslice([X + o - r, Yh(.80) - r * 1.25, X + o + r, Yh(.80) + r * .8], 180, 292, fill=c) for o, r, c in ((0, 170, (228, 230, 228)), (150, 140, (210, 214, 214)), (300, 120, (236, 236, 232)), (410, 84, (214, 216, 216)))]; D.rectangle([X - 190, Yh(.80), X + 480, Yh(.815)], fill=(150, 120, 100))
    for X in (w * .40, w * .90):
        for o, s in ((0, 1.), (118, .8)):
            for a, b, r, c in ((0, 96, 86, (112, 114, 118)), (0, 0, 66, (142, 144, 148)), (-62, -44, 36, (120, 122, 126)), (62, -44, 36, (120, 122, 126)), (-62, -42, 20, (222, 214, 212)), (62, -42, 20, (222, 214, 212)), (0, 118, 46, (206, 206, 204))): D.ellipse([X + o + (a - r) * s, Yh(.845) + (b - r) * s, X + o + (a + r) * s, Yh(.845) + (b + r) * s], fill=c)
            D.ellipse([X + o - 14 * s, Yh(.845) - 8 * s, X + o + 14 * s, Yh(.845) + 30 * s], fill=(26, 26, 28)); [D.ellipse([X + o + e * s - 6, Yh(.845) - 16 * s, X + o + e * s + 6, Yh(.845) - 4 * s], fill=(20, 20, 22)) for e in (-30, 30)]
def south(im, D):
    grad(im, (0, Yh(.5), w, h), ((0, (206, 214, 220)), (.5, (150, 168, 190)), (1, (160, 132, 98)))); D.polygon([(0, Yh(.80))] + [(x, Yh(.67) - 60 * abs(math.sin(x / 260)) - 24 * math.sin(x / 70)) for x in range(0, w + 1, 24)] + [(w, Yh(.80))], fill=(58, 74, 108)); D.rectangle([0, Yh(.79), w, Yh(.835)], fill=(136, 44, 34)); D.rectangle([0, Yh(.835), w, h], fill=(168, 138, 100))
    for X in (w * .06, w * .55): [poly(D, [(-52, 0), (-58, -120), (-40, -150), (-46, -262), (-30, -300), (34, -300), (48, -250), (42, -160), (58, -120), (54, 0)], (44, 42, 42), (X + o, Yh(.79)), s) or poly(D, [(-34, -236), (36, -236), (30, -222), (-28, -222)], (22, 21, 22), (X + o, Yh(.79)), s) for o, s in ((0, .72), (150, 1.))]
    for X in (w * .34, w * .84):                                                   # 嘉年華的綠羽毛頭飾與舞衣：只畫服飾，不畫人臉
        for i in range(46): a = math.radians(180 + i * 4 - 0); l = U(250, 330); [D.line([(X, Yh(.80)), (X + l * math.cos(a + j * .02), Yh(.80) + l * math.sin(a + j * .02))], fill=random.choice(((20, 110, 84), (30, 140, 104), (14, 78, 66), (60, 160, 120))), width=11) for j in range(2)]
        [D.ellipse([X + 330 * math.cos(a := math.radians(180 + i * 12)) - 24, Yh(.80) + 330 * math.sin(a) - 24, X + 330 * math.cos(a) + 24, Yh(.80) + 330 * math.sin(a) + 24], fill=(18, 92, 84)) for i in range(16)]; poly(D, [(-70, -90), (0, -190), (70, -90), (56, 10), (-56, 10)], (28, 60, 58), (X, Yh(.80))); poly(D, [(-130, 0), (130, 0), (170, 200), (-170, 200)], (22, 26, 26), (X, Yh(.805))); [D.ellipse([X + (o := U(-130, 130)), v := Yh(U(.81, .92)), X + o + 9, v + 9], fill=random.choice(((226, 206, 120), (90, 210, 210), (236, 240, 236)))) for _ in range(130)]; [D.line([(X + s * 150, Yh(.81)), (X + s * U(190, 260), Yh(.93))], fill=(70, 190, 200), width=18) for s in (-1, 1) for _ in range(5)]
def africa(im, D):
    grad(im, (0, Yh(.5), w, Yh(.70)), ((0, (208, 212, 214)), (.6, (222, 160, 124)), (1, (120, 116, 150)))); grad(im, (0, Yh(.70), w, h), ((0, (176, 74, 42)), (1, (132, 48, 28))))
    D.polygon([(0, Yh(.74))] + [(x, Yh(.735) - 70 * math.sin(x / w * 6.283 + .5) - 24 * math.sin(x / w * 18.85)) for x in range(0, w + 1, 20)] + [(w, h), (0, h)], fill=(190, 84, 44)); D.polygon([(0, Yh(.86))] + [(x, Yh(.85) - 50 * math.sin(x / w * 12.566 + 2)) for x in range(0, w + 1, 20)] + [(w, h), (0, h)], fill=(206, 186, 150))
    for X in (w * .16, w * .66): D.polygon([(X - 250, Yh(.90)), (X, Yh(.735)), (X + 250, Yh(.90))], fill=(176, 160, 134)); D.polygon([(X, Yh(.735)), (X + 250, Yh(.90)), (X + 60, Yh(.90))], fill=(126, 112, 92)); [D.line([(X - 250 * t, Yh(.735 + .165 * t)), (X + 250 * t, Yh(.735 + .165 * t))], fill=(110, 98, 82), width=3) for t in np.linspace(.1, 1, 15)]
    for X in (w * .40, w * .90): poly(D, [(-70, -330), (60, -330), (104, -250), (128, -150), (150, -40), (230, 0), (-190, 0), (-150, -40), (-96, -130), (-100, -240)], (92, 82, 66), (X, Yh(.932))); poly(D, [(-44, -300), (40, -300), (54, -200), (26, -140), (-24, -140), (-52, -210)], (150, 138, 108), (X, Yh(.932))); [D.line([(X - 108 + i * 5, Yh(.932) - 290 + i * 22), (X + 116 - i * 2, Yh(.932) - 290 + i * 22)], fill=(66, 58, 48), width=5) for i in range(0, 12, 2)]
wrap(0, '亞洲', 'Asia', ('Asia',), asia); wrap(1, '大洋洲', 'Oceania', ('Oceania',), oceania); wrap(2, '南美洲', 'South America', ('South America',), south); wrap(3, '非洲', 'Africa', ('Africa',), africa); wrap(4, '', '', (), None); wrap(5, '', '', ('Europe',), None); sheet.resize((2048, 2048), Image.LANCZOS).save(f'{OUT}/sign_wrap.jpg', quality=93)

# ============ 門牌、旗子、畫框 ============
N, S = 1024, 2; sheet = Image.new('RGB', (N * S, N * S), (120, 120, 120)); D = ImageDraw.Draw(sheet)
def cell(key, x, y, w, h, bg): D.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], fill=bg); uv(key, 'sign_e', N, N, x, y, w, h); return x, y
def text(x, y, t, s, c, f=HEI, a='mm'): D.text((x * S, y * S), t, c, font(f, s * S), anchor=a)
def box(a, b, c, d, f, r=0): D.rounded_rectangle([a * S, b * S, c * S, d * S], r * S, fill=f)
def chair(cx, cy, k, c, s=S):
    q = lambda *p: [((cx + a * k) * s, (cy + b * k) * s) for a, b in p]; D.ellipse([*q((-8, -58))[0], *q((12, -38))[0]], fill=c); D.line(q((0, -34), (4, 2), (34, 2), (46, 36), (58, 32)), fill=c, width=int(9 * k * s), joint='curve'); D.line(q((2, -20), (28, -18)), fill=c, width=int(7 * k * s)); D.arc([*q((-36, -16))[0], *q((32, 52))[0]], 20, 262, fill=c, width=int(8 * k * s))
for i, (t, e, c) in enumerate((('補救教學教室', 'Remedial Teaching Classroom', (44, 150, 206)), ('學生自治會', 'Student Council', (232, 128, 44)))): x, y = cell(('door_a', 'door_b')[i], i * 330, 0, 320, 200, (232, 234, 234)); box(x, y, x + 320, y + 62, c); text(x + 160, y + 112, t, 46, (40, 44, 54)); text(x + 160, y + 168, e, 21, (70, 74, 84), LAT)
x, y = cell('door_c', 660, 0, 320, 270, (96, 192, 196)); text(x + 160, y + 50, '社區閱覽室', 54, (196, 44, 60)); text(x + 160, y + 112, '開放時間', 32, (190, 110, 30)); [box(x + 40, y + 146 + i * 34, x + 280 - i * 24, y + 164 + i * 34, (182, 84, 88), 3) for i in range(3)]; [D.ellipse([(x + u) * S, (y + v) * S, (x + u + 16) * S, (y + v + 16) * S], fill=(240, 226, 150)) for u, v in ((14, 96), (290, 122), (20, 214), (286, 226))]
x, y = cell('affairs', 0, 210, 420, 140, (236, 236, 232)); box(x, y, x + 420, y + 58, (204, 34, 62)); [box(x + 90, y + 14 + i * 16, x + 340 - i * 60, y + 22 + i * 16, (240, 206, 212), 2) for i in range(2)]; text(x + 210, y + 100, '學 生 事 務 處', 48, (36, 38, 46))
x, y = cell('wheel', 0, 360, 420, 240, (34, 62, 158)); [D.line([((x + a) * S, (y + b) * S), ((x + c) * S, (y + d) * S)], fill=(226, 232, 240), width=5 * S) for a, b, c, d in ((12, 12, 408, 12), (408, 12, 408, 228), (408, 228, 12, 228), (12, 228, 12, 12))]; D.polygon([((x + a) * S, (y + b) * S) for a, b in ((70, 74), (112, 40), (112, 60), (192, 60), (192, 88), (112, 88), (112, 108))], fill=(236, 240, 244)); chair(x + 290, y + 84, .82, (236, 240, 244)); text(x + 210, y + 156, '行動不便者專用道', 45, (236, 240, 244)); text(x + 210, y + 202, 'WHEELCHAIRS', 28, (236, 240, 244), LAT)
x, y = cell('manner', 440, 280, 200, 520, (238, 176, 40)); box(x, y, x + 200, y + 40, (226, 140, 30)); text(x + 100, y + 20, '文山高中學務處', 17, (90, 40, 10)); [text(x + 146, y + 80 + i * 54, c, 50, (34, 26, 18)) for i, c in enumerate('有禮貌')]; [text(x + 146, y + 290 + i * 60, c, 50, (34, 26, 18)) for i, c in enumerate('守秩序')]; [text(x + 54, y + 80 + i * 54, c, 50, (34, 26, 18)) for i, c in enumerate('愛整潔')]; [text(x + 54, y + 290 + i * 60, c, 50, (34, 26, 18)) for i, c in enumerate('常運動')]
def picture(key, x, y, w_, h_, kind):
    cell(key, x, y, w_, h_, (34, 30, 30)); box(x + 9, y + 9, x + w_ - 9, y + h_ - 9, (232, 228, 216)); a, b, c, d = x + 24, y + 24, x + w_ - 24, y + h_ - 24
    if kind == 0: box(a, b, c, d, (228, 214, 96)); [D.ellipse([(u := U(a, c - 26)) * S, (v := U(b, d - 26)) * S, (u + (r := U(10, 28))) * S, (v + r) * S], fill=random.choice(((92, 150, 170), (222, 128, 90), (120, 160, 90), (246, 240, 220)))) for _ in range(46)]
    elif kind == 1: box(a, b, c, d, (56, 140, 128)); D.polygon([((x + w_ / 2) * S, (b + 14) * S), ((c - 14) * S, (b + 60) * S), ((a + 14) * S, (b + 60) * S)], fill=(206, 74, 60)); [box(a + 12 + i * 6, b + 66 + i * 16, c - 12 - i * 6, b + 76 + i * 16, ((232, 188, 74), (40, 74, 130), (228, 228, 220))[i % 3], 3) for i in range(int((d - b - 80) / 16))]
    else: grad(sheet, (a * S, b * S, c * S, d * S), ((0, (70, 120, 170)), (.5, (150, 190, 200)), (.52, (60, 90, 70)), (1, (36, 60, 52)))); [D.ellipse([(a + i * 26) * S, (b + (d - b) * .34 + U(-8, 8)) * S, (a + i * 26 + 40) * S, (b + (d - b) * .62) * S], fill=(36, 84, 56)) for i in range(int((c - a - 40) / 26))]
picture('pic_a', 0, 610, 200, 170, 0); picture('pic_b', 210, 610, 150, 200, 1); picture('pic_c', 0, 790, 200, 160, 2)
x, y = cell('luck', 370, 610, 60, 100, (206, 40, 44)); text(x + 30, y + 34, '春', 40, (240, 200, 90), KAI); text(x + 30, y + 74, '福', 34, (240, 200, 90), KAI)
x, y = cell('extin', 370, 720, 60, 110, (226, 220, 204)); D.rounded_rectangle([(x + 12) * S, (y + 12) * S, (x + 48) * S, (y + 98) * S], 18 * S, fill=(40, 40, 42)); box(x + 22, y + 38, x + 40, y + 92, (190, 26, 26), 6); box(x + 26, y + 24, x + 36, y + 38, (30, 30, 32), 2)
x, y = cell('board', 660, 290, 340, 250, (206, 202, 192)); box(x + 12, y + 12, x + 328, y + 238, (222, 196, 190)); [box(x + 28 + c * 76, y + 28 + r * 50, x + 28 + c * 76 + 62, y + 28 + r * 50 + 40, random.choice(((240, 232, 226), (214, 150, 150), (236, 210, 170))), 2) for c in range(4) for r in range(4)]
x, y = cell('drum', 660, 550, 340, 180, (232, 232, 228)); box(x, y + 74, x + 340, y + 142, (196, 36, 44)); [D.polygon([((x + c + 14 * 16 * math.sin(t) ** 3 / 13) * S, (y + 38 - 14 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 13) * S) for t in np.linspace(0, 6.283, 40)], fill=(204, 36, 44)) for c in (85, 255)]; [box(x + c - 60 + i * 42, y + 88, x + c - 60 + i * 42 + 34, y + 126, (240, 238, 234), 3) for c in (85, 255) for i in range(3)]          # 桶身的字被柱子擋住，只畫字塊
x, y = cell('wc', 210, 820, 150, 90, (30, 66, 160)); [D.ellipse([(x + c - 9) * S, (y + 14) * S, (x + c + 9) * S, (y + 32) * S], fill=(236, 240, 244)) or D.polygon([((x + c + a) * S, (y + b) * S) for a, b in p], fill=(236, 240, 244)) for c, p in ((46, ((-14, 36), (14, 36), (10, 76), (-10, 76))), (104, ((-6, 36), (6, 36), (20, 76), (-20, 76))))]
for i, c in enumerate(((36, 120, 84), (196, 72, 84), (228, 228, 222), (228, 228, 222))): x, y = cell(f'way{i}', 660, 740 + i * 60, 340, 52, c); t = (240, 240, 236) if i < 2 else (70, 74, 78); D.polygon([((x + a) * S, (y + b) * S) for a, b in ((14, 26), (36, 10), (36, 42))], fill=t); [box(x + 60 + j * 44, y + 12, x + 60 + j * 44 + 34, y + 40, t, 3) for j in range(4 + i % 2)]           # 指標的字照片看不清，只畫字塊
x, y = cell('meter', 440, 810, 200, 150, (196, 190, 170)); box(x + 30, y + 14, x + 170, y + 70, (40, 38, 38), 4); box(x + 46, y + 26, x + 96, y + 58, (150, 40, 30)); box(x + 106, y + 26, x + 156, y + 58, (220, 214, 196)); box(x + 50, y + 92, x + 150, y + 118, (228, 230, 232)); box(x + 60, y + 100, x + 140, y + 106, (60, 90, 170))
sheet.resize((N, N), Image.LANCZOS).save(f'{OUT}/sign_e.jpg', quality=93); json.dump(UV, open(f'{OUT}/court_signs.json', 'w'))

# ============ 二樓走廊底的彩繪鐵門：夜空、樹與草地（P1070590） ============
n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; k = np.clip(yy / .72, 0, 1)[..., None]; A = C(6, 10, 30) * (1 - k) + C(26, 58, 104) * k; rnd = np.random.RandomState(5); hill = .74 + .03 * np.sin(xx * 5 + 1) + .012 * np.sin(xx * 17); A = np.where((yy > hill)[..., None], C(22, 66, 40) * (1.15 - .5 * (yy - .7)[..., None]) * (1 + .18 * rnd.normal(0, 1, (n, n, 1))), A)
im = Image.fromarray(np.clip(A, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); d.rectangle([232, 640, 250, 780], fill=(34, 30, 26))
for _ in range(420): a, q = rnd.uniform(0, 6.28), rnd.uniform(0, 1) ** .5; u, v, s = 240 + 150 * q * math.cos(a), 580 + 92 * q * math.sin(a), rnd.uniform(8, 22); g = rnd.uniform(.6, 1.3); d.ellipse([u - s, v - s * .7, u + s, v + s * .7], fill=(int(16 * g), int(58 * g), int(40 * g)))
for _ in range(90): u, v, s = rnd.uniform(0, n), rnd.uniform(0, n * .6), rnd.uniform(.8, 2.6); d.ellipse([u - s, v - s, u + s, v + s], fill=(200, 214, 236))
for u in (610, 690, 742): d.ellipse([u - 34, 850, u + 34, 896], fill=(196, 200, 204)); d.ellipse([u + 14, 826, u + 52, 862], fill=(206, 210, 212))
d.rectangle([506, 0, 518, n], fill=(10, 14, 22)); im.filter(ImageFilter.GaussianBlur(.8)).save(f'{OUT}/mural_night.jpg', quality=92)

# ============ 竹葉：2 x 2 格，每格一小枝下垂的披針葉 ============
n = 1024; big = Image.new('RGBA', (n * 2, n * 2), (74, 104, 34, 0)); Z = np.zeros((n * 2, n * 2)); d = ImageDraw.Draw(big)
for c in range(4):
    ox, oy = (c % 2) * n, (c // 2) * n; P = [(ox + n / 2 + 26 * math.sin(t * 3 + c), oy + n - 14 - t * n * .84) for t in np.linspace(0, 1, 24)]; d.line(P, fill=(120, 128, 62, 255), width=9); L = []
    for i in range(17): t = .10 + .88 * i / 16; p = P[int(t * 23)]; s = 1 if i % 2 else -1; a = -math.pi / 2 + s * U(.45, 1.15) * (1 - t * .55); L.append((p, a, U(300, 400) * (1.05 - .35 * abs(t - .55)), U(19, 27)))
    random.shuffle(L)
    for p, a, l, wd in L:
        e, f = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); pr = lambda t: wd * (math.sin(math.pi * min(1, t * 1.04) ** .62) ** .9 if t < .96 else .08); pt = lambda t, o: (p[0] + e[0] * l * t + f[0] * o, p[1] + e[1] * l * t + f[1] * o + 60 * t * t); g = U(.78, 1.2); base = (74 * g, 108 * g, 34 * g) if random.random() < .95 else (128 * g, 132 * g, 56 * g)
        for s, q in ((-1, 1.10), (1, .88)): d.polygon([pt(t, 0) for t in np.linspace(0, 1, 16)] + [pt(t, s * pr(t) / 1) for t in np.linspace(1, 0, 16)], fill=tuple(int(min(255, v * q)) for v in base) + (255,))
        d.line([pt(t, 0) for t in np.linspace(0, .94, 14)], fill=tuple(int(min(255, v * 1.35)) for v in base) + (255,), width=4)
A = np.asarray(big.resize((n, n), Image.LANCZOS), float).copy(); m = A[..., 3:] / 255; blur = np.asarray(big.resize((n, n)).convert('RGBA').filter(ImageFilter.GaussianBlur(12)), float); A[..., :3] = np.where(m > .02, A[..., :3], C(74, 104, 34)); lum = A[..., :3].mean(2); gx, gy = np.gradient(lum, axis=1) * .12, np.gradient(lum, axis=0) * .12; v = np.dstack([-gx, gy, np.ones_like(gx)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
Image.fromarray(np.clip(A, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/leaf_bamboo.png'); Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).save(f'{OUT}/leaf_bamboo_n.jpg', quality=92); print('leaf_bamboo 覆蓋率', round(float((A[..., 3] > 128).mean()), 2))

# ============ 大樓梯踏階的彩繪（圖書資訊大樓空拍4）：左為南、上為高，每幅 12 級 ============
def paint(name, w, h, draw):
    """在 2 倍畫布上作畫，加上筆觸濃淡與每級下緣的髒污"""
    im = Image.new('RGB', (w * 2, h * 2)); d = ImageDraw.Draw(im); draw(im, d, w * 2, h * 2); A = np.asarray(im.resize((w, h), Image.LANCZOS), float); r = np.random.RandomState(9); f = (np.arange(h) / h * 12) % 1
    n1, n2 = (np.asarray(Image.fromarray((r.rand(b, a) * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255 for a, b in ((24, 12), (180, 90))); A = A * (.90 + .12 * n1 + .08 * n2)[..., None] * (1 - .20 * np.clip((f - .82) / .18, 0, 1))[:, None, None]
    Image.fromarray(np.clip(A, 0, 255).astype('uint8')).save(f'{OUT}/{name}.jpg', quality=92)
def soft(im, box, c, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse(box, fill=255); im.paste(Image.new('RGB', im.size, c), (0, 0), m.filter(ImageFilter.GaussianBlur(r)))
def lower(im, d, w, h):
    """下段：薄荷綠底，上半段由南往北是深綠、黃、米黃，中間一彎藍綠新月"""
    X = lambda y: (106.7 - y) / 6.1 * w; k = h / 12; d.rectangle([0, 0, w, h], fill=(196, 230, 200)); soft(im, [X(104.6), -k * 2, X(101.9), k * 4.6], (222, 220, 150), 90); soft(im, [X(102.2), -k * 2, X(100.2), k * 5.2], (240, 232, 190), 60); soft(im, [X(106.1), -k, X(104.9), k * 5.4], (112, 164, 96), 60)
    x, r = X(102.45), .62 / 6.1 * w; d = ImageDraw.Draw(im); d.ellipse([x - r, -k * .1, x + r, k * 4.9], fill=(96, 164, 160)); m = Image.new('L', im.size, 0); e = ImageDraw.Draw(m); e.ellipse([x - r, -k * .1, x + r, k * 4.9], fill=255); e.rectangle([0, 0, x - r * .1, h], fill=0); im.paste(Image.new('RGB', im.size, (126, 186, 104)), (0, 0), m.filter(ImageFilter.GaussianBlur(10))); ImageDraw.Draw(im).ellipse([x + r * .52, k * .5, x + r * 1.9, k * 4.5], fill=(238, 232, 188))
def upper(im, d, w, h):
    """上段：紅色拱形、橘粉漸層與藍色跑者剪影，兩側上角土黃，最下一級薄荷綠"""
    X = lambda y: (105.6 - y) / 4.8 * w; k = h / 12; x = X(102.85); u = w / 4.8; b = k * 11; d.rectangle([0, 0, w, h], fill=(214, 156, 110)); d.rectangle([0, 0, w, k * 4], fill=(196, 172, 62)); soft(im, [x - u * 1.75, -k * .4, x + u * 1.75, b * 2.1], (196, 62, 48), 26)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([x - u * 1.28, k * 1.3, x + u * 1.28, b * 1.95], fill=255); g = np.linspace(0, 1, h)[:, None, None]; G = np.broadcast_to(C(244, 222, 196) * (1 - g) + C(232, 150, 116) * g, (h, w, 3)); im.paste(Image.fromarray(G.astype('uint8')), (0, 0), m.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); c = (52, 62, 116); q = lambda a, z: (x + a * u, k * z); L = lambda P, t: (d.line([q(*p) for p in P], fill=c, width=int(t * u), joint='curve'), [d.ellipse([q(*p)[0] - t * u / 2, q(*p)[1] - t * u / 2, q(*p)[0] + t * u / 2, q(*p)[1] + t * u / 2], fill=c) for p in P])
    d.ellipse([*q(-.02, 1.7), *q(.20, 3.3)], fill=c); L([(.06, 3.4), (.02, 6.3)], .27); L([(-.02, 3.7), (-.28, 4.4), (-.20, 5.8)], .09); L([(.14, 3.7), (.30, 5.0), (.36, 3.8)], .09); L([(.06, 6.4), (.30, 7.2), (.22, 9.4), (.34, 10.2)], .12); L([(-.02, 6.4), (-.14, 8.0), (-.52, 8.7), (-.60, 9.5)], .12)
    d.rectangle([0, b, w, h], fill=(190, 220, 190))
paint('stair_lo', 1536, 1024, lower); paint('stair_up', 1280, 1024, upper)

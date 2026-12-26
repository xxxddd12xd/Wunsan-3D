"""操場後方小門一帶的貼圖。用法: python 16_backgate_textures.py
顏色取樣自「操場後方小門」「操場後方小門(通道與建物1)、(通道與建物2)」；圖案重新繪製，照片本身不進貼圖
輸出 textures/wall_black（跑道外側發黑的清水混凝土擋土牆，5.12 x 2.56 m，上緣就是牆頂）、kerb_stripe（巷道邊剝落的黃黑斜紋矮牆，4.8 x 0.6 m）、
tile_apt（白色公寓的橫貼二丁掛）、tile_house（米黃透天的小方磚）"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); rng = np.random.default_rng(16); C = lambda *c: np.array(c, float); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(w, h, a, b):
    """可左右、上下接續的亂數雲；a x b 格"""
    g = np.pad(rng.random((b, a)), 3, mode='wrap'); sx, sy = w // a, h // b; im = Image.fromarray((g * 255).astype('uint8')).resize((sx * (a + 6), sy * (b + 6)), Image.BICUBIC).crop((3 * sx, 3 * sy, 3 * sx + sx * a, 3 * sy + sy * b)); return np.asarray(im.resize((w, h)), float) / 255
def fbm(w, h, a, b, o): return sum(noise(w, h, min(w, a * 2 ** k), min(h, b * 2 ** k)) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
def save(name, col, h, rough, k=1., ao=None):
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * k, gy * k, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); f = lambda a: np.clip(a, 0, 255).astype('uint8')
    Image.fromarray(f(col)).save(f'{OUT}/{name}.jpg', quality=92); Image.fromarray(f(N * 127.5 + 127.5)).save(f'{OUT}/{name}_n.jpg', quality=92); Image.fromarray(f(np.dstack([(np.ones_like(h) if ao is None else ao) * 255, rough * 255, h * 0]))).save(f'{OUT}/{name}_arm.jpg', quality=90); print(name, col.reshape(-1, 3).mean(0).round())
over = lambda c, m, k: c * (1 - m[..., None]) + k * m[..., None]

# ============ 發黑的擋土牆：灰底、整面直向的黑褐水漬、灰白地衣斑、露出骨材的粗面 ============
w, h = 2048, 1024; y = np.linspace(0, 1, h)[:, None]; big, mid, fine, grit = fbm(w, h, 4, 2, 5), fbm(w, h, 32, 8, 5), fbm(w, h, 256, 128, 3), rng.random((h, w))
col = C(166, 161, 142) * (.72 + .42 * big + .12 * (fine - .5))[..., None]; hgt = fine * 2.2 + mid * 1.6
form = np.exp(-((np.linspace(0, 1, w)[None, :] * 5.12 % .915 - .46) / .006) ** 2) * (.35 + .65 * mid); col *= (1 - .30 * form)[..., None]; hgt += form * 1.2                         # 直向的模板接縫
run = np.zeros((h, w)); x = np.arange(w)
for _ in range(420):
    c, wd, ln = rng.random() * w, rng.uniform(3, 34) * rng.random() ** .5 + 2, rng.uniform(.25, 1.25); d = np.abs((x - c + w / 2) % w - w / 2) / wd; run = np.maximum(run, np.exp(-d ** 2) * np.clip((ln - y) / (ln * .6 + .02), 0, 1) ** .7 * rng.uniform(.4, 1))
run = ss(.22, .78, run * (.55 + .9 * noise(w, h, 256, 8)) * (.55 + .9 * mid)); lip = ss(.16, 0, y + (mid - .5) * .2); col = over(col, np.clip(run * .50 + lip * .55, 0, .80), C(56, 54, 45) * (.7 + .6 * fine)[..., None])
lich = ss(.60, .72, fbm(w, h, 64, 32, 4) * .62 + big * .38 + (grit - .5) * .10) * (1 - lip); col = over(col, lich * .62, C(168, 164, 150) * (.8 + .4 * fine)[..., None])          # 灰白地衣
spot = ss(.58, .66, fbm(w, h, 128, 64, 3) * .55 + mid * .45 + (grit - .5) * .16); col = over(col, spot * .50, C(46, 45, 39) * (.7 + .6 * grit)[..., None]); hgt -= spot * 1.4
foot = ss(.78, 1.0, y + (mid - .5) * .3); col = over(col, foot * .5, C(72, 72, 48)); col *= (.90 + .20 * grit)[..., None]; save('wall_black', col, hgt, .86 + .1 * fine, .30)

# ============ 黃黑斜紋矮牆：漆只剩一半，底下是發黑的水泥 ============
w, h = 2048, 256; y, x = np.mgrid[0:h, 0:w]; big, mid, fine, grit = fbm(w, h, 16, 2, 4), fbm(w, h, 64, 8, 5), fbm(w, h, 256, 32, 3), rng.random((h, w)); px = 4.8 / w
base = C(112, 107, 98) * (.62 + .6 * mid)[..., None] * (.86 + .28 * grit)[..., None]; s = ((x + (h - y) * .62) * px / .60 + (mid - .5) * .10) % 1; band = ss(.02, .05, s) * ss(.52, .49, s); keep = ss(.45, .60, mid * .55 + fine * .30 + big * .15 + .06 * (1 - y / h) + (grit - .5) * .08)
c = over(base, ss(.44, .54, 1 - np.abs(s - .76) * 3.4) * keep * .55, C(150, 152, 150)); c = over(c, band * keep * .82, C(188, 130, 38) * (.72 + .5 * fine)[..., None]); c = over(c, ss(.66, .78, fbm(w, h, 32, 4, 5) + .10 * ss(.55, 1, y / h)) * .8, C(46, 42, 34)); c = over(c, ss(.74, 1, y / h + (mid - .5) * .4) * .55, C(74, 72, 50))
save('kerb_stripe', c, keep * band * 1.5 + fine * 1.8 + mid, .80 + .14 * fine, .8)

# ============ 磁磚 ============
def tiles(name, n, k, r, base, joint, gap, var, dirt, streak=0., bond=0):
    y, x = np.mgrid[0:n, 0:n]; fy = (y + .5) / n * r; j = fy.astype(int); fx = ((x + .5) / n * k + (j % 2) * bond) % k; i = fx.astype(int); px, py = n / k, n / r; d = np.minimum(np.minimum(fx - i, 1 - fx + i) * px, np.minimum(fy - j, 1 - fy + j) * py); g = gap / 2
    m, b = np.clip((d - g) / 1.4, 0, 1), np.clip((d - g) / 3, 0, 1); rnd, rn2 = rng.random((r, k))[j, i], rng.random((r, k))[j, i]; g1, g2 = fbm(n, n, 4, 4, 5), fbm(n, n, 64, 64, 3)
    c = C(*base) * (1 - var / 2 + var * rnd)[..., None] * (1 + (rn2[..., None] - .5) * C(.04, 0, -.05)) * (.88 + .16 * g1 + .08 * g2)[..., None]; c = over(c, ss(.52, .78, g1 * .6 + g2 * .4) * dirt, C(112, 108, 96)); c = over(c, ss(.50, .85, noise(n, n, 64, 4)) * streak, C(96, 90, 78)); c = c * m[..., None] + C(*joint) * (.75 + .45 * g2)[..., None] * (1 - m[..., None])
    save(name, c, b * 5 + rnd * 1.1 + g2 * .5, np.where(m > .5, .34 + .24 * g2 + .1 * rn2, .92), .5, .55 + .45 * m)
tiles('tile_apt', 2048, 16, 40, (228, 226, 218), (112, 108, 100), 7, .07, .15, .12)                 # 2.4 m 見方：15 x 6 公分，深色勾縫
tiles('tile_house', 2048, 40, 40, (209, 200, 172), (160, 150, 126), 6, .07, .16, .16)               # 2 m 見方：5 公分小方磚

"""HDRI -> 網頁用天空：只留上半球、去除日盤、可逆色調壓縮存成 textures/sky/*.png，並輸出各天空的太陽方位與地平線色。
夜空拆成兩層：顏色只留平滑的天光與地平線光暈（不動），星星放在 alpha，由網頁端繞天極轉動。
用法: python 3_make_sky.py，再到 web 執行 npm run assets 轉成 public/sky/*.ktx2"""
import os, json, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../web/public/sky'; PNG = H + '/textures/sky'; os.makedirs(OUT, exist_ok=True); os.makedirs(PNG, exist_ok=True)
SKY = dict(day='kloofendal_48d_partly_cloudy_puresky', gold='kloppenheim_06_puresky', dusk='qwantani_dusk_2_puresky', night='qwantani_night_puresky')
def read_hdr(p):
    b = open(p, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); _, h, _, w = b[i:j].split(); h, w = int(h), int(w); d = np.frombuffer(b, np.uint8, offset=j + 1); o = np.empty((h, w, 4), np.uint8); k = 0
    for y in range(h):
        k += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(d[k]); k += 1
                if n > 128: o[y, x:x + n - 128, c] = d[k]; k += 1; x += n - 128
                else: o[y, x:x + n, c] = d[k:k + n]; k += n; x += n
    return o[..., :3].astype(np.float32) * np.ldexp(1.0, o[..., 3].astype(int) - 136)[..., None].astype(np.float32)
def stars(h=1024, w=4096, n=5200):
    """星星層：在球面上均勻撒點，亮星少、暗星多，另加一條淡淡的銀河。位置是示意，不是真實星表。下半球由著色器鏡射"""
    r = np.random.default_rng(22); a = np.zeros((h, w), np.float32); m = np.minimum(1, .10 * r.random(n) ** -.62); z = r.random(n); u = r.random(n) * w; el = np.arcsin(z); g = r.normal(0, .13, 5200); t = r.random(5200) * 2 * np.pi; e1, e2 = np.array([.8, .6, 0]), np.array([-.36, .48, .8]); e3 = np.cross(e1, e2)
    v = np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2 + g[:, None] * e3; v /= np.linalg.norm(v, axis=1, keepdims=True); u = np.r_[u, np.arctan2(v[:, 1], v[:, 0]) / (2 * np.pi) % 1 * w]; el = np.r_[el, np.arcsin(np.abs(v[:, 2]))]; m = np.r_[m, .05 + .10 * r.random(5200)]
    for x, e, k in zip(u, el, m):
        y = (1 - e / (np.pi / 2)) * h - .5; s = 1 / max(np.cos(e), .02); rx = int(min(w // 2, 3 * s + 1)); yy = np.arange(max(0, int(y) - 3), min(h, int(y) + 5)); xx = np.arange(int(x) - rx, int(x) + rx + 2); f = k * np.exp(-((yy - y)[:, None] ** 2 + ((xx - x) / s)[None] ** 2) / (2 * .72 ** 2)); i = np.ix_(yy, xx % w); a[i] = np.maximum(a[i], f)
    return (a * 255 + .5).clip(0, 255).astype(np.uint8)
def smooth(a, near=5, top=18):
    """在球面上做大範圍平滑（高斯，單位為度）：地平線附近保留光暈形狀，越往天頂越平。直接在攤平的照片上模糊，天頂會收成放射狀的尖點。輸入為上半球，下半球以鏡射補"""
    h, w = a.shape[:2]; k = h // 32; b = a.reshape(32, k, w // k, k, 3).mean((1, 3)).reshape(-1, 3); H2, W2 = 128, 512
    def dirs(h, w): e = (1 - (np.arange(h) + .5) / h) * np.pi / 2; u = (np.arange(w) + .5) / w * 2 * np.pi; return np.stack([np.outer(np.cos(e), np.cos(u)), np.outer(np.cos(e), np.sin(u)), np.repeat(np.sin(e)[:, None], w, 1)], -1).reshape(-1, 3).astype(np.float32)
    s = dirs(32, w // k); area = np.sqrt(1 - s[:, 2] ** 2); d = dirs(H2, W2); o = np.empty((H2 * W2, 3), np.float32)
    for i in range(0, len(d), 4096):
        q = d[i:i + 4096]; t = np.clip(q[:, 2] / .7, 0, 1); q2 = 1 / np.radians(near + (top - near) * t * t * (3 - 2 * t))[:, None] ** 2; f = (np.exp(q2 * (q @ s.T - 1)) + np.exp(q2 * (q @ (s * [1, 1, -1]).T - 1))) * area; o[i:i + 4096] = f @ b / f.sum(1, keepdims=True)
    o = np.pad(o.reshape(H2, W2, 3), ((1, 1), (1, 1), (0, 0)), mode='edge'); o[:, 0], o[:, -1] = o[:, -2], o[:, 1]; o[0] = np.roll(o[1], W2 // 2, 0)
    y = (np.arange(h) + .5) * H2 / h + .5; x = (np.arange(w) + .5) * W2 / w + .5; y0, x0 = y.astype(int), x.astype(int); fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    return ((o[y0][:, x0] * (1 - fx) + o[y0][:, x0 + 1] * fx) * (1 - fy) + (o[y0 + 1][:, x0] * (1 - fx) + o[y0 + 1][:, x0 + 1] * fx) * fy).astype(np.float32)
def run(kv):
    k, f = kv; a = read_hdr(f'{H}/assets/sky/{f}.hdr'); h, w = a.shape[:2]; a = a[:h // 2]; a = smooth(np.minimum(a, np.percentile(a, 99))) if k == 'night' else a; L = a @ np.array([.21, .72, .07], np.float32); hh = h // 2
    elev = (1 - (np.arange(hh) + .5) / hh) * 90; W = np.cos(np.radians(elev))[:, None]; b = L.reshape(hh // 8, 8, w // 8, 8).mean((1, 3)); y, x = np.unravel_index(np.argmax(b), b.shape); sel = b > b.max() * .5; ys, xs = np.nonzero(sel); az = float((xs[np.abs(xs - x) < 40].mean() + .5) / b.shape[1] * 360); el = float(90 - (ys[np.abs(xs - x) < 40].mean() + .5) / b.shape[0] * 90)
    mean = (a.clip(0, np.percentile(L, 99.7)) * W[..., None]).sum((0, 1)) / (W.sum() * w); g = 1 / float(mean @ [.21, .72, .07]); a = a * g; cap = 9.0; m = a.max(2, keepdims=True); a = np.where(m > cap, a / m * cap, a)
    hz = a[(elev > .5) & (elev < 7)].mean((0, 1)); t = a / (1 + a); v = t ** (1 / 2.2); rs = np.random.default_rng(1); v = v * 255 + rs.random(v.shape) - .5
    v = np.clip(v, 0, 255).astype(np.uint8); Image.fromarray(np.dstack([v, stars(*v.shape[:2])]) if k == 'night' else v).save(f'{PNG}/{k}.png'); return k, dict(az=round(az, 2), el=round(el, 2), gain=round(g, 5), horizon=[round(float(c), 4) for c in hz], mean=[round(float(c * g), 4) for c in mean])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: r = dict(ex.map(run, SKY.items()))
    json.dump(r, open(OUT + '/sky.json', 'w')); print(json.dumps(r, indent=1)); print({f: os.path.getsize(OUT + '/' + f) // 1024 for f in os.listdir(OUT)}, 'KB')

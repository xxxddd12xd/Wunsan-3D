"""HDRI -> 網頁用天空：只留上半球、去除日盤、可逆色調壓縮存成 JPG，並輸出各天空的太陽方位與地平線色。用法: python 3_make_sky.py"""
import os, json, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../web/public/sky'; os.makedirs(OUT, exist_ok=True)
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
def run(kv):
    k, f = kv; a = read_hdr(f'{H}/assets/sky/{f}.hdr'); h, w = a.shape[:2]; a = a[:h // 2]; L = a @ np.array([.21, .72, .07], np.float32); hh = h // 2
    elev = (1 - (np.arange(hh) + .5) / hh) * 90; W = np.cos(np.radians(elev))[:, None]; b = L.reshape(hh // 8, 8, w // 8, 8).mean((1, 3)); y, x = np.unravel_index(np.argmax(b), b.shape); sel = b > b.max() * .5; ys, xs = np.nonzero(sel); az = float((xs[np.abs(xs - x) < 40].mean() + .5) / b.shape[1] * 360); el = float(90 - (ys[np.abs(xs - x) < 40].mean() + .5) / b.shape[0] * 90)
    mean = (a.clip(0, np.percentile(L, 99.7)) * W[..., None]).sum((0, 1)) / (W.sum() * w); g = 1 / float(mean @ [.21, .72, .07]); a = a * g; cap = 9.0; m = a.max(2, keepdims=True); a = np.where(m > cap, a / m * cap, a)
    hz = a[(elev > .5) & (elev < 7)].mean((0, 1)); t = a / (1 + a); v = t ** (1 / 2.2); rs = np.random.default_rng(1); v = v * 255 + rs.random(v.shape) - .5
    Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).save(f'{OUT}/{k}.jpg', quality=90, subsampling=0); return k, dict(az=round(az, 2), el=round(el, 2), gain=round(g, 5), horizon=[round(float(c), 4) for c in hz], mean=[round(float(c * g), 4) for c in mean])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: r = dict(ex.map(run, SKY.items()))
    json.dump(r, open(OUT + '/sky.json', 'w')); print(json.dumps(r, indent=1)); print({f: os.path.getsize(OUT + '/' + f) // 1024 for f in os.listdir(OUT)}, 'KB')

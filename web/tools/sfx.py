# 把挑選好的錄音處理成網頁用的音效：裁切、無縫循環、頻段分工、統一響度，輸出 public/audio/*.mp3 與 index.json
# 用法：python tools/sfx.py [錄音資料夾]    需要 numpy 與 ffmpeg；預設讀取桌面的 SFX-chosen（原始錄音不放進 git）
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
SR, PAD = 48000, .15          # PAD：循環前後多留的長度。mp3 編碼會在開頭加空白，有餘裕就不影響接縫
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Desktop/SFX-chosen')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/audio'); rng = np.random.default_rng(7)

def load(key):
    f = next(os.path.join(SRC, n) for n in sorted(os.listdir(SRC)) if n.startswith(key + '_'))
    ch = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().strip(','))
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, ch).T.astype(float)
def eq(x, *pts):              # 以 [Hz, dB] 折線調整頻率響應（零相位）
    n = x.shape[-1]; f = np.fft.rfftfreq(n, 1 / SR); g = np.interp(np.log(np.maximum(f, 1)), [np.log(p[0]) for p in pts], [p[1] for p in pts]); return np.fft.irfft(np.fft.rfft(x) * 10 ** (g / 20), n)
def loud(x):                  # 近似 LUFS：人耳加權後的有效值
    y = eq(np.atleast_2d(x), (20, -14), (38, -6), (100, -1), (1000, 0), (2000, 3), (4000, 4), (20000, 4)); return 10 * np.log10((y ** 2).mean() * len(y) + 1e-12) - .7
def level(x, lufs=-24, top=.95): y = x * 10 ** ((lufs - loud(x)) / 20); return y * min(1, top / abs(y).max())
def flatten(x, amount=.8, win=1.5):   # 壓平錄音本身的大小起伏，陣風等變化改由程式控制
    n = x.shape[-1]; f = np.fft.rfftfreq(n, 1 / SR); e = np.fft.irfft(np.fft.rfft((x ** 2).mean(0)) * np.exp(-(f * win) ** 2 * 3), n); e = np.sqrt(np.maximum(e, e.max() * 1e-4)); return x * (np.median(e) / e) ** amount
def steady(x, sec):           # 找出最平穩、沒有突兀事件的一段，回傳起點（取樣數）
    k = SR // 4; m = (x ** 2).mean(0); e = 10 * np.log10(m[:len(m) // k * k].reshape(-1, k).mean(1) + 1e-12); w = int((sec + 3) * 4); c = [np.std(e[i:i + w]) + .35 * (e[i:i + w].max() - np.median(e[i:i + w])) for i in range(2, len(e) - w)]; return (int(np.argmin(c)) + 2) * k
def loop(x, start, n, fade=2.):       # 尾端與開頭等功率交叉淡化，首尾相接
    k = int(fade * SR); y = x[:, start:start + n].copy(); t = np.linspace(0, np.pi / 2, k); y[:, :k] = y[:, :k] * np.sin(t) + x[:, start + n:start + n + k] * np.cos(t); return y
def bed(x, sec, fade=2.): return loop(x, steady(x, sec), int(sec * SR), fade)
def cut(x, a, b, fi=.003, fo=.12): y = x[:, int(a * SR):int(b * SR)].copy(); i, o = int(fi * SR), int(fo * SR); y[:, :i] *= np.linspace(0, 1, i); y[:, -o:] *= np.cos(np.linspace(0, np.pi / 2, o)); return y
mono = lambda x: x.mean(0, keepdims=True)

# ---------- 公車引擎 ----------
# 錄音每秒燃爆 25.45 次。六缸引擎每轉燃爆 3 次，相當於公車的 509 rpm。
# 怠速：直接用錄音，微調到 560 rpm。行駛：把每一次燃爆切成一小段，依目標轉速重新排列，
# 音色（車體共鳴）不變、只有節奏變密。單純加速播放會連共鳴一起變尖，聽起來像摩托車。
FIRE, IDLE, RUN = 25.45, 560, [760, 1000, 1300]
def engine():
    x = load('01'); y = eq(x[1] * .8 + x[0] * .35, (18, -30), (27, -15), (45, -3), (70, 0), (20000, 0)); n = len(y); F = np.fft.rfftfreq(n, 1 / SR)
    X = np.fft.fft(x[1]); f = np.fft.fftfreq(n, 1 / SR); X[(f < 22) | (f > 29)] = 0; ph = np.unwrap(np.angle(np.fft.ifft(X))) / 2 / np.pi                     # 燃爆相位
    H = np.fft.rfft(y); H[(F < 900) | (F > 6000)] = 0; e = abs(np.fft.irfft(H, n)); b = (ph % 1 * 60).astype(int) % 60; prof = np.bincount(b, e, 60) / np.bincount(b, minlength=60); peak = (prof.argmax() + .5) / 60
    at = np.searchsorted(ph, np.arange(np.ceil(ph[SR // 2]), ph[-SR // 2]) + peak); at = at[(at > SR // 4) & (at < n - SR // 4)]                                 # 每次敲擊的位置
    print(f'  引擎：{len(at)} 次燃爆，間隔 {np.diff(at).mean() / SR * 1000:.1f} ms，敲擊起伏 {prof.max() / prof.min():.1f} 倍')
    k = int(9 * FIRE); s = steady(y[None], 10); i = np.searchsorted(at, s); raw = loop(y[None], at[i], at[i + k] - at[i], 1.)[0]                                 # 整數次燃爆，低頻相位才接得起來
    m = round(len(raw) * FIRE / (IDLE / 20)); out = {IDLE: np.interp(np.arange(m) / m * len(raw), np.arange(len(raw) + 1), np.append(raw, raw[0]))}
    a, h, d = int(.009 * SR), int(.014 * SR), int(.024 * SR); win = np.concatenate([np.sin(np.linspace(0, np.pi / 2, a)) ** 2, np.ones(h), np.cos(np.linspace(0, np.pi / 2, d)) ** 2]); uneven = 1 + rng.uniform(-.14, .14, 6)
    for rpm in RUN:
        f0 = rpm / 20; c = 6 * round(6 * f0 / 6); z = np.zeros(round(c / f0 * SR)); j = 0
        for q in range(c): j = (j + 1 + rng.integers(0, 4)) % len(at); p = at[j] - a - int(.002 * SR); t = round(q / f0 * SR + rng.normal(0, .0004) * SR); z[(t + np.arange(len(win))) % len(z)] += y[p:p + len(win)] * win * uneven[q % 6] * rng.uniform(.88, 1.12)
        out[rpm] = eq(z, (20, -8), (f0 * .8, 3), (f0 * 1.3, 5), (170, 3), (400, 0), (20000, 0))       # 轉速升高後補回低頻的重量
    return {f'bus{r}': (level(v[None], -20), 'loop') for r, v in out.items()}

# ---------- 環境：各占不同頻段，疊在一起才不會糊 ----------
def city():   return {'city': (level(flatten(bed(eq(load('02'), (30, -24), (60, -3), (90, 0), (1500, 0), (3000, -3), (9000, -6)), 32), .5), -24), 'loop')}              # 主體：100-2000 Hz
def trees():  return {'trees': (level(flatten(bed(eq(load('03'), (60, -40), (180, -22), (450, -5), (900, 0), (3000, 3), (7000, 6), (16000, 0)), 28)), -24), 'loop')}      # 只留枝葉的中高頻，低頻車聲交給 city 與 traffic
def traffic():return {'traffic': (level(flatten(bed(mono(eq(load('備選A'), (30, -20), (55, 0), (450, 0), (1000, -9), (2500, -30))), 30)), -24), 'loop')}                    # 只留遠處低沉的隆隆聲，順便濾掉施工與嗶聲
def night():  a = level(bed(eq(load('05'), (150, -50), (400, -12), (1500, 0), (9000, 0), (14000, -12)), 24), -24); b = level(bed(eq(load('備選B'), (1500, -12), (4000, 0), (7000, -4), (12000, -12)), 24), -31); return {'night': (level(a + b, -24), 'loop')}
def cabin():  return {'cabin': (level(flatten(bed(eq(load('備選E'), (25, -18), (50, -3), (90, 0), (20000, 0)), 24), .7), -22), 'loop')}
def aircon(): return {'aircon': (level(bed(mono(load('08')), 10, 1.), -24), 'loop')}
# 校園人聲：原錄音有外語，只取沒有單一人聲突出的片段（秒），兩層錯開相疊並削弱子音，聽得出是學生嬉鬧但聽不出字句
KIDS = [41.0, 59.4, 96.4, 109.6, 138.0]
def kids():
    x = eq(mono(load('04')), (150, -30), (350, 0), (1400, 0), (2400, -8), (5000, -30)); k, f = int(5 * SR), int(1.25 * SR); step = k - f; w = np.ones(k); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); y = np.zeros(step * len(KIDS))
    for layer, order in enumerate([range(len(KIDS)), [(i * 3 + 2) % len(KIDS) for i in range(len(KIDS))]]):
        for i, j in enumerate(order): s = int(KIDS[j] * SR); y[(i * step + layer * step // 2 + np.arange(k)) % len(y)] += level(x[:, s:s + k], -24)[0] * w
    return {'kids': (level(flatten(y[None], .4), -24), 'loop')}
# ---------- 校門 ----------
def door():   x = mono(load('06')); x = x * .9 / abs(x).max(); return {'doorOpen': (cut(x, .03, 1.9), 'shot'), 'doorSwing': (cut(x, 4.12, 5.02), 'shot'), 'doorShut': (cut(x, 5.03, 6.5), 'shot')}
def drag():   return {'drag': (level(flatten(bed(eq(load('備選D'), (25, -12), (50, 0), (90, 4), (300, 8), (3000, 8)), 8, 1.), .6), -26), 'loop')}

def save(name, x, kind):
    n = x.shape[-1]; p = int(PAD * SR); y = np.concatenate([x[:, -p:], x, x[:, :p]], 1) if kind == 'loop' else x; f = os.path.join(OUT, name + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(y)), '-i', '-', '-c:a', 'libmp3lame', '-q:a', '3', '-map_metadata', '-1', f], input=y.T.astype('<f4').tobytes(), check=True)
    print(f'  {name:10s}{n / SR:6.1f}s  {len(x)} 聲道  {loud(x):6.1f} LUFS  峰值 {abs(x).max():.2f}  {os.path.getsize(f) // 1024} KB'); return name, {'file': name + '.mp3', **({'loop': [PAD, PAD + n / SR]} if kind == 'loop' else {})}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(6) as ex: jobs = [ex.submit(f) for f in (engine, city, trees, traffic, night, cabin, aircon, kids, door, drag)]; made = {k: v for j in jobs for k, v in j.result().items()}; index = dict(ex.map(lambda i: save(i[0], *i[1]), made.items()))
    json.dump(index, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)

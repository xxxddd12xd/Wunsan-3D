"""三種鳥的外形與羽色設定，建模 (11_build_birds.py) 與貼圖 (10_bird_textures.py) 共用。不依賴 bpy。
體型直接量自參考照片：座標是照片放大後的像素（白頭翁、麻雀 ×2；珠頸斑鳩縮成寬 1400），鳥都面向右。
body = 由尾基到嘴基的中線與半徑 [x, y, r]；k = 每像素幾公尺（由體長換算）"""
import numpy as np
A = np.array
# 貼圖圖集 1024²（由上往下）：身體 0~512（橫=尾到頭，直=背到腹，左右對稱）、羽毛 512~896 每格 128 寬、雜項 896~1024 每格 128
ATLAS, BODY_H, FEATHER_H, CELL = 1024, 512, 384, 128
FEATHER = dict(primary=0, secondary=1, tertial=2, greater=3, median=4, lesser=5, tail_mid=6, tail_out=7)
SWATCH = dict(bill=0, bill_low=1, leg=2, claw=3, eye=4, under=5, mouth=6)

SPECIES = dict(
    bulbul=dict(ref='白頭翁.webp', scale=2, length=.19, k=.19 / 977, wide=.86,
        body=[(372, 668, 22), (410, 635, 48), (455, 592, 76), (515, 540, 98), (590, 474, 109), (655, 415, 103), (702, 360, 86), (735, 310, 76), (766, 288, 66), (798, 284, 45), (822, 288, 21)],
        bill=dict(base=(806, 287), tip=(906, 298), h=17, w=15, hook=7, kind='slim'), eye=(772, 297, 14), neck=(700, 370), head=(690, 760),
        foot=(640, 662), hip=(560, 610), leg=.0052, tail=dict(base=(400, 645), tip=(160, 925), n=12, w=.0155, fan=.13, fork=.03),
        wing=dict(s=(722, 412), t=(280, 632), d=104), span=.125, chord=.062, shoulder=(668, 405)),
    sparrow=dict(ref='麻雀.jpg', scale=2, length=.14, k=.14 / 588, wide=.92,
        body=[(303, 540, 16), (335, 512, 34), (378, 480, 56), (430, 446, 78), (486, 408, 89), (536, 362, 85), (560, 316, 68), (561, 276, 60), (584, 256, 47), (610, 256, 32), (628, 261, 15)],
        bill=dict(base=(612, 261), tip=(674, 265), h=19, w=17, hook=3, kind='cone'), eye=(583, 253, 11), neck=(548, 325), head=(535, 578),
        foot=(478, 652), hip=(452, 520), leg=.0044, tail=dict(base=(328, 520), tip=(205, 636), n=12, w=.0130, fan=.10, fork=.05),
        wing=dict(s=(590, 366), t=(312, 512), d=100), span=.100, chord=.050, shoulder=(545, 350)),
    dove=dict(ref='珠頸斑鳩.jpg', scale=1400 / 2048, length=.30, k=.30 / 1212, wide=.88,
        body=[(350, 600, 20), (420, 585, 42), (510, 556, 72), (620, 516, 108), (740, 476, 138), (850, 442, 134), (930, 396, 104), (985, 345, 74), (1025, 300, 60), (1062, 282, 52), (1096, 288, 37), (1122, 306, 15)],
        bill=dict(base=(1106, 302), tip=(1172, 368), h=12, w=11, hook=9, kind='slim'), eye=(1083, 276, 13), neck=(965, 375), head=(945, 1040),
        foot=(776, 752), hip=(715, 600), leg=.0082, tail=dict(base=(430, 580), tip=(0, 660), n=12, w=.0235, fan=.085, fork=-.12),
        wing=dict(s=(930, 425), t=(318, 552), d=172), span=.215, chord=.105, shoulder=(850, 400)),
)

class Shape:
    """身體曲面：u = 0 尾基 ~ 1 嘴基，th = 0 背中線 ~ pi 腹中線。side() 回傳照片座標，width() 回傳側向半寬 (像素)"""
    N = 400
    def __init__(s, sp):
        s.sp = sp; P = A(sp['body'], float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
        for i in range(1, len(Q) - 2):
            a, b, c, d = Q[i - 1:i + 3]; t = np.linspace(0, 1, 40, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        o = np.vstack([*o, P[-1:]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(o[:, :2], axis=0).T))]; q = np.linspace(0, L[-1], s.N); s.c = np.stack([np.interp(q, L, o[:, i]) for i in (0, 1)], 1); s.r = np.interp(q, L, o[:, 2]); s.len = L[-1]
        s.r = s.r * np.sqrt(np.clip(np.minimum((np.arange(s.N) + .15) / 9, (s.N - 1 - np.arange(s.N) + .15) / 5), 0, 1))                                        # 兩端收圓
        t = np.gradient(s.c, axis=0); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); g = np.exp(-np.linspace(-2, 2, 91) ** 2); a = np.convolve(np.pad(a, 45, 'edge'), g / g.sum(), 'valid')       # 頸部轉折放緩，斷面才不會交叉
        s.a = a; s.n = np.stack([np.sin(a), -np.cos(a)], 1); s.w = s.r * sp['wide']
    def _at(s, v, u): return np.interp(np.clip(u, 0, 1) * (s.N - 1), np.arange(s.N), v)
    def side(s, u, th):
        r = s._at(s.r, u) * np.cos(th); return s._at(s.c[:, 0], u) + s._at(s.n[:, 0], u) * r, s._at(s.c[:, 1], u) + s._at(s.n[:, 1], u) * r
    def width(s, u, th): return s._at(s.w, u) * np.sin(th)
    def lateral(s, x, y, floor=.30):
        """照片座標 (x, y) 處的身體側面離中線多遠 (像素)；超出身體的地方（翼尖）漸收到 floor 倍半徑"""
        x, y = np.asarray(x, float), np.asarray(y, float); d = (s.c[:, 0] - x[..., None]) ** 2 + (s.c[:, 1] - y[..., None]) ** 2; i = np.argmin(d / np.maximum(s.r, 12) ** 2, -1); c = np.sqrt(np.take_along_axis(d, i[..., None], -1)[..., 0]) / np.maximum(s.r[i], 1)
        return s.w[i] * np.maximum(np.sqrt(np.clip(1 - c ** 2, 0, 1)), floor)
    def world(s, x, y, lat=0):
        """照片座標 -> 公尺（x 向前、y 向左、z 向上，原點在腳底）"""
        k, f = s.sp['k'], s.sp['foot']; return np.stack(np.broadcast_arrays((np.asarray(x, float) - f[0]) * k, np.asarray(lat, float) * k, (f[1] - np.asarray(y, float)) * k), -1)

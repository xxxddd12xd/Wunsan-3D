"""白頭翁、麻雀、珠頸斑鳩的羽色貼圖 -> textures/bird_*.png。用法: python 10_bird_textures.py
身體以照片的側面座標作畫（遮罩的數字就是照片像素），顏色在照片上取樣；照片本身不進貼圖。看不到的腹面與翼下依同種特徵補足"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from lib_birds import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); N = ATLAS; rng = np.random.default_rng(7)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a + 1e-9), 0, 1))
def noise(h, w, fy, fx, seed):
    """各向異性雜訊：fy、fx 是兩個方向的格數"""
    r = np.random.default_rng(seed).random((max(2, int(fy)), max(2, int(fx)))); return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((w, h), 3), float) / 255 - .5
class Paint:
    def __init__(s, h, w): s.c = np.zeros((h, w, 3)); s.h, s.w = h, w
    def lay(s, col, m=1.): m = np.broadcast_to(m, (s.h, s.w))[..., None]; s.c = s.c * (1 - m) + A(col, float) * m
    def mul(s, m): s.c = s.c * np.broadcast_to(m, (s.h, s.w))[..., None]

def body(name, S):
    h, w = BODY_H, N; u, th = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h * np.pi); X, Y = S.side(u, th); P = Paint(h, w); X, Y = X + noise(h, w, 40, 90, 1) * 8 + noise(h, w, 120, 260, 2) * 5, Y + noise(h, w, 40, 90, 3) * 8 + noise(h, w, 120, 260, 4) * 5
    blob = lambda x, y, rx, ry, soft=.35, rot=0: (lambda a, b: 1 - ss(1 - soft, 1 + soft, np.sqrt((a / rx) ** 2 + (b / ry) ** 2)))((X - x) * np.cos(rot) + (Y - y) * np.sin(rot), -(X - x) * np.sin(rot) + (Y - y) * np.cos(rot))
    up = lambda a, b: ss(a, b, th / np.pi)                                                         # 0 背 ~ 1 腹
    if name == 'bulbul':
        P.lay((128, 127, 120)); P.lay((132, 130, 96), (1 - ss(400, 520, X)) * .6); P.lay((226, 223, 211), up(.50, .62)); P.lay((206, 204, 170), up(.6, .75) * (1 - ss(380, 480, X)) * .8)
        P.lay((142, 120, 106), ss(630, 690, X + (Y - 450) * .25) * ss(300, 380, Y) * up(.30, .52)); P.lay((108, 86, 74), blob(690, 345, 62, 46) * .9)
        head = ss(640, 668, X) * (1 - ss(318, 352, Y - (X - 700) * .10)); P.lay((24, 22, 24), head); P.lay((62, 42, 36), blob(722, 332, 46, 26))
        P.lay((246, 246, 244), ss(652, 664, X) * (1 - ss(748, 768, X - (Y - 260) * .55)) * (1 - ss(300, 314, Y + (X - 700) * .06)))                                     # 枕部白斑：越過後腦左右相連
        P.lay((20, 19, 21), blob(690, 316, 46, 9)); P.lay((232, 222, 214), blob(718, 334, 19, 15)); P.lay((240, 238, 234), blob(782, 356, 44, 26, .3, -.55) * ss(330, 342, Y)); P.lay((118, 116, 118), blob(800, 300, 16, 13)); P.lay((22, 20, 22), blob(790, 326, 32, 6, .4, -.45))
    elif name == 'sparrow':
        P.lay((176, 130, 94)); P.lay((160, 126, 98), 1 - ss(360, 430, X)); P.lay((206, 184, 160), up(.48, .62)); P.lay((222, 208, 190), up(.7, .9) * .7)
        back = ss(400, 450, X) * (1 - ss(570, 600, X)) * (1 - up(.34, .46)) * ss(286, 300, Y + (X - 500) * -.05); P.lay((188, 112, 70), back * .8)
        k = np.abs(((th / np.pi * 11 + noise(h, w, 6, 30, 8) * .7) % 1) - .5); dash = ss(-.12, .10, noise(h, w, 24, 34, 9)); P.lay((38, 28, 26), back * (1 - ss(.10, .22, k)) * dash)
        P.lay((236, 228, 222), ss(500, 520, X) * ss(252, 268, Y) * (1 - ss(322, 344, Y)) * (1 - up(.86, .95)))                                                        # 白頰與頸圈
        P.lay((146, 84, 72), ss(468, 484, X) * (1 - ss(252, 268, Y + (X - 560) * -.22)) * (1 - ss(612, 630, X)) * (1 - up(.62, .7)))
        P.lay((34, 28, 30), blob(556, 297, 23, 17, .25)); P.lay((26, 22, 24), blob(606, 262, 26, 11)); P.lay((24, 20, 23), blob(612, 308, 24, 48, .25, .25)); P.lay((24, 20, 23), blob(594, 330, 20, 26) * up(.55, .7))
    else:
        P.lay((128, 112, 98)); P.lay((186, 152, 132), up(.42, .60)); P.lay((198, 174, 150), up(.62, .80) * (1 - ss(520, 700, X))); P.lay((182, 146, 128), ss(900, 985, X))
        P.lay((176, 178, 180), ss(1030, 1085, X - (Y - 280) * .3)); P.lay((206, 200, 194), ss(1035, 1060, X) * up(.70, .85) * .7)
        patch = blob(972, 384, 48, 84, .16, .42) + blob(925, 335, 46, 20, .3, .2) * .9; patch = np.clip(patch, 0, 1) * (1 - up(.66, .76)); P.lay((26, 24, 26), patch)      # 頸側黑底白點，背後相連
        gx, gy = u * S.len / 11.5, th / np.pi * 26; gx = gx + .5 * (np.floor(gy) % 2); d = np.hypot((gx % 1 - .5) + noise(h, w, 90, 200, 5) * .35, (gy % 1 - .5) + noise(h, w, 90, 200, 6) * .35); P.lay((238, 234, 226), patch * (1 - ss(.24, .36, d)))
        P.lay((92, 92, 98), blob(1108, 300, 14, 5, .4, .75) * .7)
    # 羽毛質感：交錯的羽緣與順著羽流的細絲
    n = {'dove': 46}.get(name, 38); gx, gy = u * n, th / np.pi * n * .62; gx = gx + .5 * (np.floor(gy) % 2) + noise(h, w, n * .7, n, 21) * .7; gy = gy + noise(h, w, n * .7, n, 22) * .5; fx, fy = gx % 1, gy % 1 - .5; edge = ss(.0, .30, fx - .55 * fy * fy * 2); P.mul(1 + (edge - .7) * .11 * ss(.98, .80, u)); P.mul(1 + noise(h, w, 300, 60, 11) * .22 + noise(h, w, 500, 220, 12) * .14); return P.c

# 羽毛：底色、羽緣色、羽緣寬、羽尖色與長度、羽軸。leaf() 的 x=-1 是前緣（外瓣）
def feather(base, rim, rw=.22, tip=None, tl=0, outer=None, ow=.5, core=None, seed=0):
    h, w = FEATHER_H, CELL; y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w * 2 - 1, indexing='ij'); P = Paint(h, w); P.lay(base)
    if core: P.lay(core, 1 - ss(.35, .75, np.abs(x) + ss(.75, 1, y) * .4))
    if outer: P.lay(outer, 1 - ss(-1 + ow * 2 - .15, -1 + ow * 2 + .15, x))
    P.lay(rim, np.clip(ss(1 - rw, 1 - rw * .4, np.abs(x)) + ss(1 - rw * .35, 1 - rw * .1, y), 0, 1) * .85)
    if tip: P.lay(tip, ss(1 - tl - .03, 1 - tl + .03, y + noise(h, w, 4, 14, seed + 5) * .05))
    barb = np.sin((y * 150 + np.abs(x) * 26) * 2) * .035; P.mul(1 + barb + noise(h, w, 60, 9, seed) * .14 + noise(h, w, 200, 60, seed + 1) * .08); P.mul(1 - .34 * (1 - ss(.02, .09, np.abs(x + .12)))); P.mul(.72 + .28 * ss(0, .35, y)); return P.c      # 羽軸；根部被上一列蓋住，較暗
FEATHERS = dict(
    bulbul=dict(primary=((92, 84, 78), (120, 112, 104), .12, None, 0, (150, 142, 44), .34), secondary=((104, 96, 78), (150, 140, 62), .14, None, 0, (176, 160, 32), .66), tertial=((122, 116, 98), (146, 138, 92), .2, None, 0, (138, 130, 66), .5), greater=((126, 122, 84), (150, 142, 74), .24), median=((126, 124, 110), (140, 137, 116), .26), lesser=((126, 125, 118), (138, 137, 130), .28), tail_mid=((112, 104, 96), (138, 130, 110), .14, None, 0, (150, 140, 50), .22), tail_out=((98, 88, 84), (150, 144, 122), .12, None, 0, (158, 148, 46), .42)),
    sparrow=dict(primary=((62, 48, 44), (176, 128, 92), .20, None, 0, (188, 132, 92), .20), secondary=((52, 40, 38), (198, 128, 80), .34, None, 0, (196, 118, 70), .30), tertial=((40, 32, 32), (212, 158, 112), .38), greater=((44, 34, 34), (194, 114, 68), .42, (236, 214, 190), .10), median=((34, 27, 28), (170, 98, 64), .20, (242, 236, 228), .26), lesser=((158, 92, 64), (178, 112, 80), .3), tail_mid=((88, 68, 58), (178, 142, 112), .28), tail_out=((62, 48, 44), (190, 156, 128), .24)),
    dove=dict(primary=((82, 72, 68), (142, 128, 116), .10), secondary=((108, 95, 86), (150, 134, 118), .13), tertial=((116, 101, 89), (176, 156, 132), .15), greater=((124, 110, 98), (170, 150, 128), .13, None, 0, (138, 130, 122), .3), median=((116, 101, 88), (186, 162, 134), .20), lesser=((122, 105, 90), (188, 162, 134), .24), tail_mid=((122, 109, 98), (140, 126, 114), .12), tail_out=((62, 56, 56), (96, 88, 84), .08, (236, 234, 230), .30)))
SW = dict(bulbul=dict(bill=(30, 29, 32), bill_low=(44, 43, 46), leg=(42, 40, 42), claw=(26, 25, 26), iris=(38, 24, 18), under=(196, 190, 170), mouth=(170, 90, 70)),
          sparrow=dict(bill=(48, 46, 50), bill_low=(74, 72, 74), leg=(190, 118, 92), claw=(96, 66, 56), iris=(52, 32, 22), under=(188, 172, 156), mouth=(180, 100, 80)),
          dove=dict(bill=(62, 60, 64), bill_low=(74, 72, 76), leg=(196, 92, 104), claw=(52, 46, 48), iris=(226, 104, 48), under=(140, 134, 132), mouth=(180, 90, 90)))
def swatch(k, c, name):
    n = CELL; y, x = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, (np.arange(n) + .5) / n * 2 - 1, indexing='ij'); P = Paint(n, n); P.lay(c)
    if k == 'eye':                                                                                  # 直向 v = 瞳孔中心到眼眶
        v = (y + 1) / 2; P.lay((8, 7, 8)); P.lay(c, ss(.40, .46, v)); P.lay({'dove': (196, 84, 60), 'bulbul': (20, 18, 19), 'sparrow': (24, 20, 20)}[name], ss(.72, .78, v)); return P.c
    if k == 'leg': P.mul(.86 + .20 * ss(.05, .30, (y * 7) % 1) + .06 * np.sin(x * 9))                  # 橫向鱗片
    if k.startswith('bill'): P.mul(1.08 - .25 * ss(-1, 1, y))
    P.mul(1 + noise(n, n, 16, 16, 3) * .16); return P.c
if __name__ == '__main__':
    for name, sp in SPECIES.items():
        im = np.zeros((N, N, 3)); im[:BODY_H] = body(name, Shape(sp))
        for f, i in FEATHER.items(): im[BODY_H:BODY_H + FEATHER_H, i * CELL:(i + 1) * CELL] = feather(*FEATHERS[name][f], seed=i * 7)
        for k, i in SWATCH.items(): im[BODY_H + FEATHER_H:, i * CELL:(i + 1) * CELL] = swatch(k, SW[name]['iris' if k == 'eye' else k], name)
        Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(f'{OUT}/bird_{name}.png'); print('bird_' + name)
    # 鳥巢：草莖與細枝。橫向每一條是一種顏色，直向是纖維
    n = 512; r = np.random.default_rng(5); base = A([(156, 128, 88), (124, 96, 64), (178, 152, 108), (98, 76, 54), (140, 112, 74), (86, 66, 50), (166, 138, 96), (112, 88, 60)], float)
    band = base[(np.arange(n) // 16 * 5 % 8)][None].repeat(n, 0); g = np.asarray(Image.fromarray((r.random((n // 32, n)) * 255).astype(np.uint8)).resize((n, n), 3), float) / 255; h = np.asarray(Image.fromarray((r.random((n // 4, n // 4)) * 255).astype(np.uint8)).resize((n, n), 3), float) / 255
    Image.fromarray(np.clip(band * (.62 + .50 * g + .22 * h)[..., None], 0, 255).astype(np.uint8)).save(f'{OUT}/nest.png'); print('nest')

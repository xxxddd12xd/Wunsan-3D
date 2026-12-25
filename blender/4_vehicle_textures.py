"""公車塗裝與 LED 路線牌貼圖 -> textures/bus.png、bus_led.jpg。用法: python 4_vehicle_textures.py
依「橘12」實車照片的左側與車頭重繪；照片沒拍到的右側（車門側）與車尾為推定。
bus.png 的 alpha 不是透明度，是表面種類：255 烤漆、128 霧面塑膠、20 玻璃（不用 0，縮圖時顏色才不會遺失；網頁端 materials.js 依此決定粗糙度）"""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); FD = 'C:/Windows/Fonts/'
KAI, HEI, SERIF = FD + 'kaiu.ttf', FD + 'msjhbd.ttc', FD + 'timesbd.ttf'

# 與 5_build_vehicles.py 的 BUS 相同：車長、車頭 x、各視圖在圖集的位置 (px) 與比例 (px/m)
L, XF, ZT, N = 11.1, 5.0, 3.2, 4096
SIDE, FACE = N / L, 600
SS = 2                                                  # 超取樣倍率
rgb = Image.new('RGB', (N * SS, N * SS), (232, 232, 228)); kind = Image.new('L', rgb.size, 255)
D, K = ImageDraw.Draw(rgb), ImageDraw.Draw(kind)
WHITE, RED, YEL, DARK, GLASS = (236, 236, 233), (214, 34, 28), (246, 178, 62), (26, 27, 29), (17, 22, 27)


class View:
    """公尺座標 -> 圖集像素。flip=True 時 a 軸向左"""
    def __init__(s, x0, y0, k, a0, flip): s.x0, s.y0, s.k, s.a0, s.f = x0, y0, k, a0, -1 if flip else 1
    def p(s, a, z): return ((s.x0 + (a - s.a0) * s.f * s.k) * SS, (s.y0 + (ZT - z) * s.k) * SS)
    def poly(s, pts, col, k=None):
        q = [s.p(*p) for p in pts]; D.polygon(q, fill=col)
        if k is not None: K.polygon(q, fill=k)
    def rect(s, a0, a1, z0, z1, col, k=None, r=0):
        (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); b = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)); R = r * s.k * SS
        D.rounded_rectangle(b, R, fill=col)
        if k is not None: K.rounded_rectangle(b, R, fill=k)
    def line(s, pts, col, w, k=None):
        q = [s.p(*p) for p in pts]; w = max(1, round(w * s.k * SS)); D.line(q, fill=col, width=w, joint='curve')
        if k is not None: K.line(q, fill=k, width=w, joint='curve')
    def dot(s, a, z, r, col, k=None):
        x, y = s.p(a, z); r *= s.k * SS; D.ellipse((x - r, y - r, x + r, y + r), fill=col)
        if k is not None: K.ellipse((x - r, y - r, x + r, y + r), fill=k)
    def text(s, a, z, t, font, h, col, stroke=0): D.text(s.p(a, z), t, font=ImageFont.truetype(font, round(h * s.k * SS)), fill=col, anchor='mm', stroke_width=round(stroke * s.k * SS), stroke_fill=col)
    def glass(s, a0, a1, z0, z1, r=.05): s.rect(a0 - .025, a1 + .025, z0 - .025, z1 + .025, DARK, 128, r + .02); s.rect(a0, a1, z0, z1, GLASS, 20, r)


def bez(P, n=24):
    """通過各點的平滑曲線 (Catmull-Rom)"""
    o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return o + [P[-1]]


def ref(u, v): return XF - u / 1680 * L, 3.10 - v * 2.77 / 480       # 拉正後照片 (1680x480) 的像素 -> 車身座標


def eagle(V, a, z, w, col):
    """雙翼徽：左右各五道翼條 + 中央圓徽"""
    for s in (-1, 1):
        for i in range(5):
            t = i / 4; V.line([(a + s * w * (.09 + .02 * i), z + w * (.10 - .055 * i)), (a + s * w * (.5 - .075 * i), z + w * (.17 - .085 * i))], col, w * .032)
    V.dot(a, z + w * .04, w * .085, col); V.dot(a, z + w * .04, w * .05, WHITE); V.poly([(a - w * .05, z - w * .04), (a + w * .05, z - w * .04), (a, z - w * .17)], col)


def swoosh(V, s=1):
    """紅、黃飄帶。左側照片實測，右側以同樣造型鏡射"""
    R = lambda L_: [ref(*p) for p in L_]
    V.poly(R(bez([(225, 285), (290, 252), (420, 247), (560, 270), (660, 300)]) + bez([(655, 296), (560, 290), (420, 262), (300, 262)])), YEL)
    V.poly(R(bez([(760, 372), (830, 425), (900, 438), (960, 425), (1010, 385), (1060, 330), (1150, 312), (1400, 300), (1680, 291)]) + [(1680, 270), (900, 300)]), YEL)
    V.poly(R(bez([(395, 367), (560, 315), (700, 270), (840, 250), (1000, 250), (1680, 258)]) + bez([(1680, 288), (1300, 300), (1000, 316), (880, 340), (680, 408)]) + [(560, 452), (505, 445)]), RED)


def side(V, left):
    V.rect(XF, XF - L, .3, ZT, WHITE); swoosh(V)
    e = lambda u: ref(u, 0)[0]; z = lambda v: ref(0, v)[1]
    V.rect(XF, e(985), z(20), ZT, RED); V.rect(XF, XF - L, .3, z(461), RED)                       # 車頂紅帶、裙板紅帶
    V.rect(e(415), e(1105), z(460), z(447), (120, 122, 124))                                       # 下緣灰底圓點帶
    for i in range(22): V.dot(e(424 + i * 31.8), z(450), .055, WHITE)
    for u in (395, 660, 905, 1040): V.line([(e(u), z(300)), (e(u), z(462))], (196, 197, 196), .006)    # 蒙皮接縫
    V.line([(XF, z(33)), (XF - L, z(33))], (188, 189, 188), .010); V.line([(e(205), z(362)), (XF - L, z(362))], (205, 206, 205), .005)
    if left:
        V.glass(e(35), e(170), z(280), z(112), .03); V.line([(e(28), z(236)), (e(178), z(236))], DARK, .03, 128)      # 駕駛窗
        win = [(215, 415), (435, 660), (678, 905), (1040, 1222), (1240, 1415), (1432, 1545)]
    else: win = [(395, 540), (560, 660), (965, 1130), (1150, 1300), (1320, 1440), (1460, 1550)]
    for i, (a, b) in enumerate(win):
        V.glass(e(a), e(b), z(236), z(42), .04 if i < len(win) - 1 else .14)
        if (i in (1, 3)) if left else (i in (1, 2, 4)):                                                # 上下分割的推拉窗
            V.line([(e(a), z(100)), (e(b), z(100))], DARK, .05, 128); m = (e(a) + e(b)) / 2; V.line([(m, z(100)), (m, z(236))], DARK, .03, 128)
            V.rect(e(b - 34), e(b - 6), z(230), z(52), (104, 88, 66), 128)                              # 收攏的窗簾
    if left:                                                                                           # 緊急出口
        V.glass(e(922), e(1012), z(94), z(42), .03); V.glass(e(932), e(1010), z(238), z(126), .03); V.line([(e(918), z(108)), (e(1030), z(108))], (205, 206, 205), .01); V.dot(e(990), z(283), .075, DARK, 128)
        V.text(e(811), z(314), '高雄客運', KAI, .47, WHITE, .008); V.text(e(1396), z(424), 'bus', SERIF, .40, RED); V.text(e(1328), z(414), 'K', SERIF, .62, RED)
        eagle(V, e(76), z(376), .88, (205, 60, 52)); V.text(e(76), z(416), 'Kaohsiung Bus', HEI, .105, (190, 74, 66))
    else:
        V.text(e(545), z(372), '高雄客運', KAI, .36, WHITE, .006); V.text(e(1384), z(418), 'Kbus', SERIF, .46, RED)
    for u0, u1 in ((400, 520), (530, 655), (690, 800), (815, 905)): hatch(V, e(u0), e(u1), z(440), z(385))
    for i in range(10): V.rect(e(1566), e(1624), z(160 + i * 10 + 6), z(160 + i * 10), (70, 72, 74), 128)      # 散熱格柵
    for i in range(12): V.rect(e(1482), e(1566), z(310 + i * 12 + 7), z(310 + i * 12), (70, 72, 74), 128)


def hatch(V, a0, a1, z0, z1):
    """側板檢修門：縫、鉸鏈、鎖孔"""
    V.line([(a0, z0), (a0, z1), (a1, z1), (a1, z0), (a0, z0)], (176, 177, 176), .007)
    for a in (a0 + .12, a1 - .12): V.rect(a - .035, a + .035, z1 - .012, z1 + .012, (150, 151, 152))
    V.dot((a0 + a1) / 2, z0 + .05, .014, (90, 92, 94), 128)
side(View(0, 0, SIDE, XF, True), True); side(View(0, 1120, SIDE, XF - L, False), False)

# ---- 車頭：(y, z)，y 向左為正；面對車頭時車身左側在畫面右邊 ----
F = View(0, 2260, FACE, -1.3, False); F.rect(-1.3, 1.3, .3, ZT, WHITE); F.rect(-1.3, 1.3, 2.98, ZT, RED)
F.rect(-1.17, 1.17, 1.30, 2.97, DARK, 128, .14); F.rect(-1.10, 1.10, 1.40, 2.52, GLASS, 20, .10); F.line([(0, 1.38), (0, 2.5)], (12, 14, 16), .012)
F.rect(-1.02, -.52, 1.46, 1.70, (150, 196, 182)); F.text(-.77, 1.58, '幹線', HEI, .15, (24, 74, 58))      # 擋風玻璃內的幹線牌
F.rect(-.24, -.10, 2.32, 2.48, (225, 228, 230)); F.text(-.17, 2.40, '♿', FD + 'seguisym.ttf', .13, (30, 60, 140)); F.dot(.80, 1.56, .055, (70, 150, 190))
F.poly(bez([(-1.3, 1.02), (-.95, 1.03), (-.55, 1.10), (0, 1.13), (.55, 1.10), (.95, 1.03), (1.3, 1.02)]) + [(1.3, .86)] + bez([(1.0, .93), (.62, .86), (.48, .69), (0, .67), (-.48, .69), (-.62, .86), (-1.0, .93)]) + [(-1.3, .86)], YEL)
F.text(0, .985, '高雄客運', KAI, .165, (176, 52, 36)); eagle(F, 0, .84, .40, (186, 74, 40)); F.line([(-1.3, .655), (1.3, .655)], (120, 122, 122), .012)
F.rect(-.42, .42, .36, .56, (212, 213, 211)); F.rect(-1.3, 1.3, .3, .335, DARK, 128)
# ---- 車尾 ----
B = View(1600, 2260, FACE, 1.3, True); B.rect(1.3, -1.3, .3, ZT, WHITE); B.rect(1.3, -1.3, .3, .52, RED)
B.glass(1.0, -1.0, 1.95, 2.62, .10); B.rect(1.0, -1.0, 2.66, 2.98, DARK, 128, .04)
B.poly(bez([(1.3, 1.62), (.6, 1.66), (-.4, 1.58), (-1.3, 1.62)]) + bez([(-1.3, 1.42), (-.4, 1.36), (.6, 1.46), (1.3, 1.44)]), RED); B.text(0, 1.79, '高雄客運', KAI, .20, RED)
B.rect(.92, -.92, .72, 1.30, (222, 222, 219)); B.line([(.92, .72), (.92, 1.30), (-.92, 1.30), (-.92, .72), (.92, .72)], (150, 151, 150), .010)
for i in range(9): B.rect(.72, -.30, .80 + i * .05, .825 + i * .05, (64, 66, 68), 128)
B.text(-.62, 1.0, 'Kbus', SERIF, .24, RED); B.rect(1.3, -1.3, .3, .34, DARK, 128)

# ---- 鈑金法線：接縫、鉚釘、窗框凹陷、百葉 ----
import numpy as np
from PIL import ImageFilter
M_ = N // 2; hm = Image.new('L', (M_, M_), 128); G = ImageDraw.Draw(hm); lum = np.asarray(kind.resize((M_, M_), Image.BOX), float)
class HV(View):
    def p(s, a, z): return ((s.x0 + (a - s.a0) * s.f * s.k) / 2, (s.y0 + (ZT - z) * s.k) / 2)
    def seam(s, pts, w=.010, v=60): G.line([s.p(*p) for p in pts], fill=v, width=max(2, round(w * s.k / 2)))
    def rivets(s, a0, a1, z, st=.11, vert=False):
        for i in range(int(abs(a1 - a0) / st) + 1): t = min(a0, a1) + i * st; x, y = s.p(z, t) if vert else s.p(t, z); G.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=200)
for V in (HV(0, 0, SIDE, XF, True), HV(0, 1120, SIDE, XF - L, False)):
    e = lambda u: ref(u, 0)[0]; z = lambda v: ref(0, v)[1]
    for u in (28, 195, 395, 660, 905, 1040, 1232, 1424, 1556): V.seam([(e(u), z(240)), (e(u), z(462))])
    for v in (33, 250, 362, 447): V.seam([(XF, z(v)), (XF - L, z(v))], .008); V.rivets(XF - .1, XF - L + .1, z(v) - .035)
    for u in (395, 660, 905, 1040, 1232, 1424): V.rivets(z(462), z(252), e(u) + .035, vert=True)
    for u0, u1 in ((400, 520), (530, 655), (690, 800), (815, 905)): V.seam([(e(u0), z(440)), (e(u0), z(385)), (e(u1), z(385)), (e(u1), z(440)), (e(u0), z(440))], .012, 40)
for V, w in ((HV(0, 2260, FACE, -1.3, False), 1.2), (HV(1600, 2260, FACE, 1.3, True), 1.2)): V.seam([(-w, .60), (w, .60)], .008); V.seam([(-w, 1.24), (w, 1.24)], .008)
V.seam([(-.94, .70), (.94, .70), (.94, 1.32), (-.94, 1.32), (-.94, .70)], .010, 40)
h = np.asarray(hm.filter(ImageFilter.GaussianBlur(.7)), float) / 128 + np.asarray(Image.fromarray(lum.astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)), float) / 255 * 1.5       # 玻璃與塑膠件比烤漆面低
nn = np.dstack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)), np.roll(h, -1, 0) - np.roll(h, 1, 0), np.full((M_, M_), 1.1)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray((nn * 127.5 + 127.5).astype('uint8')).save(OUT + '/bus_n.jpg', quality=93)

im = rgb.resize((N, N), Image.LANCZOS); im.putalpha(kind.resize((N, N), Image.LANCZOS)); im.save(OUT + '/bus.png')

# ---- LED：上列車頭、下列左半車尾、右半車側 ----
W, H = 1024, 256; led = Image.new('RGB', (W, H), (3, 3, 4)); d = ImageDraw.Draw(led); O, R_ = (255, 112, 26), (255, 36, 40)
def row(parts, x, y, h):
    fs = [(t, ImageFont.truetype(HEI, round(h * k)), c) for t, c, k in parts]; w = sum(f.getlength(t) for t, f, _ in fs); x -= w / 2
    for t, f, c in fs: d.text((x, y), t, font=f, fill=c, anchor='lm'); x += f.getlength(t)
row([('搭公車', O, 1), ('橘', R_, .72), ('12', R_, 1.18), ('請招手', O, 1)], 512, 62, 118); row([('橘', R_, .8), ('12', R_, 1.15)], 256, 190, 104); row([('橘12 ', R_, 1), ('高雄客運', O, .9)], 768, 190, 82)
dots = Image.new('L', (W, H), 0); q = dots.load()
for y in range(H):
    for x in range(W): q[x, y] = 255 if x % 4 < 3 and y % 4 < 3 else 70                                # 點矩陣
Image.composite(led, Image.new('RGB', (W, H), (2, 2, 3)), dots).save(OUT + '/bus_led.jpg', quality=93); print('bus.png, bus_led.jpg')

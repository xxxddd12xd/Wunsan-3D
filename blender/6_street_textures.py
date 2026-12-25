"""街道看板、宣傳文字與標誌 -> textures/sign_a.jpg、sign_b.jpg、signs.json。用法: python 6_street_textures.py
依街景照片重繪。照片看不清楚的小字以相近內容代替；榜單的姓名一律遮罩，不放真實個資。
signs.json：名稱 -> [圖集, u0, v0, u1, v1]，由 lib_street.py 的 sign() 使用"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); FD = 'C:/Windows/Fonts/'
HEI, KAI, LIGHT, ARIAL = FD + 'msjhbd.ttc', FD + 'kaiu.ttf', FD + 'msjh.ttc', FD + 'arialbd.ttf'
N, SS = 2048, 2; random.seed(12); UV = {}
NAVY, TEAL, ORANGE, VERM, YEL, BLUE = (74, 62, 140), (36, 140, 132), (240, 140, 60), (222, 74, 48), (250, 200, 70), (70, 130, 190)


class Cell:
    """一塊看板，座標 0..w, 0..h (最終像素)，內部以 SS 倍繪製"""
    def __init__(s, w, h, bg): s.w, s.h = w, h; s.im = Image.new('RGB', (w * SS, h * SS), bg); s.d = ImageDraw.Draw(s.im)
    def q(s, p): return [tuple(v * SS for v in a) for a in p]
    def rect(s, x0, y0, x1, y1, c=None, r=0, line=None, lw=1): s.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=c, outline=line, width=int(lw * SS))
    def poly(s, p, c): s.d.polygon(s.q(p), fill=c)
    def line(s, p, c, w=1): s.d.line(s.q(p), fill=c, width=max(1, int(w * SS)), joint='curve')
    def dot(s, x, y, r, c=None, line=None, lw=1): s.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=c, outline=line, width=int(lw * SS))
    def text(s, x, y, t, size, c, font=HEI, a='mm', edge=None, ew=0, fit=None):
        f = ImageFont.truetype(font, int(size * SS))
        if fit and f.getlength(t) > fit * SS: f = ImageFont.truetype(font, int(size * SS * fit * SS / f.getlength(t)))
        s.d.text((x * SS, y * SS), t, font=f, fill=c, anchor=a, stroke_width=int(ew * SS), stroke_fill=edge)
    def slant(s, x, y, t, size, c, k=.18, edge=(255, 255, 255), ew=4):
        """斜體美術字，左緣對齊 x"""
        f = ImageFont.truetype(HEI, int(size * SS)); W = int(f.getlength(t) + size * SS); H = int(size * SS * 1.5); a = Image.new('L', (W, H)); b = Image.new('L', (W, H))
        o = (int(size * SS * .35), H // 2)
        ImageDraw.Draw(a).text(o, t, font=f, fill=255, anchor='lm'); ImageDraw.Draw(b).text(o, t, font=f, fill=255, anchor='lm', stroke_width=int(ew * SS))
        for m, col in ((b, edge), (a, c)): m = m.transform((W, H), Image.AFFINE, (1, k, -k * H / 2, 0, 1, 0), Image.BICUBIC); s.im.paste(col, (int(x * SS - o[0]), int(y * SS - H / 2)), m)
    def photo(s, f, x, y, w): i = Image.open(os.path.join(OUT, '..', 'build', f)).convert('RGBA'); i = i.crop(i.getbbox()); i = i.resize((int(w * SS), int(w * SS * i.height / i.width)), Image.LANCZOS); s.im.paste(i, (int(x * SS), int(y * SS)), i)
    def person(s, x, y, k, top, skin=(238, 200, 172), hair=(48, 38, 36)):
        """插畫風人物，(x, y) 是腳底，k 是身高"""
        s.rect(x - k * .10, y - k * .42, x + k * .10, y, (52, 58, 84), k * .03); s.rect(x - k * .15, y - k * .74, x + k * .15, y - k * .36, top, k * .06); s.dot(x, y - k * .86, k * .115, skin); s.d.pieslice([(x - k * .13) * SS, (y - k) * SS, (x + k * .13) * SS, (y - k * .74) * SS], 180, 360, fill=hair)
    def shards(s, zone, n, seed):
        """榜單兩端的幾何碎片"""
        r = random.Random(seed); x0, y0, x1, y1 = zone
        for _ in range(n):
            x, y, k = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(18, 62); c = r.choice([NAVY, YEL, (250, 176, 60), (120, 104, 190), (244, 220, 150)]); s.poly([(x, y), (x + k, y - k * .7), (x + k, y + k * .3), (x, y + k)] if r.random() < .6 else [(x, y), (x + k * 1.2, y + k * .2), (x + k * .2, y + k)], c)


class Atlas:
    def __init__(s, name, sort=False): s.name = name; s.wait = [] if sort else None; s.im = Image.new('RGB', (N, N), (120, 120, 120)); s.x = s.y = s.h = 0
    def add(s, key, c):
        if s.wait is not None: s.wait.append((key, c)); return
        if s.x + c.w > N: s.x = 0; s.y += s.h + 6; s.h = 0
        assert s.y + c.h <= N, (s.name, key, s.y + c.h); s.im.paste(c.im.resize((c.w, c.h), Image.LANCZOS), (s.x, s.y)); e = .75
        UV[key] = [s.name, (s.x + e) / N, 1 - (s.y + c.h - e) / N, (s.x + c.w - e) / N, 1 - (s.y + e) / N]; s.x += c.w + 6; s.h = max(s.h, c.h)
    def save(s):
        if s.wait: w, s.wait = s.wait, None; [s.add(*i) for i in sorted(w, key=lambda i: -i[1].h)]          # 依高度排版較省空間
        s.im.save(f'{OUT}/{s.name}.jpg', quality=93); print(s.name, '使用高度', s.y + s.h)


# ============ sign_a：榜單、國際教育布條、通學步道、接送區 ============
A = Atlas('sign_a')
UNI = [u for u, k in (('國立臺灣大學', 2), ('國立成功大學', 4), ('國立中山大學', 5), ('國立中正大學', 3), ('國立高雄師範大學', 4), ('國立高雄大學', 5), ('國立中興大學', 3), ('國立高雄科技大學', 4), ('國立嘉義大學', 3), ('國立屏東大學', 4), ('高雄醫學大學', 3), ('長庚大學', 2), ('中山醫學大學', 1), ('東海大學', 2), ('逢甲大學', 2)) for _ in range(k)]
DEP = ['電機工程學系', '資訊工程學系', '機械工程學系', '企業管理學系', '外國語文學系', '化學系', '應用數學系', '護理學系', '會計學系', '教育學系', '財務金融學系', '土木工程學系', '生物科技學系', '法律學系', '物理治療學系', '中國文學系', '特殊教育學系']
SUR = '陳林黃張李王吳劉蔡楊許鄭謝郭洪曾邱廖賴周徐蘇葉莊'
# 榜單 11.5 x 2.15 m，拆成左右兩半
hw, hh = N, int(N * 2.15 / 5.75)
full = Cell(hw * 2, hh, (240, 239, 235)); k = hw / 5.75; TOP = int(.12 * k)
x0, x1 = 1.22 * k, 10.25 * k; col = (x1 - x0) / 6
full.shards((-20, 0, 1.15 * k, hh), 16, 3); full.shards((10.35 * k, 0, 11.5 * k, hh), 16, 5)
full.slant(.07 * k, .33 * k, '文山高中', .23 * k, TEAL); full.slant(.10 * k, .72 * k, '繁星推薦', .21 * k, VERM); full.slant(.20 * k, 1.03 * k, '申請入學', .20 * k, VERM); full.slant(.08 * k, 1.40 * k, '112年', .30 * k, TEAL); full.slant(.16 * k, 1.78 * k, '大學金榜', .24 * k, VERM)
full.slant(10.30 * k, .52 * k, '雙語實驗班', .205 * k, TEAL); full.slant(10.50 * k, .84 * k, '國際雙軌', .19 * k, VERM); full.slant(10.42 * k, 1.12 * k, '適性多元', .19 * k, VERM); full.slant(10.34 * k, 1.42 * k, '社區高中', .20 * k, TEAL); full.slant(10.38 * k, 1.74 * k, '學習亮點', .22 * k, VERM)
HC = [(70, 66, 150), (240, 150, 60), (74, 60, 140), (96, 150, 200), (240, 150, 60), (74, 60, 140)]
for i in range(6):
    a, b = x0 + i * col, x0 + (i + 1) * col - 6; full.rect(a, 0, b, TOP, HC[i]); full.rect(a, hh - .05 * k, b, hh, HC[(i + 1) % 6])
    for t, u in (('學校', .16), ('科系', .52), ('姓名', .86)): full.text(a + (b - a) * u, TOP / 2, t, .075 * k, (252, 246, 220))
    rows = 27; rh = (hh - TOP - .13 * k) / rows
    for r in range(rows):
        y = TOP + .04 * k + (r + .5) * rh; c = (54, 56, 70)
        full.text(a + 10, y, random.choice(UNI), rh * .80, c, a='lm'); full.text(a + (b - a) * .40, y, random.choice(DEP), rh * .80, c, a='lm'); full.text(b - 12, y, random.choice(SUR) + '○○', rh * .80, c, a='rm')
    if i: full.line([(a - 3, TOP), (a - 3, hh - .05 * k)], (206, 206, 204), 2)
full.rect(0, 0, hw * 2 - 1, hh - 1, None, 0, (214, 212, 206), 4)
for key, a in (('honor_l', 0), ('honor_r', hw)): c = Cell(hw, hh, 0); c.im = full.im.crop((a * SS, 0, (a + hw) * SS, hh * SS)); A.add(key, c)

c = Cell(2048, 200, (238, 236, 230))                                             # 國際教育，24 x 2.3 m（遠處）
c.dot(60, 48, 26, None, (90, 104, 150), 5); c.text(60, 48, '文', 30, (90, 104, 150)); c.text(190, 38, '文山高中', 46, (70, 82, 130)); c.text(190, 88, '國際教育', 46, (70, 82, 130)); c.text(190, 132, '— 雙語教育 ‧ 接軌國際 —', 21, (120, 90, 110)); c.text(190, 164, '從文山出發，看見世界', 18, (110, 112, 130))
for i in range(9):
    x = 420 + i * 178; c.rect(x, 18, x + 160, 150, random.choice([(150, 180, 200), (196, 176, 150), (170, 190, 160), (206, 196, 186)]), 4)
    for j in range(5): c.person(x + 20 + j * 30, 148, random.uniform(74, 96), random.choice([(200, 90, 60), (80, 110, 160), (230, 226, 220), (226, 180, 80), (90, 140, 120)]))
    c.text(x + 80, 172, random.choice(['姊妹校交流', '國際志工', '海外參訪', '外師協同', '視訊課程', '文化體驗']), 20, (90, 94, 120))
A.add('intl', c)

c = Cell(720, 300, (247, 248, 243)); G1, G2 = (150, 196, 60), (44, 122, 60)     # 無菸通學步道
c.poly([(0, 0), (500, 0), (500, 34), (250, 8), (0, 62)], G1); c.poly([(500, 262), (720, 226), (720, 262)], G1); c.rect(0, 268, 720, 300, G2)
for i in range(28): c.text(18 + i * 26, 284, random.choice('無菸校園健康步道'), 13, (170, 214, 160))
c.text(178, 78, '無', 66, (58, 48, 46)); c.text(326, 78, '菸', 66, (58, 48, 46)); c.dot(252, 78, 30, (250, 250, 248), (206, 40, 50), 7); c.rect(236, 73, 268, 82, (60, 60, 60)); c.line([(231, 57), (273, 99)], (206, 40, 50), 7); c.text(252, 124, 'No Smoking', 21, (150, 130, 128), ARIAL)
c.text(252, 172, '通學步道', 56, (58, 48, 46))
for s in (-1, 1): x = 252 + s * 128; c.poly([(x, 166), (x + s * 58, 166), (x + s * 58, 154), (x + s * 96, 173), (x + s * 58, 192), (x + s * 58, 180), (x, 180)], (96, 170, 60))
c.text(252, 220, '本校周邊人行道全面禁止吸菸，請共同維護學生健康', 15, (90, 88, 90), fit=440); c.text(252, 244, '違者依菸害防制法處新臺幣 2,000 元以上 10,000 元以下罰鍰', 15, (196, 60, 60), fit=440)
c.line([(500, 6), (500, 262)], (190, 196, 180), 2); c.text(618, 24, '高雄市立文山高級中學', 15, (90, 90, 96), fit=190); c.rect(530, 52, 566, 122, (170, 130, 96), 16, (120, 92, 70), 3); c.line([(584, 50), (584, 232)], (60, 70, 90), 5)
for y, w, col_ in ((60, 88, (90, 160, 200)), (92, 70, (240, 170, 80)), (142, 92, (240, 150, 70)), (176, 60, (240, 170, 80))): c.rect(602, y, 602 + w, y + 20, col_, 3)
for y in (140, 184): c.rect(520, y, 566, y + 24, (170, 130, 110), 3)
c.rect(0, 0, 719, 299, None, 0, (196, 198, 192), 5); A.add('smokefree', c)

c = Cell(480, 270, (188, 172, 128)); c.rect(0, 0, 479, 269, None, 10, (36, 66, 176), 18); c.text(240, 96, '家長接送區', 74, (44, 70, 176), fit=400); c.text(240, 192, '1‧4年級', 74, (44, 70, 176)); A.add('pickup', c)
c = Cell(300, 300, (240, 240, 236)); c.text(150, 34, '公告', 30, (70, 70, 74)); [c.rect(24 + i % 2 * 130, 62 + i // 2 * 112, 142 + i % 2 * 130, 164 + i // 2 * 112, (250, 249, 244), 0, (190, 190, 186), 1.5) for i in range(4)]
for i in range(4):
    for r in range(8): c.rect(34 + i % 2 * 130, 74 + i // 2 * 112 + r * 10, 34 + i % 2 * 130 + random.randint(40, 96), 78 + i // 2 * 112 + r * 10, (150, 150, 156))
A.add('notice', c); A.save()

# ============ sign_b：站牌、計程車、路牌與小標誌 ============
B = Atlas('sign_b', True)
def taxi_icon(c, x, y, k, fg, bg):
    c.poly([(x - k * .62, y), (x - k * .40, y - k * .55), (x + k * .40, y - k * .55), (x + k * .62, y)], fg); c.poly([(x - k * .44, y - k * .06), (x - k * .30, y - k * .43), (x + k * .30, y - k * .43), (x + k * .44, y - k * .06)], bg)
    c.rect(x - k * .74, y - k * .02, x + k * .74, y + k * .42, fg, k * .1); c.rect(x - k * .15, y - k * .72, x + k * .15, y - k * .55, fg); [c.dot(x + s * k * .5, y + k * .19, k * .11, bg) for s in (-1, 1)]; [c.rect(x + s * k * .5 - k * .13, y + k * .36, x + s * k * .5 + k * .13, y + k * .62, fg, k * .04) for s in (-1, 1)]

c = Cell(1200, 540, (150, 186, 204))                                              # 招呼站燈箱
for y in range(0, 540, 6): t = y / 540; c.rect(0, y, 1200, y + 6, (int(118 + 70 * t), int(160 + 44 * t), int(190 + 24 * t)))
c.poly([(0, 330), (478, 300), (478, 540), (0, 540)], (112, 116, 116))
c.photo('poster_cars.png', 6, 196, 476)                                          # 7_render_poster.py 用本專案車輛模型渲染的照片
for x, k_, t in ((150, 132, (226, 230, 230)), (196, 122, (110, 150, 184))): c.person(x, 520, k_, t)
c.dot(520, 44, 20, None, (240, 244, 240), 5); c.text(560, 44, '計程車服務智能', 50, (60, 150, 70), a='lm', edge=(236, 244, 232), ew=3); c.text(936, 44, '全新概念', 50, (214, 40, 80), a='lm', edge=(248, 232, 236), ew=3)
c.text(590, 108, '有品質的服務', 25, (40, 120, 70)); c.text(590, 138, '守護您的每一程', 23, (210, 60, 50)); c.rect(505, 165, 685, 250, (206, 120, 60), 3); c.rect(518, 180, 640, 226, (240, 236, 220), 6); c.rect(505, 262, 685, 350, (120, 170, 90), 3); c.rect(520, 286, 670, 330, (236, 196, 60), 6); c.dot(668, 268, 15, (210, 40, 50))
for i in range(4): c.dot(522 + i * 48, 380, 18, (60, 110, 180)); c.text(522 + i * 48, 380, '計程車隊'[i], 19, (255, 255, 255))
c.text(950, 108, '計程車招呼站乘車須知', 25, (210, 50, 60)); c.text(950, 138, '依序排班 ‧ 請勿拒載 ‧ 按表收費', 21, (50, 80, 140))
for i in range(6):                                                                # 路線示意圖
    x, y = 770 + i % 3 * 170, 240 + i // 3 * 170; col_ = random.choice([(90, 110, 130), (200, 80, 70), (90, 140, 90)])
    for _ in range(7): p = (x + random.uniform(-58, 58), y + random.uniform(-52, 44)); q = (x + random.uniform(-58, 58), p[1] + random.uniform(-14, 14)); c.line([p, q, (q[0], q[1] + random.uniform(-40, 40))], col_, 2)
    c.text(x, y + 66, random.choice(['市區路線', '醫院周邊', '捷運轉乘', '機場路線']), 17, (60, 70, 90))
B.add('taxi_ad', c)
c = Cell(520, 760, (232, 236, 236)); c.rect(0, 0, 520, 132, (0, 122, 98)); c.text(260, 50, '文山高中', 66, (255, 255, 255)); c.text(260, 104, 'Wunshan Senior High School', 26, (222, 244, 236), ARIAL)      # 公車亭站牌
c.rect(26, 156, 494, 258, (238, 120, 30), 12); c.text(130, 207, '橘12', 62, (255, 255, 255)); c.text(350, 207, 'Orange 12', 40, (255, 240, 218), ARIAL)
c.text(40, 300, '沿線停靠', 30, (60, 66, 70), a='lm'); c.line([(66, 350), (66, 540)], (238, 120, 30), 9)          # 只列場景中確有的地點；班次未經查證，不寫
for i, t in enumerate(['大埤路', '長庚醫院', '文山高中（本站）']): y = 360 + i * 85; c.dot(66, y, 13, (255, 255, 255) if i != 2 else (214, 40, 40), (238, 120, 30), 5); c.text(100, y, t, 36, (214, 40, 40) if i == 2 else (60, 66, 70), a='lm')
c.rect(26, 596, 494, 598, (170, 176, 176)); c.text(260, 650, '乘車請招手', 44, (60, 66, 70)); c.text(260, 710, '班次請查詢即時動態', 32, (110, 116, 120)); B.add('bus_panel', c)
c = Cell(150, 420, (226, 226, 216))                                               # 手寫告示（直式，由右至左）
for i, t in enumerate('計程車停候處'): c.text(108, 42 + i * 66, t, 52, (190, 150, 40), KAI)
for i, t in enumerate('請勿停車'): c.text(44, 100 + i * 72, t, 52, (190, 150, 40), KAI)
B.add('taxi_note', c)
c = Cell(420, 150, (240, 232, 178)); c.rect(0, 0, 419, 149, None, 6, (70, 66, 50), 6); c.text(210, 78, 'TAXI', 124, (28, 28, 28), ARIAL, fit=330); B.add('taxi_top', c)
c = Cell(190, 190, (240, 232, 178)); c.rect(6, 6, 183, 183, None, 18, (70, 66, 50), 6); taxi_icon(c, 95, 102, 88, (28, 28, 28), (240, 232, 178)); B.add('taxi_icon', c)
c = Cell(150, 210, (28, 30, 26)); c.rect(6, 6, 143, 146, (214, 184, 66), 6); taxi_icon(c, 75, 86, 72, (30, 32, 26), (214, 184, 66)); c.text(75, 180, 'TAXI', 44, (226, 196, 70), ARIAL); B.add('taxi_side', c)
c = Cell(110, 520, (96, 130, 44))                                                 # 立柱面板：由上而下轉亮的草綠，帶直向草葉
for y in range(0, 520, 4): t = y / 520; c.rect(0, y, 110, y + 4, (int(66 + 64 * t), int(100 + 58 * t), int(34 + 28 * t)))
for i in range(46): x, y, h = random.uniform(0, 110), random.uniform(200, 540), random.uniform(80, 260); g = random.uniform(-.10, .16); c.line([(x, y), (x + random.uniform(-10, 10), y - h * .6), (x + random.uniform(-22, 22), y - h)], (int(112 + 180 * g), int(146 + 170 * g), int(54 + 90 * g)), random.choice((1, 2, 3)))
B.add('taxi_leaf', c)
c = Cell(420, 190, (0, 122, 82)); c.rect(5, 5, 414, 184, None, 10, (244, 248, 244), 5); c.text(210, 66, '公 園 路', 76, (248, 250, 248)); c.text(210, 142, 'Gongyuan Rd.', 48, (248, 250, 248), ARIAL); B.add('road_gongyuan', c)
c = Cell(230, 310, (200, 34, 44)); c.rect(6, 6, 223, 303, None, 6, (250, 240, 238), 5)
for i, t in enumerate(('人行道上', '停放車輛', '違者拖吊')):
    for j, h in enumerate(t): c.text(186 - i * 70, 48 + j * 71, h, 58, (252, 246, 244))
B.add('no_scooter', c)
c = Cell(200, 200, (232, 232, 230)); c.dot(100, 100, 94, (30, 76, 170), (206, 32, 44), 19); c.line([(38, 38), (162, 162)], (206, 32, 44), 17); B.add('no_parking', c)
c = Cell(200, 100, (244, 244, 242)); c.text(100, 30, '07-19 時', 34, (200, 34, 44)); c.text(100, 70, '拖吊區', 36, (200, 34, 44)); B.add('no_parking_t', c)
c = Cell(300, 225, (33, 112, 54)); c.text(150, 62, '中 華 郵 政', 44, (232, 238, 226)); c.text(150, 104, 'CHUNGHWA POST', 20, (222, 232, 216), ARIAL); c.rect(96, 134, 214, 206, (226, 228, 214)); c.text(155, 152, '收件時間', 20, (40, 70, 50)); [c.rect(106, 170 + k * 10, 204, 173 + k * 10, (130, 146, 134)) for k in range(3)]; B.add('postbox', c)
c = Cell(110, 380, (224, 164, 40))
for i, t in enumerate('高壓危險'): c.text(76, 44 + i * 60, t, 46, (176, 44, 34))
for i, t in enumerate('請勿靠近'): c.text(30, 60 + i * 56, t, 36, (176, 44, 34))
c.rect(4, 290, 105, 375, (196, 60, 40)); c.poly([(54, 298), (30, 338), (50, 338), (42, 368), (80, 326), (58, 326), (72, 298)], (240, 214, 90))
B.add('hv', c)
# 長庚停車場入口的門架燈箱（見「長庚停車場」）
c = Cell(440, 80, (52, 46, 44)); c.text(222, 32, '出口 禁止進入', 40, (240, 240, 236)); c.text(130, 66, 'EXIT', 14, (214, 214, 208), ARIAL); c.text(270, 66, 'NO ENTRY', 14, (214, 214, 208), ARIAL)
for x in (36, 404): c.dot(x, 40, 22, (206, 40, 34)); c.rect(x - 15, 35, x + 15, 45, (244, 244, 240))
B.add('gar_exit', c)
c = Cell(440, 80, (122, 150, 62)); c.text(220, 32, '停車場入口', 42, (246, 248, 240)); c.text(220, 66, 'PARKING ENTRANCE', 14, (240, 244, 230), ARIAL)
for x in (40, 400): c.rect(x - 24, 14, x + 24, 66, (38, 62, 140), 4); c.poly([(x, 20), (x - 15, 38), (x - 5, 38), (x - 5, 60), (x + 5, 60), (x + 5, 38), (x + 15, 38)], (246, 246, 246))
B.add('gar_in', c)
c = Cell(460, 76, (66, 56, 46)); c.text(62, 40, 'P', 56, (240, 240, 236), ARIAL); c.text(270, 32, '機車停車場', 42, (240, 240, 236)); c.text(270, 65, 'PARKING LOT', 14, (214, 214, 208), ARIAL); B.add('gar_moto', c)
c = Cell(200, 54, (244, 244, 240)); c.text(66, 28, '限高', 44, (30, 30, 34)); c.dot(160, 27, 22, (244, 244, 240), (206, 40, 34), 6); [c.rect(152 + i * 6, 21 + i % 2 * 2, 155 + i * 6, 34, (96, 96, 98)) for i in range(3)]; B.add('gar_limit', c)      # 照片上的限高數字看不清，只畫筆畫
c = Cell(160, 480, (246, 244, 240)); c.dot(80, 110, 52, None, (214, 60, 80), 12); c.dot(80, 110, 18, (240, 170, 60))
for i, t in enumerate('文山高中'): c.text(80, 214 + i * 62, t, 50, (200, 60, 80))
B.add('flag_logo', c)
c = Cell(120, 150, (246, 246, 244)); c.dot(60, 54, 38, None, (206, 34, 44), 9); c.line([(34, 28), (86, 80)], (206, 34, 44), 8); c.text(60, 122, '禁止吸菸', 26, (200, 34, 44)); B.add('nosmoke_s', c)
# 公園路往東：家長接送區指示、後門公告、學校路段、停車收費箱、斑駁白漆
c = Cell(560, 320, (232, 242, 238)); c.rect(7, 7, 552, 312, (40, 166, 160), 10); c.text(280, 108, '家長接送區', 98, (240, 250, 248), fit=500); c.poly([(62, 206), (420, 206), (420, 178), (506, 226), (420, 274), (420, 246), (62, 246)], (240, 250, 248)); B.add('pickup_e', c)
rn = random.Random(31); c = Cell(560, 400, (226, 232, 238)); c.rect(9, 9, 550, 390, (18, 78, 164), 3)                    # 直書小字在照片中無法辨讀，只畫字塊的疏密
for col_ in range(24):
    x, m = 530 - col_ * 22, (18, 12, 17, 17, 16, 9, 15, 15, 14, 8, 17, 6, 16, 17, 11, 17, 5, 17, 16, 17, 15, 17, 13, 10)[col_]
    for r in range(m):
        y = 34 + r * 20.6 + (22 if col_ % 5 == 1 else 0)
        if y < 378 and rn.random() > .05: [c.line([(x + rn.uniform(-6, 0), y + u), (x + rn.uniform(1, 6), y + u + rn.uniform(-1, 1))], (222, 232, 244), 1.7) for u in (-5, -1, 4)]; c.line([(x + rn.uniform(-3, 3), y - 7), (x + rn.uniform(-3, 3), y + 6)], (222, 232, 244), 1.7)
B.add('gate_notice', c)
c = Cell(240, 406, (240, 196, 24)); c.rect(4, 4, 235, 401, None, 8, (40, 38, 30), 4); c.rect(52, 26, 188, 182, (24, 88, 176), 8); c.dot(120, 58, 15, (244, 246, 248)); c.poly([(100, 80), (140, 80), (146, 128), (94, 128)], (244, 246, 248)); [c.line([(x, 126), (x + d, 168)], (244, 246, 248), 13) for x, d in ((108, -8), (132, 8))]
c.poly([(120, 206), (208, 356), (32, 356)], (206, 34, 40)); c.poly([(120, 240), (182, 344), (58, 344)], (246, 246, 240)); [c.dot(x, 278, 9, (26, 26, 26)) for x in (108, 136)]; [c.line([(x, 290), (x + d, 332)], (26, 26, 26), 10) for x, d in ((108, -10), (110, 8), (136, -6), (138, 12))]; B.add('school_zone', c)
c = Cell(180, 328, (232, 234, 232)); c.rect(10, 10, 169, 84, (28, 96, 176), 6); c.text(90, 47, 'P', 66, (246, 248, 250), ARIAL); c.rect(24, 104, 156, 158, (74, 92, 88), 4); [c.rect(24, 180 + i * 26, 156 - (i % 3) * 18, 188 + i * 26, (150, 156, 158)) for i in range(5)]; B.add('pay', c)
def peel(w, h, seed, scrawl):                                                   # 灰泥牆上殘留的白漆塊；紅字已不可辨，只留筆觸
    r = random.Random(seed); c = Cell(w, h, (112, 110, 100)); d = c.d
    for _ in range(900): x, y, k = r.uniform(0, w), r.uniform(0, h), r.uniform(2, 26); g = r.randint(-16, 14); c.rect(x, y, x + k * .35, y + k * r.uniform(1, 3.2), (108 + g, 106 + g, 96 + g))
    for x0, x1, y0, y1 in scrawl:
        P = [(x0 + (x1 - x0) * i / 26 + 0, y0 + r.uniform(-1, 1) * 10) for i in range(27)] + [(x1 + r.uniform(-12, 8), y0 + (y1 - y0) * i / 18) for i in range(19)] + [(x1 - (x1 - x0) * i / 26, y1 + r.uniform(-1, 1) * 20) for i in range(27)] + [(x0 + r.uniform(-10, 12), y1 - (y1 - y0) * i / 18) for i in range(19)]
        c.poly(P, (206, 210, 212))
        for _ in range(90): x, y, k = r.uniform(x0, x1), y0 + (y1 - y0) * r.random() ** .6, r.uniform(1.5, 11); c.poly([(x + k * math.cos(t) * r.uniform(.4, 1.2), y + k * math.sin(t) * r.uniform(.4, 1.6)) for t in (0, .9, 1.8, 2.7, 3.6, 4.5, 5.4)], (118, 116, 106) if r.random() < .6 else (176, 178, 174))
    return c, r
c, r = peel(860, 190, 5, [(20, 150, 12, 120), (250, 470, 18, 176), (560, 640, 8, 70)])
for row, (n_, k) in enumerate(((6, 26), (4, 24), (6, 18))):
    for i in range(n_): x, y = 276 + i * k * 1.12 + row * 12, 52 + row * 40; [c.line([(x + r.uniform(-.4, .4) * k, y + r.uniform(-.45, .45) * k), (x + r.uniform(-.4, .4) * k, y + r.uniform(-.45, .45) * k)], (196, 74, 78), 2.6) for _ in range(6)]
B.add('peel', c); c, r = peel(520, 188, 9, [(60, 210, 20, 150), (330, 400, 60, 180)]); B.add('peel2', c)
B.save()

# ============ 洗石子（圍牆、花台、護欄）：無縫貼圖與法線 ============
import numpy as np
n, rng = 1024, np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n]; g = 96; s = n / g                             # g x g 顆石子，抖動格點的 Voronoi
jx, jy = rng.random((2, g, g)) * .9 + .05; tone = rng.normal(0, 1, (g, g)); hue = rng.normal(0, 1, (g, g)); d1 = np.full((n, n), 9.); d2 = d1.copy(); who = np.zeros((n, n), int); cx, cy = (x // s).astype(int), (y // s).astype(int)
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        a, b = (cx + i) % g, (cy + j) % g; d = np.hypot(cx + i + jx[b, a] - x / s, cy + j + jy[b, a] - y / s); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, b * g + a, who); d1 = np.where(near, d, d1)
def cloud(c):
    f = np.fft.rfft2(rng.random((n, n))); u, v = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; r = np.fft.irfft2(f * np.exp(-2 * (np.pi * n / c) ** 2 * (u * u + v * v)), (n, n)); return (r - r.min()) / np.ptp(r)
stone = np.clip((d2 - d1) * 3.2, 0, 1); T, H = tone.ravel()[who], hue.ravel()[who]; dirt = np.clip(cloud(22) * 1.5 - .5, 0, 1) * .45
col = np.array([172, 160, 142.]) * (1 + .15 * T)[..., None] + H[..., None] * np.array([9, 1, -9]); col = np.array([122, 115, 104.]) * (1 - stone[..., None]) + col * stone[..., None]; col *= (1 - dirt * (.6 + .4 * cloud(90)))[..., None]
Image.fromarray(np.clip(col, 0, 255).astype('uint8')).save(f'{OUT}/aggregate.jpg', quality=90); h = np.sqrt(stone) * (1 + .15 * T) * 2.2
v = np.dstack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)), np.roll(h, -1, 0) - np.roll(h, 1, 0), np.full((n, n), 2.)]); v /= np.linalg.norm(v, axis=2, keepdims=True); Image.fromarray((v * 127.5 + 127.5).astype('uint8')).save(f'{OUT}/aggregate_n.jpg', quality=90)

def recolor(src, dst, col, k, floor, maps):
    """以原圖亮度調變新底色，法線與粗糙度沿用"""
    a = np.asarray(Image.open(f'{OUT}/{src}.jpg').convert('RGB'), float) / 255; l = a @ [.3, .59, .11]; m = np.clip(1 + (l / np.median(l) - 1) * k, floor, 1.45)[..., None]
    Image.fromarray((np.clip(np.array(col) / 255 * m, 0, 1) * 255).astype('uint8')).save(f'{OUT}/{dst}.jpg', quality=90)
    for s in maps: Image.open(f'{OUT}/{src}{s}.jpg').save(f'{OUT}/{dst}{s}.jpg', quality=92)
recolor('aggregate', 'wash_grey', (132, 132, 127), .55, .5, ('_n',))            # 長庚的灰色洗石子：擋土牆、裙樓、護欄柱（「排水溝-兒童大樓-舊照」）
recolor('tile_pink', 'tile_sand', (190, 174, 154), .45, .6, ('_n', '_arm'))      # 長庚停車場的米灰小磚（「長庚停車場」）

# ============ 小物與車輛的表面細節：R 顆粒、G 刮痕、B 縱向纖維；wear_n 為顆粒法線 ============
def band(lo, hi, ax=1, ay=1):
    f = np.fft.rfft2(rng.normal(size=(n, n))); u, v = np.fft.fftfreq(n)[:, None] * n * ay, np.fft.rfftfreq(n)[None] * n * ax; r = np.hypot(u, v); g_ = np.fft.irfft2(f * np.exp(-(r / hi) ** 2) * (1 - np.exp(-(r / lo) ** 2)), (n, n)); return g_ / g_.std()
grain = band(60, 150) * .7 + band(20, 60) * .5; im = Image.new('L', (n, n), 0); d_ = ImageDraw.Draw(im)
for i in range(620):                                                                                          # 刮痕：多數細短，少數長而深；跨邊界重畫以保持無縫
    a, L_ = rng.uniform(0, 6.283), rng.exponential(46) + 8; p0, q0 = rng.uniform(0, n, 2); b_ = rng.normal(0, .12); w = int(rng.uniform(50, 150) if i % 9 else 230)
    pts = [(p0 + L_ * t * np.cos(a + b_ * t), q0 + L_ * t * np.sin(a + b_ * t)) for t in np.linspace(0, 1, 5)]
    for ox in (-n, 0, n):
        for oy in (-n, 0, n): d_.line([(u + ox, v + oy) for u, v in pts], fill=w, width=1 if i % 9 else 2)
fib = band(30, 260, ax=1, ay=26); to8 = lambda a: np.clip(a * 38 + 128, 0, 255)
Image.fromarray(np.dstack([to8(grain), np.asarray(im, float), to8(fib)]).astype('uint8')).save(f'{OUT}/wear.jpg', quality=92)
h = grain * .55; v = np.dstack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)), np.roll(h, -1, 0) - np.roll(h, 1, 0), np.full((n, n), 2.)]); v /= np.linalg.norm(v, axis=2, keepdims=True); Image.fromarray((v * 127.5 + 127.5).astype('uint8')).save(f'{OUT}/wear_n.jpg', quality=92)
json.dump(UV, open(f'{OUT}/signs.json', 'w'), indent=0); print(len(UV), '塊看板')

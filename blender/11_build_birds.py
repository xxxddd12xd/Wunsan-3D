"""鳥與鳥巢建模 -> build/birds.glb；停棲點、覓食點、建築高度 -> web/public/models/birds.json
用法: blender -b --factory-startup -P 11_build_birds.py [-- --test 輸出資料夾]，需先跑過 2_build_scene.py（從 wunsan_gate.blend 取樣高度）
每隻鳥是單一網格，摺翅與展翅兩組羽毛都在裡面，由網頁端 materials.js 的 makeBird() 依頂點色切換與擺動：
R = 部位（0 身體、.25 摺翅、.5 展翅、.75 腳），G = 權重（身體：跟著頭轉的程度；展翅：離肩膀多遠），B = 環境遮蔽"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np; from lib_mesh import *; import lib_mesh; from lib_birds import *
load_font(); BODY, FOLD, SPREAD, LEG = 0, .25, .5, .75
for n in SPECIES: mat('bird_' + n, f'bird_{n}.png')
mat('nest', 'nest.png'); Q = lambda: S.Q; META = {}
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def swatch(k, a, b): i = SWATCH[k]; return ((i + .06 + .88 * a) * CELL / ATLAS, (1 - (.06 + .88 * b)) * CELL / ATLAS)
def fcell(k, x, y): return ((FEATHER[k] + .5 + x * .47) * CELL / ATLAS, 1 - (BODY_H + 4 + y * (FEATHER_H - 8)) / ATLAS)

def grid(M, m, P, UV, col, out=None, wrap=False):
    """P[i][j] 曲面。法線由相鄰點求得；out 為大致朝外的方向（函式或向量），用來決定正反面"""
    P = np.asarray(P, float); d0 = np.gradient(P, axis=0); d1 = np.gradient(np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1), axis=1)[:, 1:-1] if wrap else np.gradient(P, axis=1); n = np.cross(d0, d1); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12); o = out(P) if callable(out) else np.broadcast_to(out, P.shape); flip = (n * o).sum() < 0
    if flip: n = -n
    bad = np.abs(n).sum(2) < .5; n[bad] = (o / np.maximum(np.linalg.norm(o, axis=2, keepdims=True), 1e-9))[bad]
    for i in range(len(P) - 1):
        for j in range(P.shape[1] - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q; M.face(m, [P[a] for a in q], [UV[a[0]][a[1]] for a in q], True, [V(n[a]) for a in q], [col(*a) for a in q])

def feather(M, m, kind, at, L, W, nrm, part, weight=0, mir=1, ao=(.72, 1), seg=None, camber=.10):
    """一根羽毛。at(y, x) 給中軸 y (0 根~1 尖)、橫向偏移 x (公尺) 處的座標；mir=-1 時外瓣在另一側"""
    ny, nx = seg or ((6, 2), (2, 1), (1, 1))[Q()]; ys = np.linspace(0, 1, ny + 1); ys = ys + .10 * np.sin(np.pi * ys) if ny > 1 else ys; xs = np.linspace(-1, 1, nx + 1)
    wid = lambda y: W / 2 * (.62 + .38 * float(smooth(0, .35, y))) * (math.sqrt(max(0, 1 - max(0, (y - .80) / .20) ** 2.2)) * .86 + .14 if ny > 1 else 1); w = weight if callable(weight) else (lambda p: weight)
    P = [[np.asarray(at(y, x * wid(y)), float) - np.asarray(nrm) * camber * W * x * x for x in xs] for y in ys]
    grid(M, m, P, [[fcell(kind, x * mir * wid(y) / (W / 2), y) for x in xs] for y in ys], lambda i, j: (part, w(P[i][j]), mix(*ao, ys[i])), nrm)

def loft(M, m, C, R, seg, uv, col, side=None, squash=1):
    """沿中線 C、半徑 R 的管狀曲面（嘴、腳、跗蹠）；squash 為側向壓扁"""
    C = np.asarray(C, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); s0 = np.asarray(side if side is not None else (0, 1, 0), float); P = []
    for c, t, r in zip(C, T, R): s = s0 - t * s0.dot(t); s /= np.linalg.norm(s); n = np.cross(t, s); r = r if hasattr(r, '__len__') else (r, r); P.append([c + s * math.cos(a) * r[0] * squash + n * math.sin(a) * r[1] for a in np.linspace(0, 2 * pi, seg + 1)])
    grid(M, m, P, [[uv(i / (len(C) - 1), j / seg) for j in range(seg + 1)] for i in range(len(C))], col, lambda P: P - C[:, None], True)

def bird(name):
    sp = SPECIES[name]; S_ = Shape(sp); m = 'bird_' + name; k = sp['k']; f = sp['length'] / .19; ax = lambda x, y, l=0: S_.world(x, y, l)
    hw = lambda x, y: float(smooth(*sp['head'], x)) if name != 'sparrow' else float(smooth(sp['neck'][1] + 28, sp['neck'][1] - 45, y))                         # 麻雀的頸部是直立的，改以高度判斷
    def f_(M):
        q = Q()
        # ---- 身體 ----
        nu, nt = ((66, 40), (22, 14), (10, 8))[q]; us = np.linspace(0, 1, nu + 1); us = us + .035 * np.sin(2 * pi * us) * (q < 2); P, UV = [], []
        for u in us:
            row, ru = [], []
            for j in range(nt + 1):
                th = 2 * pi * j / nt; x, y = S_.side(u, th); row.append(ax(x, y, S_.width(u, th))); t = th / pi if th <= pi else 2 - th / pi; ru.append(((.5 + u * (ATLAS - 1)) / ATLAS, 1 - (.5 + t * (BODY_H - 1)) / ATLAS))
            P.append(row); UV.append(ru)
        cx = [ax(*S_.side(u, pi / 2)) for u in us]; HW = [hw(S_._at(S_.c[:, 0], u), S_._at(S_.c[:, 1], u)) for u in us]; grid(M, m, P, UV, lambda i, j: (BODY, HW[i], .80 + .20 * (P[i][j][2] - cx[i][2] > -.004)), lambda P: P - np.asarray(cx)[:, None], True)
        # ---- 嘴：上下兩片 ----
        b = sp['bill']; B, T = A(b['base'], float), A(b['tip'], float); n, sg = ((9, 14), (4, 6), (2, 4))[q]
        for up in ((1, 0) if q < 2 else (1,)):
            ts = np.linspace(0, 1, n + 1); L = 1 if up else .93; C = [ax(*(B + (T - B) * t * L + A((0, (-b['h'] * .08 if up else b['h'] * .30) * (1 - t) + (b['hook'] * .55 * t ** 3 if up else 0) - b['hook'] * .55 * math.sin(pi * t) * .8)))) for t in ts]
            taper = [(1 - t ** (1.7 if b['kind'] == 'cone' else 1.9)) * .93 + .07 for t in ts]; loft(M, m, C, [(b['w'] / 2 * k * r, b['h'] * (.62 if up else .42) * k * r) for r in taper], sg, lambda a, c: swatch('bill' if up else 'bill_low', a, abs(c * 2 - 1)), lambda i, j: (BODY, 1, 1))
        # ---- 眼 ----
        ex, ey, er = sp['eye']; n, sg = ((7, 18), (2, 8), (1, 5))[q]
        for s in (1, -1):
            lat = float(S_.lateral(ex, ey)); c = ax(ex, ey, s * (lat - er * .42)); e1 = ax(ex + 6, ey, s * float(S_.lateral(ex + 6, ey))) - ax(ex - 6, ey, s * float(S_.lateral(ex - 6, ey))); e1 /= np.linalg.norm(e1); e2 = ax(ex, ey - 6, s * float(S_.lateral(ex, ey - 6))) - ax(ex, ey + 6, s * float(S_.lateral(ex, ey + 6))); e2 -= e1 * e2.dot(e1); e2 /= np.linalg.norm(e2); N_ = np.cross(e1, e2); N_ = N_ if N_[1] * s > 0 else -N_
            P = [[c + (N_ * math.cos(a) * .82 + (e1 * math.cos(t) + e2 * math.sin(t)) * math.sin(a)) * er * k * 1.05 for t in np.linspace(0, 2 * pi, sg + 1)] for a in np.linspace(.02, 1.28, n + 1)]
            grid(M, m, P, [[swatch('eye', .5, i / n) for _ in range(sg + 1)] for i in range(n + 1)], lambda i, j: (BODY, 1, 1), N_, True)
        # ---- 腳 ----
        fx, fy = sp['foot']; hx, hy = sp['hip']; r = sp['leg'] / 2; iu = int(np.argmin(np.hypot(S_.c[:, 0] - hx, S_.c[:, 1] - hy))); lat = S_.w[iu] * .42
        for s in (1, -1):
            hip, ft = ax(hx, hy, s * lat), ax(fx, fy, s * lat * .92); L = hip[2]; top = ax(hx - 10, hy - S_.r[iu] * .35, s * lat * .9); ank = hip * .30 + ft * .70 + A((-.10 * L, 0, .10 * L)); dn = ft + A((0, 0, r * 1.5)); lo = lambda i, j: (LEG, 0, .8)
            if q < 2:
                n, sg = ((9, 14), (3, 6))[q]; ts = np.linspace(0, 1, n + 1); kn = hip + (ank - hip) * .62; u0 = iu / (S_.N - 1); loft(M, m, [top + (kn - top) * t for t in ts], [r * (3.5 * math.sqrt(max(0, 1 - t ** 1.6)) + 1.05) for t in ts], sg, lambda a, c: ((.5 + (u0 - .02 + .05 * abs(c * 2 - 1)) * (ATLAS - 1)) / ATLAS, 1 - (.80 + .08 * a) * BODY_H / ATLAS), lo)      # 有羽毛的小腿
            tar = [hip + (ank - hip) * t for t in ((.45, .8) if q < 2 else (.3,))] + [ank, ank + (dn - ank) * .5, dn] if q < 2 else [hip, dn]; loft(M, m, tar, [r * (1.12 if i == len(tar) - 3 else .92) for i in range(len(tar))], (10, 5, 3)[q], lambda a, c: swatch('leg', c, a), lo)
            if q == 2: continue
            for a, tl in ((-.42, .92), (0, 1.12), (.42, .92), (pi - .12 * s, .80)):
                D = A((math.cos(a), math.sin(a) + (.10 * s if abs(a) < 1 else 0), 0)); TL = tl * sp['leg'] * 2.5; n = (8, 2)[q]; ts = np.linspace(0, 1, n + 1)
                C = [ft + D * TL * t + A((0, 0, r * (.62 + .85 * (1 - t) ** 2 + .22 * abs(math.sin(t * pi * 3)) * (q == 0)))) for t in ts]; loft(M, m, C, [r * (.60 - .18 * t + .08 * abs(math.sin(t * pi * 3)) * (q == 0)) for t in ts], (8, 4)[q], lambda a, c: swatch('leg', c, a), lo)
                if q == 0: E = ft + D * TL; loft(M, m, [E + D * TL * .26 * t + A((0, 0, r * (.62 + .5 * math.sin(t * pi * .8) - .62 * t))) for t in (0, .33, .66, 1)], [r * x for x in (.48, .40, .26, .06)], 6, lambda a, c: swatch('claw', c, a), lo)
        # ---- 尾羽 ----
        tl = sp['tail']; b0, t0 = ax(*tl['base']), ax(*tl['tip']); L = np.linalg.norm(t0 - b0); D = (t0 - b0) / L; N_ = np.cross(D, (0, 1, 0)); N_ = N_ if N_[2] > 0 else -N_; n = (tl['n'], 4, 2)[q]
        for i in range(n):
            o = (i - (n - 1) / 2) / max(.5, (n - 1) / 2); a = tl['fan'] * o; d = D * math.cos(a) + A((0, 1, 0)) * math.sin(a); wd = np.cross(N_, d); Ln = L * (1 + tl['fork'] * abs(o) ** 1.5); h = (1 - abs(o)) * .0035 * f; W = tl['w'] * tl['n'] / n * (1, .8, .7)[q]; st = b0 + A((0, 1, 0)) * o * tl['w'] * .45 + N_ * (h - .001 * f); sd = 1 if o >= 0 else -1
            feather(M, m, 'tail_mid' if abs(o) < .4 else 'tail_out', lambda y, x: st + d * Ln * y + wd * x + N_ * (-.06 * Ln * y * y * .6), Ln, W, N_, BODY, 0, -sd if np.dot(wd, (0, 1, 0)) > 0 else sd, (.65, 1), ((9, 2), (2, 1), (1, 1))[q])
        # ---- 摺翅：每根羽毛都貼著身體側面的曲面 ----
        w = sp['wing']; s_, t_ = A(w['s'], float), A(w['t'], float); A_ = t_ - s_; La = np.linalg.norm(A_); pr = A((-A_[1], A_[0])) / La; pr = pr if pr[1] > 0 else -pr; d = w['d']; prof = lambda a: float(np.interp(a, (0, .12, .3, .55, .8, 1), (.72, .92, 1, .86, .50, .22)))
        rows = [('primary', (7, 3, 1)[q], lambda t: (.52, mix(.34, .02, t)), lambda t: (mix(.70, 1.0, t), mix(.42, .0, t)), .20, (.3, .7)), ('secondary', (8, 3, 1)[q], lambda t: (.38, mix(.48, -.30, t)), lambda t: (mix(.66, .76, t), mix(.50, -.30, t)), .25, (.9, 1.3)), ('tertial', (3, 1, 0)[q], lambda t: (.34, mix(.02, -.32, t)), lambda t: (mix(.80, .64, t), mix(-.12, -.36, t)), .36, (1.6, 2.1)),
                ('greater', (9, 3, 1)[q], lambda t: (.24, mix(.48, -.40, t)), lambda t: (.49, mix(.50, -.40, t)), .23, (1.7, 2.3)), ('median', (8, 3, 0)[q], lambda t: (.14, mix(.48, -.42, t)), lambda t: (.335, mix(.50, -.44, t)), .24, (2.2, 2.8)), ('lesser', (7, 2, 1)[q], lambda t: (.05, mix(.44, -.42, t)), lambda t: (.215, mix(.48, -.44, t)), .28, (2.6, 3.2)), ('lesser', (6, 0, 0)[q], lambda t: (.00, mix(.40, -.40, t)), lambda t: (.155, mix(.46, -.44, t)), .28, (3.0, 3.6)), ('lesser', (5, 0, 0)[q], lambda t: (-.045, mix(.34, -.32, t)), lambda t: (.09, mix(.42, -.40, t)), .30, (3.4, 3.9))]
        for s in (1, -1):
            for kind, n, p0, p1, W, (o0, o1) in rows:
                for i in range(n):
                    t = (i + .5) / n if n < 4 else i / (n - 1); (a0, b0_), (a1, b1) = p0(t), p1(t); wide = W * d * k * ({3: 2.1, 2: 2.4, 1: 3.2}.get(n, 1) if kind != 'tertial' else (1, 1.9)[q == 1]); E0 = s_ + A_ * a0 + pr * d * b0_ * prof(a0); E1 = s_ + A_ * a1 + pr * d * b1 * prof(a1); ln = np.linalg.norm(E1 - E0); dr = (E1 - E0) / ln; sw = A((-dr[1], dr[0])); sw = sw if sw[1] > 0 else -sw; off_ = lambda y: (mix(o0, o1, y) + (i % 2) * .10 + i * .02) * .001 * f / k
                    def at(y, x): p = E0 + (E1 - E0) * y + sw * x / k; return ax(p[0], p[1], s * (float(S_.lateral(p[0], p[1], .34)) * 1.0 + off_(y)))
                    feather(M, m, kind, at, ln * k, wide, A((0, s, .35)), FOLD, 0, -1, (.70, 1), None, .03)
        # ---- 展翅：前臂到腕、掌部，再扇形接上飛羽 ----
        shx, shy = sp['shoulder']; sl = float(S_.lateral(shx, shy)) * .72; sh = ax(shx, shy, sl); sn, ch = sp['span'], sp['chord']; J = [A(p) for p in ((-.02 * sn, .02 * ch), (.20 * sn, -.16 * ch), (.45 * sn, .20 * ch), (.63 * sn, .10 * ch))]      # (展向, 前向)
        arm = lambda t: A([np.interp(t, (0, .33, .72, 1), [j[c] for j in J]) for c in (0, 1)]); up = lambda o: .10 * ch * math.sin(min(1, max(0, o / sn)) * pi * .8)
        for s in (1, -1):
            Wd = lambda p, z=0: sh * A((1, s, 1)) + A((p[1], s * p[0], up(p[0]) + z)); wt = lambda P: float(min(1, max(0, (abs(P[1]) - sl * k) / sn)))
            def quill(kind, base, ang, L, W, z0, z1):
                d_ = A((math.sin(ang), -math.cos(ang))); c_ = A((d_[1], -d_[0])); c_ = c_ if c_[1] >= 0 or ang < .3 else -c_; feather(M, m, kind, lambda y, x: Wd(base + d_ * L * y + A((math.cos(ang), math.sin(ang))) * x, (z0 + (z1 - z0) * y - .9 * abs(y - .5) * 0) * .001 * f), L, W, A((0, 0, 1)), SPREAD, wt, -1, (.80, 1), None, .06)
            np_, ns_ = ((9, 9), (4, 3), (2, 1))[q]
            for i in range(np_): t = (i + .5) / np_ if np_ < 4 else i / (np_ - 1); ang = mix(.30, 1.36, t ** .9); b = arm(mix(.74, 1, t)); L = mix(.88 * ch, (sn - J[3][0]) * 1.06, t ** 1.2) * (1 - .05 * (t > .95)); quill('primary', b, ang, L, ch * .235 * (9 / np_) ** .8, .2 + .15 * i, .2)
            for i in range(ns_): t = (i + .5) / ns_; b = arm(mix(.02, .74, t)); quill('secondary' if t > .25 else 'tertial', b, mix(-.04, .24, t), ch * mix(.80, .86, t) + b[1] - .02 * ch, ch * .235 * (9 / ns_) ** .92, .8 + .1 * i, .4)
            if q == 2: continue
            for kind, n, L, z in (('greater', (13, 4)[q], .46, 1.9), ('median', (12, 0)[q], .29, 2.7), ('lesser', (12, 3)[q], .17, 3.5)):
                for i in range(n): t = (i + .5) / n; b = arm(t * .98); quill(kind, b, mix(-.03, .30, t) if t < .74 else mix(.35, 1.05, (t - .74) / .26), ch * L * mix(1.05, .72, t), sn * .70 / n * 1.5, z + .1 * (i % 2), z - .9)
            n, sg = ((14, 9), (4, 5))[q]; ts = np.linspace(0, 1, n + 1); C = [Wd(arm(t) * .98 + A((0, -.004 * f)), .0012 * f) for t in ts]; rr = [mix(.0060, .0022, t) * f for t in ts]; loft(M, m, C, rr, sg, lambda a, c: fcell('lesser', (c * 6 % 1) * 2 - 1, .3 + .6 * (a * 7 % 1)), lambda i, j: (SPREAD, wt(C[i]), 1), (0, 0, 1))
    P = lambda p, l=0: [round(float(v), 4) for v in ax(p[0], p[1], l)]
    a = S_.a[int(S_.N * .30):int(S_.N * .62)]; ctr = np.argmax(S_.r); META[name] = dict(length=sp['length'], neck=P(sp['neck']), hip=P(sp['hip']), shoulder=P(sp['shoulder'], float(S_.lateral(*sp['shoulder'])) * .72), center=P(S_.c[ctr]), axis=round(float(-a.mean()), 3), span=sp['span'], eye=P(sp['eye'][:2]), bill=P(sp['bill']['tip']))
    return f_
for n in SPECIES: proto('Bird_' + n, bird(n), 0)

# ---------- 鳥巢（沒有參考照片，依各鳥種的一般築巢習性製作） ----------
def strand(M, P, r, seg=4): u = R(0, 1); M.tube('nest', P, r, seg, r * .6, cap=False, vs=1, raw=True); [M.uv.__setitem__(i, (M.uv[i][0] * .10 + u, M.uv[i][1] * 5 + u * 3)) for i in range(len(M.uv) - (len(P) - 1) * seg * 4, len(M.uv))]
def bowl(M, prof, n):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n): a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; g = lambda r, z, t: (r * math.cos(t) * (1 + .05 * math.sin(3 * t + 1)), r * math.sin(t), z + .004 * math.sin(5 * t)); M.face('nest', [g(r0, z0, a), g(r0, z0, b), g(r1, z1, b), g(r1, z1, a)], [(r0 * 2.2 + .37 * i / n, i / n * 3), (r0 * 2.2 + .37 * (i + 1) / n, (i + 1) / n * 3), (r1 * 2.2 + .37 * (i + 1) / n, (i + 1) / n * 3), (r1 * 2.2 + .37 * i / n, i / n * 3)], True)
def cup(M):
    """白頭翁：細草莖纏成的深杯，架在枝條上"""
    bowl(M, [(0, .004), (.034, .006), (.054, .028), (.060, .052), (.050, .056), (.040, .040), (.026, .020), (0, .014)][::1 if Q() < 2 else 2], (26, 14, 8)[Q()])
    for _ in range((340, 60, 0)[Q()]):
        t = R(0, 1); a = R(0, 2 * pi); L = R(.9, 2.6); r = mix(.040, .063, t) + R(-.004, .005); z = mix(.004, .060, t); w = R(-.012, .012); strand(M, [((r + R(-.0025, .0025)) * math.cos(a + L * i / 5), (r + R(-.0025, .0025)) * math.sin(a + L * i / 5), z + w * (i / 5 - .5) * 2 + R(-.002, .002)) for i in range(6)][::1 if Q() == 0 else 2], R(.0008, .0016) * (1, 1.8, 1)[Q()], (4, 3, 3)[Q()])
    for _ in range((26, 6, 0)[Q()]): a = R(0, 2 * pi); d = V((math.cos(a + 1.2), math.sin(a + 1.2), R(-.5, .25))); p = V((math.cos(a) * .058, math.sin(a) * .058, R(.01, .05))); strand(M, [p, p + d * .025, p + d * .055 + V((0, 0, -.008))], .0010, 3)
def platform(M):
    """珠頸斑鳩：幾十根細枝隨意疊成的平台"""
    for i in range((150, 34, 12)[Q()]):
        a = R(0, 2 * pi); L = R(.13, .26); c = V((random.gauss(0, .035), random.gauss(0, .035), .004 + .030 * i / (150, 34, 12)[Q()] + R(0, .006))); d = V((math.cos(a), math.sin(a), 0)); b = V((-d.y, d.x, 0)) * R(-.02, .02); h = .010 * (c.length > .05); n = (5, 2, 1)[Q()]; strand(M, [c + d * L * (j / n - .5) + b * math.sin(pi * j / n) + V((0, 0, h + .05 * abs(j / n - .5) ** 2 * R(0, 2))) for j in range(n + 1)], R(.0012, .0026) * (1, 1.3, 2)[Q()], (5, 3, 3)[Q()])
def thatch(M):
    """麻雀：塞在屋瓦間、草莖外露的亂草團。+x 朝外"""
    bowl(M, [(0, -.030), (.022, -.022), (.030, 0), (.022, .022), (0, .030)], (18, 10, 6)[Q()])
    for _ in range((380, 70, 8)[Q()]):
        a = R(0, 2 * pi); e = R(-1, 1); p = V((R(-.02, .045), .058 * math.cos(a) * math.sqrt(1 - e * e * .6), .042 * e)); d = V((R(.1, 1), R(-.9, .9), R(-.6, .35))).normalized(); L = R(.04, .13); n = (4, 2, 1)[Q()]; strand(M, [p + d * L * (j / n - .35) + V((0, 0, -.35 * L * (j / n) ** 2)) for j in range(n + 1)], R(.0007, .0015) * (1, 1.6, 2.5)[Q()], (4, 3, 3)[Q()])
for n, f in (('Nest_bulbul', cup), ('Nest_dove', platform), ('Nest_sparrow', thatch)): proto(n, f, 0)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); names = list(dict.fromkeys(k[:-4] for k in PROTO))
for n in names: print(f'TRI {n:14s}', [tri(PROTO[f'{n}__L{q}']) for q in range(3)])

if '--test' in sys.argv:                                     # 檢查用：側面正投影、展翅俯視，與照片同一角度
    D = sys.argv[sys.argv.index('--test') + 1]; scn = bpy.context.scene; scn.render.engine = 'BLENDER_EEVEE'; scn.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .60, .66, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    sd = bpy.data.lights.new('s', 'SUN'); sd.energy = 2.6; so = bpy.data.objects.new('s', sd); so.rotation_euler = (radians(40), radians(12), 0); scn.collection.objects.link(so); cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; co = bpy.data.objects.new('c', cd); scn.collection.objects.link(co); scn.camera = co; scn.render.resolution_x = scn.render.resolution_y = 620
    def only(name, l, hide):
        for o in scn.objects:
            if o.type == 'MESH': o.hide_render = True
        o = PROTO[f'{name}__L{l}']; me = o.data.copy(); t = bpy.data.objects.new('tmp', me); scn.collection.objects.link(t); b = bmesh.new(); b.from_mesh(me); c = b.loops.layers.float_color.get('Color')
        if c and hide is not None: bmesh.ops.delete(b, geom=[x for x in b.faces if abs(x.loops[0][c][0] - hide) < .05], context='FACES')
        b.to_mesh(me); b.free(); return t
    def shoot(fn, tgt, d, size, up='Z'): d = V(d).normalized(); co.location = V(tgt) + d * 2; co.rotation_euler = (d).to_track_quat('Z', 'Y').to_euler(); cd.ortho_scale = size; cd.clip_start = .01; scn.render.filepath = f'{D}/{fn}.png'; bpy.ops.render.render(write_still=True)
    for n in SPECIES:
        L = SPECIES[n]['length']; c = META[n]['center']
        for l in (0, 1): t = only('Bird_' + n, l, SPREAD); shoot(f'b_{n}_side{l}', (c[0] - .06 * L, 0, c[2]), (0, -1, 0), L * 1.25); (shoot(f'b_{n}_q', (c[0], 0, c[2]), (1, -.9, .45), L * 1.05) if l == 0 else 0); t.hide_render = True
        t = only('Bird_' + n, 0, FOLD); shoot(f'b_{n}_top', (c[0], 0, c[2]), (0, 0.001, 1), SPECIES[n]['span'] * 2.6); t.hide_render = True
    for n in ('Nest_bulbul', 'Nest_dove', 'Nest_sparrow'): t = only(n, 0, None); shoot('b_' + n, (0, 0, .02), (1, -.6, .9), .30); t.hide_render = True
    sys.exit()

# ---------- 輸出模型 ----------
OUT = HERE + '/build'; WEB = os.path.join(HERE, '..', 'web', 'public', 'models'); os.makedirs(OUT, exist_ok=True)
for m in MATS.values():                                      # GLB 只帶材質名稱，貼圖由網頁端另外載入
    for l in [l for l in m.node_tree.links if l.to_node.type == 'BSDF_PRINCIPLED']: m.node_tree.links.remove(l)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT + '/birds.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_skins=False, export_morph=False, export_materials='EXPORT', export_vertex_color='ACTIVE')

# ---------- 樹枝停棲點：重跑一次植栽產生器，取樹枝的上緣（樹的局部座標） ----------
import lib_plants as Pl, lib_east as Ea; LIMB = {}; cur = [None]
def rec(name, fn, *a, **k):
    if name.startswith(('Rain', 'Terminalia', 'Banyan', 'Mango', 'RedTree')): cur[0] = name; S.Q = 0; fn(None)
Pl.Tree.emit = lambda t, M, grid=2: LIMB.setdefault(cur[0], t.tubes); Pl.proto = Ea.proto = rec; Pl.make_plants(); Ea.make_plants()
def limb_points(tubes, want=26):
    c = []
    for pts, r, r1, seg, rs, ao in tubes:
        for i in range(1, len(pts) - 1):
            t = i / (len(pts) - 1); rr = rs[i] if rs else mix(r, r1, t); d = (pts[i + 1] - pts[i - 1]).normalized(); p = pts[i]
            if .007 < rr < .07 and abs(d.z) < .62 and p.z > 2.2: c.append([p.x, p.y, p.z + rr * math.sqrt(1 - d.z ** 2), math.atan2(d.x, -d.y), rr])
    random.seed(3); random.shuffle(c); o = []
    for gap in (1.6, 1.0, .6):
        for p in c:
            if len(o) < want and all((V(p[:3]) - V(q[:3])).length > gap for q in o): o.append(p)
    return [[round(v, 3) for v in p] for p in o]
TREES = {n: limb_points(t) for n, t in LIMB.items()}

# ---------- 從場景檔往下打射線：屋簷與牆頂、可覓食的平地、建築高度圖 ----------
import time; T0 = time.time(); bpy.ops.wm.open_mainfile(filepath=HERE + '/wunsan_gate.blend'); scn = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); H = lambda x, y: float(Tn.H(x, y)); scene = json.load(open(WEB + '/scene.json', encoding='utf8'))
PLANT = ('Rain', 'Terminalia', 'Plumeria', 'Shrub', 'Grass', 'Litter', 'Palm', 'Banyan', 'Mango', 'RedTree', 'Reed'); bpy.data.batch_remove([o for o in scn.objects if o.name.startswith((*PLANT, 'Wires')) or o.type != 'MESH' or o.name.startswith('I_') or o.name.endswith(('__L1', '__L2'))]); dg = bpy.context.evaluated_depsgraph_get()
bush = [(t[0], t[1], (1.15 if n.startswith('Shrub') else .7) * t[4]) for n, L in scene['instances'].items() if n.startswith(PLANT) and not n.startswith(('Grass', 'Litter')) for t in L]
def down(x, y, z=70):
    """往下找到的第一個表面：(點, 法線, 材質, 物件)。植物已移除"""
    ok, p, n, i, o, _m = scn.ray_cast(dg, V((x, y, z)), V((0, 0, -1)))
    if not ok: return None
    me = o.data; return p, n, me.materials[me.polygons[i].material_index].name if me.materials else '', o.name
X0, X1, Y0, Y1, D = -80, 110, -46, 124, 2; hmap = []; cols = {}
for j in range(int((Y1 - Y0) / D)):
    row = []
    for i in range(int((X1 - X0) / D)):
        z = 0
        for u, v in ((.25, .25), (.75, .75), (.25, .75), (.75, .25)):
            h = down(X0 + (i + u) * D, Y0 + (j + v) * D)
            if h and not h[3].startswith('Wires'): z = max(z, h[0].z - H(X0 + (i + u) * D, Y0 + (j + v) * D)); cols[(i + u, j + v)] = h
        row.append(round(z))
    hmap.append(row)
print(f'HMAP {time.time() - T0:.1f}s'); random.seed(11)
def spread(c, gap, cap):
    o, g = [], {}
    for p in c:
        k = (int(p[0] // gap), int(p[1] // gap))
        if len(o) < cap and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > gap * gap for a in (-1, 0, 1) for b in (-1, 0, 1) for q in g.get((k[0] + a, k[1] + b), ())): o.append(p); g.setdefault(k, []).append(p)
    return o
ROAD = lambda x, y: -27.6 < y < -10.4 or (y <= -27.6 and x > -9 and x < 5.4) or (y < -31 and x > -9)                       # 車道不覓食
tops, ground = [], []; edge = []
for (i, j), (p, n, m, o) in cols.items():                # 牆頂、屋簷：平坦，而且某一側突然變低
    x, y = p.x, p.y; h = p.z - H(x, y)
    if h > 1.2 and h < 24: edge.append((x, y, p.z))
    elif abs(h) < .55 and n.z > .985 and all((x - a) ** 2 + (y - b) ** 2 > (c + .4) ** 2 for a, b, c in bush) and not any(a - .3 < x < b + .3 and c - .3 < y < d + .3 for a, b, c, d, *_ in scene['solids']) and not ROAD(x, y) and -44 < y and not o.startswith(('Wires', 'Sky')):
        r = .5; q = [down(x + r * math.cos(a), y + r * math.sin(a)) for a in (0, pi / 2, pi, 3 * pi / 2)]
        if all(q) and all(abs(b[0].z - p.z) < .07 for b in q):
            gx, gy = (q[0][0].z - q[2][0].z) / (2 * r), (q[1][0].z - q[3][0].z) / (2 * r)
            if abs(q[0][0].z + q[2][0].z - 2 * p.z) < .008 and abs(q[1][0].z + q[3][0].z - 2 * p.z) < .008: ground.append([round(x, 2), round(y, 2), round(p.z, 3), round(gx, 3), round(gy, 3), int(m.startswith(('soil', 'grass', 'lawn', 'turf', 'court')))])
near = lambda p: (p[0]) ** 2 + (p[1] + 5) ** 2; random.shuffle(edge); edge = spread(sorted(edge, key=lambda p: near(p) > 45 ** 2), 1.5, 700); eave = []
for x, y, z in edge:                                          # 由頂面往四周找邊緣，停在離邊緣 6 公分處，面朝外
    for a in (0, pi / 2, pi, 3 * pi / 2):
        c, s = math.cos(a), math.sin(a); last = None
        for k in range(1, 9):
            h = down(x + c * k * .25, y + s * k * .25)
            if h is None or h[0].z < z - 1: break
            last = k
        else: continue
        lo, hi = ((last or 0) * .25), ((last or 0) + 1) * .25
        for _ in range(6): q = (lo + hi) / 2; h = down(x + c * q, y + s * q); lo, hi = (q, hi) if h and h[0].z > z - 1 else (lo, q)
        h = down(x + c * (lo - .05), y + s * (lo - .05)); h2 = down(x + c * (lo - .09), y + s * (lo - .09))
        if h and h2 and h[1].z > .80 and abs(h[0].z - h2[0].z) < .03 and not h[2].startswith(('glass', 'net')): tops.append([round(h[0].x, 3), round(h[0].y, 3), round(h[0].z, 3), round(math.atan2(s, c), 2)]); (h[2] == 'roof_green' and h[0].z - H(x, y) < 4.6) and eave.append(tops[-1]); break
for x, y, _ in scene['poles']:                                # 電桿橫擔
    for dy in (-.45, .45):
        h = down(x, y + dy)
        if h and h[0].z - H(x, y) > 6: tops.append([round(x, 3), round(y + dy, 3), round(h[0].z, 3), 0])
for L in (tops, ground): random.shuffle(L)
tops = spread(sorted(tops, key=lambda p: near(p) > 45 ** 2), 1.6, 420); ground = spread(sorted(ground, key=lambda p: near(p) > 45 ** 2), 2.4, 700)
# 電線：lib_wires.py 匯出的實際線形，停在線的上緣
wires = [[[a, b, round(c + w['r'], 3)] for a, b, c in w['p']] for w in scene['wires'] if min(p[2] - H(p[0], p[1]) for p in w['p']) > 4.2]

# ---------- 鳥巢位置：[種類, x, y, z, 轉向, 大小]。z 是巢底 ----------
nests = []; I = scene['instances']
for a in (I['Aircon'][0], I['Aircon'][8], I['Aircon'][16]): h = down(a[0], a[1], a[2] + 1.0); nests.append(['dove', round(h[0].x, 3), round(h[0].y, 3), round(h[0].z, 3), 1.0, 1]); print('AC', a[:3], h[0], h[2])
def tree_nest(kind, want, zmax, s, r):                        # 挑離校門近、枝條夠粗的低處
    c = []
    for n, L in TREES.items():
        for t in I.get(n, []):
            x, y, z, a, sx, sy, sz = t[:7]
            for p in L:
                w = (x + sx * (p[0] * math.cos(a) - p[1] * math.sin(a)), y + sy * (p[0] * math.sin(a) + p[1] * math.cos(a)), z + sz * p[2])
                if p[4] > r and w[2] - H(w[0], w[1]) < zmax and w[1] > -10: c.append((near(w), w))
    o = []
    for d, w in sorted(c):
        if len(o) < want and all((w[0] - q[1]) ** 2 + (w[1] - q[2]) ** 2 > 81 for q in o + nests): o.append([kind, *[round(v, 3) for v in w], round(R(0, 6), 2), s])
    return o
for e in sorted(eave, key=near):                              # 塞在簷口兩排筒瓦之間的瓦溝
    if sum(n[0] == 'sparrow' for n in nests) < 4 and all(math.hypot(e[0] - n[1], e[1] - n[2]) > 5 for n in nests if n[0] == 'sparrow'): c, s = math.cos(e[3]), math.sin(e[3]); g = [down(e[0] - .03 * c - s * k * .02, e[1] - .03 * s + c * k * .02) for k in range(-8, 9)]; p = min((h[0] for h in g if h and h[2] == 'roof_green'), key=lambda p: round(p.z, 3), default=None); p and nests.append(['sparrow', round(p.x, 3), round(p.y, 3), round(p.z + .02, 3), e[3], .8])
nests += tree_nest('bulbul', 5, 6.5, 1, .015); nests += tree_nest('dove', 2, 9, .9, .03)
json.dump(dict(species=META, trees=TREES, tops=tops, ground=ground, wires=wires, nests=nests, hmap=dict(x=X0, y=Y0, d=D, rows=hmap)), open(WEB + '/birds.json', 'w'), separators=(',', ':'), default=float)
print(f'SITES {time.time() - T0:.1f}s  tops {len(tops)} ground {len(ground)} soft {sum(g[5] for g in ground)} trees', {k: len(v) for k, v in TREES.items()}, 'nests', nests, f'{os.path.getsize(WEB + "/birds.json") / 1e3:.0f} KB')

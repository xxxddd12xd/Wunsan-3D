"""車輛建模工具：斷面放樣車身、輪拱布林、把細節（車窗、燈具、板縫）沿投影方向貼到曲面上。
車身座標：+X 車頭、+Y 左側、+Z 上，原點在前後軸中點的地面"""
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
from lib_mesh import *
import lib_mesh
Q = lambda: S.Q
UP = V((0, 0, 1))


def curve(keys, soft=.05):
    """由 (x, 值) 節點做折線，再以 soft 公尺的範圍抹圓轉折"""
    X, Y = zip(*sorted(keys)); ker = np.linspace(-1, 1, 9); w = np.exp(-(ker * 1.6) ** 2); w /= w.sum()
    return lambda x: float((np.interp(x + ker * soft, X, Y) * w).sum())


def body_mesh(sections, xs, cap_front, cap_rear, cols=8):
    """sections(x) -> 右半斷面點 [(y,z)...]，由底部中線繞到頂部中線。端面以 cols 欄封口並依 cap_* 前凸"""
    v = []; f = []; ring = []
    for x in xs:
        h = sections(x); r = [(dx, -y, z) for dx, y, z in h] + [(dx, y, z) for dx, y, z in reversed(h[1:-1])]; ring.append([len(v) + i for i in range(len(r))]); v += [(x + p[0], p[1], p[2]) for p in r]
    n = len(ring[0])
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; f.append((a[i], b[i], b[j], a[j]))                 # xs 由後往前遞增，法線朝外
    half = len(sections(xs[0]))
    for r, sgn, bulge in ((ring[0], -1, cap_rear), (ring[-1], 1, cap_front)):
        rows = []
        for i in range(1, half - 1):
            a, b = r[i], r[n - i]; pa, pb = V(v[a]), V(v[b]); row = [a]
            for k in range(1, cols): t = k / cols; p = pa.lerp(pb, t); p.x += sgn * bulge * (1 - (2 * t - 1) ** 2); row.append(len(v)); v.append(tuple(p))
            rows.append(row + [b])
        for A, B in zip(rows, rows[1:]):
            for k in range(cols): q = (A[k], A[k + 1], B[k + 1], B[k]); f.append(q if sgn > 0 else q[::-1])
        A, B = rows[0], rows[-1]
        for k in range(cols): q = (r[0], A[k + 1], A[k]); f.append(q if sgn > 0 else q[::-1]); q = (r[half - 1], B[k], B[k + 1]); f.append(q if sgn > 0 else q[::-1])
    me = bpy.data.meshes.new('body'); me.from_pydata(v, [], f); me.validate(); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return me


def cutter(kind, **k):
    b = bmesh.new()
    if kind == 'cyl':                                                                                 # 輪拱：軸向為 Y
        bmesh.ops.create_cone(b, cap_ends=True, segments=(72, 28, 14)[Q()], radius1=k['r'], radius2=k['r'], depth=k['d'], matrix=Matrix.Translation(k['at']) @ Matrix.Rotation(pi / 2, 4, 'X'))
    else: a, c = V(k['a']), V(k['b']); bmesh.ops.create_cube(b, size=1, matrix=Matrix.Translation((a + c) / 2) @ Matrix.Diagonal((*(c - a), 1)))
    me = bpy.data.meshes.new('cut'); b.to_mesh(me); b.free(); return me


def carve(me, cuts):
    """布林挖洞；挖出來的面材質索引為 1"""
    me.materials.append(MATS['flat']); me.materials.append(MATS['cut']); o = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(o); kill = []
    for c in cuts:
        c.materials.append(MATS['flat']); c.materials.append(MATS['cut'])
        for p in c.polygons: p.material_index = 1
        co = bpy.data.objects.new('cut', c); bpy.context.scene.collection.objects.link(co); co.hide_render = True; kill.append(co); m = o.modifiers.new('b', 'BOOLEAN'); m.object = co; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in [o] + kill: bpy.data.objects.remove(q)
    return out


class Skin:
    """車身曲面。patch() 把 2D 多邊形投影到曲面並沿法線抬高，細節因此不必剪開車身，也不會共面閃爍"""
    AX = {'L': (V((0, 5, 0)), V((0, -1, 0)), lambda a, b: V((a, 0, b))), 'R': (V((0, -5, 0)), V((0, 1, 0)), lambda a, b: V((a, 0, b))),
          'F': (V((9, 0, 0)), V((-1, 0, 0)), lambda a, b: V((0, a, b))), 'B': (V((-9, 0, 0)), V((1, 0, 0)), lambda a, b: V((0, a, b))), 'T': (V((0, 0, 5)), V((0, 0, -1)), lambda a, b: V((a, b, 0)))}
    def __init__(s, M, me): s.M = M; s.arc = {}; X = [v.co.x for v in me.vertices]; s.box = (min(X), max(X)); s.t = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    def wrap(s, view, a, z):
        """FW／BW：a 是沿車身水平斷面、由中線起算的弧長，燈具可以自然繞過車角"""
        sg = 1 if view == 'FW' else -1; X = [v for v in s.box if v is not None]; x0 = (X[1] - 1.1) if sg > 0 else (X[0] + 1.1); key = (sg, round(z, 4)); o = V((x0, 0, z))
        if key not in s.arc:
            L_ = [(0, 0)]; prev = None
            for i in range(121):
                t = radians(i); h = s.t.ray_cast(o, V((sg * cos(t), sin(t), 0)))[0]
                if h is None: continue
                if prev: L_.append((L_[-1][0] + (h - prev).length, t))
                prev = h
            s.arc[key] = tuple(zip(*L_))
        S_, T_ = s.arc[key]; t = float(np.interp(abs(a), S_, T_)) * (1 if a >= 0 else -1); d = V((sg * cos(t), sin(t), 0)); h = s.t.ray_cast(o, d); n = h[1]; return h[0], (n if n.dot(d) > 0 else -n)
    def hit(s, view, a, b):
        if len(view) > 1: return s.wrap(view, a, b)
        o, d, f = s.AX[view]; p = f(a, b); h = s.t.ray_cast(p + o, d)
        if h[0] is None: h = s.t.find_nearest(p + o * .2)
        n = h[1].copy(); return h[0], (n if n.dot(d) < 0 else -n)
    def patch(s, m, poly, view, off=.004, grid=.09, uv=None):
        # 遠級的格子大，弦離曲面較遠，貼片要墊高一點才不會和底下的面交錯
        grid *= (1, 1.8, 3.5)[Q()]; off = min(off * (1, 2, 3)[Q()], off + .02); b = bmesh.new(); P = [(p[0], p[1]) for p in poly]; area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])); P = P if area > 0 else P[::-1]
        b.faces.new([b.verts.new((*p, 0)) for p in P]); lo = [min(p[i] for p in P) for i in (0, 1)]; hi = [max(p[i] for p in P) for i in (0, 1)]
        for i in (0, 1):
            c = math.floor(lo[i] / grid) * grid + grid
            while c < hi[i] - 1e-4: co = [0, 0, 0]; no = [0, 0, 0]; co[i] = c; no[i] = 1; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, dist=1e-5); c += grid
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); pos = {}
        for v in b.verts: h, n = s.hit(view, v.co.x, v.co.y); pos[v] = h + n * off
        flip = view in ('L', 'B', 'BW')                                                                           # 讓多邊形正面朝外
        for f in b.faces:
            vs = list(f.verts); vs = vs[::-1] if flip else vs
            s.M.face(m, [pos[v] for v in vs], None if uv is None else [(uv[0] + (uv[2] - uv[0]) * (v.co.x - lo[0]) / (hi[0] - lo[0]), uv[1] + (uv[3] - uv[1]) * (v.co.y - lo[1]) / (hi[1] - lo[1])) for v in vs], True)
        b.free()
    def both(s, m, poly, view, **k):
        """左右對稱各貼一次"""
        if view == 'L': s.patch(m, poly, 'L', **k); s.patch(m, poly, 'R', **k)
        else: s.patch(m, poly, view, **k); s.patch(m, [(-a, b) for a, b in poly], view, **k)
    def line(s, m, pts, view, w=.007, off=.0026, both=True):
        if Q(): return
        for a, b in zip(pts, pts[1:]):
            a, b = V((*a, 0)), V((*b, 0)); e = (b - a).normalized(); n = V((-e.y, e.x, 0)) * w / 2; q = [(p.x, p.y) for p in (a - n, b - n, b + n, a + n)]; (s.both if both else s.patch)(m, q, view, off=off, grid=.016)

    def seal(s, m, pts, view, r=.006, off=.006, closed=True, both=True, grid=.10):
        """沿曲面的膠條／飾條（圓管）"""
        if Q() == 2: return
        pts = list(pts) + ([pts[0]] if closed else []); q = [pts[0]]
        for a, b in zip(pts, pts[1:]): k = max(1, round(math.dist(a, b) / (grid * (1 + Q())))); q += [(mix(a[0], b[0], i / k), mix(a[1], b[1], i / k)) for i in range(1, k + 1)]
        other = {'L': 'R'}.get(view)
        for v, sg in ((view, 1),) + (((other or view, 1 if other else -1),) if both else ()): s.M.tube(m, [h + n * off for h, n in (s.hit(v, sg * a, b) for a, b in q)], r, 5, cap=not closed)
    def slats(s, m, poly, view, step=.028, w=.011, off=.012, vert=0):
        """在多邊形範圍內排列格柵條"""
        if Q(): return
        def span(z):
            x = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[1] <= z) != (b[1] <= z)); return (x[0] + .012, x[-1] - .012) if len(x) > 1 else None
        z0, z1 = min(p[1] for p in poly), max(p[1] for p in poly); z = z0 + step * .7
        while z < z1 - step * .4:
            r = span(z)
            if r and r[1] - r[0] > .05: s.patch(m, [(r[0], z - w / 2), (r[1], z - w / 2), (r[1], z + w / 2), (r[0], z + w / 2)], view, off=off, grid=.12)
            z += step
        for i in range(1, vert):
            x = mix(min(p[0] for p in poly), max(p[0] for p in poly), i / vert); s.patch(m, [(x - .003, z0 + .02), (x + .003, z0 + .02), (x + .003, z1 - .02), (x - .003, z1 - .02)], view, off=off - .003, grid=.12)


def ellipse(a, b, ra, rb, n=26): n = (n, n * 2 // 3, 8)[Q()]; return [(a + ra * cos(2 * pi * i / n), b + rb * sin(2 * pi * i / n)) for i in range(n)]
def rrect(a0, a1, b0, b1, r=.02):
    if Q(): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    return [(cx + r * cos(radians(t + d)), cy + r * sin(radians(t + d))) for cx, cy, t in ((a1 - r, b0 + r, -90), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180)) for d in (0, 30, 60, 90)]


def lathe(M, m, prof, n, c=(0, 0, 0), smooth=True, a0=0, a1=2 * pi):
    """繞 Y 軸旋轉成形。prof = [(半徑, y)]，(dr, dy) 的法線為 (dy, -dr)：沿 +y 走朝外、由外圈往圓心走朝 +y"""
    ring = lambda r, y: [(c[0] + r * cos(a0 + (a1 - a0) * i / n), c[1] + y, c[2] + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    for (r1, y1), (r2, y2) in zip(prof, prof[1:]):
        A, B = ring(r1, y1), ring(r2, y2)
        for i in range(n):
            q = [A[i], A[i + 1], B[i + 1], B[i]]; q = q[:2] + q[2:3] if r2 < 1e-6 else ([q[0]] + q[2:] if r1 < 1e-6 else q); M.face(m, q[::-1], smooth=smooth)
def pod(M, m, cx, cy, hx, hy, z0, z1, p=.42, round_=.42, top=1.0):
    """圓滑殼體（後照鏡、行李箱）：水平斷面為超橢圓，上下端收圓；hx, hy 半寬，p 越小越方"""
    q = Q(); n, k = (36, 16, 8)[q], (12, 6, 3)[q]; sg = lambda v, e: math.copysign(abs(v) ** e, v); G = []
    for i in range(k + 1):
        t = -pi / 2 + pi * i / k; w = max(.04, abs(cos(t)) ** round_); z = (z0 + z1) / 2 + (z1 - z0) / 2 * sg(sin(t), .75); w *= mix(1, top, i / k); G.append([(cx + hx * w * sg(cos(a), p), cy + hy * w * sg(sin(a), p), z) for a in (2 * pi * j / n for j in range(n))])
    for A, B in zip(G, G[1:]):
        for j in range(n): M.face(m, [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]], smooth=True)
    M.face(m, G[-1], smooth=True); M.face(m, G[0][::-1], smooth=True)
def disc(M, m, r, y, n, c=(0, 0, 0), out=True): q = [(c[0] + r * cos(2 * pi * i / n), c[1] + y, c[2] + r * sin(2 * pi * i / n)) for i in range(n)]; M.face(m, q[::-1] if out else q)
def tyre(M, R, W, r0, n, m='rubber', blocks=52, c=(0, 0, 0)):
    """輪胎：胎唇、鼓起的胎壁、防刮條；近看有三道縱溝與兩側胎肩花紋塊"""
    h = W / 2; q = Q(); wall = [(r0, .86), (r0 * 1.03, .96), (mix(r0, R, .35), 1.0), (mix(r0, R, .42), 1.035), (mix(r0, R, .47), 1.035), (mix(r0, R, .52), 1.0), (mix(r0, R, .80), .96), (R * .975, .86)] if q == 0 else [(r0, .9), (mix(r0, R, .5), 1.0), (R * .97, .86)]
    g = R - .009 if q == 0 else R; lathe(M, m, [(r, -y * h) for r, y in wall] + [(g - .002, -.80 * h), (g, -.62 * h)] + ([] if q else [(g, -.60 * h)]) + [(g, .62 * h), (g - .002, .80 * h)] + [(r, y * h) for r, y in reversed(wall)], n, c)
    if q: return
    for y0, y1 in ((-.60, -.36), (-.28, -.03), (.03, .28), (.36, .60)): lathe(M, m, [(g, y0 * h), (R, y0 * h + .001), (R, y1 * h - .001), (g, y1 * h)], n, c, False)
    P = lambda r, a, y: (c[0] + r * cos(a), c[1] + y, c[2] + r * sin(a)); w = 2 * pi / blocks
    for i in range(blocks):
        for s in (-1, 1):                                                                             # 胎肩花紋塊：略斜，轉折到胎壁
            a, b = i * w, (i + .62) * w; sk_ = .25 * w * s; o = [(R - .001, .64), (R - .004, .82), (R * .958, .965)]
            for (r1, y1), (r2, y2) in zip(o, o[1:]): f = [P(r1, a, s * y1 * h), P(r1, b, s * y1 * h), P(r2, b + sk_, s * y2 * h), P(r2, a + sk_, s * y2 * h)]; M.face(m, f[::-s])
            for t, u, k in ((a, a + sk_, 1), (b, b + sk_, -1)): f = [P(R - .001, t, s * .64 * h), P(R - .004, t + (u - t) * .4, s * .82 * h), P(g - .004, t + (u - t) * .4, s * .80 * h), P(g, t, s * .64 * h)]; M.face(m, f[::-s * k])


def wheel(M, R, W, style, rim=.66):
    """輪胎＋輪框，軸向 Y、外側朝 +Y、中心在原點"""
    q = Q(); n = (56, 24, 12)[q]; h = W / 2; r0 = R * rim; L = lambda m, p, k=n, **o: lathe(M, m, [(r * r0, y * h) for r, y in p], k, **o); tyre(M, R, W, r0, n, blocks=60 if style == 'bus' else 52)
    disc(M, 'black', r0, -h * .5, n, out=False); bolt = lambda m, r, a, y0, y1, w, k=6: M.tube(m, [(r0 * r * cos(a), h * y0, r0 * r * sin(a)), (r0 * r * cos(a), h * y1, r0 * r * sin(a))], w, k)
    if style == 'bus':                                                                                # 十孔不鏽鋼圈（橘12 照片）
        m = 'steel_bright'; L(m, [(.30, 1.12), (.31, .98), (.40, .94), (.48, .60), (.56, .44), (.84, .40), (.88, .62), (.93, .80), (.955, .98), (1.0, 1.0), (1.01, .90)][::-1]); disc(M, m, r0 * .30, h * 1.12, n)
        for i in range((10, 10, 0)[q]):
            a = 2 * pi * i / 10; k = (14, 8)[q]; o = [(r0 * (.70 * cos(a) + .082 * cos(t)), h * .435, r0 * (.70 * sin(a) + .082 * sin(t))) for t in (2 * pi * j / k for j in range(k))]; M.face('black', o[::-1])
            if q == 0:
                for u, v in zip(o, o[1:] + o[:1]): M.tube(m, [u, v], .006, 4, cap=False, raw=True)
                bolt(m, .435, a + pi / 10, .74, .90, .017, 6); bolt('steel_dark', .435, a + pi / 10, .90, .97, .010, 6)
        if q == 0:
            for i in range(8): bolt('steel_dark', .22, 2 * pi * i / 8, 1.11, 1.17, .009, 6)
            lathe(M, m, [(r0 * .13, h * 1.20), (r0 * .15, h * 1.12)][::-1], 20); disc(M, 'steel_dark', r0 * .13, h * 1.20, 20)
        return
    k = {'five': 5, 'ten': 10, 'steel': 7}[style]; m = 'alloy' if style != 'steel' else 'steel'
    L('steel_dark', [(.93, .80), (.90, .62), (.90, -.5)]); L(m, [(1.01, .88), (1.0, .97), (.97, .985), (.945, .93), (.93, .80)][:]); disc(M, 'black', r0 * .91, -h * .1, n)
    if q == 2: disc(M, m, r0 * .72, h * .7, n); return
    if q == 0:                                                                                        # 煞車碟盤、卡鉗
        L('steel', [(.66, .10), (.66, .18), (.26, .18)], 40); L('steel_dark', [(.27, .18), (.26, .34), (.05, .36)], 24)
        for i in range(24): a = 2 * pi * i / 24; r = .42 if i % 2 else .54; bolt('black', r, a, .17, .186, .005, 6)
        lathe(M, 'steel_dark', [(r0 * .42, h * .02), (r0 * .74, h * .02), (r0 * .74, h * .40), (r0 * .42, h * .40)], 8, a0=radians(20), a1=radians(75))
    P = lambda a, r, t, y: (r0 * (r * cos(a) - t * sin(a)), h * y, r0 * (r * sin(a) + t * cos(a)))
    def spoke(a, prof):                                                                               # prof = [(半徑, 切向中心, 半寬, 高)]；斷面為帶倒角的梯形
        S_ = [[P(a, r, t - w * 1.12, y - .42), P(a, r, t - w, y - .07), P(a, r, t - w * .72, y), P(a, r, t + w * .72, y), P(a, r, t + w, y - .07), P(a, r, t + w * 1.12, y - .42)] for r, t, w, y in prof]
        for A, B in zip(S_, S_[1:]):
            for i in range(5): M.face(m, [A[i], A[i + 1], B[i + 1], B[i]], smooth=i in (0, 4))
    rr = (.16, .28, .42, .58, .74, .88, .95) if q == 0 else (.16, .5, .95); y = lambda r: .60 + .30 * min(1, (r - .12) / .6) ** .7
    for i in range(k):
        a = 2 * pi * i / k
        if style == 'five':
            for s in (-1, 1): spoke(a, [(r, s * (.075 + .125 * r ** 1.6), .060 - .012 * r, y(r)) for r in rr])                 # 雙肋五爪
        elif style == 'ten': spoke(a, [(r, 0, .052 + (.030 if r > .85 else 0) - .012 * r, y(r)) for r in rr])
        else: spoke(a, [(r, 0, .15 + .02 * r, y(r) - .02) for r in rr])
    L(m, [(.24, .30), (.23, .60), (.17, .68), (.15, .74)], max(16, n // 2)); disc(M, 'steel_dark', r0 * .15, h * .735, max(16, n // 2))
    if q == 0:
        lathe(M, m, [(r0 * .10, h * .76), (r0 * .12, h * .735)][::-1], 20); disc(M, m, r0 * .10, h * .76, 20)
        for i in range(5): a = 2 * pi * (i + .5) / 5; bolt('steel_dark', .195, a, .62, .72, .008, 6)
        a = radians(200); M.tube('black', [P(a, .90, 0, .80), P(a, .84, 0, 1.0)], .0045, 6)                                      # 氣嘴

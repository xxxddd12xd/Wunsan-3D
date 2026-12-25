"""建模共用工具：材質表、Mesh 收集器（含 LOD 與倒角）、琉璃瓦、招牌文字"""
import bpy, bmesh, os, math, random, json, zlib
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix, Quaternion
import lib_terrain as Tn
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = HERE + '/textures/'
R = random.uniform
class S: Q = 0                                   # 目前輸出的 LOD：0 近、1 中、2 遠
NPAL = 256                                        # 色票張數上限；網頁端 materials.js 依同一寬度取色（車輛的 veh 色票另為 64）
MATS = {}; SCALE = {}; FLAT = {}; PAL = []          # FLAT：純色材質 -> 調色盤索引，全部併入單一材質 'flat' 以減少 draw call
SOLO = ('leaf_stem', 'win_dark', 'win_lit', 'cloth_green')
def img(f, data=False):
    i = bpy.data.images.load(TEX + f, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i
def mat(name, tex=None, color=(.8,.8,.8), rough=.8, metal=0, scale=1, alpha=None, emit=None, cutout=False):
    if not tex and alpha is None and not emit and name not in SOLO: FLAT[name] = len(PAL); PAL.append([*color, rough, metal]); SCALE[name] = scale; assert len(PAL) <= NPAL, '色票超過上限'; return
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(tex); L(t.outputs[0], b.inputs['Base Color']); base = tex.rsplit('.', 1)[0]
        if cutout: L(t.outputs[1], b.inputs['Alpha'])
        if emit: L(t.outputs[0], b.inputs['Emission Color'])
        if os.path.exists(TEX + base + '_n.jpg'):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(base + '_n.jpg', True); n = nt.nodes.new('ShaderNodeNormalMap'); L(t.outputs[0], n.inputs['Color']); L(n.outputs[0], b.inputs['Normal'])
        if os.path.exists(TEX + base + '_arm.jpg'):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(base + '_arm.jpg', True); q = nt.nodes.new('ShaderNodeSeparateColor'); L(t.outputs[0], q.inputs[0]); L(q.outputs[1], b.inputs['Roughness']); L(q.outputs[2], b.inputs['Metallic'])
    if emit:
        b.inputs['Emission Strength'].default_value = emit
        if not tex: b.inputs['Emission Color'].default_value = (*color, 1)
    if alpha is not None: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    MATS[name] = m; SCALE[name] = scale

def make_flat():
    m = bpy.data.materials.new('flat'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; MATS['flat'] = m; SCALE['flat'] = 1
    for k, (n, f) in enumerate((('palette', lambda p: (*p[:3], 1)), ('palette_rm', lambda p: (0, p[3], p[4], 1)))):
        i = bpy.data.images.new(n, NPAL, 1, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels[:] = [c for j in range(NPAL) for c in f(PAL[j] if j < len(PAL) else (1, 0, 1, 1, 0))]; i.pack(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; t.interpolation = 'Closest'
        if not k: nt.links.new(t.outputs[0], b.inputs['Base Color'])
        else: q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], b.inputs['Roughness']); nt.links.new(q.outputs[2], b.inputs['Metallic'])
class Mesh:
    """收集多種材質的面，最後輸出成一個物件。s.X 為目前的局部座標。
    s.lift 把平面設計圖放到地形上：數字 = 整體抬升（建築），函式 (x,y) = 各頂點貼地；s.cut='xy' 沿地形格線切開（地面、標線），'x' 只沿長度切（圍牆）"""
    def __init__(s, name, coll='Scene', lift=0, cut=None): s.lift=lift; s.cut=cut; s.name=name; s.coll=coll; s.v=[]; s.f=[]; s.m=[]; s.uv=[]; s.sm=[]; s.n=[]; s.c=[]; s.mats=[]; s.X=Matrix(); s.rich=False
    def face(s, m, pts, uv=None, smooth=False, nor=None, col=None):
        if m in FLAT: uv=[((FLAT[m]+.5)/NPAL,.5)]*len(pts); m='flat'
        X=s.X; pts=[X @ V(p) for p in pts]
        if m not in s.mats: s.mats.append(m)
        if uv is None:
            n=(pts[1]-pts[0]).cross(pts[2]-pts[0]); k=SCALE[m]
            if n.length<1e-9 and len(pts)>3: n=(pts[2]-pts[0]).cross(pts[3]-pts[0])
            n=n.normalized() if n.length>1e-12 else V((0,0,1))
            if abs(n.z)>.8: uv=[(p.x*k,p.y*k) for p in pts]
            else:
                t=V((-n.y,n.x,0)).normalized(); b=n.cross(t); uv=[(p.dot(t)*k,p.dot(b)*k) for p in pts]
        if s.cut:
            assert nor is None and col is None
            for P in Tn.cut([(*p,*q) for p,q in zip(pts,uv)],s.cut): s._push(m,[V(p[:3]) for p in P],[p[3:] for p in P],smooth)
            return
        s._push(m,pts,uv,smooth)
        if nor is not None or col is not None: s.rich=True
        s.n+=nor or [None]*len(pts); s.c+=[col or (1,1,1)]*len(pts) if not col or not hasattr(col[0],'__len__') else col
    def _push(s,m,pts,uv,smooth):
        if callable(s.lift): pts=[V((p.x,p.y,p.z+s.lift(p.x,p.y))) for p in pts]
        elif s.lift: d=V((0,0,s.lift)); pts=[p+d for p in pts]
        i=len(s.v); s.v+=pts; s.f.append(range(i,i+len(pts))); s.sm.append(smooth); s.m.append(s.mats.index(m)); s.uv+=uv
    def box(s,m,x0,x1,y0,y1,z0,z1,skip=''):
        a,b,c,d=(x0,y0),(x1,y0),(x1,y1),(x0,y1); P=lambda q,z:(q[0],q[1],z)
        for k,(p,q) in zip('frbl',((a,b),(b,c),(c,d),(d,a))):
            if k not in skip: s.face(m,[P(p,z0),P(q,z0),P(q,z1),P(p,z1)])
        if 't' not in skip: s.face(m,[P(a,z1),P(b,z1),P(c,z1),P(d,z1)])
        if 'd' not in skip: s.face(m,[P(d,z0),P(c,z0),P(b,z0),P(a,z0)])
    def stack(s,m,rings,cap=True):
        for (A,za),(B,zb) in zip(rings,rings[1:]):
            for i in range(len(A)):
                j=(i+1)%len(A); s.face(m,[(*A[i],za),(*A[j],za),(*B[j],zb),(*B[i],zb)])
        if cap: s.face(m,[(*p,rings[-1][1]) for p in rings[-1][0]]); s.face(m,[(*p,rings[0][1]) for p in reversed(rings[0][0])])
    def tube(s,m,pts,r,seg=8,r1=None,cap=True,vs=None,rs=None,col=None,raw=False,flat=False):
        """raw=True 時不依 LOD 調整段數；rs 可給每一節的半徑"""
        if not raw: seg=max(3,(round(seg*1.75),seg,max(3,seg//2))[S.Q])
        pts=[V(p) for p in pts]; r1=r if r1 is None else r1; n=len(pts); rings=[]; u=None; L=0; Ls=[]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized()
            if u is None: u=t.orthogonal().normalized()
            else: u=(u-t*u.dot(t)).normalized()
            w=t.cross(u); rr=rs[i] if rs else r+(r1-r)*i/(n-1); L+=(p-pts[i-1]).length if i else 0; Ls.append(L)
            rings.append([p+(u*cos(a)+w*sin(a))*rr for a in (2*pi*k/seg for k in range(seg))])
        c=vs or max(1,round(2*pi*r*SCALE[m]))
        for i in range(n-1):
            cc=None if col is None else [col[i],col[i],col[i+1],col[i+1]]
            for k in range(seg):
                q=(k+1)%seg; s.face(m,[rings[i][k],rings[i][q],rings[i+1][q],rings[i+1][k]],[(k/seg*c,Ls[i]),((k+1)/seg*c,Ls[i]),((k+1)/seg*c,Ls[i+1]),(k/seg*c,Ls[i+1])],not flat,col=cc)
        if cap: s.face(m,rings[-1]); s.face(m,rings[0][::-1])
    def hazard(s,a,b,r,seg=14,pitch=None,ms=('yellow','black')):
        """黃黑警示帶：反光膠帶斜著纏繞，兩色各佔半圈的螺旋，正面看由左下往右上斜升（見「往東-Ubike租借站」「停車場-側門」）。a、b 為桿子軸線的下、上端；pitch 為轉一圈上升的高度，預設約桿徑的 2.2 倍"""
        a,b=V(a),V(b); L=(b-a).length; t=(b-a)/L; u=t.orthogonal().normalized(); w=t.cross(u); P=pitch or 4.4*r; n=max(5,(round(seg*1.75),seg,seg//2)[S.Q]); O=lambda k,z:a+t*z+(u*cos(2*pi*k/n)+w*sin(2*pi*k/n))*r
        def clip(Q,c,k):                                                       # 留下 k*(z-c)>=0 的部分
            o=[]
            for i,q in enumerate(Q):
                p=Q[i-1]; x,y=k*(p[1]-c),k*(q[1]-c)
                if (x>1e-7)!=(y>1e-7): f=x/(x-y); o.append((p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f))
                if y>1e-7: o.append(q)
            return o
        for k in range(n):
            for j in range(-3,int(2*L/P)+2):
                z=lambda k,j:P*(k/n+j/2); Q=clip(clip([(k,z(k,j)),(k+1,z(k+1,j)),(k+1,z(k+1,j+1)),(k,z(k,j+1))],0,1),L,-1)
                if len(Q)>2: s.face(ms[j%2],[O(*q) for q in Q],smooth=True)
    def cyl(s,m,x,y,z0,z1,r,r1=None,seg=16): s.tube(m,[(x,y,z0),(x,y,z1)],r,seg,r1)
    def quad(s,m,a,b,c,d,uv=((0,0),(1,0),(1,1),(0,1))): s.face(m,[a,b,c,d],list(uv))
    def edge(s,a,b,z=0):
        """局部座標: x 沿 a->b, y 朝內, z 上"""
        a,b=V((*a,z)),V((*b,z)); e=(b-a).normalized(); s.X=Matrix(((e.x,-e.y,0,a.x),(e.y,e.x,0,a.y),(0,0,1,z),(0,0,0,1))); return (b-a).length
    def text(s,m,body,size,loc,font,ext=.02,align='CENTER',T=None):
        if font in ('kai','hei'):
            x=0
            for ch in body:
                g=GLYPH[('H' if font=='hei' else '')+ch]; cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH' if ext else 'FRONT'; cu.extrude=ext/size
                if S.Q==0 and ext: cu.bevel_depth=.011; cu.bevel_resolution=0
                for l in g['loops']:
                    l=l if S.Q==0 else l[::2] if len(l)>14 else l
                    sp=cu.splines.new('POLY'); sp.points.add(len(l)-1); sp.use_cyclic_u=True
                    for q,c in zip(sp.points,l): q.co=(*c,0,1)
                o=V(loc) if align=='CENTER' else V(loc)+V((x+.5*size,0,.38*size)); x+=g['adv']*size; s._bake(m,cu,T if T else Matrix.Translation(o)@Matrix.Rotation(pi/2,4,'X')@Matrix.Scale(size,4))
            return
        cu=bpy.data.curves.new('t','FONT'); cu.body=body; cu.font=FONT; cu.size=size; cu.extrude=ext; cu.resolution_u=(4,2,1)[S.Q]; cu.align_x=align; cu.align_y='CENTER' if align=='CENTER' else 'BOTTOM_BASELINE'
        if S.Q==0: cu.bevel_depth=ext*.18; cu.bevel_resolution=1
        s._bake(m,cu,T or Matrix.Translation(loc)@Matrix.Rotation(pi/2,4,'X'))
    def _bake(s,m,cu,T):
        o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X=s.X; s.X=X@T
        for p in me.polygons: s.face(m,[me.vertices[i].co.copy() for i in p.vertices])
        s.X=X; bpy.data.objects.remove(o)
    def add(s,me,T=Matrix(),mats=None):
        """併入現成網格"""
        X=s.X; s.X=X@T; uv=me.uv_layers.active.data
        for p in me.polygons: s.face(mats or me.materials[p.material_index].name,[me.vertices[i].co for i in p.vertices],[tuple(uv[l].uv) for l in p.loop_indices],p.use_smooth)
        s.X=X
    def mesh(s,o0=V((0,0,0)),bev=0,seg=1):
        me=bpy.data.meshes.new(s.name); me.from_pydata([p-o0 for p in s.v],[],[list(f) for f in s.f])
        for m in s.mats: me.materials.append(MATS[m])
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',s.sm)
        me.uv_layers.new(name='UVMap').uv.foreach_set('vector',[c for q in s.uv for c in q])
        if s.rich:
            a=me.color_attributes.new('Color','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',[c for q in s.c for c in (*q,1)]); me.color_attributes.active_color=a
            if any(n is not None for n in s.n): me.normals_split_custom_set([tuple(n) if n else tuple(me.corner_normals[i].vector) for i,n in enumerate(s.n)])
            return me
        b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); smooth={f.index for f in b.faces if f.smooth}
        for e in b.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>.7: e.smooth=False
        b.to_mesh(me); b.free()
        if bev and S.Q==0:                       # 近景：倒角 + 平坦面保持平整 (harden normals)，讓邊緣吃到高光
            for p in me.polygons: p.use_smooth=True
            o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=radians(38); md.harden_normals=True; md.use_clamp_overlap=True; md.miter_outer='MITER_ARC' if seg>1 else 'MITER_SHARP'
            m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); m2.name=s.name; me=m2; fi=s.mats.index('flat') if 'flat' in s.mats else -1; uv=me.uv_layers[0].uv
            bad=[p for p in me.polygons if p.material_index==fi and any(uv[l].vector.x<.4/NPAL for l in p.loop_indices)]          # 倒角偶爾產生沒有 UV 的小面，會變成第 0 號色 (金色)：改取相鄰面的色票
            if bad:
                near={}; [near.setdefault(v,uv[p.loop_start].vector.x) for p in me.polygons if p.material_index==fi and uv[p.loop_start].vector.x>.4/NPAL for v in p.vertices]
                for p in bad:
                    u=next((near[v] for v in p.vertices if v in near),None)
                    for l in p.loop_indices: uv[l].vector=(u if u is not None else uv[l].vector.x,.5)
        return me
    def done(s,origin=None,bev=0,seg=1): o0=V(origin or (0,0,0)); return place(s.mesh(o0,bev,seg),s.name,s.coll,o0)
GLYPH=json.load(open(TEX+'glyphs.json',encoding='utf8')); FONT=None; COLL={}
def load_font():
    global FONT; FONT=bpy.data.fonts.load('C:/Windows/Fonts/timesbd.ttf')
def place(me,name,coll='Scene',loc=(0,0,0),rz=0,sc=1):
    if coll not in COLL:
        COLL[coll]=bpy.data.collections.new(coll); bpy.context.scene.collection.children.link(COLL[coll])
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=(0,0,rz); o.scale=sc if hasattr(sc,'__len__') else (sc,)*3; COLL[coll].objects.link(o); return o
def lods(name,fn,coll='Scene',bev=.006,seg=1,levels=3,origin=None,lift=0,cut=None):
    """同一個建模函式跑 L0/L1/L2，亂數種子相同所以外形一致"""
    for q in range(levels):
        S.Q=q; random.seed(zlib.crc32(name.encode())); M=Mesh(f'{name}__L{q}',coll if q==0 else f'LOD{q}',lift,cut); fn(M); M.X=Matrix(); M.done(origin,bev,seg)
    S.Q=0
PROTO={}; INST={}; CLEAR=[]                                                    # CLEAR：(名稱, x, y) -> True 表示該處不放東西（建築、水溝範圍）
def proto(name,fn,bev=.004,seg=1,levels=3):
    for q in range(levels):
        S.Q=q; random.seed(zlib.crc32(name.encode())); M=Mesh(f'I_{name}__L{q}','Proto'); fn(M); M.X=Matrix(); PROTO[f'{name}__L{q}']=M.done(None,bev,seg)
    S.Q=0; INST.setdefault(name,[])
TILT=('Litter','Grass','Manhole','Gutter','Cone','Scooter','Block')                     # 貼地的小物順著坡面傾斜：實例多記兩個數字 (東西、南北坡度)
def put(name,x,y,z,rz=0,s=1,lift=None):
    """z 是離地高度；lift 指定抬升量，用於掛在建築或桿子上的東西"""
    if any(f(name,x,y) for f in CLEAR): return
    s=s if hasattr(s,'__len__') else (s,)*3; g=Tn.grad(x,y) if lift is None and name.startswith(TILT) else (0,0)
    INST[name].append([round(c,5) for c in (x,y,z+(Tn.H(x,y) if lift is None else lift),rz%(2*pi),*s)]+([round(c,3) for c in g] if .012<math.hypot(*g)<.5 else []))
FAN=(-.0885,.372)                                                              # 室外機扇葉轉軸：以機身寬度方向、高度計（掃描模型的座標）
def aircon(x,y,z,rz=0,s=1,lift=None):
    """室外機＋扇葉。扇葉是獨立物件，網頁端才能轉動"""
    lift=Tn.H(x,y) if lift is None else lift; put('Aircon',x,y,z,rz,s,lift); put('AirconFan',x+FAN[0]*s*cos(rz),y+FAN[0]*s*sin(rz),z+FAN[1]*s,rz,s,lift)
def rect(x0,x1,y0,y1,c=0):
    if not c: return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def off(P,d):
    out=[]; n=len(P)
    for i in range(n):
        a,b,c=(V(P[i-1]),V(P[i]),V(P[(i+1)%n])); e,f=(b-a).normalized(),(c-b).normalized(); n1,n2=V((e.y,-e.x)),V((f.y,-f.x)); h=(n1+n2).normalized(); p=b+h*d/h.dot(n1); out.append((p.x,p.y))
    return out
def sstep(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
def roof_face(M,P,sp=.23,r=.07,cap=True,seg=.30,m='roof_green'):
    """P=[簷左,簷右,脊右,脊左]。L0 每片筒瓦獨立成形並有瓦當，L1 整條半圓，L2 只留底面"""
    P=[V(p) for p in P]; F=P if (P[2]-P[3]).length>1e-4 else P[:3]; M.face(m,F)
    if S.Q==2: return
    e=(P[1]-P[0]).normalized(); n=e.cross(P[2]-P[1] if (P[2]-P[1]).length else P[3]-P[0]).normalized(); u=n.cross(e); W=(P[1]-P[0]).length
    q=[((p-P[0]).dot(e),(p-P[0]).dot(u)) for p in F]; k=max(1,int(W/sp)); N=(7,4)[S.Q]; H=[(cos(pi*j/N),sin(pi*j/N)) for j in range(N+1)]
    for i in range(k):
        x=(i+.5)*W/k; ts=[]
        for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
            if (ax-x)*(bx-x)<0: ts.append(ay+(by-ay)*(x-ax)/(bx-ax))
        if len(ts)<2 or max(ts)-min(ts)<.12: continue
        t0,t1=min(ts)-.05,max(ts); cu=(i*3%8)/8; f=lambda t,h,rr:P[0]+e*(x+h[0]*rr)+u*t+n*(h[1]*rr*1.15)
        if S.Q==1:
            for h,g in zip(H,H[1:]): M.face(m,[f(t0,g,r),f(t0,h,r),f(t1,h,r),f(t1,g,r)],[(cu,0),(cu+.12,0),(cu+.12,-(t1-t0)*.8),(cu,-(t1-t0)*.8)],True)
            if cap: M.face(m,[f(t0,h,r) for h in H],[(.3+h[0]*.05,.3+h[1]*.05) for h in H])
            continue
        c=max(1,round((t1-t0)/seg)); d=(t1-t0)/c
        for j in range(c):
            a,b=t0+j*d-.018,t0+(j+1)*d; ra,rb=r*1.07,r*.90; w=R(-.006,.006); v0=-((i*5+j)%4)*.25
            for z,(h,g) in enumerate(zip(H,H[1:])): u0,u1=cu+.12*z/N,cu+.12*(z+1)/N; M.face(m,[f(a+w,g,ra),f(a+w,h,ra),f(b,h,rb),f(b,g,rb)],[(u1,v0-.02),(u0,v0-.02),(u0,v0-.24),(u1,v0-.24)],True)
            if j: M.face(m,[f(a+w,h,ra) for h in H],[(cu+.06+h[0]*.05,.02+h[1]*.02) for h in H])
        if cap:
            C=[(cos(2*pi*j/14)*1.12,sin(2*pi*j/14)*1.02) for j in range(14)]; M.face(m,[f(t0-.03,h,r) for h in C],[(cu+.06+h[0]*.05,.1+h[1]*.04) for h in C])
            for h,g in zip(C,C[1:]+C[:1]): M.face(m,[f(t0-.03,g,r),f(t0-.03,h,r),f(t0+.02,h,r),f(t0+.02,g,r)],[(cu,0),(cu+.02,0),(cu+.02,.05),(cu,.05)],True)

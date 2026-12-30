"""文山高中校園與周邊街區的參數化建模 -> wunsan_gate.blend + build/*.glb + web/public/models/scene.json
用法: blender -b --factory-startup -P 2_build_scene.py [-- --render]
座標: +X 面對校門時的右側(西), -X 左側(東), +Y 校內(南), -Y 馬路(北), +Z 上；公尺；立柱正面 y=0
配置由空拍圖換算：以標準籃球場 28x15m 校正，約 0.24 m/px"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from lib_mesh import *; import lib_mesh; from lib_plants import make_plants; import lib_street as St, lib_campus as Cp, lib_school as Sc; import lib_east as Ea; import lib_road as Rd, lib_junior as Jr, lib_class as Cl, lib_row as Rw, lib_banyan as By, lib_ramp as Rp, lib_wires as Wr, lib_far as Fr, lib_hospital as Hp, lib_corner as Cn, lib_slope as Sl, lib_backgate as Bg, lib_court as Ct, lib_entry as En
T0=time.time(); scn=bpy.context.scene; load_font()

# ============ 材質 ============  scale = 每公尺重複次數
for n in ('tile_orange','brick_red','tile_pink','brick_bldg','tile_teal','paving'): mat(n,n+'.jpg',scale=.5)
mat('asphalt','asphalt.jpg',scale=.30); mat('granite_pink','granite_pink.jpg',scale=1); mat('granite_grey','granite_grey.jpg',scale=1)
mat('concrete','concrete.jpg',scale=.45); mat('concrete_dark','concrete_dark.jpg',scale=.45); mat('white_wall','white_wall.jpg',scale=.30); mat('beige','beige.jpg',scale=.30)
mat('soil','soil.jpg',scale=.42); mat('grass','grass.jpg',scale=.40); mat('bark','bark.jpg',scale=1); mat('bark_palm','bark_palm.jpg',scale=1); mat('roof_green','roof_green.jpg',scale=1); mat('solar','solar.jpg',scale=.5)
for n in ('leaf_terminalia','leaf_rain','leaf_shrub','leaf_palm','leaf_grass','leaf_litter','decals'): mat(n,n+'.png',rough=.7,cutout=True)
for n in ('ph_aircon','ph_manhole','ph_utilbox','banner_main','banner_multi','sign_visitor','flag_a','flag_b','nosmoke','posters'): mat(n,n+'.jpg',rough=.6)
mat('fan','ph_aircon.jpg',rough=.6)
mat('led','led.jpg',rough=.5,emit=1.0)
for n,c,r,m in (('gold',(.72,.42,.06),.34,.85),('bronze',(.25,.14,.04),.45,.6),('steel',(.52,.53,.53),.30,.95),('steel_dark',(.20,.21,.205),.5,.6),('white',(.66,.66,.64),.42,0),('ac_white',(.62,.61,.57),.55,0),('black',(.022,.022,.024),.5,0),
    ('yellow',(.72,.34,.02),.42,0),('red',(.55,.03,.03),.45,0),('cone',(.80,.11,.03),.55,0),('louvre',(.16,.09,.065),.6,0),('orange',(.50,.20,.09),.8,0),('picket',(.44,.27,.24),.65,0),('fin',(.27,.25,.23),.55,.3),
    ('paint_white',(.70,.70,.68),.75,0),('paint_yellow',(.66,.44,.07),.75,0),('paint_red',(.48,.09,.08),.75,0),('paint_green',(.13,.33,.28),.85,0),('paint_teal',(.085,.36,.42),.85,0),('paint_blue',(.045,.16,.42),.75,0),('court_green',(.10,.24,.12),.8,0),('court_blue',(.10,.24,.33),.8,0),('court_red',(.37,.080,.050),.85,0),('court_teal',(.012,.150,.165),.8,0),('court_sea',(.055,.140,.150),.85,0),('court_clay',(.36,.038,.030),.88,0),('court_yellow',(.42,.27,.105),.85,0),
    ('curtain',(.62,.62,.56),.95,0),('leaf_stem',(.16,.22,.08),.7,0),('win_dark',(.045,.06,.068),.06,0),('win_lit',(.05,.066,.072),.06,0),('lamp',(.9,.88,.8),.3,0),('paper',(.78,.77,.72),.8,0),('roof_red',(.30,.17,.15),.75,0),('green_box',(.06,.20,.11),.5,0)): mat(n,color=c,rough=r,metal=m)
mat('glass',color=(.10,.14,.15),rough=.04,alpha=.32)
St.materials(); Ea.materials(); Cp.materials(); Rd.materials(); Jr.materials(); Cl.materials(); Rw.materials(); Fr.materials(); Hp.materials(); Cn.materials(); Sl.materials(); Bg.materials(); Ct.materials(); En.materials(); By.materials(); make_flat(); Q=lambda:S.Q
def gz(y): return 0                      # 平面設計圖的地面；實際高低由 lib_terrain.H 疊上去（Mesh 的 lift、put 自動貼地）
G0=Tn.GATE; LV={k:v-(.15 if k=='main' else 0 if k in ('garage','white','ward') else .9) for k,v in Tn.LEVEL.items()}      # 校門地坪、各棟建築的 ±0

# ============ 立柱 ============
CX=5.65
def cctv(M,x,y,z,dx,dy):
    if Q()==2: return
    d=V((dx,dy,-.25)).normalized(); p=V((x,y,z)); M.box('white',x-.05,x+.05,y-.05,y+.05,z-.12,z); q=p+d*.1+V((0,0,.06)); M.tube('white',[q-d*.05,q+d*.24],.055,12); M.tube('white',[q+d*.20+V((0,0,.012)),q+d*.30+V((0,0,.012))],.062,12); M.tube('black',[q+d*.235,q+d*.245],.045,12); M.tube('black',[p+V((0,0,-.1)),p+V((0,.05,-.25)),p+V((0,.07,-.5))],.007,5)
def pillar(M):
    B=rect(4.35,6.95,0,2.6,.32)
    M.stack('granite_pink',[(B,-.05),(B,2.02)])
    if Q()==0:                                                  # 基座石板分割線
        for z in (.68,1.35):
            M.stack('black',[(off(B,.003),z),(off(B,.003),z+.006)],False)
    M.stack('granite_grey',[(off(B,.02),2.02),(off(B,.10),2.08),(off(B,.10),2.28),(off(B,.05),2.30),(off(B,.05),2.46),(off(B,-.05),2.52)])
    M.quad('black',(4.345,1.75,.02),(4.345,.85,.02),(4.345,.85,1.78),(4.345,1.75,1.78))
    z=2.5; segs=[('brick_red',.42),('tile_pink',.09),('brick_red',.42),('tile_pink',.09),('brick_red',.42),('tile_pink',.09),('brick_red',.10),('tile_pink',3.82)]
    for m,h in segs: M.box(m,4.55,5.10,.2,2.4,z,z+h,'td'); M.box(m,6.20,6.75,.2,2.4,z,z+h,'td'); z+=h
    TOP=z
    for y0,y1,yy in ((.27,.3,.262),(2.3,2.33,2.338)):
        M.box('granite_pink',5.12,6.18,y0,y1,2.505,TOP-.005)
        for x in (5.10,6.09): M.box('granite_grey',x,x+.11,min(y0,yy)-.012,y1+.01,2.5,TOP)
        for i in range(1,6): M.box('granite_grey',5.21,6.09,*((yy,y1-.004) if yy<y0 else (y0+.004,yy)),2.5+i*.9,2.512+i*.9)
    P=rect(4.55,6.75,.2,2.4)
    M.stack('concrete',[(off(P,.02),TOP),(off(P,.07),TOP+.05),(off(P,.07),TOP+.14),(off(P,.12),TOP+.16),(off(P,.20),TOP+.185),(off(P,.26),TOP+.22),(off(P,.26),TOP+.36),(off(P,.16),TOP+.42),(off(P,-.05),TOP+.44)])
    N=rect(4.62,6.68,.27,2.33); NZ=TOP+.42; M.stack('tile_pink',[(N,NZ),(N,NZ+.62)]); ns=(40,20,10)[Q()]
    for a,b in zip(N,N[1:]+N[:1]):      # 圓形氣窗
        L=M.edge(a,b); c=L/2; M.box('granite_grey',c-.36,c+.36,-.03,0,NZ,NZ+.615,'b'); ring=lambda r,y:[(c+r*cos(2*pi*i/ns),y,NZ+.31+r*sin(2*pi*i/ns)) for i in range(ns)]
        M.tube('concrete_dark',ring(.2,-.04)+ring(.2,-.04)[:1],.04,8,cap=False); M.face('black',ring(.19,-.032))
        if Q()==0:
            for k in range(5): z=NZ+.17+k*.07; w=math.sqrt(max(.001,.18**2-(z-NZ-.31)**2)); M.box('concrete_dark',c-w,c+w,-.05,-.03,z-.006,z+.012)
    M.X=Matrix(); Z=NZ+.6
    M.stack('concrete',[(off(N,.0),Z),(off(N,.12),Z+.05),(off(N,.12),Z+.16),(off(N,.22),Z+.19),(off(N,.34),Z+.225),(off(N,.42),Z+.26),(off(N,.42),Z+.38),(off(N,.52),Z+.42),(off(N,.52),Z+.56),(off(N,.1),Z+.62)])
    for x in (5.18,6.12): M.tube('black',[(x,.1,2.52),(x,.02,2.62),(x+(CX-x)*.1,-.02,2.76)],.05,10); M.box('black',x-.04,x+.04,.06,.14,2.44,2.54)
    cctv(M,4.62,.12,2.85,-.6,-.8)
lods('Pillar',pillar,'Gate_Pillar',.012,2,lift=G0)
def ptext(M):
    e=(.022,.02,.0)[Q()]
    for i,ch in enumerate('高雄市立文山高級中學'): M.text('gold',ch,.40,(CX+.02,.225,7.66-i*.365),'kai',e)
    for ch,z in zip('縣長楊秋興題',(4.12,3.92,3.62,3.42,3.22,2.78)): M.text('gold',ch,.21,(CX-.16,.24,z),'kai',e*.6)
    M.box('red',CX-.25,CX-.07,.235,.262,2.90,3.09); M.text('gold','楊',.13,(CX-.16,.23,2.995),'kai',.0)
    M.text('gold','Wun - Shan',.27,(4.78,-.014,1.60),'serif',.012,'LEFT'); M.text('gold','Senior High School',.235,(4.92,-.014,1.33),'serif',.012,'LEFT')
    if Q()==2: return
    M.text('gold','高雄市鳳山區文衡路51號',.165,(4.80,-.012,1.12),'kai',.01*(Q()==0),'LEFT'); M.text('bronze','No.51, Wunheng Rd., Fongshan District',.092,(4.80,-.008,.96),'serif',.008,'LEFT')
lods('PillarText',ptext,'Gate_Pillar',0,lift=G0)

# ============ 側門 ============
BW=3.0
def leaf(M,w=(BW-.06)/2,h=1.72):
    for z in (.10,.80,1.16,h-.05): M.box('steel',0,w,-.025,.025,z,z+.05)
    for x in (0,w-.05): M.box('steel',x,x+.05,-.03,.03,.08,h)
    M.box('steel',.05,w-.05,-.008,.008,.85,1.16); n=round((w-.1)/.125)
    for i in range(1,n): x=.05+(w-.1)*i/n; M.box('steel',x-.016,x+.016,-.016,.016,.15,.80,'td'); M.box('steel',x-.016,x+.016,-.016,.016,1.21,h-.05,'td')
    if Q()<2:
        for s in (-1,1): M.tube('steel',[(w-.1,s*.02,.90),(w-.1,s*.075,.915),(w-.1,s*.09,.95),(w-.1,s*.09,1.17),(w-.1,s*.075,1.205),(w-.1,s*.02,1.22)],.013,8)
        for z in (.30,1.45): M.cyl('steel_dark',-.012,0,z,z+.14,.018,seg=10)
        M.tube('steel',[(w-.03,-.045,.05),(w-.03,-.045,.55),(w-.06,-.06,.58)],.010,6); M.box('steel_dark',w-.05,w-.01,-.05,-.02,.30,.36)
proto('GateLeaf',leaf,.004)
SIDE=[]
def side_gate(name,x0,bays,y,start_pier,extra=None):
    PW=.42; x=x0; piers=[]; spans=[]
    if start_pier: piers.append(x); x+=PW
    for i in range(bays):
        spans.append(x)
        for k in (0,1): SIDE.append(dict(name=f'{name}_{i}_{k}',x=x+.03 if k==0 else x+BW-.03,y=y+.95,r=0 if k==0 else pi))
        x+=BW; piers.append(x); x+=PW
    def fn(M):
        z0,z1=2.28,2.55
        for g in spans:
            M.box('white_wall',g-.01,g+BW+.01,y+.02,y+1.98,z0+.02,z1); M.box('concrete_dark',g,g+BW,y-.10,y+.03,2.28,2.53); M.box('concrete_dark',g,g+BW,y+1.97,y+2.1,2.28,2.53)
            for a,b in (((g,y-.06,z1),(g+BW,y-.06,z1)),((g+BW,y+2.06,z1),(g,y+2.06,z1))): roof_face(M,[a,b,(b[0],y+1,3.08),(a[0],y+1,3.08)],.27,.078,seg=.29)
            M.box('concrete_dark',g+.012,g+BW-.012,y+.9,y+1.1,3.0,3.12); nr=(9,1,1)[Q()]
            for k in range(nr): w=BW/nr; M.tube('roof_green',[(g+k*w,y+1,3.13),(g+k*w+w*1.02,y+1,3.13)],.112,12,.100)
        for p in piers:
            M.box('tile_orange',p,p+PW,y+.1,y+1.9,-.1,1.02,'t'); M.box('tile_orange',p,p+PW,y+.1,y+1.9,1.15,2.3,'d'); M.box('concrete_dark',p-.014,p+PW+.014,y+.085,y+1.915,1.02,1.15)
            a,b,c=p-.04,p+PW+.04,p+PW/2; M.box('concrete_dark',a,b,y-.05,y+2.05,2.28,2.62)
            for s,e in ((y-.16,y+1),(y+2.16,y+1)):
                M.face('concrete_dark',[(a,s,2.66),(b,s,2.66),(b,e,3.24),(a,e,3.24)][::1 if s<e else -1])
                for q in (a,b): M.face('concrete_dark',[(q,s,2.5),(q,e,2.6),(q,e,3.24),(q,s,2.66)])
                for q in (a+.09,b-.09):
                    nr=(5,1,1)[Q()]
                    for k in range(nr): t0,t1=k/nr,(k+1.03)/nr; M.tube('roof_green',[(q,mix(s,e,t0),mix(2.72,3.28,t0)),(q,mix(s,e,t1),mix(2.72,3.28,t1))],.082,10,.072)
            for s in (y-.30,y+2.0): M.box('concrete',a-.03,b+.03,s,s+.30,2.42,2.80); M.box('concrete_dark',a-.06,b+.06,s-.03,s+.33,2.74,2.82)
            O=lambda r:rect(c-r,c+r,y+1-r,y+1+r,r*.55); M.stack('concrete_dark',[(O(.15),3.2),(O(.15),3.32),(O(.27),3.42),(O(.27),3.66),(O(.19),3.70)]); q=O(.34)
            for i in range(8): a1,b1=q[i],q[(i+1)%8]; roof_face(M,[(*a1,3.68),(*b1,3.68),(c,y+1,3.92),(c,y+1,3.92)],.13,.035,seg=.18)
            if Q()<2: M.tube('concrete_dark',[(c,y+1,3.88),(c,y+1,3.95),(c,y+1,4.02)],.05,10,rs=[.05,.065,.012])
        if extra: extra(M)
    lods(name,fn,'Side_Gates',.008,lift=G0)
def exR(M):
    M.quad('nosmoke',(7.55,1.262,.88),(7.76,1.262,.88),(7.76,1.262,1.14),(7.55,1.262,1.14)); M.quad('paper',(12.0,1.262,.90),(12.2,1.262,.90),(12.2,1.262,1.12),(12.0,1.262,1.12))
def exL(M):
    for x in (-13.4,-12.0): M.tube('steel',[(x,.7,0),(x,.7,.42),(x+.03,.7,.49),(x+.1,.7,.52),(x+.9,.7,.52),(x+.97,.7,.49),(x+1,.7,.42),(x+1,.7,0)],.025,12)
side_gate('SideGate_R',6.95,2,.35,False,exR); side_gate('SideGate_L',-17.96,2,1.6,True,exL)

# ============ 掃描物件原型 ============
def split_fan(o):
    """把室外機的四片扇葉與輪轂從機身拆出來，做成原點在轉軸上的 AirconFan；L0 多細分一級讓葉緣與輪轂圓滑"""
    me=o.data; far=lambda v:math.hypot(v.co.x-FAN[0],v.co.z-FAN[1]); hit={v.index for v in me.vertices if far(v)<.1895 and -.0645<v.co.y<.0135}; b=bmesh.new(); b.from_mesh(me)
    blade=[f for f in b.faces if all(v.index in hit for v in f.verts)]; assert sum(len(f.verts)-2 for f in blade)==456,'掃描模型變了，扇葉的選取範圍要重新量'
    keep=set(blade); c=b.copy(); c.faces.ensure_lookup_table(); idx={f.index for f in keep}; bmesh.ops.delete(c,geom=[f for f in c.faces if f.index not in idx],context='FACES'); bmesh.ops.remove_doubles(c,verts=c.verts,dist=1e-5); fan=bpy.data.meshes.new('fan'); c.to_mesh(fan); c.free(); fan.transform(Matrix.Translation((-FAN[0],0,-FAN[1])))
    bmesh.ops.delete(b,geom=blade,context='FACES'); b.to_mesh(me); b.free(); f=bpy.data.objects.new('fan',fan); scn.collection.objects.link(f); [setattr(p,'use_smooth',True) for p in fan.polygons]
    def fn(M):
        d=None
        if Q()==0: d=f.modifiers.new('s','SUBSURF'); d.levels=1; d.boundary_smooth='PRESERVE_CORNERS'
        if Q()==2: d=f.modifiers.new('d','DECIMATE'); d.ratio=.22
        q=bpy.data.meshes.new_from_object(f.evaluated_get(bpy.context.evaluated_depsgraph_get())); f.modifiers.clear(); M.add(q,Matrix(),'fan'); bpy.data.meshes.remove(q)
    proto('AirconFan',fn,0); bpy.data.objects.remove(f)
def unstack(o):
    """掃描的室外機有幾個零件（底盤、前罩、背板、側蓋、腳座）和機身共面會閃爍，各往外或往內挪約 5 mm（縮小到 0.7 倍後仍有 3 mm）"""
    P=o.data.polygons; V_=o.data.vertices; ids={}; at=[ids.setdefault(tuple(round(c,4) for c in v.co),len(ids)) for v in V_]; up=list(range(len(ids)))
    def root(i):
        while up[i]!=i: up[i]=up[up[i]]; i=up[i]
        return i
    for p in P:
        for v in p.vertices[1:]: up[root(at[v])]=root(at[p.vertices[0]])
    G={}; [G.setdefault(root(at[v.index]),[]).append(v) for v in V_]; near=lambda a,b: all(abs(x-y)<.004 for x,y in zip(a,b)); done=0
    for g in G.values():
        lo,hi=([f(v.co[i] for v in g) for i in range(3)] for f in (min,max)); k=next((k for k,(a,b) in enumerate((((-.376,-.106,.114),(.376,.096,.143)),((-.377,-.115,.123),(.377,.035,.586)),((-.322,.094,.148),(.21,.094,.563)),((.375,-.067,.422),(.402,.05,.585)),((-.374,-.068,.126),(.253,.091,.588)),((.24,-.158,0),(.275,.201,.097)),((-.275,-.158,0),(-.24,.201,.097)))) if near(lo,a) and near(hi,b)),None)
        if k is None: continue
        done+=1
        for v in g:
            c=v.co
            if k==0: c.x*=.987; c.y=-.005+(c.y+.005)*.95
            elif k==1: c.x*=1.012; c.y-=.004*(c.y<-.1)
            elif k==2: c.y+=.006
            elif k==3: c.x+=.009
            elif k==4: c.x=-.06+(c.x+.06)*.97; c.y-=.009
            else: m=.2575 if k==5 else -.2575; c.x=m+(c.x-m)*.88
    assert done==7,'掃描模型變了，共面的零件要重新量'
def scanned(name,folder,m,pick,scale=1,fix=Matrix(),dec=(1,.35,.12)):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{HERE}/assets/{folder}/{folder}.gltf'); new=[o for o in bpy.data.objects if o not in old]; parts=[o for o in new if o.type=='MESH' and pick(o.name)]
    if name=='Aircon': split_fan(parts[0]); unstack(parts[0])
    def fn(M):
        for o in parts:
            d=o.modifiers.new('d','DECIMATE'); d.ratio=dec[Q()]; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(d); M.add(me,fix@Matrix.Scale(scale,4)@(o.matrix_world if len(parts)>1 else Matrix(o.matrix_world.to_3x3().to_4x4())),m); bpy.data.meshes.remove(me)
    bpy.context.view_layer.update(); proto(name,fn,0)
    for o in new: bpy.data.objects.remove(o)
scanned('Aircon','exterior_aircon_unit','ph_aircon',lambda n:'rusted' not in n); scanned('Manhole','water_manhole_cover','ph_manhole',lambda n:True); scanned('UtilBox','utility_box_01','ph_utilbox',lambda n:True)
def box_of(n): me=PROTO[n+'__L0'].data; X=[v.co for v in me.vertices]; return [round(min(c[i] for c in X),2) for i in range(3)],[round(max(c[i] for c in X),2) for i in range(3)]
print('SCAN',{n:box_of(n) for n in ('Aircon','Manhole','UtilBox')})

# ============ 警衛室 ============
G=[(-9.7,-.3),(-6.3,-.3),(-4.9,1.1),(-4.9,3.7),(-5.9,4.7),(-10.1,4.7),(-11.1,3.7),(-11.1,1.1)]; WI=(0,1,3,7)
def curtain(M,x0,x1,y,z0,z1):
    n=(int((x1-x0)/.03),int((x1-x0)/.09),1)[Q()]; n=max(1,n); P=[(mix(x0,x1,i/n),y+.018*sin(i*(1.55 if Q()==0 else 2.2)+x0*7)) for i in range(n+1)]
    for a,b in zip(P,P[1:]): M.face('curtain',[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],smooth=True)
def guard(M):
    M.stack('tile_orange',[(G,-.1),(G,1.27)],False); M.stack('granite_grey',[(off(G,.02),1.25),(off(G,.14),1.30),(off(G,.14),1.43),(off(G,.0),1.47)])
    M.stack('granite_grey',[(off(G,.0),3.12),(off(G,.10),3.16),(off(G,.10),3.30),(off(G,.0),3.34)]); M.stack('tile_orange',[(G,3.3),(G,4.02)],False)
    M.stack('concrete',[(off(G,.02),3.98),(off(G,.12),4.02),(off(G,.42),4.18),(off(G,.42),4.24)],False); M.stack('concrete_dark',[(off(G,.50),4.24),(off(G,.52),4.30),(off(G,.52),4.56),(off(G,.47),4.60),(off(G,.40),4.60)])
    E_=off(G,.36); AP=(-8,2.2,6.05)
    for i in range(8):
        a,b=E_[i],E_[(i+1)%8]; roof_face(M,[(*a,4.62),(*b,4.62),AP,AP],.25,.072,seg=.28); nr=(11,1,1)[Q()]; p0,p1=V((*a,4.70)),V(AP)
        for k in range(nr): M.tube('roof_green',[p0.lerp(p1,k/nr),p0.lerp(p1,(k+1.04)/nr)],.105,10,.092)
    M.stack('concrete_dark',[(rect(-8.2,-7.8,2.0,2.4,.1),5.95),(rect(-8.2,-7.8,2.0,2.4,.1),6.1),(rect(-8.08,-7.92,2.12,2.28,.05),6.3)])
    for i in range(8):
        a,b=G[i],G[(i+1)%8]; L=M.edge(a,b)
        if i in WI:
            M.box('white',0,L,-.03,.09,1.45,1.52); M.box('white',0,L,-.03,.09,3.06,3.14); M.box('white',0,L,-.015,.075,2.52,2.60); n=4 if i==0 else 2
            for k in range(n+1): w=.09 if k in (0,n) or (n==4 and k==2) else .05; x=min(max(L*k/n-w/2,0),L-w); M.box('white',x,x+w,-.03,.09,1.5,3.1)
            for k in range(n):
                x0,x1=L*k/n+.045,L*(k+1)/n-.045; y=.03 if k%2 else .055
                for z0,z1 in ((1.52,2.52),(2.60,3.06)):
                    M.face('glass',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
                    if Q()==0:                                  # 推拉窗的內框
                        for q0,q1,w0,w1 in ((x0,x1,z0,z0+.035),(x0,x1,z1-.035,z1),(x0,x0+.035,z0,z1),(x1-.035,x1,z0,z1)): M.box('white',q0,q1,y-.012,y+.012,w0,w1)
                if Q()==0: M.box('steel',x1-.06,x1-.045,y-.022,y-.01,1.95,2.08)
                if R(0,1)<.72: curtain(M,x0,x1,.14,2.62 if R(0,1)<.5 else 2.15,3.08)
        elif i==2:
            M.box('tile_orange',0,1.05,0,.15,1.4,3.2); M.box('tile_orange',1.95,L,0,.15,1.4,3.2); M.box('tile_orange',1.05,1.95,0,.15,2.2,3.2)
            for x in (1.0,1.90): M.box('white',x,x+.08,-.17,.02,.02,2.24)
            M.box('white',1.0,1.98,-.17,.02,2.16,2.24); M.box('ac_white',1.08,1.90,-.13,-.085,.05,2.16)
            if Q()<2:
                for z0,z1 in ((.22,.98),): M.box('ac_white',1.20,1.78,-.14,-.12,z0,z1)
                for z in (.35,1.1,1.85): M.box('steel_dark',1.885,1.915,-.16,-.12,z,z+.11)
                M.cyl('steel',1.16,-.16,1.02,1.045,.028,seg=12); M.tube('steel',[(1.16,-.13,1.03),(1.16,-.185,1.03),(1.27,-.185,1.03)],.010,8)
            M.box('glass',1.25,1.73,-.145,-.13,1.35,1.95,'b'); M.box('granite_grey',.95,2.05,-.42,0,-.05,.10)
            M.box('steel_dark',2.05,2.6,-.42,-.0,1.62,2.35); M.box('black',2.10,2.55,-.43,-.41,1.70,2.28)
            M.box('concrete',.05,1.5,-.52,0,2.32,2.40)
        else: M.box('tile_orange',0,L,0,.15,1.4,3.2,'lr')
        if i==0:
            M.quad('banner_main',(.02,-.045,3.37),(L-.02,-.045,3.37),(L-.02,-.045,3.97),(.02,-.045,3.97)); M.box('black',.10,1.98,-.34,-.16,1.42,2.98); M.quad('led',(.14,-.345,1.46),(1.94,-.345,1.46),(1.94,-.345,2.94),(.14,-.345,2.94))
            if Q()<2:
                for x in (.3,1.0,1.75): M.tube('black',[(x,-.16,2.9),(x,-.02,3.2)],.014,6); M.box('black',x-.02,x+.02,-.17,.0,1.44,1.48)
        if i==1:
            M.quad('banner_multi',(.02,-.045,3.37),(1.5,-.045,3.37),(1.5,-.045,3.97),(.02,-.045,3.97)); M.quad('sign_visitor',(L-.22,-.035,1.55),(L-.06,-.035,1.55),(L-.06,-.035,2.35),(L-.22,-.035,2.35)); M.quad('nosmoke',(L*.5+.12,.022,1.6),(L*.5+.42,.022,1.6),(L*.5+.42,.022,1.98),(L*.5+.12,.022,1.98))
            if Q()<2:
                for q,z,w,h,m in ((.60,2.05,.24,.32,'orange'),(.20,1.62,.20,.27,'paper'),(.62,1.60,.21,.29,'paper'),(.34,2.02,.19,.26,'paper')): M.quad(m,(L*.5+q-.1,.024,z),(L*.5+q-.1+w,.024,z),(L*.5+q-.1+w,.024,z+h),(L*.5+q-.1,.024,z+h))
        if i==2 and Q()<2:                                       # 明管電線、接線盒、投射燈
            M.tube('black',[(.02,-.012,3.1),(.02,-.012,.05)],.011,6); M.tube('black',[(.07,-.012,3.1),(.07,-.012,1.55),(.30,-.012,1.52),(.30,-.012,.4)],.008,6); M.box('ac_white',.10,.32,-.09,0,1.95,2.18); M.box('white',.18,.28,-.05,0,2.25,2.42); M.box('black',.02,.26,-.16,-.02,2.95,3.08)
        M.X=Matrix()
    M.face('concrete',[(*p,.12) for p in off(G,-.05)])
    M.face('white_wall',[(*p,3.10) for p in reversed(off(G,-.05))])
    M.box('curtain',-9.6,-6.4,.35,1.0,.95,1.0); M.box('ac_white',-9.55,-6.45,.45,.95,.12,.95); M.box('black',-8.6,-8.0,.55,.59,1.12,1.50); M.box('black',-8.36,-8.24,.52,.66,1.0,1.12); M.box('steel_dark',-10.2,-8.8,3.9,4.5,.12,2.2)
    if Q()==0: M.box('paper',-7.6,-7.3,.5,.72,1.0,1.06); M.box('red',-9.2,-9.05,.55,.7,1.0,1.18); M.box('black',-8.55,-8.15,.42,.56,1.0,1.03); M.cyl('black',-8.3,1.5,.12,.55,.03,seg=8); M.box('black',-8.55,-8.05,1.3,1.75,.55,.63); M.box('black',-8.52,-8.08,1.72,1.78,.65,1.15)
    cctv(M,-4.86,1.25,3.0,.5,-.8); M.box('lamp',-8.6,-7.4,1.9,2.1,3.02,3.08); M.cyl('concrete',-4.82,1.0,0,3.1,.03,seg=8)
lods('GuardHouse',guard,'Guard_House',.008,2,lift=G0)
aircon(-4.62,1.72,2.42,pi/2,.78,G0); aircon(-4.62,2.35,2.42,pi/2,.70,G0)
def barrier(M):
    M.box('yellow',-4.78,-4.40,-.42,-.06,.02,1.14); M.stack('yellow',[(rect(-4.78,-4.40,-.42,-.06),1.14),(rect(-4.72,-4.46,-.36,-.12),1.2)]); M.box('concrete',-4.86,-4.32,-.50,.02,-.05,.03); M.box('white',-4.68,-4.5,-.424,-.42,.72,.95); M.tube('black',[(-4.59,-.42,1.0),(-4.59,-.47,1.0)],.055,16); M.box('steel_dark',-4.70,-4.48,-.424,-.42,.12,.30)
lods('BarrierBox',barrier,'Guard_House',.018,3,lift=G0)
M=Mesh('Boom_Arm','Guard_House',G0)
for i in range(12): M.box('white' if i%2==0 else 'red',-4.65,-4.53,-.50,-.46,1.0+i*.32,1.32+i*.32,'' if i in (0,11) else 'td')
M.done((-4.59,-.48,1.0+G0),.008)

# ============ 伸縮門 (網頁端以同樣公式做動畫) ============
SG=dict(n=26,x=4.62,y=1.3,w=.24,L=.52,span=5.2); d=SG['span']/SG['n']
def arch(M):
    h,w=1.45,SG['w']; ns=(14,8,4)[Q()]; M.tube('steel',[(0,-w,.09),(0,-w,h)]+[(0,-w*cos(pi*i/ns),h+w*sin(pi*i/ns)) for i in range(1,ns)]+[(0,w,h),(0,w,.09)],.022,8)
    for y in (-w,w):
        M.box('steel_dark',-.03,.03,y-.022,y+.022,.07,.12)
        if Q()<2: M.tube('black',[(0,y-.013,.045),(0,y+.013,.045)],.045,12)
        if Q()==0:
            for z in (.23,.46,.69,.79,1.02,1.25): M.tube('steel_dark',[(0,y-.034,z),(0,y+.034,z)],.010,6)
    if Q()<2:
        for z in (.46,1.02): M.tube('steel',[(0,-w,z),(0,w,z)],.009,6)
proto('SG_Arch',arch,.002)
def brace(M):
    M.box('steel',-.011,.011,-.004,.004,-SG['L']/2,SG['L']/2)
    if Q()==0: M.tube('steel_dark',[(0,-.010,0),(0,.010,0)],.009,6)
proto('SG_Brace',brace,.002,levels=2)
hx=SG['x']-SG['span']-.16
def sg_head(M):
    q=Q(); M.stack('steel',[(rect(hx-.14,hx+.10,1.02,1.58,.02),.08),(rect(hx-.14,hx+.10,1.02,1.58,.02),.62)]); M.box('steel',hx-.14,hx-.09,1.02,1.58,.6,1.62); M.box('steel_dark',hx-.12,hx+.10,1.04,1.56,1.40,1.60); M.cyl('black',hx,1.3,1.58,1.62,.075,seg=20); M.cyl('red',hx,1.3,1.62,1.78,.06,.052,20); M.box('steel_dark',hx-.10,hx+.06,1.016,1.022,.12,.20)
    M.quad('nosmoke',(hx-.13,1.012,.24),(hx+.09,1.012,.24),(hx+.09,1.012,.56),(hx-.13,1.012,.56))
    for y in (1.08,1.52): M.tube('black',[(hx-.02,y-.03,.06),(hx-.02,y+.03,.06)],.06,16)
lods('SG_Head',sg_head,'Stretch_Gate',.008,2,origin=(hx,1.3,G0),lift=G0)
M=Mesh('SG_Rail','Stretch_Gate',G0); M.box('steel_dark',-4.85,4.4,1.05,1.09,0,.012); M.box('steel_dark',-4.85,4.4,1.51,1.55,0,.012); M.done()

# ============ 地面 ============
r=3.0; X0=7.0; Y0=-10.5; arc=lambda cx,cy,r,a0,a1,n=12:[(cx+r*cos(radians(a0+(a1-a0)*i/n)),cy+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
M=Mesh('Ground','Ground',Tn.H,'xy')
def sheet(M,m,x0,x1,y0,y1,dz=0,nx=1,slope=True):
    ys=sorted(set([y0,y1]+[y for y in range(5,42,3) if y0<y<y1])) if slope else [y0,y1]
    for a,b in zip(ys,ys[1:]): M.face(m,[(x0,a,gz(a)+dz),(x1,a,gz(a)+dz),(x1,b,gz(b)+dz),(x0,b,gz(b)+dz)],smooth=True)
sheet(M,'asphalt',-300,300,-27,6,slope=False); sheet(M,'grass',-300,300,6,400,-.02); sheet(M,'grass',-300,300,-400,-27,-.03,slope=False)
sheet(M,'asphalt',-13.2,14,6,27,.012); sheet(M,'asphalt',-16.2,17.8,27,60,.012); sheet(M,'asphalt',2,12,60,101,.012); sheet(M,'concrete',-14,3.5,60,70.5,.02)
sheet(M,'asphalt',-6,5,-169,-27,.004,slope=False); sheet(M,'asphalt',5,79,-37.4,-31,.004,slope=False)       # 對面往北的路、側車道
sheet(M,'asphalt',-300,300,-185,-169,.004,slope=False)                                                       # 大埤路，兩個路口轉角半徑 9m
for c,s in (((5,-169),1),((-6,-169),-1)):
    q=[(c[0]+s*9-s*9*cos(radians(a)),c[1]+9-9*sin(radians(a)),.004) for a in range(0,91,9)]
    for a,b in zip(q,q[1:]): M.face('asphalt',[(*c,.004),b,a] if s>0 else [(*c,.004),a,b])
def strip_y(M,m,ys,xl,xr,dz,curb='concrete'):
    for a,b in zip(ys,ys[1:]):
        za,zb=gz(a)+dz,gz(b)+dz; A,B_,C,D=(xl(a),a,za),(xr(a),a,za),(xr(b),b,zb),(xl(b),b,zb); M.face(m,[A,B_,C,D],smooth=True)
        for p,q,s in ((A,D,-1),(B_,C,1)): M.face(curb,[p,q,(q[0],q[1],q[2]-dz-.05),(p[0],p[1],p[2]-dz-.05)][::s])
    for y,s in ((ys[0],1),(ys[-1],-1)): M.face(curb,[(xl(y),y,gz(y)-.05),(xr(y),y,gz(y)-.05),(xr(y),y,gz(y)+dz),(xl(y),y,gz(y)+dz)][::s])
def curb(M,path,m='granite_grey',w=.16,h=.16,z=gz):
    P=[V(p) for p in path]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        L=(b-a).length; k=max(1,round(L/1.0)) if L<140 else 40
        for j in range(k):                                       # 每 1m 一塊緣石，留縫
            a1,b1=a.lerp(b,j/k),a.lerp(b,(j+1)/k); e=(b1-a1).normalized(); n=V((-e.y,e.x))*w/2; g=e*(.004 if L>1.2 else -.01); a2,b2=a1+g,b1-g; c=[a2-n,b2-n,b2+n,a2+n]; dz=R(-.004,.004); t=[p+(V((0,0))) for p in c]; hh=h+dz; s=.018; tn=n.normalized()*s
            T=[c[0]+tn,c[1]+tn,c[2]-tn,c[3]-tn]
            for p,q in ((0,1),(1,2),(2,3),(3,0)): M.face(m,[(*c[p],z(c[p].y)-.05),(*c[q],z(c[q].y)-.05),(*c[q],z(c[q].y)+hh-s),(*c[p],z(c[p].y)+hh-s)]); M.face(m,[(*c[p],z(c[p].y)+hh-s),(*c[q],z(c[q].y)+hh-s),(*T[q],z(c[q].y)+hh),(*T[p],z(c[p].y)+hh)])
            M.face(m,[(*p,z(p.y)+hh) for p in T])
crn=arc(X0+r,Y0+r,r,180,270); yy=[p[1] for p in reversed(crn)]+[-4,0,.4]; xl=lambda y: X0 if y>=Y0+r else X0+r-math.sqrt(max(0,r*r-(Y0+r-y)**2)); xr=lambda y: -20 if y>=Y0+r else -20-r+math.sqrt(max(0,r*r-(Y0+r-y)**2))
strip_y(M,'paving',yy,xl,lambda y:243,.10); curb(M,[(X0,.0)]+crn+[(120,Y0)],'concrete',.2,.14); strip_y(M,'concrete',[.4,6],lambda y:7.0,lambda y:13.8,.02)
strip_y(M,'paving',[p[1] for p in reversed(crn)]+[-3],lambda y:Ea.APRON,xr,.10); curb(M,[(Ea.APRON,Y0)]+arc(-20-r,Y0+r,r,-90,0,12)+[(-20,-3)],'concrete',.2,.14)
sheet(M,'asphalt',-78.4,Ea.APRON-.1,-10.0,-3.0,.012,slope=False); sheet(M,'concrete',-86.2,-75.0,-9.9,-3.4,.075,slope=False); sheet(M,'asphalt',-86.0,-79.6,-3.4,150,.09)          # YouBike 站前的柏油空地；後門內的水泥地與上坡車道
strip_y(M,'concrete',[-2.6,2],lambda y:-19.8,lambda y:-11.6,.02)
bl=lambda y: 4.9+(max(0,y-20)**2)*.35; br=lambda y: -5.0-(max(0,y-20)**2)*.35
strip_y(M,'soil',[6,9,12,15,18,20,22,24],bl,lambda y:60,.08); curb(M,[(13.8,6),(4.9,6)]+[(bl(y),y) for y in (9,12,15,18,20,21,22,23,24)])
strip_y(M,'soil',[7,9,12,15,18,20,22,24],lambda y:-11.2,br,.08); curb(M,[(-11.2,24),(-11.2,7),(-5.0,7)]+[(br(y),y) for y in (9,12,15,18,20,21,22,23,24)])
strip_y(M,'concrete',[2,7,12,24],lambda y:-18.5,lambda y:-11.3,.02); strip_y(M,'soil',[-3,0,3,6],lambda y:14.2,lambda y:200,.09)
strip_y(M,'soil',[5.6,10.2],lambda y:-90,lambda y:-53,.06); strip_y(M,'soil',[2.4,5.9],lambda y:-52.8,lambda y:-28.3,.06)      # 宿舍北牆前的種植帶
# 對街東側：人行道、矮牆、樹林
Cn.ground_ne(M,strip_y,curb)                                                                                 # 轉角、矮牆、樹穴見 lib_corner.py
for x0,x1 in ((5,79),(-9.2,-6)): sheet(M,'asphalt',x0,x1,-31,-27,-.002,slope=False)                             # 路口轉角的柏油，避免露出底下的草地
# 對街西側：綠底自行車道、植樹帶、側車道圍籬
M.face('paint_green',[(6.4,-29.6,.012),(78,-29.6,.012),(78,-26.9,.012),(6.4,-26.9,.012)]); strip_y(M,'soil',[-31.2,-29.7],lambda y:9.7,lambda y:78,.10);
for s,x in ((1,14),(-1,-15)):                                                                                # 大埤路人行道
    strip_y(M,'paving',[-169,-165],lambda y:min(x,s*260),lambda y:max(x,s*260),.12); curb(M,[(x-s*9*cos(radians(a)),-160-9*sin(radians(a))) for a in range(0,91,10)]+[(s*130,-169)],'concrete',.2,.15)
strip_y(M,'paving',[-189,-185],lambda y:-260,lambda y:260,.12); curb(M,[(-130,-185),(0,-185),(130,-185)],'concrete',.2,.15)
# 停車場岔路以西的樹下機車停車區、停車場前的步道、正修路口、路樹花台
strip_y(M,'soil',[-37.3,-27.1],lambda y:79,lambda y:166,.08); strip_y(M,'paving',[-80.4,-46.4],lambda y:15.4,lambda y:18.6,.04); strip_y(M,'paving',[-47.6,-45.9],lambda y:9.4,lambda y:69,.04)
sheet(M,'asphalt',245,262.3,-185,70,.008,slope=False); sheet(M,'asphalt',182.4,245,-110,-27,-.01,slope=False); sheet(M,'asphalt',243,245,6,70,.008,slope=False); sheet(M,'asphalt',156,182.4,-28,-27,-.01,slope=False)
sheet(M,'grass',112,243,-2.96,60,.115); sheet(M,'soil',23.6,112,-2.96,.4,.115); sheet(M,'grass',-300,-28,-2.96,5.8,.05); sheet(M,'grass',-300,-86.2,-9.95,-2.96,.05,slope=False); sheet(M,'grass',-78.4,-74.7,-3.0,-2.96,.05,slope=False); sheet(M,'concrete_dark',168,182,-162,-28.2,.02); sheet(M,'water',169.5,180.5,-162,-28.2,.14)      # 大排：北段混凝土溝，南段草坡
for (a,b),(c,d_) in zip(Tn.GULLY,Tn.GULLY[1:]): e=V((c-a,d_-b)).normalized()*1.5; M.face('water',[(a+e.y,b-e.x,.17),(c+e.y,d_-e.x,.17),(c-e.y,d_+e.x,.17),(a-e.y,b+e.x,.17)])
TREES_S=[(18.4,-7.4,1.12),(27.5,-8,1),(37,-8,1.02),(47,-8,.95),(58,-8,1),(70,-8,1),(82,-8,.95),(94,-8,1),(-21.2,-7.0,1.14),(-20.6,2.9,.95),(-32.5,-8,1),(-43,-8,1),(-51,-8,1),(26,6,1),(38,9,1.05),(52,6,1.05),(66,12,1),(80,8,1),(96,14,1)]
for P in (rect(-38.4,-30.3,-9.9,-6.5,.5),rect(-23.2,-20.72,-8.55,-5.5,.45)): St.raised_bed(M,P); St.solid(P[0][0]-.5,P[1][0]+.5,P[0][1],P[-3][1])
for x,y,_ in TREES_S:                                       # 人行道上的樹穴
    if y<-7.3 and x!=-32.5: xa,xb,ya,yb=x-2.5,x+2.5,-9.75,-6.9; M.face('soil',[(xa,ya,.131),(xb,ya,.131),(xb,yb,.131),(xa,yb,.131)]); [M.box('concrete_dark',*q,.05,.165) for q in ((xa-.1,xb+.1,ya-.1,ya),(xa-.1,xb+.1,yb,yb+.1),(xa-.1,xa,ya,yb),(xb,xb+.1,ya,yb))]
def paint(P,m='paint_white',z=.014): M.face(m,[(p[0],p[1],gz(p[1])+z) for p in P])
def line(pts,w=.12,m='paint_white',z=.014):
    P=[V(p[:2]) for p in pts]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        na=(P[i+1]-P[max(0,i-1)]).normalized(); nb=(P[min(len(P)-1,i+2)]-P[i]).normalized(); f=lambda e:V((-e.y,e.x))*w/2; paint([a-f(na),b-f(nb),b+f(nb),a+f(na)],m,z)
def smooth(P,n=10):
    from mathutils.geometry import interpolate_bezier as ib
    P=[V(p) for p in P]; o=[P[0]]
    for i in range(len(P)-1): a,b=P[i],P[i+1]; t0=(b-P[max(i-1,0)])/6; t1=(P[min(i+2,len(P)-1)]-a)/6; o+=[V(q) for q in ib(a,a+t0,b-t1,b,n)[1:]]
    return o
line(smooth([(-4.1,2.0),(-3.9,3.0),(-3.3,3.7),(-3.0,4.3),(-3.5,5.0),(-3.6,5.8),(-3.0,7.6),(-1.6,11)]),z=.026); line([(-3.9,12),(-3.9,24)],z=.026); line([(3.9,8),(3.9,24)],z=.026)
for i in range(4): line([(-3+i*1.6,25),(-2.2+i*1.6,25)],.18,'paint_yellow',.026)
# 公園路：雙黃線、紅線(沿緣石與門前排水溝)、斑馬線、停止線
for s in (-1,1):
    for k in (-.09,.09): [line([(a,-18.6+k),(b,-18.6+k)],.09,'paint_yellow') for a,b in (((19.5,113.6),(118,138.3),(142.7,235.8)) if s>0 else ((-19.5,-41),))]      # 遇斑馬線斷開
for i in range(23): line([(-45-i*10,-18.6),(-49-i*10,-18.6)],.12,'paint_yellow')                               # 宿舍以東改為單黃虛線
line([(243,-11.24),(7.6,-11.24),(-20,-11.24),(-92,-11.24)],.10,'paint_red',.0175); line([(-140,-26.6),(-23,-26.6)]+arc(-7.1,-28.0,1.38,90,0,9)+[(-5.72,-36),(-5.72,-160)],.10,'paint_red'); line([(6.3,-29.2),(6.3,-27.3),(6.5,-26.8),(7.0,-26.6),(78,-26.6)],.10,'paint_red')
Cn.gutter(M); Cn.valve_pads(M)                                                                               # 路側水泥側溝；溝蓋與洩水孔是實例，見 lib_corner.py
paint([(14.2,-26.5),(18.2,-26.5),(18.2,-11.3),(14.2,-11.3)],'paint_green',.010)
for sx,x0 in ((1,14.4),(-1,-18.0)):
    for i in range(12): y=-26.1+i*1.28; paint([(x0,y),(x0+3.6,y),(x0+3.6,y+.55),(x0,y+.55)])
    x=x0+(4.9 if sx>0 else -1.3); line([(x,-18.4),(x,-11.35)] if sx>0 else [(x,-26.3),(x,-18.8)],.35)       # 停止線在來車側（靠右行駛）：西側管往東，東側管往西
    for y in (-14.8,-22.3): [line([(a,y),(b,y)],.12) for a,b in (((x+.3,113.6),((126.2,138.3) if y>-18 else (118,121.6)),(142.7,150)) if sx>0 else ((x-.3,-284),))]                                                # 路面邊線，外側停車
[paint([(5.4,y),(8.4,y),(8.4,y+.55),(5.4,y+.55)],'paint_white',.018) for y in (-99.6+1.25*i for i in range(15))]      # 停車場出入口的斑馬線
# 岔路：綠底斑馬線、紅黃線、計程車標字；校門前外側車道的時段標字
line([(9.8,-31.6),(12.2,-31.75),(13.6,-31.9),(14.6,-33.35),(35.4,-33.35),(36.4,-33.35),(78,-33.35)],.10,'paint_red');
flat=lambda x,y,up,k=1:Matrix(((up[1],up[0]*k,0,x),(-up[0],up[1]*k,0,y),(0,0,1,.0165),(0,0,0,1)))
for i,ch in enumerate('計程車'): St.text(M,'paint_white',ch,.95,flat(17.3+i*2.7,-32.75,(0,1)))
for x in (70,62): [St.text(M,'paint_red',ch,.55,flat(x-i*1.0,-36.6,(0,-1))) for i,ch in enumerate('禁止停車')]
Cn.ground_nw(M,strip_y,curb,sheet,paint,line,flat); Rd.marks(M,line,flat); Rd.patches(M)                                                                  # 校門口的交叉行人穿越道、補鋪的柏油
for x in range(66,112,6): line([(x,-14.6),(x,-11.3)],.10)                                            # 路邊停車格
def bays(x0,x1,y0,y1):                                                                                   # 東段兩側的白線停車格（見「往東-尾段」）
    n=round((x1-x0)/6.25); line([(x0,y0),(x1,y0)],.10)
    for i in range(n+1): x=x0+(x1-x0)*i/n; line([(x,y0+(.07 if y1>y0 else -.07)),(x,y1)],.10)
bays(-226,-94.5,-13.15,-11.35); bays(-218,-142.5,-23.85,-26.3); line([(-65,-5.95),(-57.4,-5.95)],.08,z=.026)
a,b,c,e=-71.4,-57.2,-14.62,-12.35; line([(a,c),(b,c)],.16,'paint_yellow'); line([(a,e),(b,e)],.16,'paint_yellow'); [line([(x,c+.09),(x,e-.09)],.16,'paint_yellow') for x in (a+.08,b-.08)]          # 黃色網狀線
for i in range(6):
    w=(b-a-.32)/6; x=a+.16+i*w; line([(x,c+.1),(x+w,e-.1)],.07,'paint_yellow',.0175); line([(x,e-.1),(x+w,c+.1)],.07,'paint_yellow',.021)
# 大埤路：雙黃線、紅線、斑馬線、停止線
for s in (-1,1):
    for k in (-.09,.09): line([(s*19,-177+k),(s*260,-177+k)],.09,'paint_yellow',.018)
    line([(-.5+s*15.5,-169.5),(s*260,-169.5)],.10,'paint_red',.018)
line([(-260,-184.5),(260,-184.5)],.10,'paint_red',.018)
line([(18.6,-176.7),(18.6,-169.7)],.35,z=.018); line([(-19.6,-184.3),(-19.6,-177.3)],.35,z=.018); line([(-5.8,-157.5),(-.6,-157.5)],.35,z=.018)
for i in range(9): x=-5.2+i*1.18; paint([(x,-162.6),(x+.5,-162.6),(x+.5,-159.4),(x,-159.4)],z=.018)
for x,y in ((6.0,-2),(5.8,-3.4),(5.9,-5),(5.6,-7),(-10.5,-3.4),(-12,-3.9),(-13.5,-3.3)):
    for k in range(3): line([(x+k*.18-.2,y-.08),(x+k*.18-.1,y+.1)],.05,'paint_red')
    line([(x-.3,y),(x+.35,y+.03)],.05,'paint_red')
BEDS=[(14.3,23.5,-3.3,2.7,.35),(-28.1,-18.5,-2.7,4.0,Tn.zP(-23)+.45)]                      # 校門兩側大花台：整座水平，不隨鋪面傾斜。最後一項為抬升量
def bed(x,y,z): return next((b[4] for b in BEDS if z>=.39 and b[0]<x<b[1] and b[2]<y<b[3]),None)
def planter(P,h=.55):
    M.lift,M.cut=bed(*P[0],1),None; M.stack('concrete_dark',[(P,-1.2),(P,h)],False); M.stack('tile_pink',[(off(P,.012),h*.45),(off(P,.012),h*.65)],False); M.stack('concrete_dark',[(off(P,.03),h),(off(P,.045),h+.015),(off(P,.045),h+.075),(off(P,.03),h+.09),(off(P,-.18),h+.09),(off(P,-.18),h-.05)],False); M.face('soil',[(*p,h-.04) for p in off(P,-.18)]); M.lift,M.cut=Tn.H,'xy'
planter([(14.4,.6)]+arc(16.2,-1.6,1.8,180,270,10)+[(23.4,-3.2),(23.4,2.6),(14.4,2.6)]); planter([(-28,-2.6)]+arc(-20.4,-.8,1.8,-90,0,10)+[(-18.6,3.9),(-28,3.9)])
c=arc(-2.4,58.5,4.2,0,352.5,47); M.stack('brick_red',[(c,-.1),(c,.75)],False); M.stack('tile_pink',[(off(c,.1),.75),(off(c,.1),.9)]); M.face('soil',[(*p,.92) for p in off(c,-.4)])
# 球場與操場 (見 lib_campus.py)
Cp.grounds(M,sheet,line,arc); Rw.grounds(lambda *a:sheet(M,*a)); Sl.ground(M,sheet,line,arc); Bg.ground(M); Ct.ground(M); By.ground(M); Rp.ground(M,line)               # 圖書資訊大樓前到高年級大樓的柏油路 (見 lib_slope.py)
M.done()

# 貼花：裂縫、修補、油漬、輪胎痕、牆面水痕、青苔 (4x4 圖集)
M=Mesh('Decals','Ground',Tn.H,'xy'); random.seed(4)
def dq(c,x,y,w,h,a=0,z=.018):
    e,f=V((cos(a),sin(a),0))*w/2,V((-sin(a),cos(a),0))*h/2; p=V((x,y,gz(y)+(max(z,.018)+.012 if y-abs(e.y)-abs(f.y)<-9.95 else z)+random.random()*.004)); u,v=c%4/4,1-(c//4+1)/4; M.face('decals',[p-e-f,p+e-f,p+e+f,p-e+f],[(u+.003,v+.003),(u+.247,v+.003),(u+.247,v+.247),(u+.003,v+.247)])
for _ in range(60): dq(random.randrange(4),R(-50,50),R(-26,-1.5) if random.random()<.8 else R(-60,-28),R(3,7),R(3,7),R(0,6.28)) if True else 0
for _ in range(14): dq(random.randrange(4),R(-3.6,3.8),R(3,24),R(2.5,5),R(2.5,5),R(0,6.28),.024)
for x,y,w,h in ((-6,-21.5,3.2,1.5),(4.2,-14,2.2,3.2),(-26,-15,5,1.4),(23,-13.6,4,1.6),(-1.6,9,1.6,2.6),(38,-22,6,1.5),(1.8,-40,2,6)): dq(random.choice((4,5)),x,y,w,h,0,.012 if y<5 else .022)
for _ in range(26): dq(random.choice((6,7,11)),R(-45,45),R(-26,-1.5),R(1.2,3.6),R(1.2,3.6),R(0,6.28),.016)
for _ in range(10): dq(6,R(20,60),random.choice((-12.3,-25)),R(.7,1.3),R(.7,1.3),R(0,6.28),.016)
for x,y,a,l in ((-1.2,-5,.05,12),(-3,-14.6,1.55,20),(8,-22.6,1.59,22),(-1.6,14,.03,16)): dq(random.choice((8,9)),x,y,2.0,l,a,.015 if y<5 else .023)
for _ in range(16): dq(10,random.choice((R(8,40),R(-45,-21))),R(-9.8,-1),R(1.5,4),R(1.5,4),R(0,6.28),.108)
Cp.patches(M); Rd.decals(M); Sl.decals(M); Bg.decals(M)
M.lift,M.cut=G0,None                                        # 以下貼在警衛室與立柱牆面
def wq(c,x0,x1,z0,z1,y=-.006): u,v=c%4/4,1-(c//4+1)/4; M.face('decals',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(u+.003,v+.003),(u+.247,v+.003),(u+.247,v+.247),(u+.003,v+.247)])
for P in (off(G,.0),):
    for i in range(8):
        L=M.edge(P[i],P[(i+1)%8]); n=max(1,round(L/1.4))
        for k in range(n):
            if i!=2: wq(random.choice((12,13,14)),L*k/n,L*(k+1)/n,.35,1.25)
            wq(15,L*k/n,L*(k+1)/n,0,R(.25,.5),-.008); wq(random.choice((12,13,14)),L*k/n,L*(k+1)/n,3.35,3.98,-.004) if i not in (0,1) else None
P=rect(4.55,6.75,.2,2.4)
for i in range(4): L=M.edge(P[i],P[(i+1)%4]); [wq(12+k,q,q+.5,5.6,7.95) for k,q in enumerate((.02,1.68))]
P=rect(4.35,6.95,0,2.6,.32)
for i in range(8): L=M.edge(P[i],P[(i+1)%8]); wq(15,0,L,0,.42)
M.X=Matrix(); M.done()

# ============ 校舍 ============
def win(M,x0,x1,z0,z1,n=2,d=-.03,f=.06):
    M.face('win_lit' if R(0,1)<.35 else 'win_dark',[(x0,d,z0),(x1,d,z0),(x1,d,z1),(x0,d,z1)]); o=.07 if Q()==0 else .04
    for z in (z0,z1-f): M.box('white',x0,x1,d-o,d,z,z+f)
    for k in range(n+1): x=x0+(x1-x0-f)*k/n; M.box('white',x,x+f,d-o*(1 if k in (0,n) else .6),d,z0,z1)
    if Q()==0:
        M.box('concrete',x0-.06,x1+.06,d-.12,d,z0-.07,z0)
        if z1-z0>1.5: M.box('white',x0,x1,d-.05,d,z1-.62,z1-.57)
        if R(0,1)<.5: q=R(.3,1); M.face('curtain',[(x0+f,d-.018,mix(z1,z0,q)),(x1-f,d-.018,mix(z1,z0,q)),(x1-f,d-.018,z1-f),(x0+f,d-.018,z1-f)])
MB=rect(-47,-23.8,5.8,14.8); FH=3.6; MH=FH*4+.8; NB=7; MBW=(47-23.8)/NB                       # 平面依航照與三維建物圖 (見 README)
def main_b(M): Ea.dorm(M,MB,FH,NB,win)
lods('Building_Main',main_b,'Buildings',.012,lift=LV['main'])
for i in range(NB):
    for f in range(4):
        if (i*3+f)%4 in (0,1): aircon(-47+i*MBW+2.73,5.35,f*FH+(.35 if f else 2.55),0,.62,LV['main'])
Cp.build()                                 # 學生活動中心、圍籬、操場周邊校舍與球場設施
Sc.build(); Sc.walls(Cp.FLOORS)            # 圖書資訊大樓、教學大樓與其他校舍外觀 (見 lib_school.py)
Sl.build(); Sl.walls(Cp.FLOORS); CLEAR.append(Sl.off_road)            # 坡道兩側的牆、廣場與圓塔樓
Bg.build(); Bg.solids(Cp.FLOORS); CLEAR.append(Bg.clear); Ct.build(); Ct.walls(Cp.FLOORS); En.build(); En.solids(Cp.FLOORS); CLEAR.append(Ct.clear)            # 操場後方小門、巷道與門外住宅 (見 lib_backgate.py)
Jr.build(lods,LV['west']); CLASSES=Jr.walls(Cp.FLOORS,LV['west'])                  # 國中部大樓與前庭 (見 lib_junior.py)
Rw.build(); CLASSES+=Rw.walls(Cp.FLOORS); By.build(); By.walls(Cp.FLOORS); Rp.build(); Rp.walls(Cp.FLOORS)            # 前排校舍、通往國中部的天橋與北側步道 (見 lib_row.py)
# ============ 對街與指標建築 (見 lib_street.py) ============
St.build_near(); Hp.build(); Fr.build(); Ea.build(sheet)
def skyline(M):                            # 校園南側與四周的遠景街屋，只用一級
    for i in range(76):
        a=2*pi*i/76+R(-.05,.05); d=R(255,330); x,y=d*cos(a),d*sin(a)*.95+20
        if y<-120 or x<-150 or x>165 and abs(y+20)<125 or y>215 and -210<x<80: continue      # 正南方的街屋在 lib_campus.south_city；         # 東側是果園與路底大樓，見 lib_east.py
        w,l,h=R(14,30),R(12,22),R(9,30)*(1.4 if i%5==0 else 1); m=random.choice(('beige','white_wall','concrete','beige','brick_bldg')); P=rect(x-w/2,x+w/2,y-l/2,y+l/2); M.lift=Tn.H(x,y); M.stack(m,[(P,-8),(P,h)]); M.box('concrete',x-3,x+3,y-3,y+3,h,h+3)
        for e in range(4):
            L=M.edge(P[e],P[(e+1)%4])
            for f in range(int(h//3.4)): M.face('win_dark',[(.8,-.05,f*3.4+1),(L-.8,-.05,f*3.4+1),(L-.8,-.05,f*3.4+2.5),(.8,-.05,f*3.4+2.5)])
        M.X=Matrix()
M=Mesh('Skyline','Surroundings'); random.seed(8); skyline(M); M.done()

# ============ 小物 ============
def cone(M):                                # 見「公園路(往東)」：橘紅錐身、反光白帶、黑色配重底座
    q=Q(); M.stack('cone',[(rect(-.19,.19,-.19,.19,.035),0),(rect(-.19,.19,-.19,.19,.035),.022),(rect(-.175,.175,-.175,.175,.035),.032)]); n=(40,18,10)[q]; F=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    M.X=F; k=lambda z:.137-(z-.05)*.168; St.lathe(M,'cone',[(.162,.031),(.160,.040),(.145,.046),(k(.06),.06),(k(.16),.16),(k(.275),.275),(k(.275)+.004,.279),(k(.29)+.003,.290)],n); St.lathe(M,'white',[(k(.29)+.001,.290),(k(.365)+.001,.365),(k(.44)+.001,.44)],n)
    St.lathe(M,'cone',[(k(.44)+.003,.440),(k(.45)+.004,.451),(k(.455),.455),(k(.56),.56),(.030,.675),(.031,.690),(.026,.702),(.016,.702),(.015,.66),(0,.66)],n)
    if q==0:
        for z in (.355,.375): St.lathe(M,'pl_silver',[(k(z)+.0016,z-.003),(k(z)+.0016,z+.003)],n)
    M.X=Matrix()
    if q==0:
        for a in range(4): t=pi/4+a*pi/2; M.box('black',.165*cos(t)*1.18-.022,.165*cos(t)*1.18+.022,.165*sin(t)*1.18-.022,.165*sin(t)*1.18+.022,-.004,.004)
proto('Cone',cone,.006)
CONES=[(-4.35,4.0),(-4.45,4.6),(-4.4,5.3),(8.4,-5.6),(10.7,-5.9),(13.0,-6.1),(-13.2,-4.6),(-15.4,-4.9),(-17.6,-4.4)]
for i,(x,y) in enumerate(CONES): put('Cone',x,y,.10 if x>5 else 0,i*.7)
def bars(M):                                # 三角錐之間的黃黑連桿
    for i in (3,4,6,7):
        a,b=V((*CONES[i],.66+(.10 if CONES[i][0]>5 else 0))),V((*CONES[i+1],.66+(.10 if CONES[i][0]>5 else 0))); M.hazard(a,b,.019,7,.16)
lods('ConeBars',bars,'Props',0,lift=Tn.H)
def lamp(M):
    M.tube('steel_dark',[(0,0,.25),(0,0,3.9)],.05,16,.04); M.tube('steel_dark',[(0,0,0),(0,0,.03),(0,0,.05),(0,0,.20),(0,0,.27)],.12,16,rs=[.15,.15,.115,.095,.06]); M.X=Matrix.Translation((0,0,3.95))@Matrix.Rotation(.35,4,'X'); M.box('solar',-.4,.4,-.28,.28,0,.04); M.box('steel',-.42,.42,-.3,.3,-.03,0)
    if Q()==0:                              # 太陽能板格線、支架；燈桿的底座螺栓、檢修蓋、束環
        for i in range(1,6): M.box('steel',-.4+i*.8/6-.003,-.4+i*.8/6+.003,-.28,.28,.040,.044)
        for i in range(1,4): M.box('steel',-.4,.4,-.28+i*.14-.003,-.28+i*.14+.003,.040,.044)
        for x in (-.41,.41): M.box('alu',x-.012,x+.012,-.3,.3,0,.046)
        M.X=Matrix()
        for x in (-.18,.18): M.tube('steel_dark',[(0,0,3.72),(x,.02,3.93)],.014,8)
        for a in range(6): t=a*pi/3; M.tube('steel',[(.128*cos(t),.128*sin(t),.02),(.128*cos(t),.128*sin(t),.052)],.011,6)
        for z in (.32,1.70,3.20,3.60): M.tube('steel_dark',[(0,0,z),(0,0,z+.05)],.058,16)
        M.box('steel',-.030,.030,-.056,-.046,.55,.80); M.box('steel_dark',-.13,.13,-.51,-.09,3.68,3.73); M.tube('steel_dark',[(0,0,3.70),(0,-.12,3.71)],.02,8); [M.tube('steel',[(x,0,z-.02),(x,0,z+.02)],.010,8) for x in (-.6,.6) for z in (1.71,3.215)]
        for i in range(4): M.tube('white_clean',[(-.09+i*.06,-.46,3.618),(-.09+i*.06,-.14,3.618)],.012,8)
    M.X=Matrix()
    M.box('lamp',-.12,.12,-.5,-.1,3.62,3.68); M.box('steel_dark',-.6,.6,-.015,.015,3.2,3.23); M.box('steel_dark',-.6,.6,-.015,.015,1.7,1.72)
proto('LampPost',lamp); LAMPS=[(-5.7,15),(5.6,15),(-5.7,8.4),(5.6,22)]
for x,y in LAMPS: put('LampPost',x,y,gz(y))
proto('Hoop',Cp.hoop,.004)
# 號誌桿、三燈頭、行人燈頭分開建模；燈泡由網頁端依 scene.json 的 signals 產生，並由號控程式點亮
def mast(arm):                              # 見「公園路(往東)」：銀灰彎臂桿，下段黃黑警示帶，側掛控制箱
    def f(M):
        q=Q(); M.cyl('concrete',0,0,0,.25,.2); C=[(0,0,.2),(0,0,4.6),(0,-.10,5.1),(0,-.35,5.55),(0,-.8,5.9),(0,-1.4,6.08),(0,-arm,6.2)]; P=C[:1]+[(0,0,1.0),(0,0,2.6)]+St.cat(C[1:-1],3)+[C[-1]]; n=len(P); M.tube('steel',P,.09,14,rs=[mix(.092,.055,i/(n-1)) for i in range(n)])
        M.cyl('steel',0,0,.25,.275,.19); M.hazard((0,0,1.15),(0,0,2.35),.0945,14)
        if q: return
        for a in range(8): t=a*pi/4; M.tube('steel_dark',[(.155*cos(t),.155*sin(t),.27),(.155*cos(t),.155*sin(t),.315)],.014,6); M.tube('steel',[(.09*cos(t),.09*sin(t),.42),(.17*cos(t),.17*sin(t),.276)],.007,5)
        M.box('steel_dark',-.05,.05,-.100,-.080,.55,.85); [M.tube('steel',[(0,-.099,z),(0,-.105,z)],.010,8) for z in (.58,.82)]
        for z in (2.62,3.4,4.3): M.tube('steel',[(0,0,z),(0,0,z+.045)],.099,16)
        M.tube('black',St.cat([(.08,.02,2.7),(.085,.02,4.5),(.075,-.12,5.12),(.07,-.8,5.93),(.06,-1.4,6.10),(.05,-arm,6.215)],4),.012,6); M.box('steel',-.05,.05,-arm-.09,-arm+.09,6.13,6.27); M.tube('steel_dark',[(0,-arm,5.86),(0,-arm,6.34)],.028,10)
    return f
FX=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))                                         # 局部 (u,v,w) -> 世界 (y,z,x)：用 rect/lathe 建朝 +X 的燈面
def visor(M,m,y,z,r):                       # 長圓筒遮光罩：上長下短，外緣捲邊
    n=(28,10,0)[Q()]; P=lambda t,x,o=0:(x,y+(r+o)*cos(t),z+(r+o)*sin(t)); T_=[-.42+(pi+.84)*i/n for i in range(n+1)] if n else []; L=lambda t:.13+.21*max(0,sin(t)*.5+.5)**.8
    for a,b in zip(T_,T_[1:]):
        for o,s in ((.006,-1),(0,1)): M.face(m if s<0 else 'black',[P(a,.10,o),P(b,.10,o),P(b,L(b),o),P(a,L(a),o)][::s],smooth=True)
    if Q()==0: M.tube(m,[P(t,L(t),.003) for t in T_],.0055,5); M.tube(m,[P(2*pi*i/32,.103,.012) for i in range(33)],.008,6,cap=False)
def lampbox(M,m,y0,y1,z0,z1):               # 圓角燈箱：後背微凸、前門與門縫
    M.X=FX; R=lambda i,c:rect(y0+i,y1-i,z0+i,z1-i,c); M.stack(m,[(R(.05,.05),-.135),(R(.02,.045),-.115),(R(.004,.03),-.085),(R(.004,.03),.045)]+([(R(.012,.03),.047),(R(.012,.03),.055),(R(0,.03),.057)] if Q()==0 else [])+[(R(0,.03),.088),(R(.012,.03),.10)]); M.X=Matrix()
def head(M):                                # 面向 +X；從駕駛看去左紅、中黃、右綠。墨綠燈箱（見街景）
    m='cab_green'
    for i,y in enumerate((-.5,0,.5)):
        lampbox(M,m,y-.248,y+.248,-.21,.21); visor(M,m,y,0,.175)
        if Q()==0:
            for z in (-.13,.13): M.tube(m,[(.06,y-.252,z-.03),(.06,y-.252,z+.03)],.011,8); M.box('steel',.050,.078,y+.246,y+.256,z-.018,z+.018)
            for k in range(5): M.box(m,-.142,-.128,y-.13,y+.13,-.11+k*.05,-.10+k*.05)
    if Q()<2: M.tube('steel',[(-.02,-.74,.0),(-.02,-.79,0)],.035,12); M.tube('steel',[(-.02,.74,0),(-.02,.79,0)],.035,12); M.box('steel_dark',-.07,.02,-.085,.085,.205,.25)
def phead(M):                               # 上紅人、下綠人
    m='cab_green'
    for z in (-.18,.18): lampbox(M,m,-.19,.19,z-.178,z+.178)
    for z in (-.17,.17):
        if Q()==2: M.box('black',.10,.24,-.17,.17,z+.145,z+.16,'l'); continue
        for s in (-1,1): M.face('black',[(.10,s*.165,z+.150),(.10,s*.165,z-.09),(.16,s*.165,z-.05),(.25,s*.165,z+.150)][::s],smooth=False); M.face(m,[(.10,s*.171,z+.156),(.10,s*.171,z-.09),(.16,s*.171,z-.05),(.25,s*.171,z+.156)][::-s])
        M.box(m,.10,.25,-.171,.171,z+.150,z+.158); 
        if Q()==0:
            M.tube(m,[(.25,-.168,z+.154),(.25,.168,z+.154)],.006,8); M.tube(m,[(.105,y,z_) for y,z_ in ((-.15,z-.14),(.15,z-.14),(.15,z+.145),(-.15,z+.145),(-.15,z-.14))],.007,6,cap=False)
            for s in (-1,1): M.tube(m,[(.06,s*.194,z-.05),(.06,s*.194,z+.05)],.010,8)
            for k in range(4): M.box(m,-.142,-.128,-.10,.10,z-.08+k*.05,z-.07+k*.05)
    if Q()==0:
        for z in (-.26,.26): M.tube('steel',[(-.12,0,z),(-.22,0,z)],.020,10); M.box('steel_dark',-.24,-.20,-.06,.06,z-.03,z+.03); [M.tube('steel',[(-.198,y,z),(-.190,y,z)],.009,6) for y in (-.04,.04)]
proto('SignalMast',mast(4.2)); proto('SignalHead',head,0); proto('PedHead',phead,0)
SIGNALS=[]                                  # [路口, 燈組, 種類, x, y, z, 朝向]
def lamp_head(j,g,kind,x,y,z,rz,base): SIGNALS.append([j,g,kind,*(round(c,3) for c in (x,y,z+base,rz))]); put('SignalHead' if kind=='veh' else 'PedHead',x,y,z,rz,lift=base)      # base：桿腳的地面高
def signal(j,x,y,r,g,ped=(),z=.1):           # 懸臂朝 r 轉過的 -Y，前後各一組燈頭；ped：掛在桿上的行人號誌 [(燈組, 朝向)]；z：桿腳離地（人行道 .1，與路面齊平 0）
    arm=4.2; put('SignalMast',x,y,z,r); base=Tn.H(x,y)+z-.1; hx,hy=x+arm*sin(r),y-arm*cos(r)
    for f in (r,r+pi): lamp_head(j,g,'veh',hx+.11*cos(f),hy+.11*sin(f),6.1,f%(2*pi),base)
    for g_,f in ped: lamp_head(j,g_,'ped',x+.24*cos(f),y+.24*sin(f),2.8,f,base)
def ped_signal(j,x,y,g,f,z,stripe=False):    # 獨立的行人號誌桿
    put('PedPoleY' if stripe else 'PedPole',x,y,z,f); lamp_head(j,g,'ped',x+.22*cos(f),y+.22*sin(f),2.83,f,Tn.H(x,y)+z); St.solid(x-.1,x+.1,y-.1,y+.1)
# 校門口：每條行穿線兩端都有面向對岸行人的行人號誌。PE 與側路車流同時相（橫越公園路、岔路），PN 與公園路車流同時相（橫越側路）
Cn.build()
signal('gate',20.5,-9.6,0,'EW',[('PE',-pi/2)]); signal('gate',-20.6,-9.4,0,'EW',[('PE',-pi/2)]); signal('gate',-10.0,-27.35,pi,'EW',[('PE',pi/2)],.012)       # 公園路：校門側兩支、東北角一支
signal('gate',6.25,-40.25,-pi/2,'S',[('PE',pi/2),('PN',pi)],.01); lamp_head('gate','S','veh',-20.6,-9.62,4.3,-pi/2,Tn.H(-20.6,-9.4))                          # 側路：停車場圍籬轉角前的懸臂 + 對向遠端桿上 (見「停車場-側門」)
ped_signal('gate',-6.75,-41.45,'PN',0,.12); ped_signal('gate',6.0,-30.45,'PE',-pi/2,.03,True); ped_signal('gate',12.9,-29.95,'PE',pi/2,.10,True)                  # 兒童大樓側人行道、岔路口島頭、公園路西側行穿線
signal('dapi',-16.5,-167.6,0,'EW'); signal('dapi',15.5,-186.4,pi,'EW'); signal('dapi',-7.5,-186.4,pi/2,'N')
signal('zheng',236.6,-9.7,0,'EW'); signal('zheng',260.7,-28.6,0,'EW'); signal('zheng',260.7,-37.2,-pi/2,'N'); signal('zheng',244.4,1.2,pi/2,'N')       # 公園路尾段 × 濱山街
def pole(M):
    M.hazard((0,0,0),(0,0,2.0),.132,14)
    M.cyl('concrete',0,0,2.0,8.6,.13,.09,14); M.box('steel',-.42,-.14,-.1,.1,4.2,4.8); M.box('steel',-.16,.16,-.2,-.1,6.6,7.5); M.box('steel',.1,.3,-.1,.1,5.7,6.5); M.tube('steel',[(0,0,7.6),(0,-.8,7.9),(0,-2.2,8.05)],.04,8); M.box('lamp',-.12,.12,-2.8,-2.2,8.0,8.1); M.box('steel',-.04,.04,-.75,.75,8.2,8.28)
    for y in (-.6,-.2,.2,.6): M.tube('ac_white',[(0,y,8.28+z) for z in (0,.015,.045,.06,.075,.105,.12,.14)],.04,12,rs=[.022,.05,.05,.030,.046,.046,.030,.030]); Q()==0 and M.tube('steel',[(0,y,8.18),(0,y,8.29)],.012,8)
    for s in (-1,1): M.tube('steel',[(0,s*.10,7.78),(0,s*.52,8.21)],.018,6)                                 # 橫擔斜撐
    if Q()<2:
        for z in (2.05,3.1,4.1,4.9,5.6): M.tube('steel',[(.135*cos(2*pi*k/14),.135*sin(2*pi*k/14),z) for k in range(15)],.008,4,cap=False)
        M.tube('black',[(.14,.02,0),(.135,.03,3),(.12,.03,6.6)],.018,6)
proto('Pole',pole); POLES=Wr.POLES
for x,y in POLES: put('Pole',x,y,.1)
Wr.build(lods,dict(guard=((-10.72,.72,G0+3.42),(-1,-1,0)),dorm=((-23.95,5.17,LV['main']+10.35),(0,-1,0)),west=((Jr.X0+9*Jr.BW,Jr.Y0-2.19,LV['west']+Jr.B0+2.86),(0,-1,0)),garage=((20.02,Hp.GY1-Hp.GR-.6,Tn.LEVEL['garage']+7.2),(-1,0,0)))); Wr.place()      # 電線：兩端都接在桿子或牆上的接線盒 (見 lib_wires.py)
put('UtilBox',-10.45,-63.8,.12,pi/2,1.25); put('UtilBox',-10.45,-64.8,.12,pi/2,1.1)
for x,y in ((-8.5,-20.2),(-2.0,-13.5),(12,-15.5),(26,-20.5),(-34,-14),(1.2,16),(-1.5,-48)): put('Manhole',x,y,gz(y)-.055 if y>5 else -.055,x)
Cn.place_covers(-.055); Cn.place_gutter()
# 路邊停放的車（模型在 5_build_vehicles.py）：[車種, x, y, 車頭方向, 車色]。靠右停放：南側朝東、北側朝西；公車站牌前後 10m 淨空
PARKED=[['altis',31,-12.35,pi,(.21,.22,.23)],['cross',37.4,-12.4,pi+.02,(.60,.60,.58)],['sienta',58,-12.35,pi-.015,(.16,.17,.18)],
    ['taxi',42,-25.25,.02,(.80,.38,.015)],['altis',49,-25.3,0,(.018,.02,.026)],
    ['taxi',37.6,-32.35,.0,(.80,.38,.015)],['cross',30.5,-25.2,.01,(.02,.022,.026)],['sienta',25.0,-25.25,0,(.30,.31,.32)],['sienta',69,-12.4,pi,(.62,.62,.60)],['altis',75.2,-12.35,pi,(.62,.62,.60)],['cross',81,-12.4,pi,(.60,.60,.58)],['altis',87,-12.4,pi,(.40,.41,.42)],['altis',93.2,-12.35,pi,(.60,.60,.60)]]+Ea.PARKED+Sl.PARKED
def bollard(M): M.stack('concrete',[(rect(-.9,.9,-.35,.35,.05),0),(rect(-.9,.9,-.35,.35,.05),.72),(rect(-.8,.8,-.25,.25,.05),.80)])
proto('Block',bollard,.03,2)
for x in (15,24.5,34,43.5,53): put('Block',x,-30.3,.08)

# ============ 植栽 ============
make_plants(); Ea.make_plants(); random.seed(21)
def tree(n,x,y,s=1,z=None): put(n,x,y,gz(y) if z is None else z,R(0,6.28),(s*R(.94,1.06),)*2+(s*R(.93,1.07),))
for i,(x,y,k) in enumerate([(7.2,8.6,0),(8.4,12.4,1),(6.6,16.6,2),(9.6,18.6,0),(12.4,8.6,1),(12.8,14.6,2),(-7.4,9.0,1),(-7.0,13.2,0),(-8.9,17.4,2),(-7.2,20.6,1),(17.5,18,0),(18,9.5,2),(24,17,1),(30,20,0)]): tree(f'Terminalia_{k}',x,y)
for i,(x,y,s) in enumerate(TREES_S): tree(f'Rain_{i%2}',x,y,s,.08) if x>-30 else put(f'Rain_{i%2}',x,y,.08,R(0,6.28),(s*.80,s*.80,s*1.46))          # 宿舍前的老樹主幹高、分枝高（見「往東-宿舍」）
for i in range(14): tree(f'Rain_{i%2}',13.5+i*8.6+R(-1.2,1.2),-30.3,R(.52,.64),.08)                      # 對街西側行道樹 (較矮)
for i in range(17):                                                                                      # 對街小葉欖仁林
    for j in range(6): tree(f'Terminalia_{(i*2+j)%3}',-15.9-i*5.2+R(-.9,.9),-33.5-j*5.6+R(-.9,.9),R(.82,1.06),.12)
for i in range(9): tree(f'Terminalia_{i%3}',-7.7,-70-i*8,R(.8,.95),.1); tree(f'Rain_{i%2}',9.0,-49-i*6.6,R(.34,.42),0); put('TreeBrace',9.0,-49-i*6.6,0,R(0,6))
for i in range(15):                                                                                      # 岔路以西，機車區的小葉欖仁
    for j in range(4): tree(f'Terminalia_{(i+j)%3}',82+i*5.4+R(-.6,.6),(-30.6,-49.4,-55.8,-62.2)[j]+R(-.5,.5),R(.55,.70),.08)
for x,y in ((196,-34),(204,-36),(214,-33),(224,-37),(233,-34),(200,-60),(216,-66),(230,-58),(238,2),(228,4),(214,6),(200,4)): tree(f'Rain_{int(x)%2}',x,y,R(.6,.85),0)
for i in range(26): tree(f'Rain_{i%2}',-95+R(-6,5),40+i*6.2,R(.55,.85))
for i in range(16): tree(f'Rain_{i%2}',116+R(-3,10),-2+i*9,R(.8,1.1))
for i in range(12): tree(f'Rain_{i%2}',48+i*6,50+R(-3,4),R(.6,.9))
for x,y,k in ((-20.2,1.2,0),(-22.4,2.6,1),(-25.5,.8,0),(-14.8,8.2,1),(15.8,1.4,1)): put(f'Palm_{k}',x,y,(z:=.4 if x<-18 or x>14 else 0),R(0,6),1.1,bed(x,y,z))
sh=[(15.6+i*1.25,R(-1.2,1.4),.5,1.0) for i in range(6)]+[(15.4+i*1.3,3.6+R(-.6,.6),0,1.35) for i in range(12)]+[(16+i*1.5,5.4+R(-.6,.6),0,1.6) for i in range(12)]+[(5.9+R(-.2,.5),7+i*1.35,None,.55) for i in range(12)]+[(7.4+R(-.5,.6),7.4+i*1.5,None,.6) for i in range(10)]+[(-6.1-R(0,.5),7.8+i*1.3,None,.6) for i in range(12)]+[(-19.8-i*1.0,R(-1.4,-.2),.45,.75) for i in range(8)]+[(-19.6-i*1.2,3.1,.45,1.0) for i in range(8)]+[(-5+i*1.4,58.5+R(-1.8,1.8),.9,.9) for i in range(5)]+[(8+i*2.2,22.6+R(-.6,.4),None,1.1) for i in range(8)]+[(26+i*2.4,.7+R(-.5,1.5),0,1.35) for i in range(26)]+[(-30-i*2.6,.6+R(-.4,1.4),0,1.2) for i in range(20)]+[(-29.4-i*1.5,3.1+R(-.5,.5),None,.9) for i in range(12)]
for i,(x,y,z,s) in enumerate(sh): put(f'Shrub_{i%3}',x,y,gz(y)+.05 if z is None else z,R(0,6.28),(s*R(.9,1.15),s*R(.9,1.15),s*R(.8,1)),bed(x,y,z or 0))
def scatter(n,zone,names,s0,s1,z=.08):
    x0,x1,y0,y1=zone
    for _ in range(n): x,y=R(x0,x1),R(y0,y1); put(random.choice(names),x,y,gz(y)+z,R(0,6.28),R(s0,s1),bed(x,y,z))
Gs=['Grass_0','Grass_0','Grass_0','Grass_1']
for z,n in (((5.4,14,6.4,23),420),((-10.8,-5.4,7.4,23),260),((14.6,40,-2.6,5.6),520),((-46,-28.4,3.2,4.5),200)): scatter(n,z,Gs,.6,1.15)
scatter(170,(14.8,23,-2.8,2.3),Gs,.6,1.1,.5); scatter(130,(-27.6,-19,-2,3.5),Gs,.6,1.1,.5); scatter(420,(-60,-10,-60,-31.2),Gs,.6,1.1,.16); scatter(90,(11.5,70,-30.9,-29.8),Gs,.5,.9,.1)
Ls=['Litter_0','Litter_1','Litter_2']
for z,n,h in (((7.4,40,-10.1,-1),70,.104),((-45,-20.6,-10.1,-3.4),50,.104),((-4.8,4.8,6,24),34,.02),((-20,9,-10.3,-1.5),34,.006),((9,45,-12.6,-10.7),36,.006),((-45,-9,-12.6,-10.7),30,.006),((5.4,14,6.4,23),60,.09),((-10.8,-5.4,7.4,23),36,.09),((-60,-8,-30.3,-27.2),60,.124),((-40,-10,-55,-31.5),90,.17),((-50,-7,-26.8,-25.6),30,.006)): scatter(n,z,Ls,.7,1.3,h)
for i in range(20):                                                                                      # 大埤路行道樹
    x=-120+i*12.6; tree(f'Rain_{i%2}',x,-187.2,R(.7,.95),.1)
    if abs(x+4)>26: tree(f'Rain_{(i+1)%2}',x+5,-166.6,R(.6,.8),.1)

St.place_near(); Hp.place(tree); Cp.place(tree); Ea.place(tree,scatter); Fr.place(tree); Sc.place(); Rw.place(); Cn.place(tree); Sl.place(tree); Bg.place(tree); Ct.place(tree); By.place(); Rp.place()
tree('Rain_0',-20.9,9.6,.40); tree('Rain_1',-20.7,16.2,.36); scatter(160,(-23,-19,6,21),Gs,.6,1.15)       # 宿舍西側與校內車道之間的小樹與草 (空拍圖)

for x,y,z,rz,*_ in INST['LampPost']:        # 路燈布旗：上緣套在橫桿，下緣穿重桿並以短繩綁在下橫桿，風大時會盪開
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z'); P=lambda u: [round(c,4) for c in T@V((u,0,1.71))]
    for a,m in ((-.58,'flag_a'),(.08,'flag_b')): St.UVS[m]=[m,0,0,1,1]; St.cloth(None,'lamp',m,T@V((a+.25,0,3.205-.715)),rz-pi/2,.5,1.43,8,20,'top',hem=.16,both=True,tie=[P(a),P(a+.5),.17],pole=[x,y,.066])

# ============ 輸出 ============
import json
OUT=HERE+'/build'; os.makedirs(OUT,exist_ok=True); WEB=os.path.join(HERE,'..','web','public','models'); os.makedirs(WEB,exist_ok=True)
objs=[o for o in scn.objects if o.type=='MESH']; tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
json.dump(dict(instances=INST,sideGates=SIDE,stretch=SG,lamps=[[x,y,round(Tn.H(x,y),3)] for x,y in LAMPS],poles=[[x,y,round(Tn.H(x,y),3)] for x,y in POLES],wires=Wr.WIRES,supports=Wr.supports(),signals=SIGNALS,parked=PARKED,solids=St.SOLIDS,floors=Cp.FLOORS,classrooms=dict(size=[Cl.RL,Cl.D,Cl.H],floor=Cl.FH,blocks=CLASSES),cloths=St.CLOTHS,palette=PAL,paletteNames=list(FLAT)),open(WEB+'/scene.json','w'),separators=(',',':'))
json.dump(Tn.export(),open(WEB+'/terrain.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
def export(name,sel):
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',use_selection=True,export_yup=True,export_lights=False,export_cameras=False,export_animations=False,export_skins=False,export_morph=False,export_vertex_color='ACTIVE',export_materials='EXPORT')
near=lambda o:o.name.endswith('__L0'); prop=lambda o:o.name.startswith('I_AirconFan'); far2=lambda o:not near(o) and not prop(o) and o.name.startswith(('Back_','Campus_','Hospital','Drain','GroundFar','Garage','Skyline','Slope_')); three=lambda o:near(o) and o.name.startswith(('Back_','Campus_','Slope_','Garage','I_LanePole','I_CurveLamp','I_CourtLight')); two=lambda o:near(o) and not three(o) and o.name.startswith(('I_West','I_Class','Building_West','Garage','Hospital','Skybridge','Drain','WestGarden','Wires_','I_Row','RowGarden')); plant=lambda o:o.name.startswith(('I_Terminalia','I_Rain','I_Shrub','I_Palm','I_Grass','I_Litter','I_Banyan','I_Mango','I_Red','I_Reed','I_Juniper','I_NestFern','I_Ixora','I_RoyalPalm','I_Bamboo','I_Willow'))
keep={}                                                      # GLB 只帶材質名稱，貼圖由網頁端以 KTX2 另外載入
for n,m in MATS.items():
    nt=m.node_tree; keep[n]=[(l.from_socket,l.to_socket) for l in nt.links if l.to_node.type=='BSDF_PRINCIPLED']
    for l in [l for l in nt.links if l.to_node.type=='BSDF_PRINCIPLED']: nt.links.remove(l)
bpy.context.view_layer.update(); export('base',[o for o in objs if not near(o) and not prop(o) and not far2(o)]); export('base2',[o for o in objs if far2(o)]); export('detail',[o for o in objs if near(o) and not prop(o) and not two(o) and not three(o)]); export('detail2',[o for o in objs if two(o)]); export('detail3',[o for o in objs if three(o)]); export('props',[o for o in objs if prop(o)])      # props：會動的小物件，三級都在同一檔。常駐的分成 base、base2，近距高模分成 detail、detail2（國中部與電線）、detail3（操場周邊校舍與小門外街區），單檔都要小於 25 MiB
for n,L in keep.items():
    for a,b in L: MATS[n].node_tree.links.new(a,b)
tot={}
for o in objs:
    n,_,l=o.name.partition('__L'); tot.setdefault(n,[0,0,0])[int(l or 0)]=tri(o)
eff=sum(v[0]*(len(INST.get(k[2:],[1])) if k.startswith('I_') else 1) for k,v in tot.items())+tot['I_GateLeaf'][0]*8+tot['I_SG_Arch'][0]*27+tot['I_SG_Brace'][0]*208
for k,v in sorted(tot.items(),key=lambda q:-q[1][0]): print(f'TRI {k:22s} {v}  x{len(INST.get(k[2:],[])) if k.startswith("I_") else 1}')
print(f'UNIQUE_L0 {sum(v[0] for v in tot.values()):,}  場景全用L0 {eff:,}  {time.time()-T0:.0f}s')
# .blend：原型實例化到場景，方便在 Blender 檢視
for n,L in INST.items():
    for i,(x,y,z,rz,sx,sy,sz,*_) in enumerate(L): place(PROTO[f'{n}__L{0 if n.split("_")[0] in ("Cone","LampPost","Aircon","SignalMast","SignalHead","Pole") or (abs(x)<30 and -20<y<25) else 1}'].data,f'{n}_{i}','Instances',(x,y,z),rz,(sx,sy,sz))
for g in SIDE: place(PROTO['GateLeaf__L0'].data,'GateLeaf_'+g['name'],'Instances',(g['x'],g['y'],G0),g['r'])
for i in range(SG['n']+1): place(PROTO['SG_Arch__L0'].data,f'SG_Arch_{i:02d}','Instances',(SG['x']-i*d,SG['y'],G0))
for i in range(SG['n']):
    for k in range(8): s=1 if k&1 else -1; o=place(PROTO['SG_Brace__L0'].data,f'SG_Brace_{i:02d}_{k}','Instances',(SG['x']-(i+.5)*d,SG['y']+(SG['w']+.03*s if k&4 else -SG['w']+.03*s),.46+G0 if k&2 else 1.02+G0)); o.rotation_euler=(0,s*math.asin(d/SG['L']),0)
for c in ('LOD1','LOD2','Proto'):
    lc=bpy.context.view_layer.layer_collection.children[c]; lc.exclude=True
w=bpy.data.worlds.new('Sky'); scn.world=w; w.use_nodes=True; nt=w.node_tree; t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(HERE+'/assets/sky/kloofendal_48d_partly_cloudy_puresky.hdr'); nt.links.new(t.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.8
sd=bpy.data.lights.new('Sun','SUN'); sd.energy=5; sd.angle=.01; sd.color=(1,.95,.86); so=bpy.data.objects.new('Sun',sd); so.rotation_euler=(radians(42),radians(-12),radians(-28)); scn.collection.objects.link(so)
cd=bpy.data.cameras.new('Camera'); cd.lens=27; co=bpy.data.objects.new('Camera',cd); co.location=(.1,-21,1.75); co.rotation_euler=(radians(98),0,0); scn.collection.objects.link(co); scn.camera=co
scn.render.engine='BLENDER_EEVEE'; scn.render.resolution_x,scn.render.resolution_y=1360,1020; scn.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/wunsan_gate.blend',compress=True,relative_remap=True); print(f'DONE {time.time()-T0:.0f}s')
if '--render' in sys.argv: scn.eevee.taa_render_samples=16; scn.render.filepath=HERE+'/preview.png'; bpy.ops.render.render(write_still=True)

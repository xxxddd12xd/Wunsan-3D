"""文山高中正門：參數化建模 -> wunsan_gate.blend + build/*.glb + web/public/models/scene.json
用法: blender -b --factory-startup -P 2_build_scene.py [-- --render]
座標: +X 面對校門時的右側(西), -X 左側(東), +Y 校內(南), -Y 馬路(北), +Z 上；公尺；立柱正面 y=0
配置由空拍圖換算：以標準籃球場 28x15m 校正，約 0.24 m/px"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from lib_mesh import *; import lib_mesh; from lib_plants import make_plants
T0=time.time(); scn=bpy.context.scene; load_font()

# ============ 材質 ============  scale = 每公尺重複次數
for n in ('tile_orange','brick_red','tile_pink','brick_bldg','tile_teal','paving'): mat(n,n+'.jpg',scale=.5)
mat('asphalt','asphalt.jpg',scale=.30); mat('granite_pink','granite_pink.jpg',scale=1); mat('granite_grey','granite_grey.jpg',scale=1)
mat('concrete','concrete.jpg',scale=.45); mat('concrete_dark','concrete_dark.jpg',scale=.45); mat('white_wall','white_wall.jpg',scale=.30); mat('beige','beige.jpg',scale=.30)
mat('soil','soil.jpg',scale=.42); mat('grass','grass.jpg',scale=.40); mat('bark','bark.jpg',scale=1); mat('bark_palm','bark_palm.jpg',scale=1); mat('roof_green','roof_green.jpg',scale=1); mat('solar','solar.jpg',scale=.5)
for n in ('leaf_terminalia','leaf_rain','leaf_shrub','leaf_palm','leaf_grass','leaf_litter','decals'): mat(n,n+'.png',rough=.7,cutout=True)
for n in ('ph_aircon','ph_manhole','ph_utilbox','ph_car','banner_main','banner_multi','sign_visitor','flag_a','flag_b','nosmoke','posters'): mat(n,n+'.jpg',rough=.6)
mat('led','led.jpg',rough=.5,emit=1.0)
for n,c,r,m in (('gold',(.72,.42,.06),.34,.85),('bronze',(.25,.14,.04),.45,.6),('steel',(.52,.53,.53),.30,.95),('steel_dark',(.20,.21,.205),.5,.6),('white',(.66,.66,.64),.42,0),('ac_white',(.62,.61,.57),.55,0),('black',(.022,.022,.024),.5,0),
    ('yellow',(.72,.34,.02),.42,0),('red',(.55,.03,.03),.45,0),('cone',(.80,.11,.03),.55,0),('louvre',(.16,.09,.065),.6,0),('orange',(.50,.20,.09),.8,0),('picket',(.44,.27,.24),.65,0),('fin',(.27,.25,.23),.55,.3),
    ('paint_white',(.70,.70,.68),.75,0),('paint_yellow',(.66,.44,.07),.75,0),('paint_red',(.48,.09,.08),.75,0),('paint_green',(.13,.33,.28),.85,0),('court_green',(.10,.24,.12),.8,0),('court_blue',(.10,.24,.33),.8,0),('court_red',(.36,.13,.09),.85,0),
    ('curtain',(.62,.62,.56),.95,0),('leaf_stem',(.16,.22,.08),.7,0),('win_dark',(.045,.06,.068),.06,0),('win_lit',(.05,.066,.072),.06,0),('lamp',(.9,.88,.8),.3,0),('paper',(.78,.77,.72),.8,0),('roof_red',(.30,.17,.15),.75,0),('green_box',(.06,.20,.11),.5,0)): mat(n,color=c,rough=r,metal=m)
mat('glass',color=(.10,.14,.15),rough=.04,alpha=.32); mat('signal_red',color=(.9,.03,.02),emit=2.0); mat('signal_green',color=(.02,.8,.35),emit=2.0)
make_flat(); Q=lambda:S.Q
def gz(y): return 1.0*sstep(5,40,y)      # 校內車道緩升坡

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
            M.stack('black',[(off(B,.0015),z),(off(B,.0015),z+.006)],False)
    M.stack('granite_grey',[(off(B,.02),2.02),(off(B,.10),2.08),(off(B,.10),2.28),(off(B,.05),2.30),(off(B,.05),2.46),(off(B,-.05),2.52)])
    M.quad('black',(4.345,1.75,.02),(4.345,.85,.02),(4.345,.85,1.78),(4.345,1.75,1.78))
    z=2.5; segs=[('brick_red',.42),('tile_pink',.09),('brick_red',.42),('tile_pink',.09),('brick_red',.42),('tile_pink',.09),('brick_red',.10),('tile_pink',3.82)]
    for m,h in segs: M.box(m,4.55,5.10,.2,2.4,z,z+h,'td'); M.box(m,6.20,6.75,.2,2.4,z,z+h,'td'); z+=h
    TOP=z
    for y0,y1,yy in ((.27,.3,.262),(2.3,2.33,2.338)):
        M.box('granite_pink',5.10,6.20,y0,y1,2.5,TOP)
        for x in (5.10,6.09): M.box('granite_grey',x,x+.11,min(y0,yy)-.012,y1+.01,2.5,TOP)
        for i in range(1,6): M.box('granite_grey',5.21,6.09,min(y0,yy),max(y1,yy),2.5+i*.9,2.512+i*.9)
    P=rect(4.55,6.75,.2,2.4)
    M.stack('concrete',[(off(P,.02),TOP),(off(P,.07),TOP+.05),(off(P,.07),TOP+.14),(off(P,.12),TOP+.16),(off(P,.20),TOP+.185),(off(P,.26),TOP+.22),(off(P,.26),TOP+.36),(off(P,.16),TOP+.42),(off(P,-.05),TOP+.44)])
    N=rect(4.62,6.68,.27,2.33); NZ=TOP+.42; M.stack('tile_pink',[(N,NZ),(N,NZ+.62)]); ns=(40,20,10)[Q()]
    for a,b in zip(N,N[1:]+N[:1]):      # 圓形氣窗
        L=M.edge(a,b); c=L/2; M.box('granite_grey',c-.36,c+.36,-.03,.02,NZ,NZ+.62); ring=lambda r,y:[(c+r*cos(2*pi*i/ns),y,NZ+.31+r*sin(2*pi*i/ns)) for i in range(ns)]
        M.tube('concrete_dark',ring(.2,-.04)+ring(.2,-.04)[:1],.04,8,cap=False); M.face('black',ring(.19,-.032))
        if Q()==0:
            for k in range(5): z=NZ+.17+k*.07; w=math.sqrt(max(.001,.18**2-(z-NZ-.31)**2)); M.box('concrete_dark',c-w,c+w,-.05,-.03,z-.006,z+.012)
    M.X=Matrix(); Z=NZ+.6
    M.stack('concrete',[(off(N,.0),Z),(off(N,.12),Z+.05),(off(N,.12),Z+.16),(off(N,.22),Z+.19),(off(N,.34),Z+.225),(off(N,.42),Z+.26),(off(N,.42),Z+.38),(off(N,.52),Z+.42),(off(N,.52),Z+.56),(off(N,.1),Z+.62)])
    for x in (5.18,6.12): M.tube('black',[(x,.1,2.52),(x,.02,2.62),(x+(CX-x)*.1,-.02,2.76)],.05,10); M.box('black',x-.04,x+.04,.06,.14,2.44,2.54)
    cctv(M,4.62,.12,2.85,-.6,-.8)
lods('Pillar',pillar,'Gate_Pillar',.012,2)
def ptext(M):
    e=(.022,.02,.0)[Q()]
    for i,ch in enumerate('高雄市立文山高級中學'): M.text('gold',ch,.40,(CX+.02,.225,7.66-i*.365),'kai',e)
    for ch,z in zip('縣長楊秋興題',(4.12,3.92,3.62,3.42,3.22,2.78)): M.text('gold',ch,.21,(CX-.16,.24,z),'kai',e*.6)
    M.box('red',CX-.25,CX-.07,.235,.262,2.90,3.09); M.text('gold','楊',.13,(CX-.16,.23,2.995),'kai',.0)
    M.text('gold','Wun - Shan',.27,(4.78,-.014,1.60),'serif',.012,'LEFT'); M.text('gold','Senior High School',.235,(4.92,-.014,1.33),'serif',.012,'LEFT')
    if Q()==2: return
    M.text('gold','高雄市鳳山區文衡路51號',.165,(4.80,-.012,1.12),'kai',.01*(Q()==0),'LEFT'); M.text('bronze','No.51, Wunheng Rd., Fongshan District',.092,(4.80,-.008,.96),'serif',.008,'LEFT')
lods('PillarText',ptext,'Gate_Pillar',0)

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
            M.box('concrete_dark',g,g+BW,y+.9,y+1.1,3.0,3.12); nr=(9,1,1)[Q()]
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
    lods(name,fn,'Side_Gates',.008)
def exR(M):
    M.quad('nosmoke',(7.55,1.262,.88),(7.76,1.262,.88),(7.76,1.262,1.14),(7.55,1.262,1.14)); M.quad('paper',(12.0,1.262,.90),(12.2,1.262,.90),(12.2,1.262,1.12),(12.0,1.262,1.12))
def exL(M):
    for x in (-13.4,-12.0): M.tube('steel',[(x,.7,0),(x,.7,.42),(x+.03,.7,.49),(x+.1,.7,.52),(x+.9,.7,.52),(x+.97,.7,.49),(x+1,.7,.42),(x+1,.7,0)],.025,12)
side_gate('SideGate_R',6.95,2,.35,False,exR); side_gate('SideGate_L',-17.96,2,1.6,True,exL)

# ============ 掃描物件原型 ============
def scanned(name,folder,m,pick,scale=1,fix=Matrix(),dec=(1,.35,.12)):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{HERE}/assets/{folder}/{folder}.gltf'); new=[o for o in bpy.data.objects if o not in old]; parts=[o for o in new if o.type=='MESH' and pick(o.name)]
    def fn(M):
        for o in parts:
            d=o.modifiers.new('d','DECIMATE'); d.ratio=dec[Q()]; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(d); M.add(me,fix@Matrix.Scale(scale,4)@(o.matrix_world if len(parts)>1 else Matrix(o.matrix_world.to_3x3().to_4x4())),m); bpy.data.meshes.remove(me)
    bpy.context.view_layer.update(); proto(name,fn,0)
    for o in new: bpy.data.objects.remove(o)
scanned('Aircon','exterior_aircon_unit','ph_aircon',lambda n:'rusted' not in n); scanned('Manhole','water_manhole_cover','ph_manhole',lambda n:True); scanned('UtilBox','utility_box_01','ph_utilbox',lambda n:True); scanned('Car','covered_car','ph_car',lambda n:True)
def box_of(n): me=PROTO[n+'__L0'].data; X=[v.co for v in me.vertices]; return [round(min(c[i] for c in X),2) for i in range(3)],[round(max(c[i] for c in X),2) for i in range(3)]
print('SCAN',{n:box_of(n) for n in ('Aircon','Manhole','UtilBox','Car')})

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
            M.box('glass',1.25,1.73,-.145,-.13,1.35,1.95); M.box('granite_grey',.95,2.05,-.42,0,-.05,.10)
            M.box('steel_dark',2.05,2.6,-.42,-.0,1.62,2.35); M.box('black',2.10,2.55,-.43,-.41,1.70,2.28)
            M.box('concrete',.05,1.5,-.52,0,2.32,2.40)
        else: M.box('tile_orange',0,L,0,.15,1.4,3.2)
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
lods('GuardHouse',guard,'Guard_House',.008,2)
put('Aircon',-4.62,1.72,2.42,pi/2,.78); put('Aircon',-4.62,2.35,2.42,pi/2,.70)
def barrier(M):
    M.box('yellow',-4.78,-4.40,-.42,-.06,.02,1.14); M.stack('yellow',[(rect(-4.78,-4.40,-.42,-.06),1.14),(rect(-4.72,-4.46,-.36,-.12),1.2)]); M.box('concrete',-4.86,-4.32,-.50,.02,-.05,.03); M.box('white',-4.68,-4.5,-.424,-.42,.72,.95); M.tube('black',[(-4.59,-.42,1.0),(-4.59,-.47,1.0)],.055,16); M.box('steel_dark',-4.70,-4.48,-.424,-.42,.12,.30)
M=Mesh('BarrierBox','Guard_House'); barrier(M); M.done(None,.018,3)
M=Mesh('Boom_Arm','Guard_House')
for i in range(12): M.box('white' if i%2==0 else 'red',-4.65,-4.53,-.50,-.46,1.0+i*.32,1.32+i*.32,'' if i in (0,11) else 'td')
M.done((-4.59,-.48,1.0),.008)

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
hx=SG['x']-SG['span']-.16; M=Mesh('SG_Head','Stretch_Gate'); M.box('steel',hx-.14,hx+.10,1.02,1.58,.08,.62); M.box('steel',hx-.14,hx-.09,1.02,1.58,.6,1.62); M.box('steel_dark',hx-.12,hx+.10,1.04,1.56,1.40,1.60); M.cyl('black',hx,1.3,1.58,1.62,.075,seg=20); M.cyl('red',hx,1.3,1.62,1.78,.06,.052,20); M.box('steel_dark',hx-.10,hx+.06,1.016,1.022,.12,.20)
M.quad('nosmoke',(hx-.13,1.012,.24),(hx+.09,1.012,.24),(hx+.09,1.012,.56),(hx-.13,1.012,.56))
for y in (1.08,1.52): M.tube('black',[(hx-.02,y-.03,.06),(hx-.02,y+.03,.06)],.06,16)
M.done((hx,1.3,0),.008,2)
M=Mesh('SG_Rail','Stretch_Gate'); M.box('steel_dark',-4.85,4.4,1.05,1.09,0,.012); M.box('steel_dark',-4.85,4.4,1.51,1.55,0,.012); M.done()

# ============ 地面 ============
r=3.0; X0=7.0; Y0=-10.5; arc=lambda cx,cy,r,a0,a1,n=12:[(cx+r*cos(radians(a0+(a1-a0)*i/n)),cy+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
M=Mesh('Ground','Ground')
def sheet(M,m,x0,x1,y0,y1,dz=0,nx=1,slope=True):
    ys=sorted(set([y0,y1]+[y for y in range(5,42,3) if y0<y<y1])) if slope else [y0,y1]
    for a,b in zip(ys,ys[1:]): M.face(m,[(x0,a,gz(a)+dz),(x1,a,gz(a)+dz),(x1,b,gz(b)+dz),(x0,b,gz(b)+dz)],smooth=True)
sheet(M,'asphalt',-300,300,-27,6,slope=False); sheet(M,'grass',-300,300,6,400,-.02); sheet(M,'grass',-300,300,-400,-27,-.03,slope=False)
sheet(M,'asphalt',-13.2,14,6,27,.012); sheet(M,'asphalt',-12.4,17.8,27,60,.012); sheet(M,'asphalt',2,12,60,240,.012); sheet(M,'concrete',-14,3.5,60,70.5,.02)
sheet(M,'asphalt',-6,5,-400,-27,.004,slope=False); sheet(M,'asphalt',5,200,-37,-31,.004,slope=False)       # 對面往北的路、側車道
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
strip_y(M,'paving',yy,xl,lambda y:260,.10); curb(M,[(X0,.0)]+crn+[(120,Y0)],'concrete',.2,.14); strip_y(M,'concrete',[.4,6],lambda y:7.0,lambda y:13.8,.02)
strip_y(M,'paving',[p[1] for p in reversed(crn)]+[-3],lambda y:-260,xr,.10); curb(M,[(-120,Y0)]+arc(-20-r,Y0+r,r,-90,0,12)+[(-20,-3)],'concrete',.2,.14)
strip_y(M,'concrete',[-2.6,2],lambda y:-19.8,lambda y:-11.6,.02)
bl=lambda y: 4.9+(max(0,y-20)**2)*.35; br=lambda y: -5.0-(max(0,y-20)**2)*.35
strip_y(M,'soil',[6,9,12,15,18,20,22,24],bl,lambda y:60,.08); curb(M,[(13.8,6),(4.9,6)]+[(bl(y),y) for y in (9,12,15,18,20,21,22,23,24)])
strip_y(M,'soil',[7,9,12,15,18,20,22,24],lambda y:-11.2,br,.08); curb(M,[(-11.2,24),(-11.2,7),(-5.0,7)]+[(br(y),y) for y in (9,12,15,18,20,21,22,23,24)])
strip_y(M,'concrete',[2,7,12,24],lambda y:-18.5,lambda y:-11.3,.02); strip_y(M,'soil',[-3,0,3,6],lambda y:14.2,lambda y:200,.09)
strip_y(M,'soil',[5.6,10],lambda y:-90,lambda y:-18.6,.06)
# 對街東側：人行道、矮牆、樹林
strip_y(M,'paving',[-30.5,-27],lambda y:-260,lambda y:-7.5,.12); curb(M,[(-6,-60),(-6,-29.5)]+arc(-8.6,-29.5,2.6,0,90,8)+[(-120,-26.9)],'concrete',.2,.15); strip_y(M,'paving',[-120,-30.5],lambda y:-9.2,lambda y:-6,.12)
strip_y(M,'soil',[-66,-48,-30.9],lambda y:-200,lambda y:-9.6,.16)
for a,b in (((-9.4,-30.7),(-120,-30.7)),((-9.4,-30.7),(-9.4,-66))):
    a,b=V(a),V(b); e=(b-a).normalized(); n=int((b-a).length/3)
    for i in range(n):
        p,q=a+e*(i*3+.02),a+e*(i*3+2.98); w=V((-e.y,e.x))*.2; c=[p-w,q-w,q+w,p+w]; c=c if (c[1]-c[0]).cross(c[2]-c[1])>0 else c[::-1]; M.stack('concrete',[(c,.05),(c,.52),(off(c,.03),.53),(off(c,.03),.62)])
# 對街西側：綠底自行車道、植樹帶、側車道圍籬
M.face('paint_green',[(9,-29.6,.012),(200,-29.6,.012),(200,-26.9,.012),(9,-26.9,.012)]); strip_y(M,'soil',[-31,-29.7],lambda y:11,lambda y:200,.10); strip_y(M,'paving',[-40,-37.2],lambda y:6,lambda y:200,.12); strip_y(M,'paving',[-120,-40],lambda y:5,lambda y:11,.12); curb(M,[(5,-60),(5,-40)]+arc(7.8,-40,2.8,180,90,8),'concrete',.2,.15)
for i in range(30):
    x=14+i*4; M.box('concrete',x,x+.35,-40.2,-39.85,.1,1.35)
    if i%5!=4: M.box('beige',x+.35,x+4,-40.1,-39.95,.1,.85); M.box('concrete',x+.35,x+4,-40.14,-39.91,.85,.95)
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
# 公園路：雙黃線、紅線(沿緣石與門前排水溝)、斑馬線、停止線、路名
for s in (-1,1):
    for k in (-.09,.09): line([(s*19.5,-18.6+k),(s*260,-18.6+k)],.09,'paint_yellow')
line([(260,-10.95),(7.6,-10.95),(-20,-10.95),(-260,-10.95)],.10,'paint_red'); line([(-260,-26.6),(-8.6,-26.6)],.10,'paint_red'); line([(9,-26.6),(260,-26.6)],.10,'paint_red')
M.box('concrete',-22.8,9.8,-10.8,-10.42,-.05,.008)          # 門前水溝蓋
for i in range(26): x=-22+i*1.25; M.box('steel_dark',x,x+.5,-10.72,-10.5,.0,.012) if i%4==1 else M.box('black',x,x+.10,-10.66,-10.56,.0,.0095)
paint([(14.2,-26.5),(18.2,-26.5),(18.2,-11.1),(14.2,-11.1)],'paint_green',.010)
for sx,x0 in ((1,14.4),(-1,-18.0)):
    for i in range(12): y=-26.1+i*1.28; paint([(x0,y),(x0+3.6,y),(x0+3.6,y+.55),(x0,y+.55)])
    line([(x0+(4.9 if sx>0 else -1.3),-18.4 if sx>0 else -11.2),(x0+(4.9 if sx>0 else -1.3),-26.3 if sx>0 else -18.8)],.35); line([(x0+(5.2 if sx>0 else -1.6),-22.3 if sx>0 else -14.8),(x0+(18 if sx>0 else -14.4),-22.3 if sx>0 else -14.8)],.12)
for i in range(9): x=-5.2+i*1.18; paint([(x,-33.2),(x+.5,-33.2),(x+.5,-30.0),(x,-30.0)])
line([(-5.6,-34.6),(-.3,-34.6)],.35); line([(-.3,-35),(-.3,-120)],.10,'paint_yellow'); line([(-.5,-35),(-.5,-120)],.10,'paint_yellow')
for (x,y,rot) in ((-8.6,-16.2,-pi/2),(9.2,-20.6,pi/2)):       # 路面「公園路」與方向橢圓
    T0_=Matrix.Translation((x,y,.016))@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((1,1.35,1,1)); M.X=T0_
    for i,ch in enumerate('公園路'): M.text('paint_white',ch,1.35,(0,0,0),'hei',0,T=Matrix.Translation((0,(1-i)*-1.45 if False else (i-1)*1.45,0))@Matrix.Scale(1.35,4))
    M.face('paint_white',[(1.05*cos(2*pi*k/28),3.05+.62*sin(2*pi*k/28),0) for k in range(28)]); M.face('asphalt',[(-.35,2.75,.003),(.35,2.75,.003),(0,3.4,.003)]); M.X=Matrix()
for x,y in ((6.0,-2),(5.8,-3.4),(5.9,-5),(5.6,-7),(-10.5,-3.4),(-12,-3.9),(-13.5,-3.3)):
    for k in range(3): line([(x+k*.18-.2,y-.08),(x+k*.18-.1,y+.1)],.05,'paint_red')
    line([(x-.3,y),(x+.35,y+.03)],.05,'paint_red')
def planter(P,h=.55):
    M.stack('concrete_dark',[(P,-.05),(P,h)],False); M.stack('tile_pink',[(off(P,.012),h*.45),(off(P,.012),h*.65)],False); M.stack('concrete_dark',[(off(P,.03),h),(off(P,.045),h+.015),(off(P,.045),h+.075),(off(P,.03),h+.09),(off(P,-.18),h+.09),(off(P,-.18),h-.05)],False); M.face('soil',[(*p,h-.04) for p in off(P,-.18)])
planter([(14.4,.6)]+arc(16.2,-1.6,1.8,180,270,10)+[(23.4,-3.2),(23.4,2.6),(14.4,2.6)]); planter([(-28,-2.6)]+arc(-20.4,-.8,1.8,-90,0,10)+[(-18.6,5.6),(-28,5.6)])
c=arc(-2.4,58.5,4.2,0,352.5,47); M.stack('brick_red',[(c,.9),(c,1.75)],False); M.stack('tile_pink',[(off(c,.1),1.75),(off(c,.1),1.9)]); M.face('soil',[(*p,1.92) for p in off(c,-.4)])
# 球場與操場
for x0,m in ((-7.5,'court_green'),(-24,'court_blue'),(-40.5,'court_blue'),(-57,'court_blue')):
    sheet(M,'court_red',x0-1,x0+15.5,70.5,102,.03); sheet(M,m,x0,x0+14.3,72.5,100,.045); cx=x0+7.15; zz=lambda y:.055
    for P in ([(x0+.3,73),(x0+14,73),(x0+14,99.5),(x0+.3,99.5),(x0+.3,73)],[(x0+.3,86.25),(x0+14,86.25)],arc(cx,86.25,1.8,0,360,28),arc(cx,74.5,6.2,0,180,24),arc(cx,98,6.2,180,360,24),[(cx-2.4,73),(cx-2.4,78.8),(cx+2.4,78.8),(cx+2.4,73)],[(cx-2.4,99.5),(cx-2.4,93.7),(cx+2.4,93.7),(cx+2.4,99.5)]): line(P,.06,z=.055)
sheet(M,'court_blue',-61,8.4,102,125,.03)
def ann(m,r0,r1,z):
    for i in range(36):
        a,b=pi+pi*i/36,pi+pi*(i+1)/36; M.face(m,[(-26+r0*cos(a),137+r0*sin(a),1+z),(-26+r1*cos(a),137+r1*sin(a),1+z),(-26+r1*cos(b),137+r1*sin(b),1+z),(-26+r0*cos(b),137+r0*sin(b),1+z)])
    for s in (-1,1): M.face(m,[(-26+s*r0,137,1+z),(-26+s*r1,137,1+z),(-26+s*r1,220,1+z),(-26+s*r0,220,1+z)][::s])
ann('court_red',23,32,.05); ann('grass',0,23,.05)
for k in range(1,7): ann('paint_white',23+k*1.28,23.05+k*1.28,.058)
M.done()

# 貼花：裂縫、修補、油漬、輪胎痕、牆面水痕、青苔 (4x4 圖集)
M=Mesh('Decals','Ground'); random.seed(4)
def dq(c,x,y,w,h,a=0,z=.018):
    e,f=V((cos(a),sin(a),0))*w/2,V((-sin(a),cos(a),0))*h/2; p=V((x,y,gz(y)+z+random.random()*.004)); u,v=c%4/4,1-(c//4+1)/4; M.face('decals',[p-e-f,p+e-f,p+e+f,p-e+f],[(u+.003,v+.003),(u+.247,v+.003),(u+.247,v+.247),(u+.003,v+.247)])
for _ in range(60): dq(random.randrange(4),R(-50,50),R(-26,-1.5) if random.random()<.8 else R(-60,-28),R(3,7),R(3,7),R(0,6.28)) if True else 0
for _ in range(14): dq(random.randrange(4),R(-3.6,3.8),R(3,24),R(2.5,5),R(2.5,5),R(0,6.28),.024)
for x,y,w,h in ((-6,-21.5,3.2,1.5),(4.2,-14,2.2,3.2),(-26,-15,5,1.4),(23,-13.6,4,1.6),(-1.6,9,1.6,2.6),(38,-22,6,1.5),(1.8,-40,2,6)): dq(random.choice((4,5)),x,y,w,h,0,.012 if y<5 else .022)
for _ in range(26): dq(random.choice((6,7,11)),R(-45,45),R(-26,-1.5),R(1.2,3.6),R(1.2,3.6),R(0,6.28),.016)
for _ in range(10): dq(6,R(20,60),random.choice((-12.3,-25)),R(.7,1.3),R(.7,1.3),R(0,6.28),.016)
for x,y,a,l in ((-1.2,-5,.05,12),(-3,-14.6,1.55,20),(8,-22.6,1.59,22),(-1.6,14,.03,16)): dq(random.choice((8,9)),x,y,2.0,l,a,.015 if y<5 else .023)
for _ in range(16): dq(10,random.choice((R(8,40),R(-45,-21))),R(-9.8,-1),R(1.5,4),R(1.5,4),R(0,6.28),.108)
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

# 圍牆與海報
def wall(M):
    M.box('concrete_dark',23.8,200,-3.2,-3.0,0,.9); M.box('concrete',23.8,200,-3.26,-2.94,.9,1.0)
    for i in range(4):
        x=25+i*15.6; M.box('steel_dark',x-.05,x+15.05,-3.28,-3.2,1.0,2.95); M.quad('posters',(x,-3.29,1.06),(x+15,-3.29,1.06),(x+15,-3.29,2.9),(x,-3.29,2.9))
        if Q()<2:
            for k in range(6): M.box('steel',x+k*3-.03,x+k*3+.03,-3.33,-3.2,.95,3.05)
    if Q()<2:
        for i in range(60): x=24.4+i*1.1; M.box('orange',x-.12,x+.12,-3.215,-3.2,.35,.6)
    M.box('concrete_dark',-200,-28,-3.2,-3.0,0,.9); M.box('concrete',-200,-28,-3.26,-2.94,.9,1.0)
    for i in range(0,(180,60,0)[Q()]): x=-29-i*(.28 if Q()==0 else .84); M.box('steel_dark',x-.012,x+.012,-3.11,-3.09,1.0,2.0,'td')
    for z in (1.1,1.95): M.box('steel_dark',-80,-28,-3.115,-3.085,z,z+.03)
lods('PosterWall',wall,'Surroundings',.006)

# ============ 校舍 ============
def win(M,x0,x1,z0,z1,n=2,d=-.03,f=.06):
    M.face('win_lit' if R(0,1)<.35 else 'win_dark',[(x0,d,z0),(x1,d,z0),(x1,d,z1),(x0,d,z1)]); o=.07 if Q()==0 else .04
    for z in (z0,z1-f): M.box('white',x0,x1,d-o,d,z,z+f)
    for k in range(n+1): x=x0+(x1-x0-f)*k/n; M.box('white',x,x+f,d-o*(1 if k in (0,n) else .6),d,z0,z1)
    if Q()==0:
        M.box('concrete',x0-.06,x1+.06,d-.12,d,z0-.07,z0)
        if z1-z0>1.5: M.box('white',x0,x1,d-.05,d,z1-.62,z1-.57)
        if R(0,1)<.5: q=R(.3,1); M.face('curtain',[(x0+f,d-.002,mix(z1,z0,q)),(x1-f,d-.002,mix(z1,z0,q)),(x1-f,d-.002,z1-f),(x0+f,d-.002,z1-f)])
MB=rect(-47,-14.5,10,22); FH=3.6; MH=FH*4+.8; NB=7; MBW=(47-14.5)/NB
def main_b(M):
    H=MH; bw=MBW; M.stack('brick_bldg',[(MB,-.2),(MB,H)]); L=M.edge(MB[0],MB[1])
    for i in range(NB):
        x=i*bw; M.box('brick_bldg',x-.25,x+.35,-.55,0,0,H); M.box('concrete',x+.35,x+bw-.25,-.12,0,0,.5)
        if Q()<2: M.cyl('ac_white',x+.42,-.08,0,H,.05,seg=8)
        for q in range(4): M.box('tile_teal',x+.6+q*1.0,x+1.3+q*1.0,-.03,0,.75,1.15)
        for f in range(4):
            z=f*FH+.3; win(M,x+.55,x+1.35,z+1.0,z+2.8,1); win(M,x+1.7,x+3.6,z+.9,z+2.8,2)
            if f and (i+f)%4!=3:
                a,b=x+1.5,x+3.8; M.box('white_wall',a,b,-1.15,-.02,z-.35,z+.75); n=(18,13,0)[Q()]
                for k in range(n): q=a+.05+k*(b-a-.15)/max(1,n-1); M.box('picket',q,q+.05,-1.10,-1.05,z+.75,z+1.45+.18*(k%2),'td')
                M.box('picket',a,b,-1.09,-1.06,z+1.2,z+1.25)
                for s,t in ((a+.05,a+.6),(b-.6,b-.05)): M.stack('white_wall',[(rect(s,t,-.9,-.02),z+2.35),(rect(s,t,-1.1,-.02),z+2.9)])
                M.box('white_wall',a+.05,b-.05,-1.1,-.02,z+2.9,z+3.1)
            elif f==0:
                for k in range((14,14,0)[Q()]): q=x+1.7+k*.145; M.box('white',q,q+.04,-.5,-.45,.5,3.2,'td')
                for z_ in (.5,1.8,3.15): M.box('white',x+1.65,x+3.65,-.51,-.44,z_,z_+.05)
    L=M.edge(MB[1],MB[2])
    M.box('louvre',3.0,3.12,-.45,0,4.6,H-.8); M.box('louvre',6.4,6.52,-.45,0,4.6,H-.8)
    for i in range(44): z=4.7+i*.21; M.box('louvre',3.1,6.42,-.40,-.28,z,z+.10)
    for f in range(4):
        z=f*FH+.9
        for x in (7.6,9.8): M.face('black',[(x,-.02,z),(x+1.7,-.02,z),(x+1.7,-.02,z+2.0),(x,-.02,z+2.0)]); M.box('white_wall',x-.05,x+1.75,-.14,0,z-.12,z); M.box('picket',x,x+1.7,-.08,-.03,z+.75,z+.82)
        M.box('tile_teal',.3,2.6,-.03,0,z-.7,z-.4)
        if f: win(M,.6,2.3,z,z+1.8,2)
    M.X=Matrix(); M.stack('tile_teal',[(off(MB,.05),H-.05),(off(MB,1.25),H+.25),(off(MB,1.3),H+.45)]); a=off(MB,1.3); q=[(*p,H+.45) for p in a]; rl,rr=(-41,16,H+4.2),(-20.5,16,H+4.2)
    for F in ([q[0],q[1],rr,rl],[q[1],q[2],rr,rr],[q[2],q[3],rl,rr],[q[3],q[0],rl,rl]): roof_face(M,F,.46,.085,False,.55)
    M.tube('roof_green',[rl,rr],.16,8)
lods('Building_Main',main_b,'Buildings',.012)
for i in range(NB):
    for f in range(4):
        if (i*3+f)%4 in (0,1): put('Aircon',-47+i*MBW+4.05,9.55,f*FH+(2.6 if f else 2.3),0,.85)
GY=rect(-68,-12.5,27,58)
def gym(M):
    M.stack('tile_teal',[(GY,-.2),(GY,12.4)]); M.stack('white_wall',[(off(GY,.25),12.4),(off(GY,.25),13.2),(off(GY,-.4),13.2),(off(GY,-.4),12.9)])
    for e in range(4):
        L=M.edge(GY[e],GY[(e+1)%4]); n=int(L//4.2)
        for i in range(n):
            x=(i+.5)*L/n
            for f in range(3): z=1.0+f*3.8; win(M,x-1.3,x+1.3,z+.9,z+2.7,3); M.box('white_wall',x-1.5,x+1.5,-.5,0,z+2.8,z+2.95); (M.box('brick_red',x-1.5,x+1.5,-.04,0,z-.5,z+.75) if (i//2)%2 else None)
            M.box('brick_red',i*L/n-.3,i*L/n+.3,-.3,0,0,12.6)
    M.X=Matrix()
    for i in range(4):
        for j in range(2):                                     # 太陽能板屋頂 (見空拍圖)
            x0,y0=-66.5+i*12.6,28.5+j*14; M.face('solar',[(x0,y0,13.3+j*.55),(x0+11.8,y0,13.3+j*.55),(x0+11.8,y0+13,13.85-j*.55),(x0,y0+13,13.85-j*.55)])
    for i in range(5): M.box('steel',-66.6+i*12.6-.45,-66.6+i*12.6-.35,28.5,55.5,12.9,13.4)
lods('Building_Gym',gym,'Buildings',.012)
WB=rect(19,112,29,41)
def west(M):
    M.stack('beige',[(WB,0),(WB,14.8)]); L=M.edge(WB[0],WB[1]); nb=23
    for f in range(4):
        z=1.0+f*3.5; M.box('white_wall',-.3,L+.3,-2.2,0,z+3.1,z+3.45); M.box('tile_teal',-.3,L+.3,-2.24,-2.2,z+3.05,z+3.3); M.face('black',[(0,-.02,z),(L,-.02,z),(L,-.02,z+3.0),(0,-.02,z+3.0)])
        for i in range(nb+1): x=i*L/nb; M.box('white_wall',x-.2,x+.2,-2.1,-1.7,z,z+3.1); (win(M,x+.5,x+3.5,z+.9,z+2.6,3,-.05) if i<nb else None)
        M.box('white_wall',0,L,-2.15,-2.0,z+.95,z+1.05); M.box('white_wall',0,L,-2.15,-2.0,z,z+.15); n=(276,184,0)[Q()]
        for i in range(n): x=(i+.5)*L/n; M.box('white_wall',x-.07,x+.07,-2.12,-2.02,z+.15,z+.95,'td')
        if Q()==2: M.face('white_wall',[(0,-2.05,z+.15),(L,-2.05,z+.15),(L,-2.05,z+.95),(0,-2.05,z+.95)])
        roof_face(M,[(-.3,-2.75,z+3.2),(L+.3,-2.75,z+3.2),(L+.3,-2.2,z+3.5),(-.3,-2.2,z+3.5)],.60,.085,True,.6)
    M.X=Matrix(); a=[(x,y-1.0 if y<35 else y) for x,y in off(WB,1.8)]
    for x0,x1,m in ((a[0][0],57,'roof_red'),(57,a[1][0],'roof_green')):
        roof_face(M,[(x0,a[0][1],14.7),(x1,a[0][1],14.7),(min(x1,110),35.5,17.5),(max(x0,21),35.5,17.5)],.7,.08,False,2.0,m); roof_face(M,[(x1,a[2][1],14.7),(x0,a[2][1],14.7),(max(x0,21),35.5,17.5),(min(x1,110),35.5,17.5)],.7,.08,False,2.0,m)
    C=rect(58,72,26,43); M.stack('white_wall',[(C,14),(C,19)]); c=off(C,1.2)
    for i in range(4): roof_face(M,[(*c[i],19),(*c[(i+1)%4],19),(65,34.5,22.5),(65,34.5,22.5)],.6,.08,False,.8)
lods('Building_West',west,'Buildings',.012)
def tower(M,x0,x1,y0,y1,h,m,fl=3.6,wx=1.4,wz=1.7,step=4,bal=False):
    P=rect(x0,x1,y0,y1); M.stack(m,[(P,0),(P,h)]); M.stack('concrete',[(off(P,.3),h),(off(P,.3),h+1)])
    for e in range(4):
        L=M.edge(P[e],P[(e+1)%4]); n=int(L//step)
        for f in range(1,int(h//fl)):
            z=f*fl+.9; M.box('white_wall',0,L,-.12,0,z-.45,z-.2)
            for i in range(n):
                x=(i+.5)*L/n
                M.face('win_lit' if R(0,1)<.4 else 'win_dark',[(x-wx,-.03,z),(x+wx,-.03,z),(x+wx,-.03,z+wz),(x-wx,-.03,z+wz)])
                if Q()<2: M.box('white',x-.05,x+.05,-.08,-.03,z,z+wz,'td'); M.box('white',x-wx-.05,x+wx+.05,-.10,-.03,z-.08,z,'d')
                if bal and i%2 and Q()<2: M.box(m,x-wx-.3,x+wx+.3,-.9,0,z-.35,z+.55)
    M.X=Matrix()
def campus(M):
    tower(M,18,110,60,72,10.8,'white_wall'); tower(M,-140,-90,70,86,9,'brick_bldg'); tower(M,22,45,76,118,14.4,'beige'); P=off(rect(22,45,76,118),1.5)
    for F in ([(*P[0],15.4),(*P[1],15.4),(33.5,88,20)],[(*P[1],15.4),(*P[2],15.4),(33.5,106,20),(33.5,88,20)],[(*P[2],15.4),(*P[3],15.4),(33.5,106,20)],[(*P[3],15.4),(*P[0],15.4),(33.5,88,20),(33.5,106,20)]): M.face('louvre',F)
lods('Campus_Back',campus,'Buildings',0,levels=3)

# ============ 對街 (依街景與空拍圖) ============
def rounded(x0,x1,y0,y1,rad,n):            # 東南角(路口側)為大圓弧
    return [(x0,y0)]+[(x1,y0),(x1,y1)]+[(x0+rad+rad*cos(radians(90+90*i/n)),y1-rad+rad*sin(radians(90+90*i/n))) for i in range(n+1)]
def garage(M):                              # 長庚停車場：混凝土樓板 + 垂直格柵
    n=(24,14,7)[Q()]; P=rounded(12,66,-112,-46,17,n)
    for f in range(6): z=f*3.2; M.stack('beige',[(P,z+2.5),(P,z+3.5)]); M.stack('black',[(off(P,-2.2),z-.1),(off(P,-2.2),z+2.6)],False)
    M.stack('concrete_dark',[(off(P,.55),19.4),(off(P,.75),19.5),(off(P,.75),19.9),(off(P,.55),20.0)]); O=off(P,.55); st=(.42,.55,1.3)[Q()]
    for i in range(len(O)):
        a,b=V(O[i]),V(O[(i+1)%len(O)]); L=(b-a).length
        if i in (0,1) or L<.05: continue
        e=(b-a)/L; k=max(1,round(L/st))
        for j in range(k): p=a+e*(j+.5)*L/k; M.X=Matrix.Translation((*p,0))@Matrix.Rotation(math.atan2(e.y,e.x),4,'Z'); M.box('fin',-.05,.05,-.14,.14,1.0 if (j//9)%5 else 3.4,19.5,'td') if Q()<2 else M.box('fin',-.2,.2,-.1,.1,1.0,19.5,'td')
    M.X=Matrix()
lods('Garage',garage,'Surroundings',0)
def hospital(M):
    P=rect(-104,-20,-150,-84); H=44; M.stack('white_wall',[(P,0),(P,H)]); M.stack('white_wall',[(off(P,.3),H),(off(P,.3),H+1.2)]); M.box('white_wall',-90,-60,-130,-100,H,H+6)
    for e in range(4):
        L=M.edge(P[e],P[(e+1)%4]); n=int(L//7)
        for f in range(10):
            z=4+f*3.9; M.box('concrete',0,L,-.10,0,z-.9,z-.78)
            for i in range(n):
                x=(i+.5)*L/n
                for k in (-1.6,.2): M.face('win_dark',[(x+k,-.03,z+.5),(x+k+1.4,-.03,z+.5),(x+k+1.4,-.03,z+1.7),(x+k,-.03,z+1.7)])
    M.X=Matrix(); tower(M,78,176,-104,-70,41,'beige',3.7,1.5,1.6,4.6,True); tower(M,190,240,-90,-30,26,'concrete',4,1.6,2); tower(M,-220,-150,-140,-80,30,'beige'); tower(M,-60,20,-260,-220,36,'beige'); tower(M,60,130,-240,-190,30,'white_wall')
    M.box('fin',-22,14,-100,-96,5.6,5.9); M.box('fin',-22,14,-100,-96,8.6,8.9)                               # 跨路空橋
    for i in range(19): x=-22+i*2; M.box('fin',x-.06,x+.06,-96.1,-95.9,5.9,8.6,'td')
    M.box('win_dark',-22,14,-99.6,-96.2,5.9,8.6)
lods('Hospital',hospital,'Surroundings',0)

def skyline(M):                            # 校園南側與四周的遠景街屋，只用一級
    for i in range(46):
        a=2*pi*i/46+R(-.05,.05); d=R(255,330); x,y=d*cos(a),d*sin(a)*.95+20
        if y<-120: continue
        w,l,h=R(14,30),R(12,22),R(9,30)*(1.4 if i%5==0 else 1); m=random.choice(('beige','white_wall','concrete','beige','brick_bldg')); P=rect(x-w/2,x+w/2,y-l/2,y+l/2); M.stack(m,[(P,0),(P,h)]); M.box('concrete',x-3,x+3,y-3,y+3,h,h+3)
        for e in range(4):
            L=M.edge(P[e],P[(e+1)%4])
            for f in range(int(h//3.4)): M.face('win_dark',[(.8,-.05,f*3.4+1),(L-.8,-.05,f*3.4+1),(L-.8,-.05,f*3.4+2.5),(.8,-.05,f*3.4+2.5)])
        M.X=Matrix()
M=Mesh('Skyline','Surroundings'); random.seed(8); skyline(M); M.done()

# ============ 小物 ============
def cone(M):
    M.box('cone',-.19,.19,-.19,.19,0,.03); M.tube('cone',[(0,0,.03),(0,0,.05),(0,0,.28)],.13,18,cap=False,rs=[.145,.128,.085]); M.tube('white',[(0,0,.28),(0,0,.44)],.086,18,.059,False); M.tube('cone',[(0,0,.44),(0,0,.68),(0,0,.70)],.058,18,rs=[.058,.026,.020])
proto('Cone',cone,.006)
CONES=[(-4.35,4.0),(-4.45,4.6),(-4.4,5.3),(9.6,-4.2),(10.6,-4.8),(11.6,-3.9),(12.4,-4.5),(-13.2,-4.6),(-15.4,-4.9),(-17.6,-4.4)]
for i,(x,y) in enumerate(CONES): put('Cone',x,y,.10 if x>5 else 0,i*.7)
def lamp(M):
    M.cyl('steel_dark',0,0,0,3.9,.05,.04,12); M.cyl('steel_dark',0,0,0,.25,.12,.09,14); M.X=Matrix.Translation((0,0,3.95))@Matrix.Rotation(.35,4,'X'); M.box('solar',-.4,.4,-.28,.28,0,.04); M.box('steel',-.42,.42,-.3,.3,-.03,0); M.X=Matrix()
    M.box('lamp',-.12,.12,-.5,-.1,3.62,3.68); M.box('steel_dark',-.6,.6,-.015,.015,3.2,3.23); M.box('steel_dark',-.6,.6,-.015,.015,1.7,1.72); n=(8,3,1)[Q()]
    for x,m in ((-.58,'flag_a'),(.08,'flag_b')):                # 布旗帶皺摺
        for i in range(n):
            f=lambda t:(-.02+.03*sin(t*7+x)*sin(t*pi)); z0,z1=1.75+1.43*i/n,1.75+1.43*(i+1)/n; y0,y1=f(i/n),f((i+1)/n); u=((0,i/n),(1,i/n),(1,(i+1)/n),(0,(i+1)/n))
            M.face(m,[(x,y0,z0),(x+.5,y0,z0),(x+.5,y1,z1),(x,y1,z1)],list(u),True); M.face(m,[(x+.5,y0+.01,z0),(x,y0+.01,z0),(x,y1+.01,z1),(x+.5,y1+.01,z1)],list(u),True)
proto('LampPost',lamp); LAMPS=[(-5.7,15),(5.6,15),(-5.7,8.4),(5.6,22)]
for x,y in LAMPS: put('LampPost',x,y,gz(y))
def hoop(M): M.cyl('steel_dark',0,0,0,3.3,.09); M.tube('steel_dark',[(0,0,2.6),(0,-.55,3.2)],.05,8); M.box('white',-.9,.9,-.6,-.55,2.7,3.8); M.box('red',-.3,.3,-.61,-.6,2.9,3.3); M.tube('cone',[(.23*cos(2*pi*i/16),-.85+.23*sin(2*pi*i/16),2.95) for i in range(17)],.012,6,cap=False)
proto('Hoop',hoop)
for x0 in (-7.5,-24,-40.5,-57): put('Hoop',x0+7.15,72.0,1.03,pi); put('Hoop',x0+7.15,100.4,1.03,0)
def light(M):                               # 懸臂號誌：立桿在原點，懸臂朝 -Y
    M.cyl('concrete',0,0,0,.25,.2); M.tube('steel',[(0,0,.2),(0,0,4.6),(0,-.10,5.1),(0,-.35,5.55),(0,-.8,5.9),(0,-1.4,6.08),(0,-4.2,6.2)],.09,14,.055)
    M.X=Matrix.Translation((0,-4.2,6.0)); M.box('black',-.12,.12,-.75,.75,-.2,.2)
    for s in (-1,1):
        for i in range(3):
            y=-.5+i*.5; ns=(12,7,4)[Q()]
            for k in range(ns if Q()<2 else 0): a,b=-.25+pi*1.16*k/ns,-.25+pi*1.16*(k+1)/ns; P=lambda t,x:(s*x,y+.165*cos(t),.165*sin(t)); M.face('black',[P(a,.12),P(b,.12),P(b,.32),P(a,.32)],smooth=True)
            M.tube('signal_green' if i==2 else 'black',[(s*.12,y,0),(s*.135,y,0)],.14,16)
    M.X=Matrix(); M.box('black',-.12,.12,-.5,-.12,2.4,3.2); M.box('signal_red',-.13,.13,-.42,-.2,2.85,3.1)
proto('TrafficLight',light)
for x,y,r in ((20.5,-9.6,0),(-20.6,-9.4,0),(-11.5,-28.2,pi),(12.5,-29.2,pi)): put('TrafficLight',x,y,.1,r)
def pole(M):
    for i in range(5): M.tube('yellow' if i%2 else 'black',[(0,0,i*.4),(0,0,i*.4+.4)],.132,14,cap=False)
    M.cyl('concrete',0,0,2.0,8.6,.13,.09,14); M.box('red',-.18,.18,-.16,-.14,2.2,3.0); M.box('steel',-.42,-.14,-.1,.1,4.2,4.8); M.box('steel',-.16,.16,-.2,-.1,6.6,7.5); M.box('steel',.1,.3,-.1,.1,5.7,6.5); M.tube('steel',[(0,0,7.6),(0,-.8,7.9),(0,-2.2,8.05)],.04,8); M.box('lamp',-.12,.12,-2.8,-2.2,8.0,8.1); M.box('steel',-.7,.7,-.04,.04,8.2,8.28)
    for x in (-.6,-.2,.2,.6): M.cyl('ac_white',x,0,8.28,8.42,.035,seg=8)
    if Q()<2:
        for z in (2.05,3.1,4.1,4.9,5.6): M.tube('steel',[(.135*cos(2*pi*k/14),.135*sin(2*pi*k/14),z) for k in range(15)],.008,4,cap=False)
        M.tube('black',[(.14,.02,0),(.135,.03,3),(.12,.03,6.6)],.018,6)
proto('Pole',pole); POLES=[(16.4,-9.7),(-20.4,-8.2),(56,-9.7),(-58,-9.6),(98,-9.7),(-100,-9.6)]
for x,y in POLES: put('Pole',x,y,.1)
def wires(M):
    P=sorted(POLES); n=(16,8,4)[Q()]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        for k in ((-.6,-.2,.2,.6) if Q()<2 else (-.6,.6)): M.tube('black',[(mix(x0,x1,i/n)+k*0,mix(y0,y1,i/n)+k*.35,8.5-.9*4*(i/n)*(1-i/n)*(1+abs(k)*.2)) for i in range(n+1)],.013,4,cap=False,raw=True)
    for x,y in ((16.4,-9.7),(-20.4,-8.2)): M.tube('black',[(x,mix(y,-46,i/n),8.3-1.2*4*(i/n)*(1-i/n)) for i in range(n+1)],.013,4,cap=False,raw=True)
    M.tube('black',[(mix(-20.4,-11,i/n),mix(-8.2,2,i/n),6.6-1.6*i/n-.5*4*(i/n)*(1-i/n)) for i in range(n+1)],.011,4,cap=False,raw=True)
lods('Wires',wires,'Props',0)
def shelter(M):
    for x in (-27.4,-24.2): M.box('steel_dark',x-.05,x+.05,-8.2,-8.1,.1,2.6)
    M.box('steel_dark',-27.8,-23.8,-9.4,-7.9,2.6,2.72); M.box('glass',-27.3,-24.3,-8.17,-8.13,.5,2.3); M.box('steel',-27.0,-24.6,-8.75,-8.35,.52,.58); M.box('white',-23.7,-22.7,-8.2,-8.05,.4,2.4)
    for x in (-26.6,-25.0): M.box('steel_dark',x-.04,x+.04,-8.6,-8.5,.1,.52)
    M.box('green_box',-19.55,-19.15,-8.0,-7.65,.95,1.6); M.cyl('green_box',-19.35,-7.8,.1,.98,.05,seg=10)        # 郵筒
lods('Shelter',shelter,'Props',.008)
put('UtilBox',-21.4,-9.3,.1,0,1.25); put('UtilBox',-22.0,-9.3,.1,0,1.1)
for x,y in ((-8.5,-20.2),(-2.0,-13.5),(12,-15.5),(26,-20.5),(-34,-14),(1.2,16),(-1.5,-48)): put('Manhole',x,y,gz(y)-.055 if y>5 else -.055,x)
for x,y,r in ((31,-12.4,pi/2),(37.2,-12.5,pi/2),(58,-12.4,-pi/2),(42,-25.2,-pi/2),(49,-25.3,pi/2),(-36,-12.4,pi/2),(-52,-25.2,-pi/2)): put('Car',x,y,.02,r)
def bollard(M): M.stack('concrete',[(rect(-.9,.9,-.35,.35,.05),0),(rect(-.9,.9,-.35,.35,.05),.72),(rect(-.8,.8,-.25,.25,.05),.80)])
proto('Block',bollard,.03,2)
for x in (15,24.5,34,43.5,53): put('Block',x,-30.3,.08)

# ============ 植栽 ============
make_plants(); random.seed(21)
def tree(n,x,y,s=1,z=None): put(n,x,y,gz(y) if z is None else z,R(0,6.28),(s*R(.94,1.06),)*2+(s*R(.93,1.07),))
for i,(x,y,k) in enumerate([(7.2,8.6,0),(8.4,12.4,1),(6.6,16.6,2),(9.6,18.6,0),(12.4,8.6,1),(12.8,14.6,2),(-7.4,9.0,1),(-7.0,13.2,0),(-8.9,17.4,2),(-7.2,20.6,1),(17.5,18,0),(18,9.5,2),(24,17,1),(30,20,0)]): tree(f'Terminalia_{k}',x,y)
for i,(x,y,s) in enumerate([(18.4,-7.4,1.12),(27.5,-8,1),(37,-8,1.02),(47,-8,.95),(58,-8,1),(70,-8,1),(82,-8,.95),(94,-8,1),(-21.2,-7.0,1.14),(-20.6,3.6,.95),(-32.5,-8,1),(-43,-8,1),(-54,-8,1),(-67,-8,1),(-80,-8,.95),(-93,-8,1),(26,6,1),(38,9,1.05),(52,6,1.05),(66,12,1),(80,8,1),(96,14,1)]): tree(f'Rain_{i%2}',x,y,s,.08)
for i in range(14): tree(f'Rain_{i%2}',13.5+i*8.6+R(-1.2,1.2),-30.3,R(.52,.64),.08)                      # 對街西側行道樹 (較矮)
for i in range(17):                                                                                      # 對街小葉欖仁林
    for j in range(6): tree(f'Terminalia_{(i*2+j)%3}',-12.5-i*5.4+R(-.9,.9),-33.5-j*5.6+R(-.9,.9),R(.82,1.06),.12)
for i in range(9): tree(f'Terminalia_{i%3}',-8.0,-70-i*8,R(.8,.95),.1); tree(f'Rain_{i%2}',8.2,-52-i*9,R(.5,.62),.1)
for i in range(26): tree(f'Rain_{i%2}',-82+R(-9,6),8+i*7.4,R(.75,1.1)); 
for i in range(16): tree(f'Rain_{i%2}',116+R(-3,10),-2+i*9,R(.8,1.1))
for i in range(12): tree(f'Rain_{i%2}',48+i*6,50+R(-3,4),R(.6,.9))
for i in range(44): tree(f'Rain_{i%2}',-150+i*7+R(-2,2),196+R(-6,10)-abs(i-22)*.8,R(.8,1.25))
for x,y,k in ((-20.2,1.2,0),(-22.4,2.6,1),(-25.5,.8,0),(-14.8,8.2,1),(15.8,1.4,1)): put(f'Palm_{k}',x,y,.4 if x<-18 or x>14 else 0,R(0,6),1.1)
sh=[(15.6+i*1.25,R(-1.2,1.4),.5,1.0) for i in range(6)]+[(15.4+i*1.3,3.6+R(-.6,.6),0,1.35) for i in range(12)]+[(16+i*1.5,5.4+R(-.6,.6),0,1.6) for i in range(12)]+[(5.9+R(-.2,.5),7+i*1.35,None,.55) for i in range(12)]+[(7.4+R(-.5,.6),7.4+i*1.5,None,.6) for i in range(10)]+[(-6.1-R(0,.5),7.8+i*1.3,None,.6) for i in range(12)]+[(-19.8-i*1.0,R(-1.4,-.2),.45,.75) for i in range(8)]+[(-19.6-i*1.2,4.4,.45,1.0) for i in range(8)]+[(-5+i*1.4,58.5+R(-1.8,1.8),1.9,.9) for i in range(5)]+[(8+i*2.2,22.6+R(-.6,.4),None,1.1) for i in range(8)]+[(26+i*2.4,.7+R(-.5,1.5),0,1.35) for i in range(26)]+[(-30-i*2.6,.6+R(-.4,1.4),0,1.2) for i in range(20)]+[(-19.5-i*2.3,8+R(-.8,.8),None,.9) for i in range(12)]
for i,(x,y,z,s) in enumerate(sh): put(f'Shrub_{i%3}',x,y,gz(y)+.05 if z is None else z,R(0,6.28),(s*R(.9,1.15),s*R(.9,1.15),s*R(.8,1)))
def scatter(n,zone,names,s0,s1,z=.08):
    x0,x1,y0,y1=zone
    for _ in range(n): x,y=R(x0,x1),R(y0,y1); put(random.choice(names),x,y,gz(y)+z,R(0,6.28),R(s0,s1))
Gs=['Grass_0','Grass_0','Grass_0','Grass_1']
for z,n in (((5.4,14,6.4,23),420),((-10.8,-5.4,7.4,23),260),((14.6,40,-2.6,5.6),520),((-40,-18.8,6,9.6),200)): scatter(n,z,Gs,.6,1.15)
scatter(170,(14.8,23,-2.8,2.3),Gs,.6,1.1,.5); scatter(130,(-27.6,-19,-2,5.2),Gs,.6,1.1,.5); scatter(420,(-60,-10,-60,-31.2),Gs,.6,1.1,.16); scatter(90,(11.5,70,-30.9,-29.8),Gs,.5,.9,.1)
Ls=['Litter_0','Litter_1','Litter_2']
for z,n,h in (((7.4,40,-10.1,-1),70,.104),((-45,-20.6,-10.1,-3.4),50,.104),((-4.8,4.8,6,24),34,.02),((-20,9,-10.3,-1.5),34,.006),((9,45,-12.6,-10.7),36,.006),((-45,-9,-12.6,-10.7),30,.006),((5.4,14,6.4,23),60,.09),((-10.8,-5.4,7.4,23),36,.09),((-60,-8,-30.3,-27.2),60,.124),((-40,-10,-55,-31.5),90,.17),((-50,-7,-26.8,-25.6),30,.006)): scatter(n,z,Ls,.7,1.3,h)

# ============ 輸出 ============
import json
OUT=HERE+'/build'; os.makedirs(OUT,exist_ok=True); WEB=os.path.join(HERE,'..','web','public','models'); os.makedirs(WEB,exist_ok=True)
objs=[o for o in scn.objects if o.type=='MESH']; tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
json.dump(dict(instances=INST,sideGates=SIDE,stretch=SG,lamps=[[x,y,gz(y)] for x,y in LAMPS],poles=POLES,palette=PAL,paletteNames=list(FLAT)),open(WEB+'/scene.json','w'),separators=(',',':'))
def export(name,sel):
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',use_selection=True,export_yup=True,export_lights=False,export_cameras=False,export_animations=False,export_skins=False,export_morph=False,export_vertex_color='ACTIVE',export_materials='EXPORT')
near=lambda o:o.name.endswith('__L0'); plant=lambda o:o.name.startswith(('I_Terminalia','I_Rain','I_Shrub','I_Palm','I_Grass','I_Litter'))
keep={}                                                      # GLB 只帶材質名稱，貼圖由網頁端以 KTX2 另外載入
for n,m in MATS.items():
    nt=m.node_tree; keep[n]=[(l.from_socket,l.to_socket) for l in nt.links if l.to_node.type=='BSDF_PRINCIPLED']
    for l in [l for l in nt.links if l.to_node.type=='BSDF_PRINCIPLED']: nt.links.remove(l)
bpy.context.view_layer.update(); export('base',[o for o in objs if not near(o)]); export('detail',[o for o in objs if near(o)])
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
    for i,(x,y,z,rz,sx,sy,sz) in enumerate(L): place(PROTO[f'{n}__L{0 if n.split("_")[0] in ("Cone","LampPost","Aircon","TrafficLight","Pole","Car") or (abs(x)<30 and -20<y<25) else 1}'].data,f'{n}_{i}','Instances',(x,y,z),rz,(sx,sy,sz))
for g in SIDE: place(PROTO['GateLeaf__L0'].data,'GateLeaf_'+g['name'],'Instances',(g['x'],g['y'],0),g['r'])
for i in range(SG['n']+1): place(PROTO['SG_Arch__L0'].data,f'SG_Arch_{i:02d}','Instances',(SG['x']-i*d,SG['y'],0))
for i in range(SG['n']):
    for k in range(8): s=1 if k&1 else -1; o=place(PROTO['SG_Brace__L0'].data,f'SG_Brace_{i:02d}_{k}','Instances',(SG['x']-(i+.5)*d,SG['y']+(SG['w']+.03*s if k&4 else -SG['w']+.03*s),.46 if k&2 else 1.02)); o.rotation_euler=(0,s*math.asin(d/SG['L']),0)
for c in ('LOD1','LOD2','Proto'):
    lc=bpy.context.view_layer.layer_collection.children[c]; lc.exclude=True
w=bpy.data.worlds.new('Sky'); scn.world=w; w.use_nodes=True; nt=w.node_tree; t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(HERE+'/assets/sky/kloofendal_48d_partly_cloudy_puresky.hdr'); nt.links.new(t.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.8
sd=bpy.data.lights.new('Sun','SUN'); sd.energy=5; sd.angle=.01; sd.color=(1,.95,.86); so=bpy.data.objects.new('Sun',sd); so.rotation_euler=(radians(42),radians(-12),radians(-28)); scn.collection.objects.link(so)
cd=bpy.data.cameras.new('Camera'); cd.lens=27; co=bpy.data.objects.new('Camera',cd); co.location=(.1,-21,1.75); co.rotation_euler=(radians(98),0,0); scn.collection.objects.link(co); scn.camera=co
scn.render.engine='BLENDER_EEVEE'; scn.render.resolution_x,scn.render.resolution_y=1360,1020; scn.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/wunsan_gate.blend',compress=True,relative_remap=True); print(f'DONE {time.time()-T0:.0f}s')
if '--render' in sys.argv: scn.eevee.taa_render_samples=16; scn.render.filepath=HERE+'/preview.png'; bpy.ops.render.render(write_still=True)

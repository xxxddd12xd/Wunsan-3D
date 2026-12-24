"""植栽原型。樹枝與葉卡先記錄成清單，再依 LOD 輸出：越遠葉卡越少、越大，外形保持一致。
頂點色不是顏色，而是資料：R=環境遮蔽 G=葉片擺動權重 B=擺動相位"""
from lib_mesh import *
class Tree:
    def __init__(t,leaf,bark='bark'): t.leaf=leaf; t.bark=bark; t.tubes=[]; t.cards=[]
    def limb(t,pts,r,r1,seg,rs=None,ao=.8): t.tubes.append((pts,r,r1,seg,rs,ao))
    def card(t,p,d,s,c,shade,cells=(0,1,2,3),roll=.55,up=.55,droop=.25): t.cards.append((V(p),V(d).normalized(),s,V(c),shade,random.choice(cells),R(-roll,roll),up,droop*R(.4,1.4),random.random(),R(0,1)))
    def emit(t,M,grid=2):
        M.rich=True; Q=S.Q; keep,grow,rmin=((1,1,0),(.42,1.46,.030),(.13,2.45,.07))[Q]
        for pts,r,r1,seg,rs,ao in t.tubes:
            if r<rmin: continue
            if Q: seg=max(3,round(seg*(.6,.34)[Q-1])); k=max(1,len(pts)//(6,4)[Q-1]+(Q>1)); idx=sorted(set(list(range(0,len(pts),k))+[len(pts)-1])); pts=[pts[i] for i in idx]; rs=rs and [rs[i] for i in idx]
            M.tube(t.bark,pts,r,seg,r1,False,vs=1 if r<.1 else 2,rs=rs,raw=True,col=[(ao,0,0)]*len(pts))
        for p,d,s,c,sh,cell,roll,up,dr,rnd,ph in t.cards:
            if rnd>keep: continue
            s*=grow; w=d.cross(V((0,0,1))); w=w.normalized() if w.length>.05 else V((1,0,0)); w.rotate(Quaternion(d,roll)); down=w.cross(d); down=-down if down.z>0 else down
            n=((p+d*s*.5-c).normalized()+V((0,0,up))).normalized(); u0,v0=(cell%grid)/grid,1-(cell//grid+1)/grid; e=1/grid; h=s*.5
            P=lambda a,b:p+d*(s*b*(1-dr*b*.25))+w*(h*a)+down*(s*dr*b*b*.55)
            C=lambda b:(min(1,sh*(.78+.22*b)),.15+.85*b,ph)
            for b0,b1 in (((0,.5),(.5,1)) if Q==0 else ((0,1),)):
                M.face(t.leaf,[P(-1,b0),P(1,b0),P(1,b1),P(-1,b1)],[(u0,v0+e*b0),(u0+e,v0+e*b0),(u0+e,v0+e*b1),(u0,v0+e*b1)],True,[n]*4,[C(b0),C(b0),C(b1),C(b1)])
def flare(n,r0,r1,k=.75): return [r0*(1-i/(n-1))+r1*i/(n-1)+r0*k*math.exp(-i*1.9) for i in range(n)]      # 樹基外擴
def at(P,t): t=min(.9999,max(0,t))*(len(P)-1); return mix(P[int(t)],P[int(t)+1],t%1)
def terminalia(H,Rm):
    """小葉欖仁：筆直主幹、分層輪生的水平枝"""
    T=Tree('leaf_terminalia'); o=V((0,0,0)); tr=[V((0,0,-.35)),V((0,0,.05)),V((0,0,.35))]; n=11
    for i in range(1,n+1): o+=V((R(-.10,.10),R(-.10,.10),0)); tr.append(V((o.x,o.y,.35+(H-.35)*i/n)))
    m=len(tr); T.limb(tr,.21,.03,14,[r for r in flare(m,.21,.03)],.75); z=H*.30
    trunk=lambda z:at(tr,next((i-1+(z-tr[i-1].z)/(tr[i].z-tr[i-1].z) for i in range(1,m) if tr[i].z>=z),m-1)/(m-1))
    while z<H*.985:
        f=max(0,(z/H-.30)/.70); rad=Rm*max(.13,1-f**2.3)*mix(.80,1,min(1,f*4)); nb=5 if f<.75 else 4; a0=R(0,6.28)
        for b in range(nb):
            a=a0+2*pi*b/nb+R(-.35,.35); d=V((cos(a),sin(a),0)); L=rad*R(.62,1.12); p=trunk(z+R(-.35,.35)); wx=[V((R(-.09,.09),R(-.09,.09),R(-.05,.05))) for _ in range(7)]
            pts=[p+d*L*t+V((0,0,L*(.60*t-.36*t*t)))+wx[i]*L*.35*t for i,t in enumerate((0,.12,.28,.46,.64,.82,1))]; T.limb(pts,mix(.075,.026,f),.008,6); C=V((0,0,z-1.4)); nt=max(5,int(L*2.7))
            for i in range(nt):
                t=mix(.24,1,(i+R(0,.6))/nt); q=at(pts,t); sg=1 if i%2 else -1; a2=a+sg*R(.45,1.05); l2=L*(1.10-t)*R(.40,.66)+.30; dz=R(-.02,.20); e=q+V((cos(a2),sin(a2),dz))*l2; mid=mix(q,e,.5)+V((0,0,R(0,.07))); T.limb([q,mid,e],.014,.005,4)
                ns=max(3,int(l2*3.7)); sh=mix(.50,1.0,t)*mix(.80,1.05,f)
                for w in range(ns):
                    v=(w+R(.3,1))/ns; pp=at([q,mid,e],v); a3=a2+R(-.95,.95); T.card(pp,(cos(a3),sin(a3),R(-.12,.22)),R(.56,.88),C,sh*R(.86,1.1),roll=.42)
            T.card(pts[-1],d+V((0,0,.05)),R(.8,1.1),C,mix(.8,1.05,f))
        z+=mix(1.35,.75,f)*R(.85,1.15)
    return T
def rain(H,Rm,lean):
    """雨豆樹：低處分叉、多主枝、傘狀樹冠"""
    T=Tree('leaf_rain'); C=V((lean[0]*2,lean[1]*2,H*.42)); k0=H/11
    def grow(p,d,L,r,dep):
        n=6; pts=[p]
        for i in range(n): d=(d+V((R(-.20,.20),R(-.20,.20),R(-.07,.13)))).normalized(); pts.append(pts[-1]+d*L/n)
        T.limb(pts,r,r*.60,max(4,13-dep*2)); e=pts[-1]
        if dep>=3:
            for _ in range(12 if dep==5 else 4):
                q=at(pts,R(.25,1)); a=R(0,6.28)
                if q.z<H*.40: continue                    # 低處不長葉，人行道淨空
                h=min(1,max(0,(q.z-H*.42)/(H*.52))); T.card(q+V((R(-.4,.4),R(-.4,.4),R(-.1,.25)))*k0,V((cos(a),sin(a),R(-.15,.35)))+d*.7,R(.80,1.22)*k0,C,mix(.42,1.05,h)*R(.88,1.1),roll=.5,droop=.35)
        if dep<5:
            nb=3 if dep in (1,2) else 2; ax0=R(0,6.28)
            for i in range(nb):
                a=R(.34,.74); ax=d.orthogonal(); ax.rotate(Quaternion(d,ax0+2*pi*i/nb+R(-.5,.5))); nd=d.copy(); nd.rotate(Quaternion(ax,a)); fl=.10+.09*dep; nd=V((nd.x*(1+fl),nd.y*(1+fl),max(nd.z,.10)*(1-fl*.75))).normalized(); grow(e,nd,L*R(.62,.80),r*.60,dep+1)
            if dep>=2: q=at(pts,R(.45,.7)); a=R(0,6.28); grow(q,(d*.5+V((cos(a),sin(a),.25))).normalized(),L*.55,r*.38,max(dep+1,4))
    b=[V((0,0,-.35)),V((0,0,.05)),V((lean[0]*.08,lean[1]*.08,H*.05)),V((lean[0]*.3,lean[1]*.3,H*.12)),V((lean[0]*.7,lean[1]*.7,H*.19)),V((lean[0],lean[1],H*.25))]; T.limb(b,.38*k0,.28*k0,16,[r*k0 for r in (.62,.52,.41,.37,.33,.30)],.72)
    for i in range(4): a=2*pi*i/4+R(-.35,.35); grow(b[-1]-V((0,0,.12)),V((cos(a)*.8+lean[0]*.2,sin(a)*.8+lean[1]*.2,.85)).normalized(),Rm*.36,.20*k0,1)
    return T
def shrub(n,rx,rz,cells):
    T=Tree('leaf_shrub')
    for _ in range(n): a=R(0,6.28); h=R(0,1); r=math.sqrt(1-h*h*.9)*R(.25,.8); T.card((cos(a)*r*rx,sin(a)*r*rx,h*rz*.72-.08),V((cos(a)*.8,sin(a)*.8,R(.35,1.1))),R(.42,.68)*rx*1.05,V((0,0,-.35)),mix(.42,1.05,h**.8)*mix(.75,1.05,r),cells,.8,.45,.2)
    return T
def grass(n,cells,s=.42):
    T=Tree('leaf_grass')
    for i in range(n): a=2*pi*i/n+R(-.4,.4); T.card((cos(a)*.05,sin(a)*.05,-.02),(cos(a)*.34,sin(a)*.34,1),R(.8,1.2)*s,V((0,0,-2)),R(.8,1.05),cells,.3,1.6,.5)
    return T
def palm_emit(M,H):
    M.rich=True; Q=S.Q; lx,ly=R(-.4,.4),R(-.4,.4); tr=[V((lx*(i/8)**2,ly*(i/8)**2,H*i/8-.25*(i==0))) for i in range(9)]; M.tube('bark_palm',tr,.15,(14,8,5)[Q],.10,False,vs=1,rs=flare(9,.145,.10,.5),raw=True,col=[(.8,0,0)]*9); t=tr[-1]
    for i in range(34):
        a=i*2.4; el=mix(1.3,-.85,i/33); d=V((cos(a)*cos(el),sin(a)*cos(el),sin(el))); L=R(.75,1.1); e=t+d*L; ph=R(0,1); k=mix(1.05,.45,i/33)
        if Q==2 and i%2: continue
        if Q<2: M.tube('leaf_stem',[t,mix(t,e,.5)+V((0,0,.08)),e],.016,(5,3)[Q],.010,False,vs=1,raw=True,col=[(k,0,ph),(k,.2,ph),(k,.4,ph)])
        s=V((-sin(a),cos(a),0)); f=(d+V((0,0,-.30))).normalized(); up=s.cross(f); up=up if up.z>0 else -up; n=V((d.x,d.y,.9)).normalized(); w=.92*(1.3 if Q==2 else 1); g=(6,2,2)[Q]; gy=(4,1,1)[Q]
        def P(x,y): return e+s*(w*x)+f*(w*(y*2-.96))-up*(w*(.22*x*x+.30*max(0,y-.5)**2*2+.10*abs(x)*y))
        for ix in range(g):
            for iy in range(gy):
                x0,x1,y0,y1=-1+2*ix/g,-1+2*(ix+1)/g,.10+.90*iy/gy,.10+.90*(iy+1)/gy; C=lambda y:(k,.3+.7*y,ph); M.face('leaf_palm',[P(x0,y0),P(x1,y0),P(x1,y1),P(x0,y1)],[(.5+x0/2,y0),(.5+x1/2,y0),(.5+x1/2,y1),(.5+x0/2,y1)],True,[n]*4,[C(y0),C(y0),C(y1),C(y1)])
def litter_emit(M):
    """1.6m 見方的落葉，每片都是微捲的真實幾何"""
    M.rich=True
    for i in range((26,14,7)[S.Q]):
        x,y=random.gauss(0,.42),random.gauss(0,.42); a=R(0,6.28); s=R(.045,.085)*(1,1.3,1.8)[S.Q]; d=V((cos(a),sin(a),0)); w=V((-sin(a),cos(a),0))*.42; c=random.choice([q for q in range(16) if q!=7]); u,v=c%4/4,1-(c//4+1)/4; z=R(.004,.012); k=R(.75,1.05); lift=R(.1,.45)*s
        o=V((x,y,z)); M.face('leaf_litter',[o-w*s*2,o+w*s*2,o+w*s*2+d*s*2+V((0,0,lift)),o-w*s*2+d*s*2+V((0,0,lift*R(0,1)))],[(u,v),(u+.25,v),(u+.25,v+.25),(u,v+.25)],True,[V((0,0,1))]*4,(k,0,0))
def make_plants():
    def add(name,f): 
        random.seed(zlib.crc32(name.encode())); T=f(); proto(name,lambda M:T.emit(M))
    for i,(h,r) in enumerate([(13,5.6),(14.5,6.2),(12,5.2)]): add(f'Terminalia_{i}',lambda:terminalia(h,r))
    for i,(h,r,l) in enumerate([(11,7.4,(.8,-.3)),(12,8.0,(-.7,-.5))]): add(f'Rain_{i}',lambda:rain(h,r,l))
    add('Shrub_0',lambda:shrub(95,.95,1.05,(0,1))); add('Shrub_1',lambda:shrub(80,1.3,1.6,(2,3))); add('Shrub_2',lambda:shrub(85,1.1,1.3,(0,1,2)))
    add('Grass_0',lambda:grass(5,(0,1,2))); add('Grass_1',lambda:grass(6,(3,),.6))
    for i,h in enumerate((5.4,4.3)): proto(f'Palm_{i}',lambda M:palm_emit(M,h))
    for i in range(3): proto(f'Litter_{i}',litter_emit)

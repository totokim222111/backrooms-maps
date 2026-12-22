"""house.py: the whole house. build() -> list of pieces dict(name, kan, zone, mesh, dyn) ; every kan is one piece."""
import numpy as np, sys
from kit import *
from plan import *
import plan, hanok as hk
from parts import *
P_=[]
def piece(name,kan,zone,**k): m=Mesh(); P_.append(dict(name=name,kan=kan,zone=zone,mesh=m,**k)); return m
S,N_,E_,W_=(0,-1),(0,1),(1,0),(-1,0)
def box_room(m,n,sides,ceilk='paper',mt='jangpan',h=H,posts=True,seed=None):
    """floor, ceiling, four posts and the walls that belong to this kan. sides: dict S/N/E/W -> (kind, options); inside vector looks into the room"""
    r=KAN[n]; x0,x1,y0,y1=r['x']-r['w']/2,r['x']+r['w']/2,r['y']-r['d']/2,r['y']+r['d']/2; z=r['z']; sd=n if seed is None else seed
    floor(m,x0,x1,y0,y1,z,mt); ceil(m,x0,x1,y0,y1,z+h,ceilk)
    if posts: [post(m,x,y,z,z+h) for x in (x0,x1) for y in (y0,y1)]
    for k,(a,b,i) in dict(S=((x0,y0),(x1,y0),N_),N=((x0,y1),(x1,y1),S),W=((x0,y0),(x0,y1),E_),E=((x1,y0),(x1,y1),W_)).items():
        if k in sides:
            kd,op=(sides[k],{}) if isinstance(sides[k],str) else sides[k]; op=dict(op); wall(m,a,b,z,op.pop('inside',i),kd,seed=sd*4+'SNWE'.index(k),h=h,**op)
    return r
G=lambda em=1.,**k:('glow',dict(em=em,**k)); O=lambda **k:('open',k)
# ================================================================ 1..9  gate, court in the snow, veranda
def snowroof(m,L,S_,Hh,z,sg,lift,sag,cap=None,top=0.,seed=0,thick=.15):
    """a blanket of snow on a roof slope, a little short of the edge, the waves of the tiles still showing"""
    x=np.linspace(-L/2+.05,L/2-.05,int(L/.12)+1); t=np.r_[np.linspace(top,.93,int(S_/.22)+2),.955,.965]; XX,TT=np.meshgrid(x,t); XX=XX if cap is None else np.sign(XX)*np.minimum(np.abs(XX),cap(TT)); up=lift*(np.abs(XX)/(L/2))**2.6*np.clip(TT,0,1)**1.3+.10*(np.abs(XX)/(L/2))**2.2; e=np.array([1.]*(len(t)-2)+[.55,.0])[:,None]; edge=.03*noise(XX*1.3,TT*0+seed,seed)
    zz=z+hk.roof_height(TT,Hh,sag)+up+(thick*(.8+.5*fbm(XX*.8,TT*S_*.8+seed,seed,3))+.018*np.cos(XX/.31*2*np.pi)*np.clip((TT-.3)/.5,0,1))*e; yy=-sg*S_*(TT+edge*(TT>.9))*(1+.035*(np.abs(XX)/(L/2))**2.5); g=np.stack([XX,yy,zz],-1); m.grid(g,'snow',flip=sg<0,u=np.stack([XX,TT*S_],-1))
def roof(L,S_,Hh,z,wall_,kind='palzak',lift=.34,snow=True,**k):
    m=Mesh(); m.step=.3
    if kind=='palzak':
        hk.palzak(m,L,S_,Hh,z,wall_,lift=lift,sag=.26,lime=False,limetip=True,timber=('wood',WOOD),plank=(.95,.92,.85),**k); tg=.42; xg=L/2-S_*(1-tg); cap=lambda t:np.where(np.asarray(t)<tg,xg,L/2-S_*(1-np.asarray(t)))
        if snow:
            for s in (1,-1): snowroof(m,L,S_,Hh,z,s,lift,.26,cap=cap,seed=int(L*10)+s)
            for sx in (1,-1): q=Mesh(); snowroof(q,2*S_,S_,Hh,z,1,lift,.26,cap=lambda t:S_*np.asarray(t),top=tg,seed=int(L*7)+sx); m.add(q,rot(90 if sx>0 else -90,at=(sx*(L/2-S_),0,0)))
    else:
        hk.gable(m,L,S_,Hh,z,wall_,lift=lift,sag=.22,lime=False,limetip=True,timber=('wood',WOOD),board=('board',WOOD),plank=(.95,.92,.85),rh=.3,**k)
        if snow: [snowroof(m,L,S_,Hh,z,s,lift,.22,seed=int(L*10)+s) for s in (1,-1)]
    if snow: e=L/2-S_*.62 if kind=='palzak' else L/2-.1; xx=np.linspace(-e,e,40); m.tube(np.stack([xx,0*xx,z+Hh+(.42 if kind=='palzak' else .34)+.02*np.sin(xx*3)+.10*(np.abs(xx)/(L/2))**2.2],-1),[.05]+[.12]*38+[.05],'snow',10)
    return m
def snowh(x,y): return .05+.05*fbm(np.asarray(x)*.35,np.asarray(y)*.35,3,4)+.012*fbm(np.asarray(x)*3.,np.asarray(y)*3.,5,3)
def snowground(m,x0,x1,y0,y1,z0=0.,step=.16,dents=()):
    nx,ny=int((x1-x0)/step)+1,int((y1-y0)/step)+1; x,y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); z=z0+snowh(x,y)
    for (a,b,yaw) in dents:
        u,v=(x-a)*np.cos(yaw)-(y-b)*np.sin(yaw),(x-a)*np.sin(yaw)+(y-b)*np.cos(yaw); d=np.sqrt((u/.062)**2+(v/.14)**2); z=z-.055*np.exp(-np.clip(d,0,9)**4)+.012*np.exp(-((d-1.35)/.3)**2)
    m.grid(np.stack([x,y,z],-1),'snow',u=np.stack([x,y],-1),flip=True)
def walk(a,b,n,side=.09):
    a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); q=np.array([-d[1],d[0]]); g=np.random.default_rng(4); yaw=np.arctan2(d[0],d[1]); return [(*(a+(b-a)*(i+.5)/n+q*side*(-1)**i+g.normal(0,.015,2)),yaw) for i in range(n)]
def yardwall(m,a,b,h=1.7,t=.36):
    """stone wall with a small tiled roof under snow"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); q=Mesh(); q.step=.25; q.box((0,-t/2,-.05),(L,t/2,h),'blockwall',along='z',drop='z+z-'); r=Mesh(); r.step=.3
    for s in (1,-1): hk.slope(r,L,.42,.24,h+.10,s,.03,0.,tile=.24); snowroof(r,L,.42,.24,h+.10,s,0.,.03,seed=int(L*3),thick=.07)
    q.add(r,move(L/2,0,0)); e=(b-a)/L; n=np.array([-e[1],e[0]]); M=np.eye(4); M[:3,0]=[*e,0]; M[:3,1]=[*n,0]; M[:3,3]=[*a,0]; m.add(q,M)
def outside():
    m=piece('ground',0,'court'); path=walk((0.12,-13.),(0.1,-1.8),17)+walk((.1,1.9),(0.05,9.7),12); snowground(m,-3.2,3.2,-14.,-1.5,dents=[d for d in path if d[1]<-1],step=.05); snowground(m,-3.2,3.2,1.5,10.6,dents=[d for d in path if d[1]>1],step=.05)
    for x0,x1,y0,y1 in ((-40,-3.2,-30,-1.5),(3.2,40,-30,-1.5),(-3.2,3.2,-30,-14.),(-8,-3.2,1.5,10.6),(3.2,23.5,1.5,10.6),(-60,-8.,1.5,60),(23.5,60,1.5,60)): snowground(m,x0,x1,y0,y1,step=.22 if x1-x0<30 else .5)
    m=piece('gate',1,'gate'); m.step=.2; floor(m,-1.5,1.5,-1.35,1.35,.12,'granite',.12,c=(.8,.8,.82)); m.quad([[-1.5,-1.35,-.1],[1.5,-1.35,-.1],[1.5,-1.35,.12],[-1.5,-1.35,.12]],'granite'); m.quad([[1.5,1.35,-.1],[-1.5,1.35,-.1],[-1.5,1.35,.12],[1.5,1.35,.12]],'granite')
    for x in (-1.5,1.5):
        for y in (-1.35,0,1.35): post(m,x,y,.05,3.55,.14)
        wall(m,(x,-1.35),(x,1.35),.12,(1 if x<0 else -1,0),'mid',h=3.2,c=WOOD)
    for y in (-1.35,1.35,0): m.box((-1.75,y-.1,3.3),(1.75,y+.1,3.6),'wood',c=WOOD,step=.3)
    m.box((-1.5,-.08,.12),(1.5,.08,.26),'wood',c=WOOD); m.box((-1.5,-.07,2.75),(1.5,.07,2.93),'wood',c=WOOD); m.quad([[-1.5,-.02,2.93],[1.5,-.02,2.93],[1.5,-.02,3.3],[-1.5,-.02,3.3]],'hanji'); m.quad([[1.5,.02,2.93],[-1.5,.02,2.93],[-1.5,.02,3.3],[1.5,.02,3.3]],'hanji')
    for sx in (-1,1):                                                             # heavy plank leaves, swung inwards
        q=Mesh(); q.step=.2
        for k in range(5): q.box((k*.262,-.03,.27),((k+1)*.262-.006,.03,2.74),'board',c=tuple(np.array(WOOD)*(.9+.07*(k*7%3))),along='z')
        for zz in (.6,1.5,2.4): q.box((0,.03,zz-.05),(1.3,.075,zz+.05),'wood',c=DARKW)
        a=np.radians(74); d=np.array([-sx*np.cos(a),np.sin(a)]); M=np.eye(4); M[:2,0]=d; M[:2,1]=[-d[1],d[0]]; M[0,3]=sx*1.34; M[1,3]=.06; m.add(q,M)
    ceil(m,-1.5,1.5,-1.35,1.35,3.55,'rx',step=.25); m.add(roof(4.6,2.55,1.15,3.55,1.35,'gable',lift=.22))
    smear(m,(-1.5,-1.35-.145,1.62),(0,-1,0),.30,.62,'smear'); smear(m,(1.5,-1.35-.145,1.45),(0,-1,0),.30,.56,'smear',True); [smear(m,(sx*1.93,-1.415,1.75),(0,-1,0),.55,.55,'smear2',sx>0) for sx in (-1,1)]
    for x in (-1.12,1.12): lantern(m,x,-1.62,2.18,1.0,.9,w=.10,h=.40); m.tube([[x,-1.62,2.62],[x,-1.62,3.3]],.004,'iron',4,c=(.3,.3,.3))
    bowl(m,.34,-1.06,.12,.95,3,spoon=35)
    for sx in (-1,1):                                                             # ranges to both sides of the gate
        m=piece('range%+d'%sx,0,'court'); m.step=.22; x0,x1=sx*1.64,sx*(1.64+4*K); lo,hi=min(x0,x1),max(x0,x1); m.box((lo,-1.45,-.05),(hi,-1.25,1.25),'blockwall',along='z'); m.box((lo,-1.41,1.25),(hi,-1.29,2.55),'plaster',c=(.95,.94,.9)); m.box((lo,-1.45,2.4),(hi,-1.25,2.6),'wood',c=WOOD)
        for i in range(5): xx=sx*(1.64+i*K); post(m,xx,-1.35,-.05,2.6,.12); post(m,xx,1.35,-.05,2.6,.12)
        for i in range(4): a,b=sorted((sx*(1.64+i*K),sx*(1.64+(i+1)*K))); wall(m,(a,1.35),(b,1.35),.2,(0,1),'mid' if i%2 else 'win',seed=i+9*sx+20,em=.0 if i else .55,h=2.35,pat='grid'); m.box((a,1.2,-.1),(b,1.5,.2),'granite')
        m.add(roof(4*K+.9,2.35,1.0,2.62,1.35,'gable',lift=.14),move(sx*(1.64+2*K+.1),0,0))
    for i in range(-2,9):                                                         # main house: lit wall, veranda
        n=2+i if i>=0 else 201; m=piece('ver%d'%i,n,'court'); x=i*K; a,b=x-K/2,x+K/2
        if i<8: wall(m,(a,12.6),(b,12.6),FL,S,'glow',seed=40+i,em=[1.,.95,1.,.9,1.,1.,.25,1.,.95,.9,.9][i+2],pat='tti',top='lit')
        P=[[a,11.1,FL],[b,11.1,FL],[b,12.6,FL],[a,12.6,FL]]; m.quad(P,'maru',u=[[p[1],p[0]] for p in P],step=.075); m.box((a,11.02,FL-.2),(b,11.1,FL+.005),'wood',c=WOOD)
        for xx in ((a,) if i<8 else (a,b)): post(m,xx,11.1,.12,FL+2.5,.10); post(m,xx,12.6,.12,FL+2.62,.10); m.box((xx-.07,11.1,FL+2.3),(xx+.07,12.6,FL+2.46),'wood',c=WOOD)
        m.box((a,12.5,FL+2.33),(b,12.7,FL+2.5),'wood',c=WOOD,step=.3); m.quad([[a,12.6,FL+2.5],[b,12.6,FL+2.5],[b,12.6,FL+3.75],[a,12.6,FL+3.75]],'plaster',c=(.92,.89,.83))
        m.box((a,11.0,FL+2.28),(b,11.2,FL+2.5),'wood',c=WOOD,step=.3); m.lathe([(.2,-.02),(.2,.06),(.15,.12)],'granite',4,o=(a,11.1,.0)); m.box((a,12.5,-.05),(b,12.7,FL),'granite',along='x',step=.25)
    m=piece('mainwest',0,'court'); wall(m,(-2.5*K,12.6),(-2.5*K,15.3),FL,W_,'mid',h=2.5)
    m=piece('patchcourt',0,'court')                                                # ground close to the walls; pack.py gives it the light of the snow beside it
    for x0,x1,y0,y1 in ((-40,-3.2,-1.6,1.6),(3.2,40,-1.6,1.6),(-8,23.5,10.6,10.75),(-8,-6.7,10.6,15.3),(22.9,23.5,10.6,60),(-8,-7,15.3,60)): snowground(m,x0,x1,y0,y1,step=.4 if y1<2 or y1>16 else .07 if y1<11 else .2)
    m=piece('stone',0,'court'); m.step=.2; m.stone([[-.75,10.25],[.75,10.25],[.72,10.95],[-.72,10.95]],-.05,.32,'granite',bev=.03); m.box((-6.9,10.72,-.1),(23.2,11.35,.12),'granite',c=(.9,.9,.92),along='x',step=.25)
    m=piece('mainroof',0,'court'); m.add(roof(31.6,3.55,1.75,FL+2.62,.62,'palzak',lift=.42,rh=.42),move(8.1,13.2,0))
    m=piece('mainback',0,'inner')                                                  # back of the main house towards the inner court
    for i in range(-2,8): a,b=i*K-K/2,i*K+K/2; wall(m,(a,15.3),(b,15.3),FL,(0,1),'mid' if i%3 else 'win',seed=80+i,em=.0 if i!=3 else .5,h=2.5,pat='grid'); post(m,a,15.3,.05,FL+2.6,.10)
    m.box((-6.8,15.2,-.05),(20.2,15.4,FL),'granite',along='x',step=.25)
    m=piece('yard',0,'court'); yardwall(m,(-8.2,1.0),(-8.2,12.)); yardwall(m,(23.7,1.0),(23.7,15.))
    m=piece('inground',0,'inner'); snowground(m,-7.,20.3,15.3,23.9,step=.2); m=piece('inwall',0,'inner'); yardwall(m,(-7.,14.),(-7.,33.),h=2.0)
    m=piece('patchinner',0,'inner'); snowground(m,-7,20.3,23.9,26.,step=.2); snowground(m,-7,22.9,26.,60,step=.5)
    m=piece('jars',202,'inner'); m.step=.25; m.box((-.9,17.0,-.05),(11.6,22.5,.28),'granite',along='x'); snowground(m,-.8,11.5,17.1,22.4,z0=.24,step=.16); g=np.random.default_rng(9)      # 99 jars
    for j in range(9):
        for i in range(11): k=g.uniform(.52,.66)*(1.18 if j<3 else 1.); jar(m,-.2+i*1.09+g.uniform(-.05,.05),17.4+j*.58+g.uniform(-.03,.03),.28,k,tuple(np.array((.17,.095,.06))*g.uniform(.8,1.4)),n=16)
    import trees as tr                                                             # persimmon tree, bare, the last fruit left for the birds
    m=piece('tree',0,'court'); t=tr.Tree(12); t.limb((0,0,-.25),(.10,-.06,1),5.0,.16,0,dict(tr.OAK,depth=4,kids=((8,9),(4,5),(3,5),(2,3)),seg=(.4,.35,.3,.25),low=2.0,taper=(.93,.8,.85,.85),len=((.38,.6),(.45,.65),(.45,.65),(.45,.7)))); q=Mesh(); q.add(t.bake('bark',0,(.62,.58,.56))); g=np.random.default_rng(5)
    for P,R,l in t.limbs:
        if l in (1,2) and len(P)>3: q.tube(P[1:]+Z*(R[1:,None]*.75+.006),np.maximum(R[1:]*.75,.007),'snow',5)
    for i in g.choice(len(t.tips),44,replace=False): p=t.tips[i][0]; k=g.uniform(1.0,1.3); q.lathe([(.0005,-.070*k),(.030*k,-.066*k),(.054*k,-.040*k),(.054*k,-.012*k),(.036*k,.004*k),(.0005,.002)],'fruit',10,o=p-Z*.02,c=(1.35,.42,.05)); q.lathe([(.020*k,.004),(.014*k,.014),(.0005,.018)],'snow',8,o=p-Z*.02)
    m.add(q,move(6.9,5.4,0))
# ================================================================ 10..20 rooms
def rooms():
    things={10:'desk',11:'ink',12:'chest',13:'flowers',14:'brazier',16:'desk',17:'chest',18:'ink',20:'flowers'}
    for n in range(10,21):
        m=piece('r%d'%n,n,'rooms'); r=KAN[n]; x,y=r['x'],r['y']; north=n<15; pt=['tti','grid','tti','wide'][n%4]; ck='paper' if n%4 else ('ry' if north else 'rx')
        if n==10: sd=dict(S=O(inside=S),W=G(.55,pat=pt),E=G(1.,pat=pt),N=O(inside=S))
        elif north: sd=dict(W=G([1.,.8,1.,.6][n%4],pat=pt),E=G([.8,1.,.55,1.][n%4],pat=pt,top='lit'),N=O(inside=S,pat='tti'))
        elif n==15: sd=dict(E=G(1.,top='lit'),N=G(.9,pat='grid'),W=O(inside=E_))
        else: sd=dict(N=G([1.,.7,1.,.9][n%4],pat=pt,top='lit' if n%2 else 'hanji'),S=('win',dict(em=.35,pat='grid')) if n%2 else G(.5,pat=pt))
        if 15<n<20: sd['W']=O(inside=E_)
        box_room(m,n,sd,ck); sx,sy=(1,0) if north else (0,1)                          # side where things stand: right hand, then north
        at=lambda u,v:(x+sx*u+(0 if sx else v),y+sy*u+(v if sx else 0)); t=things.get(n)
        if t=='desk': desk(m,*at(.84,.15),FL,90 if north else 0); cushion(m,*at(.92,.80),FL,1,.24); candle(m,*at(.98,-.45),FL,1.,.5)
        if t=='chest': chest(m,*at(1.24,-.1),FL,(-sx,-sy))
        if t in ('ink','flowers'): a,b=((x+1.12,y-1.15),(x+1.12,y+1.15)) if north else ((x-1.15,y+1.12),(x+1.15,y+1.12)); folding(m,a,b,FL,(-sx,-sy),'inkhills' if t=='ink' else 'flowers',n=6,h=1.42)
        if t=='brazier': brazier(m,*at(.72,.1),FL); cushion(m,*at(.95,.72),FL,1,.25)
        if n==15: folding(m,(x-1.1,y+1.10),(x+.95,y+1.10),FL,S,'flowers',n=6,h=1.30)
        u,v=[(-.86,.86),(-.80,-.75),(-.86,.55),(-.84,.8),(-.80,-.7)][n%5]; p=at(u,v) if n!=15 else (x+.78,y+.55); soban(m,*p,FL); bowl(m,*p,FL+.294,.92,n,spoon=40+n*37)        # porridge in every room
        if n in (11,13,16,18,19): lantern(m,*(at(.98,-.95) if n!=19 else at(.9,.2)),FL,1.,1.,rot_=n*17)
        if n in (12,14,17,19): smear(m,(x-.93,y+K/2-.024,FL+1.5) if north else (x-K/2+.024,y+.93,FL+1.5),(0,-1,0) if north else (1,0,0),.34,.5,'smear' if n%2 else 'smear2')
# ================================================================ 21..29 the open hall
def hall():
    x0,x1,y0,y1=-1.35,6.75,23.4,31.5; zt=FL+3.0; yr=27.45; zr=FL+5.0; zf=lambda y:zr-(zr-zt)*(np.abs(y-yr)/4.05)**1.08; BC=(.58,.43,.32)
    for n in range(21,30):
        m=piece('h%d'%n,n,'hall'); r=KAN[n]; a,b=r['x']-K/2,r['x']+K/2; c,d=r['y']-K/2,r['y']+K/2; floor(m,a,b,c,d,FL,'maru',.085)
        XX,YY=np.meshgrid(np.linspace(a,b,13),np.linspace(c,d,17)); m.grid(np.stack([XX,YY,zf(YY)],-1),'plaster',c=(.93,.90,.84),u=np.stack([XX,YY],-1),flip=False)
        for i in range(8): xx=a+(i+.5)*K/8; m.tube([[xx,yy,zf(yy)-.06] for yy in np.linspace(c,d,9)],.062,'wood',8,c=tuple(np.array(WOOD)*(1+.14*np.sin(i*5+n))),caps=False)
    m=piece('hframe',21,'hall'); m.step=.16
    for x in (x0,x0+K,x0+2*K,x1):
        for y in (y0,y1): post(m,x,y,FL-.6,zt+.05,.15,rnd_=True)
        if x in (x0,x1): [post(m,x,y,FL,zt+1.3,.15,rnd_=True) for y in (y0+K,y1-K)]
        else:
            u=np.linspace(0,1,34); m.tube(np.stack([np.full(34,x),y0+(y1-y0)*u,zt-.05+.34*np.sin(np.pi*u)],-1),.20+.03*np.sin(u*9),'wood',14,c=BC); [post(m,x,yy,zt+.32,zt+1.25,.11) for yy in (yr-1.35,yr+1.35)]            # crooked great beam
        u=np.linspace(0,1,14); m.tube(np.stack([np.full(14,x),yr-1.7+3.4*u,np.full(14,zt+1.28)+.08*np.sin(np.pi*u)],-1),.13,'wood',12,c=BC); post(m,x,yr,zt+1.35,zr-.25,.10)
    for y,z in ((y0,zt),(y1,zt),(yr-1.35,zt+1.42),(yr+1.35,zt+1.42),(yr,zr-.16)): m.tube(np.stack([np.linspace(x0-.2,x1+.2,40),np.full(40,y),np.full(40,z)],-1),.115,'wood',12,c=BC)
    m.box((x0,y0-.07,FL+2.35),(x1,y0+.07,FL+2.5),'wood',c=WOOD); m.box((x0,y0-.1,FL-.22),(x1,y0,FL+.004),'wood',c=WOOD); [m.box((x-.35,y0-.05,FL+2.5),(x+.35,y0+.05,FL+2.72),'wood',c=WOOD) for x in (x0,x0+K,x0+2*K,x1)]
    m=piece('hwalls',22,'hall')
    for i in range(3): q=Mesh(); [leaf(q,j*(K-.30)/3,(j+1)*(K-.30)/3,2.50,2.98,0,-1,'grid',0.,0.,WOOD,0) for j in range(3)]; place(m,q,(x0+i*K+.15,y0),(x0+(i+1)*K-.15,y0),FL,N_)
    for i,(kd,op) in enumerate((('open',dict(ow=1.45)),('shut',dict(em=.35,pat='grid')),('shut',dict(em=.8,pat='grid')))): a=x0+i*K; wall(m,(a,y1),(a+K,y1),FL,S,kd,seed=300+i,**op); m.quad([[a,y1-.004,FL+H],[a+K,y1-.004,FL+H],[a+K,y1-.004,zt+.1],[a,y1-.004,zt+.1]],'hanji')
    for i in range(3):
        a=y0+i*K; wall(m,(x1,a),(x1,a+K),FL,W_,'open' if i==1 else 'mid',ow=1.6,seed=311+i); wall(m,(x0,a),(x0,a+K),FL,E_,'glow' if i else 'mid',seed=321+i,em=.5,pat='grid')
        for x,sg in ((x1,-1),(x0,1)):
            for j in range(4): u0,u1=a+K*j/4,a+K*(j+1)/4; P=[[x+sg*.004,u0,FL+H],[x+sg*.004,u1,FL+H],[x+sg*.004,u1,float(zf(u1))],[x+sg*.004,u0,float(zf(u0))]]; m.quad(P if sg>0 else P[::-1],'hanji')
    m=piece('hroof',0,'inner'); m.add(roof(16.4,5.6,2.9,FL+3.06,3.6,'palzak',lift=.5,rh=.45),move(2.7,27.45,0)); m.add(roof(17.,3.2,1.5,FL+2.6,1.35,'gable',lift=.2),move(15.9,27.45,0)); m.add(roof(16.,3.1,1.5,FL+2.6,1.35,'gable',lift=.2),rot(90,(21.6,21.8,0)))
    m=piece('hstone',0,'inner'); m.step=.22; m.box((-1.9,22.55,-.05),(7.3,23.5,.30),'granite',along='x'); m.box((-1.7,23.2,.0),(7.1,31.5,.35),'granite',along='x')
    for n in range(16,21): a=KAN[n]['x']-K/2; m.box((a,25.86,-.05),(a+K,26.0,FL),'granite',along='x'); wall(m,(a,25.94),(a+K,25.94),FL,S,'mid' if n%2==0 else 'win',em=.6,seed=n,pat='grid')
    for n in range(11,15): a=KAN[n]['y']-K/2; m.box((20.0,a,-.05),(20.15,a+K,FL),'granite',along='y'); wall(m,(20.09,a),(20.09,a+K),FL,W_,'win' if n%2 else 'mid',em=.7,seed=n,pat='grid')
    m=piece('hthings',25,'hall'); folding(m,(6.1,29.0),(6.1,31.1),FL,W_,'inkhills',n=6,h=1.42); soban(m,4.6,30.2,FL); bowl(m,4.6,30.2,FL+.294,.92,77,spoon=200); soban(m,.2,24.6,FL); bowl(m,.2,24.6,FL+.294,.92,78,spoon=20); chest(m,3.0,31.44,FL,S); lantern(m,3.9,30.9,FL,1.,1.); lantern(m,-.9,24.2,FL,1.,.9)
    m.box((1.75,31.30,FL+2.50),(3.65,31.36,FL+3.02),'black',c=(.07,.06,.06)); m.quad([[1.80,31.295,FL+2.55],[3.60,31.295,FL+2.55],[3.60,31.295,FL+2.97],[1.80,31.295,FL+2.97]],'plaque',u=[[0,1],[1,1],[1,0],[0,0]])
    for i in range(3):                                                             # doors that hang from the eaves on iron hooks: three leaves to a bay, hinge above
        pv=(x0+(i+.5)*K,y0-.09,FL+2.33); m=piece('lift%d'%i,23+i*3-2,'hall',dyn='lift%d'%i,pivot=pv); q=Mesh(); w=(K-.32)/3
        for j in range(3): leaf(q,-(K-.32)/2+j*w+.002,-(K-.32)/2+(j+1)*w-.002,-2.30,-.01,0,-1,'tti',0.,0.,WOOD,.34)
        m.add(q,move(*pv))
# ================================================================ 30..39 painted shelves
NICHE=(36,'W')
def gallery():
    for n in range(30,40):
        m=piece('g%d'%n,n,'gallery'); r=KAN[n]; x,y=r['x'],r['y']; q=n-30; sd=dict(W=('strip',dict(em=1.0)),E=('strip',dict(em=1.0)),N=O(inside=S,pat='grid'))
        if n==39: sd['N']=('wall',{}); sd['E']=O(inside=W_,pat='grid')
        box_room(m,n,sd,'paper')
        for k,(xx,ins) in enumerate(((x-1.16,E_),(x+1.16,W_))):
            if (n==39 and k==1) or (n==NICHE[0] and k==0): continue
            folding(m,(xx,y-1.17),(xx,y+1.17),FL,ins,'shelf2' if (q+k)%2==0 else 'shelf1',n=4,h=1.62,foot=.20,fold=.05)
        if n in (31,33,35,38): lantern(m,x+(.88 if n%4==3 else -.88),y+.95,FL,.9,.8,rot_=n*21)
        if n==39: folding(m,(x-1.0,y+1.12),(x+1.0,y+1.12),FL,S,'shelf2',n=4,h=1.50,foot=.2,fold=.05)
        if n==NICHE[0]: niche(m,x-1.16,y)
NW=2.34; NU=(.432,.632,.40,.66)                                                    # the opening, in units of the picture
def niche_box(): w=NW; x0=-w/2; foot,h=.20,1.62; a,b,c,d=NU; return x0+w*a,x0+w*b,foot+h*(1-d),foot+h*(1-c)
def niche(m,x,y):
    """here one shelf of the painting is a real shelf"""
    q=Mesh(); q.step=.1; w=NW; x0=-w/2; foot,h=.20,1.62; Ux=lambda u:x0+w*u; Vz=lambda v:foot+h*(1-v); a,b,c,d=NU
    for (u0,u1,v0,v1) in ((0,a,0,1),(b,1,0,1),(a,b,0,c),(a,b,d,1)): q.quad([[Ux(u0),0,Vz(v1)],[Ux(u1),0,Vz(v1)],[Ux(u1),0,Vz(v0)],[Ux(u0),0,Vz(v0)]],'shelf2',u=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]])
    X0,X1,Z0,Z1=niche_box(); D=.17; cc=(.42,.24,.13); q.step=.04
    q.quad([[X0,0,Z0],[X1,0,Z0],[X1,D,Z0],[X0,D,Z0]],'wood',c=cc); q.quad([[X0,D,Z1],[X1,D,Z1],[X1,0,Z1],[X0,0,Z1]],'wood',c=cc); q.quad([[X0,0,Z0],[X0,D,Z0],[X0,D,Z1],[X0,0,Z1]],'wood',c=cc); q.quad([[X1,D,Z0],[X1,0,Z0],[X1,0,Z1],[X1,D,Z1]],'wood',c=cc); q.quad([[X0,D,Z0],[X1,D,Z0],[X1,D,Z1],[X0,D,Z1]],'hanji',c=(.62,.45,.25))
    bowl(q,(X0+X1)/2,.085,Z0,.9,5,spoon=-150)
    for (t0,t1,z0,z1) in ((x0,x0+.022,foot-.08,foot+h+.02),(-x0-.022,-x0,foot-.08,foot+h+.02),(x0,-x0,foot-.05,foot),(x0,-x0,foot+h,foot+h+.03)): q.quad([[t0,-.006,z0],[t1,-.006,z0],[t1,-.006,z1],[t0,-.006,z1]],'black',c=(.10,.07,.06))
    r=Mesh(); r.add(q,move(w/2,0,0)); place(m,r,(x,y-w/2),(x,y+w/2),FL,E_)
def niche_at(): X0,X1,Z0,Z1=niche_box(); r=KAN[NICHE[0]]; return (r['x']-1.16-.085,r['y']+(X0+X1)/2,FL+Z0)
# ================================================================ 40..49 ten times the same room
LEV=[1.,.9,.8,.68,.56,.44,.32,.2,.08,0.]
def only_spoon(level,ang):
    s=Mesh(); bowl(s,0,0,0,level,8,spoon=ang); a=Mesh(); bowl(a,0,0,0,level,8,spoon=None); k=len(a.arrays()[0]); P,N,U,C,M,I=s.arrays(); j=I.min(1)>=k; q=Mesh(); q.put(P[k:],N[k:],U[k:],C[k:],'brass',I[j]-k); return q
def bowls():
    for n in range(40,50):
        m=piece('b%d'%n,n,'bowls'); r=KAN[n]; x,y=r['x'],r['y']; i=n-40; box_room(m,n,dict(N=G(.95),S=G(.6),E=O(inside=W_)),'paper',seed=40); px,py=x+.25,y+.52; soban(m,px,py,FL); bowl(m,px,py,FL+.294,LEV[i],8,spoon=(250+i*23 if n<49 else None)); cushion(m,x+.25,y+.98,FL,1,.24); lantern(m,x+.98,y+.90,FL,1.,1.)
        if n==49: q=piece('spoon',49,'bowls',dyn='spoon',pivot=(px,py,FL+.294)); q.add(only_spoon(0.,140),move(px,py,FL+.294))
# ================================================================ 50..58 smaller and smaller
def small():
    m=piece('s50',50,'small'); box_room(m,50,dict(E=G(1.),S=G(.8)),'paper',seed=40); r=KAN[50]; soban(m,r['x']+.8,r['y']-.75,FL); bowl(m,r['x']+.8,r['y']-.75,FL+.294,0,8,spoon=30); prev=1.
    for n in range(51,59):
        s=KAN[n]['s']; m=piece('s%d'%n,n,'small'); q=Mesh(); ps=prev/s; g=K/2                                       # unit room, scaled; the floor stays level
        floor(q,-g,g,-g,g,0,'jangpan',.075); ceil(q,-g,g,-g,g,H,'paper'); [post(q,x,y,0,H) for x in (-g,g) for y in (-g,g)]
        wall(q,(-g,-g),(g,-g),0,S,'open',seed=161); wall(q,(-g,-g),(-g,g),0,E_,'glow',seed=162,em=.9); wall(q,(g,-g),(g,g),0,W_,'glow',seed=163,em=.75)
        a=g*ps; hh=H*ps; y=-g-.02                                                                                    # the wall that is left over around the smaller room
        for P in ([[-a,y,0],[-g,y,0],[-g,y,hh],[-a,y,hh]],[[g,y,0],[a,y,0],[a,y,hh],[g,y,hh]],[[-g,y,H],[g,y,H],[g,y,hh],[-g,y,hh]]): q.quad(P,'hanji',u=[[p[0],-p[2]] for p in P])
        q.box((-g-.1,-g-.05,H-.02),(g+.1,-g+.02,H+.07),'wood',c=WOOD); q.arrays(); pic=np.isin(q.M[0],[MATS.index(k) for k in ('lamp',)]); q.U[0]=np.where(pic[:,None],q.U[0],q.U[0]*s)
        if n==58:                                                                                                  # end wall with a dark opening at the floor
            u,v,ht=-.62,.62,1.25
            for (x0,x1,z0,z1) in ((-g,u,0,H),(v,g,0,H),(u,v,ht,H)): q.quad([[x0,g-.05,z0],[x1,g-.05,z0],[x1,g-.05,z1],[x0,g-.05,z1]],'hanji',u=[[x0,-z0],[x1,-z0],[x1,-z1],[x0,-z1]])
            for (x0,x1,z0,z1) in ((u-.09,u,0,ht+.09),(v,v+.09,0,ht+.09),(u,v,ht,ht+.09)): q.box((x0,g-.09,z0),(x1,g+.02,z1),'soot',c=(.8,.75,.7))
        m.add(q,rot(0,(KAN[n]['x'],KAN[n]['y'],FL),s)); prev=s; cx,cy,e=KAN[n]['x'],KAN[n]['y'],g*s-.10*s                          # lamp, table and bowl keep their size
        lantern(m,cx+e-.15,cy+e-.16,FL); 
        if s>.62: soban(m,cx+e-.26,cy-.12*s,FL); bowl(m,cx+e-.26,cy-.12*s,FL+.294,0,8,spoon=30+n*31)
        else: bowl(m,cx+e-.12,cy-.1*s,FL,0,8,spoon=30+n*31)
# ================================================================ 59..66 under the floor
def flue():
    s=KAN[58]['s']; hw=.62*s; ht=1.25*s; top=FZ+.70; g=np.random.default_rng(31); y0=Y0; y1=G0; Xa,Xb=FX-3.2,FX+3.2
    m=piece('ramp',59,'flue'); m.step=.08; c=(.8,.76,.72); L=.9
    m.quad([[FX-hw,y0-.03,FL],[FX+hw,y0-.03,FL],[FX+.42,y0+L,FZ],[FX-.42,y0+L,FZ]],'soot',c=c); m.quad([[FX-hw,y0+.55,top],[FX+hw,y0+.55,top],[FX+hw,y0-.03,FL+ht],[FX-hw,y0-.03,FL+ht]],'soot',c=c)
    for sx in (-1,1): P=[[FX+sx*hw,y0-.03,FL-.7],[FX+sx*hw,y0+L*.8,FL-.7],[FX+sx*hw,y0+L*.8,FL+ht+.3],[FX+sx*hw,y0-.03,FL+ht+.3]]; m.quad(P if sx>0 else P[::-1],'soot',c=c); m.quad(P[::-1] if sx>0 else P,'soot',c=c)
    m.quad([[FX-hw,y0+.55,-.2],[Xa,y0+.55,-.2],[Xa,y0+.55,top],[FX-hw,y0+.55,top]],'soot'); m.quad([[Xb,y0+.55,-.2],[FX+hw,y0+.55,-.2],[FX+hw,y0+.55,top],[Xb,y0+.55,top]],'soot')
    for n in range(59,67):
        r=KAN[n]; m=piece('f%d'%n,n,'flue'); m.step=.09; a,b=r['y']-FK/2,r['y']+FK/2; a0=a if n>59 else a+.55
        x,y=np.meshgrid(np.linspace(Xa,Xb,72),np.linspace(a0,b,18)); m.grid(np.stack([x,y,FZ-.02+.05*fbm(x*2,y*2,4,4)+.05*np.clip((np.abs(((x-FX+.55)%1.1)-.55)-.28)/.27,0,1)],-1),'dirt',c=(.42,.39,.37),flip=True,u=np.stack([x,y],-1)); xs=np.linspace(Xa,Xb,7)
        for i in range(6):                                                          # slabs overhead
            for (v0,v1) in ((a0,(a+b)/2),((a+b)/2,b)): j=g.uniform(-.05,.05,4); e=.012; m.quad([[xs[i]+e+j[0],v1-e,top+g.uniform(0,.03)],[xs[i+1]-e+j[1],v1-e,top+g.uniform(0,.03)],[xs[i+1]-e+j[2],v0+e,top+g.uniform(0,.03)],[xs[i]+e+j[3],v0+e,top+g.uniform(0,.03)]],'soot',c=tuple(np.array((.62,.58,.55))*g.uniform(.8,1.1)))
        zc=top+.045; m.quad([[Xa,b,zc+.02],[Xb,b,zc+.02],[Xb,a0,zc+.02],[Xa,a0,zc+.02]],'black',c=(.02,.02,.02),step=.3)
        for k in range(5 if n>59 else 3): i=int(g.integers(1,6)); x=xs[i]+g.uniform(-.02,.02); u0=g.uniform(a0,b-.5); u1=min(b,u0+g.uniform(.35,.9)); w=g.uniform(.007,.016); m.quad([[x-w,u1,zc-.095],[x+w,u1,zc-.095],[x+w,u0,zc-.095],[x-w,u0,zc-.095]],'ember',c=(1,1,1,1.),step=.1)           # light of the rooms above, through the joints
        x=FX+g.uniform(-.5,.2); w=.011; yy=(a+b)/2; m.quad([[x,yy+w,zc-.096],[x+.75,yy+w,zc-.096],[x+.75,yy-w,zc-.096],[x,yy-w,zc-.096]],'ember',c=(1,1,1,1.),step=.1)
        for ix in (-3,-2,-1,1,2,3):                                                 # stone piers
            px=FX+(ix-.5*np.sign(ix))*1.1+g.uniform(-.05,.05); py=(a+b)/2+g.uniform(-.1,.1)+(.18 if n==59 else 0); z=FZ-.05; wd,dp=g.uniform(.15,.21),g.uniform(.22,.36)
            while z<top-.02:
                hh=min(top+.02-z,g.uniform(.11,.2)); w2,d2=wd*g.uniform(.85,1.12),dp*g.uniform(.85,1.1); k=6; an=np.arange(k)/k*6.2832+g.uniform(0,1); m.stone(np.stack([px+w2*np.cos(an)*1.12+g.uniform(-.015,.015,k),py+d2*np.sin(an)*1.1+g.uniform(-.02,.02,k)],-1),z,z+hh-.008,'soot',c=tuple(np.array((.8,.76,.72))*g.uniform(.75,1.1)),bev=.02); z+=hh
    m=piece('fend',66,'flue'); m.step=.12
    for sx in (-1,1): P=[[FX+sx*3.2,y0+.5,-.2],[FX+sx*3.2,y1,-.2],[FX+sx*3.2,y1,top+.1],[FX+sx*3.2,y0+.5,top+.1]]; m.quad(P if sx>0 else P[::-1],'soot',c=(.6,.56,.52))
    for a,b,z0,z1 in ((Xa,FX-.45,-.2,top+.1),(FX+.45,Xb,-.2,top+.1),(FX-.45,FX+.45,FZ+.62,top+.1)): m.quad([[a,y1,z0],[b,y1,z0],[b,y1,z1],[a,y1,z1]],'soot')
# ================================================================ 67 one kan for something else
def giant():
    g=K/2; s=GS; T=rot(0,(FX,G0+GW/2,0.),s)
    m=piece('gfloor',67,'giant'); q=Mesh(); floor(q,-g,g,-g,g,0,'jangpan',.022); m.add(q,T)
    m=piece('gceil',67,'giant'); q=Mesh(); ceil(q,-g,g,-g,g,H,'paper',step=.09); [post(q,x,y,0,H) for x in (-g,g) for y in (-g,g)]; m.add(q,T)
    for nme,a,b,ins,seed,em in (('gE',(g,-g),(g,g),W_,701,.55),('gW',(-g,-g),(-g,g),E_,702,1.)): m=piece(nme,67,'giant'); q=Mesh(); wall(q,a,b,0,ins,'glow',seed=seed,em=em); m.add(q,T)
    for nme,y,ins,seed,em in (('gS',-g,N_,703,.5),('gN',g,S,704,.8)):                  # the same wall, its sill beam replaced by one with a gnawed hole
        m=piece(nme,67,'giant'); q=Mesh(); r=Mesh(); wall(r,(-g,y),(g,y),0,ins,'glow',seed=seed,em=em); P,N,U,C,M,I=r.arrays(); I=I[~(P[I][:,:,2].max(1)<=.0905)]; q.put(P,N,U,C,'wood',I); q.M[-1]=M.copy(); u=.45/s; h=.62/s
        for (x0,x1,z0,z1) in ((-g,-u,0,.10),(u,g,0,.10),(-u,u,h,.10)): q.box((x0,y-.05,z0),(x1,y+.05,z1),'wood',c=WOOD,step=.04)
        m.add(q,T)
        if nme=='gN': m.arrays(); m.P[0][:,1]=np.minimum(m.P[0][:,1],G1+.19)                         # nothing of it may stand in the well
    m=piece('gthings',67,'giant'); q=Mesh(); q.step=.05; soban(q,-.52,.10,0); bowl(q,-.52,.10,.294,.96,21,spoon=None); lantern(q,.98,.92,0,1.,1.); folding(q,(1.18,-1.1),(1.18,.55),0,W_,'flowers',n=6,h=1.42); cushion(q,-1.02,.10,0,1,.24); chest(q,-.55,1.28,0,S); m.add(q,T)
    q2=Mesh(); u=np.linspace(0,1,15); q2.tube([[.024+.150*k,0,.0030+.006*np.sin(np.pi*min(1,k*1.4))] for k in u],np.interp(u,[0,.2,.8,1],[.0032,.0024,.0028,.0042]),'brass',8); an=np.linspace(0,2*np.pi,25); rr=np.linspace(0,1,6); A_,RR=np.meshgrid(an,rr); q2.grid(np.stack([RR*.026*np.cos(A_),RR*.019*np.sin(A_),.0006+.0052*RR**2],-1),'brass',flip=False); q2.grid(np.stack([RR*.026*np.cos(A_),RR*.019*np.sin(A_),.0001+.0052*RR**2],-1),'brass',flip=True); m.add(q2,np.array(T)@rot(203,(.16,-.46,0.)))
# ================================================================ 68..96 the well
def storey(q,s,side,lit):
    """one side of one floor in a flat frame: x along the wall, y=0 the posts, the court towards -y, z=0 the boards"""
    g=1.5*K; dk=WOOD
    P=[[-g-WV,0,0],[g+WV,0,0],[g+WV,WV,0],[-g-WV,WV,0]]; q.quad(P,'maru',u=[[p[1],p[0]] for p in P],step=.22); q.box((-g,-.05,-.2),(g,.06,.004),'wood',c=dk); [post(q,-g+i*K,0,0,WH-.25,.10) for i in range(4)]; q.box((-g-.1,-.08,WH-.42),(g+.1,.08,WH-.22),'wood',c=dk,step=.3)
    for i in range(3):
        a=-g+i*K; r=Mesh(); em=lit[i]; w=K-.2; x0=a+.1; r.step=.3
        r.box((x0,WV-.05,0),(x0+w,WV+.05,.08),'wood',c=dk,drop='y+'); r.quad([[x0,WV,.08],[x0+w,WV,.08],[x0+w,WV,.40],[x0,WV,.40]],'board',c=dk); r.box((x0,WV-.05,.40),(x0+w,WV+.05,.47),'wood',c=dk,drop='y+'); r.box((x0,WV-.05,2.0),(x0+w,WV+.05,2.1),'wood',c=dk,drop='y+'); r.quad([[x0,WV-.01,2.1],[x0+w,WV-.01,2.1],[x0+w,WV-.01,WH-.03],[x0,WV-.01,WH-.03]],'hanji')
        for j in range(4):
            if s==0 and side==0 and i==1 and j in (1,2): continue                                                  # way in to the last rooms
            u,v=x0+w*j/4+.003,x0+w*(j+1)/4-.003; f=.045; y=WV-.005; m0=.47
            for (c0,c1,d0,d1) in ((u,u+f,m0,2.),(v-f,v,m0,2.),(u,v,m0,m0+f),(u,v,2.-f,2.)): r.box((c0,y-.03,d0),(c1,y,d1),'wood',c=dk,drop='y+z-z+' if c1-c0<.06 else 'y+x-x+',step=.5)
            t=1+.06*np.sin(j*3.3+i*1.7+s*2.1+side); PP=[[u+f,y,m0+f],[v-f,y,m0+f],[v-f,y,2-f],[u+f,y,2-f]]; r.quad(PP,'paper',c=(1,1,1,em*t),u=[[p[0]*.9,-p[2]*.9] for p in PP],step=.25)
            for x in [u+f+(v-u-2*f)*k/6 for k in range(1,6)]: r.quad([[x-.007,y-.014,.5],[x+.007,y-.014,.5],[x+.007,y-.014,1.97],[x-.007,y-.014,1.97]],'wood',c=dk,step=.5)
            for z in (1.80,1.72,1.64,1.32,1.24,1.16,1.08,.76,.68,.60): r.quad([[u+f,y-.013,z-.007],[v-f,y-.013,z-.007],[v-f,y-.013,z+.007],[u+f,y-.013,z+.007]],'wood',c=dk,step=.6)
        q.add(r); post(q,a,WV,0,WH-.2,.10)
    if s==0 and side==0:                                                                                            # clear the low rail in front of the way in
        P,N,U,C,M,I=q.arrays(); t=P[I].mean(1); I2=I[~((np.abs(t[:,0])<.62)&(t[:,1]>WV-.12)&(t[:,2]>.005)&(t[:,2]<.48))]; q.P,q.N,q.U,q.C,q.M,q.I=[P],[N],[U],[C],[M],[I2]
    post(q,g,WV,0,WH-.03,.10); q.box((-g-WV,WV-.04,-.2),(g+WV,WV+.04,.0),'wood',c=dk,step=.4)
    if s==0: q.quad([[-g-WV,WV-.02,-.75],[g+WV,WV-.02,-.75],[g+WV,WV-.02,0],[-g-WV,WV-.02,0]],'rubble',c=(.7,.68,.66),step=.3) if side!=2 else [q.quad([[a_,WV-.02,-.75],[b_,WV-.02,-.75],[b_,WV-.02,0],[a_,WV-.02,0]],'rubble',c=(.7,.68,.66),step=.3) for a_,b_ in ((-g-WV,-.5),(.5,g+WV))]
    for sx in (-1,1): u,v=sorted((sx*g,sx*(g+WV))); q.quad([[u,WV,0],[v,WV,0],[v,WV,WH-.05],[u,WV,WH-.05]],'hanji',c=(.8,.76,.7)); q.box((u,WV-.05,0),(v,WV+.02,.4),'board',c=dk); q.box((u,WV-.05,1.9),(v,WV+.02,2.02),'wood',c=dk)
    if s:                                                                                                          # railing
        for zz,rr in ((.10,.022),(.42,.018),(.74,.032)): q.tube([[-g+k*.45,-.0,zz] for k in range(19)],rr,'wood',6,c=dk,caps=False)
        for k in range(1,27): q.box((-g+k*.3-.012,-.012,.10),(-g+k*.3+.012,.012,.74),'wood',c=dk,drop='z-z+',step=.35)
    e=Mesh(); up=lambda x:.10*(np.abs(x)/(g))**3; y1=-.95; cut=lambda x,t:np.sign(x)*np.minimum(np.abs(x),g-.95*t)            # rafters and a skirt of tiles with snow
    for k in range(25): x=-g+(k+.5)*2*g/25; e.tube([[x,WV-.05,WH-.10],[x,.0,WH-.14]]+([[x,-.5,WH-.24+up(x)],[x,y1+.06,WH-.33+up(x)]] if abs(x)<g-.95 else []),.043,'wood',6,c=dk)
    XX,TT=np.meshgrid(np.linspace(-g,g,28),np.linspace(0,1,5)); XX=cut(XX,TT); e.grid(np.stack([XX,y1*TT,WH-.09-.19*TT+up(XX)],-1),'plaster',c=(.9,.86,.8)); e.quad([[-g,WV,WH-.055],[g,WV,WH-.055],[g,0,WH-.085],[-g,0,WH-.085]],'plaster',c=(.9,.86,.8),step=.3)
    xs=np.linspace(-g,g,int(2*g/.31)*8+1); ph=(xs+g)/.31; d=np.abs(ph-np.floor(ph)-.5)*.31; bump=np.where(d<.074,np.sqrt(np.maximum(.074**2-d*d,0)),0); XX,TT=np.meshgrid(xs,np.array([.0,.35,.7,1.])); XX=cut(XX,TT); zz=WH+.16-.36*TT+up(XX)+bump; YY=(y1-.05)*TT; e.grid(np.stack([XX,YY,zz],-1),'roof',c=(.95,.95,.97),flip=True); ed=np.stack([XX[-1],YY[-1],zz[-1]],-1); lo=ed.copy(); lo[:,2]=WH-.33+up(XX[-1])+.03; e.grid(np.stack([ed,lo]),'roof',c=(.8,.8,.82)); e.grid(np.stack([lo,lo+[0,.1,-.02]]),'wood',c=dk)
    XX,TT=np.meshgrid(np.linspace(-g,g,70),np.array([0,.2,.4,.6,.76,.86,.885])); XX=cut(XX,TT); th=np.array([.13,.13,.13,.125,.11,.07,.0])[:,None]; e.grid(np.stack([XX,(y1-.05)*(TT+.04*noise(XX*1.7,TT*0,s*4+side)*(TT>.7)),WH+.19-.36*TT+up(XX)+th*(.85+.4*noise(XX*2,TT*3,s+side*9))+.012*np.cos(XX/.31*6.283)*(TT>.3)],-1),'snow',flip=True)
    q.add(e)
DARKWIN={(5,0,1),(2,1,0),(3,3,2),(4,2,2),(1,3,0)}
def well():
    g=np.random.default_rng(77); lit=lambda s,d:[0. if (s,d,i) in DARKWIN else g.uniform(.65,1.05) for i in range(3)]
    for s in range(WN):
        for d,(nx,ny,deg) in enumerate(((0,1,0),(1,0,-90),(0,-1,180),(-1,0,90))):
            m=piece('w%d%s'%(s,'NESW'[d]),200+s,'well'); q=Mesh(); storey(q,s,d,lit(s,d)); m.add(q,rot(deg,(FX+nx*WA,WC+ny*WA,FL+WH*s)))         # north, east, south, west side of the court
            if d==2: m.arrays(); m.P[0][:,1]=np.maximum(m.P[0][:,1],G1+.204)                             # and nothing of the well in the giant room
    m=piece('wground',200,'well'); snowground(m,FX-WA-.1,FX+WA+.1,WC-WA-.1,WC+WA+.1,step=.09); m.step=.3
    for (a,b,c,d) in ((-1,-1,1,-1),(-1,1,1,1),(-1,-1,-1,1),(1,-1,1,1)): A,B=np.array([FX+a*WA,WC+b*WA]),np.array([FX+c*WA,WC+d*WA]); lo,hi=np.minimum(A,B)-.12,np.maximum(A,B)+.12; m.box((*lo,-.1),(*hi,.10),'granite',along='x' if a!=c else 'y',step=.25)
    for i in range(4):
        for sx,sy in ((-WA+i*K,-WA),(-WA+i*K,WA),(-WA,-WA+i*K),(WA,-WA+i*K)): post(m,FX+sx,WC+sy,.05,FL,.10)
    m.stone([[FX-.7,WC+WA-.95],[FX+.7,WC+WA-.95],[FX+.68,WC+WA-.25],[FX-.68,WC+WA-.25]],-.05,.33,'granite',bev=.03)
    m=piece('patchwell',200,'well'); m.step=.3; a=WA+.02; b=WA+WV                      # earth under the galleries
    for (x0,x1,y0,y1) in ((-b,-a,-b,b),(a,b,-b,b),(-a,a,a,b),(-a,-.5,-b,-a),(.5,a,-b,-a)): floor(m,FX+x0,FX+x1,WC+y0,WC+y1,.03,'dirt',.3,c=(.5,.47,.45))
    m=piece('wtop',207,'well'); m.step=.4; z=FL+WH*WN; a=WA+WV
    for sx,sy in ((0,-1),(0,1),(-1,0),(1,0)): lo=np.array([-a-.02,-a-.02]); hi=np.array([a+.02,a+.02]); i=1 if sy else 0; sg=sy or sx; lo[i],hi[i]=sorted((sg*WA,sg*(a+.02))); m.box((FX+lo[0],WC+lo[1],z-.02),(FX+hi[0],WC+hi[1],z+.25),'snow',step=.4)
    m=piece('wshell',207,'well'); b=WA+WV+.06; z0,z1=-.1,FL+WH*WN+.2; c=(.03,.03,.03)                              # a dark outer skin, so that no sky shows through the corners of the galleries
    for (nx,ny) in ((0,1),(1,0),(-1,0)):                                                                                   # to the south stands the wall of the giant room
        cut=(-1.5,1.5,FL-.12,FL+H+.12) if ny else None; u=[-b,*(cut[:2] if cut else ()),b]; w=[z0,*(cut[2:] if cut else ()),z1]
        for i in range(len(u)-1):
            for j in range(len(w)-1):
                if cut and i==1 and j==1 or w[j+1]-w[j]<.01: continue
                p=lambda t,z:[FX+(t if ny else nx*b),WC+(ny*b if ny else t),z]; P=[p(u[i],w[j]),p(u[i+1],w[j]),p(u[i+1],w[j+1]),p(u[i],w[j+1])]; m.quad(P if (ny>0 or nx<0) else [P[1],P[0],P[3],P[2]],'black',c=c,step=2.)
    m=piece('wcrawl',68,'well'); m.step=.15; floor(m,FX-4.,FX+4.,G1-.75,WC-WA+.1,.03,'dirt',.12,c=(.5,.47,.45))       # crawl under the south veranda: the hole in the giant's wall leads here
    for sx in (-1,1): m.box((FX+sx*.5,G1-.60,-.1),(FX+sx*4.2,G1+.12,FL-.04),'rubble',c=(.8,.78,.75),along='z')
# ================================================================ 97..99 the last rooms
def last():
    for n in (97,98,99):
        m=piece('l%d'%n,n,'last'); r=KAN[n]; x,y=r['x'],r['y']; em=(.5,.28,.12)[n-97]; box_room(m,n,dict(W=G(em),E=G(em*.8),S=O(inside=S)),'paper')
        for sx in (-1,1): smear(m,(x+sx*.96,y-K/2+.03,FL+1.35),(0,1,0),.36,.55,'smear',sx>0)                         # on the inner side of every door
        if n>97: smear(m,(x-.35,y-K/2+.012,FL+2.17),(0,1,0),.8,.2,'smear2'); smear(m,(x+K/2-.055,y+.35,FL+1.3),(-1,0,0),.6,.8,'smear',True); smear(m,(x-K/2+.055,y-.4,FL+1.15),(1,0,0),.7,.8,'smear2')
    m=piece('l99n',99,'last'); r=KAN[99]; x,y=r['x'],T0; q=Mesh(); w=K-.2; lantern(m,x-.95,y-.5,FL,1.,.5); ow=1.5; a=(w-ow)/2                 # north wall: the frame is painted as only a palace may be
    for (x0,x1) in ((0,a),(a+ow,w)): q.box((x0,-.06,0),(x1,.06,2.0),'redwood',c=(.9,.9,.9))
    q.box((0,-.075,1.95),(w,.075,2.28),'wood',c=WOOD,drop='y-'); q.quad([[0,-.076,1.95],[w,-.076,1.95],[w,-.076,2.28],[0,-.076,2.28]],'beam',u=[[0,.335],[1,.335],[1,.0],[0,.0]]); q.box((0,-.05,2.28),(w,.05,H),'wood',c=WOOD); q.box((a,-.08,0),(a+ow,.08,.05),'redwood')
    place(m,q,(x-K/2+.1,y),(x+K/2-.1,y),FL,S); smear(m,(x-K/2+.1+a*.5,y-.066,FL+1.5),(0,-1,0),.34,.5,'smear')
    for sg in (-1,1):                                                              # its two leaves, turning into the dark beyond
        pv=(x+sg*ow/2,y+.02,FL); m=piece('gatel%+d'%sg,99,'last',dyn='royal%+d'%sg,pivot=pv); q=Mesh(); lw=ow/2; f=.055; q.step=.1; u0,u1=(0,lw) if sg<0 else (-lw,0)
        for (b0,b1,z0,z1) in ((u0,u0+f,.05,1.95),(u1-f,u1,.05,1.95),(u0+f,u1-f,.05,.12),(u0+f,u1-f,.60,.67),(u0+f,u1-f,1.88,1.95)): q.box((b0,-.022,z0),(b1,.022,z1),'redwood',c=(.95,.95,.95))
        q.box((u0+f,-.008,.12),(u1-f,.008,.60),'redwood',c=(.8,.8,.8)); PP=[[u0+f,0,.67],[u1-f,0,.67],[u1-f,0,1.88],[u0+f,0,1.88]]; q.quad(PP,'paper',c=(1,1,1,.02),u=[[p[0]*.9,-p[2]*.9] for p in PP],step=.12); PP=[[u1-f,.002,.67],[u0+f,.002,.67],[u0+f,.002,1.88],[u1-f,.002,1.88]]; q.quad(PP,'paper',c=(1,1,1,.0),u=[[p[0]*.9,-p[2]*.9] for p in PP],step=.12)
        xs,zs=pattern('grid',u0+f,u1-f,.67,1.88); bars(q,u0+f,u1-f,.67,1.88,0,-1,xs,zs,(.35,.62,.45),mt='wood'); smear(q,((u0+u1)/2,-.026,1.15),(0,-1,0),.6,.8,'smear2' if sg<0 else 'smear',sg>0); m.add(q,move(*pv))
# ================================================================ 100 the throne hall
LAMPS=[]
def throne():
    x0,x1,y0,y1=FX-TW/2,FX+TW/2,T0,T0+TD; m=piece('tfloor',100,'throne'); z=FL; LAMPS.clear()
    P=[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]]; m.quad(P,'jeondol',u=[[p[0]-FX,p[1]-T0] for p in P],step=.14); cx=[FX-9.6,FX-3.9,FX+3.9,FX+9.6]; cy=[T0+3.6,T0+8.9,T0+14.2,T0+19.5]
    m=piece('tcols',100,'throne'); m.step=.3
    for i,x in enumerate(cx):
        for y in cy: hi=9.6 if i in (1,2) else 7.2; m.lathe([(.62,z-.01),(.62,z+.06),(.50,z+.16),(.40,z+.18)],'granite',20,o=(x,y,0)); m.tube([[x,y,z+.17+k*(hi-.17)/36] for k in range(37)],np.linspace(.36,.31,37),'redwood',20,caps=False)
    def dan(m,a,b,zb,hb,t=.2):                                                     # painted beam between two points
        a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); f=lambda p,z:np.array([*p,z])
        for sg in (1,-1): P=[f(a-n*t*sg,zb),f(b-n*t*sg,zb),f(b-n*t*sg,zb+hb),f(a-n*t*sg,zb+hb)]; P=P if sg>0 else [P[1],P[0],P[3],P[2]]; m.quad(P,'beam',u=[[0,.335],[1,.335],[1,.0],[0,.0]],step=.25)
        P=[f(a+n*t,zb),f(b+n*t,zb),f(b-n*t,zb),f(a-n*t,zb)]; m.quad(P,'beam',c=(.9,.9,.9),u=[[0,.30],[1,.30],[1,.03],[0,.03]],step=.25)
    m=piece('tbeams',100,'throne'); m.step=.3; ys=[y0]+cy+[y1]
    for i,x in enumerate(cx):
        zz=z+(8.6 if i in (1,2) else 6.3)
        for a,b in zip(ys[:-1],ys[1:]): dan(m,(x,a),(x,b),zz,.62); dan(m,(x,a),(x,b),zz-.75,.42,.12)
    for y in cy: dan(m,(cx[1],y),(cx[2],y),z+8.6,.7); dan(m,(x0,y),(cx[0],y),z+6.3,.5); dan(m,(cx[0],y),(cx[1],y),z+6.3,.6); dan(m,(cx[2],y),(cx[3],y),z+6.3,.6); dan(m,(cx[3],y),(x1,y),z+6.3,.5)
    m=piece('tceil',100,'throne')
    def coffers(xa,xb,ya,yb,zc,cell=1.05):
        nx,ny=round((xb-xa)/cell),round((yb-ya)/cell); m.quad([[xa,yb,zc],[xb,yb,zc],[xb,ya,zc],[xa,ya,zc]],'coffer',u=[[0,ny],[nx,ny],[nx,0],[0,0]],step=.35)
        for i in range(nx+1): x=xa+(xb-xa)*i/nx; m.box((x-.06,ya,zc-.12),(x+.06,yb,zc),'redwood',c=(.8,.8,.8),drop='z+y-y+',step=.5)
        for i in range(ny+1): y=ya+(yb-ya)*i/ny; m.box((xa,y-.06,zc-.12),(xb,y+.06,zc),'redwood',c=(.8,.8,.8),drop='z+x-x+',step=.5)
    coffers(cx[1],cx[2],y0,y1,z+9.6); coffers(x0,cx[1],y0,y1,z+7.2); coffers(cx[2],x1,y0,y1,z+7.2); GN=(.62,.7,.64)
    for x in (cx[1],cx[2]): P=[[x,y0,z+7.2],[x,y1,z+7.2],[x,y1,z+9.6],[x,y0,z+9.6]]; m.quad(P,'greenwood',c=GN,step=.35); m.quad(P[::-1],'greenwood',c=GN,step=.35)
    m.quad([[FX-1.7,T0+13.2,z+9.44],[FX+1.7,T0+13.2,z+9.44],[FX+1.7,T0+9.8,z+9.44],[FX-1.7,T0+9.8,z+9.44]],'dragons',u=[[0,0],[1,0],[1,1],[0,1]],step=.2)
    m=piece('twalls',100,'throne'); m.step=.3; RD=(.85,.85,.85)
    def lat(a,b,ins,ht,em,nl,foot=1.1):                                            # tall palace windows, blue light of the snow outside
        a,b=np.asarray(a,float),np.asarray(b,float); w=np.linalg.norm(b-a); q=Mesh(); q.step=.3; q.box((0,-.09,0),(w,.09,.16),'redwood',c=RD); q.box((0,-.05,.16),(w,.05,foot),'redwood',c=(.62,.62,.62)); q.box((0,-.1,foot),(w,.1,foot+.14),'redwood',c=RD); q.box((0,-.1,ht-.16),(w,.1,ht),'redwood',c=RD)
        for i in range(nl): leaf(q,w*i/nl+.01,w*(i+1)/nl-.01,foot+.14,ht-.16,0,-1,'wide',em,0.,(.36,.62,.46),0,1.6,tone=(.30,.62,2.2))
        q.box((0,-.05,ht),(w,.05,7.3),'greenwood',c=GN); place(m,q,a,b,z,ins)
    for a,b in zip(ys[:-1],ys[1:]): nl=max(2,round((b-a)/1.05)); lat((x0,a),(x0,b),E_,4.6,.17,nl); lat((x1,a),(x1,b),W_,4.6,.17,nl)
    for a,b in ((x0,cx[0]),(cx[0],cx[1]),(cx[1],FX-1.35),(FX+1.35,cx[2]),(cx[2],cx[3]),(cx[3],x1)): lat((a,y0),(b,y0),N_,4.6,.10,max(1,round((b-a)/1.05)))
    m.box((FX-1.35,y0-.05,z+1.95),(FX+1.35,y0+.09,z+7.3),'redwood',c=(.62,.62,.62)); m.quad([[FX+1.35,y0+.095,z+2.0],[FX-1.35,y0+.095,z+2.0],[FX-1.35,y0+.095,z+2.6],[FX+1.35,y0+.095,z+2.6]],'beam',u=[[0,.335],[1,.335],[1,.0],[0,.0]])
    for sg in (-1,1): q=sorted((FX+sg*.75,FX+sg*1.35)); m.box((q[0],y0-.04,z),(q[1],y0+.09,z+1.95),'redwood',c=RD); m.box((FX+sg*1.47-.15,y0-.02,z),(FX+sg*1.47+.15,y0+.22,z+7.3),'redwood',c=RD,step=.2)
    m.quad([[cx[2],y0+.10,z+7.3],[cx[1],y0+.10,z+7.3],[cx[1],y0+.10,z+9.6],[cx[2],y0+.10,z+9.6]],'greenwood',c=GN); m.quad([[x0,y1,z],[x1,y1,z],[x1,y1,z+9.6],[x0,y1,z+9.6]],'greenwood',c=(.42,.5,.46))
    m=piece('tdais',100,'throne'); m.step=.14; yc=T0+19.6                          # dais, screen, canopy, throne
    for (w,d,h0,h1) in ((7.4,5.6,0,.34),(6.6,4.9,.34,.66),(5.9,4.3,.66,.96)): m.box((FX-w/2,yc-d/2,z+h0),(FX+w/2,yc+d/2,z+h1),'redwood',c=(.9,.86,.84)); m.quad([[FX-w/2,yc-d/2-.004,z+h0+.05],[FX+w/2,yc-d/2-.004,z+h0+.05],[FX+w/2,yc-d/2-.004,z+h1-.05],[FX-w/2,yc-d/2-.004,z+h1-.05]],'beam',c=(.95,.95,.95),u=[[0,.99],[1,.99],[1,.78],[0,.78]])
    for k in range(4): m.box((FX-.95,yc-2.8-.32*(4-k),z),(FX+.95,yc-2.8-.32*(3-k)+.02,z+.24*(k+1)),'redwood',c=(.8,.7,.68))
    zd=z+.96; folding(m,(FX-2.45,yc+1.75),(FX+2.45,yc+1.75),zd,S,'five',n=6,h=3.05,foot=.22,fold=.10)
    for sx in (-1,1):
        for y in (yc-1.95,yc+1.95): m.tube([[FX+sx*2.7,y,zd+k*.3] for k in range(16)],.10,'redwood',12,caps=False)
        dan(m,(FX+sx*2.7,yc-1.95),(FX+sx*2.7,yc+1.95),zd+4.0,.5,.10)
    for y in (yc-1.95,yc+1.95): dan(m,(FX-2.8,y),(FX+2.8,y),zd+4.0,.5,.10)
    m.quad([[FX-2.7,yc+1.95,zd+4.4],[FX+2.7,yc+1.95,zd+4.4],[FX+2.7,yc-1.95,zd+4.4],[FX-2.7,yc-1.95,zd+4.4]],'coffer',u=[[0,4],[5,4],[5,0],[0,0]]); m.box((FX-3.0,yc-2.2,zd+4.5),(FX+3.0,yc+2.2,zd+4.72),'redwood',c=(.8,.8,.8))
    tw,th=1.72,1.80; yt=yc+.62; m.quad([[FX-tw/2,yt,zd],[FX+tw/2,yt,zd],[FX+tw/2,yt,zd+th],[FX-tw/2,yt,zd+th]],'throne',u=[[0,1],[1,1],[1,0],[0,0]],step=.07)
    m.box((FX-.66,yt-.62,zd),(FX+.66,yt-.012,zd+.56),'redwood',c=(.7,.66,.64)); cushion(m,FX,yt-.32,zd+.555,1,.30,(.42,.05,.05)); m.quad([[FX-.60,yt-.625,zd+.06],[FX+.60,yt-.625,zd+.06],[FX+.60,yt-.625,zd+.50],[FX-.60,yt-.625,zd+.50]],'throne',u=[[.16,.92],[.84,.92],[.84,.70],[.16,.70]],step=.08)
    pv=(FX,yt-1.18,zd+.294); soban(m,FX,yt-1.18,zd); bowl(m,*pv,1.,8,spoon=None); q=piece('tspoon',100,'throne',dyn='tspoon',pivot=pv); q.add(only_spoon(1.,0),move(*pv))
    for sx in (-1,1):
        for y,hh in ((yc-3.4,1.35),(yc-1.2,1.35),(T0+11.5,1.6),(T0+6.2,1.6)):
            xx=FX+sx*(3.3 if y>T0+12 else 3.0)
            for (dx,dh) in ((0,0),(.24,-.16),(-.24,-.16)): LAMPS.append((candle(m,xx+dx,y,z,1.,hh+dh),1.))
def king_bowl(): return np.array([FX,T0+19.6+.62-1.18,FL+.96+.294])
# ================================================================ the straight line of ninety-nine rooms, one room of it
def line():
    m=piece('line',0,'line'); g=K/2; floor(m,-g,g,-g,g,0,'jangpan',.07); ceil(m,-g,g,-g,g,H,'paper'); [post(m,x,g,0,H) for x in (-g,g)]
    wall(m,(-g,g),(g,g),0,N_,'open',seed=901,ow=1.45); wall(m,(-g,-g),(-g,g),0,E_,'glow',seed=902,em=1.,top='lit'); wall(m,(g,-g),(g,g),0,W_,'glow',seed=903,em=.9,top='lit')
    m=piece('linefar',0,'linefar'); f=lambda P,mt,c,**k:m.quad(P,mt,c=c,step=.45,**k)                                  # the same with a tenth of the triangles
    f([[-g,-g,0],[g,-g,0],[g,g,0],[-g,g,0]],'jangpan',WHITE); f([[-g,g,H],[g,g,H],[g,-g,H],[-g,-g,H]],'hanji',(.96,.95,.92))
    for sx in (-1,1):
        def Q(z0,z1,mt,c): P=[[sx*(g-.02),-g,z0],[sx*(g-.02),g,z0],[sx*(g-.02),g,z1],[sx*(g-.02),-g,z1]]; f(P if sx<0 and False else (P[::-1] if sx<0 else P),mt,c)
        def Q(z0,z1,mt,c): P=[[sx*(g-.02),-g,z0],[sx*(g-.02),g,z0],[sx*(g-.02),g,z1],[sx*(g-.02),-g,z1]]; f(P[::-1] if sx>0 else P,mt,c)
        Q(0,.44,'wood',WOOD); Q(.44,1.95,'paper',(.80,.78,.76,.74)); Q(1.95,2.06,'wood',WOOD); Q(2.06,H,'paper',(.7,.66,.62,.5)); a,b=sorted((sx*(g-.1),sx*g)); m.box((a,g-.1,0),(b,g+.1,H),'wood',c=WOOD,drop='z-z+y+',step=.6); a,b=sorted((sx*.725,sx*(g-.1)))
        for y,sg in ((g+.01,1),(g-.01,-1)):
            for z0,z1,mt,c in ((0,.33,'wood',WOOD),(.33,1.95,'paper',(.72,.68,.64,0.))): P=[[a,y,z0],[b,y,z0],[b,y,z1],[a,y,z1]]; m.quad(P if sg<0 else [P[1],P[0],P[3],P[2]],mt,c=c,step=.6)
    for y,sg in ((g+.01,1),(g-.01,-1)): P=[[-g,y,1.95],[g,y,1.95],[g,y,H],[-g,y,H]]; m.quad(P if sg<0 else [P[1],P[0],P[3],P[2]],'hanji',c=(.8,.78,.74))
ZONES=dict(court=outside,rooms=rooms,hall=hall,gallery=gallery,bowls=bowls,small=small,flue=flue,giant=giant,well=well,last=last,throne=throne,line=line)
def build(only=None):
    P_.clear()
    for k,f in ZONES.items():
        if not only or k in only: f()
    return P_
if __name__=='__main__':
    import time
    t=time.time(); R=build(sys.argv[1:] or None); z={}
    for p in R: a=p['mesh'].arrays(); q=z.setdefault(p['zone'],[0,0,0]); q[0]+=1; q[1]+=len(a[0]); q[2]+=len(a[5])
    for k,v in z.items(): print(k,v)
    print('all',sum(v[1] for v in z.values()),sum(v[2] for v in z.values()),round(time.time()-t,1),'s','lamps',len(LAMPS))

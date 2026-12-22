"""parts.py: doors, walls, floors and things of a Korean house. Walls are built flat (x along, -y towards the room) and turned into place."""
import numpy as np
from kit import *
from plan import K,FL,H
WOOD=(.62,.47,.36); DARKW=(.40,.29,.22); WHITE=(1,1,1)
def rnd(*a): return np.random.default_rng(abs(hash(tuple(round(float(x),3) for x in a)))%(2**32))
def place(m,q,a,b,z0,inside,s=1.):
    a,b=np.asarray(a,float),np.asarray(b,float); n=np.array([*inside,0.]); ey=-n; ex=np.cross(ey,Z); o=a if (b-a)@ex[:2]>0 else b; M=np.eye(4); M[:3,0],M[:3,1],M[:3,2]=ex*s,ey*s,Z*s; M[:3,3]=[*o,z0]; m.add(q,M)
def bars(q,x0,x1,z0,z1,y,sg,xs,zs,c,w=.012,dp=.016,mt='wood',step=.35):
    """thin sticks of a lattice in front (sg=-1) or behind (+1) of the paper at y"""
    lo,hi=(y-dp,y) if sg<0 else (y,y+dp); back='y+' if sg<0 else 'y-'
    for x in xs: q.box((x-w/2,lo,z0),(x+w/2,hi,z1),mt,c=c,drop=back+'z-z+',along='z',step=step)
    lo2,hi2=(y-dp*.9,y) if sg<0 else (y,y+dp*.9)
    for z in zs: q.box((x0,lo2,z-w/2),(x1,hi2,z+w/2),mt,c=c,drop=back+'x-x+',along='x',step=step)
def pattern(kind,x0,x1,z0,z1,k=1.):
    w,h=x1-x0,z1-z0
    if kind=='tti':
        n=max(2,round(w/(.062*k))); xs=[x0+w*i/n for i in range(1,n)]; g=.052*k; zs=[z1-g*(i+1) for i in range(3)]+[z0+h*.5+g*(i-2) for i in range(5)]+[z0+g*(i+1) for i in range(3)]; return xs,zs
    if kind=='grid': n=max(2,round(w/(.095*k))); r=max(2,round(h/(.095*k))); return [x0+w*i/n for i in range(1,n)],[z0+h*i/r for i in range(1,r)]
    if kind=='wide': n=max(2,round(w/(.13*k))); r=max(2,round(h/(.21*k))); return [x0+w*i/n for i in range(1,n)],[z0+h*i/r for i in range(1,r)]
    return [],[]
def leaf(q,x0,x1,z0,z1,y=0.,sg=-1,pat='tti',em=0.,em2=None,c=WOOD,foot=.28,k=1.,tone=(1,1,1),thick=.036,ring=0,paper='paper'):
    """one door leaf: frame, wooden foot panel, paper with sticks on one side (sg). em: light of the paper towards -y, em2: towards +y"""
    f=.042*k; t=thick/2; e=.35; em2=em if em2 is None else em2
    for a,b in ((x0,x0+f),(x1-f,x1)): q.box((a,y-t,z0),(b,y+t,z1),'wood',c=c,step=e)
    zf=z0+foot if foot else z0
    for a,b in ((z0,z0+f),(z1-f,z1))+(((zf,zf+f),) if foot else ()): q.box((x0+f,y-t,a),(x1-f,y+t,b),'wood',c=c,drop='x-x+',step=e)
    if foot: q.quad([[x0+f,y-.004,z0+f],[x1-f,y-.004,z0+f],[x1-f,y-.004,zf],[x0+f,y-.004,zf]],'board',c=c); q.quad([[x1-f,y+.004,z0+f],[x0+f,y+.004,z0+f],[x0+f,y+.004,zf],[x1-f,y+.004,zf]],'board',c=c)
    a,b,lo,hi=x0+f,x1-f,(zf+f if foot else z0+f),z1-f; u=lambda P:[[p[0]*.9+x0*3.1,-p[2]*.9] for p in P]
    P=[[a,y,lo],[b,y,lo],[b,y,hi],[a,y,hi]]; q.quad(P,paper,c=(*tone,em),u=u(P),step=.16*k); P=[[b,y+.002,lo],[a,y+.002,lo],[a,y+.002,hi],[b,y+.002,hi]]; q.quad(P,paper,c=(*tone,em2),u=u(P),step=.16*k)
    xs,zs=pattern(pat,a,b,lo,hi,k); bars(q,a,b,lo,hi,y if sg<0 else y+.002,sg,xs,zs,c)
    if ring:
        xr=x1-f-.02 if ring>0 else x0+f+.02; an=np.linspace(0,6.2832,11); zr=(z0+z1)/2-.1; yy=y+sg*(t+.008); q.tube([[xr+.022*np.cos(t_),yy,zr+.022*np.sin(t_)] for t_ in an],.0035,'iron',4,c=(.5,.48,.45),caps=False)
def hanji(q,x0,x1,z0,z1,y=-.004,both=True,c=WHITE,mt='hanji'):
    if x1-x0<.01 or z1-z0<.01: return
    P=[[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]]; q.quad(P,mt,c=c,u=[[p[0],-p[2]] for p in P],step=.16)
    if both: P=[[x1,-y,z0],[x0,-y,z0],[x0,-y,z1],[x1,-y,z1]]; q.quad(P,mt,c=c,u=[[p[0]+3.3,-p[2]] for p in P],step=.16)
def beamx(q,x0,x1,z0,z1,t=.05,c=WOOD,drop=''): q.box((x0,-t,z0),(x1,t,z1),'wood',c=c,drop=drop,step=.3)
def wall(m,a,b,z0,inside,kind,seed=0,em=1.,em2=None,ow=1.35,h=H,pat='tti',tone=(1,1,1),c=WOOD,top='hanji',s=1.,r=.10,skip=False,pat2=None,k=1.,extra=None):
    """one wall of a kan between two posts (a, b are the post centres; r half post)"""
    a,b=np.asarray(a,float),np.asarray(b,float); e=(b-a)/np.linalg.norm(b-a); a,b=a+e*r*s,b-e*r*s; w=np.linalg.norm(b-a)/s; q=Mesh(); q.step=.18
    g=np.random.default_rng(seed*7+3); em2=em if em2 is None else em2
    if kind=='glow':                                                              # four paper leaves with light behind them
        beamx(q,0,w,0,.09,c=c); beamx(q,0,w,.36,.44,c=c); beamx(q,0,w,1.95,2.06,c=c)
        n=5
        for i in range(n): q.box((w*i/n+(.03 if i else 0),-.016,.09),(w*(i+1)/n-(.03 if i<n-1 else 0),.016,.36),'board',c=tuple(np.array(c)*g.uniform(.85,1.1)),drop='z-z+')
        for i in range(1,n): q.box((w*i/n-.03,-.035,.09),(w*i/n+.03,.035,.36),'wood',c=c,drop='z-z+')
        nl=max(2,round(w/.62)); 
        for i in range(nl): t=g.uniform(.93,1.05); leaf(q,w*i/nl+.002,w*(i+1)/nl-.002,.44,1.95,.012*(-1)**i,-1,pat,em*t,em2*t,c,0,k,tone,ring=(1 if i%2==0 else -1) if nl%2==0 else 0)
        if top=='lit':
            beamx(q,0,w,2.30,H,c=c); nt=2
            for i in range(nt): leaf(q,w*i/nt,w*(i+1)/nt,2.06,2.30,0,-1,'grid',em*.8,em2*.8,c,0,k,tone)
        else: beamx(q,0,w,2.28,H,c=c); hanji(q,0,w,2.06,2.28)
    elif kind=='open':                                                            # doors pushed aside, a wide way through
        x0=(w-ow)/2; x1=x0+ow; beamx(q,0,w,0,.035,t=.06,c=c); beamx(q,0,w,1.95,2.06,c=c); beamx(q,0,w,2.28,H,c=c)
        if x0>.12:
            for u,v,rg in ((0,x0,1),(x1,w,-1)): leaf(q,u,v,.035,1.95,0,-1,pat,em,em2,c,.30,k,tone,ring=rg)
        nt=3
        if top=='lit':
            for i in range(nt): leaf(q,w*i/nt,w*(i+1)/nt,2.06,2.28,0,-1,'grid',em*.9,em2*.9,c,0,k,tone)
        else: hanji(q,0,w,2.06,2.28)
    elif kind=='shut':
        beamx(q,0,w,0,.035,t=.06,c=c); beamx(q,0,w,1.95,2.06,c=c); beamx(q,0,w,2.28,H,c=c); hanji(q,0,w,2.06,2.28)
        x0=(w-ow)/2
        for u,v,rg in ((0,x0,1),(x0+ow,w,-1)): leaf(q,u,v,.035,1.95,0,-1,pat,em,em2,c,.30,k,tone)
        if not skip:
            for u,v,rg in ((x0,x0+ow/2,1),(x0+ow/2,x0+ow,-1)): leaf(q,u+.002,v-.002,.035,1.95,0,-1,pat,em,em2,c,.30,k,tone,ring=rg)
    elif kind=='wall': beamx(q,0,w,0,.09,c=c); beamx(q,0,w,2.28,H,c=c); hanji(q,0,w,.09,2.28)
    elif kind=='mid': beamx(q,0,w,0,.09,c=c); beamx(q,0,w,1.05,1.14,c=c); beamx(q,0,w,2.28,H,c=c); hanji(q,0,w,.09,1.05); hanji(q,0,w,1.14,2.28)
    elif kind=='win':
        beamx(q,0,w,0,.09,c=c); beamx(q,0,w,2.28,H,c=c); u,v=w/2-.55,w/2+.55; beamx(q,0,w,.82,.90,c=c); beamx(q,0,w,1.72,1.80,c=c); q.box((u-.07,-.05,.90),(u,.05,1.72),'wood',c=c); q.box((v,-.05,.90),(v+.07,.05,1.72),'wood',c=c)
        hanji(q,0,w,.09,.82); hanji(q,0,w,1.80,2.28); hanji(q,0,u-.07,.90,1.72); hanji(q,v+.07,w,.90,1.72)
        for i in range(2): leaf(q,u+.55*i,u+.55*(i+1),.90,1.72,0,-1,pat,em,em2,c,0,k,tone,ring=1 if i==0 else -1)
    elif kind=='strip':                                                           # high strip of lit lattice, wall below
        beamx(q,0,w,0,.09,c=c); beamx(q,0,w,2.0,2.06,c=c); beamx(q,0,w,2.29,H,c=c); hanji(q,0,w,.09,2.0)
        for i in range(3): leaf(q,w*i/3,w*(i+1)/3,2.06,2.29,0,-1,'grid',em,em2,c,0,k,tone)
    elif kind=='head': beamx(q,0,w,1.95,2.06,c=c); beamx(q,0,w,2.28,H,c=c); hanji(q,0,w,2.06,2.28)
    if extra: extra(q,w)
    place(m,q,a,b,z0,inside,s)
def post(m,x,y,z0,z1,r=.10,c=WOOD,mt='wood',rnd_=False):
    if rnd_: m.tube([[x,y,z] for z in np.linspace(z0,z1,max(2,int((z1-z0)/.2)+1))],r,mt,16,c=c,caps=False)
    else: m.box((x-r,y-r,z0),(x+r,y+r,z1),mt,c=c,drop='z-z+',step=.15)
def floor(m,x0,x1,y0,y1,z,mt='jangpan',step=.055,c=WHITE,u=None): P=[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]]; m.quad(P,mt,c=c,u=u or [p[:2] for p in P],step=step)
def ceil(m,x0,x1,y0,y1,z,kind='paper',c=WOOD,step=.16):
    P=[[x0,y1,z],[x1,y1,z],[x1,y0,z],[x0,y0,z]]
    if kind=='paper':
        m.quad(P,'hanji',c=(.96,.95,.92),u=[p[:2] for p in P],step=step); n=3
        for i in range(1,n): x=x0+(x1-x0)*i/n; m.box((x-.014,y0,z-.022),(x+.014,y1,z),'wood',c=c,drop='z+y-y+',step=.3); y=y0+(y1-y0)*i/n; m.box((x0,y-.014,z-.020),(x1,y+.014,z),'wood',c=c,drop='z+x-x+',step=.3)
    else:                                                                       # round rafters with white clay between them
        ax=0 if kind=='rx' else 1; m.quad(P,'plaster',c=(.95,.93,.88),u=[p[:2] for p in P],step=step); lo,hi=(x0,x1) if ax==0 else (y0,y1); n=round((hi-lo)/.34)
        for i in range(n):
            t=lo+(i+.5)*(hi-lo)/n; A,B=([t,y0,z-.045],[t,y1,z-.045]) if ax==0 else ([x0,t,z-.045],[x1,t,z-.045]); m.tube([np.array(A)+(np.array(B)-A)*k for k in np.linspace(0,1,10)],.055,'wood',8,c=tuple(np.array(c)*(1+.12*np.sin(i*7.1))),caps=False)
# ---------------------------------------------------------------- things
BRASS=(1.,1.,1.)
def bowl(m,x,y,z,level=.8,seed=1,spoon=None,k=1.,cl=None):
    """brass bowl; level 0 empty .. 1 full. spoon: angle in degrees or None"""
    q=Mesh(); R=.078; prof=[(.036,0),(.040,.004),(.040,.010),(.052,.018),(.068,.040),(.0765,.062),(.079,.078),(.0815,.080)]; q.lathe(prof,'brass',28); inn=[(.0800,.0805),(.0765,.078),(.074,.062),(.066,.042),(.050,.022),(.028,.013),(0.0005,.011)]; q.lathe(inn,'brass',28)
    if level>.02:
        zz=.014+.056*level; rr=float(np.interp(zz,[.011,.022,.042,.062,.078],[.0,.050,.066,.074,.0765])); g=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,29); r=np.linspace(0,1,9); A,RR=np.meshgrid(a,r); hgt=zz+.0016*fbm(np.cos(A)*RR*3+seed,np.sin(A)*RR*3,seed,3)+.0022*RR**12; p=np.stack([RR*rr*np.cos(A),RR*rr*np.sin(A),hgt],-1); q.grid(p,'patjuk',u=np.stack([p[...,0]*5+.5,p[...,1]*5+.5],-1),flip=False)
        for i in range(max(0,int(round(5*level)))): t=i*2.4+seed; u=rr*(.25+.42*(i%3)/2); o=np.array([u*np.cos(t),u*np.sin(t),zz-.001]); an=np.linspace(-.25,np.pi/2,7); q.lathe([(max(.0004,.0115*np.cos(v)),.0115*np.sin(v)) for v in an],'rice',12,o=o)
    if spoon is not None:
        t=np.radians(spoon); d=np.array([np.cos(t),np.sin(t)]); n_=np.array([-d[1],d[0]]); zz=.014+.056*max(level,.05); a0=np.array([*(d*.028),zz+.004]); a1=np.array([*(d*.0815),.086]); a2=np.array([*(d*.185),.118]); P=[a0+(a1-a0)*k_ for k_ in np.linspace(0,1,5)]+[a1+(a2-a1)*k_ for k_ in np.linspace(.2,1,5)]; q.tube(P,[.0045,.004,.0032,.003,.003,.003,.003,.0032,.0036,.0042],'brass',6)
        u=np.linspace(0,2*np.pi,15); rr=np.linspace(0,1,4); A,RR=np.meshgrid(u,rr); c0=np.array([*(d*.012),zz+.003]); p=c0+np.stack([RR*.021*np.cos(A)*d[0]+RR*.017*np.sin(A)*n_[0],RR*.021*np.cos(A)*d[1]+RR*.017*np.sin(A)*n_[1],.004*RR**2],-1); q.grid(p,'brass')
    M=np.eye(4)*k; M[3,3]=1; M[:3,3]=[x,y,z]; m.add(q,M)
def soban(m,x,y,z,k=1.,h=.27,r=.215,c=(.19,.075,.045)):
    """small round tray table with twelve sides and curved tiger legs"""
    q=Mesh(); a=np.linspace(0,2*np.pi,13); q.step=.07
    q.octa([(r*.88,h-.016),(r,h-.012),(r,h+.024),(r*.95,h+.022),(r*.93,h),(0.0004,h)],'black',12,c=c)
    for i in range(4):
        t=np.pi/4+i*np.pi/2; d=np.array([np.cos(t),np.sin(t)]); f=lambda u:(r*(.80+.16*np.sin(u*3.1)-.10*u+.10*max(0,u-.8)*5)); P=[[*(d*f(u)),(h-.014)*(1-u)+.012*u] for u in np.linspace(0,1,9)]; q.tube(P,[.017,.021,.020,.017,.014,.012,.012,.014,.019],'black',7,c=c)
    q.tube([[r*.72*np.cos(t),r*.72*np.sin(t),.045] for t in np.linspace(0,2*np.pi,25)],.008,'black',5,c=c,caps=False); an=np.linspace(0,2*np.pi,25); q.grid(np.stack([np.stack([r*.86*np.cos(an),r*.86*np.sin(an),np.full(25,h-.014)],-1),np.stack([r*.80*np.cos(an),r*.80*np.sin(an),h-.055-.012*np.cos(an*4)],-1)]),'black',c=c)
    M=np.eye(4)*k; M[3,3]=1; M[:3,3]=[x,y,z]; m.add(q,M)
def lantern(m,x,y,z,k=1.,em=1.,w=.115,h=.46,c=(.36,.22,.15),rot_=0.):
    """square paper floor lamp"""
    q=Mesh(); q.step=.1
    for sx in (-1,1):
        for sy in (-1,1): q.box((sx*w-.009,sy*w-.009,0),(sx*w+.009,sy*w+.009,h+.04),'wood',c=c)
    for zz in (.05,.17,h*.60,h): 
        for sg in (-1,1): q.box((-w,sg*w-.007,zz-.007),(w,sg*w+.007,zz+.007),'wood',c=c); q.box((sg*w-.007,-w,zz-.007),(sg*w+.007,w,zz+.007),'wood',c=c)
    q.box((-w,-w,.05),(w,w,.062),'wood',c=c); j=w-.002
    for a,b in (((-j,-j),(j,-j)),((j,-j),(j,j)),((j,j),(-j,j)),((-j,j),(-j,-j))): P=[[*a,.17],[*b,.17],[*b,h],[*a,h]]; q.quad(P,'lamp',c=(1,1,1,em),u=[[0,1],[.3,1],[.3,0],[0,0]],step=.08)
    P=[[-j,-j,h],[j,-j,h],[j,j,h],[-j,j,h]]; q.quad(P,'lamp',c=(1,1,1,em*.7),u=[[0,1],[.3,1],[.3,.7],[0,.7]])
    M=rot(rot_,(x,y,z),k); m.add(q,M)
def candle(m,x,y,z,k=1.,h=.42,em=1.):
    q=Mesh(); q.lathe([(.065,0),(.070,.006),(.060,.014),(.020,.024),(.012,.05),(.018,.07),(.011,.10),(.010,h*.72),(.016,h*.76),(.010,h*.80),(.034,h*.84),(.036,h*.85),(.008,h*.86)],'brass',18); q.lathe([(.011,h*.85),(.011,h+.06),(.006,h+.066),(.0004,h+.066)],'rice',10,c=(1.,.95,.82)); fl=[(.0004,h+.072),(.0055,h+.082),(.0062,h+.090),(.0045,h+.104),(.0018,h+.120),(.0003,h+.128)]; q.lathe(fl,'flame',8,c=(1,1,1,em)); M=np.eye(4)*k; M[3,3]=1; M[:3,3]=[x,y,z]; m.add(q,M); return np.array([x,y,z+k*(h+.095)])
def cushion(m,x,y,z,k=1.,w=.30,c=(.42,.07,.07),a=0.):
    u=np.linspace(-1,1,17); A,B=np.meshgrid(u,u); e=(np.abs(A)**5+np.abs(B)**5)**.2; f=np.maximum(np.abs(A),np.abs(B))/np.maximum(e,1e-6); A,B=A*np.minimum(1,f),B*np.minimum(1,f); e=np.maximum(np.abs(u)[None],np.abs(u)[:,None]); h=.075*np.sqrt(np.maximum(0,1-e**5))*(1-.12*np.exp(-(A**2+B**2)*9)); q=Mesh(); g=np.stack([A*w,B*w,h+.004],-1); q.grid(g,'silk',c=c,u=np.stack([A*.5,B*.5],-1),flip=True); m.add(q,rot(a,(x,y,z),k))
def chest(m,x,y,z,inside,w=.92,h=.62,d=.42,quilts=True,k=1.):
    """blanket chest with quilts on it; front looks along inside"""
    q=Mesh(); q.step=.14; P=[[-w/2,-d,.09],[w/2,-d,.09],[w/2,-d,h],[-w/2,-d,h]]; q.quad(P,'chest',u=[[0,1],[1,1],[1,0],[0,0]]); c=(.36,.19,.12); q.box((-w/2,-d+.004,.09),(w/2,0,h),'wood',c=c,drop='y-'); q.box((-w/2-.02,-d-.015,h),(w/2+.02,.01,h+.022),'wood',c=c)
    for sx in (-1,1): q.box((sx*(w/2-.05)-.04,-d+.02,0),(sx*(w/2-.05)+.04,-.03,.09),'wood',c=c)
    if quilts: a,b=w*.44,h+.022; hh=.62; P=[[-a,-d+.03,b],[a,-d+.03,b],[a,-d+.05,b+hh],[-a,-d+.05,b+hh]]; q.quad(P,'quilts',u=[[0,1],[1,1],[1,0],[0,0]]); q.box((-a,-d+.05,b),(a,-.02,b+hh),'silk',c=(.20,.06,.06),drop='y-')
    n=np.array([*inside,0.]); ey=-n; ex=np.cross(ey,Z); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2]=ex*k,ey*k,Z*k; M[:3,3]=[x,y,z]; m.add(q,M)
def folding(m,a,b,z,inside,tex,n=4,h=1.72,foot=.12,fold=.07,u0=0.,u1=1.,s=1.):
    """painted folding screen from a to b (x,y)"""
    a,b=np.asarray(a,float),np.asarray(b,float); w=np.linalg.norm(b-a)/s; q=Mesh(); q.step=.14; p=w/n
    for i in range(n):
        y0,y1=(0,-fold) if i%2==0 else (-fold,0); A=np.array([i*p,y0,0.]); B=np.array([(i+1)*p,y1,0.]); f=.022; e=(B-A)/np.linalg.norm(B-A); nn=np.cross(e,Z)
        q.quad([A+Z*foot,B+Z*foot,B+Z*(foot+h),A+Z*(foot+h)],tex,u=[[u0+(u1-u0)*i/n,1],[u0+(u1-u0)*(i+1)/n,1],[u0+(u1-u0)*(i+1)/n,0],[u0+(u1-u0)*i/n,0]]); q.quad([B-nn*.012+Z*foot,A-nn*.012+Z*foot,A-nn*.012+Z*(foot+h),B-nn*.012+Z*(foot+h)],'hanji',c=(.6,.55,.5))
        for (t0,t1,z0,z1) in ((0,f,foot-.08,foot+h+.02),(p-f,p,foot-.08,foot+h+.02),(0,p,foot-.05,foot),(0,p,foot+h,foot+h+.03)):
            P=[A+e*t0+nn*.006+Z*z0,A+e*t1+nn*.006+Z*z0,A+e*t1+nn*.006+Z*z1,A+e*t0+nn*.006+Z*z1]; q.quad(P,'black',c=(.10,.07,.06))
    place(m,q,a,b,z,inside,s)
def desk(m,x,y,z,a=0.,book=True):
    q=Mesh(); q.step=.12; c=(.40,.22,.14); q.box((-.36,-.15,.25),(.36,.15,.275),'wood',c=c); q.box((-.36,-.15,.275),(-.335,.15,.30),'wood',c=c); q.box((.335,-.15,.275),(.36,.15,.30),'wood',c=c)
    for sx in (-1,1): q.box((sx*.31-.012,-.13,0),(sx*.31+.012,.13,.25),'wood',c=c)
    q.box((-.30,-.13,.17),(.30,.13,.25),'wood',c=tuple(np.array(c)*.8))
    if book:
        for i,(sx) in enumerate((-1,1)):
            u=np.linspace(0,1,8); xx=sx*u*.105; zz=.279+.010*np.sin(np.clip(u*3.4,0,3.14)); g=np.stack([np.stack([xx,np.full(8,-.13),zz],-1),np.stack([xx,np.full(8,.13),zz],-1)]); q.grid(g,'hanji',c=(.92,.88,.78),flip=sx<0 and True or True if sx>0 else False)
    m.add(q,rot(a,(x,y,z)))
def brazier(m,x,y,z):
    m.lathe([(.12,0),(.13,.02),(.10,.05),(.11,.09),(.19,.13),(.215,.20),(.235,.215),(.235,.225),(.20,.222),(.19,.19),(.0005,.17)],'iron',22,o=(x,y,z),c=(.5,.47,.45)); a=np.linspace(0,6.2832,17); r=np.linspace(0,1,6); A,RR=np.meshgrid(a,r); m.grid(np.stack([x+RR*.17*np.cos(A),y+RR*.17*np.sin(A),z+.197+.02*(1-RR**2)],-1),'ember',c=(.6,.58,.56,.16))
def jar(m,x,y,z,k,c,snow=True,n=18):
    pr=[(.22,0),(.33,.14),(.42,.44),(.40,.64),(.29,.84),(.27,.88),(.31,.90),(.31,.95),(.18,1.02),(.05,1.05),(.05,1.10),(.0005,1.11)]; m.lathe([(r*k,zz*k) for r,zz in pr],'onggi',n,o=(x,y,z),c=c)
    if snow: pr=[(.325,.93),(.345,.97),(.335,1.04),(.27,1.12),(.15,1.18),(.0005,1.20)]; m.lathe([(r*k,zz*k) for r,zz in pr],'snow',n,o=(x,y,z))
def smear(m,p,n,w,h,which='smear',flip=False,c=WHITE):
    """porridge on wood or paper: a clear picture just in front of the surface. p centre, n normal"""
    p,n=np.asarray(p,float),unit(np.asarray(n,float)); ex=np.cross(-n,Z); ex=ex/np.linalg.norm(ex); P=[p-ex*w/2-Z*h/2,p+ex*w/2-Z*h/2,p+ex*w/2+Z*h/2,p-ex*w/2+Z*h/2]; a,b=(1,0) if flip else (0,1); m.quad([q+n*.004 for q in P],which,c=c,u=[[a,1],[b,1],[b,0],[a,0]],step=.12)

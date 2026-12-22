"""Korean timber buildings of a royal tomb: tiled roofs with a real curve, rafters, columns, doors, stone platforms. Local frame: x to the right, y to the back, front looks to -y."""
import numpy as np
from kit import *
RED=(1,1,1); ST=(1.02,1.0,.95)
def roof_height(t,H,sag): return H*(1-t)-sag*np.sin(np.pi*np.clip(t,0,1))*.9          # t 0 ridge .. 1 eave: steep near the ridge, flat at the eave
def slope(m,L,S,H,z,sg=1,sag=.28,lift=.34,tile=.31,lime=False,kick=2.6,cap=None,top=0.):
    """one tiled roof slope. ridge along x (length L), eave at y=-S*sg. hip: (a) shortens the ridge side for a hipped end"""
    n=int(round(L/tile)); cols=n*10+1; x=np.linspace(-L/2,L/2,cols); ph=(x+L/2)/L*n; f=ph-np.floor(ph); d=np.abs(f-.5)*tile; r=.074
    bump=np.where(d<r,np.sqrt(np.maximum(r*r-d*d,0))*1.05,-.035*np.cos((d-r)/(tile/2-r)*np.pi/2+np.pi/2*0)*np.clip((d-r)/(tile/2-r),0,1)); rows=max(4,int(round(np.hypot(S,H)/.27))); t=np.repeat(np.arange(rows+1),2)[1:-1]/rows; st=np.tile([0.,.02],rows)
    up=lambda x,t:lift*(np.abs(x)/(L/2))**kick*np.clip(t,0,1)**1.3+.10*(np.abs(x)/(L/2))**2.2
    t=top+(1-top)*t; XX,TT=np.meshgrid(x,t); XX=XX if cap is None else np.sign(XX)*np.minimum(np.abs(XX),cap(TT)); zz=z+roof_height(TT,H,sag)+up(XX,TT)+bump+st[:,None]*(1+.5*(bump>0)); yy=-sg*(S*TT*(1+.035*(np.abs(XX)/(L/2))**2.5)); g=np.stack([XX,yy,zz],-1)
    v=np.repeat(np.arange(rows),2); j=h1(np.floor(ph)[None,:]*1.7,v[:,None]*3.1+z*7); c=(.80+.34*j)*(1-.22*(bump<-.01)*1.); c=np.stack([c,c*1.0,c*1.02],-1)
    m.grid(g,'roof',c=c,flip=sg<0,u=np.stack([XX*.6,TT*S*.6],-1))
    # eave: closed front of every tile, a round end tile with lime, and the board below
    e=g[-1]; bot=e.copy(); bot[:,2]=z+roof_height(1,H,sag)+up(x,1)-.055; m.grid(np.stack([e,bot]),'roof',c=(.72,.72,.74),flip=sg<0)
    for k in range(n):
        xc=-L/2+(k+.5)*L/n; ye=-sg*S*(1+.035*(abs(xc)/(L/2))**2.5); ze=z+roof_height(1,H,sag)+up(xc,1)+.012; a=np.linspace(0,2*np.pi,11); q=np.stack([xc+.082*np.cos(a),np.full(11,ye-sg*.012),ze+.082*np.sin(a)],-1); o=np.arange(10); i=np.stack([np.full(10,11),o,(o+1)%10],-1); i=i if sg>0 else i[:,::-1]
        m.put(np.r_[q,[[xc,ye-sg*.02,ze]]],[0,-sg,.0],np.r_[q[:,[0,2]],[[xc,ze]]],(1.75,1.74,1.66) if lime else (.9,.9,.92),'plaster' if lime else 'roof',i)
    return up
def eaves(m,L,S,H,z,wall,sg=1,sag=.28,lift=.34,kick=2.6,mat='wood',col=(.62,.5,.4),plank=(.7,.6,.5),two=False,tip=None,step=.33,cap=None):
    """rafters and sheathing under one slope, from the wall line (y=-wall) out to the eave"""
    up=lambda x,t:lift*(np.abs(x)/(L/2))**kick*np.clip(t,0,1)**1.3+.10*(np.abs(x)/(L/2))**2.2; n=int(round((L-.3)/step)); x=np.linspace(-L/2,L/2,n*2+1); T=np.linspace(max(.0,(wall-.5)/S),.985,6); XX,TT=np.meshgrid(x,T); XX=XX if cap is None else np.sign(XX)*np.minimum(np.abs(XX),cap(TT))
    under=lambda x,t:z+roof_height(t,H,sag)+up(x,t)-.075; yy=-sg*S*TT*(1+.035*(np.abs(XX)/(L/2))**2.5); m.grid(np.stack([XX,yy,under(XX,TT)],-1),'plain' if mat!='wood' else 'plaster',c=plank,flip=sg>0)
    for k in range(n):
        xc=-L/2+.15+(k+.5)*(L-.3)/n; t0=(wall-.4)/S; t1=.80 if two else .955
        if cap is not None:
            g=np.linspace(0,1,101); ok=g[np.abs(xc)<=cap(g)+1e-9]; t0=max(t0,ok[0] if len(ok) else 1.)
            if t0>t1-.06: continue
        P=[[xc,-sg*S*t*(1+.035*(abs(xc)/(L/2))**2.5),under(xc,t)-.075] for t in np.linspace(t0,t1,4)]; m.tube(P,[.068,.068,.066,.058],mat,8,c=col)
        if two:
            t0,t1=.72,.975; a=np.array([xc,-sg*S*t0*(1+.035*(abs(xc)/(L/2))**2.5),under(xc,t0)-.028]); b=np.array([xc,-sg*S*t1*(1+.035*(abs(xc)/(L/2))**2.5),under(xc,t1)-.045]); w=X*.042; h=Z*.045
            for q in ([a-w-h,b-w-h,b-w+h,a-w+h],[b+w-h,a+w-h,a+w+h,b+w+h],[a+w-h,b+w-h,b-w-h,a-w-h],[b-w-h,b+w-h,b+w+h,b-w+h]): m.quad(q if sg>0 else q[::-1],mat,c=col)
    xs=np.linspace(-L/2,L/2,41)
    for t,hh in ((.985,.07),)+(((.80,.06),) if two else ()):
        a=np.stack([xs,-sg*S*t*(1+.035*(np.abs(xs)/(L/2))**2.5),under(xs,t)+.02],-1); b=a-Z*hh; m.grid(np.stack([a,b]),mat,c=col,flip=sg<0); m.grid(np.stack([b,b+Y*sg*.09]),mat,c=col,flip=sg<0)
def ridge(m,P,w=.26,h=.42,lime=True,cap=.09):
    """ridge along a curve: a stack of thin tiles, limewashed or bare, and round tiles on top"""
    P=np.asarray(P,float); d=np.gradient(P,axis=0); s=unit(np.cross(d,Z)); lay=[(w/2,0),(w/2,h*.5),(w/2-.02,h*.5),(w/2-.02,h),(0,h)]; c=(1.6,1.6,1.55) if lime else (.85,.85,.88); mt='plaster' if lime else 'roof'
    if not lime:
        k=max(3,int(h/.055)); lay=[]; 
        for i in range(k): lay+= [(w/2+(.012 if i%2 else 0),h*i/k),(w/2+(.012 if i%2 else 0),h*(i+.72)/k),(w/2-.02,h*(i+.72)/k),(w/2-.02,h*(i+1)/k)]
        lay.append((0,h))
    if lime: c=(.98,.98,.95)
    for sg in (1,-1):
        g=np.stack([P+s*sg*a+Z*b for a,b in lay]); m.grid(g,mt,c=c,flip=sg>0)
    m.tube(P+Z*(h+.015),cap,'roof',8,c=(.95,.95,.97))
    for e,sg in ((0,-1),(-1,1)): q=np.array([P[e]+s[e]*w/2,P[e]-s[e]*w/2,P[e]-s[e]*w/2+Z*h,P[e]+s[e]*w/2+Z*h]); m.quad(q if sg<0 else q[::-1],mt,c=c)
def beast(m,o,dx,k=1.):
    """small clay guardian on a descending ridge"""
    g=np.random.default_rng(int(abs(o[0]*31+o[1]*17+o[2]*7))); o=np.asarray(o,float); m.lathe([(.07*k,0),(.085*k,.08*k),(.06*k,.2*k),(.075*k,.27*k),(.05*k,.35*k),(0,.38*k)],'roof',7,o=o,c=(.8,.8,.82))
def gable(m,L,S,H,z,wall,lift=.34,sag=.28,lime=True,board=('redwood',RED),timber=('wood',(.62,.5,.4)),plank=(.7,.6,.5),two=False,ends=(1,1),pung=(1,1),rh=.42,beasts=0,drop=1.0,limetip=False,back=True):
    """gabled (matbae) roof: ridge along x, both slopes, rafters, ridges, gable boards. L includes the overhang at the ends"""
    for sg in ((1,-1) if back else (1,)):
        up=slope(m,L,S,H,z,sg,sag,lift,lime=limetip); eaves(m,L,S,H,z,wall,sg,sag,lift,mat=timber[0],col=timber[1],plank=plank,two=two)
    x=np.linspace(-L/2+.05,L/2-.05,33); zr=z+H+.10*(np.abs(x)/(L/2))**2.2+.02; zr=zr+.16*(np.abs(x)/(L/2))**4; ridge(m,np.stack([x,0*x,zr],-1),h=rh,lime=lime)
    for e,sx in ((0,-1),(1,1)):
        if not ends[e]: continue
        for sg in ((1,-1) if back else (1,)):
            t=np.linspace(0,.985,18); xx=np.full(18,sx*(L/2-.16)); q=np.stack([xx,-sg*S*t*(1+.035*(1-.32/L)**2.5),z+roof_height(t,H,sag)+up(xx,t)+.05],-1); ridge(m,q,w=.22,h=.2 if not lime else .24,lime=lime,cap=.08)
            for b in range(beasts): i=6+b*2; beast(m,q[i]+Z*.3,sx)
            xb=sx*(L/2-.02); b0=np.stack([np.full(18,xb),q[:,1],q[:,2]-.10],-1); b1=b0-Z*(.34+.10*(t[:,None]*(1-t[:,None])*4)); m.grid(np.stack([b0,b1]),timber[0] if not lime else board[0],c=timber[1] if not lime else (.8,.8,.8),flip=(sx*sg)>0)
            m.grid(np.stack([b0-X*sx*.05,b1-X*sx*.05]),timber[0],c=timber[1],flip=(sx*sg)<0)
            tx=np.linspace(L/2-1.15,L/2-.05,5); XX,TT=np.meshgrid(tx*sx,t); m.grid(np.stack([XX,-sg*S*TT*1.03,z+roof_height(TT,H,sag)+up(XX,TT)-.08],-1),'plain' if lime else 'plaster',c=plank,flip=(sx*sg)>0)
        if pung[e]:
            xb=sx*(L/2-.28); k=int(2*S*.86/.2); ys=np.linspace(-S*.86,S*.86,k+1); top=lambda y:z+roof_height(np.abs(y)/S,H,sag)+up(np.full_like(y,xb),np.abs(y)/S)-.16; low=lambda y:z-.12*drop+.18*(np.abs(y)/S)**2-(.0 if True else 0)
            for a,b in zip(ys[:-1],ys[1:]):
                yy=np.array([a,b]); q=np.array([[xb,a,low(yy)[0]],[xb,b,low(yy)[1]],[xb,b,top(yy)[1]],[xb,a,top(yy)[0]]]); s=.86+.24*h1(a*9.1,z)[0]; cc=tuple(np.array(board[1])*s); m.quad(q if sx>0 else q[::-1],board[0],c=cc); m.quad((q-X*sx*.04)[::-1] if sx>0 else (q-X*sx*.04),board[0],c=tuple(np.array(board[1])*.6))
                m.box((min(xb,xb+sx*.03),b-.025,low(yy)[1]),(max(xb,xb+sx*.03),b+.025,top(yy)[1]-.02),board[0],c=tuple(np.array(board[1])*.92)) if abs(b)<S*.85 else None
def column(m,x,y,z0,z1,r=.18,mat='redwood',c=RED,foot=True,base=True):
    if base: m.lathe([(r*1.75,z0-.02),(r*1.75,z0+.05),(r*1.45,z0+.12),(r*1.05,z0+.14)],'granite',14,o=(x,y,0),c=ST)
    a=z0+(.13 if base else 0); m.tube([[x,y,a],[x,y,a+.55],[x,y,(a+z1)/2],[x,y,z1]],[r,r,r*.98,r*.92],mat,16,c=c)
    if foot: m.tube([[x,y,a-.002],[x,y,a+.5]],[r+.004,r+.004],'plaster',16,c=(.95,.97,1.0),caps=False); m.tube([[x,y,a+.5],[x,y,a+.54]],[r+.005,r+.005],'plain',16,c=(.10,.14,.22),caps=False)
def door(m,x0,x1,z0,z1,y,tex='doorplain',open_=0.,side=1,back=True,glow=False,c=(1,1,1)):
    """a pair of leaves cut from one picture of a closed pair; open_ degrees swings both to the outside (-y)"""
    w=(x1-x0)/2; tt=.045
    for k,(hx,sg) in enumerate(((x0,1),(x1,-1))):
        a=np.radians(open_)*sg; d=np.array([np.cos(a)*sg,-abs(np.sin(a)),0]); n=np.cross(d,Z)*sg*1.; n=np.array([-abs(np.sin(a))*sg*1.,-np.cos(a),0]) if open_ else np.array([0,-1.,0]); h=np.array([hx,y,0]); A,B=h+Z*z0,h+d*w+Z*z0; u=(0,.5) if k==0 else (1,.5); q=[A,B,B+Z*(z1-z0),A+Z*(z1-z0)]; uv=[(u[0],1),(u[1],1),(u[1],0),(u[0],0)]
        if sg<0: q=[q[1],q[0],q[3],q[2]]; uv=[uv[1],uv[0],uv[3],uv[2]]
        q=np.array(q); m.put(q+n*tt/2,n,uv,(*c,.35 if glow else 1.),tex,[[0,1,2],[0,2,3]])
        if back: m.put((q-n*tt/2)[::-1],-n,uv[::-1],(*c,.35 if glow else 1.),tex,[[0,1,2],[0,2,3]])
        e=h+d*w; m.quad([e+n*tt/2+Z*z0,e-n*tt/2+Z*z0,e-n*tt/2+Z*z1,e+n*tt/2+Z*z1] if sg>0 else [e-n*tt/2+Z*z0,e+n*tt/2+Z*z0,e+n*tt/2+Z*z1,e-n*tt/2+Z*z1],'wood' if tex=='doorplain' else 'greenwood',c=(.5,.4,.32) if tex=='doorplain' else (1,1,1))
def ashlar(m,x0,x1,y0,y1,z0,z1,rows=3,cap=True,seed=0,sides='x-x+y-y+',c=ST):
    """stone platform: long dressed stones in rows, a paving of stones on top"""
    g=np.random.default_rng(seed); h=(z1-z0)/rows; dp=.35
    for r in range(rows):
        a,b=z0+h*r,z0+h*(r+1); o=.03*(rows-1-r)+(.04 if r==rows-1 else 0)
        for s,(p,q,fx) in {'y-':(x0,x1,0),'y+':(x0,x1,1),'x-':(y0,y1,2),'x+':(y0,y1,3)}.items():
            if s not in sides: continue
            t=p-o
            while t<q+o-.01:
                l=min(q+o-t,g.uniform(.9,1.9)); l=q+o-t if q+o-t-l<.5 else l; k=c*np.array(g.uniform(.86,1.08)) if False else tuple(np.array(c)*g.uniform(.84,1.08)); d=g.uniform(-.008,.008); e=.006
                lo,hi=(t+e,t+l-e); f=lambda y:np.array([[lo,y],[hi,y]])
                if fx==0: P=[[lo,y0-o+d],[hi,y0-o+d],[hi,y0+dp],[lo,y0+dp]]
                elif fx==1: P=[[hi,y1+o+d],[lo,y1+o+d],[lo,y1-dp],[hi,y1-dp]]
                elif fx==2: P=[[x0-o+d,hi],[x0-o+d,lo],[x0+dp,lo],[x0+dp,hi]]
                else: P=[[x1+o+d,lo],[x1+o+d,hi],[x1-dp,hi],[x1-dp,lo]]
                m.stone(P,a+.004,b-.004,'granite',c=k,bev=.018); t+=l
    if cap: pave(m,x0+dp-.02,x1-dp+.02,y0+dp-.02,y1-dp+.02,z1-.02,seed+5)
def pave(m,x0,x1,y0,y1,z,seed=0,size=.42,mat='brick',c=(1,1,1)):
    g=np.random.default_rng(seed); nx,ny=max(1,round((x1-x0)/size)),max(1,round((y1-y0)/size)); a,b=(x1-x0)/nx,(y1-y0)/ny; m.quad([[x0,y0,z-.02],[x1,y0,z-.02],[x1,y1,z-.02],[x0,y1,z-.02]],'dirt',c=(.55,.52,.5))
    for i in range(nx):
        for j in range(ny): e=.007; t=g.uniform(.82,1.1); m.stone([[x0+i*a+e,y0+j*b+e],[x0+(i+1)*a-e,y0+j*b+e],[x0+(i+1)*a-e,y0+(j+1)*b-e],[x0+i*a+e,y0+(j+1)*b-e]],z-.03,z+g.uniform(-.004,.005),mat,c=tuple(np.array(c)*t),bev=.008)
def stairs(m,x0,x1,y0,y1,z0,z1,axis='y-',n=5,drum=False,c=ST):
    """stone steps; axis: the side one comes from. (x0..x1, y0..y1) is the whole footprint; drum adds round cheek stones"""
    L=(y1-y0) if axis[0]=='y' else (x1-x0)
    for k in range(n):
        a=L*k/n; z=z0+(z1-z0)*(k+1)/n; g=.9+.16*h1(x0+k,y0)[0]; cc=tuple(np.array(c)*g)
        if axis=='y-': P=[[x0,y0+a],[x1,y0+a],[x1,y1],[x0,y1]]
        elif axis=='x+': P=[[x1-a,y0],[x1-a,y1],[x0,y1],[x0,y0]]
        else: P=[[x0+a,y1],[x0+a,y0],[x1,y0],[x1,y1]]
        m.stone(P,z0-.1,z-.004*(k%2),'granite',c=cc,bev=.016)
    if drum:
        for s in (0,1):
            yy=(y0-.24 if s==0 else y1) if axis[0]=='x' else 0; e=1 if axis=='x+' else -1; bx=x0 if axis=='x+' else x1; far=x1 if axis=='x+' else x0; t=np.linspace(0,1,16); R=(z1-z0)*.52
            top=np.array([[bx+(far-bx)*u,z1+.10-(z1-z0-.42)*u**1.5] for u in t]); a=np.linspace(np.pi*.5,-np.pi*.35,9); dr=np.array([[far+e*(.04+.32*np.cos(q)),z0+.26+.28*np.sin(q)] for q in a]); out=np.r_[top,dr,[[far,z0-.1],[bx,z0-.1]]]; ce=out.mean(0)
            for y,sg in ((yy,-1),(yy+.24,1)):
                k=len(out); P=np.c_[out[:,0],np.full(k,y),out[:,1]]; o=np.arange(k); i=np.stack([np.full(k,k),o,(o+1)%k],-1); i=i if (sg*e)>0 else i[:,::-1]; m.put(np.r_[P,[[ce[0],y,ce[1]]]],[0,sg,0],np.r_[P[:,[0,2]],[ce]],ST,'granite',i)
            A=np.c_[out[:,0],np.full(len(out),yy),out[:,1]]; m.grid(np.stack([A,A+Y*.24]),'granite',c=ST,flip=e>0)
def rail(m,a,b,z,h=.75,c=RED,step=.13):
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=int(L/step); q=lambda t,z:np.array([*(a+d*t),z])
    for zz in (z+.1,z+h*.62,z+h): m.tube([q(0,zz),q(L,zz)],.028,'redwood',6,c=c)
    for i in range(n+1): p=q(L*i/n,0); m.tube([p+Z*(z+.02),p+Z*(z+h)],.016 if i%8 else .04,'redwood',5,c=c)

def palzak(m,L,S,H,z,wall,tg=.42,lift=.38,sag=.26,lime=False,timber=('wood',(.62,.5,.4)),plank=(.95,.9,.8),two=False,rh=.4,limetip=True,beasts=0):
    """hipped and gabled (palzak) roof, ridge along x; tg: how far down the gable reaches (0 ridge .. 1 eave)"""
    xg=L/2-S*(1-tg); cap=lambda t:np.where(np.asarray(t)<tg,xg,L/2-S*(1-np.asarray(t))); capy=lambda t:S*np.maximum(np.asarray(t),.0)
    for sg in (1,-1): up=slope(m,L,S,H,z,sg,sag,lift,lime=limetip,cap=cap); eaves(m,L,S,H,z,wall,sg,sag,lift,mat=timber[0],col=timber[1],plank=plank,two=two,cap=cap)
    for sx in (1,-1):
        q=Mesh(); slope(q,2*S,S,H,z,1,sag,lift,lime=limetip,cap=capy,top=tg-.03); eaves(q,2*S,S,H,z,wall,1,sag,lift,mat=timber[0],col=timber[1],plank=plank,two=two,cap=capy)
        m.add(q,rot(90 if sx>0 else -90,at=(sx*(L/2-S),0,0)))
        for sg in (1,-1):
            t=np.linspace(tg,.99,14); xx=sx*cap(t); ridge(m,np.stack([xx,-sg*S*t*(1+.035*(np.abs(xx)/(L/2))**2.5),z+roof_height(t,H,sag)+up(xx,t)+.03],-1),w=.24,h=.24,lime=lime,cap=.08)
            t=np.linspace(0,tg+.03,8); xx=np.full(8,sx*(xg+.02)); g=np.stack([xx,-sg*S*t,z+roof_height(t,H,sag)+up(xx,t)+.03],-1); ridge(m,g,w=.22,h=.2,lime=lime,cap=.08)
            t=np.linspace(0,tg+.02,8); b=np.stack([np.full(8,sx*(xg+.06)),-sg*S*t,z+roof_height(t,H,sag)+up(np.full(8,xg),t)-.04],-1); m.grid(np.stack([b,b-Z*.3]),timber[0],c=timber[1],flip=(sx*sg)>0)
            t=np.linspace(max(.4,(wall-.2)/S),.97,5); xx=sx*cap(t); m.tube(np.stack([xx,-sg*S*t*1.02,z+roof_height(t,H,sag)+up(xx,t)-.2],-1),[.11]*5,timber[0],6,c=timber[1])
        yy=np.linspace(-S*tg,S*tg,9); zz=z+roof_height(np.abs(yy)/S,H,sag)+up(np.full(9,xg),np.abs(yy)/S)-.08; zb=z+float(roof_height(tg,H,sag))-.1; m.grid(np.stack([np.stack([np.full(9,sx*(xg-.12)),yy,zz],-1),np.stack([np.full(9,sx*(xg-.12)),yy,np.full(9,zb)],-1)]),'brick' if not lime else 'redwood',c=(1.1,1.05,1.),flip=sx>0)
    x=np.linspace(-xg-.12,xg+.12,25); ridge(m,np.stack([x,0*x,z+H+up(x,0*x)+.02+.12*(np.abs(x)/xg)**4],-1),h=rh,lime=lime)
BROWN=(.50,.36,.27); DARK=(.36,.26,.2)
def bay(m,a,b,z0,z1,kind,out,mat=('wood',BROWN),lit=False,opn=0.,inner='plaster',sill=.42):
    """one wall between two columns a, b (x,y); out: unit vector to the outside. Built flat and turned into place"""
    a,b=np.asarray(a,float),np.asarray(b,float); w=np.linalg.norm(b-a); q=Mesh(); tm,tc=mat; g=.10; h=z1-z0; PL=(1,1,1)
    def wood(x0,x1,y0,y1,c=tc): q.box((x0,-.06,y0),(x1,.06,y1),tm,c=c)
    def fill(x0,x1,y0,y1,mt='plaster',c=PL):
        if x1-x0>.02 and y1-y0>.02: q.quad([[x0,-.02,y0],[x1,-.02,y0],[x1,-.02,y1],[x0,-.02,y1]],mt,c=c,u=[[x0,-y0],[x1,-y0],[x1,-y1],[x0,-y1]]); q.quad([[x1,.02,y0],[x0,.02,y0],[x0,.02,y1],[x1,.02,y1]],inner,c=c)
    if kind=='open': wood(0,w,h-.2,h); 
    elif kind=='wall': wood(0,w,h-.18,h); wood(0,w,h*.52,h*.52+.13); wood(0,w,0,.16); fill(0,w,.16,h*.52); fill(0,w,h*.52+.13,h-.18)
    elif kind in ('block','rubble'):
        zt=min(1.35,h*.55); mt='blockwall' if kind=='block' else 'rubble'; q.box((-.1,-.24,-.02),(w+.1,.05,zt),mt,along='z'); q.box((-.12,-.27,zt),(w+.12,.05,zt+.07),'granite',c=(1,1,1)); wood(0,w,zt+.07,zt+.2); wood(0,w,h-.18,h); fill(0,w,zt+.2,h-.18)
    elif kind in ('door','win'):
        dw=min(w-.5,1.5) if kind=='door' else min(w-.7,1.05); s=sill if kind=='door' else .95; dh=min(1.72,h-s-.45) if kind=='door' else .95; x0=(w-dw)/2; wood(0,w,h-.18,h); wood(0,w,0,.14); wood(0,w,s-.12,s); wood(0,w,s+dh,s+dh+.11); wood(x0-.09,x0,s,s+dh); wood(x0+dw,x0+dw+.09,s,s+dh)
        fill(0,w,.14,s-.12); fill(0,x0-.09,s,s+dh); fill(x0+dw+.09,w,s,s+dh); fill(0,w,s+dh+.11,h-.18); door(q,x0,x0+dw,s,s+dh,-.03,'doorplain',opn,glow=lit)
    elif kind=='green':
        wood(0,w,h-.22,h); wood(0,w,0,.16); wood(0,w,h-.62,h-.5); fill(.0,w,h-.5,h-.22,'greenwood',(1,1,1)); dw=(w-.36)/2
        for k in (0,1): door(q,.12+k*(dw+.12),.12+k*(dw+.12)+dw,.16,h-.62,-.02,'doorgreen',opn if (k==0 or opn<0) else opn)
        [wood(x,x+.12,.16,h-.62) for x in (0,.12+dw,w-.12)]
    elif kind=='plank':
        dw=min(w-.5,1.7); s=.12; dh=min(2.05,h-.45); x0=(w-dw)/2; wood(0,w,h-.18,h); wood(0,w,s+dh,s+dh+.12); wood(x0-.1,x0,0,s+dh); wood(x0+dw,x0+dw+.1,0,s+dh); wood(0,w,0,s); fill(0,x0-.1,s,s+dh); fill(x0+dw+.1,w,s,s+dh); fill(0,w,s+dh+.12,h-.18)
        for hx,sg in ((x0,1),(x0+dw,-1)):
            an=np.radians(opn); L=dw/2-.01; leaf=Mesh()
            for k in range(4): leaf.box((L*k/4+.004,-.02,s+.01),(L*(k+1)/4-.004,.02,s+dh-.01),tm,c=tuple(np.array(tc)*(.85+.1*(k%3))),along='z')
            for zz in (.35,1.0,1.65): leaf.box((0,-.045,s+zz-.05),(L,-.02,s+zz+.05),tm,c=tc)
            c_,s_=np.cos(an),np.sin(an); M=np.eye(4); M[:2,:2]=[[c_,s_],[-s_,c_]] if sg>0 else [[-c_,-s_],[-s_,c_]]; M[0,3]=hx; q.add(leaf,M)
    e=(b-a)/w; n=np.asarray(out,float); M=np.eye(4)
    if e[1]*n[0]*-1+e[0]*n[1]*1>0: a,e=b,-e                                                                      # keep the frame right handed: outside is -y of the flat piece
    M[:3,0]=[*e,0]; M[:3,1]=[*(-n),0]; M[:3,3]=[*a,z0]; m.add(q,M)
def body(m,xs,ys,z0,z1,F,B,L_,R_,col=('wood',BROWN),r=.13,sq=True,lit=(),opn={},mat=None,base=True):
    """columns on a grid of xs at the two outer rows and the walls of the four sides"""
    mat=mat or col
    for x in xs:
        for y in (ys[0],ys[-1]):
            if sq: m.lathe([(.27,z0-.02),(.27,z0+.06),(.2,z0+.1)],'granite',4,o=(x,y,0),c=ST); m.box((x-r,y-r,z0+.08),(x+r,y+r,z1),col[0],c=col[1],along='z')
            else: column(m,x,y,z0,z1,r)
    for y in ys[1:-1]:
        for x in (xs[0],xs[-1]): m.box((x-r,y-r,z0+.02),(x+r,y+r,z1),col[0],c=col[1],along='z') if sq else column(m,x,y,z0,z1,r)
    for i in range(len(xs)-1):
        if F[i]: bay(m,(xs[i]+r,ys[0]),(xs[i+1]-r,ys[0]),z0+.05,z1,F[i],(0,-1),mat,lit=('F',i) in lit,opn=opn.get(('F',i),0.))
        if B[i]: bay(m,(xs[i]+r,ys[-1]),(xs[i+1]-r,ys[-1]),z0+.05,z1,B[i],(0,1),mat,lit=('B',i) in lit,opn=opn.get(('B',i),0.))
    for i in range(len(ys)-1):
        if L_[i]: bay(m,(xs[0],ys[i]+r),(xs[0],ys[i+1]-r),z0+.05,z1,L_[i],(-1,0),mat)
        if R_[i]: bay(m,(xs[-1],ys[i]+r),(xs[-1],ys[i+1]-r),z0+.05,z1,R_[i],(1,0),mat)
    for y in (ys[0],ys[-1]): m.box((xs[0]-.25,y-.11,z1),(xs[-1]+.25,y+.11,z1+.24),col[0],c=col[1]); 
    for x in (xs[0],xs[-1]): m.box((x-.1,ys[0],z1),(x+.1,ys[-1],z1+.24),col[0],c=col[1])

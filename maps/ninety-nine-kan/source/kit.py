"""Small numpy modelling kit: grids, boxes, tubes, lathes, polygon stones. Every piece: positions, normals, metre-true uv, colour, material."""
import numpy as np
MATS=['jangpan','hanji','paper','maru','wood','redwood','jeondol','granite','plaster','roof','soot','blockwall','snow','brass','patjuk','rice','shelf1','shelf2','five','flowers','inkhills','chest','quilts','beam','coffer','dragons','throne','smear','smear2','onggi','bark','flame','black','silk','fruit','plaque','board','plain','greenwood','brick','dirt','iron','rubble','lamp','ember']
X,Y,Z=np.eye(3)
def unit(a): a=np.asarray(a,float); return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
class Mesh:
    def __init__(s): s.P,s.N,s.U,s.C,s.M,s.I=[],[],[],[],[],[]; s.n=0
    def put(s,p,n,u,c,m,i):
        p=np.asarray(p,np.float64).reshape(-1,3); k=len(p); c=np.asarray(c,float); c=np.broadcast_to(c,(k,c.shape[-1])) if c.ndim<2 else c.reshape(k,-1)
        if c.shape[1]==3: c=np.c_[c,np.ones(k)]
        s.P.append(p); s.N.append(np.broadcast_to(np.asarray(n,float),(k,3)).copy()); s.U.append(np.asarray(u,float).reshape(k,2)); s.C.append(c.copy()); s.M.append(np.full(k,MATS.index(m),np.uint8)); s.I.append(np.asarray(i,np.int64).reshape(-1,3)+s.n); s.n+=k; return s
    def grid(s,p,m,u=None,c=(1,1,1),flip=False,close=False):
        """p (a,b,3): smooth surface; front side where d/da x d/db points (flip turns it)"""
        p=np.asarray(p,float); a,b=p.shape[:2]; da=np.gradient(p,axis=0); db=np.gradient(p,axis=1)
        if close: db[:,0]=db[:,-1]=(p[:,1]-p[:,-2])/2
        n=np.cross(da,db); n=unit(n)*(-1 if flip else 1); k=np.arange(a*b).reshape(a,b); q=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4); i=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; i=i[:,::-1] if flip else i
        if u is None:
            la=np.r_[np.zeros((1,b)),np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2),0)]; lb=np.c_[np.zeros((a,1)),np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=2),1)]; u=np.stack([lb,la],-1)
        c=np.asarray(c,float); return s.put(p,n.reshape(-1,3),u,c if c.ndim<3 else c.reshape(a*b,-1),m,i)
    step=.18
    def quad(s,p,m,c=(1,1,1),u=None,step=None):
        """flat piece, cut into small squares so that it can carry light at its corners"""
        p=np.asarray(p,float); n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        if u is None: e=unit(p[1]-p[0]); f=np.cross(n,e); u=np.stack([(p-p[0])@e,(p-p[0])@f],-1)
        u=np.asarray(u,float)
        if len(p)==3: return s.put(p,n,u,c,m,[[0,1,2]])
        st=step or s.step; a=max(1,int(np.ceil(max(np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[3]))/st-1e-6))); b=max(1,int(np.ceil(max(np.linalg.norm(p[3]-p[0]),np.linalg.norm(p[2]-p[1]))/st-1e-6)))
        x=np.linspace(0,1,a+1)[None,:,None]; y=np.linspace(0,1,b+1)[:,None,None]; f=lambda q:((q[0]*(1-x)+q[1]*x)*(1-y)+(q[3]*(1-x)+q[2]*x)*y).reshape(-1,q.shape[1]); k=np.arange((a+1)*(b+1)).reshape(b+1,a+1); q=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1).reshape(-1,4)
        c=np.asarray(c,float); c=f(c) if c.ndim==2 else c
        return s.put(f(p),n,f(u),c,m,np.r_[q[:,[0,1,2]],q[:,[0,2,3]]])
    def box(s,lo,hi,m,c=(1,1,1),bev=0.,drop='',along=None,step=None):
        """axis box; uv along the longest side for timber (v runs along the grain)"""
        lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float); L=hi-lo; g=int(np.argmax(L)) if along is None else 'xyz'.index(along); r=(lo[0]*3.7+lo[1]*5.3+lo[2]*1.9)%7
        for ax in range(3):
            a,b=(ax+1)%3,(ax+2)%3
            for sg in (0,1):
                if 'xyz'[ax]+'-+'[sg] in drop: continue
                q=np.zeros((4,3)); q[:,ax]=(lo,hi)[sg][ax]; o=[(0,0),(1,0),(1,1),(0,1)] if sg else [(0,0),(0,1),(1,1),(1,0)]
                for j,(ia,ib) in enumerate(o): q[j,a]=(lo,hi)[ia][a]; q[j,b]=(lo,hi)[ib][b]
                v=g if g!=ax else a; w=[t for t in (a,b) if t!=v][0]; s.quad(q,m,c,u=np.stack([q[:,w]+r,q[:,v]+r*.7],-1),step=step)
        return s
    def tube(s,P,r,m,n=8,c=(1,1,1),caps=True):
        P=np.asarray(P,float); k=len(P); r=np.broadcast_to(np.asarray(r,float),k); run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; a=np.linspace(0,2*np.pi,n+1); u=None; G=np.zeros((k,n+1,3)); N=np.zeros((k,n+1,3))
        for i in range(k):
            d=unit(P[min(i+1,k-1)]-P[max(i-1,0)])
            if u is None: u=np.cross(d,Z if abs(d[2])<.9 else X)
            u=unit(u-d*(u@d)); w=np.cross(d,u); g=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; N[i]=g; G[i]=P[i]+g*r[i]
        K=np.arange(k*(n+1)).reshape(k,n+1); q=np.stack([K[:-1,:-1],K[:-1,1:],K[1:,1:],K[1:,:-1]],-1).reshape(-1,4); U=np.stack([np.broadcast_to(a*max(r.mean(),.02),(k,n+1)),np.broadcast_to(run[:,None],(k,n+1))],-1); s.put(G,N.reshape(-1,3),U,c,m,np.r_[q[:,[0,1,2]],q[:,[0,2,3]]])
        if caps:
            for i,sg in ((0,-1),(k-1,1)):
                d=unit(P[min(i+1,k-1)]-P[max(i-1,0)])*sg; g=np.r_[G[i,:-1],[P[i]]]; e=G[i,0]-P[i]; e=unit(e); f=np.cross(d,e); o=np.arange(n); t=np.stack([np.full(n,n),o,(o+1)%n],-1); s.put(g,d,np.stack([(g-P[i])@e,(g-P[i])@f],-1),c,m,t if sg>0 else t[:,::-1])
        return s
    def lathe(s,prof,m,n=16,o=(0,0,0),c=(1,1,1),sq=0.):
        """profile [(r,z)] upward on the outside; sq: 0 round, n small gives a prism"""
        pr=np.asarray(prof,float); a=np.linspace(0,2*np.pi,n+1); p=np.stack([pr[:,None,0]*np.cos(a),pr[:,None,0]*np.sin(a),np.broadcast_to(pr[:,None,1],(len(pr),n+1))],-1)+np.asarray(o,float); d=np.gradient(pr,axis=0); nn=unit(np.stack([d[:,1],-d[:,0]],-1)); N=np.stack([nn[:,None,0]*np.cos(a),nn[:,None,0]*np.sin(a),np.broadcast_to(nn[:,None,1],(len(pr),n+1))],-1); K=np.arange(len(pr)*(n+1)).reshape(len(pr),n+1); q=np.stack([K[:-1,:-1],K[:-1,1:],K[1:,1:],K[1:,:-1]],-1).reshape(-1,4); run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; U=np.stack([np.broadcast_to(a*pr[:,0].max(),(len(pr),n+1)),np.broadcast_to(run[:,None],(len(pr),n+1))],-1); return s.put(p,N.reshape(-1,3),U,c,m,np.r_[q[:,[0,1,2]],q[:,[0,2,3]]])
    def octa(s,prof,m,n=8,o=(0,0,0),c=(1,1,1)):
        """faceted prism with n flat sides"""
        pr=np.asarray(prof,float); a=np.linspace(0,2*np.pi,n+1)+np.pi/n
        for i in range(len(pr)-1):
            for j in range(n):
                q=[[pr[k,0]*np.cos(a[l]),pr[k,0]*np.sin(a[l]),pr[k,1]] for k,l in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                q=np.asarray(q)+np.asarray(o,float); q=q if pr[i+1,0]>1e-6 else q[:3]
                if pr[i,0]<1e-6: q=q[[0,2,3]]
                if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))>1e-9 : s.quad(q,m,c)
        return s
    def stone(s,poly,z0,z1,m,c=(1,1,1),bev=.025,top=None):
        """upright stone over a counter clockwise polygon (k,2) with a worn edge; z1 may be a number per corner"""
        p=np.asarray(poly,float); k=len(p); ce=p.mean(0); nx=np.roll(p,-1,0); ed=unit(nx-p); en=np.stack([ed[:,1],-ed[:,0]],-1); pn=np.roll(en,1,0); w=1/np.maximum(.35,(1+(en*pn).sum(1)))[:,None]; b=min(bev,.30*np.linalg.norm(p-ce,axis=1).min()); inn=p-(en+pn)*w*b*1.3; z1=np.broadcast_to(np.asarray(z1,float),k); o=np.arange(k); e=(o+1)%k; q=(ce[0]*7.31+ce[1]*3.17)%5
        L=np.linalg.norm(nx-p,axis=1); run=np.r_[0,np.cumsum(L)][:-1]; en3=np.c_[en,np.zeros(k)]; up=unit(en3*.55+Z)       # sides are flat, only the worn edge is rounded
        P=np.r_[np.c_[p,np.full(k,z0)],np.c_[nx,np.full(k,z0)],np.c_[p,z1-b],np.c_[nx,z1[e]-b],np.c_[p,z1-b],np.c_[nx,z1[e]-b],np.c_[inn,z1],np.c_[inn[e],z1[e]]]; N=np.r_[en3,en3,en3,en3,unit(en3+Z*.35),unit(en3+Z*.35),up,up]
        U=np.r_[np.c_[run,np.full(k,-z0)],np.c_[run+L,np.full(k,-z0)],np.c_[run,b-z1],np.c_[run+L,b-z1[e]],p,nx,inn,inn[e]]+q; f=lambda j:np.r_[np.stack([j*k+o,(j+1)*k+o,(j+3)*k+o],-1),np.stack([j*k+o,(j+3)*k+o,(j+2)*k+o],-1)]
        s.put(P,N,U,c,m,np.r_[f(0),f(4)]); hi=np.c_[inn,z1]; return s.put(np.r_[hi,[[*ce,z1.mean()+b*.2]]],np.r_[unit(np.c_[unit(p-ce),np.zeros(k)]*.10+Z),[Z]],np.r_[inn,[ce]]+q,c,top or m,np.stack([np.full(k,k),o,e],-1))
    def add(s,o,M=None,c=None):
        P,N,U,C,Mt,I=o.arrays(); f=False
        if M is not None: A=np.asarray(M); P=P@A[:3,:3].T+A[:3,3]; d=np.linalg.det(A[:3,:3]); N=unit(N@np.linalg.inv(A[:3,:3])); f=d<0
        s.P.append(P); s.N.append(N); s.U.append(U); s.C.append(C if c is None else C*np.array([*c,1.])); s.M.append(Mt); s.I.append((I[:,::-1] if f else I)+s.n); s.n+=len(P); return s
    def arrays(s):
        if not s.P: return [np.zeros((0,3)),np.zeros((0,3)),np.zeros((0,2)),np.zeros((0,4)),np.zeros(0,np.uint8),np.zeros((0,3),int)]
        r=[np.concatenate(a) for a in (s.P,s.N,s.U,s.C,s.M,s.I)]; s.P,s.N,s.U,s.C,s.M,s.I=[[a] for a in r]; return r
    @property
    def tris(s): return sum(len(i) for i in s.I)
def rot(deg,at=(0,0,0),k=1.): c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg)); M=np.eye(4); M[:2,:2]=[[c,-s],[s,c]]; M[:3,:3]*=k; M[:3,3]=at; return M
def move(*a): M=np.eye(4); M[:3,3]=a; return M
def h1(*a):
    x=np.zeros(1); 
    for i,v in enumerate(a): x=x+np.asarray(v,float)*(127.1,311.7,74.7,269.5)[i]
    x=np.sin(x)*43758.5453; return x-np.floor(x)
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(x,y,seed=0):
    x=np.asarray(x,float); y=np.asarray(y,float); i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); q=lambda a,b:(lambda v:v-np.floor(v))(np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453); return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-g)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*g
def fbm(x,y,seed=0,o=4):
    s=0.;a=.5;t=0.
    for k in range(o): s=s+a*noise(np.asarray(x)*2**k,np.asarray(y)*2**k,seed+k*13); t+=a; a*=.5
    return s/t
def voronoi(w,h,cell,seed,jit=.42):
    """clipped cells of a strip w x h: list of convex polygons, counter clockwise"""
    g=np.random.default_rng(seed); nx,ny=max(1,round(w/cell)),max(1,round(h/cell)); pts=np.array([[(i+.5+g.uniform(-jit,jit))*w/nx,(j+.5+g.uniform(-jit,jit))*h/ny] for j in range(ny) for i in range(nx)]); out=[]
    from scipy.spatial import cKDTree
    T=cKDTree(pts)
    for k,p in enumerate(pts):
        poly=np.array([[0,0],[w,0],[w,h],[0,h]],float)
        for q in pts[T.query(p,min(14,len(pts)))[1][1:]]:
            m=(p+q)/2; n=q-p; d=(poly-m)@n; r=[]
            for a in range(len(poly)):
                b=(a+1)%len(poly)
                if d[a]<=0: r.append(poly[a])
                if (d[a]<0)!=(d[b]<0) and d[a]!=d[b]: r.append(poly[a]+(poly[b]-poly[a])*d[a]/(d[a]-d[b]))
            poly=np.array(r)
            if len(poly)<3: break
        if len(poly)>=3: out.append(poly)
    return out
def inset(poly,g):
    """shrink a convex polygon by g on every side"""
    p=np.asarray(poly,float); q=p.copy(); k=len(p)
    for a in range(k):
        b=(a+1)%k; e=p[b]-p[a]; L=np.linalg.norm(e)
        if L<1e-6: continue
        n=np.array([-e[1],e[0]])/L; m=p[a]+n*g; d=(q-m)@n; r=[]
        for i in range(len(q)):
            j=(i+1)%len(q)
            if d[i]>=0: r.append(q[i])
            if (d[i]>0)!=(d[j]>0) and d[i]!=d[j]: r.append(q[i]+(q[j]-q[i])*d[i]/(d[i]-d[j]))
        if len(r)<3: return None
        q=np.array(r)
    keep=[i for i in range(len(q)) if np.linalg.norm(q[i]-q[i-1])>.012]; return q[keep] if len(keep)>=3 else None

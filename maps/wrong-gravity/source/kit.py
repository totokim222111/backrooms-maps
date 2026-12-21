"""The Last Dry Spot. Geometry in metres, right handed, Y up. Build from project root."""
import numpy as np, math, random, pathlib, functools
from math import sin,cos,pi,sqrt
from collections import defaultdict
R=9.6
L=18.
H=2*R
X,Y,Z=np.eye(3)
A=np.asarray
def unit(x):return x/max(1e-10,np.linalg.norm(x))
rng=random.Random(701)
U=rng.uniform
# material tags: plaster, deck, painted, tile, inox, glass, emitter, rubber, palm, leaf, float, linen, drain
wall='dcb580';cream='f0debb';rail='ede1c7';teal='398787';dark='393730';steel='bdc9c8';light='ffdc8b'
@functools.lru_cache(None)
def col(c):return (np.array(list(bytes.fromhex(c)))/255)**2.2
groups={}
def start(n):
 global pts,ns,cs,ms,parts,key
 key=n;pts=[];ns=[];cs=[];ms=[];parts=[]
def flush():
 global pts,ns,cs,ms
 if pts:
  parts.append(np.column_stack([np.array(pts).reshape(-1,3),np.array(ns).reshape(-1,3),np.repeat(cs,4,axis=0),np.repeat(ms,4)]).astype('f').reshape(-1,4,10))
  pts=[];ns=[];cs=[];ms=[]
def end():
 flush();groups[key]=np.concatenate(parts)
def copy(g,p=(0,0,0),scale=(1,1,1),M=None):
 flush();a=groups[g].copy()
 if M is not None:a[:,:,:3]=a[:,:,:3]@M.T;a[:,:,3:6]=a[:,:,3:6]@M.T
 a[:,:,:3]=a[:,:,:3]*scale+p;a[:,:,3:6]*=scale
 if np.prod(scale)<0:a=a[:,::-1,:]
 parts.append(a)
def quad(a,b,c,d,t,m=2,N=None):
 pts.append((a,b,c,d))
 if N is None:N=[unit(np.cross(b-a,d-a))]*4
 ns.append(N);cs.append(col(t) if isinstance(t,str) else t);ms.append(m)
def box(p,size,t,m=2,axes=None):
 p=A(p);ax=(np.eye(3) if axes is None else A(axes))*A(size)[:,None]*.5
 for i in range(3):
  u,v,w=ax[[i,(i+1)%3,(i+2)%3]]
  for s in [-1,1]:
   a=p+s*u;b=v*s;quad(a-b-w,a+b-w,a+b+w,a-b+w,t,m,[unit(u)*s]*4)
def tube(points,r,t,m=4,k=10,ref=None,cap=False):
 pp=A(points);last=None
 for i,p in enumerate(pp):
  n=unit(pp[min(len(pp)-1,i+1)]-pp[max(i-1,0)])
  if ref is None:ref=X if abs(n[0])<.9 else Z
  v=unit(np.cross(n,ref));u=np.cross(v,n);ref=u
  nv=[u*cos(j*2*pi/k)+v*sin(j*2*pi/k) for j in range(k)]
  vv=[p+a*(r if np.isscalar(r) else r[i]) for a in nv]
  if last:
   old,no=last
   for j in range(k):quad(old[j-1],old[j],vv[j],vv[j-1],t,m,[no[j-1],no[j],nv[j],nv[j-1]])
  if cap and i in (0,len(pp)-1):
   for j in range(0,k-2,2):
    q=[vv[-1],vv[j],vv[j+1],vv[j+2]]
    if i==0:q.reverse()
    quad(*q,t,m)
  last=vv,nv
def bar(a,b,r,t=rail,m=2,k=8,cap=False):tube([a,b],r,t,m,k,cap=cap)
def bann(x,a,b):
 for h,r in ((.12,.017),(.88,.019),(1,.036)):bar((x,h,a),(x,h,b),r)
 for j,z in enumerate(np.linspace(a,b,round((b-a)/.15)+1)):
  f=j%8==0;box((x,.5,z),(.042 if f else .018,1 if f else .78,.04 if f else .018),rail)

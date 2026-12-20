"""The Deep End. Geometry in metres, right handed, Y up. Build from project root."""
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
start('bay')
# Four metre motel bay, centred about z=0. Façade faces negative X.
box((12.17,1.6,0),(.34,3.2,4),wall,0)
box((11.965,.075,0),(.08,.15,4),'a78667')
box((11.915,1.11,-.95),(.18,2.22,1.19),cream)
box((11.81,1.07,-.95),(.04,2.14,1.04),dark)
box((11.777,1.055,-.95),(.05,2.11,.992),teal)
for h in (.31,.82,1.35,1.84):
 box((11.742,h,-.95),(.024,.38,.77),'38807e')
bar((11.766,1.45,-.95),(11.725,1.45,-.95),.023,'725c47',4,12,True)
box((11.729,1.01,-.57),(.045,.22,.094),'ae8752',4)
tube([(x,1.01,-.57) for x in [11.73,11.67,11.64,11.60,11.58]],[.02,.023,.054,.047,.012],'d5af67',4,12,cap=True)
box((11.39,.011,-.95),(.58,.022,.91),'73513b',7)
box((11.94,1.48,.82),(.16,1.4,1.85),cream)
box((11.845,1.48,.82),(.05,1.29,1.73),'684b39')
for j in range(2):
 box((11.806,1.48,.4+j*.84),(.035,1.23,.79),'786556',5)
box((11.82,.76,.82),(.34,.075,1.95),cream)
box((11.865,.42,.82),(.28,.56,1.24),'b7ab93')
box((11.72,.42,.82),(.045,.449,1.13),dark)
for j in range(9):box((11.687,.24+j*.045,.82),(.054,.017,1.06),'a49b82')
for z in [.45,.83,1.2]:box((11.66,.42,z),(.022,.44,.018),cream)
box((11.912,2.4,-.95),(.2,.2,.83),dark)
box((11.79,2.4,-.95),(.1,.135,.76),light,6)
for z in [-1.27,-.63]:box((11.72,2.4,z),(.041,.15,.022),dark)
bar((11.91,0,1.902),(11.91,3.2,1.902),.044,'cab494')
box((10.78,3.083,0),(2.85,.234,4),cream,0)
box((9.34,3.055,0),(.11,.32,4),'e8ca98',0)
box((10.63,2.922,0),(.86,.1,.25),'948369')
for dz in [-.06,.06]:bar((10.23,2.854,dz),(11.03,2.854,dz),.03,'fff1bd',6,8)
end()
start('fence');bann(9.5,-2,2);end()
start('palm')
tube([(0,0,0),(0,.08,0),(0,.62,0),(0,.7,0),(0,.74,0)],[.3,.31,.433,.45,.45],cream,0,20,cap=True)
bar((0,.74,0),(0,.755,0),.41,'513527',7,20,True)
for i in range(17):
 p=i*2.4;v=A([cos(p),0,sin(p)]);u=np.cross(Y,v)
 h=.69+U(.1,.5);l=U(.9,1.48);rise=U(1.15,2.35);bend=U(.8,1.55)
 def f(t):return Y*(h+rise*(2*t-t*t)-bend*t*t)+v*(.06+l*t)
 tube([Y*.7]+[f(t) for t in np.linspace(0,1,9)],.011,'7f8328',8,4)
 for j in range(2,24):
  t=j/24;p0=f(t);w=.32*sin(pi*t)**.55;d=U(.012,.025);color=rng.choice(['4b661f','72842a','98a83e','566d22','536b2b'])
  for s in [-1,1]:
   b=p0+w*(s*u*.92+.42*v)-Y*U(.02,.19)
   quad(p0-v*d,p0+v*d,b+v*d*.4,b-v*.25*d,color,9)
end()
start('chair')
for x in [-.31,.31]:
 tube([(x,0,.81),(x,.33,.9),(x,.38,.81),(x,.38,-.35),(x,.9,-.83)],.027,cream,2,8)
 bar((x,0,-.47),(x,.375,-.35),.028)
 tube([(x,.38,.23),(x,.6,.15),(x,.6,-.52)],.019,rail,2,8)
for j in range(13):box((0,.38,.85-j*.094),(.61,.037,.078),rail,11)
for j in range(8):box((0,.39+.07*j,-.35-.065*j),(.61,.038,.079),rail,11,[X,(Y+Z)/sqrt(2),(Z-Y)/sqrt(2)])
for z in [-.42,.83]:bar((-.32,.075,z),(.32,.075,z),.021)
end()
start('ladder')
for z in [-.34,.34]:
 ps=[(5.91,0,z)]+[(5.54+.37*cos(a),.54+.37*sin(a),z) for a in np.linspace(0,pi,20)]+[(5.17,-1.46,z),(5.41,-1.46,z)]
 tube(ps,.034,steel,4,16,ref=Z)
 bar((5.91,.005,z),(5.91,.085,z),.09,steel,4,16,True)
for j in range(5):box((5.17,-.17-j*.27,0),(.116,.038,.68),steel,4)
end()

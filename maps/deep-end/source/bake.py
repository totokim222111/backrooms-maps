import os,sys,time,json,numpy as np
from scipy.spatial import cKDTree
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from pathlib import Path
t0=time.time()
rs=np.random.default_rng(602)
G=np.load('edit/raw.npz')
q=np.concatenate([G[k] for k in G if k not in ('water','blocks')])
tri=q[:,[0,1,2,0,2,3],:3].reshape(-1,3,3).copy()
sc=EmbreeScene();model=TriangleMesh(sc,tri)
def unit(v):return v/np.maximum(.000001,np.linalg.norm(v,axis=-1,keepdims=True))
li=np.array(json.load(open('edit/layout.json'))['lamps'])
def pos(x,s,h):
 r=14;d=32;b=64+np.pi*r
 a=np.clip((s-d)/r,0,np.pi)+np.clip((s-b-d)/r,0,np.pi)
 z=np.where(s<d,-s,np.where(s<d+np.pi*r,-d-r*np.sin(a),np.where(s<d+b,s-b,d-r*np.sin(a))))
 return np.column_stack([x,r+(h-r)*np.cos(a),z+h*np.sin(a)])
lights=pos(*li[:,:3].T);rgb=np.where(li[:,3,None]==1,[1.24,1.21,.91],[1.66,1.02,.44])
tree=cKDTree(lights)
def bake(a):
 p=a[:,:3].copy();n=unit(a[:,3:6].copy());p+=n*.024
 def ray(v):return sc.run(p,v.astype('f'),query='DISTANCE')
 sky=np.zeros(len(p));ao=sky.copy()
 for j in range(40):
  v=unit(n+unit(rs.standard_normal(p.shape,dtype='f')))
  d=ray(v);ao+=1.-np.exp(-d*1.93);sky+=np.minimum(1.,d/19.)**1.6
 ao=ao[:,None]/40;sky=sky[:,None]/40
 light=(.017+np.array([.088,.087,.065])*ao**1.7+np.array([.69,.78,.82])*sky)*(.54+.46*ao)
 for i in tree.query(p,k=5)[1].T:
  v=lights[i]-p;l=np.linalg.norm(v,axis=1);v=unit(v)
  valid=(l<10)&(ray(v)>l-.07)
  dot=(n*v).sum(1).clip(0,1)
  light+=rgb[i]*((dot*.82+.14)*valid/(.61+.72*l**2))[:,None]
  light+=rgb[i]*(.143/(1+.5*l*l))[:,None]*ao
 # amber incandescent pools under arcade
 h=np.minimum(a[:,1],28.-a[:,1]);q=np.abs(a[:,0]);ex=(q>12.5)&(a[:,0]>0)|(a[:,0]<-12.5)&(a[:,1]>20)
 l=(15.72-q)**2+(np.mod(h,3.2)-2.38)**2+(np.mod(a[:,12]+.95,4)-2)**2
 light+=np.array([1.,.66,.26])*(ex*.61/(.27+l*1.36))[:,None]
 return np.c_[light,ao].astype('f')
out={}
for k in G.files:
 a=G[k];v=a.reshape(-1,13)
 if k in ('blocks','water'):b=np.full((len(v),4),.45,'f')
 else:
  _,idx,inv=np.unique((v[:,:6]*900).round().astype('i'),return_index=True,return_inverse=True,axis=0)
  b=np.vstack([bake(v[ids]) for ids in np.array_split(idx,max(1,len(idx)//49000))])[inv.ravel()]
 out[k]=np.column_stack([v,b]).reshape(-1,4,17)
 print(k,len(v),round(time.time()-t0,1),flush=True)
np.savez('edit/lit.npz',**out)

from pathlib import Path
import numpy as np,time
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
G=np.load('edit/stage.npz'); rng=np.random.default_rng(455)
out={};t=time.time()
def unit(x):return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1)[:,None])
for zone in 'ABC_':
 keys=[k for k in G if (k[0] if k[1]=='_' else '_')==zone]
 keys1=[k for k in keys if not k.endswith(('wet','high','flood'))]
 q=np.concatenate([G[k] for k in keys1])
 q=q[~np.isin(q[:,0,9],[5,6,13])]
 sc=EmbreeScene();model=TriangleMesh(sc,q[:,[0,1,2,0,2,3],:3].reshape(-1,3,3).copy())
 def bake(a):
  n=unit(a[:,3:6]);p=a[:,:3]+n*.008
  ao=np.zeros(len(p));sky=ao.copy()
  for i in range(32 if zone=='A' else 22):
   v=unit(n+unit(rng.standard_normal(p.shape,dtype='f')))
   d=sc.run(p,v,query='DISTANCE')
   ao+=1.-np.exp(-d*2.6);sky+=np.clip(d/11,0,1)**1.2
  return np.c_[ao,sky]/(i+1)
 for k in keys:
  v=G[k].reshape(-1,10)
  _,idx,inv=np.unique(np.ascontiguousarray(v[:,:6]).view('V24'),return_index=True,return_inverse=True)
  if k.endswith(('wet','high','flood')) or k in ['red','ivory','towel','cloth-1','cloth1']:b=np.tile([.96,.44],(len(v),1))
  else:b=np.concatenate([bake(v[i]) for i in np.array_split(idx,1+len(idx)//30000)])[inv.ravel()]
  out[k]=np.c_[v,b].reshape(-1,4,12).astype('f')
  print(k,round(time.time()-t,2),flush=True)
np.savez('edit/lit.npz',**out)

"""Pack the baked geometry as indexed glTF 2.0. Run from the build directory."""
import numpy as np,json,sys,struct,shutil
from pathlib import Path
from world import groups,box,start,end,warp,half,loop,place
dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
src=Path('edit')
materials=['Plaster','Paving','Enamel','Glazed tile','Chrome','Curtains','Fluorescent','Rubber','Stems','Leaves','Vinyl','Canvas','Grating','Water','Acoustic panels','Carpet','Wallpaper','Wood']
def glb(filename,allmeshes,proxy=False):
 d=dict(asset=dict(version='2.0',generator='The Deep End'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],buffers=[])
 buf=bytearray()
 def acc(a,dim,component=5126,xyz=False):
  while len(buf)%4:buf.append(0)
  d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=34963 if dim==1 else 34962))
  buf.extend(a.tobytes())
  k=dict(bufferView=len(d['bufferViews'])-1,componentType=component,count=len(a),type='SCALAR' if dim==1 else 'VEC'+str(dim))
  if xyz:k.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  d['accessors'].append(k);return len(d['accessors'])-1
 for i,mat in enumerate(materials):
  mm=dict(name=mat,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=.64 if i==4 else 0,roughnessFactor=.19 if i in (3,4,5,13) else .77))
  if i==6:mm['emissiveFactor']=[1,.86,.53]
  d['materials'].append(mm)
 for name,q in allmeshes.items():
  ps=[];v=q.reshape(-1,q.shape[-1]);ids=v[::4,9].astype(int)
  for i in np.unique(ids):
   p=q[ids==i].reshape(-1,q.shape[-1])
   if not len(p):continue
   n=p[:,3:6];n=n/np.maximum(.00001,np.linalg.norm(n,axis=1)[:,None])
   rgb=p[:,6:9]
   if p.shape[1]>=17 and i not in (6,13):rgb=rgb*np.clip(.14+p[:,13:16]*1.64,.18,1.44)
   pos=p[:,:3];loc=p[:,10:13] if p.shape[1]>=13 else pos
   axis=np.argmax(abs(n),axis=1)
   uv=np.column_stack([np.where(axis==0,loc[:,2],loc[:,0]),np.where(axis==1,loc[:,2],loc[:,1])])
   vv=np.column_stack([pos,n,rgb.clip(0,1),uv]).astype('<f4')
   _,idx,inv=np.unique(vv.view('V44').ravel(),return_index=True,return_inverse=True)
   ii=inv.reshape(-1,4)[:,[0,1,2,0,2,3]].reshape(-1,3)
   pts=pos[idx][ii]
   ii=ii[np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=-1)>1e-9]
   z=vv[idx];attrs=dict(POSITION=acc(z[:,:3],3,xyz=True),NORMAL=acc(z[:,3:6],3))
   if not proxy:attrs.update(COLOR_0=acc(z[:,6:9],3),TEXCOORD_0=acc(z[:,9:11],2))
   ps.append(dict(attributes=attrs,indices=acc(ii.ravel().astype('<u4'),1,5125),material=int(i)))
  if not ps:continue
  d['scenes'][0]['nodes'].append(len(d['nodes']))
  d['nodes'].append(dict(name=name,mesh=len(d['meshes'])))
  d['meshes'].append(dict(name=name,primitives=ps))
 d['buffers']=[dict(byteLength=len(buf))]
 hdr=json.dumps(d,separators=(',',':')).encode()
 hdr+=b' '*(-len(hdr)%4)
 filename.write_bytes(struct.pack('<4s4I',b'glTF',2,len(hdr)+len(buf)+28,len(hdr),0x4e4f534a)+hdr+struct.pack('<II',len(buf),0x004e4942)+buf)
 print(filename,filename.stat().st_size,flush=True)
lit=np.load(src/'lit.npz')
glb(dest/'deep_end.glb',dict(lit))
layout=json.loads((src/'layout.json').read_text());blocks=[q for q in layout['boxes'] if q[2]-q[5]/2<1.78]
for x,s in [(-15.49,-27.9),(-12.95,-17.03)]:blocks.append([x,s,.44,.62,1.82,.88] if x<-15 else [x,s,.44,1.9,.62,.88])
for x in [-11.3,-10.55]:
 for s in [6.8,11.7,15.65,20.5,24.1]:blocks.append([x,s,.42,.58,.62,.84])
for i in range(16):
 s=-30+i*4
 if i%3==0:blocks.extend([[12.2,s,.5,.82,.82,1],[-8.93,half+s,.38,1.95,.74,.76]])
 if i%3==1:blocks.append([11.64,s,.38,1.92,.74,.76])
 if i in (2,6,9,12):blocks.append([-10.2,half+s,.5,.86,.86,1])
for offset in [0,half]:
 for x in [-1.49,10.29]:
  for z in [-8.6,8.6]:blocks.append([x,offset+z,.46,.16,.82,.92])
blocks.extend([[15.88,0,1.3,.78,64,2.6],[15.88,half,1.3,.78,64,2.6],[-15.88,half,1.3,.78,64,2.6],[-8.35,-12.39,1.12,.48,1.29,2.24],[-9.3,-14.63,1.2,.3,.8,.83]])
# Wall ends, rails and proxy floor follow the actual turn.
start('Collision')
for x,s,h,w,l,t in blocks:box((x,h,-s),(w,t,l),'888888')
for off in [0,half]:
 for x,s,w,l in [(-8.5,0,15,28),(12.9,0,6.2,28),(0,23,32,18),(0,-23,32,18)]:
  box((x,-.13,-off-s),(w,.26,l),'888888')
 box((4.4,-1.97,-off),(10.8,.24,28),'888888')
 for sign in (-1,1):
  box((4.4+sign*5.48,-.925,-off),(.16,1.85,28),'888888')
  for x in [.89,7.91]:box((x,-.925,-off-sign*14.08),(3.79,1.85,.16),'888888')
  for i in range(10):box((4.4,-.925-.0925*i,-off-sign*(13.84-.32*i)),(3.25,1.85-.185*i,.32),'888888')
 for i in range(64):box(((-7.5 if off==0 else -13.42),-.135,-off-32-(i+.5)*np.pi*14/64),(7 if off==0 else 5.2,.27,np.pi*14/64),'888888')
end()
glb(dest/'deep_end_collision.glb',dict(Collision=warp(groups['Collision'].copy())),True)
for folder in ['props','source','film','gravity','preview']:(dest/folder).mkdir(exist_ok=True)
for key in ['seat','locker','ladder','evidence','chair','palm','bay']:
 glb(dest/'props'/(key+'.glb'),{key:groups[key]})
for name in ['kit.py','world.py','path.py','bake.py','package_map.py']:
 shutil.copyfile(Path(__file__).parent/name,dest/'source'/name)
shutil.copyfile(src/'path.bin',dest/'film/path.bin')
scene=dict(title='The Deep End',walker='deep-end',units='metres',up='Y',files={'model':'deep_end.glb','collision':'deep_end_collision.glb'},gravity=dict(module='gravity/gravity.js',radius=14,straight=64,loop=loop),start=dict(x=-14.42,s=-31,yaw=-15),film=dict(path='film/path.bin',fps=24,frames=5616),pools=dict(x=[-1,9.8],halfLength=14,depth=1.85,stations=[0,half]),lamps=layout['lamps'],obstacles=blocks)
(dest/'scene.json').write_text(json.dumps(scene,indent=1))

"""Run world.py and bake.py, then pack.py <output>. All render sources use metres."""
from kit import start,end,groups,box,quad
from blocking import *
import sys,struct,json,shutil,io
from pathlib import Path
from PIL import Image
dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
for name in ['source','film','props','gravity','preview']:(dest/name).mkdir(exist_ok=True)
M=['Plaster','Mosaic','Enamel','Band','Brass','Reeded','Lamp','Gasket','Teak','Terry','Vermilion','Fold','Hemp','Water','Inox','Glove','Lanes','Flume']
# Shared source textures are kept in the same repository. GLBs carry their own textures.
tex={0:('sixth-floor/render',.51),1:('hotel-corridors/green_tiles',.77),2:('sixth-floor/render',.87),4:('atrium/brass',.82),8:('atrium/walnut',.6),9:('sixth-floor/cloth',1.25),17:('hotel-corridors/green_tiles',.74)}
src=Path('edit')
project=Path(__file__).resolve().parent
maps=Path(sys.argv[2]) if len(sys.argv)>2 else Path('../backrooms-maps/maps')
G=np.load(src/'lit.npz')
def texmap(key,role):
 folder,stem=tex[key][0].split('/')
 f=maps/folder/'textures'/(stem+'_'+role+'.jpg')
 return f
def glb(filename,allmeshes,proxy=False):
 d=dict(asset=dict(version='2.0',generator='The Last Dry Spot'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],buffers=[])
 buf=bytearray()
 def acc(a,dim,component=5126,xyz=False):
  while len(buf)%4:buf.append(0)
  d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=34963 if dim==1 else 34962))
  buf.extend(a.tobytes())
  k=dict(bufferView=len(d['bufferViews'])-1,componentType=component,count=len(a),type='SCALAR' if dim==1 else 'VEC'+str(dim))
  if xyz:k.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  d['accessors'].append(k);return len(d['accessors'])-1
 cache={}
 def texture(f):
  if f in cache:return cache[f]
  content=f.read_bytes()
  while len(buf)%4:buf.append(0)
  d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(content)));buf.extend(content)
  j=len(cache);d.setdefault('images',[]).append(dict(bufferView=len(d['bufferViews'])-1,mimeType='image/jpeg',name=f.stem))
  d.setdefault('textures',[]).append(dict(source=j));cache[f]=dict(index=j);return cache[f]
 mats={}
 def mat(j):
  if j in mats:return mats[j]
  pbr=dict(metallicFactor=.87 if j in (4,14) else 0,roughnessFactor=.18 if j in (1,2,4,13,14,16,17) else .47 if j in (8,10,11) else .74)
  m=dict(name=M[j],doubleSided=True,pbrMetallicRoughness=pbr)
  if j==6:m['emissiveFactor']=[1.,.72,.32]
  if j==5:m['emissiveFactor']=[.82,.63,.382]
  if j==13:pbr['baseColorFactor']=[.53,.91,1.,.52];m['alphaMode']='BLEND'
  if j in tex and not proxy:
   pbr['baseColorTexture']=texture(texmap(j,'color'))
   if texmap(j,'normal').exists():m['normalTexture']={**texture(texmap(j,'normal')),'scale':.75}
  mats[j]=len(mats);d['materials'].append(m);return mats[j]
 for name,(q,transform) in allmeshes.items():
  ps=[];v=q.reshape(-1,q.shape[-1]);ids=v[::4,9].astype(int)
  for i in np.unique(ids):
   p=q[ids==i].reshape(-1,q.shape[-1]);i=int(i)
   if not len(p):continue
   n=p[:,3:6];n=n/np.maximum(.00001,np.linalg.norm(n,axis=1)[:,None])
   rgb=p[:,6:9].copy()
   if p.shape[1]>=12 and i not in (5,6,13):
    rgb*=np.clip(.157+.871*p[:,10:11]**1.32,.17,1.)
    if i in tex:rgb*=np.array({0:[1.31]*3,1:[2.2,1.66,2.2],2:[1.49]*3,4:[1.72,1.87,2.43],8:[2.8,4.4,7.2],9:[1.17]*3,17:[2.2,1.66,2.2]}[i])
   pos=p[:,:3].copy();loc=pos
   axis=np.argmax(abs(n),axis=1)
   uv=np.column_stack([np.where(axis==0,loc[:,2],loc[:,0]),np.where(axis==1,loc[:,2],loc[:,1])])
   if i in tex:uv*=tex[i][1]
   if i==17:uv=np.column_stack([pos[:,0],np.arctan2(pos[:,1]-1.18,pos[:,2])])*.74
   if proxy:uv*=0
   vv=np.column_stack([pos,n,rgb.clip(0,1),uv]).astype('<f4')
   _,idx,inv=np.unique(vv.view('V44').ravel(),return_index=True,return_inverse=True)
   ii=inv.reshape(-1,4)[:,[0,1,2,0,2,3]].reshape(-1,3)
   pts=pos[idx][ii]
   ii=ii[np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=-1)>2e-8]
   if not len(ii):continue
   z=vv[idx]
   good=np.linalg.norm(z[:,3:6],axis=1)>.9
   z[~good,3:6]=[0,1,0]
   attrs=dict(POSITION=acc(z[:,:3],3,xyz=True),NORMAL=acc(z[:,3:6],3))
   if not proxy:attrs.update(COLOR_0=acc(z[:,6:9],3),TEXCOORD_0=acc(z[:,9:11],2))
   ps.append(dict(attributes=attrs,indices=acc(ii.ravel().astype('<u4'),1,5125),material=mat(i)))
  if not ps:continue
  d['scenes'][0]['nodes'].append(len(d['nodes']))
  node=dict(name=name,mesh=len(d['meshes']))
  if transform is not None:
   node.update(translation=transform[:3,3].tolist(),rotation=Rotation.from_matrix(transform[:3,:3]).as_quat().tolist())
  d['nodes'].append(node);d['meshes'].append(dict(name=name,primitives=ps))
 while len(buf)%4:buf.append(0)
 d['buffers']=[dict(byteLength=len(buf))]
 hdr=json.dumps(d,separators=(',',':')).encode()
 hdr+=b' '*(-len(hdr)%4)
 filename.write_bytes(struct.pack('<4s4I',b'glTF',2,len(hdr)+len(buf)+28,len(hdr),0x4e4f534a)+hdr+struct.pack('<II',len(buf),0x004e4942)+buf)
 print(filename.name,len(buf),flush=True)
static={k:(G[k],{'A':I,'B':B,'C':C}[k[0]]) for k in G if k[1]=='_' and k!='A_high'}
static.update(hatch=(G['hatch'],door(58.2)),towel=(G['towel'],towel(0)),wheel=(G['wheel'],C@tr(V)),needle=(G['needle'],C@tr(V+Y*.573+X*.176-.148*Z)),red=(G['red'],tr(red(0)[:3,3])),returnRun=(G['returnRun'],C))
for s in [-1,1]:
 k='cloth'+str(s);static[k]=(G[k],B@tr([s*.916,2.05,-.03],rot(Z,s*.111)))
glb(dest/'wrong_gravity.glb',static)
for k in ['hatch','wheel','red','ivory','towel','needle','A_high','returnRun','A_bath','C_valve','C_bridge','C_vert','A_flume']:
 glb(dest/'props'/(k+'.glb'),{k:(G[k],I)})
# convex proxies and a triangulated collision strip around the flume
collision={}
def block(p,sz,m=None):box(p,sz,'aabbbb',7,m)
def save(n,m):end();collision[n]=(groups[n],m)
start('Collision_Bath')
block((-.115,-.085,0),(3.31,.17,10))
block((-1.823,1.395,0),(.22,2.9,10))
block((-.184,2.93,0),(3.47,.14,10))
for s in (-1,1):
 block((1.75,1.2,2.724*s),(.556,2.4,4.52))
 block((-.04,1.35,5.069*s),(3.48,2.71,.138))
block((0,.24,-4.574),(2.91,.48,.522));block((1.19,.24,3.225),(.55,.48,2.29))
block((1.78,.066,0),(.654,.132,.937))
for z in [.49,-.49]:block((1.83,1.2,z),(.55,2.15,.067))
save('Collision_Bath',I)
collision['Collision_GravityBend']=(G['A_flume'][:48*48],I)
for n,base,L,d,w in [('Indoor',B,9,0,.73),('Suspension',C,34,2,.86)]:
 k='Collision_'+n;start(k)
 def h(s):return -4.2*s-4.56*s*(1-s) if d else -1.16*s*(1-s)
 for j in range(int(L)):
  y=h(j/L);delta=h((j+1)/L)-y
  u=unit(np.array([0,delta,-1]));v=np.cross(u,X)
  P=A([0,y+delta/2,-j-.5-d])
  block(P-.064*Y,(2*w+.11,.131,np.hypot(1,delta)+.009),[X,-v,-u])
  for s in [-1,1]:block(P+s*w*X+.469*Y,(.078,.97,1.025))
 save(k,base)
start('Collision_Rim')
block((5.08,-.116,-9),(12.18,.232,2.55))
for s in [-1,1]:block((6.03,1.38,-9+1.32*s),(9.68,2.76,.223))
save('Collision_Rim',B)
start('Collision_Tank')
block((0,-.125,-1),(2.79,.25,2.138));block((.51,-4.32,-37.05),(3.328,.24,2.31))
block((-.2,-3.711,-37.109),(2.051,1.122,.47));block((1.402,-2.76,-37.21),(.963,3.12,.65))
block((-1.36,-4.302,-36.203),(1.92,.202,.536))
for i in range(6):block((-1.74,-4.283-.167*i,-36.54-.29*i),(1.18,.17,.31))
block((0,-5.36,-54),(18.6,.32,37.2))
for s in [-1,1]:
 block((s*9.25,-4.32,-54),(.36,1.84,37.2));block((0,-4.73,-54+s*18.6),(18.6,.94,.32))
 block((-4.94,-3.68,-41.126+1.46*s),(3.39,3.16,.189))
block((-5.32,-2.193,-41.11),(2.86,.169,3.06))
for z in [-40.17,-41.95]:block((-5.63,-3.89,z),(.249,2.64,.74))
block((-6.57,-3.72,-41.16),(.244,3.,3))
save('Collision_Tank',C)
glb(dest/'wrong_gravity_collision.glb',collision,True)
q=[]
motion=[]
moving=['hatch','towel','wheel','needle','red','C_flood','cloth-1','cloth1']
for i in range(5688):
 t=i/24
 gap=.401*sm(t,75.19,77.814)
 ship=(I if t<75 or t>=216.8 else C)@red(t)
 if 73.87<=t<=128 or 216.8<=t<226:ship[:3,:3]=0
 matrices=[door(t),towel(t),C@tr(V,rot(Z,-valve(t)*1.174)),
  C@tr(V+Y*.573+X*.176-.148*Z,rot(Z,-.986+valve(t)*1.04+.041*sin(t*34))),
  ship,C@tr([0,flood(t)+5.19,0])]
 matrices.extend([B@tr([s*(.458+gap),2.05,-.03],rot(Z,s*gap*.37)) for s in (-1,1)])
 motion.append([m[:3,:] for m in matrices])
 p,f,u,lens,_,_,m=camera(i/24)
 q.append(np.r_[(m@np.r_[p,1])[:3],m[:3,:3]@f,m[:3,:3]@u,lens])
np.array(q,'<f4').tofile(dest/'film/path.bin')
np.array(motion,'<f4').tofile(dest/'film/props.bin')
scene=dict(title='The Last Dry Spot',id='B017',walker='wrong-gravity',units='metres',up='Y',files=dict(model='wrong_gravity.glb',collision='wrong_gravity_collision.glb'),zones=dict(bath=I.tolist(),catwalk=B.tolist(),canyon=C.tolist()),gravity=dict(module='gravity/gravity.js',bend=[2.1,8.0],firstDown=[0,-1,0],secondDown=[0,0,1]),film=dict(path='film/path.bin',frames=5688,fps=24,props='film/props.bin',nodes=moving),start=[-.51,1.542,4.17],valve=(C@np.r_[V,1]).tolist()[:3],exit=(C@np.r_[-5.43,-3.91,-41.1,1]).tolist()[:3])
(dest/'scene.json').write_text(json.dumps(scene,indent=2)+'\n')
for f in ['kit.py','world.py','bake.py','blocking.py','pack.py']:
 if (project/f).resolve()!=(dest/'source'/f).resolve():shutil.copyfile(project/f,dest/'source'/f)

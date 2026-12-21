"""Build the portable map from the same dimensional set as the film."""
from stage import *
import json,sys,struct,shutil
from scipy.spatial.transform import Rotation
dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
for n in ['source','preview','film','props']:(dest/n).mkdir(exist_ok=True)
maps=Path(sys.argv[2]) if len(sys.argv)>2 else Path('../backrooms-maps/maps')
G=dict(np.load('edit/set.npz'))
M=['Rain asphalt','Curb','Painted boards','Shingles','Iron','Window','Porch light','Street lamp','Grass','Survey line','Track','Rubber','Water','Fold','Case','Steel tape','Cobalt paper','Wallpaper','Glass','Pencil']
tex={0:('sixth-floor/asphalt',.41),1:('sixth-floor/concrete',.42),2:('hotel-corridors/trim_wood',.72),3:('sixth-floor/rooftile',.34),4:('mottom-station/rusty_iron',.5),8:('sixth-floor/grass',.28),10:('sixth-floor/asphalt',.35),17:('hotel-corridors/flower_wallpaper',.45)}
def texmap(key,role):
 folder,stem=tex[key][0].split('/')
 f=maps/folder/'textures'/(stem+'_'+role+'.jpg')
 return f
def glb(filename,allmeshes,proxy=False):
 d=dict(asset=dict(version='2.0',generator='18 cm'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],buffers=[])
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
  if j in [6,7]:m['emissiveFactor']=[1.,.72,.32]
  if j==5:m['emissiveFactor']=[.79,.34,.085]
  if j==16:m['emissiveFactor']=[.012,.052,.48]
  if j==18:m['emissiveFactor']=[.087,.14,.223]
  if j in tex and not proxy:
   pbr['baseColorTexture']=texture(texmap(j,'color'))
   if texmap(j,'normal').exists():m['normalTexture']={**texture(texmap(j,'normal')),'scale':.75}
  mats[j]=len(mats);d['materials'].append(m);return mats[j]
 library={}
 for name,(q,transform) in allmeshes.items():
  if id(q) in library:
   d['scenes'][0]['nodes'].append(len(d['nodes']));d['nodes'].append(dict(name=name,mesh=library[id(q)],matrix=transform.T.ravel().tolist()));continue
  ps=[];v=q.reshape(-1,q.shape[-1]);ids=v[::4,9].astype(int)
  for i in np.unique(ids):
   p=q[ids==i].reshape(-1,q.shape[-1]);i=int(i)
   if not len(p):continue
   n=p[:,3:6];n=n/np.maximum(.00001,np.linalg.norm(n,axis=1)[:,None])
   rgb=p[:,6:9].copy()
   if i==10:rgb*=2.8
   pos=p[:,:3].copy();loc=pos
   axis=np.argmax(abs(n),axis=1)
   uv=np.column_stack([np.where(axis==0,loc[:,2],loc[:,0]),np.where(axis==1,loc[:,2],loc[:,1])])
   if i in tex:uv*=tex[i][1]
   if i in tex:rgb*=np.array([1.66,1.72,1.82])
   if i not in (5,6,7,18):rgb*=np.clip(.78+.19*n[:,1:2],.35,1.)
   if i==11:rgb[abs(loc[:,1])<.117]=[.82,.712,.46]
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
  library[id(q)]=len(d['meshes'])
  node=dict(name=name,mesh=len(d['meshes']))
  if transform is not None:node['matrix']=transform.T.ravel().tolist()
  d['nodes'].append(node);d['meshes'].append(dict(name=name,primitives=ps))
 while len(buf)%4:buf.append(0)
 d['buffers']=[dict(byteLength=len(buf))]
 hdr=json.dumps(d,separators=(',',':')).encode()
 hdr+=b' '*(-len(hdr)%4)
 filename.write_bytes(struct.pack('<4s4I',b'glTF',2,len(hdr)+len(buf)+28,len(hdr),0x4e4f534a)+hdr+struct.pack('<II',len(buf),0x004e4942)+buf)
 print(filename.name,len(buf),flush=True)

# metre-scale front room and stair landing
start('studio')
for s in [-1,1]:
 box((s*3.19,1.68,27.45),(.34,3.63,6.14),'b09c85',17)
 box((s*2.015,1.65,24.27),(2.04,3.37,.23),'977961',17)
 box((s*1.73,1.42,24.44),(.95,1.64,.064),'9da98c',18)
 for x in [1.24,1.72,2.22]:box((s*x,1.44,24.51),(.059,1.81,.11),'bdad8e')
 for y in [.59,1.46,2.29]:box((s*1.74,y,24.52),(1.22,.074,.14),'bdad8e')
 for y in [1.31,1.39,1.46,1.53]:box((s*1.138,y,24.41),(.152,.012,.03),'281d1b')
 box((s*1.119,1.62,24.42),(.187,.046,.04),'145ada',16)
 box((s*3.58,2.7,25.5),(.69,3.7,5.09),'836655')
 box((s*3.31,1.73,24.1),(.91,3.3,.63),'695544')
 box((s*1.42,1.4,24.625),(.018,1.61,.02),'554641',4)
box((0,1.67,30),(6.5,3.4,.13),'9e8767',17)
box((0,3.36,27),(6.5,.14,6.5),'8e7458')
box((0,2.94,24.27),(2.21,.91,.26),'997752',17)
box((0,-.051,29.1),(8,.1,2.2),'835a35')
for y in [0.,2.4]:box((0,y,24.28),(2.12,.04,.13),'aa8257')
for j in range(6):
 box((0,.012,22-j*4),(.15,.019,4),'e4b73c',9)
 for x in [-1,1]:
  box((x*3.76,2.65,21-j*4),(.22,.27,.21),'ffe085',6)
box((0,.013,26.1),(.15,.019,4.2),'e6ac2b',9)
box((0,.01,-64.5),(.16,.016,1.04),'e5ad28',9)
box((-.57,1.32,-116.81),(.181,.037,.043),'1746d8',16)
for j in range(4):box((-.609,1.32-j*.066,-116.813),(.223,.011,.044),'281810',19)
box((-.57,1.5,-116.81),(.181,.037,.043),'245bf4',16)
end()
start('paperdoor')
box((0,1.24,0),(2.03,2.41,.084),'ab8a63',17)
box((0,1.4,.067),(.1,2,.02),'1849ad',16)
end()
G.update(groups)
items={}
for n,(k,Mx,i) in enumerate(town(213)):
 items[k+'_'+str(i+1)+'_'+str(n)]=(G[k],Mx)
items['LivingRoom']=(G['studio'],I)
items['PaperDoor']=(G['paperdoor'],tr(0,0,24.18))
items['Ball']=(G['rubber'],tr(.45,.21,-78)@R(.53,2)@sc(.21))
items['Marker']=(G['case'],tr(.82,.093,25)@sc(.077))
glb(dest/'blue_tape.glb',items)
for k in ['rubber','bungalow','post','case','hook','blade','ridges']:
 glb(dest/'props'/(k+'.glb'),{k:(G[k],sc(.01 if k in ('case','hook','blade') else .21 if k=='rubber' else 1.))})
start('static')
box((0,-.123,-43.7),(7.78,.23,147.4),'aaaabb')
for s in [-1,1]:
 box((s*4.08,1.62,-18.67),(.38,3.32,96.93),'aaaabb')
 box((s*2.99,1.54,27.1),(.21,3.,6.21),'aaaabb')
 box((s*2.51,1.55,24.25),(3.02,3.,.25),'aaaabb')
 box((s*2.79,1.25,-64),(2.63,2.46,.18),'aaaabb')
 box((s*13.64,1.57,-64),(20.81,3.15,.21),'aaaabb')
 box((s*23.87,1.57,-89),(.25,3.15,51),'aaaabb')
 box((s*13.63,1.57,-114.96),(20.67,3.15,.23),'aaaabb')
 for z in [-66,-79,-93,-105,-114]:box((s*5,2.34,z),(.23,4.68,.23),'aaaabb')
 for z in [-82,-86]:box((s*(9 if z==-82 else 11),1.48,z),(5.56,3.17,2.72),'aaaabb',2,rot(-s*.64).T)
box((0,-.131,-89.48),(48,.25,51.29),'aaaabb')
box((0,1.51,29.9),(6.55,3.1,.2),'aaaabb')
box((0,1.51,-117.05),(7,3.1,.22),'aaaabb')
for j in range(3):box((0,.083+.154*j,-114.47-.3*j),(1.91,.166,.31),'aaaabb')
box((0,.245,-116.1),(6.91,.49,1.78),'aaaabb')
end()
glb(dest/'blue_tape_collision.glb',{'Collision':(groups['static'],I)},True)
glb(dest/'props/gate_collision.glb',{'PaperDoor':(G['paperdoor'],tr(0,0,24.18))},True)
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n','utf8')
write(dest/'scene.json',dict(title='18 cm',id='B003',sheet=103,walker='blue-tape',units='metres',up='Y',files={'model':'blue_tape.glb','collision':'blue_tape_collision.glb','gateCollision':'props/gate_collision.glb'},spawn=[0,0,28],route=[[0,0,28],[0,0,0],[0,0,-64],[0,.49,-117]],triggers={'left':[-1.119,1.62,24.42],'right':[1.119,1.62,24.42],'jamb':[-.593,1.50,-116.85]},timeLimit=116,retry=[0,0,0],film='film/route.json'))
poses=[]
for t in np.arange(53.,169.,.25):
 p,d,f,v,ap,roll=camera(t);poses.append([t,*p,*d,v,roll])
write(dest/'film/route.json',np.round(poses,5).tolist())
write(dest/'film/hinges.json',dict(frameRate=24,lengthMetres=4.,sides=[-4,4],folds=[{'index':i,'pivotZ':-i*4,'radians':(1.34 if i%2 else -1.34),'begin':224.5+(7-i//2)*.188,'end':228.32+(7-i//2)*.179} for i in range(1,16)]))

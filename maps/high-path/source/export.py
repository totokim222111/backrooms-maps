"""python export.py [all | map terrain plants collide props scene files] : the valley as plain glTF for games -> ../backrooms-maps/maps/high-path
glTF axes: y up, x east, -z north. The model uses z up: (x, y, z) -> (x, z, -y)."""
import json,sys,io,struct,pathlib,shutil,numpy as np
from PIL import Image
from kit import *
import plan,works,trees,pack
R=pathlib.Path(__file__).resolve().parent; OUT=R.parent/'backrooms-maps/maps/high-path'; C=R/'data/cache'; TEX=R/'web/tex'
for d in ('','textures','terrain','props','film','source','preview'): (OUT/d).mkdir(parents=True,exist_ok=True)
Y=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)
def jpg(im,q=86): b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=q,subsampling=0,optimize=True); return b.getvalue()
def png(im): b=io.BytesIO(); im.save(b,'PNG',optimize=True); return b.getvalue()
class Glb:
    def __init__(s,name): s.j=dict(asset=dict(version='2.0',generator='jangneung/export.py',copyright='"The High Path" from Backrooms maps by totokim222111, CC BY 4.0'),scene=0,scenes=[dict(name=name,nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]); s.b=bytearray(); s.im={}; s.mt={}
    def view(s,d,t=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d)); s.b+=d
        if t: v['target']=t
        s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,a,typ,ct,norm=False,mm=False,target=34962):
        a=np.ascontiguousarray(a); q=dict(bufferView=s.view(a.tobytes(),target),componentType=ct,count=len(a) if typ!='SCALAR' else a.size,type=typ)
        if norm: q['normalized']=True
        if mm: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors'])-1
    def tex(s,key,make,mime='image/jpeg',clamp=False):
        if key not in s.im:
            s.j['images'].append(dict(name=key,mimeType=mime,bufferView=s.view(make()))); sm=0
            if clamp:
                if len(s.j['samplers'])<2: s.j['samplers'].append(dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071))
                sm=1
            s.j['textures'].append(dict(sampler=sm,source=len(s.j['images'])-1)); s.im[key]=len(s.j['textures'])-1
        return s.im[key]
    def mat(s,name,d):
        if name not in s.mt: s.j['materials'].append(dict(name=name,**d)); s.mt[name]=len(s.j['materials'])-1
        return s.mt[name]
    def prim(s,P,N,U,C,I,m,film=None,U1=None):
        at=dict(POSITION=s.acc(P.astype('<f4'),'VEC3',5126,mm=True),NORMAL=s.acc(unit(N).astype('<f4'),'VEC3',5126),TEXCOORD_0=s.acc(U.astype('<f4'),'VEC2',5126))
        if U1 is not None: at['TEXCOORD_1']=s.acc(U1.astype('<f4'),'VEC2',5126)
        if C is not None: at['COLOR_0']=s.acc(np.clip(np.round(C*255),0,255).astype('u1'),'VEC4',5121,True)
        if film is not None: at['_FILM']=s.acc(film.astype('u1'),'VEC4',5121,True)
        i=I.astype('<u4') if len(P)>65535 else I.astype('<u2'); return dict(attributes=at,indices=s.acc(i.ravel(),'SCALAR',5125 if len(P)>65535 else 5123,target=34963),material=m)
    def node(s,name,prims=None,parent=None,**k):
        n=dict(name=name,**k)
        if prims: s.j['meshes'].append(dict(name=name,primitives=prims)); n['mesh']=len(s.j['meshes'])-1
        s.j['nodes'].append(n); i=len(s.j['nodes'])-1
        if parent is None: s.j['scenes'][0]['nodes'].append(i)
        else: s.j['nodes'][parent].setdefault('children',[]).append(i)
        return i
    def save(s,f,ext=()):
        if ext: s.j['extensionsUsed']=list(ext)
        j={k:v for k,v in s.j.items() if v or k in('scene',)}; j['buffers']=[dict(byteLength=len(s.b))]; h=json.dumps(j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); b=bytes(s.b)+b'\0'*(-len(s.b)%4); f=OUT/f; f.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(h)+len(b))+struct.pack('<I4s',len(h),b'JSON')+h+struct.pack('<I4s',len(b),b'BIN\0')+b); print(f.name,round(f.stat().st_size/1e6,1),'MB',sum(s.j['accessors'][p['indices']]['count'] for m in s.j['meshes'] for p in m['primitives'])//3,'triangles')
# ---- materials: the colour picture and a proper normal map (OpenGL, green up)
def normal(layer,k):
    a=np.asarray(Image.open(TEX/f'n{layer:02d}.jpg').convert('RGB'),np.float32)/127.5-1; n=np.stack([-a[...,0]*k,a[...,1]*k,np.ones(a.shape[:2])],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return Image.fromarray(np.clip(n*127.5+127.5,0,255).astype(np.uint8))
def material(g,m):
    pic,scale,rough,relief,kind,tint=pack.MAT[m]; L=pack.LAY.index(pic); d=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.tex(pic+'_color',lambda:(TEX/f's{L:02d}.jpg').read_bytes())),baseColorFactor=[min(1.,t) for t in tint]+[1.],metallicFactor=.9 if m=='iron' else 0.,roughnessFactor=rough),doubleSided=True)
    if relief>0: d['normalTexture']=dict(index=g.tex(pic+'_normal',lambda:jpg(normal(L,1.15))),scale=round(relief,2))
    if m=='glow': d['pbrMetallicRoughness'].pop('baseColorTexture'); d['pbrMetallicRoughness']['baseColorFactor']=[1.,.62,.28,1.]; d['emissiveFactor']=[1.,.55,.2]
    if m=='water': d=dict(pbrMetallicRoughness=dict(baseColorFactor=[.035,.05,.04,.82],metallicFactor=0.,roughnessFactor=.04),alphaMode='BLEND')
    d['extras']=dict(metres_per_repeat=scale); return g.mat(m,d)
def solid(g,a,skip=()):
    """arrays of kit.Mesh -> one primitive per material"""
    P,N,U,Co,M,I=a; Mt=np.asarray(M)[I[:,0]]; o=[]
    for m in np.unique(Mt):
        n=MATS[m]
        if n in skip: continue
        i=I[Mt==m]; v,inv=np.unique(i,return_inverse=True); s=pack.MAT[n][1]; c=np.asarray(Co,float)[v]; lin=np.clip(c[:,:3],0,1); u=U[v]/s if s else U[v]; u=u-np.floor(u.min(0)) if s else u
        o.append(g.prim(Y(P[v]),Y(N[v]),u,np.c_[lin,np.ones(len(v))],inv.reshape(-1,3),material(g,n),np.clip(np.round(np.c_[c[:,:3]/2,c[:,3]]*255),0,255)))
    return o
def mound_mesh(c,base=None,door=False):
    a=np.linspace(0,2*np.pi,97); r=np.r_[0,np.linspace(.12,.86,14),np.linspace(.9,1,9)]*4.53; x=c[0]+r[:,None]*np.cos(a); y=c[1]+r[:,None]*np.sin(a); z=(plan.height(np.array(c[0]),np.array(c[1])) if base is None else base)+plan.mound_z(x,y,c); z[-1]-=.5; m=Mesh(); m.grid(np.stack([x,y,z],-1),'lawn',u=np.stack([x,y],-1)); return m
def do_map():
    g=Glb('high-path'); say=dict(base='valley_buildings',path_hi='high_path',path_lo='low_path_first_terraces',path_lo_far='low_path_rest',third='mound_with_door',fire='kitchen_fire'); groups={}
    for k in works.GROUPS:
        f=C/f'w_{k}.npz'
        if not f.exists() or k=='bulb': continue
        groups[k]=g.node(say.get(k,k),solid(g,pack.read('w_'+k)),extras=dict(part=k))
    for i,c in enumerate(plan.MOUND+[plan.MOUND3]): g.node(f'mound_{i+1}' if i<2 else 'mound_3',solid(g,mound_mesh(c).arrays()),extras=dict(mound=i))
    m=Mesh(); q=plan.soften(np.r_[plan.POND,plan.POND[:1]],2)[:-1]; c=np.array([67.,-293.]); q=c+(q-c)*1.006; n=len(q); o=np.arange(n); P=np.r_[np.c_[q,np.full(n,plan.WATER)],[[*c,plan.WATER]]]; i=np.stack([np.full(n,n),o,(o+1)%n],-1); u,v=q[1]-q[0],c-q[0]; i=i if u[0]*v[1]-u[1]*v[0]>0 else i[:,::-1]; m.put(P,Z,P[:,:2],(1,1,1),'water',i); g.node('pond_water',solid(g,m.arrays()),extras=dict(part='water'))
    g.save('high_path.glb')
    for i,n in enumerate(pack.LAY): shutil.copy(TEX/f's{i:02d}.jpg',OUT/f'textures/{n}_color.jpg'); shutil.copy(TEX/f'n{i:02d}.jpg',OUT/f'textures/{n}_relief.jpg')
def do_terrain():
    J=json.load(open(R/'web/pack/geo.json')); x0,x1,y0,y1,nx,ny=J['map']; H=np.fromfile(R/'web/pack/height.bin',np.float32).reshape(ny,nx); W=np.fromfile(R/'web/pack/cover.bin',np.uint8).reshape(ny,nx,4); lo,hi=float(np.floor(H.min())),float(np.ceil(H.max()))
    np.round((H-lo)/(hi-lo)*65535).astype('<u2').tofile(OUT/f'terrain/height_{nx}x{ny}_u16.raw'); Image.fromarray(W[...,:3]).save(OUT/'terrain/cover_lawn_dirt_litter.png',optimize=True); Image.fromarray(W[...,3]).save(OUT/'terrain/cover_wet.png',optimize=True)
    json.dump(dict(comment='height_*.raw: unsigned 16 bit, little endian, rows from south (y0) to north (y1), columns from west (x0) to east (x1). metres = low + value / 65535 * (high - low). x is glTF x, y is glTF -z',size=[nx,ny],x=[x0,x1],y=[y0,y1],low=lo,high=hi),open(OUT/'terrain/height.json','w'),indent=1)
    cs=[np.asarray(Image.open(TEX/f's{i:02d}.jpg').convert('RGB'),np.float32) for i in range(4)]; S=2048; X_,Y_=np.meshgrid(np.linspace(x0,x1,S),np.linspace(y1,y0,S)); res=lambda a:np.asarray(Image.fromarray(a).resize((S,S),3),np.float32)[::-1]/255; w=[res(W[...,k]) for k in range(4)]; w[2]=np.clip(1-w[0]-w[1],0,1); w=[a*(1-w[3]*.8) for a in w[:3]]+[w[3]*.8+1e-4]; sm=sum(w); lookup=lambda i,sc:cs[i][(Y_/sc*1024).astype(int)%1024,(X_/sc*1024).astype(int)%1024]; im=sum(lookup(i,[1.1,1.6,1.4,1.4][i])*(w[i]/sm)[...,None] for i in range(4)); im=Image.fromarray(np.clip(im,0,255).astype(np.uint8))
    g=Glb('terrain'); m=g.mat('ground',dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.tex('ground_color',lambda:jpg(im,88),clamp=True)),metallicFactor=0.,roughnessFactor=.95),doubleSided=True)); h=H[::4,::4]; XX,YY=np.meshgrid(np.linspace(x0,x1,h.shape[1]),np.linspace(y0,y1,h.shape[0])); a=Mesh(); a.grid(np.stack([XX,YY,h],-1),'lawn',flip=True); P,N,U,_,_,I=a.arrays(); uv=lambda P:np.stack([(P[:,0]-x0)/(x1-x0),(y1-P[:,1])/(y1-y0)],-1)
    cov=W[::4,::4].reshape(-1,4)/255.; g.node('ground',[g.prim(Y(P),Y(N),uv(P),None,I,m)],extras=dict(part='ground')); P,N,U,Co,M,I=pack.read('far'); g.node('hills_around',[g.prim(Y(P),Y(N),U/1.4,np.c_[np.clip(Co[:,:3],0,1),np.ones(len(P))],I,material(g,'litter'))],extras=dict(part='far')); g.save('terrain.glb')
def do_plants():
    g=Glb('plants'); L=trees.LEAF; tr=np.linalg.norm
    def lm(layer): n=L[layer]; return g.mat('leaf_'+n,dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.tex('leaf_'+n,lambda:(TEX/f'l{layer:02d}.png').read_bytes(),'image/png')),metallicFactor=0.,roughnessFactor=.85),alphaMode='MASK',alphaCutoff=.42,doubleSided=True,extras=dict(sheet=layer)))
    def lf(a,tone=0.):
        P,N,U,Co,La,I=[np.asarray(v) for v in a[:6]]; La=np.broadcast_to(La,len(P)).astype(int); c=np.asarray(Co,float); o=[]; l=int(La[0]); tl=l>>4; l&=15          # a sheet holds four twigs; far crowns repeat it
        k=np.floor((tone+np.where(c[:,0]<.72,0,c[:,1]*4)*.25)%1*4); cell=np.stack([k%2,k//2],-1); uv=U*tl+np.floor(c[:,:2]*4)*.5 if tl else (cell+np.clip(U,.012,.988))*.5; b=(.72+.56*c[:,2])*(.45+.55*c[:,3]); return [g.prim(Y(P),Y(N),uv,np.c_[b,b,b,np.ones(len(b))],I,lm(l),np.clip(np.round(c*255),0,255),U)],tl
    x=0
    for k,i,_ in [(k,i,s) for k in ('maple','oak','pine','zelkova') for i,s in enumerate(pack.VAR[k])]:
        top=g.node(f'{k}_{i}',translation=[x,0,0],extras=dict(kind=f'{k}{i}'))
        for l in range(4): g.node(f'{k}_{i}_lod{l}',solid(g,pack.read(f't_{k}{i}_{l}w'))+(q:=lf(pack.read(f't_{k}{i}_{l}l'),i/4))[0],top,translation=[0,0,-l*14],extras=dict(lod=l,repeat=q[1]))
        x+=14
    for k,f in (('shrub',trees.shrub),('lotus',trees.lotus)):
        for i,s in enumerate(pack.VAR[k]): top=g.node(f'{k}_{i}',translation=[x,0,0],extras=dict(kind=f'{k}{i}')); q=lf(f(s),i/4); g.node(f'{k}_{i}_lod0',q[0],top,extras=dict(lod=0,repeat=q[1])); x+=4
    g.save('plants.glb'); J=json.load(open(R/'web/pack/geo.json')); I=np.fromfile(R/'web/pack/inst.bin',np.float32).reshape(-1,8); o={}
    for k,(a,n) in J['inst'].items(): q=I[a:a+n]; o[k]=[[round(float(v),d) for v,d in zip((r[0],r[2],-r[1],r[3],r[4],r[5],r[6],r[7]),(2,2,2,3,3,2,3,2))] for r in q]
    json.dump(dict(comment='one row per plant: x, y, z (glTF axes), turn about the y axis in radians, size, tone 0 red .. 1 yellow, lean in radians, a random number',kinds={k:v for k,v in o.items()}),open(OUT/'plants.json','w'),separators=(',',':')); print('plants.json',round((OUT/'plants.json').stat().st_size/1e6,1),'MB',sum(map(len,o.values())),'plants')
# ---- collision: every building is sampled in its own frame, blocked cells and floors are merged to boxes
def rects(b):
    """greedy rectangles over a boolean picture"""
    b=b.copy(); o=[]
    for j in range(b.shape[0]):
        i=0
        while i<b.shape[1]:
            if not b[j,i]: i+=1; continue
            e=i
            while e<b.shape[1] and b[j,e]: e+=1
            f=j+1
            while f<b.shape[0] and b[f,i:e].all(): f+=1
            b[j:f,i:e]=False; o.append((i,j,e,f)); i=e
    return o
def samples(P,I,s=.045):
    """points on the triangles, denser than the cells, with the normal's upward part"""
    T=P[I]; e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; n=np.cross(e1,e2); A=np.linalg.norm(n,axis=1)/2; nz=np.abs(n[:,2])/np.maximum(2*A,1e-12); L=np.maximum(np.linalg.norm(e1,axis=1),np.maximum(np.linalg.norm(e2,axis=1),np.linalg.norm(T[:,2]-T[:,1],axis=1))); k=np.clip(np.ceil(L/s),1,400).astype(int); o=[]; z=[]
    for q in np.unique(k):
        t=np.where(k==q)[0]; a,b=np.meshgrid(np.arange(q+1),np.arange(q+1)); m=a+b<=q; a,b=a[m]/q,b[m]/q
        for u in np.array_split(t,max(1,len(t)*len(a)//3000000+1)): o.append((T[u,0][:,None]+e1[u][:,None]*a[None,:,None]+e2[u][:,None]*b[None,:,None]).reshape(-1,3)); z.append(np.repeat(nz[u],len(a)))
    return np.concatenate(o),np.concatenate(z)
FRAMES=dict(paths_and_shrine=(plan.TC,plan.A0,(-13,24,-85,17)),lodge=(plan.JC,plan.JA,(-24,24,-22,18)),tomb=((2.2,-46.),0.,(-22,22,-26,20)),third=(plan.MOUND3,20.4,(-7,7,-7,7)))
def do_collide():
    P,N,U,Co,M,I=pack.read('w_base'); parts=[(P,I)]; n=len(P)
    for k in ('path_hi','path_lo','path_lo_far','lodge_gate_open','kitchen_open','third'):
        a=pack.read('w_'+k); parts.append((a[0],a[5]))
    B={}; c=.12
    for name,(o,deg,(ax,bx,ay,by)) in FRAMES.items():
        nx,ny=int(round((bx-ax)/c)),int(round((by-ay)/c)); F=[]; cx,cy=np.meshgrid(ax+(np.arange(nx)+.5)*c,ay+(np.arange(ny)+.5)*c); w=plan.l2w(o,deg,np.stack([cx,cy],-1)); G=plan.height(w[...,0],w[...,1])
        for p,i in parts:
            u,v=plan.w2l(o,deg,p[:,0],p[:,1]); q=np.c_[u,v,p[:,2]]; t=q[i]; ok=((t[:,:,0].max(1)>ax)&(t[:,:,0].min(1)<bx)&(t[:,:,1].max(1)>ay)&(t[:,:,1].min(1)<by));
            if ok.any(): F.append(samples(q,i[ok]))
        if not F: continue
        S=np.concatenate([f[0] for f in F]); nz=np.concatenate([f[1] for f in F]); a=((S[:,0]-ax)/c).astype(int); b=((S[:,1]-ay)/c).astype(int); ok=(a>=0)&(a<nx)&(b>=0)&(b<ny); S,nz,a,b=S[ok],nz[ok],a[ok],b[ok]; up=S[:,2]-G[b,a]; ok=(up>-.3)&(up<3.6); S,nz,a,b,up=S[ok],nz[ok],a[ok],b[ok],up[ok]
        K=44; hist=np.zeros((ny,nx,K),bool); lev=np.clip(((up+.3)/.09).astype(int),0,K-1); hist[b,a,lev]=True; flat=np.zeros_like(hist); f=nz>.7; flat[b[f],a[f],lev[f]]=True                    # what is there at every 9 cm above the ground
        floor=np.full((ny,nx),-1); base=3                                                              # level of the ground itself
        free=np.zeros((ny,nx),bool); clear=np.stack([~hist[:,:,l+3:min(K,l+19)].any(2) for l in range(K-19)],-1)   # 27 cm .. 1.7 m above a level is empty
        for l in range(base,20): t=flat[:,:,l]&clear[:,:,l]; floor[t]=l
        g0=clear[:,:,base]; free=g0|(floor>=0); wall=~free&hist[:,:,base+3:base+19].any(2); step=floor>=base+1; Hf=np.zeros((ny,nx)); np.maximum.at(Hf,(b[f],a[f]),0)
        zz=np.full((ny,nx),-1e9); sel=f&(lev==floor[b,a]); np.maximum.at(zz,(b[sel],a[sel]),S[sel,2]); bx_=[]
        for i0,j0,i1,j1 in rects(wall):
            if (i1-i0)*(j1-j0)<2: continue
            z0=float(G[j0:j1,i0:i1].min()); t=S[:,2][(a>=i0)&(a<i1)&(b>=j0)&(b<j1)] if (i1-i0)*(j1-j0)>400 else None; bx_.append(['wall',round(ax+i0*c,2),round(ay+j0*c,2),round(ax+i1*c,2),round(ay+j1*c,2),round(z0-.2,2),round(z0+2.9,2)])
        if name=='paths_and_shrine':                                                                # the two paths are written down exactly: thirteen terraces, 23.6 cm up each
            step&=~((np.abs(cx)<2.4)&(cy<-10.7)&(cy>-80)); bx_+=[['floor',a0,round(-78+5.2*k,2),b0,round(-78+5.2*(k+1),2),round(3.4+.236*k,2),round(4.02+.236*k+h,3)] for k in range(13) for a0,b0,h in ((-1.75,.5,.30),(.6,2.12,.14))]
        q=np.where(step,np.round(np.maximum(zz,-99)/.05).astype(int),-10**6)
        for v in np.unique(q[step]):
            for i0,j0,i1,j1 in rects(q==v):
                if (i1-i0)*(j1-j0)<6: continue
                z0=float(G[j0:j1,i0:i1].min()); bx_.append(['floor',round(ax+i0*c,2),round(ay+j0*c,2),round(ax+i1*c,2),round(ay+j1*c,2),round(min(z0,v*.05)-.3,2),round(v*.05,2)])
        B[name]=dict(origin=[float(o[0]),float(o[1])],turn=deg,boxes=bx_); print(name,sum(r[0]=='wall' for r in bx_),'walls',sum(r[0]=='floor' for r in bx_),'floors'); Image.fromarray((np.stack([wall,step,free],-1)*np.array([255,200,60])).astype(np.uint8)[::-1]).save(R/f'out/col_{name}.png')
    for k in ('shrine','spirit','lodge_gate','kitchen'):                                             # the shut doors, one group each
        a=pack.read(f'w_{k}_shut'); o,deg=(plan.JC,plan.JA) if k in('lodge_gate','kitchen') else (plan.TC,plan.A0); u,v=plan.w2l(o,deg,a[0][:,0],a[0][:,1]); q=np.c_[u,v,a[0][:,2]]; S,_=samples(q,a[5]); lo=q.min(0); z0,z1=float(q[:,2].min()),float(q[:,2].max()); S=S[(S[:,2]>z0+.35)&(S[:,2]<z0+1.9)]; i=((S[:,:2]-lo[:2])/c).astype(int); occ=np.zeros((i[:,1].max()+1,i[:,0].max()+1),bool); occ[i[:,1],i[:,0]]=True; B['door_'+k]=dict(origin=[float(o[0]),float(o[1])],turn=deg,door=k+'_shut',boxes=[['wall',round(lo[0]+a0*c,2),round(lo[1]+b0*c,2),round(lo[0]+a1*c,2),round(lo[1]+b1*c,2),round(z0,2),round(z1,2)] for a0,b0,a1,b1 in rects(occ)]); print('door',k,len(B['door_'+k]['boxes']))
    json.dump(B,open(R/'data/collide.json','w')); g=Glb('collision'); cm={k:g.mat('collision_'+k,dict(pbrMetallicRoughness=dict(baseColorFactor=v,metallicFactor=0.,roughnessFactor=1.))) for k,v in dict(wall=[.8,.3,.2,1.],floor=[.3,.6,.9,1.],ground=[.4,.5,.3,1.]).items()}
    for n,q in B.items():
        for kind in ('wall','floor'):
            m=Mesh(); [m.box((r[1],r[2],r[5]),(r[3],r[4],r[6]),'plain') for r in q['boxes'] if r[0]==kind]
            if m.n: k=Mesh(); k.add(m,plan.fr(q['origin'],q['turn'])); P,N,U,_,_,I=k.arrays(); g.node(f'{n}_{kind}s',[g.prim(Y(P),Y(N),U,None,I,cm[kind])])
    J=json.load(open(R/'web/pack/geo.json')); x0,x1,y0,y1,nx,ny=J['map']; H=np.fromfile(R/'web/pack/height.bin',np.float32).reshape(ny,nx)[::8,::8]; XX,YY=np.meshgrid(np.linspace(x0,x1,H.shape[1]),np.linspace(y0,y1,H.shape[0])); a=Mesh(); a.grid(np.stack([XX,YY,H],-1),'lawn',flip=True)
    for q in plan.MOUND: a.add(mound_mesh(q))
    P,N,U,_,_,I=a.arrays(); g.node('ground',[g.prim(Y(P),Y(N),U,None,I,cm['ground'])]); I2=np.fromfile(R/'web/pack/inst.bin',np.float32).reshape(-1,8); m=Mesh(); t=0
    for k,(o,n) in J['inst'].items():
        if k[:-1] in ('shrub','lotus'): continue
        for r in I2[o:o+n]:
            if not(x0<r[0]<x1 and y0<r[1]<y1): continue
            m.lathe([(.24*r[4]*(1.5 if k[0]=='z' else 1),-.3),(.20*r[4]*(1.5 if k[0]=='z' else 1),2.6)],'plain',n=6,o=(r[0],r[1],r[2])); t+=1
    P,N,U,_,_,I=m.arrays(); g.node('trunks',[g.prim(Y(P),Y(N),U,None,I,cm['wall'])]); print(t,'trunks'); g.save('high_path_collision.glb')
def do_props():
    g=Glb('apartment_block'); m=Mesh(); m.box((-1,-1,0),(1,1,1),'apartment'); g.node('apartment_block',solid(g,m.arrays())); g.save('props/apartment_block.glb'); g=Glb('lantern_light'); g.node('lantern_light',solid(g,pack.read('w_bulb'))); g.save('props/lantern_light.glb')
    for n in works.STONES:
        f=next((q for q in (R/f'stone/{n}_dense.npz',R/f'stone/{n}.npz') if q.exists()),None)
        if f is None: print(n,'not there yet'); continue
        z=np.load(f); g=Glb('stone_'+n); g.node('stone_'+n,solid(g,(z['p'].astype(float),z['n'].astype(float),z['u'].astype(float),z['c'].astype(float),np.full(len(z['p']),MATS.index('granite')),z['i']))); g.save(f'props/stone_{n}.glb')
HOURS=json.loads(__import__('subprocess').run(['node','--input-type=module','-e',"import {HOURS} from './web/light.js'; console.log(JSON.stringify(HOURS))"],cwd=R,capture_output=True,text=True).stdout or '{}')
def do_scene():
    J=json.load(open(R/'web/pack/geo.json')); up=lambda x,y:float(plan.height(np.array(float(x)),np.array(float(y)))); T=lambda a,b:tuple(float(v) for v in plan.l2w(plan.TC,plan.A0,np.array([a,b]))); Jl=lambda a,b:tuple(float(v) for v in plan.l2w(plan.JC,plan.JA,np.array([a,b])))
    at=lambda n,p,to,hour,note: dict(name=n,position=[round(p[0],2),round(up(*p),2),round(-p[1],2)],look_at=[round(to[0],2),round(to[2],2),round(-to[1],2)],hour=hour,note=note)
    P=[at('gate',(20.4,-230.5),(13.5,-190,8.2),'gold','The red gate. Behind it the stone path is split: high on the left, low on the right'),at('low path',T(1.3,-76),(*T(1.3,-40),6),'gold','The low side is for the living. Follow it by day'),at('shrine',T(-.6,-14.5),(*T(0,0),9.6),'gold','The shrine at the end of the path. E opens its doors'),at('maple road',(106.4,-206.2),(105,-240,9.5),'low','The maple road. L stops the leaves in the air'),at('lodge',Jl(-15,-7.6),(*Jl(-3,0),3.4),'low',"The keeper's lodge. The kitchen fire is burning"),at('pond',(57.6,-268.6),(45,-300,-6),'dusk','The lotus pond. Look into the water, then up'),at('blue hour',T(-.55,-60),(14,-60,34),'blue','Only the high side is left, and there are houses behind the hill'),at('tomb',(2.4,-75),(2.3,-50,21),'night','The royal tomb at night. The stone figures only move while you look away'),at('mound with a door',(170.5,-168.4),(186,-162.2,13),'night','A third mound stands on the maple road, and it has a door')]
    ax=lambda a:[round(a[0],3),None if len(a)<3 else round(a[2],3),round(-a[1],3)]
    json.dump(dict(title='The High Path',walker='high-path',about='A valley with a royal tomb of the Joseon kind in late autumn: red gate, a stone path split into a high and a low side, a shrine, a maple road, a keeper\'s lodge with a hearth, a lotus pond and two mounds with stone figures. A fictional place; the ground plan follows the OpenStreetMap plan of Gimpo Jangneung.',units='1 unit is 1 metre',up='Y in the glTF files. The numbers under viewer and film use z up: x, y, z -> glTF x, z, -y',files=dict(map='high_path.glb',terrain='terrain.glb',plants='plants.glb',plant_places='plants.json',collision='high_path_collision.glb',height='terrain/height.json'),
        spawn=P[0],places=P,hours=HOURS,hours_comment='sun: direction to the sun (z up), sunC its colour, top/hor/glow the sky, bounce the light from the ground, haze colour and density per metre, lamp the light on the camera. Linear units',
        doors=[dict(name='shrine',shut='shrine_shut',open='shrine_open',at=list(T(0,-2.7))),dict(name='back door of the shrine, for the spirits',shut='spirit_shut',open='spirit_open',at=list(T(0,2.7))),dict(name='lodge gate',shut='lodge_gate_shut',open='lodge_gate_open',at=list(Jl(-17.6,-7.6))),dict(name='kitchen',shut='kitchen_shut',open='kitchen_open',at=list(Jl(-4.8,-3.4)))],
        stone_figures={k:[dict(position=[r[0],round(up(r[0],r[1]),2),-r[1]],heading=r[2]) for r in v] for k,v in works.STONES.items()},stone_heights=dict(official=2.25,general=2.45,horse=1.25,sheep=.95,tiger=1.05),
        apartment_blocks=dict(comment='props/apartment_block.glb scaled to half length, height, half depth. far: around the pond, near: only their reflection is in the pond, north: behind the tomb hill',**{k:[dict(position=[r[0],r[2],-r[1]],scale=[r[3],r[5],r[4]],turn=r[6]) for r in v] for k,v in J['towers'].items()}),
        mounds=[dict(centre=[c[0],round(up(*c),2),-c[1]],radius=4.53,height=3.55) for c in plan.MOUND+[plan.MOUND3]],water=dict(level=plan.WATER,node='pond_water'),
        film=dict(route='film/route.js',light='film/light.js',exposure='film/exposure.json',figures='film/figures.json',seconds=548,fps=24),
        viewer=dict(names=J['names'],mats=J['mats'],pictures=pack.LAY,leaf=J['leaf'],stones=J['stones'],towers=J['towers'],map=J['map'],water=J['water'],pond=J['pond'],collide=json.load(open(R/'data/collide.json')))),open(OUT/'scene.json','w'),separators=(',',':'),default=float); print('scene.json',round((OUT/'scene.json').stat().st_size/1e3),'kB')
def do_files():
    for i,n in enumerate(trees.LEAF):
        if n in('maple','oak','grass'): shutil.copy(TEX/f'l{i:02d}.png',OUT/f'textures/leaf_{n}.png')
    for i,n in enumerate(json.load(open(R/'web/pack/cards.json'))): im=Image.open(TEX/f'c{i}.png'); im.save(OUT/f'film/figure_{n}.webp',quality=92,method=6)
    for i,n in enumerate(('hearth','doors','mound')): shutil.copy(TEX/f'p{i}.jpg',OUT/f'film/photo_{n}.jpg')
    shutil.copy(R/'web/pack/cards.json',OUT/'film/figures.json'); shutil.copy(R/'web/route.js',OUT/'film/route.js'); shutil.copy(R/'web/light.js',OUT/'film/light.js'); shutil.copy(R/'data/gain.json',OUT/'film/exposure.json')
    for f in ('kit','hanok','plan','works','trees','pack','export','cards','stone'): shutil.copy(R/f'{f}.py',OUT/f'source/{f}.py')
if __name__=='__main__':
    A=sys.argv[1:]; A=['map','terrain','plants','collide','props','scene','files'] if 'all' in A else A
    for a in A: globals()['do_'+a]()

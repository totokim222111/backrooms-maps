"""python bake.py [rays] [group ...] : light of every corner of the house. Rays are sent once, the places they meet are kept, then the light is passed on from place to place.
Kept per vertex: warm light (paper, lamps) and light of a white sky, each as colour + three directions."""
import numpy as np, sys, time, pathlib, os
from multiprocessing import Pool
import scipy.sparse as sp
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parent; D=R/'data'; D.mkdir(exist_ok=True)
import house, plan
from kit import MATS, unit
GROUP=dict(out=(['court','gate','inner','rooms','hall'],['gallery']),mid=(['gallery','bowls','small'],['hall']),low=(['flue','giant'],['small']),well=(['well','last'],['giant']),king=(['throne'],['last']))
LE=dict(paper=(1.,.72,.40),lamp=(5.,3.1,1.35),ember=(7.,3.9,1.5))                       # radiance at strength 1
FLAME=np.array([1.,.60,.26])*.50                                                      # candela of one candle
B3=np.array([[-1/6**.5,-1/2**.5,1/3**.5],[-1/6**.5,1/2**.5,1/3**.5],[(2/3)**.5,0,1/3**.5]])
def frame(n):
    s=np.where(n[:,2]>=0,1.,-1.); a=-1/(s+n[:,2]); b=n[:,0]*n[:,1]*a; return np.stack([1+s*n[:,0]**2*a,s*b,-s*n[:,0]],-1),np.stack([b,s+n[:,1]**2*a,-n[:,1]],-1)
def albedo():
    from PIL import Image
    T=R.parent/'film/tex'; A=np.full((len(MATS),3),.5); f=dict(jangpan='jangpan',hanji='hanji',paper='window',maru='maru',wood='pine',redwood='lacquer',jeondol='jeondol',patjuk='patjuk',rice='rice',shelf1='shelf1',shelf2='shelf2',five='five',flowers='flowers',inkhills='inkhills',chest='chest',quilts='quilts',beam='beam',coffer='coffer',dragons='dragons',board='pine')
    for k,v in f.items(): a=np.asarray(Image.open(T/f'{v}.webp').convert('RGB').resize((64,64)),float)/255; a=a[:20] if k=='beam' else a; A[MATS.index(k)]=(a**2.2).mean((0,1))
    for k,v in dict(granite=(.36,.35,.33),plaster=(.62,.59,.52),roof=(.10,.105,.12),soot=(.075,.07,.065),blockwall=(.30,.29,.27),snow=(.86,.88,.90),brass=(.5,.36,.16),throne=(.3,.12,.06),onggi=(.5,.5,.5),bark=(.18,.15,.13),black=(.5,.5,.5),silk=(.8,.8,.8),fruit=(.8,.22,.04),plaque=(.05,.04,.04),greenwood=(.10,.22,.16),dirt=(.20,.16,.13),iron=(.10,.10,.10),rubble=(.26,.25,.23),plain=(.5,.5,.5),lamp=(.6,.5,.35),ember=(.05,.04,.03),flame=(0,0,0),smear=(.10,.03,.02),smear2=(.10,.03,.02)).items(): A[MATS.index(k)]=v
    return A
def gather(zones):
    """one big triangle soup of some zones"""
    P=house.build(zones); O=[]; n=0; T=[]
    for p in P:
        a=p['mesh'].arrays(); v,N,C,M,I=a[0].copy(),a[1].copy(),a[3],a[4],a[5]
        if p.get('dyn','').startswith('lift'): pv=np.array(p['pivot']); q=v-pv; v=np.stack([q[:,0],q[:,2],-q[:,1]],-1)+pv; N=np.stack([N[:,0],N[:,2],-N[:,1]],-1)      # hung up under the eaves
        O.append((p['name'],p['zone'],n,len(v))); T.append((v,N,C,M,I+n)); n+=len(v)
    return O,*[np.concatenate([t[i] for t in T]) for i in range(5)]
_S={}
def init(f):
    z=np.load(f); from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    v,i=z['V'].astype(np.float32),z['I'].astype(np.int32); s=rs.EmbreeScene(); TriangleMesh(s,v,i); _S.update(s=s,V=v,I=i,N=z['N'].astype(np.float32),O=z['O'],fn=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]))
def fib(m):
    k=np.arange(m)+.5; u=k/m; ph=k*2.399963; return u,ph
def dirs(n,ids,m):
    """directions over the half space of every normal; density half cosine, half even. weight = 1/density"""
    u,ph=fib(m); g=np.modf(np.sin(ids*12.9898+4.1)*43758.5453)[0]; g2=np.modf(np.sin(ids*78.233+1.7)*24634.6345)[0]; U=np.abs((u[None]+g2[:,None]/m)%1.); A=ph[None]+g[:,None]*6.28318
    z=(np.sqrt(U**2+4*U)-U)/2 if False else (-1+np.sqrt(1+8*U))/2                        # inverse of z/2+z*z/2
    r=np.sqrt(np.maximum(0,1-z*z)); L=np.stack([r*np.cos(A),r*np.sin(A),z],-1); pdf=(z/np.pi+.5/np.pi)*.5; t,b=frame(n); d=L[...,:1]*t[:,None]+L[...,1:2]*b[:,None]+L[...,2:]*n[:,None]; return d.astype(np.float32),L.astype(np.float32),(1/pdf/m).astype(np.float32)
def run(o,d,dist=None,occl=False):
    return _S['s'].run(o.astype(np.float32),d.astype(np.float32),dist,query='OCCLUDED') if occl else _S['s'].run(o.astype(np.float32),d.astype(np.float32),output=1)
def shoot(q):
    a,b,m=q; ids=np.arange(a,b); n=_S['N'][a:b]; d,L,w=dirs(n,ids.astype(float),m); o=np.repeat(_S['O'][a:b],m,0).astype(np.float32); d=d.reshape(-1,3); h=run(o,d); pr=np.asarray(h['primID']); hit=pr>=0; out=np.full(len(pr),-1,np.int32); p=pr[hit]; u,v=np.asarray(h['u'])[hit],np.asarray(h['v'])[hit]; k=np.argmax(np.stack([1-u-v,u,v],-1),1); vid=_S['I'][p,k]; back=(_S['fn'][p]*d[hit]).sum(1)>0; vid=np.where(back,-2,vid); out[hit]=vid; return a,out.reshape(b-a,m)
def shadow(q):
    """clear way from points a..b to a light: list of light points (k,3), stop short by s"""
    a,b,pts,s=q; o=_S['O'][a:b]; r=[]
    for p,ss in zip(pts,s): d=p-o; l=np.linalg.norm(d,axis=1); d=d/l[:,None]; h=run(o,d); t=np.asarray(h['tfar']); pr=np.asarray(h['primID']); r.append((pr<0)|(t>l-ss))
    return a,np.stack(r,1)
def lamps_of(V,M,C):
    """middle, half size and strength of every paper lamp"""
    i=np.where(M==MATS.index('lamp'))[0]; out=[]
    while len(i): p=V[i[0]]; big=20. if p[2]>-9 and np.abs(V[i]-p).max()>0 and house.G0-1<p[1]<house.G1+1 else 1.; near=np.linalg.norm(V[i]-p,axis=1)<(.55 if big==1. else 9.); q=V[i[near]]; lo,hi=q.min(0),q.max(0); out.append(((lo+hi)/2,(hi-lo)/2,C[i[near],3].max())); i=i[~near]
    return out
def bake(name,m=128,procs=12,passes=6):
    t0=time.time(); SKYON=float(name in ('out','well')); tgt,occ=GROUP[name]; O,V,N,C,M,I=gather(tgt+occ); own=[o for o in O if o[1] in tgt]; nt=max(o[2]+o[3] for o in own); AL=albedo()[M]*C[:,:3]; fl=M==MATS.index('flame')
    cen=V[I].mean(1); cnt=np.bincount(I.ravel(),minlength=len(V)); mid=np.stack([np.bincount(I.ravel(),np.repeat(cen[:,k],3),minlength=len(V)) for k in range(3)],-1)/np.maximum(cnt,1)[:,None]; dl=mid-V; ln=np.linalg.norm(dl,axis=1,keepdims=True); scale=np.where((V[:,1]>house.G0)&(V[:,1]<house.G1)&(name=='low'),6.,1.)[:,None]; off=V+dl*np.minimum(.3,.02*scale/np.maximum(ln,1e-6))+N*.004*scale
    f=D/f'tmp_{name}.npz'; keep=~np.isin(M[I[:,0]],[MATS.index(k) for k in('flame','smear','smear2')]); np.savez(f,V=V,N=N,I=I[keep],O=off); print(name,len(V),'vertices',len(I),'triangles',nt,'to bake',round(time.time()-t0,1),'s',flush=True)
    st=max(200,40000*8//m); jobs=[(a,min(nt,a+st),m) for a in range(0,nt,st)]; H=np.lib.format.open_memmap(D/f'hit_{name}.npy','w+',np.int32,(nt,m))
    E=np.zeros((len(V),2,4,3),np.float32)                                                  # warm/sky, flat+3 directions, colour
    with Pool(procs,init,(str(f),)) as po:
        for a,h in po.imap_unordered(shoot,jobs): H[a:a+len(h)]=h
        print('  rays',round(time.time()-t0,1),'s',flush=True)
        EM=np.zeros((len(V),3),np.float32); k=M==MATS.index('paper'); EM[k]=C[k,:3]*C[k,3:]*LE['paper']; D0=np.zeros((nt,2,4,3),np.float32)     # small lights are met directly
        def add(pts,sz,I0,area=None):
            """points with their own strength; I0 (k,3)"""
            for a,vis in po.imap_unordered(shadow,[(a,min(nt,a+20000),pts,sz) for a in range(0,nt,20000)]):
                b=a+len(vis); o,n=off[a:b],N[a:b]; t,bb=frame(n)
                for j in range(len(pts)):
                    d=pts[j]-o; r2=(d**2).sum(1); d=d/np.sqrt(r2)[:,None]; g=vis[:,j]/np.maximum(r2,.01); g=g if area is None else g*np.maximum(0,-(d@area[j])); l=np.stack([(d*t).sum(1),(d*bb).sum(1),(d*n).sum(1)],-1); w=np.c_[np.maximum(l[:,2],0),np.maximum(l@B3.T,0)*(l[:,2]>-.0)[:,None]]*g[:,None]; D0[a:b,0]+=w[...,None]*I0[j]
        for (c,h,e) in lamps_of(V,M,C):
            gs=np.random.default_rng(int(abs(c[0]*31+c[1]*17))); pts=np.array([c+h*gs.uniform(-.55,.55,3) for _ in range(5)]); ar=4*h[0]*h[2]; near=[a for a in range(0,nt,20000)]; add(list(pts),[max(h)*1.75]*5,np.tile(np.array(LE['lamp'])*e*ar*1.05/5,(5,1)))
        if name=='king' or 'throne' in tgt: ps=[p for p,_ in house.LAMPS]; add(ps,[.10]*len(ps),np.tile(FLAME,(len(ps),1)))
        if 'flue' in tgt:
            i=I[M[I[:,0]]==MATS.index('ember')]; i=i[C[i[:,0],3]>.5]; ar=np.linalg.norm(np.cross(V[i[:,1]]-V[i[:,0]],V[i[:,2]]-V[i[:,0]]),axis=1)/2; gs=np.random.default_rng(3); k=np.argsort(gs.random(len(i))); pts=V[i].mean(1)[k]; print('  joints',len(i),flush=True); add(list(pts-[0,0,.004]),[.02]*len(pts),np.array(LE['ember'])*ar[k,None],area=[np.array([0,0,-1.])]*len(pts))
        print('  small lights',round(time.time()-t0,1),'s',flush=True)
    bad=np.zeros(nt); SK=np.zeros((len(V),2,4,3),np.float32)
    for ps in range(passes):
        B=np.stack([EM+AL*E[:,0,0]/np.pi,AL*E[:,1,0]/np.pi],1).astype(np.float32); new=np.zeros((nt,2,4,3),np.float32); st=20000
        def part(a):
            b=min(nt,a+st); h=np.asarray(H[a:b]); n=N[a:b]; d,L,w=dirs(n,np.arange(a,b).astype(float),m); ok=h>=0; rad=B[np.maximum(h,0)]; rad*=ok[...,None,None]; s=h==-1; z=d[...,2]; rad[...,1,:]+=(SKYON*s*np.where(z>-.02,.75+.5*(1-np.clip(z,0,1))**2,0))[...,None].astype(np.float32); W=np.concatenate([L[...,2:],np.maximum(0,L@B3.T.astype(np.float32))],-1)*w[...,None]; new[a:b]=np.einsum('vmk,vmgc->vgkc',W,rad,optimize=True)
            if ps==0: bad[a:b]=(h==-2).mean(1)
        st=6000
        with ThreadPoolExecutor(14) as th: list(th.map(part,range(0,nt,st)))
        E[:nt]=new+D0; print('  pass',ps,'mean',E[:nt,:,0].mean((0,2)).round(4),round(time.time()-t0,1),'s',flush=True)
    # places inside something else take the light of their neighbours, then a little smoothing
    e=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]; e=e[(e<nt).all(1)]; A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(nt,nt)).tocsr(); A.data[:]=1; F=E[:nt].reshape(nt,-1); ok=bad<.35; F=F*ok[:,None]; w=ok.astype(np.float32)
    for k in range(12):
        z=w<.5
        if not z.any(): break
        s=A[z]@w; g=(A[z]@F)/np.maximum(s,1e-6)[:,None]; F[z]=np.where((s>0)[:,None],g,F[z]); w[z]=(s>0)
    deg=np.maximum(A@np.ones(nt),1)[:,None]
    for k in range(2): F=.5*F+.5*(A@F)/deg
    E=F.reshape(nt,2,4,3).astype(np.float32); np.savez(D/f'light_{name}.npz',E=E.astype(np.float16),names=np.array([o[0] for o in own]),at=np.array([o[2:4] for o in own])); H.flush(); H._mmap.close(); os.remove(D/f'hit_{name}.npy'); os.remove(f); print(name,'done',round(time.time()-t0,1),'s  blocked',(~ok).mean().round(4),flush=True)
def bake_line(m=160,procs=12,reach=4):
    """what the lamps of one room do to the rooms around it"""
    t0=time.time(); P=house.build(['line']); r={}
    for p in P:
        v,N,U,C,M,I=p['mesh'].arrays(); n=len(v); K=plan.K; k=2*reach+1; off=np.arange(k)-reach; V=np.concatenate([v+[0,K*o,0] for o in off]); NN=np.tile(N,(k,1)); I2=np.concatenate([I+n*j for j in range(k)]); CC=np.tile(C,(k,1)); MM=np.tile(M,k); AL=albedo()[MM]*CC[:,:3]; EM=np.zeros((len(V),3),np.float32); q=(MM==MATS.index('paper')); EM[q]=CC[q,:3]*CC[q,3:]*LE['paper']; own=np.zeros(len(V),bool); own[n*reach:n*(reach+1)]=1; EM[~own]=0
        cen=V[I2].mean(1); cnt=np.bincount(I2.ravel(),minlength=len(V)); mid=np.stack([np.bincount(I2.ravel(),np.repeat(cen[:,j],3),minlength=len(V)) for j in range(3)],-1)/np.maximum(cnt,1)[:,None]; dl=mid-V; ln=np.linalg.norm(dl,axis=1,keepdims=True); O=V+dl*np.minimum(.3,.02/np.maximum(ln,1e-6))+NN*.004; f=D/'tmp_line.npz'; np.savez(f,V=V,N=NN,I=I2,O=O); mm=m if n>2000 else 1024
        with Pool(procs,init,(str(f),)) as po: st=max(100,40000*8//mm); H=np.zeros((len(V),mm),np.int32); [H.__setitem__(slice(a,a+len(h)),h) for a,h in po.imap_unordered(shoot,[(a,min(len(V),a+st),mm) for a in range(0,len(V),st)])]
        E=np.zeros((len(V),3),np.float32); bad=(H==-2).mean(1)>.35
        for ps in range(8):
            B=EM+AL*E/np.pi; new=np.zeros_like(E)
            for a in range(0,len(V),20000): b=min(len(V),a+20000); h=H[a:b]; d,L,w=dirs(NN[a:b],np.arange(a,b).astype(float),mm); new[a:b]=((np.where((h>=0)[...,None],B[np.maximum(h,0)],0)*(L[...,2]*w)[...,None]).sum(1))
            E=new
        e=np.r_[I2[:,[0,1]],I2[:,[1,2]],I2[:,[2,0]]]; A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),len(V))).tocsr(); A.data[:]=1; F=E*(~bad)[:,None]; w=(~bad).astype(np.float32)
        for k_ in range(12):
            z=w<.5
            if not z.any(): break
            s=A[z]@w; g=(A[z]@F)/np.maximum(s,1e-6)[:,None]; F[z]=np.where((s>0)[:,None],g,F[z]); w[z]=s>0
        deg=np.maximum(A@np.ones(len(V)),1)[:,None]
        for _ in range(2): F=.5*F+.5*(A@F)/deg
        r[p['name']]=F.reshape(k,n,3).astype(np.float32); print(p['name'],n,'answer by distance',r[p['name']].mean((1,2)).round(4),round(time.time()-t0,1),'s',flush=True); os.remove(f)
    np.savez(D/'light_line.npz',**r)
if __name__=='__main__':
    a=sys.argv[1:]; m=int(a[0]) if a else 128; g=a[1:] or list(GROUP)+['line']
    for k in g: bake_line(m) if k=='line' else bake(k,m)

"""kit.py : the shop as 3D parts. One cell = one room: x -2.37..2.37, y 0..4.40 (away from us), z 0..2.80, storey 3.10."""
import numpy as np,pathlib,sys,math
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import bottle
M=pathlib.Path(__file__).parent/'pictures'; TEX=M; XL,XR,L,ZC,ST=-2.37,2.37,4.40,2.80,3.10; W=XR-XL
TX,TY,TZ=-.065,1.13,.735      # middle of the table top, where the bottle stands
LAMPS=[(-1.15,-.79),(.98,1.343)]; LY=(1.20,2.93)
class Geo:      # faces with uv and a material name; can be copied many times
    def __init__(s): s.v=[]; s.f=[]; s.uv=[]; s.m=[]; s.smooth=[]
    def quad(s,p,uv,m,sm=False): n=len(s.v); s.v+=[tuple(x) for x in p]; s.f.append(tuple(range(n,n+len(p)))); s.uv.append([tuple(x) for x in uv]); s.m.append(m); s.smooth.append(sm)
    def box(s,a,b,m,skip='',uv=None):
        (x0,y0,z0),(x1,y1,z1)=a,b; F=dict(l=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],r=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],f=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],b=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],d=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],u=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        for k,p in F.items():
            if k not in skip: s.quad(p,uv(p) if uv else [(0,0),(1,0),(1,1),(0,1)],m[k] if isinstance(m,dict) else m)
    def mesh(s,V,F,m,at=None,sm=True):
        V=np.asarray(V,float)
        if at is not None: V=(np.c_[V,np.ones(len(V))]@at.T)[:,:3]
        n=len(s.v); s.v+=[tuple(x) for x in V]
        for f in F: s.f.append(tuple(n+i for i in f)); s.uv.append([(0,0)]*len(f)); s.m.append(m); s.smooth.append(sm)
    def add(s,g,off=(0,0,0),ren=None):
        n=len(s.v); o=np.array(off); s.v+=[tuple(np.array(x)+o) for x in g.v]; s.f+=[tuple(n+i for i in f) for f in g.f]; s.uv+=g.uv; s.m+=[ren.get(m,m) if ren else m for m in g.m]; s.smooth+=g.smooth
    def many(s,offs):      # the same thing at many places, quickly
        V=np.array(s.v); g=Geo(); n=len(V); g.v=np.concatenate([V+np.array(o) for o in offs]).tolist(); g.f=[tuple(i+k*n for i in f) for k in range(len(offs)) for f in s.f]; g.uv=s.uv*len(offs); g.m=s.m*len(offs); g.smooth=s.smooth*len(offs); return g
    def data(s,name,mats):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in s.v],[],s.f); uv=me.uv_layers.new(name='uv'); uv.data.foreach_set('uv',np.array([c for f in s.uv for p in f for c in p],np.float32)); names=sorted(set(s.m))
        for n in names: me.materials.append(mats(n))
        ix={n:i for i,n in enumerate(names)}; me.polygons.foreach_set('material_index',np.array([ix[m] for m in s.m],np.int32)); me.polygons.foreach_set('use_smooth',np.array(s.smooth,bool)); me.update(); return me
def obj(name,me,at=(0,0,0),col=None):
    o=bpy.data.objects.new(name,me); o.location=at; (col or bpy.context.scene.collection).objects.link(o); return o
Q=[(0,0),(1,0),(1,1),(0,1)]
def shell(st,left=True,right=True,split=False):      # floor, ceiling, walls of one cell; returns {name:Geo} when split
    P=dict(floor=([(XL,0,0),(XR,0,0),(XR,L,0),(XL,L,0)],Q),ceil=([(XL,L,ZC),(XR,L,ZC),(XR,0,ZC),(XL,0,ZC)],[(0,1),(1,1),(1,0),(0,0)]),left=([(XL,0,0),(XL,L,0),(XL,L,ZC),(XL,0,ZC)],Q),right=([(XR,L,0),(XR,0,0),(XR,0,ZC),(XR,L,ZC)],[(1,0),(0,0),(0,1),(1,1)])); O={}
    for k,(p,uv) in P.items():
        if k=='left' and not left or k=='right' and not right: continue
        g=Geo(); g.quad(p,uv,f'{st}-{k}'); O[k]=g
    if split: return O
    g=Geo(); [g.add(x) for x in O.values()]; return g
def slab(col='O-slab'):      # floor edge and post at the open side of a room in the building
    g=Geo(); g.box((XL-.10,0,ZC-.02),(XL,L,ST),col,skip='fb'); g.quad([(XL,0,ST-.03),(XR,0,ST-.03),(XR,L,ST-.03),(XL,L,ST-.03)],Q,col); g.box((XL-.10,-.13,0),(XL+.16,.13,ZC),'C-frame',skip='du',uv=lambda p:[(.03+.04*(q[1]+.13)/.26,q[2]/ZC) for q in p]); return g
def lamps(st):
    g=Geo()
    for x0,x1 in LAMPS:
        u=lambda x:(x-XL)/W; v=lambda y:y/L; z=ZC-.012; g.quad([(x0,LY[0],z),(x0,LY[1],z),(x1,LY[1],z),(x1,LY[0],z)],[(u(x0),v(LY[0])),(u(x0),v(LY[1])),(u(x1),v(LY[1])),(u(x1),v(LY[0]))],f'{st}-lamp')
    return g
def frame(st,left=True):      # what is left of the wall that stood between two rooms, at y=0
    g=Geo(); d,t=.13,.10; side=lambda p:[(.03+.04*((q[1]+t)/(2*t)),q[2]/ZC) for q in p]
    if left: g.box((XL-.002,-t,0),(XL+d,t,ZC),f'{st}-frame',skip='lbdu',uv=side); g.quad([(XL+d,-t,0),(XL+d,t,0),(XL+d,t,ZC),(XL+d,-t,ZC)],[(.03,0),(.07,0),(.07,1),(.03,1)],f'{st}-frame'); g.quad([(XL+d,t,0),(XL,t,0),(XL,t,ZC),(XL+d,t,ZC)],[(.03,0),(.07,0),(.07,1),(.03,1)],f'{st}-frame')
    g.box((XR-d,-t,0),(XR+.002,t,ZC),f'{st}-frame',skip='rdu',uv=side); g.box((XL if left else XL-.02,-t,ZC-.17),(XR,t,ZC),f'{st}-beam',skip='lru'); return g
def tube(g,x,y,r,z0,z1,m,n=12):
    a=np.linspace(0,2*np.pi,n,endpoint=False); V=[(x+r*np.cos(t),y+r*np.sin(t),z) for z in(z0,z1) for t in a]; g.mesh(V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],m)
def table(st):
    g=Geo(); w,d,z,h=1.12,.80,TZ,.028; r=.045; P=[]
    for cx,cy,a0 in((w/2-r,-d/2+r,-90),(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180)): P+=[(cx+r*math.cos(math.radians(a0+a)),cy+r*math.sin(math.radians(a0+a))) for a in(0,30,60,90)]
    y0=TY+.02; T=[(TX+x,y0+y) for x,y in P]; g.quad([(x,y,z) for x,y in T],[((x-TX+w/2)/w,(y-y0+d/2)/d) for x,y in T],f'{st}-top'); n=len(T)
    for i in range(n): a,b=T[i],T[(i+1)%n]; g.quad([(*a,z-h),(*b,z-h),(*b,z),(*a,z)],Q,f'{st}-edge')
    g.quad([(x,y,z-h) for x,y in T[::-1]],[(0,0)]*n,f'{st}-under'); g.box((TX-w/2+.07,y0-d/2+.05,z-h-.045),(TX+w/2-.07,y0+d/2-.05,z-h),f'{st}-under',skip='u')
    for sx in(-1,1):
        for sy in(-1,1): tube(g,TX+sx*(w/2-.055),y0+sy*(d/2-.05),.0165,.012,z-h,'steel'); tube(g,TX+sx*(w/2-.055),y0+sy*(d/2-.05),.021,0,.03,'rubber')
    return g
def stool(x,y):
    g=Geo(); h=.42; a,b=.135,.175; C=lambda s,z:[(x-s,y-s,z),(x+s,y-s,z),(x+s,y+s,z),(x-s,y+s,z)]; g.quad(C(a,h),Q,'stool'); T,B=C(a,h),C(a+.012,h-.05)
    for i in range(4): j=(i+1)%4; g.quad([B[i],B[j],T[j],T[i]],Q,'stool')
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):
        t=.052; P=lambda s,z:[(x+sx*s,y+sy*s,z),(x+sx*(s-t),y+sy*s,z),(x+sx*(s-t),y+sy*(s-t),z),(x+sx*s,y+sy*(s-t),z)]; T,B=P(a+.012,h-.05),P(b,0)
        for i in range(4): j=(i+1)%4; q=[B[i],B[j],T[j],T[i]]; g.quad(q if sx*sy<0 else q[::-1],Q,'stool')
    for z in(.13,):
        s=b-.018
        for x0,x1,y0,y1 in((-s,s,-s,-s+.02),(-s,s,s-.02,s),(-s,-s+.02,-s,s),(s-.02,s,-s,s)): g.box((x+x0,y+y0,z),(x+x1,y+y1,z+.03),'stool')
    return g
def cam_uv(p,k=1/1600.,h=900.):      # where a point of the end cell lies in the picture itself
    x,y,z=p; y=y+3.07; return ((818+1067*x/y)*k,1-(446-1067*(z-1.30)/y)/h)
def end(st):      # the wall at the end with the shelf and the fridge, coloured with the picture itself; y = inside of the last cell
    g=Geo(); g.quad([(XL,L,0),(XR,L,0),(XR,L,ZC),(XL,L,ZC)],Q,f'{st}-back'); D=3.07
    def px(u,v,y): y+=D; return ((u-818)/1067*y,y-D,1.30+(446-v)/1067*y)
    def front(u0,v0,u1,v1,y,m,side):      # a box whose front fills these pixels
        a,b=px(u0,v1,y),px(u1,v0,y); g.box((a[0],y,0),(b[0],L,b[2]),dict(f=m,l=side,r=side,u=side,d=side,b=side),skip='bd',uv=lambda p:[cam_uv(q) for q in p])
    if st=='A': front(513,301,1047,651,L-.36,'A-photo','wood'); front(1077,323,1196,665,L-.62,'A-photo','white')
    if st=='B': front(509,300,861,640,L-.36,'B-photo','wood')
    return g
def picture(p,cs='sRGB'):
    n=pathlib.Path(p).name; im=bpy.data.images.get(n)
    if not im: im=bpy.data.images.load(str(p)); im.name=n; im.colorspace_settings.name=cs
    return im
def node(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if a in n.inputs: n.inputs[a].default_value=b
        else: setattr(n,a,b)
    return n
PLAIN=dict(steel=(.42,.41,.39),rubber=(.03,.03,.03),stool=(.56,.46,.36),wood=(.085,.040,.022),white=(.62,.60,.54),edge=(.62,.50,.24),under=(.16,.12,.07),beam=(.56,.46,.27),slab=(.23,.19,.12))
def new(name): m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); return m
def bottle_mats(near=True):
    O={}
    for n in('shell','water','cap'):
        m=new('b-'+n); nt=m.node_tree; o=node(nt,'ShaderNodeOutputMaterial')
        if n=='cap': b=node(nt,'ShaderNodeBsdfPrincipled',**{'Base Color':(.22,.50,.80,1),'Roughness':.35}); nt.links.new(b.outputs[0],o.inputs[0])
        elif n=='water': b=node(nt,'ShaderNodeBsdfGlass',**{'IOR':1.33,'Roughness':0.,'Color':(.97,.985,.985,1)}); nt.links.new(b.outputs[0],o.inputs[0])
        else:      # one thin skin: clear, with bright edges
            t=node(nt,'ShaderNodeBsdfTransparent',**{'Color':(.965,.975,.97,1)}); g=node(nt,'ShaderNodeBsdfGlossy',**{'Roughness':.05,'Color':(1,1,1,1)}); f=node(nt,'ShaderNodeLayerWeight',**{'Blend':.38}); x=node(nt,'ShaderNodeMixShader'); nt.links.new(f.outputs['Fresnel'],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2])
            e=node(nt,'ShaderNodeEmission',**{'Color':(.80,.84,.82,1),'Strength':.62}); f2=node(nt,'ShaderNodeLayerWeight',**{'Blend':.5}); p=node(nt,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=2.4; q=node(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); q.inputs[1].default_value=.46; q.inputs[2].default_value=.035; y=node(nt,'ShaderNodeMixShader'); nt.links.new(f2.outputs['Facing'],p.inputs[0]); nt.links.new(p.outputs[0],q.inputs[0]); nt.links.new(q.outputs[0],y.inputs[0]); nt.links.new(x.outputs[0],y.inputs[1]); nt.links.new(e.outputs[0],y.inputs[2]); nt.links.new(y.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'      # the light plastic edge
        O[n]=m
    return O

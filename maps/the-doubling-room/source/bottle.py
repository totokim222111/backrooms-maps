"""bottle.py : the water bottle and its throw. Pure geometry and movement, no renderer inside (numpy only)."""
import numpy as np
H=.205; COM=.066; T_FLY=.62; G=9.81      # height of the bottle, centre of mass, time in the air
# half profile of the outside: (radius, height); ribs like on the picture
def profile(lo=False):
    P=[(0,.004),(.020,.003),(.0275,.0),(.0305,.004),(.0325,.012)]
    if lo: P+=[(.0325,.060),(.0300,.095),(.0322,.125),(.0318,.145),(.0265,.165),(.0165,.180),(.0135,.186)]
    else:
        z=.018
        while z<.082: P+=[(.0325,z),(.0325,z+.0052),(.0307,z+.0075),(.0325,z+.0098)]; z+=.0125
        P+=[(.0325,.088),(.0302,.094),(.0302,.104),(.0325,.110),(.0325,.116),(.0310,.1185),(.0325,.121),(.0325,.128),(.0310,.1305),(.0325,.133),(.0322,.143),(.0300,.154),(.0250,.166),(.0190,.176),(.0150,.182),(.0135,.186)]
    return np.array(P)
CAP=np.array([(0,.205),(.0125,.205),(.0142,.2035),(.0145,.202),(.0145,.1875),(.0150,.1870),(.0150,.1845),(.0136,.1840)])
def lathe(P,n):      # vertices and quads, turned around z; points with radius 0 are closed with a fan
    a=np.linspace(0,2*np.pi,n,endpoint=False); V=[]; ring=[]
    for r,z in P:
        if r<1e-6: ring.append([len(V)]*n); V.append((0,0,z))
        else: ring.append(list(range(len(V),len(V)+n))); V+=[(r*np.cos(t),r*np.sin(t),z) for t in a]
    F=[]
    for A,B in zip(ring,ring[1:]):
        for i in range(n):
            q=[A[i],A[(i+1)%n],B[(i+1)%n],B[i]]; q=[v for k,v in enumerate(q) if v not in q[:k]]
            if len(q)>2: F.append(q)
    return np.array(V),F
FILL=.068
def water(tilt,n=48,lo=False):      # the water: inside of the bottle under a plane that leans by `tilt` (rad, around y) through the axis at FILL
    P=profile(True); P=[(max(r-.0012,0),z) for r,z in P if z<.17]; Z=np.linspace(.0045,.165,14 if lo else 34); R=np.interp(Z,[p[1] for p in P if p[1]>.004 or p[0]>.03],[p[0] for p in P if p[1]>.004 or p[0]>.03]); R[0]=.027
    a=np.linspace(0,2*np.pi,n,endpoint=False); t=np.tan(np.clip(tilt,-1.15,1.15)); V=[(0,0,.0046)]; F=[]; m=len(Z)
    # every column goes from the floor up to the plane; the columns have the same number of points
    for k in range(m):
        for x in a:
            top=FILL+.0
            # height of the plane on the wall of this column
            r=np.interp(top+t*np.cos(x)*.031,Z,R); zt=np.clip(top+t*np.cos(x)*r,.006,.162); z=.0045+(zt-.0045)*k/(m-1); rr=np.interp(z,Z,R) if k else R[0]; V.append((rr*np.cos(x),rr*np.sin(x),z))
    for i in range(n): F.append([0,1+(i+1)%n,1+i])
    for k in range(m-1):
        for i in range(n): p,q=1+k*n+i,1+k*n+(i+1)%n; F.append([p,q,q+n,p+n])
    c=len(V); V.append((0,0,FILL))
    for i in range(n): p,q=1+(m-1)*n+i,1+(m-1)*n+(i+1)%n; F.append([p,q,c])
    return np.array(V),F
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def Tr(x,y,z): M=np.eye(4); M[:3,3]=(x,y,z); return M
def pose(t,turns=1,apex=None,fail=False):
    """matrix of the bottle (base centre at 0,0,0 when it stands) and lean of its water, t seconds after the throw. Slow motion = the caller bends t."""
    if t<=0: return np.eye(4),0.
    T=T_FLY if apex is None else 2*np.sqrt(2*apex/G)
    if t<T:
        z=G*t*(T-t)/2; u=t/T; a=2*np.pi*turns*u; M=Tr(0,0,COM+z)@Ry(a)@Tr(0,0,-COM); w=.95*np.sin(np.pi*min(1,u*1.15))*np.sin(5.2*u+.4); return M,w
    s=t-T
    if fail:      # comes down on its edge, stands for a moment, falls to +x and rolls a little
        if s<.34: a=.10+.24*(s/.34)**2.2
        else: a=min(np.pi/2+.0,.34+ (s-.34)*1.1+7.5*(s-.34)**2)
        M=Tr(.0325,0,0)@Ry(a)@Tr(-.0325,0,0); w=-a*.9 if a<1.2 else -1.1; return M,w
    a=.105*np.exp(-s/.17)*np.sin(2*np.pi*4.2*s+1.2)*(1 if s>0 else 0); p=.0275*np.sign(a); M=Tr(p,0,0)@Ry(a)@Tr(-p,0,0); w=.42*np.exp(-s/.55)*np.cos(2*np.pi*2.3*s+.5)-a*.5
    return M,w

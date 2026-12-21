"""B017 • The Last Dry Spot. Y-up metres, each zone uses its own gravity frame."""
from kit import *
from pathlib import Path
from scipy.spatial.transform import Rotation
def rot(axis,a):return Rotation.from_rotvec(axis*a).as_matrix()
tile='6c9f96';navy='183958';locker='396e6d';br='cca267';cr='c8d2cc';wood='a36639';lit='ffcf79';linen='e8dabb';wall='cfaa85';pat='846436';iron='4c4436'
def ring(p,u,v,r,w,t=br,m=4,k=40,n=8):
 tube([A(p)+r*(cos(a)*u+sin(a)*v) for a in np.linspace(0,2*pi,k+1)],w,t,m,n,ref=np.cross(u,v))
def lathe(p,u,profile,t=br,m=4,k=28):
 tube([A(p)+u*a for a,b in profile],[b for a,b in profile],t,m,k,cap=True)
def bolt(p,u,r=.019):
 lathe(p,u,[(0,r*1.26),(.004,r*1.26),(.006,r),(.021,r),(.024,r*.74)],br,4,6)
def panel(p,u,v,w,h,t,m=1,n=1,l=1):
 for i in range(n):
  for j in range(l):
   b=A(p)+u*w*(i/n-.5)+v*h*(j/l-.5);a=u*w/n;c=v*h/l
   quad(b,b+a,b+a+c,b+c,t,m)
def fabric(p,u,v,w,h,seed=0,fold=1,n=22,l=32):
 N=np.cross(u,v);p=A(p)
 def point(x,y):
  a=2*x-1;r=fold*(.018*sin(18*x+seed+y)+.009*cos(36*x+seed*4-y*1.4)+.029*sin(8*x+2*y+seed))
  return p+u*(w*a*.5*(1-.11*y))+v*(h*y+.018*a*a+.021*sin(6*x+seed)*y)+N*(r*(.7+y)+.04*y*y)
 q=np.array([[point(i/n,j/l) for i in range(n+1)] for j in range(l+1)])
 for j in range(l):
  for i in range(n):
   x=j/l;stripe=j in (l-4,l-7) if l>20 else j in (l-2,l-4)
   quad(q[j,i],q[j,i+1],q[j+1,i+1],q[j+1,i],navy if stripe else linen,9)
def bench(p,u,n=14):
 p=A(p);v=np.cross(u,Y)
 for i in range(5):
  box(p+Y*.43+v*(.09*i-.18),(n*.161,.041,.078),wood,8,[u,Y,v])
  if i<4:box(p+Y*(.54+i*.099)-v*.245,(n*.161,.081,.038),wood,8,[u,Y,v])
 for s in [-1,1]:
  q=p+u*n*.065*s
  for z in [-.18,.18]:bar(q+v*z,q+v*z+Y*.421,.025,iron,4)
  box(q+Y*.38,(.045,.05,.48),iron,4,[u,Y,v]);bar(q-v*.27+Y*.38,q-v*.27+Y*.87,.017,iron,4)
def lamp(p,u=Y,v=X,r=.18):
 w=np.cross(u,v);p=A(p)
 lathe(p,-u,[(0,r*1.12),(.024,r*1.17),(.032,r),(.067,r*.98),(.081,r*1.03),(.092,r*.95)],pat)
 lathe(p,-u,[(.091,r*.91),(.13,r*.84),(.15,r*.72),(.172,r*.32),(.174,.006)],'ffda91',6)
 for a in np.linspace(0,6.283,7)[:-1]:
  d=cos(a)*v+sin(a)*w;tube([p+d*r-u*.044,p+d*r*.91-u*.14,p+d*r*.36-u*.18,p-u*.182],.004,iron,4,6)
 ring(p-u*.137,v,w,.86*r,.005,iron)
def door(x,z,w,hi=True):
 # face towards -X
 box((x,1.18,z),(.04,2.12,w-.016),locker)
 for s in [-1,1]:
  box((x-.026,1.18,z+s*(w*.5-.024)),(.013,2.09,.016),'447473')
  box((x-.026,1.18+s*1.04,z),(.013,.015,w-.036),'547a6d')
 for y in [.235,1.86]:
  for l in range(5 if hi else 3):
   j=y+l*.061
   box((x-.023,j,z),(.009,.034,w*.62),'102126',7)
   box((x-.041,j+.012,z),(.063,.012,w*.64),locker,2,[unit(X+Y*.32),unit(Y-X*.32),Z])
   if hi:bar((x-.071,j+.003,z-w*.31),(x-.071,j+.003,z+w*.31),.003,pat,4)
 h=z+.5*w-.098
 box((x-.033,1.14,h),(.022,.197,.075),pat,4);box((x-.046,1.14,h),(.009,.143,.045),'231f15',7)
 tube([(x-.05,1.213,h),(x-.09,1.205,h),(x-.093,1.079,h),(x-.046,1.065,h)],.011,br,4,10)
 if hi:
  for a in [1.05,1.229]:bolt(A([x-.046,a,h]),-X,.006)
  for y in [.32,1.19,2.01]:
   lathe((x-.031,y,z-w*.5),Y,[(-.084,.013),(-.067,.018),(.06,.018),(.072,.014)],pat,4,10)
   box((x-.032,y,z-w*.5+.044),(.018,.07,.08),pat,4)
  box((x-.03,1.665,z),(.019,.055,.138),br,4)
  for a in [-.055,.055]:bolt(A([x-.046,1.665,z+a]),-X,.004)
def shower(z,x=-1.72):
 p=A([x,0,z])
 bar(p+.066*X+Y*.08,p+X*.066+Y*2.54,.021,cr,14,18)
 tube([p+Y*2.49+X*.065,p+Y*2.49+X*.403]+[p+Y*(2.355+.135*cos(a))+X*(.403+.135*sin(a)) for a in np.linspace(.1,pi/2,13)],.023,cr,14,18)
 for y in [.26,1.15,2.395]:
  lathe(p+Y*y,X,[(0,.072),(.01,.072),(.019,.056),(.036,.032),(.095,.031),(.105,.024)],cr,14)
 lathe(p+Y*1.15,X,[(.087,.043),(.113,.042),(.117,.033),(.164,.021),(.21,.037),(.22,.02)],br)
 for i in range(4):
  a=pi*i/2+.41;lathe(p+Y*1.15+X*.19,Z*cos(a)+Y*sin(a),[(0,.012),(.058,.011),(.074,.019),(.086,.013)],cr,14,12)
 p=p+Y*2.357+X*.538
 lathe(p,-Y,[(0,.036),(.038,.035),(.045,.043),(.055,.048),(.07,.087),(.089,.142),(.11,.156),(.116,.164),(.133,.164),(.138,.148)],cr,14,48)
 ring(p-.139*Y,X,Z,.15,.0035,br)
 for j in range(1,6):
  for a in np.arange(7*j)*2*pi/(j*7):
   q=p-.138*Y+.025*j*(X*cos(a)+Z*sin(a))
   bar(q,q-.005*Y,.004,'262322',7,6,True)
start('A_bath')
for side in [-1,1]:
 box((2.094,1.44,side*2.73),(.047,2.88,4.546),'324343',0)
for y,h in [(.044,.09),(2.566,.598)]:
 box((2.094,y,0),(.055,h,1.22),'344044',0)
panel((1.829,2.86,0),X,Z,.66,10,'b09b7c',0,4,24)
panel((1.829,0.,0),X,-Z,.66,10,'38534e',1,4,24)
for s in [-1,1]:
 box((1.82,1.43,s*5.009),(.651,2.86,.162),'485452',1)
box((1.79,2.285,0),(.64,.044,9.97),locker)
for z in [-.467,.467]:
 box((1.786,1.174,z),(.615,2.124,.032),'295254')
panel((-.11,0,0),X,-Z,3.22,10,tile,1,12,36)
panel((-.11,2.86,0),X,Z,3.22,10,'c0b396',0,9,22)
for s in [-1,1]:
 x=-1.72 if s<0 else 1.97
 panel((x,1.43,0),s*Z,Y,10,2.86,tile,1,27,10) if s<0 else None
 if s<0:
  panel((x+.002,1.41,0),-Z,Y,10,.111,navy,1,30)
  panel((x+.004,.08,0),-Z,Y,10,.154,'365457',1,26)
for z in [0,-1.46,-2.93,-4.15,1.78,3.42]:shower(z)
for z in [-5,5]:
 panel((0,1.43,z),-X*np.sign(z),Y,3.75,2.86,'a29a7b',0,8,7)
 if z<0:
  panel((-.07,1.815,-4.976),X,Y,3.22,1.91,'ecd6b5',5)
  for j in range(5):box((-1.69+j*.809,1.81,-4.923),(.054,1.99,.091),iron,4)
  for y in [.84,2.19,2.78]:box((-.075,y,-4.93),(3.31,.075,.11),iron,4)
bench((-.09,0,-4.55),X,18)
bench((1.19,0,3.225),Z,14)
for z in [3.63,.66,-2.74]:lamp((-.125,2.86,z))
for s in [-1,1]:
 for i in range(8):
  z=s*(.74+i*.56)
  box((1.79,1.18,z),(.516,2.14,.56),'182827',7)
  door(1.49,z,.56)
  for x in [1.57,1.92]:
   bar((x,0,z-.212),(x,.113,z-.212),.024,iron,4)
for y in [.109,2.25]:box((1.79,y,0),(.62,.04,.925),locker)
for z in [-.46,.46]:box((1.81,1.18,z),(.63,2.12,.03),locker)
for s in [-1,1]:bar((1.46,.1,.46*s),(1.46,2.27,.46*s),.015,pat,4)
# towel hook on nearest door
tube([(1.49,2.36,.818),(1.364,2.36,.818),(1.332,2.434,.818)],.014,br,4,12)
# drain
p=A([-.282,.005,.619])
lathe(p,Y,[(0,.179),(.007,.179),(.012,.168),(.0125,.15)],'79756a',14,64)
bar(p+.013*Y,p+.014*Y,.145,'0a1617',7,56,True)
for i in range(-5,6):
 x=i*.026;box(p+Y*.021+X*x,(.012,.009,2*sqrt(.142**2-x*x)),'7d8076',14)
for a in np.arange(6)*pi/3:bolt(p+.01*Y+.161*(cos(a)*X+sin(a)*Z),Y,.007)
end()
start('hatch');door(0,.46,.92);end()
start('towel');fabric((0,0,0),Z,-Y,.498,1.4,2,1,32,48);end()
start('A_flume')
# variable bore, rounded square tiles; actual bend from -Y to +Z
def throat(x,a):
 k=min(1,max(0,(x-2.07)/4.15));k=k*k*(3-2*k)
 def pw(v):return np.sign(v)*abs(v)**(.36+.28*sin(pi*k))
 return A([x,1.18+(1.052+.24*k)*pw(sin(a)),(.448+.902*k)*pw(cos(a))])
for i in range(48):
 for j in range(48):
  a,b=2*pi*j/48,2*pi*(j+1)/48
  x=2.10+i*5.90/48;e=x+5.90/48
  quad(throat(x,a),throat(x,b),throat(e,b),throat(e,a),navy if j in (2,21) else tile,17)
for x in [3.12,4.92,6.78]:
 p=throat(x,pi*1.5)
 ring((x,1.18,0),Y,Z,.06,.013,br) if False else None
 for a in [1.57,3.14]:
  q=throat(x,a);n=unit(A([0,q[1]-1.18,q[2]]))
  lamp(q,n,X,.09)
end()
start('A_wet');panel((-.11,.016,0),X,-Z,3.22,10,tile,13,32,90);end()
start('A_high');panel((-.11,2.743,0),X,Z,3.22,10,tile,13,42,108);end()
def ship(red):
 def shade(i):return (['da2921','fa4325','b0110a','f02718','891012','fa633b'] if red else ['e0cd9f','faf0d6','bc9973','dfd2b1','a97453','eaa577'])[i]
 m=10 if red else 11
 for s in [-1,1]:
  def P(x,y,z):return A([x,y,z*s])*.001
  a,b,c,d=P(-79,0,22),P(79,0,22),P(120,74,0),P(-120,74,0)
  e,f,g=P(0,35,42),P(0,91,0),P(0,2,0)
  def tri(a,b,c,i):
   if s<0:b,c=c,b
   quad(a,b,c,(a+c)*.5,shade(i),m,[unit(np.cross(b-a,c-a))]*4)
  tri(a,b,e,0);tri(a,e,d,3);tri(d,e,g,2);tri(c,g,e,4)
  q=e*.38+c*.62;r=e*.273+c*.727;v=(q+r)*.417+.166*b
  tri(e,b,q,1);tri(q,b,v,1);tri(v,b,r,1);tri(r,b,c,1)
  tri(a,f,g,3);tri(f,b,g,1)
  if s==1:
   tri(g,f,P(-49,7,0),3);tri(f,g,P(49,7,0),2)
  for q1,q2 in [(d,e),(e,q),(r,c),(a,f),(f,b),(a,b)]:bar(q1,q2,.00084,shade(5 if red else 1),m,4)
for nm in ['red','ivory']:
 start(nm);ship(nm=='red');end()
print('room',sum(len(q) for q in groups.values()),flush=True)

def ropebridge(length,startz,drop=0,w=.73):
 def level(z):
  s=(z-startz)/length;return -drop*s-4*s*(1-s)*(1.14 if length>20 else .29)
 count=round(length/.225)
 for i in range(count):
  d=length/count;z=startz+(i+.5)*d;y=level(z)
  u=unit([0,level(z+d)-y,-d]);v=np.cross(u,X)
  box((U(-.018,.018),y-.036,-z),(2*w+U(.09,.16),.068,d-.009),rng.choice([wood,'895434','976b49','77513c']),8,[X,-v,-u])
  for s in [-1,1]:
   p=A([s*(w-.085),y,-z]);bolt(p,Y,.012)
 N=round(length/2.32)
 for s in [-1,1]:
  for j in range(N+1):
   z=startz+length*j/N;p=A([s*w,level(z),-z])
   lathe(p,Y,[(-.14,.049),(.076,.047),(.119,.06),(.134,.04),(.69,.033),(.921,.039),(.93,.065),(.978,.061),(1,.044),(1.03,.018)],pat,4,10)
   for h in [.14,.91,.956]:ring(p+Y*h,X,Z,.052,.012,br,4,12,6)
   if j==N:continue
   for h in [.54,.94,-.112]:
    def rope(q):
     d=z+q*length/N
     return A([s*w,level(d)+h-(.012 if h<0 else .24)*q*(1-q)*4,-d])
    tube([rope(q) for q in np.linspace(0,1,17)],.027 if h>0 else .042,'c6ab83' if h>0 else iron,12,8)
   if (j+3*s)%5==1:
    fabric(rope(.43)+Y*1.056,Z,-Y,.48,.8,j,1,12,16)
def terrace(x,z,y,sgn,near=True):
 # balustrades, lamp cages & enamel ventilators
 p=A([x,y,z]);v=X*sgn
 def b(x,y,z,w,h,l,t,m=0):box(p+v*x+Y*y+Z*z,(w,h,l),t,m)
 b(-.03,1.6,0,.18,3.2,5.2,wall)
 b(.99,0,0,2.18,.29,5.2,'c98f65')
 b(2,.035,0,.21,.34,5.184,'ecc599')
 b(1,1.5,-2.511,.35,3.25,.195,'ddb286')
 for i in range(6):
  z1=(i-2.5)*.75
  b(.12,1.29,z1,.14,2.22,.745,'203335',7);b(.195,1.29,z1,.112,2.192,.731,rng.choice([locker,'325960','497673','345555']),2)
  for j in range(4 if near else 1):b(.266,2.04-j*.061,z1,.065,.031,.42,'1b2d2c',7)
  b(.28,1.2,z1+.25,.079,.19,.064,br,4)
 for h in [1.147,.717,.28]:b(1.928,h,0,.062,.047,5.2,pat,4)
 for j in range(12):b(1.928,.699,j*5.2/12-2.6,.029,.85,.031,iron,4)
 for a in [-2.25,2.25]:
  b(1.87,.676,a,.087,1.038,.08,pat,4)
 if near:
  lamp(p+Y*2.99+v*1.14,Y,X,.185)
  if U(0,1)<.42:bench(p+Y*.165+v*.68,Z,12)
  if U(0,1)<.36:fabric(p+Y*1.144+v*1.989+Z*.35,Z,-Y,.69,.83,z,1,8,13)
 else:b(1,2.936,0,.37,.11,.37,lit,6)
start('B_landing')
ropebridge(9,0)
for z in [0,-9]:
 box((0,-.168,z+(.57 if z==0 else -.69)),(2.68,.33,1.42),tile,1)
for x,s in [(-5.9,1),(5.9,-1)]:
 for y in [-3.2,0,3.2]:
  for z in [-2.33,-7.53]:
   if z<-5 and y==0 and x>0:continue
   terrace(x,z,y,s,abs(y)<1)
for y in [-3.2,0,3.2]:
 box((0,y+1.6,-11.18),(10.82,3.2,.34),wall,0)
 box((0,y,-10.76),(11.5,.28,1.26),wall,0)
 for j in range(-6,7):
  box((j*.75,y+1.26,-10.932),(.726,2.23,.22),locker)
  for i in range(5):box((j*.75,y+2.14-.067*i,-10.8),(.45,.033,.044),iron,4)
  box((j*.75+.23,y+1.3,-10.797),(.068,.22,.092),br,4)
 for x in [-3.75,-1.21,1.21,3.75]:
  box((x,y+1.57,-10.31),(.248,3.2,.27),tile,1);lamp((x,y+2.53,-10.16),-Z,X,.136)
for s in [-1,1]:
 box((s*5.079,0,-10.93),(2.74,10.8,.47),tile,1)
box((0,6.527,-4.6),(13,.25,13),'ffd999',5)
box((0,-6,-4.6),(13,.22,12),tile,16)
for s in [-1,1]:
 panel((s*2.66,0,1.05),X,-Z,3.01,2.12,wall,1)
 box((s*2.79,1.4,.67),(3.,3.8,.24),tile,1)
 box((s*1.17,1.55,-.19),(.3,3.5,.38),tile,1)
box((0,2.711,.44),(3,.68,.42),tile,1)
bar((-1.64,2.04,.034),(1.64,2.04,.034),.018,'ba955f',12)
for x in [-1.08,1.08]:
 fabric((x,2.064,.026),X,-Y,.74,1.81,3+x)
end()
for j in [-1,1]:
 start('cloth'+str(j));fabric((0,0,0),X,-Y,.89,1.91,4+j)
 for x in [-.32,.28]:box((x,-.025,.052),(.049,.174,.056),br,8)
 end()
start('B_tunnel')
for s in [-1,1]:
 for x in [2.5,5.84,8.88]:
  for z in [-9+1.179*s]:
   for y in [2.164,2.296]:
    bar((x-1.677,y,z),(x+1.677,y,z),.028,br,4,12)
    for dx in [-.912,.84]:ring((x+dx,y,z),Y,Z,.028,.01,pat,4,12,6)
   ring((x,1.58,z),X,Y,.294,.071,'d24f27',7,32,10)
   for dx in [-.7,.73]:
    box((x+dx,1.42,z),(.074,2.85,.082),cr,14)
   lamp((x,2.423,z),s*Z,X,.128)
for s in [-1,1]:
 for x in [-2.412,2.64]:
  for j in range(2):bar((x+.41*j,-4,-9.735),(x+.41*j,2.68,-9.735),.036,br,4)
  for y in np.arange(-4.,2.6,.331):bar((x,y,-9.735),(x+.41,y,-9.735),.021,cr,14)
for z in [-5.15,-2.78]:
 bar((-4.51,3.54,z),(4.51,3.54,z),.024,br,12)
 for x in [-3.01,2.38,3.41]:
  fabric((x,3.55,z),X,-Y,.73,1.33,x+z,1,13,22)
panel((7.14,0,-9),X,-Z,12.04,2.64,tile,1,25,5)
for z in [-10.32,-7.68]:
 box((6.1,1.52,z),(9.78,3.04,.19),tile,1)
 box((6.1,1.36,z+(.1 if z<-8 else -.1)),(9.724,.133,.017),navy,1)
box((6.51,2.94,-9),(10.34,.28,2.55),wall,0)
for x in [2.61,5.81,8.86]:lamp((x,2.799,-8.99))
for s in [-1,1]:
 fabric((10.958,2.74,-9+s*1.15),Z,-Y,1.59,2.64,s,1,19,29)
end()
start('C_bridge')
# masonry cheeks behind the camera on the far platform
for s in [-1,1]:
 box((s*5.811,.8,.821),(8.82,22.22,.81),tile,1)
 box((0,.81+s*7.26,.773),(3.02,10.24,.68),tile,1)
 for y in [-6.2,-3.11,.26,3.51,6.77]:
  for j in range(6):
   x=s*(2.01+j*1.19)
   box((x,y,.317),(.917,2.7,.16),locker,2)
   for k in range(4):box((x,y+.87-k*.092,.232),(.522,.036,.09),iron,4)
  box((s*5.54,y-1.46,-.041),(8.42,.261,1.11),wall,0)
  for x in [s*1.713,s*5.06,s*9.378]:bar((x,y-1.491,-.578),(x,y-.574,-.578),.038,br,4)
  bar((s*1.64,y-.582,-.61),(s*9.47,y-.582,-.61),.054,br,4)
  lamp((s*3.64,y+.712,.211),-Z,X,.16)
 for z in [-4.42,-12.566,-25.163,-30.15]:
  fabric((s*.892,.875-(4.2*((-z-2)/34)+4.56*((-z-2)/34)*(1-(-z-2)/34)),-abs(z)),Z,-Y,.52,.78,z,1,16,27)

ropebridge(34,2,4.2,.86)
for s in [-1,1]:
 box((1.42*s,1.27,-.44),(.32,2.78,.41),tile,1)
 lathe((s*.963,0,-1.89),Y,[(0,.095),(.78,.074),(.858,.121),(1.11,.084),(1.17,.046)],br)
 ring((s*.963,.898,-1.96),X,Y,.136,.024)
box((0,-.142,-1),(2.82,.28,2.17),tile,1)
box((.491,-4.36,-37.051),(3.31,.32,2.3),tile,1)
for i in range(6):
 box((-1.74,-4.283-.167*i,-36.54-.29*i),(1.18,.17,.31),tile,1)
box((-1.36,-4.302,-36.203),(1.92,.202,.536),tile,1)
box((-.73,-4.114,-36.1),(1.43,.19,.132),navy,1)
end()
# cascade side: the pool wall is perpendicular to the bridge
start('C_vert')
for j in range(7):
 z=-6.1-j*11.9
 for y in [-10.,5.]:
  panel((-10.01,y,z),-Z,Y,11.89,14.97,tile,1)
  panel((-9.93,y,z),-Z,Y,11.54,14.44,'1aa4aa',16,4,6)
  for a in [-1,1]:
   box((-9.65,y,z+a*5.84),(.88,14.78,.22),wall,1)
   box((-9.57,y+a*7.327,z),(.94,.34,11.874),'e0cbb6',1)
  for h in [-4.98,-2.49,0,2.49,4.98]:
   p=A([-9.85,y+h,z])
   for l in range(23):
    t=l*.487-5.598
    tube([p+(t+v)*Z for v in [-.017,.006,.434,.47]],[.018,.058,.058,.018],'f6e6bc' if l%3 else 'c33d24',7,6,ref=X)
   bar(p-5.84*Z,p-5.615*Z,.018,iron,7,6);bar(p+5.586*Z,p+5.84*Z,.018,iron,7,6)
   if h<4.98:
    box(p+Z*5.47+X*.91+Y*1.21,(1.33,.163,.36),cr,14)
    box(p+Z*5.42+X*1.62+Y*1.21,(.2,.79,.89),linen,1)
    box(p+Z*5.42+X*1.73+Y*1.21,(.025,.72,.83),navy,7)
  for a in [-1,1]:
   for b in [-1,1]:
    q=A([-9.11,y+a*6.08+b*.31,z-4.83])
    tube([q-.9*X-.61*Z]+[q+.61*(cos(l)*X+sin(l)*Z) for l in np.linspace(-pi/2,pi/2,17)]+[q-1.04*X+.61*Z],.038,cr,14,10)
   for j1 in range(4):box((-9.34+j1*.26,y+a*6.08,z-5.48),(.094,.72,.057),cr,14)
  for h in [-5,1.2]:
   ring((-9.263,y+h,z+5.84),Y,Z,.42,.097,'d74216',7,26)
end()
for i in range(4):
 start('C_bay'+str(i))
 for a in range(i*4,i*4+4):
  for j in range(-4,6):
   y=j*3.2-4.22
   terrace(11.31,-a*5.2-2.6,y,-1,-2<j<3 and a<11)
 end()
start('C_arch')
for i in range(1,9):
 z=-i*9.97
 tube([(x,11.7+.018*x*x,z) for x in np.linspace(-9.3,9.4,18)],.049,br,4)
 for a in range(7):
  x=-7.8+a*2.57+U(-.712,.712)
  fabric((x,11.7+.018*x*x,z),X,-Y,.79,1.39,a,1,8,12)
box((0,-14,-38),(20,.3,78),tile,16)
for k in range(7):
 z=-3-k*5.2
 for side in [1]:
  x=side*8.889
  lathe((x,-13.8,z),Y,[(0,.352),(6,.301),(6.14,.383),(6.34,.383),(6.39,.301),(17,.289)],pat,4,12)
for k in range(13):
 x=8.44;y=-3.95;z=-2.56-k*5.21
 for h in [1.1,2.12]:
  bar((x,y+h,z-2.62),(x,y+h,z+2.62),.038,br,4)
  if k%3==1 and h<1.4:fabric((x-.08,y+h,z),Z,-Y,.75,1.2,k,1,14,24)
 box((x,y+1.58,z-2.59),(.119,3.12,.144),pat,4)
 lamp((x+.065,y+2.602,z-2.585),X,Z,.139)
# right-hand tank underneath bridge
panel((4.79,-5.28,-19),X,-Z,9.14,31,tile,1,18,45)
panel((4.79,-5.257,-19),X,-Z,9.14,31,tile,13,30,93)
for x in [.21,9.24]:box((x,-5.153,-19),(.16,.3,31),navy,1)
for z in [-3.5,-34.5]:box((4.73,-5.176,z),(9.35,.22,.14),wall,1)
end()
start('C_valve')
for s in [-1,1]:
 x=s*.979
 bar((x,-4.221,-36.1),(x,-3.046,-36.1),.039,br,4)
 bar((x,-3.087,-36.101),(x,-3.087,-35.89),.043,br,4)
# auxiliary sluice, narrow dripping lip
for z in [-36.772,-37.105]:
 box((-.545,-3.19,z),(1.206,.053,.042),pat,4)
for x in [-1.109,-.017]:box((x,-3.196,-36.957),(.041,.091,.343),pat,4)
for i in range(4):ring((1.209,-3.286+i*.414,-37.216),X,Z,.106,.014,br)

# rack, bypass elbow and pressure gauge
V=A([.498,-3.097,-36.924])
for x in [.498,1.201,1.563]:
 p=A([x,-4.202,-37.22])
 lathe(p,Y,[(0,.147),(.12,.15),(.135,.103),(.65,.087),(.666,.16),(.705,.165),(.723,.133),(.745,.159),(.801,.166),(.823,.1),(.968,.093),(1.08,.144),(1.268,.149),(1.33,.11),(2.54,.093)],pat,4)
 for a in np.arange(8)*pi/4:bolt(p+.803*Y+.134*(X*cos(a)+Z*sin(a)),Y)
 for y in [.932,1.362,2.2]:ring(p+y*Y,X,Z,.089,.014,br)
tube([V+.25*Y-.277*Z,V+1.39*Y-.277*Z,V+1.51*Y-.277*Z+.09*X,V+1.52*Y-.277*Z+.701*X],.093,pat,4,24)
lathe(V,Z,[(-.29,.154),(-.177,.142),(-.155,.171),(-.131,.173),(-.121,.066),(.016,.062)],pat)
p=V+Y*.573+X*.176-.16*Z
lathe(p,Z,[(-.146,.119),(-.062,.124),(-.018,.143),(0,.135)],pat)
bar(p,p+.004*Z,.119,linen,9,48,True)
for i in range(31):
 a=i*.159-.83;v=X*cos(a)+Y*sin(a)
 bar(p+.008*Z+v*(.08 if i%5==0 else .096),p+.008*Z+v*.108,.0026,iron,7,5)
box((-.558,-3.74,-36.974),(1.121,.972,.314),tile,1)
box((-.558,-3.248,-36.954),(1.177,.104,.463),br,4)
for x in np.linspace(-1.138,-.051,15):
 lathe((x,-3.191,-37.044),Y,[(0,.024),(.056,.036),(.097,.018),(2.019,.015),(2.04,.032)],br,4,10)
for s in [-1,1]:box((-.596+s*.578,-2.18,-37.09),(.078,2.19,.145),pat,4)
box((.221,-1.114,-37.28),(3.23,.26,.48),wall,0);lamp((.534,-1.244,-37.26))
panel((1.858,-2.698,-36.9),Z,Y,2.518,3.15,lit,5)
for z in [-37.97,-37.2,-36.43,-35.87]:box((1.79,-2.68,z),(.074,3.15,.066),pat,4)
end()
start('wheel')
ring((0,0,0),X,Y,.327,.029,'bf9959',4,96,20)
for j in range(6):
 a=j*pi/3;u=X*cos(a)+Y*sin(a)
 lathe((0,0,0),u,[(.055,.041),(.079,.035),(.286,.019),(.327,.028)],br,4,16)
lathe((0,0,0),Z,[(-.07,.053),(-.041,.091),(.032,.092),(.048,.079),(.067,.051)],br)
lathe((0,0,0),Z,[(.056,.058),(.084,.055),(.091,.05)],pat,4,6)
ring((0,0,.044),X,Y,.071,.005)
end()
start('needle');bar((0,-.028,0),(0,.087,0),.004,'65271c',2,8);bar((0,0,0),(0,0,.006),.014,pat,4,12,True);end()
start('C_ebb')
for s in [-1,1]:
 for j in range(7):
  z=-40.12-j*5.112
  for x in [-8.17,8.17]:
   if s<0:continue
   box((x,-4.63,z),(.27,1.04,.46),tile,1)
   lathe((x,-4.136,z),Y,[(0,.096),(.15,.099),(.19,.152),(.25,.091),(.28,.06)],br)
   lamp((x,-3.705,z),Y,X,.142)

for i in range(7):
 z=-39.31-i*5.2
 box((-8.851,-.48,z),(.49,9.55,.316),tile,1)
 box((-8.786,4.19,z),(1.83,.467,5.23),wall,0)
 for j in [0,1]:
  box((-8.69,1.03+j*.73,z),(.407,.037,5.13),cr,14)
panel((0,-5.2,-54),X,-Z,18.6,37.2,tile,1,36,68)
for x in [-9.25,9.22]:
 box((x,-4.317,-54),(.2,1.81,37.3),tile,1)
 box((x,-3.39,-54),(.235,.157,37.28),navy,1)
 for z in np.arange(-71,-39,5):ring((x*.99,-4.124,z),Y,Z,.147,.027)
for z in [-72.55,-35.39]:box((0,-4.77,z),(18.62,.86,.213),tile,1)
for j in range(8):
 box((0,-6.81+3.21*j,-73.16),(20,3.24,.42),locker)
 for x in np.arange(-9,9,.806):box((x,-6.81+3.21*j,-72.92),(.745,2.75,.21),tile,2)
 for x in [-8,-4,0,4,8]:
  box((x,-7+3.21*j,-72.42),(.29,3.24,1.82),wall,0)
  box((x,-8.29+3.21*j,-72.04),(4.04,.34,2.64),wall,0)
  lamp((x,-5.911+3.21*j,-71.386),-Z,X,.173)
# rising water stair and return locker to left of fleet
for s in [-1,1]:
 box((-4.94,-3.68,-41.126+1.46*s),(3.39,3.16,.189),tile,1)
 box((-4.94,-3.7,-41.21+1.361*s),(3.41,.149,.045),navy,1)
box((-5.32,-2.193,-41.11),(2.86,.169,3.06),tile,1)
for j in range(3):
 box((-4.48-j*.812,-3.855,-42.747),(.785,2.714,.284),locker)
for z in [-40.17,-41.95]:
 box((-5.63,-3.89,z),(.249,2.64,.74),locker)
 for j in range(6):box((-5.491,-3.26-.067*j,z),(.04,.033,.464),iron,4)
fabric((-5.258,-2.633,-40.71),Z,-Y,.626,2.14,3)
lamp((-4.639,-2.296,-41.15))
panel((-6.579,-3.7,-41.15),-Z,Y,3,2.94,lit,5)
end()
start('C_flood')
panel((0,-5.19,-54),X,-Z,18.47,36.88,tile,13,64,132);end()
start('returnRun')
def ch(q,z):
 a=min(pi,q/1.16);return A([-2.89-1.16*sin(a)+max(0,q-1.16*pi),-5.158+1.16*(1-cos(a)),z])
for j in range(144):
 a=j*.088;b=a+.088
 for h in range(6):
  z=-43.96+h*.216
  quad(ch(a,z),ch(b,z),ch(b,z+.216),ch(a,z+.216),tile,13)
end()
start('valveWater')
panel((-.549,0.,-36.924),X,-Z,1.119,.281,'678875',16,33,10)
end()
start('bubble')
lathe((0,0,0),Y,[(.7*sin(a),cos(a)) for a in np.linspace(-.77,1.557,10)],'a9c5c9',14,14)
end()
np.savez('edit/stage.npz',**groups)
print({k:len(q) for k,q in groups.items()})

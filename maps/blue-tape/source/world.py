"""18 cm / Blue Tape. Outdoor set in metres. Detail units in cm."""
from kit import *
from pathlib import Path
import time
def rot(a,j=1):
 c,s=cos(a),sin(a);v=np.eye(3);k=(j+1)%3;l=(j+2)%3;v[k,k]=v[l,l]=c;v[l,k]=s;v[k,l]=-s;return v
def ball(p,r,t,m=2,k=16,l=10):
 if np.isscalar(r):r=[r]*3
 p=A(p);r=A(r);old=None
 for b in np.linspace(-1.569,1.569,l+1):
  vs=[A([cos(a)*cos(b),sin(b),sin(a)*cos(b)]) for a in np.arange(k)*2*pi/k]
  vv=[p+v*r for v in vs];nn=[unit(v/r) for v in vs]
  if old:
   q,n=old
   for i in range(k):quad(q[i-1],vv[i-1],vv[i],q[i],t,m,[n[i-1],nn[i-1],nn[i],n[i]])
  old=vv,nn
def plank(a,b,w,d,t,m=2,u=Z):
 a=A(a);b=A(b);x=unit(b-a);y=unit(np.cross(u,x));box((a+b)/2,(np.linalg.norm(b-a),w,d),t,m,[x,y,np.cross(x,y)])
def patch(x1,x2,y1,y2,z,t,m):
 a,b,c,d=[A([x,y,z]) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
 quad(a,b,c,d,t,m)
def build():
 trim='e0d5b9';black='292523';dull='59493b';green='77958b';red='64352c'
 start('bungalow')
 # facade built around a real opening
 for side in [-1,1]:
  x=side*1.98
  for j in range(20):
   box((x,.105+j*.19,.016),(2.84,.195,.058),green,2,rot(-.11,0).T)
  box((side*3.34,1.9,-2.7),(.12,3.8,5.4),green,2)
  box((side*3.34,1.9,.05),(.15,3.8,.12),trim)
  box((side*2.18,2.06,.086),(1.32,1.94,.1),black)
  box((side*2.18,2.06,.144),(1.12,1.68,.03),'ffbf6a',5)
  for y in [1.16,2.07,2.96,3.04]:box((side*2.18,y,.196),(1.42,.081,.128),trim)
  for a in [-.62,.62,0]:box((side*2.18+a,2.06,.19),(.025 if not a else .105,1.82,.103),trim if a else dull)
  box((side*2.18,1.09,.18),(1.52,.089,.31),trim)
  box((side*.59,1.63,.076),(.125,2.43,.16),trim)
  for z in [1.52,.25]:
   for h,w in [(.53,.235),(.74,.189),(1.96,.117),(3.08,.179),(3.159,.216)]:
    box((side*1.05,h,z),(w,2.33 if h==1.96 else .123,w),trim)
  for h in [.68,1.4]:box((side*1.05,h,.89),(.115,.077,1.25),trim)
  for u in range(9):box((side*1.05,1.04,.32+u*.14),(.054,.71,.054),trim)
  for z in [-2.37,.1]:
   plank((0,5.92,z),(side*3.76,3.69,z),.185,5.84 if z<0 else .23,red if z<0 else trim,3 if z<0 else 2)
   if z>=0:plank((0,5.98,.5),(side*3.76,3.75,.5),.188,.155,trim)
  plank((0,3.91,1),(side*1.45,3.27,1),.165,2,red,3)
  plank((0,3.91,2),(side*1.45,3.27,2),.156,.114,trim)
  box((side*3.53,3.61,-2.3),(.18,.13,6.12),dull,4)
  bar((side*3.21,3.57,.184),(side*3.21,.07,.184),.052,dull)
  for j in range(3):box((side*3.21,.16+j*1.6,.19),(.18,.041,.12),black)
  box((side*2, .2,.086),(2.91,.38,.12),'777368',1)
 box((0,1.91,-5.39),(6.74,3.84,.1),green)
 box((0,.21,-1.91),(6.91,.42,7.32),'65605a',1)
 box((0,.423,-1.91),(6.9,.135,7.42),dull)
 box((0,3.75,-2.7),(6.8,.15,5.4),dull)
 for i in range(11):
  box((0,3.84+i*.18,0),(6.73-i*.598,.188,.11),green)
 box((0,4.44,.091),(.86,.57,.08),trim)
 for j in range(6):box((0,4.24+j*.077,.15),(.68,.034,.065),black)
 box((0,3.17,.02),(1.21,1.25,.14),green)
 box((0,2.874,.1),(1.39,.18,.14),trim)
 box((0,3.22,.95),(2.65,.13,1.87),trim)
 for j in range(3):box((0,.086+j*.154,2.53-.3*j),(1.88,.16,.324),'999282',1)
 box((0,2,-5.21),(1.61,2.31,.14),'ffb559',5)
 bar((0,3.2,.9),(0,2.88,.9),.037,black)
 ball((0,2.84,.9),(.103,.153,.103),'ffb35a',6)
 end()
 start('door')
 box((0,1.143,0),(1.087,2.285,.075),dull)
 for x in [-.249,.249]:
  for y in [.49,1.35,1.98]:box((x,y,.044),(.398,.66 if y<1.9 else .4,.055),'846346')
 ball((.404,1,.13),.058,'e2ad64',4);end()
 start('post')
 for h,r,w in [(.21,.135,.42),(.496,.095,.165),(2.6,.054,4.3),(4.62,.083,.18)]:
  bar((0,h-w/2,0),(0,h+w/2,0),r,'352f2b',4,10,True)
 tube([(1.12-1.12*cos(a),4.65+1.12*sin(a),0) for a in np.linspace(0,1.98,13)],.043,'423b33',4,8)
 tube([(1.56,5.75,0),(1.56,5.58,0),(1.56,5.5,0),(1.56,5.42,0)],[.065,.15,.311,.334],'493d32',4,16)
 ball((1.56,5.423,0),(.246,.127,.246),'ffab45',7,16,6);end()
 start('tele')
 bar((0,0,0),(0,8.5,0),.113,dull,2,8)
 for y in [7.44,8.1]:
  box((0,y,0),(2.1,.12,.14),dull)
  for x in [-.93,-.44,.45,.93]:bar((x,y,0),(x,y+.226,0),.065,black,4,6)
 for x in [-.93,-.44,.45,.93]:
  tube([(x,8.24-1.42*sin(a*pi),a*16) for a in np.linspace(0,1,12)],.014,'171515',4,4)
 end()
 start('side')
 box((4.25,.005,0),(8.5,.216,8),'53613c',8)
 box((.91,.074,0),(1.76,.107,8),'95897d',1)
 for j in range(4):
  box((.91,.13,-3+j*2),(1.74,.046,1.985),'ada294',1)
  box((.086,.094,-3+j*2),(.171,.19,1.989),'a69e92',1)
 box((3.85,.117,0),(4.082,.042,1.67),'b3a899',1)
 for z in [-3.66,3.66]:
  for i in range(27):
   x=2.1+i*.17
   box((x,.8,z),(.158,U(1.19,1.4),.05),dull)
  for y in [.53,1.2]:box((4.34,y,z), (4.7,.086,.106),dull)
 # tuft clusters
 for j in range(245):
  p=A([U(1.8,5.6),.11,U(-4,4)])
  if abs(p[2])<.86:continue
  q=p+Y*U(.05,.26)+X*U(-.073,.062);w=Z*.018
  quad(p-w,p+w,q+w*.14,q-w*.14,'637335',8)
 end()
 start('road')
 box((0,-.065,0),(8,.13,4),'48433e',0)
 box((0,-.144,0),(7.999,.034,4),'d69e26',13)
 end()
 start('stripe');box((0,.003,0),(.198,.006,4),'e2ad28',9);end()
 start('crossing')
 for x in range(-5,6):
  if x:box((x*.644,.003,0),(.34,.005,2.75),'e3dfd0',1)
 end()
 start('chain')
 for i in [-2,2]:bar((i,0,0),(i,2.25,0),.04,dull)
 for h in [.12,2.11]:bar((-2,h,0),(2,h,0),.039,dull)
 for s in [-1,1]:
  for x in np.arange(-4,2,.154):
   a=max(x,-2);b=min(x+2,2)
   if b-a>.005:bar((s*a,a-x+.12,0),(s*b,b-x+.12,0),.0052,'5d5749',4,4)
 end()
 start('swing')
 for x in [-2.35,2.35]:
  for z in [-1.35,1.35]:bar((x,0,z),(x,2.96,0),.053,'9f492b')
 bar((-2.4,2.96,0),(2.4,2.96,0),.061,dull)
 for x in [-1.36,0,1.36]:
  for a in [-.28,.28]:bar((x+a,2.96,0),(x+a,.54,0),.012,steel)
  box((x,.52,0),(.62,.058,.25),black)
 end()
 start('school')
 box((0,-.123,-90.5),(64,.246,53),'884334',10)
 for x in [-1,1]:
  for j in range(8):copy('chain',(x*(3.5+j*4),0,-64))
  for j in range(13):copy('chain',(x*24,0,-66-j*4),M=rot(pi/2))
  for j in range(5):copy('chain',(x*(5.6+j*4),0,-115))
  copy('swing',(x*9,0,-82),M=rot(x*.64))
  copy('swing',(x*11,0,-86),M=rot(x*.64))
  for z in [-66,-79,-93,-105,-114]:copy('post',(x*5,0,z),( -x,1,1))
  for i in range(3):
   copy('bungalow',(x*26,.02,-74-i*13),M=rot(-x*pi/2))
 for z in [-87,-104]:
  bar((-13,0,z),(-13,4,z),.113,dull)
  box((-12.65,3.48,z),(.1,1.13,1.92),cream)
  tube([(-12.29+.263*cos(a),3.1,z+.263*sin(a)) for a in np.linspace(0,2*pi,23)],.027,red)
 for i in range(170):
  a=i*.109;b=(i+1)*.109;u=4.45*sin(a);v=4.45*sin(b)
  plank((u,.004,-65-i*.302),(v,.004,-65-(i+1)*.302),.129,.008,'d8a225',2,Y)
 end()
 start('rubber');ball((0,0,0),1,'bb2820',11,64,40);end()
 start('bead');ball((0,0,0),1,'b9d5e3',12,16,10);end()
 start('tree')
 def twig(p,d,w,j):
  q=p+d
  tube([p,q],[w,w*.66],'322820',2,5)
  if j:
   for a in range(3 if j>2 else 2):
    u=unit(d+np.array([U(-1,1),U(-.3,.7),U(-1,1)])*np.linalg.norm(d)*.94)
    twig(q,u*np.linalg.norm(d)*U(.49,.9),w*.56,j-1)
 twig(A([0.,0,0]),Y*3.6,.26,6)
 end()
 # case and measuring equipment, centimetres
 start('case')
 def roundbox(w,h,r,z,d,colr,m,x=0,y=-1.12):
  pp=[];nn=[]
  for a in range(4):
   for b in np.linspace(a*pi/2,(a+1)*pi/2,12):
    n=X*cos(b)+Y*sin(b);nn.append(n)
    pp.append(A([w-r if a in [0,3] else r,h-r if a<2 else r,0])+n*r+X*x+Y*y)
  for s in [-1,1]:
   rows=[]
   for ang in np.linspace(0,pi/2,5):
    v=[];n=[]
    for a,b in zip(pp,nn):
     v.append(a+Z*(z+s*(d/2-.097+.097*sin(ang)))+b*.097*(cos(ang)-1));n.append(b*cos(ang)+Z*s*sin(ang))
    rows.append((v,n))
   if s==-1:mid=rows[0]
   else:rows.insert(0,mid)
   for (q,u),(v,n) in zip(rows,rows[1:]):
    for j in range(len(v)):quad(q[j-1],q[j],v[j],v[j-1],colr,m,[u[j-1],u[j],n[j],n[j-1]])
   for j in range(len(v)):
    center=A([w/2+x,y+h/2,z+s*d/2])
    quad(center,v[j-1],v[j],center,colr,m,[Z*s]*4)
 roundbox(7.8,7.21,1.04,0,4.15,'201e1c',14,.1)
 for side in [-1,1]:
  roundbox(6.5,5.67,1.46,side*2.09,.26,'d48a16',14,.93,-.255)
  for x in [.83,7.17]:
   for y in [-.3,5.21]:
    bar((x,y,side*2),(x,y,side*2.2),.202,'897158',4,16,True)
    for a in [.38,1.95]:box((x,y,side*2.21),(.26,.054,.018),black,14,rot(a,2).T)
 for y in [-.78,.835]:
  box((.224,y,0),(.351,.626,3.64),'26221f',14)
  box((.236,y,1.897),(.335,.614,.193),'3e3733',14)
 box((.164,0,1.862),(.382,1.932,.315),'302b29',14)
 for z in [-1.76,1.76]:
  box((-.028,0,z),(.24,1.168,.164),'75614b',4)
 for y in [-.41,.41]:
  box((.04,y,0),(.3,.28,3.32),'b6ac9a',4)
  bar((-.116,y,-1.67),(-.116,y,1.67),.127,'beb6aa',4,16)
 for z in [-1.64,1.64]:box((.02,0,z),(.29,.9,.21),'ab9279',4)
 for i in range(14):box((.41+i*.47,6.085,0),(.128,.124,3.52),black,14)
 end()
 start('lock')
 box((1.94,6.25,0),(1.87,.47,2.36),'bd7d19',14)
 for i in range(9):box((1.19+i*.188,6.51,0),(.089,.069,2.3),dull,14)
 end()
 start('blade')
 # many sections for tension waves
 for j in range(220):
  x=-110+.5*j
  for k in range(8):
   def p(u,v): return A([u,.052*(v-4)**2/16,(v-4)*.313])
   quad(p(x,k),p(x,k+1),p(x+.5,k+1),p(x+.5,k),'ffbe22',15)
 end()
 start('hook')
 box((0,-.13,.033),(1.87,2.64,.109),'b1a392',4)
 box((0,1.18,-.448),(2.41,.16,1.16),'c5af97',4)
 for y in [.69,-.14,-.95]:
  ball((0,y,.145),(.263,.263,.119),'938671',4)
 end()
 for side in [-1,1]:
  start('blue'+str(side))
  for j in range(24):
   def v(i,a):
    x=(.152*sin(i*1.37)+.115*sin(i*.42)+.019*side) if a==0 else side*(2.81+.088*sin(i*7.35))
    return A([x,(i-12)*.083,.003*sin(i)+.16*(abs(x)/2.8)**6+.075*(1-a)*sin(pi*i/24)])
   quad(v(j,0),v(j,1),v(j+1,1),v(j+1,0),'1b52a4',16,[Z]*4)
  end()
 for name,m in [('in',17),('out',2)]:
  start(name)
  # two halves of the same wall can pull apart
  if m==17:box((-25,0,-3.6),(50.05,260,2),'ecdbbc',m)
  else:
   for j in range(-9,10):box((-25,j*13,-3.8),(50.05,13.21,2),'8ea89d',2,rot(-.081,0).T)
  box((-52.8,0,-2),(5.6,250,3),'dfd6bc',2)
  for k in range(3):box((-55.5-k*.76,0,-2+k*.411),(1.28,250,3.5),trim,2)
  box((-86,0,-6.2),(60,159,1),'506174',18)
  for h in [-8,37,82]:box((-83,h,-4.11),(54,2.16,2.83),trim,2)
  for x in [-75,-93]:box((x,32,-4),(1.45,99,2.72),trim)
  box((-84,-9.3,0),(68,3,13.3),trim,2)
  end()
 start('jamb')
 box((0,0,-2),(12.6,130,3),'e4d3b1',2)
 for x in [-6.41,-7.68,-8.51,6.46]:box((x,0,-1.88+U(0,.7)),(1.22,130,3.53),trim,2)
 box((-36,0,-5),(55,123,4),'e0ccab',17)
 for h in [-25,-21,-19,-15.5,-10.5,-8,-3,0]:
  for j in range(3):
   box((U(-3,-1),h+U(-.056,.056),-.485),(U(3.01,6.6),.049,.065),'484035',19,rot(U(-.016,.016),2).T)
 end()
 start('frame')
 box((0,0,-2),(12.6,130,3),'e4d3b1',2)
 for x in [-6.41,-7.68,-8.51,6.46]:box((x,0,-1.88+U(0,.7)),(1.22,130,3.53),trim,2)
 end()
 start('sill');box((0,-1.75,0),(52,1.24,16),'666356',2);end()
 start('horizon');box((0,-.27,-102),(143,.438,104),'664936',1);end()
 start('ridges')
 for j in range(128):
  for i in range(16):
   def q(x,z):return A([(x-64)*.063,-.001,-z*.25])
   quad(q(j,i),q(j+1,i),q(j+1,i+1),q(j,i+1),'685a50',0,[Y]*4)
 end()
 start('room')
 box((0,-82,-210),(600,1,463),'88512b',19)
 for k in range(30):
  box((k*12,-81.48,-140),(11.96,.61,329),'724433' if k%2 else '896543',19)
 box((163,38,-107),(8,293,423),trim,17)
 box((76,15,-145),(142,212,11),trim,17)
 box((59,18,-131),(83,153,11),'55779b',18)
 for x in [15,56,99]:
  box((x,18,-123),(4.21,154,8),trim,2)
 for y in [-58,-14,33,91]:
  box((56,y,-122),(87,4.12,11),trim,2)
 box((57,-61,-117),(99,5,21),trim,2)
 box((67,-75,-127),(146,11,9),trim,2)
 box((86,65,-120),(20.4,19.1,18),'925531',2)
 ball((88,32,-108),(4.8,6,4.8),'ffad54',6)
 bar((88,85,-108),(88,32,-108),.88,black)
 box((42,-37,-127),(36.5,37,2.1),'fea54f',5)
 box((4,18,-310),(322,231,7),'c0965c',17)
 box((18,12,-302),(101,120,5),'7191b6',18)
 for x in [-30,20,69]:box((x,14,-298),(4,131,4),trim,2)
 for h in [-44,22,68]:box((18,h,-297),(106,5,5),trim,2)
 end()
 start('paper')
 # curled edge on the passage
 for s in [-1,1]:
  for j in range(60):
   def wr(i,f):
    h=i*.52-6
    return A([s*((1-f)*18+f*(2.16+1.2*sin(h*.33)+.28*sin(h*3.7)+.154*sin(i*2.4))),h,.168+f*f*f*(1+.88*sin(h*.8))])
   for l in range(5):quad(wr(j,l/5),wr(j,(l+1)/5),wr(j+1,(l+1)/5),wr(j+1,l/5),'eed9b7',17)
 end()
 start('landing');box((0,-.213,8.1),(30,.388,16.22),'754931',2);end()
 start('threshold')
 for s in [-1,1]:
  box((s*7.3,3.6,14),(6.3,12,28),'7e6849',2)
  for j in range(8):
   box((s*4.13,3.41,j*4),(.54,8.63,.69),'5b432b',2)
  box((s*9.5,4,27.9),(10.65,12,.42),'9c8369',2)
 box((0,8,14),(15,1,28),'60452c',2)
 box((0,-.16,14),(16,.32,28),'555043',0)
 end()
 print([(n,len(v)*2) for n,v in groups.items()])
 np.savez('edit/set.npz',**groups)
if __name__=='__main__':build()

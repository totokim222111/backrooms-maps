"""The Deep End. X is transverse, s is distance along the loop. The same
transform is used by the camera, render meshes, colliders and game walker."""
from kit import *
import json
R=14.;D=32.;half=64+pi*R;loop=half*2
def bend(s):
 s=A(s);a=np.clip((s-D)/R,0,pi)+np.clip((s-half-D)/R,0,pi)
 z=np.where(s<D,-s,np.where(s<D+pi*R,-D-R*np.sin(a),np.where(s<D+half,s-half,D-R*np.sin(a))))
 return a,z
def place(x,s,h):
 a,z=bend(s);return np.stack(np.broadcast_arrays(x,R+(h-R)*np.cos(a),z+h*np.sin(a)),-1)
def warp(q):
 x,h,s=q[:,:,0],q[:,:,1],-q[:,:,2];a,z=bend(s);y,w=q[:,:,4].copy(),q[:,:,5].copy()
 q[:,:,:3]=place(x,s,h);q[:,:,4]=y*np.cos(a)-w*np.sin(a);q[:,:,5]=y*np.sin(a)+w*np.cos(a);return q
bulbs=[];coll=[]
def rect(x,s,h,w,d,v,c,m=0,solid=False):
 box((x,h,-s),(w,v,d),c,m)
 if solid: coll.append([x,s,h,w,d,v])
def span(x,y,a,b,h,c,m=0,lo=0,solid=True):
 rect((x+y)/2,(a+b)/2,(lo+h)/2,y-x,b-a,h-lo,c,m,solid)
def lamp(x,s,h=2.86,l=1.22,flip=False,kind=0):
 w,d=(l,.34) if flip else (.34,l)
 rect(x,s,h+.055,w+.07,d+.07,.095,'686557',2)
 rect(x,s,h,w,d,.052,'f6f4d9' if kind!=2 else 'ffbd6b',6 if kind else 2)
 if kind:
  bulbs.append((x,s,h-.1,kind))
 for i in [-.42,.42]:rect(x if not flip else x+l*i,s+l*i if not flip else s,h-.03,.38 if not flip else .014,.38 if flip else .014,.026,'797263',4)
def pipe(x,s1,s2,h,r=.04,c='afb4a5'):
 bar((x,h,-s1),(x,h,-s2),r,c,2,10)
 for s in np.arange(s1+.23,s2,2.24):bar((x,h,-s),(x,h,-s-.086),r*1.32,'635948',4,10)
def tiled(x,y,a,b,h):
 span(x,y,a,b,0,'979583',1,-.26,False)
 span(x,y,a,b,h+.27,'cbc5b0',0,h,False)
def pillar(x,s,h=3):
 rect(x,s,h/2,.48,.48,h,'d5c996',0,True);rect(x,s,.33,.53,.53,.66,'66958b',3)
def vent(x,s,h):
 rect(x,s,h,.1,1.23,.56,'464840',7)
 for j in range(12):rect(x+.061,s,h-.25+j*.045,.072,1.18,.019,'a4aa99',2)
def turn(a):return A([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
start('seat')
# one moulded orange waiting chair, chrome tubular legs with rubber feet
for sx in [-.219,.219]:
 tube([(sx,.014,.235),(sx,.425,.166),(sx,.421,-.171),(sx,.015,-.246)],.015,steel,4,10)
 for z in [-.24,.23]:bar((sx,0,z),(sx,.048,z),.022,dark,7)
for j in range(20):
 z=.225-j*.021
 rect(0,-z,.442+.028*(z/.225)**2,.465,.022,.034,'df4c0e',2)
tube([(-.189,.41,-.16),(-.189,.78,-.26),(.189,.78,-.26),(.189,.41,-.16)],.014,steel,4,10)
for j in range(12):
 rect(0,.235+j*.006,.586+j*.021,.48,.045,.022,'e85711',2)
end()
start('room')
# lobby and blind turns
span(-16,-5,-32,-13,0,'c6a26a',15,-.24,False)
span(-16,-5,-32,-13,3.1,'cfcebc',14,2.94,False)
for x in [-16,-5]:span(x-.1,x+.1,-32,-13,2.96,'e3c270',16)
for x,y,a,b in [(-12.8,-5,-31.98,-31.8),(-12.9,-12.68,-32,-26),(-11.2,-11,-28,-21),(-16,-14,-25.9,-25.7),(-12.7,-11,-26,-25.8),(-11,-7.3,-21.2,-21),(-9.8,-9.6,-18.4,-13),(-16,-12.8,-17.8,-17.58),(-16,-8.3,-13.2,-13),(-6.65,-5,-13.2,-13)]:
 span(x,y,a,b,2.95,'ddbc72',16)
 rect((x+y)*.5,(a+b)*.5,.071,y-x+.055,b-a+.055,.14,'6e5636',2)
for x in np.arange(-15.9,-4.98,.61):rect(x,-22.5,2.927,.023,19,.027,'9e9983',2)
for s in np.arange(-32,-13,.61):rect(-10.5,s,2.927,11,.022,.027,'a39678',2)
for i,(x,s) in enumerate([(-14.36,-29.25),(-14.36,-24.37),(-12,-19.49),(-10.14,-23.15),(-8.28,-19.49),(-7.74,-15.83),(-6.41,-26.81)]):lamp(x,s,2.864,1.14,False,1 if i!=3 else 0)
for j in range(3):copy('seat',(-15.49,0,28.44-j*.62),M=turn(1.57))
for j in range(3):copy('seat',(-13.7+j*.64,0,17.03),M=turn(0))
for s in [-29,-23,-16]:vent(-15.847,s,.47)
for x in [-8.31,-6.63]:rect(x,-13.12,1.2,.14,.34,2.4,'32635c',2)
span(-8.32,-6.63,-13.24,-12.97,2.97,'286158',2,2.32)
# wired window in an open steel door
u=A([-.36,0,-.933]);v=np.cross(u,Y)
for xx,yy,w,h,c,m in [(0,.58,1.48,1.16,teal,2),(0,2.135,1.48,.298,teal,2),(-.57,1.57,.34,.84,teal,2),(.57,1.57,.34,.84,teal,2),(0,1.57,.81,.85,'718479',5)]:
 box(A([-8.3,yy,13])+u*(xx+.74),(w,h,.073),c,m,[u,Y,v])
for j in range(13):
 box(A([-8.3,1.57,13])+u*(.35+j*.065)+v*.04,(.004,.84,.005),dark,4,[u,Y,v])
end()
start('locker')
rect(0,0,1,.49,.57,1.94,'304039',2)
for k in [0,1]:
 h=.56+k*.949
 rect(0,-.294,h,.475,.032,.931,'668877',2)
 for i in range(6):rect(0,-.312,h+.189+.034*i,.247,.017,.012,'253e37',7)
 rect(-.158,-.316,h-.052,.066,.028,.161,'aeaf98',4)
 bar((-.156,h-.02,.308),(-.156,h-.02,.353),.021,dark,4,10,True)
 rect(0,-.32,h+.402,.099,.018,.038,'c3c1a5',2)
end()
start('baths')
tiled(-16,-5,-13,5,3.4)
for x in [-16,-5]:
 span(x-.12,x+.12,-13,5 if x==-16 else .8,3.4,'b3d2c3',3)
 if x==-5:span(-5.12,-4.88,3.4,5,3.4,'bad2ba',3)
span(-5.12,-4.88,.8,3.4,3.4,'9fae9d',0,2.3)
span(-16,-5,4.88,5.04,3.4,'c3d2be',3)
for x,a,b,sg in [(-15.5,-12,4,1),(-10.52,-12,-5,-1),(-9.89,-12,-5,1),(-8,-2.4,.3,-1),(-5.5,-11,-4,-1)]:
 for s in np.arange(a,b-.25,.51):copy('locker',(x,0,-s),M=turn(sg*pi*.5))
 coll.append([x,(a+b)*.5,1,.65,b-a+.4,2])
for x,s in [(-8.62,-8.8),(-12.36,-5.86),(-12.36,1.12)]:
 for z in [-.86,.86]:
  for dx in [-.18,.18]:rect(x+dx,s+z,.224,.044,.04,.435,steel,4)
 for i in range(5):rect(x-.225+.112*i,s,.46,.098,2.28,.063,'a5683b',17)
 coll.append([x,s,.23,.56,2.32,.46])
for x in [-15.4,-15,-7.8,-6.7,-6.46]:pipe(x,-13,5,3.08,.054 if x!=-6.7 else .106)
for x in [-13,-7.52]:
 for j,s in enumerate([-10.6,-6.5,-2.4,2.32]):lamp(x,s,2.94,1.55,True,1 if j!=2 else 0)
for s in [-12,-8.5,-4.5,-.5,3.6]:
 rect(-10.5,s,3.23,11,.18,.32,'b5ac99')
for k in range(16):rect(-6.38+k*.061,2.1,.012,.031,2.52,.023,'4a544d',4)
end()

start('evidence')
# tipped chair, scuffed folding sign
copy('seat',(0,.245,0),M=turn(-.52)@np.array([[0,-1,0],[1,0,0],[0,0,1]]))
for sign in [-1,1]:
 x=-1.2;yy=unit(Y+Z*.235*sign)
 box((x,.4,-.32-sign*.1),(.42,.81,.032),'fcaf08',2,[X,yy,np.cross(X,yy)])
 for dx in [-.18,.18]:box((x+dx,.4,-.32-sign*.1),(.042,.835,.052),'ffcb0e',2,[X,yy,np.cross(X,yy)])
 for h,w in [(.58,.29),(.27,.23),(.23,.2),(.19,.18)]:box((x,h,-.32-sign*((.8-h)*.235+.021)),(w,.021,.014),dark,7,[X,yy,np.cross(X,yy)])
 tube([(x-.12,.325,-.32-sign*.14),(x,.53,-.32-sign*.09),(x+.12,.325,-.32-sign*.14),(x-.12,.325,-.32-sign*.14)],.009,dark,7,6)
bar((-1.42,.813,-.32),(-.98,.813,-.32),.03,'ffc029')
end()
start('office')
# cabinets, stacks of folders and fire hose spool
for x,s in [(-13.4,-27),(-15.43,-20),(-15.43,-19.38),(-9.2,-17.3),(-5.62,-15.2)]:
 rect(x,s,.668,.56,.61,1.335,'4b4b3b',2,True)
 for j in range(4):
  rect(x,s+.321,.187+.319*j,.545,.036,.301,'827960',2)
  rect(x,s+.356,.23+.319*j,.15,.016,.061,'c5b696',4)
  rect(x,s+.368,.16+.319*j,.117,.04,.02,'554c41',4)
 for j in range(rng.randint(2,7)):box((x+U(-.024,.024),1.35+j*.031,-s+U(-.04,.04)),(.28,.03,.4),rng.choice(['b9a673','d6c698','877052']),11,turn(U(-.13,.14)).T)
x=-9.4;s=-14.63
bar((x,0,-s),(x,1.5,-s),.049,'984228')
for y in [.18,1.11]:bar((x,y,-s),(x,y+.062,-s),.064,dark,4)
for i in range(5):bar((x+i*.04,1.45,-s),(x+(i+1)*.04,1.45,-s),.39 if i in (0,4) else .35,'9c3721' if i in (0,4) else '69402b',2,32,True)
bar((x+.2,1.45,-s),(x+.24,1.45,-s),.099,'c2b999',4,16,True)
end()
start('arcade')
# open air dry basin x[-1,9.8]
def court(o,wet):
 for a,b,c,d in [(-4.87,-1,-14,14),(9.8,16,-14,14),(-4.87,16,-32,-14),(-4.87,16,14,32)]:
  span(a,b,o+c,o+d,0,'c6b99f',1,-.32,False)
 span(-1,9.8,o-14,o+14,-1.85,'84b9b6',3,-2.16,False)
 for i in [-1,1]:
  x=4.4+5.4*i
  rect(x+.12*i,o,-.97,.24,28,1.82,'84c0be',3)
  rect(4.4,o+14.12*i,-.97,10.8,.24,1.82,'84c0be',3)
  for j in range(56):rect(x+.105*i,o-13.75+j*.5,-.048,.31,.495,.159,'dbcaaf',2)
  for j in range(22):rect(-.76+j*.491,o+14.1*i,-.048,.486,.31,.159,'dbcaaf',2)
  for k in [-1,1]:copy('ladder',(4.4,0,-o+k*8.6),(i,1,1))
  for j in range(10):rect(4.4,o+i*(13.84-.32*j),-.925-.0925*j,3.25,.32,1.85-.185*j,'84b9b6',3)
 for x in [.8,3.2,5.6,8.]:
  rect(x,o,-1.844,.183,21,.008,'244449',3)
  for k in [-1,1]:rect(x,o+10.5*k,-1.841,1.1,.15,.009,'244449',3)
 for j in range(16):
  z=-o-30+4*j
  for t in range(2):
   copy('bay',(4,3.2*t,z))
   if t:copy('fence',(4,3.2*t,z))
  if j%3==0:copy('palm',(12.2,0,z))
  if j%3==1:copy('chair',(11.64,0,z),M=turn(-pi/2))
  pillar(13.48,-z,3.1)
 for j in range(200):
  x=U(-.88,9.68);p=A([x,-1.835,-o+U(-10,10)]);a=U(0,6.28);u=A([cos(a),0,sin(a)])*U(.02,.105);v=np.cross(u,Y)*.34
  quad(p-u,p+v,p+u,p-v,rng.choice(['82542b','71512d','94662b']),9)
court(0,False);court(half,True)
copy('evidence',(-1.94,0,-5.3))
coll.append([-2.49,5.3,.31,1.83,.9,.63])
# low overhang controls the first view of the court
span(-16,-4.87,5,32,0,'c8bba2',1,-.3,False)
span(-4.86,-3.85,-13,31,3.15,'baaa85',0,2.8,False)
span(-16,-4.87,5,31,3.15,"bda988",0,2.8,False)

span(-16,-15.8,5,31,3,'e4ad46')
for i in range(11):
 s=-11.7+i*4.
 pillar(-2.48,s,2.83)
 rect(-2.48,s,1.44,.51,.51,2.82,'d9aa59',0)
 if s>6:
  pillar(-12.62,s)
  lamp(-8,s,2.72,1.45,True,2 if i%3 else 0)
for i in range(8):
 s=6+i*3.34
 rect(-12.55,s,1.5,.25,3.18,3,'c0a97a',0,True)
 rect(-12.35,s,1.055,.14,1.06,2.11,'34665d',2)
 vent(-12.43,s+1,.49)
for s in [6.8,11.7,15.65,20.5,24.1]:
 for x in [-11.3,-10.55]:copy('seat',(x,0,-s),M=turn(1.7))
# snow fence and gate
for a in [-.72,3.85]:
 for k in range(10):bar((-4.72,0,-a-k*.123),(-4.72,2.5,-a-k*.123),.021,'515744',4,6)
 for y in [.17,1.14,2.41]:rect(-4.72,a+.56,y,.075,1.29,.11,'576050',2)
end()
# Maintenance turn, built section by section. No portals or camera cuts
start('turn')
for k in range(56):
 s=32+(k+.5)*pi*R/56;bay=k//4
 span(-11,-4,s-pi*R/112,s+pi*R/112,0,'8b8271',1,-.26,False)
 for x in [-10.9,-4.11]:
  rect(x,s,.46 if x>-5 else 1.53,.22,pi*R/56,.92 if x>-5 else 3.06,'9e957f',0,True)
 if k not in range(21,36):
  rect(-7.5,s,3.04,7,pi*R/56,.25,'978974',0)
  for x in [-10.32,-9.97,-9.65]:
   pipe(x,s-pi*R/112,s+pi*R/112,2.54,.14 if x<-10.2 else .078,'41888a')
  if k%4==2:lamp(-8,s,2.794,1.32,True,(1 if k%12==2 else 2))
  if k not in [6,16,41,49]:
   for j in range(13):
    a=.49+U(-.035,.035)
    box((-4.13,1.01+j*.15,-s),(.24,.038,pi*R/56),'aeb4a8',4,[(cos(a),sin(a),0),(-sin(a),cos(a),0),Z])
  if k%2==0:rect(-4.15,s-.403,1.91,.18,.081,2.06,'666050',4)
 else:
  rect(-4.11,s,1.05,.069,.819,.07,cream,4)
  rect(-4.11,s,.96,.05,.066,.2,dark,4)
end()
start('terrace')
span(-16,-4.87,half-32,half+32,0,'a0947c',1,-.25,False)
for i in range(16):
 s=half-30+i*4
 for j in [0,1]:
  copy('bay',(-4,3.2*j,-s),(-1,1,1))
  if j:copy('fence',(-4,3.2*j,-s),(-1,1,1))
 if i in [2,6,9,12]:copy('palm',(-10.2,0,-s))
 if i%3==0:copy('chair',(-8.93,0,-s),M=turn(1.56))
for i in [-1,1]:
 for j in range(8):
  x=-14+4*j
  if not (i==1 and j<=1 or i==-1 and j in [1,2]):copy('fence',(x,0,-half-31.8*i+9.5),M=turn(pi/2))
# last stretch narrows down into the same carpeted building
for k in range(57):
 s=half+32+(k+.5)*pi*R/57
 rect(-13.42,s,-.135,5.2,pi*R/57,.27,'ac8a58',15)
 rect(-13.42,s,2.85,5.2,pi*R/57,.18,'c9ba9b',14)
 for x in [-15.99,-10.92]:rect(x,s,1.4,.22,pi*R/57,2.8,'e8c987',16,True)
 if k%6==0:lamp(-13.43,s,2.65,1.32,True,1 if k%12 else 2)
end()
start('fixtures')
# intake desk, old blinds, paperwork
for s in [-28.7,-22.3]:
 x=-6.02
 rect(x,s,.79,1.31,2.43,.074,'785037',17,True)
 for dx in [-.57,.57]:
  for ds in [-1.11,1.11]:rect(x+dx,s+ds,.38,.047,.047,.759,'6d6755',4)
 rect(x,s,.97,.51,.53,.33,'cfb491',2)
 rect(x-.258,s,.98,.027,.43,.24,'222524',5)
 for j in range(6):rect(x,s+.74,.834+j*.031,.36,.37,.036,'af9768',11)
# small white pair of sliders, forgotten
for x,s,rot in [(-8.31,-7.34,-.32),(-8.57,-7.22,-.12),(-9.12,-3.26,.76)]:
 def sl(u,h,v):return A([x,h,-s])+turn(rot)@A([u,0,v])
 for j in range(16):
  a=j*pi/8;aa=(j+1)*pi/8
  quad(sl(.047*cos(a),.023,.139*sin(a)),sl(.047*cos(aa),.023,.139*sin(aa)),sl(.047*cos(aa),0,.139*sin(aa)),sl(.047*cos(a),0,.139*sin(a)),'cfcdac')
 for j in range(10):
  t=(j-4.5)/5
  box(sl(0,.017,t*.127),(.101*sqrt(1.-t*t),.024,.029),'e3dcbd',2,turn(rot).T)
 tube([sl(.045*cos(a),.018+.053*sin(a),-.05) for a in np.linspace(0,pi,13)],.017,'ece7ce',11,8)
# damp towels on hooks, dropped folds, steam pipe
for j,z in enumerate([-7.,-5.2,-3.45,-1.47]):
 x=-5.73
 bar((x+.61,1.77,-z),(x+.36,1.77,-z),.029,steel,4,10,True)
 for k in range(24):
  for l in range(16):
   def pt(i,f):
    a=i/24;v=f/16
    return A([x+.296+.041*cos(a*34-1.4*v)+.038*sin(v*4.),1.806-v*(.92+.067*sin(a*7)),-z+(a-.5)*(.25+.23*v)])
   quad(pt(k,l),pt(k+1,l),pt(k+1,l+1),pt(k,l+1),'88ac9c' if l in (12,14) else 'e7d5ad',11)
# sidelights to the plunge hall, frosted glass
for s in [-9.,-6.,-3.,0.]:
 rect(-15.84,s,2.53,.103,2.62,1.06,'65635b',2)
 for j in [-1,0,1]:rect(-15.77,s+j*.84,2.53,.045,.771,.94,'e3e0c1',6)
# guard's tower, ladder and sun-bleached canvas
for x in [-3.47,-2.56]:
 bar((x,0,-10.56),(x,2.09,-11.72),.029,steel,4,10)
 bar((x,0,-12.31),(x,2.09,-11.72),.029,steel,4,10)
 tube([(x,1.88,-11.61),(x,2.38,-11.65),(x,2.43,-12.12),(x,1.95,-12.2)],.028,steel,4,10)
for j in range(7):rect(-3.015,10.65+j*.158,.18+.264*j,.96,.144,.038,'c9bda2',4)
rect(-3.,11.94,2.,1.,.73,.086,cream,2)
copy('seat',(-3.,2.05,-11.96),M=turn(1.21))
coll.append([-3.,11.48,1.08,1.,1.89,2.16])
# continuous supporting fascia below the canopy and stepped soffit
for j in range(11):
 s=-11.7+j*4
 rect(-3.59,s,2.715,2.56,.27,.244,'bcac83')
 if j!=4:rect(-2.44,s,2.81,.28,4,.28,'b59671')
 if j!=4:rect(-3.03,s,2.933,1.82,4,.261,'ccb384')
# aluminium grilles in the return, more and more lights go out
for j in range(11):
 s=half+33.72+j*3.9
 for x in [-15.82,-11.09]:
  rect(x,s,1.32,.13,.172,2.66,'90724a',2)
  rect(x,s,2.63,.38,.37,.19,'c2b48a',2)
  if j%2 and x<-12:vent(x,s+.71,.49)
  if j in (2,7,9) and x>-12:
   rect(x,s+.85,1.07,.18,1.19,2.15,'8b723a',2)
   rect(x-.1,s+.85,1.03,.041,1.04,2.04,'406763',2)
   bar((x-.122,.94,-s-.49),(x-.21,.94,-s-.49),.046,steel,4,10,True)
 rect(-13.45,s,2.694,4.97,.173,.135,'ad945e',2)
for j in range(4):
 s=half+39.+j*9.4
 rect(-13.42,s,2.61,4.91,.12,.23,'857350',2)
 rect(-15.16,s,1.21,1.64,.17,2.56,'cfac75',16,True)
 rect(-11.7,s,1.21,1.49,.17,2.56,'d8b174',16,True)
for j in range(88):
 s=half+32.25+j*.5
 for x in [-15.77,-11.14]:
  rect(x,s,.081,.093,.5,.161,'6b5943',2)
# Jamb at the threshold, utility pipes in the open gap
for x in [-15.9,-11.05]:rect(x,half+32,1.45,.26,.36,2.9,'bca881',0)
rect(-13.46,half+32,2.89,5.1,.35,.49,'d2bb82')
for x in [-10.54,-10.37]:
 for j in range(15):pipe(x,48.5+j*.79,49.29+j*.79,2.55,.067,'2b8785')
end()
start('water')
for j in range(1):
 rect(4.4,half,-.121,10.798,27.994,.014,'257471',13)
end()


start('blocks')
# End walls leave the two passage mouths open
for s,x1,x2 in [(32,-11,-4),(-31.87,-16,-12.8),(half-32,-11,-4),(half+32,-16,-10.86)]:
 for x,y in [(-16,x1),(x2,16)]:
  if y-x<.1:continue
  rect((x+y)/2,s,1,(y-x),.23,2,'a7a187',0,True)
  for xx in np.arange(x+.68,y,.9):
   rect(xx,s,2.86,.039,.064,1.72,'575753',2)
  rect((x+y)/2,s,3.71,y-x,.082,.106,'706959',4)
for s in [-20,21]:
 rect(-4.91,s,1.5,.12,16,3,'d5c488',0,True) if s<0 else None
for a,b in [(-32,-13),(5,32)]:rect(-4.93 if a<0 else -15.91,(a+b)*.5,1.42,.14,b-a,2.84,wall,0) if a<0 else None
# far residential skyline
for j in range(68):
 x=U(50,148);z=U(-124,124);y=U(-39,4);h=155+y;w=U(7,16)
 box((x,y-h*.5,z),(9,h,w),rng.choice(['baac93','988f7f','beb4a2']))
 for f in range(1,21):
  box((x-4.55,y-f*3.2,z),(.11,1.45,w-.71),'736d5a',5)
  for b in [-.32,-.1,.09,.32]:box((x-4.62,y-f*3.2,z+b*w),(.13,1.55,.41),'c9ab94')
end()
def split(q):
 result=[]
 for _ in range(18):
  # sample broad walls more tightly than poles and trim
  a=np.linalg.norm(q[:,0,:3]-q[:,1,:3],axis=1)
  b=np.linalg.norm(q[:,0,:3]-q[:,3,:3],axis=1)
  hi=np.maximum(a,b);lo=np.minimum(a,b)
  active=(hi>np.where(lo>.34,.61,2.05))&(q[:,0,9]!=13)
  result.append(q[~active])
  if not active.any(): break
  q=q[active].copy();sw=(a<b)[active];q[sw]=q[sw][:,[1,2,3,0]]
  n=q.copy();q[:,[1,2]]=(q[:,[0,3]]+q[:,[1,2]])*.5;n[:,[0,3]]=q[:,[1,2]]
  q=np.concatenate([n,q])
 return np.concatenate(result)
parts=['fixtures','room','office','baths','arcade','turn','terrace','blocks','water']
def build():
 for name in parts:
  q=groups[name].copy()
  if name!='blocks':q=split(q)
  uv=q[:,:,:3].copy();uv[:,:,2]*=-1
  yield name,np.concatenate([warp(q),uv],axis=2)
if __name__=='__main__':
 m=dict(build())
 print({k:len(v)*2 for k,v in m.items()},flush=True)
 np.savez('edit/raw.npz',**m)
 json.dump(dict(boxes=coll,lamps=bulbs),open('edit/layout.json','w'))

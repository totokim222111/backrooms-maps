"""plan.py: where every kan of the house stands. x east, y north, z up, metres. One kan = the space between four posts."""
import numpy as np
K=2.7; FL=.62; H=2.35; EYE=1.5
KAN={}                                                          # n -> dict(c centre, w size x, d size y, s scale, z floor, zone)
def put(n,x,y,zone,w=K,d=K,s=1.,z=FL): KAN[n]=dict(n=n,x=x,y=y,w=w,d=d,s=s,z=z,zone=zone)
put(1,0,0,'gate',3.0,K,z=.12)
for i in range(8): put(2+i,i*K,11.85,'court',K,1.5)
for i in range(6): put(10+i,21.6,13.95+i*K,'rooms')
for i in range(5): put(16+i,18.9-i*K,27.45,'rooms')
for i in range(9): put(21+i,5.4-(i//3)*K,27.45+(i%3-1)*K,'hall')
for i in range(10): put(30+i,0,32.85+i*K,'gallery')
for i in range(10): put(40+i,2.7+i*K,57.15,'bowls')
put(50,29.7,57.15,'small')
SC=[.90**i for i in range(1,9)]; y=58.5
for i,s in enumerate(SC): put(51+i,29.7,y+K*s/2,'small',K*s,K*s,s); y+=K*s
Y0=y; FX=29.7; FZ=0.; FK=1.35                                    # under the floor
for i in range(8): put(59+i,FX,Y0+(i+.5)*FK,'flue',1.2,FK,z=FZ)
G0=Y0+8*FK; GS=14.; GW=K*GS; G1=G0+GW; put(67,FX,G0+GW/2,'giant',GW,GW,GS,0.)
WA=4.05; WV=1.35; WH=3.0; WN=7; WS=G1+.2; WC=WS+WV+WA; WE=WS+2*(WV+WA)                      # the well: south wall, centre, north wall
for i in range(3): put(97+i,FX,WE+(i+.5)*K,'last')
T0=WE+3*K; TW,TD=24.,24.3; put(100,FX,T0+TD/2,'throne',TW,TD)
if __name__=='__main__':
    for k,v in KAN.items(): print(k,round(v['x'],2),round(v['y'],2),v['zone'],round(v['s'],2))
    print('Y0',Y0,'G',G0,G1,'W',WS,WC,WE,'T',T0,T0+TD)

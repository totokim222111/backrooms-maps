// Metres. Walking coordinates are local to the supporting surface. Yaw zero looks down -Z.
// E enters, turns the wheel closed, reopens one notch and crosses the short way home.
const {min,max,cos,sin,PI,hypot} = Math
const clamp=(x,a,b)=>max(a,min(b,x))
const sm=(x,a,b)=>{let t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)}
export const start=()=>({zone:'bath',x:-.51,z:4.17,yaw:0,pitch:-.19,gate:false,level:3,drain:0,home:false,distance:0})
export function locate(zone,x,h,z){
 if(zone==='rim')return [8-z,1.18+x,1.35-h]
 if(zone==='canyon')return [17-x,12.18-z,1.35-h]
 return [x,h,z]
}
function surface(s){
 const {x,z,zone}=s
 if(zone==='bend'){
  const k=sm(-z,2.07,6.22),a=sm(-z,2.63,7.12)*PI/2
  const up=[0,cos(a),-sin(a)],right=[0,sin(a),cos(a)]
  const y=1.052+.24*k,r=.448+.902*k,degree=2/(.36+.28*sin(k*PI))
  const depth=(Math.pow(cos(a)/y,degree)+Math.pow(sin(a)/r,degree))**(-1/degree)
  return {foot:[-z,1.18-depth*up[1]+x*right[1],-depth*up[2]+x*right[2]],right,up,forward:[1,0,0],eye:.839+.703*sm(-z,5.12,8)}
 }
 let y=0,h=1.542
 if(zone==='bath')h-=.703*sm(x,.47,1.5)*(1-sm(Math.abs(z),.25,.58))
 if(zone==='rim'){
  const k=clamp(-z/9,0,1);y=-1.16*k*(1-k)
 }
 if(zone==='canyon'){
  const k=clamp((-z-2)/34,0,1)
  y= -4.2*k-4.56*k*(1-k)
  if(x< -1.16&&z< -36.4)y-=sm(-z,36.4,38.13)
  if(z< -38.13)y=-5.2
 }
 return {foot:locate(zone,x,y,z),up:zone==='bath'?[0,1,0]:[0,0,-1],right:zone==='bath'?[1,0,0]:zone==='rim'?[0,1,0]:[-1,0,0],forward:zone==='bath'?[0,0,-1]:zone==='rim'?[1,0,0]:[0,1,0],eye:h}
}
export function pose(s){
 const f=surface(s),{yaw,pitch}=s
 return {p:f.foot.map((v,i)=>v+f.eye*f.up[i]),up:f.up,gravity:f.up.map(v=>-9.81*v),
    f:f.forward.map((v,i)=>(v*cos(yaw)+f.right[i]*sin(yaw))*cos(pitch)+f.up[i]*sin(pitch))}
}
export function inside(s,x=s.x,z=s.z){
 if(s.zone==='bath')return x>=-1.384&&z>=-4.032&&z<=4.65&&!(x>.773&&z>1.813&&z<4.568)&&(x<=1.201||(s.gate&&Math.abs(z)<.237&&x<1.64))
 if(s.zone==='bend')return Math.abs(x)<.23+.355*sm(-z,2.5,6.61)
 if(s.zone==='rim')return (z<=.11&&z>=-9.826&&Math.abs(x)<.467)||(x>=-.45&&x<=11.1&&z< -8.156&&z> -9.632)
 if(z> .1)return false
 if(z>=-35.888)return Math.abs(x)<(z>-1.67?.861:.616)
 if(z>=-36.41)return x> -2.069&&x<.683
 if(z>=-38.13)return s.level<3&&s.drain>=.98&&x>-2.042&&x< -1.451
 if(z> -38.46)return x>=-8.51&&x< -1.424&&s.level<3
 if(z< -71.62||Math.abs(x)>8.497||s.level===3)return false
 if(x< -3.06&&x> -6.81&&z> -42.932&&z< -39.33)return Math.abs(z+41.10)<.248&&x>=-5.77
 if(z<=-42.88&&z>=-44.16&&x< -2.74&&x> -4.26)return false
 return !(Math.abs(Math.abs(x)-8.17)<.417&&Math.abs(((Math.abs(z)-40.12+51.12+2.556)%5.112)-2.556)<.52)
}
export function use(s){
 if(s.zone==='bath'&&!s.home&&hypot(s.x-1.49,s.z)<1.79){s.gate=true;return 'The latch opens.'}
 if(s.zone!=='canyon')return ''
 if(hypot(s.x-.49,s.z+36.92)<1.728){
  if(s.level===3){s.level=0;s.drain=0;return 'Closed. The basin is draining.'}
  if(s.level===0&&s.drain>=.98){s.level=1;return 'One notch. Follow the paper boats.'}
  return s.level===1?'One notch. Follow the paper boats.':'Wait for the water to fall.'
 }
 if(s.x< -4.24&&Math.abs(s.z+41.1)<.31){
  if(s.level===1){Object.assign(s,{zone:'bath',x:.75,z:.29,home:true,gate:false,yaw:-.13,pitch:.54});return 'Look up.'}
  return 'The channel is dry. Open the wheel one notch.'
 }
 return ''
}
function seam(s){
 if(s.zone==='bath'&&s.x>1.5){Object.assign(s,{zone:'bend',x:s.z,z:-s.x,yaw:s.yaw-PI/2})}
 else if(s.zone==='bend'&&s.z> -1.5){Object.assign(s,{zone:'bath',x:-s.z,z:s.x,yaw:s.yaw+PI/2})}
 else if(s.zone==='bend'&&s.z<= -8){s.zone='rim';s.z+=8;s.x=clamp(s.x,-.465,.465)}
 else if(s.zone==='rim'&&s.z>0){s.zone='bend';s.z-=8}
 else if(s.zone==='rim'&&s.x>11){Object.assign(s,{zone:'canyon',x:s.z+9,z:11-s.x,yaw:s.yaw-PI/2})}
 else if(s.zone==='canyon'&&s.z>0){Object.assign(s,{zone:'rim',x:11-s.z,z:s.x-9,yaw:s.yaw+PI/2})}
}
export function tick(s,dt,forward=0,right=0,run=false){
 dt=clamp(dt,0,1/30)
 if(s.level!==3)s.drain=min(1,s.drain+dt*.33)
 const d=dt*(s.zone==='bend'?1.264:run?3.7:1.95)/max(1,hypot(forward,right))
 const u=d*(forward*sin(s.yaw)+right*cos(s.yaw)),v=d*(-forward*cos(s.yaw)+right*sin(s.yaw))
 const x=s.x,z=s.z
 if(inside(s,x+u,z))s.x+=u
 if(inside(s,s.x,z+v))s.z+=v
 s.distance+=hypot(s.x-x,s.z-z)
 seam(s)
 return pose(s)
}

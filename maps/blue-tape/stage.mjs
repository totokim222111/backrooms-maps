// Integrated centreline traversal. Positions are feet in metres.
export const initial=()=>({x:0,z:28,yaw:0,pitch:-.017,left:false,right:false,phase:'anchors',remaining:116,height:82,clock:0})
const limit=(x,a,b)=>Math.min(b,Math.max(a,x))
export function prompt(s){
 if(s.phase==='won')return 'The street holds. 18 cm.   R   Walk again'
 if(s.phase==='rewind')return 'The street is folding back into the tape.'
 if(s.phase==='anchors')return s.z>26.6?'Find the two pieces of blue tape beside the windows.':s.x<-.36?(s.left?'Move to the right window.':'E   Pin the left window'):s.x>.36?(s.right?'Move to the left window.':'E   Pin the right window'):'Stand beside a blue marker.'
 if(s.z< -114.2)return '↑ ↓   Height   '+s.height+' cm     E   Fix the last pin'
 return 'Reach the blue mark above the last pencil line.   '+Math.ceil(s.remaining)+' s'
}
function rewind(s){
 s.phase='rewind';s.x=0;s.z=-.42;s.yaw=0;s.pitch=0;s.clock=0
}
export function use(s){
 if(s.phase==='anchors'&&s.z<26.6&&Math.abs(s.x)>.36){
  if(s.x<0)s.left=true;else s.right=true
  if(s.left&&s.right)s.phase='race'
 }else if(s.phase==='race'&&s.z< -114.2){
  if(s.height===100)s.phase='won'
  else rewind(s)
 }
}
export function tick(s,dt,forward=0,right=0,run=false){
 if(s.phase==='rewind'){
  s.clock+=dt
  if(s.clock>=5.6)Object.assign(s,{x:0,z:0,yaw:0,pitch:0,phase:'race',clock:0,remaining:116,height:82})
  return
 }
 if(s.phase==='race'&&(s.remaining-=dt)<=0){rewind(s);return}
 const scale=(run?5.8:2.13)*dt/Math.max(1,Math.hypot(forward,right))
 const dx=scale*(Math.cos(s.yaw)*right-Math.sin(s.yaw)*forward)
 const dz=-scale*(Math.cos(s.yaw)*forward+Math.sin(s.yaw)*right)
 function allowed(x,z){
  if(z>29.4||z< -115.67)return false
  if(z>24.68)return Math.abs(x)<2.58
  if(z>23.81)return s.phase!=='anchors'&&Math.abs(x)<.69
  if(z> -63.5)return Math.abs(x)<3.73
  if(z> -64.53)return Math.abs(x)<1.12
  if(z> -114.26){
   if(Math.abs(x)>20.9)return false
   if(Math.abs(Math.abs(x)-5)<.47&&[-66,-79,-93,-105,-114].some(t=>Math.abs(t-z)<.47))return false
   if(Math.abs(x)>5.55&&Math.abs(x)<14.64&&z< -78.9&&z> -89.15)return false
   return true
  }
  return Math.abs(x)<.72
 }
 if(allowed(s.x+dx,s.z))s.x+=dx
 if(allowed(s.x,s.z+dz))s.z+=dz
}
export function feet(z){return .49*limit((-z-114.22)/1.05,0,1)}

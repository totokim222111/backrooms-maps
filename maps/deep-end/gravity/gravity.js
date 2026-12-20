// Coordinates in m. +s is forward along the decking, h is the local height.
export const radius=14, half=64+Math.PI*radius, length=2*half
export const wrap=s=>((s+32)%length+length)%length-32
const clamp=(x,a,b)=>Math.min(b,Math.max(x,a))
export function frame(x,station,h=0) {
 const s=wrap(station), a=clamp((s-32)/radius,0,Math.PI)+clamp((s-half-32)/radius,0,Math.PI)
 const c=Math.cos(a),t=Math.sin(a)
 const z=s<32?-s:s<half-32?-32-radius*t:s<half+32?s-half:32-radius*t
 return {p:[x,radius+(h-radius)*c,z+h*t], up:[0,c,t], forward:[0,t,-c]}
}
export function gravityAt([x,y,z]) {
 const dy=y-radius,dz=z-clamp(z,-32,32),r=Math.hypot(dy,dz)
 return r<1e-6?[0,0,0]:[0,dy/r,dz/r]
}
export function height(x,s){
 s=wrap(s)
 if(x>=-1 && x<=9.8 && Math.abs(s)<14){
  if(Math.abs(x-4.4)<1.625)return -1.85*clamp((14-Math.abs(s))/3.2,0,1)
  return -1.85
 }
 return 0
}
export function accessible(map,x,station,r=.18){
 const s=wrap(station)
 if(x<-16+r||x>16-r)return false
 if(s>32&&s<half-32 && (x<-11+r||x>-4-r))return false
 if(s>half+32 && (x<-16+r||x>-10.82-r))return false
 if(Math.abs(s-half)<14+r&&x>-1-r&&x<9.8+r)return false
 if(s>5&&s<31.6&&x<-12.18)return false
 if(s< -13&&s> -32&&x< -4.7&&x> -5.24)return false
 for(const [u,v,h,w,l,d] of map.obstacles)
  if(Math.abs(x-u)<w/2+r&&Math.abs(s-v)<l/2+r)return false
 return true
}
export function step(map,x,s,dx,ds){
 const can=(a,b)=>accessible(map,a,b)&&height(a,b)-height(x,s)<.29
 if(can(x+dx,s))x+=dx
 if(can(x,s+ds))s=wrap(s+ds)
 return [x,s]
}

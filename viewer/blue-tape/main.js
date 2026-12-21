import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {initial,tick,prompt,use,feet} from '../../maps/blue-tape/stage.mjs'
const root=new URL('../../maps/blue-tape/',import.meta.url), $=id=>document.getElementById(id)
const cfg=await fetch(new URL('scene.json',root)).then(r=>r.json())
$('name').textContent='18 cm'
document.querySelectorAll('.jump').forEach(a=>a.hidden=true)
for(const [k,v] of [['Shift','run'],['E','pin both windows and the far door frame'],['↑ ↓','choose the height at the far house'],['P','ride the film camera']]){
 const a=document.createElement('dt'),b=document.createElement('dd')
 a.textContent=k;b.textContent=v;document.querySelector('dl').append(a,b)
}
const css=document.createElement('style')
css.textContent='body:not(.walking) canvas{filter:brightness(.28)} #panel dd{color:#eee} #place{font-weight:600;text-shadow:0 1px 5px black,0 0 9px black}'
document.head.appendChild(css)
const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
document.body.prepend(renderer.domElement)
renderer.toneMapping=T.NoToneMapping
const scene=new T.Scene(),cam=new T.PerspectiveCamera(63,1,.035,185)
const rt=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:4})
const screen=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,1)
const fx=new T.ShaderMaterial({uniforms:{frame:{value:rt.texture}},vertexShader:'varying vec2 st; void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`uniform sampler2D frame;
varying vec2 st;
void main(){
 vec3 x=texture2D(frame,st).rgb*(1.-.65*dot(st-.5,st-.5));
 x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
 vec3 r=fract(gl_FragCoord.xyx*.1031);r+=dot(r,r.yzx+33.33);
 gl_FragColor=vec4(linearToOutputTexel(vec4(x,1.)).rgb+.003*(fract((r.x+r.y)*r.z)-.5),1.);
}`})
screen.add(new T.Mesh(new T.PlaneGeometry(2,2),fx))
function size(){
 const w=innerWidth,h=innerHeight;cam.aspect=w/h;cam.updateProjectionMatrix()
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(w,h)
 rt.setSize(renderer.domElement.width,renderer.domElement.height)
}
addEventListener('resize',size);size()
scene.background=new T.Color(0x576a83);scene.fog=new T.FogExp2(0x556f88,.022)
scene.add(new T.HemisphereLight(0xb7d8ff,0x988075,1.56))
let sun=new T.DirectionalLight(0xb2c7ee,1.05);sun.position.set(22,55,-14);scene.add(sun)
const pos=(o,x,y,z)=>{o.position.set(x,y,z);scene.add(o);return o}
pos(new T.PointLight(0xffa04a,16,9),1.4,2.53,26.63)
pos(new T.PointLight(0xffae4c,16,8),0,2.98,-115.71)
const wet=pos(new T.PointLight(0xffae65,6.2,7.6),-3.07,1.48,-13)
let torch=pos(new T.PointLight(0xffb765,4.3,6.6),0,2,27)
const read=async p=>fetch(new URL(p,root)).then(r=>r.json())
const [asset,route,fold]=await Promise.all([new GLTFLoader().loadAsync(new URL(cfg.files.model,root).href,e=>{$('bar').style.transform='scaleX('+(e.total?e.loaded/e.total:.3)+')'}),read(cfg.film),read('film/hinges.json')])
const world=asset.scene;scene.add(world)
world.updateMatrixWorld(true)
const gate=world.getObjectByName('PaperDoor'),ball=world.getObjectByName('Ball')
const panels=[],side=[]
for(const obj of world.children){
 const [name,id]=obj.name.split('_')
 if(name==='road'||name==='stripe'||name==='crossing')panels.push([obj,Math.round((-obj.position.z-2)/4)])
 if(['side','post','tree','bungalow','door','tele'].includes(name)&&+id>0&&+id<=16)side.push([obj,Math.sign(obj.position.x),obj.matrix.clone()])
}
function street(u){
 const hinge=new T.Matrix4()
 for(const [o,sign,base] of side){
  const x=sign*4
  o.matrixAutoUpdate=false
  o.matrix.makeTranslation(x,0,0).multiply(hinge.makeRotationZ(sign*.697*T.MathUtils.smoothstep(u,0,2.59))).multiply(new T.Matrix4().makeTranslation(-x,0,0)).multiply(base)
  o.matrixWorldNeedsUpdate=true
 }
 let y=0,z=0
 for(let j=0;j<16;j++){
  const h=fold.folds[j-1]
  const a=j?h.radians*T.MathUtils.smoothstep(u,2.1+(15-j)*.05,4.36+(15-j)*.05):0
  const dy=4*Math.sin(a),dz=-4*Math.cos(a)
  for(const [o,index] of panels)if(index===j){o.rotation.x=a;o.position.y=y+.5*dy;o.position.z=z+.5*dz}
  y+=dy;z+=dz
 }
}
const state=initial(),keys=new Set()
const pins=[]
for(const p of [cfg.triggers.left,cfg.triggers.right,cfg.triggers.jamb]){
 const ball=pos(new T.Mesh(new T.SphereGeometry(.044,18,12),new T.MeshStandardMaterial({color:0xf7bb45,emissive:0xe97e0c})),...p)
 ball.position.z+=.056
 pins.push(ball)
}
let playing=false,film=-1,mute=false,previous=0,ac,last=-1,step=0
let rain=[],drop=new T.BufferGeometry()
for(let i=0;i<2107;i++){
 let x=Math.sin(317.38*i)*17,y=(i*.618%1)*12,z=Math.sin(i*1.83)*19
 rain.push(x,y,z,x+.019,y+.173,z)
}
drop.setAttribute('position',new T.Float32BufferAttribute(rain,3))
const shower=new T.LineSegments(drop,new T.LineBasicMaterial({color:0xb7d5e9,transparent:true,opacity:.19,depthWrite:false}))
scene.add(shower)
function click(freq){
 if(mute||!ac)return
 let a=ac.createOscillator(),g=ac.createGain(),n=ac.currentTime
 a.frequency.setValueAtTime(freq,n);a.frequency.exponentialRampToValueAtTime(freq*.24,n+.08)
 g.gain.setValueAtTime(.058,n);g.gain.exponentialRampToValueAtTime(.0001,n+.13)
 a.connect(g).connect(ac.destination);a.start();a.stop(n+.14)
}
function play(){
 playing=true;document.body.classList.add('walking');ac??=new AudioContext();ac.resume()
 try{renderer.domElement.requestPointerLock()?.catch(()=>{})}catch{}
}
function pause(){playing=false;keys.clear();document.body.classList.remove('walking')}
$('load').hidden=true;$('enter').hidden=false;$('enter').onclick=play
addEventListener('blur',pause)
document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement)pause()})
addEventListener('mousemove',e=>{
 if(!playing||film>=0||state.phase==='rewind'||(!document.pointerLockElement&&!e.buttons))return
 state.yaw-=e.movementX*.0023;state.pitch=T.MathUtils.clamp(state.pitch-e.movementY*.0023,-1.46,1.46)
})
addEventListener('keydown',e=>{
 if(e.code==='Escape'){pause();return}
 if(!playing||e.repeat)return
 keys.add(e.code)
 if(e.code==='KeyR'){Object.assign(state,initial());film=-1}
 if(e.code==='KeyP')film=film<0?0:-1
 if(e.code==='KeyM')mute=!mute
 if(film>=0)return
 if(e.code==='KeyE'){use(state);click(773)}
 if(e.code==='ArrowUp'||e.code==='ArrowDown'){state.height=e.code==='ArrowUp'?100:82;click(384)}
})
addEventListener('keyup',e=>keys.delete(e.code))
function loop(now){
 const dt=playing?Math.min(.033,Math.max(0,(now-previous)/1000)):0;previous=now
 if(document.hidden)return
 let s=state
 if(film>=0){
  film+=dt
  const k=Math.min(route.length-2,Math.floor(film*4)),a=route[k],b=route[k+1]
  const r=a.map((x,i)=>T.MathUtils.lerp(x,b[i],Math.min(1,film*4-k)))
  cam.position.set(...r.slice(1,4));cam.lookAt(...r.slice(4,7));cam.rotateZ(r[8]);cam.fov=r[7]
  if(film*4>=route.length-1)film=-1
 }else{
  const f=Number(keys.has('KeyW'))-Number(keys.has('KeyS')),r=Number(keys.has('KeyD'))-Number(keys.has('KeyA'))
  tick(s,dt,f,r,keys.has('ShiftLeft')||keys.has('ShiftRight'))
  if(f||r)step+=dt*10
  cam.position.set(s.x,feet(s.z)+1.59+.024*Math.sin(step),s.z)
  cam.rotation.set(s.z<-114.2?s.pitch-.215:s.pitch,s.yaw,0,'YXZ');cam.fov=63
 }
 pins[0].visible=s.left;pins[1].visible=s.right;pins[2].visible=s.phase==='won';gate.position.y=film>=0||s.phase!=='anchors'?4.7:0
 ball.visible=s.z< -56||film>=0
 let u=s.phase==='rewind'?s.clock:0
 if(u!==last){street(u);last=u}
 cam.updateProjectionMatrix()
 wet.position.z=Math.floor((cam.position.z-7)/8)*8+1;wet.visible=cam.position.z<1&&cam.position.z> -59;torch.position.copy(cam.position);torch.position.y+=.74
 shower.position.set(cam.position.x,-2,cam.position.z);shower.visible=cam.position.z<0
 for(let i=1;i<rain.length;i+=6){rain[i]-=dt*7.24;if(rain[i]<0)rain[i]+=12;rain[i+3]=rain[i]+.147}
 drop.attributes.position.array.set(rain);drop.attributes.position.needsUpdate=true
 $('place').classList.toggle('on',film<0);$('place').textContent=prompt(s)
 renderer.setRenderTarget(rt);renderer.render(scene,cam);renderer.setRenderTarget(null);renderer.render(screen,flat)
}
renderer.setAnimationLoop(loop)

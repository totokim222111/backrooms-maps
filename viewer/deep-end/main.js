import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Reflector } from 'three/addons/objects/Reflector.js'
import { frame,height,step } from '../../maps/deep-end/gravity/gravity.js'

const root=new URL('../../maps/deep-end/',import.meta.url), $=id=>document.getElementById(id)
const cfg=await fetch(new URL('scene.json',root)).then(r=>r.json())
$('name').textContent=cfg.title
const controls=document.createElement('dt'),legend=document.createElement('dd')
controls.textContent='P'
legend.textContent='follow the camera, or walk again'
document.querySelector('dl').append(controls,legend)
const fade=document.createElement('style')
fade.textContent='body:not(.walking) canvas{filter:brightness(.36)} #panel dd{color:#efece4}'
document.head.appendChild(fade)
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
renderer.shadowMap.enabled=true
renderer.shadowMap.type=THREE.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.needsUpdate=true
renderer.toneMapping=THREE.ACESFilmicToneMapping
renderer.toneMappingExposure=.86
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(65,1,.05,255)
const sky=new THREE.Color(0xe5e4da)
scene.background=sky
scene.fog=new THREE.FogExp2(sky,.016)
const sun=new THREE.DirectionalLight(0xffd9ab,3.8)
sun.position.set(74,41,-39)
sun.target.position.set(0,14,0)
sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-54,right:54,bottom:-44,top:44,near:5,far:165})
sun.shadow.mapSize.set(4096,4096)
sun.shadow.normalBias=.016;sun.shadow.bias=-.00014
scene.add(sun,sun.target,new THREE.HemisphereLight(0xfff6ed,0xe3e7ef,1.87))
const [gltf,buf]=await Promise.all([
 new GLTFLoader().loadAsync(new URL(cfg.files.model,root).href,e=>{$('bar').style.transform='scaleX('+Math.min(.97,e.loaded/(e.total||38000000))+')'}),
 fetch(new URL(cfg.film.path,root)).then(r=>r.arrayBuffer())
])
const track=new Float32Array(buf)
const maps={Plaster:['sixth-floor/render',.53],Paving:['mottom-station/passage_floor',.54],
 'Glazed tile':['mottom-station/tiles',.65],Wallpaper:['sixth-floor/wallpaper',.62],
 'Acoustic panels':['atrium/ceiling',.44],Carpet:['sixth-floor/carpet',.65],Wood:['atrium/walnut',.78]}
const loader=new THREE.TextureLoader()
const textures={}
await Promise.all(Object.entries(maps).map(async ([name,[ref,size]])=>{
 const [zone,base]=ref.split('/')
 const tx=await loader.loadAsync(new URL('../'+zone+'/textures/'+base+'_color.jpg',root).href)
 tx.colorSpace=THREE.SRGBColorSpace;tx.flipY=false;tx.anisotropy=4
 tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(size,size)
 textures[name]=tx
}))
gltf.scene.traverse(o=>{
 if(!o.isMesh)return
 const m=o.material, tx=textures[m.name]
 if(m.name==='Water'){o.visible=false;return}
 if(tx){m.map=tx;m.color.setScalar(1.64);m.needsUpdate=true}
 if(m.name==='Fluorescent')m.emissiveIntensity=3.5
 if(m.name==='Chrome')m.metalness=.38
 o.castShadow=!/^blocks/.test(o.parent.name);o.receiveShadow=true
})
scene.add(gltf.scene)
const shader={
 uniforms:{...Reflector.ReflectorShader.uniforms,clock:{value:0}},
 vertexShader:Reflector.ReflectorShader.vertexShader,
 fragmentShader:`uniform sampler2D tDiffuse;uniform float clock;uniform vec3 color;varying vec4 vUv;
 void main(){
 vec2 st=vUv.xy/vUv.w;
 vec2 delta=vec2(0.0);
 for(int i=0;i<12;i++){
 float a=float(i)*2.3999;vec2 dir=vec2(cos(a),sin(a));float k=5.*exp(float(i)*.32);
 delta+=dir*.003*cos(dot(dir,vUv.xy)*k-clock*sqrt(9.81*k));}
 vec3 rgb=texture2D(tDiffuse,clamp(st+delta,.002,.998)).rgb;
 gl_FragColor=vec4(.51*rgb+vec3(.002,.102,.115)+color*.01,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}
const pool=new Reflector(new THREE.PlaneGeometry(10.795,27.996),{shader,textureWidth:960,textureHeight:540,clipBias:.001})
pool.position.set(4.4,28.114,0);pool.rotation.x=Math.PI/2;scene.add(pool)
document.body.prepend(renderer.domElement)
function resize(){
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight)
 cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()
}
resize();addEventListener('resize',resize)
let yaw,pitch,x,s,y,vel,phase,film=0,follow=false,sound,muted=false
const keys=new Set()
function reset(){
 x=cfg.start.x;s=cfg.start.s;y=vel=phase=pitch=0;yaw=cfg.start.yaw*Math.PI/180;follow=false;film=0
}
reset()
const forward=new THREE.Vector3(),up=new THREE.Vector3(),look=new THREE.Vector3()
function pose(dt){
 if(follow){
  const j=Math.min(track.length-10,Math.floor(film*24)*10)
  cam.position.fromArray(track,j);cam.up.fromArray(track,j+6)
  cam.lookAt(look.fromArray(track,j+3).add(cam.position))
  cam.fov=track[j+9];cam.updateProjectionMatrix()
  film+=dt
  if(film>=cfg.film.frames/24)reset()
  return
 }
 const dx=Number(keys.has('KeyD'))-Number(keys.has('KeyA')),dz=Number(keys.has('KeyW'))-Number(keys.has('KeyS'))
 const speed=(keys.has('ShiftLeft')?4.2:2.1)*dt/Math.max(1,Math.hypot(dx,dz))
 const co=Math.cos(yaw),si=Math.sin(yaw)
 const [nx,ns]=step(cfg,x,s,(dx*co+dz*si)*speed,(dz*co-dx*si)*speed)
 phase+=Math.min(.48,Math.hypot(nx-x,ns-s)*8)
 x=nx;s=ns
 vel-=dt*9.81;y+=vel*dt
 if(y<=height(x,s)){y=height(x,s);vel=0}
 const a=frame(x,s,y+1.52+.018*Math.sin(phase))
 up.fromArray(a.up);forward.fromArray(a.forward).multiplyScalar(co);forward.x=si
 forward.multiplyScalar(Math.cos(pitch)).addScaledVector(up,Math.sin(pitch))
 cam.position.fromArray(a.p);cam.up.copy(up);cam.lookAt(look.copy(cam.position).add(forward))
 if(cam.fov!==65){cam.fov=65;cam.updateProjectionMatrix()}
}
function hum(){
 if(sound)return
 sound=new AudioContext()
 const gain=sound.createGain();gain.gain.value=.013;gain.connect(sound.destination)
 for(const f of [59.94,120.15]){const osc=sound.createOscillator();osc.frequency.value=f;osc.connect(gain);osc.start()}
}
let dragView=false
function pause(){dragView=false;keys.clear();document.body.classList.remove('walking');sound?.suspend()}
function dragMode(){
 dragView=true
 document.body.classList.add('walking')
 if(!muted)sound?.resume()
}
document.addEventListener('pointerlockerror',dragMode)
$('enter').onclick=async()=>{
 hum()
 try{await renderer.domElement.requestPointerLock()}catch{dragMode()}
}
document.addEventListener('pointerlockchange',()=>{
 if(document.pointerLockElement===renderer.domElement){document.body.classList.add('walking');if(!muted)sound?.resume()}else pause()
})
addEventListener('blur',()=>keys.clear())
addEventListener('mousemove',e=>{
 if((!document.pointerLockElement&&!(dragView&&e.buttons))||follow)return
 yaw+=e.movementX*.0021;pitch=THREE.MathUtils.clamp(pitch-e.movementY*.0021,-1.553,1.553)
})
addEventListener('keydown',e=>{
 if((!document.pointerLockElement&&!dragView)||e.repeat)return
 if(e.code==='Escape'&&dragView){pause();return}
 keys.add(e.code)
 if(e.code==='KeyR')reset()
 if(e.code==='KeyP'){
  if(follow){
   // Step out of the camera path in the same room.
   const j=Math.min(track.length-10,Math.floor(film*24)*10)
   x=track[j]
   const yy=track[j+1],z=track[j+2],a=Math.atan2(Math.abs(z)-32,14-yy)
   const half=cfg.gravity.loop/2
   s=z< -32?32+14*a:z>32?2*half-32-14*a:yy<14?-z:half+z
   const f=frame(x,s),v=new THREE.Vector3().fromArray(track,j+3)
   yaw=Math.atan2(v.x,v.dot(new THREE.Vector3(...f.forward)))
   pitch=Math.asin(THREE.MathUtils.clamp(v.dot(new THREE.Vector3(...f.up)),-1,1))
   y=height(x,s);vel=0
  }
  follow=!follow;film=0
 }
 if(e.code==='KeyM'){muted=!muted;muted?sound?.suspend():sound?.resume()}
 if(e.code==='Space'&&vel===0)vel=3.1
})
addEventListener('keyup',e=>keys.delete(e.code))
let last=performance.now()
function animate(now){
 const dt=Math.min(.05,(now-last)*.001);last=now
 if(!document.hidden){
  pose((document.pointerLockElement||dragView)?dt:0)
  pool.material.uniforms.clock.value=now*.001
  renderer.render(scene,cam)
 }
 requestAnimationFrame(animate)
}
$('load').hidden=true;$('enter').hidden=false
requestAnimationFrame(animate)

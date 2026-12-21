import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {start,tick,use,locate} from '../../maps/wrong-gravity/gravity/gravity.js'

const root=new URL('../../maps/wrong-gravity/',import.meta.url)
const cfg=await fetch(new URL('scene.json',root)).then(r=>r.json())
const $=id=>document.getElementById(id)
$('name').textContent=cfg.title
document.querySelectorAll('.jump').forEach(a=>a.hidden=true)
for(const [key,description] of [['Shift','run'],['E','open the locker, turn the wheel or go home'],['P','switch between walking and the camera track']]){
 const a=document.createElement('dt'),b=document.createElement('dd')
 a.textContent=key;b.textContent=description;document.querySelector('dl').append(a,b)
}
const style=document.createElement('style')
style.textContent='body:not(.walking) canvas{filter:brightness(.33)} #panel dd{color:#ece5d6}'
document.head.appendChild(style)
const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
const scene=new T.Scene(),cam=new T.PerspectiveCamera(66,1,.025,150)
scene.background=new T.Color(0xa4cbdb)
scene.fog=new T.FogExp2(0xb8d2da,.022)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.needsUpdate=true
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=1
document.body.prepend(renderer.domElement)
const resize=()=>{
 renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));renderer.setSize(innerWidth,innerHeight)
 cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()
}
resize();addEventListener('resize',resize)
const loader=new GLTFLoader()
const [stage,white,high,buf,motionBuf]=await Promise.all([
 loader.loadAsync(new URL(cfg.files.model,root).href,e=>{$('bar').style.transform='scaleX('+Math.min(.99,e.loaded/(e.total||42000000))+')'}),
 loader.loadAsync(new URL('props/ivory.glb',root).href),loader.loadAsync(new URL('props/A_high.glb',root).href),
 fetch(new URL(cfg.film.path,root)).then(r=>r.arrayBuffer()),
 fetch(new URL(cfg.film.props,root)).then(r=>r.arrayBuffer())
])
const track=new Float32Array(buf)
const world=stage.scene,object=s=>world.getObjectByName(s)
const wheel=object('wheel'),red=object('red'),door=object('hatch'),flood=object('C_flood')
const bath=object('A_wet'),runway=object('returnRun')
const base=wheel.quaternion.clone(),needle=object('needle')
const moving=cfg.film.nodes.map(object),props=new Float32Array(motionBuf)
if(!moving.every(Boolean)||props.length!==cfg.film.frames*moving.length*12)throw Error('Invalid prop track')
function animateProps(frame){
 for(let j=0;j<moving.length;j++){
  const n=moving[j],k=12*(frame*moving.length+j)
  n.matrixAutoUpdate=false
  n.matrix.set(...props.subarray(k,k+12),0,0,0,1)
  n.visible=n.matrix.determinant()>1e-8
  n.matrixWorldNeedsUpdate=true
 }
}
function walkProps(){
 for(const n of moving){n.matrixAutoUpdate=true;n.visible=true}
}
scene.add(world,high.scene)
const lamp=(c,power,range,p)=>{
 const l=new T.PointLight(c,power,range)
 l.position.set(...p);scene.add(l)
}
lamp(0xffc783,23,9,[.82,2.02,-4.32]);lamp(0xffd998,4,5,[0,2.35,.7])
lamp(0x82e5d5,4,5,[4.8,1.36,-.72]);lamp(0xffce8f,13,8,locate('rim',.3,2.74,-5.91))
lamp(0xffbd65,9,6,locate('canyon',1,-2.32,-36.6))
const sun=new T.DirectionalLight(0xffdeac,3.2)
sun.position.set(-21,55,-38)
sun.target.position.set(15,39,1);sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-42,right:42,top:24,bottom:-24,near:1,far:122})
sun.shadow.normalBias=.016;sun.shadow.bias=-.00019;sun.shadow.mapSize.set(2048,2048)
const hemi=new T.HemisphereLight(0xe9f5ff,0xb4c5bb,1.127)
scene.add(hemi,sun,sun.target)
const clock={value:0},glove={value:0}
function setup(o){
 if(!o.isMesh)return
 const m=o.material,water=['Lanes','Water'].includes(m.name)
 o.receiveShadow=!water;o.castShadow=!water&&m.name!=='Reeded'
 if(m.name==='Brass'||m.name==='Inox'){m.metalness=.42;m.roughness=.34}
 if(m.name==='Reeded')m.emissiveIntensity=1.37
 if(m.name==='Mosaic'||m.name==='Flume'||m.name==='Enamel'){
  const tiles=m.name!=='Enamel'
  m.roughness=tiles?.31:.45
  m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 stp; varying vec3 nrm;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n stp=position;nrm=abs(normal);')
   s.fragmentShader='varying vec3 stp; varying vec3 nrm;\n'+s.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    vec2 metres=nrm.y>max(nrm.x,nrm.z)?stp.xz:nrm.x>nrm.z?stp.zy:stp.xy;
    vec2 scaled=metres/0.124;
    vec2 side=abs(fract(scaled)-.5);
    float line=smoothstep(.477-min(.14,fwidth(scaled.x)*.35),.506,max(side.x,side.y));
    vec2 cell=floor(scaled);float cellTint=fract(sin(dot(cell,vec2(15.11,27.76)))*481.215);
    float streak=sin(29.*metres.x+1.23*cos(53.*metres.y));
    diffuseColor.rgb*=vec3(.87,.84,.96)*(.967+.037*streak);
    if(${tiles?'true':'false'}) diffuseColor.rgb*= (.78+.32*cellTint)*(1.-line*.631);
   `)
  }
  m.customProgramCacheKey=()=>tiles?'B017-tiles':'B017-lacquer'
 }
 if(water){
  m.color.setRGB(.42,.97,1.22);m.transparent=true;m.opacity=m.name==='Lanes'?.96:.49;m.depthWrite=false
  m.onBeforeCompile=s=>{
   s.uniforms.current=clock;s.uniforms.flex=glove
   s.vertexShader='varying vec3 surfaceP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n surfaceP = position;')
   s.fragmentShader='uniform float flex;uniform float current;float sdB(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}varying vec3 surfaceP;\n'+s.fragmentShader.replace('#include <normal_fragment_maps>',`
    if(surfaceP.y< -5.22 && surfaceP.z> -35.){
     vec2 h=vec2(surfaceP.z+18.4,surfaceP.x-4.76);
     float dry=length((h-vec2(-.3,-.51))*vec2(1.,.88))-1.42;
     dry=min(dry,sdB(h,vec2(-.6,-1.5),vec2(-.81,-4.81))-.91);
     dry=min(dry,sdB(h,vec2(-1.4,.04),vec2(-2.53,1.75))-.32);
     dry=min(dry,sdB(h,vec2(-.91,.5),vec2(-1.47,2.78))-.34);
     dry=min(dry,sdB(h,vec2(-.14,.75),vec2(.05,3.24))-.33);
     dry=min(dry,sdB(h,vec2(.69,.47),vec2(1.41,2.61-1.36*flex))-.368);
     dry=min(dry,sdB(h,vec2(.84,-.67),vec2(2.94,.716))-.407);
     if(dry<.03*sin(34.*h.x+current))discard;
     diffuseColor.rgb*=vec3(.154,.259,.331);diffuseColor.a=.897;
    }
    vec2 p = vec2(surfaceP.x + surfaceP.y,surfaceP.z);
    float a = sin(p.y*19.83+current*2.1+1.49*sin(p.x*9.2+current*1.2));
    float b = sin(p.x*13.52+current*1.7+1.05*cos(p.y*11.3-current*1.3));
    normal = normalize(normal+vec3(a*.148,b*.183,a*b*.075));
    float fresnel = pow(1.0-abs(dot(normal,normalize(vViewPosition))),3.0);
    totalEmissiveRadiance+=vec3(.066,.123,.16)*(.29+.51*pow(abs(a*b),4.0)+fresnel);
   `)
  }
  m.customProgramCacheKey=()=> 'B017-flow'
 }
}
world.traverse(setup);high.scene.traverse(setup)
const hull=white.scene.getObjectByProperty('isMesh',true)
const fleet=new T.InstancedMesh(hull.geometry,hull.material,256)
fleet.frustumCulled=false;scene.add(fleet)
const temp=new T.Object3D(),upright=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().set(...cfg.zones.canyon.flat()))
const axis=new T.Vector3(0,0,1)
const rotor=new T.Quaternion(),dest=new T.Vector3()
function floatBoats(time,upside){
 let j=0
 for(let i=0;i<(upside?66:256);i++){
  temp.rotation.set(0,0,0)
  if(upside){
   temp.position.set(-1.68+(i*.82473+.221*time)%3.1,2.709+.009*Math.sin(time*3+i),1.92-(i*.7433)%6.55)
   temp.rotation.x=Math.PI
  }else{
   let x=-7.62+i%16+.19*Math.sin(i*512.4),z=-39.56-Math.floor(i/16)*.924+.148*Math.sin(i*271)
   let y=-5.174
   temp.quaternion.copy(upright)
   if(time>0&&i<28){
    const w=(time*1.222+i*.465)%12.88,angle=Math.min(Math.PI,w/1.16)
    x=-2.89-1.16*Math.sin(angle)+Math.max(0,w-1.16*Math.PI)
    y=-5.145+1.16*(1-Math.cos(angle))
    z=-43.281+.25*Math.sin(i)
    temp.rotateZ(-angle)
   }else if(x< -3&&z> -44)continue
   temp.position.set(...locate('canyon',x,y,z));temp.rotateY(i*17.743)
  }
  temp.updateMatrix();fleet.setMatrixAt(j++,temp.matrix)
 }
 fleet.count=j;fleet.instanceMatrix.needsUpdate=true
}
function particles(count,color,size){
 const data=new T.BufferAttribute(new Float32Array(count*3),3)
 const geo=new T.BufferGeometry();geo.setAttribute('position',data)
 const mat=new T.PointsMaterial({color,size,transparent:true,opacity:.56,depthWrite:false})
 const mesh=new T.Points(geo,mat);mesh.frustumCulled=false;scene.add(mesh)
 return {data,mesh}
}
const rain=particles(7900,0xeaf9fd,.123)
const shower={data:new T.BufferAttribute(new Float32Array(1800*6),3)}
const sprayGeometry=new T.BufferGeometry()
sprayGeometry.setAttribute('position',shower.data)
shower.mesh=new T.LineSegments(sprayGeometry,new T.LineBasicMaterial({
 color:0xd5f6fb,transparent:true,opacity:.24,depthWrite:false
}))
shower.mesh.frustumCulled=false
scene.add(shower.mesh)
function drops(time,zone,pressure,turn,showerOn){
 shower.mesh.visible=zone==='bath'&&pressure>0&&showerOn
 rain.mesh.visible=zone==='canyon'&&pressure>.36
 if(shower.mesh.visible){
  for(let i=0;i<shower.data.count/2;i++){
   const u=(time*1.104+.421636*i)%1,d=u*1.28+4.905*u*u,angle=Math.min(Math.PI/2,Math.max(0,(d-.478)/.341))
   const beta=Math.min(angle,Math.PI*.5*turn),tail=Math.max(0,d-.478-.341*beta)
   const a=2.218-Math.min(.478,d)-.341*Math.sin(beta)-tail*Math.cos(beta)
   const r=.087*Math.cos(i*23.72)
   const x=-1.182+.341*(1-Math.cos(beta))+tail*Math.sin(beta)+r*Math.cos(beta)
   const y=a+r*Math.sin(beta),z=.105*Math.sin(i*9.744)
   const dist=Math.min(d,(.013+.019*u+.019*Math.abs(Math.cos(i*9.83)))*(1+u*3))
   const skip=x>1.47||y<.02
   shower.data.setXYZ(2*i,skip?250:x,y,z)
   shower.data.setXYZ(2*i+1,skip?250:x-Math.sin(beta)*dist,y+Math.cos(beta)*dist,z+.001*Math.sin(i))
  }
  shower.data.needsUpdate=true
 }
 if(rain.mesh.visible){
  for(let i=0;i<rain.data.count;i++){
   const j=((time*.703+i*.522345)%1)*1.455
   const z=-18.48+3.86*Math.sin(i*3.265)
   rain.data.setXYZ(i,26.52-(10.51+.94*Math.cos(i))*j-1.571*j*j,12.18-z,1.35-(9.31+2.64*j-5.13*j*j+.812*Math.cos(i*.53)))
  }
  rain.data.needsUpdate=true
 }
}
let approach=0,s=start(),film=-1,muted=false,drag=false,ac,vol,elapsed=0,flow=0,noteUntil=0
const keys=new Set()
function msg(m){
 if(!m)return
 $('place').textContent=m;$('place').classList.add('on');noteUntil=elapsed+3.35
}
function sound(){
 if(ac)return
 ac=new AudioContext();vol=ac.createGain();vol.gain.value=.019;vol.connect(ac.destination)
 const source=ac.createBufferSource(),buffer=ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate)
 const samples=buffer.getChannelData(0)
 for(let i=0;i<samples.length;i++)samples[i]=(Math.random()-.5)*.72
 const eq=ac.createBiquadFilter();eq.frequency.value=1380
 source.loop=true;source.buffer=buffer;source.connect(eq).connect(vol);source.start()
}
function click(count,basePitch){
 if(!ac||muted||ac.state!=='running')return
 for(let i=0;i<count;i++){
  const t=ac.currentTime+i*.26
  for(const partial of [1,2.69,4.01,7.8]){
   const o=ac.createOscillator(),g=ac.createGain()
   o.frequency.value=(basePitch-i*7)*partial
   g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.051/Math.sqrt(partial),t+.003)
   g.gain.exponentialRampToValueAtTime(.0001,t+.39/Math.sqrt(partial))
   o.connect(g).connect(ac.destination);o.start(t);o.stop(t+.43)
  }
 }
}
function pause(){keys.clear();drag=false;document.body.classList.remove('walking');ac?.suspend()}
function resume(){document.body.classList.add('walking');if(!muted)ac?.resume()}
function fallback(){drag=true;resume()}
$('enter').onclick=async()=>{sound();try{await renderer.domElement.requestPointerLock()}catch{fallback()}}
document.addEventListener('pointerlockerror',fallback)
document.addEventListener('pointerlockchange',()=>document.pointerLockElement?resume():pause())
addEventListener('blur',()=>keys.clear())
addEventListener('mousemove',e=>{
 if((!document.pointerLockElement&&!(drag&&e.buttons))||film>=0)return
 s.yaw+=e.movementX*.0021;s.pitch=T.MathUtils.clamp(s.pitch-e.movementY*.0021,-1.52,1.52)
})
addEventListener('keydown',e=>{
 if(!(drag||document.pointerLockElement)||e.repeat)return
 if(e.code==='Escape'&&drag)pause()
 keys.add(e.code)
 if(e.code==='KeyR'){s=start();film=-1;flow=0;approach=0;msg('Follow the red boat.')}
 if(e.code==='KeyM'){muted=!muted;muted?ac.suspend():ac.resume()}
 if(e.code==='KeyP'){film=film<0?0:-1;msg(film<0?'Walk':'Camera track')}
 if(e.code==='KeyE'&&film<0){
  const was=s.level,closed=!s.gate,away=!s.home
  msg(use(s))
  if(was!==s.level)click(s.level===0?3:1,227)
  else if(s.gate&&closed)click(1,410)
  else if(s.home&&away)click(2,126)
 }
})
addEventListener('keyup',e=>keys.delete(e.code))
let last=performance.now()
const input=(a,b)=>Number(keys.has(a))-Number(keys.has(b))
function draw(now){
 requestAnimationFrame(draw)
 let dt=Math.min(.03333,(now-last)*.001);last=now
 if(document.hidden)return
 if(!document.pointerLockElement&&!drag)dt=0
 elapsed+=dt
 if(elapsed>noteUntil)$('place').classList.remove('on')
 const at=film
 let zone=s.zone,home=s.home,level=s.level,drained=s.drain,gate=s.gate,angle=66
 if(film>=0){
  const k=Math.min(5687,Math.floor(film*24))*10
  cam.position.fromArray(track,k);cam.up.fromArray(track,k+6);cam.lookAt(dest.fromArray(track,k+3).add(cam.position));angle=track[k+9]
  zone=film<76.72||film>216.8?'bath':film<95.91?'rim':'canyon'
  home=film>216.8;gate=film>47&&film<216.8
  level=film>192.47?1:film>163.72?0:film>158?1:film>154.68?2:3
  drained=T.MathUtils.smoothstep(film,163,170)
  film=(film+dt)%237
 }else{
  if(!wheel.matrixAutoUpdate)walkProps()
  if((s.z<2.05||approach>0)&&!s.home)approach+=dt
  const a=tick(s,dt,input('KeyW','KeyS'),input('KeyD','KeyA'),keys.has('ShiftLeft')||keys.has('ShiftRight'))
  cam.position.fromArray(a.p);cam.up.fromArray(a.up);cam.lookAt(dest.fromArray(a.f).add(cam.position))
 }
 if(cam.fov!==angle){cam.fov=angle;cam.updateProjectionMatrix()}
 if(level===1&&drained>.88)flow+=dt;else flow=0
 const t=at<0?elapsed:at;clock.value=t;glove.value=Math.pow(Math.max(0,Math.cos((t-135.18)*1.22)),12)
 door.rotation.y+=((gate?1.55:.243)-door.rotation.y)*Math.min(1,dt*7.8)
 needle.quaternion.slerp(rotor.setFromAxisAngle(axis,-.986+(3-level)*1.04).premultiply(base),Math.min(1,dt*3.4))
 wheel.quaternion.slerp(rotor.setFromAxisAngle(axis,(level-3)*1.174).premultiply(base),Math.min(1,dt*3.7))
 flood.position.z=1.35-(1.048*(1-drained)+.05*(level===1))
 high.scene.visible=home;bath.visible=!home;runway.visible=level===1&&drained>.88
 fleet.visible=home||drained>.92
 if(fleet.visible)floatBoats(at<0?flow:Math.max(0,at-(home?216.8:192.47)),home)
 red.quaternion.identity()
 if(home){red.position.set(-1.64+(t*.39)%3.062,2.702,.971);red.rotateX(Math.PI)}
 else if(zone==='canyon'){
  const pos=(film>=0&&film<141)?locate(zone,5.42,-5.24,-17.97):((film>=0?film<170:drained<.91)?locate(zone,-.422,-3.18+.008*Math.sin(6*t),-36.85):locate(zone,-1.35,-5.15,-39.64))
  red.position.set(...pos)
  red.quaternion.copy(upright)
 }else{
  const k=T.MathUtils.smoothstep(approach,0,2.1)
  red.position.set(gate?1.71:.014+.523*k,gate?.154:.025+.003*Math.sin(t*4),.411-.324*k)
  red.rotateY(.12+.21*k*Math.sin(t*.7))
 }
 if(at>=0)animateProps(Math.min(5687,Math.floor(at*24)))
 const turn=at<0?(gate?1:T.MathUtils.smoothstep(approach,1.55,3.2)):T.MathUtils.smoothstep(at,28.35,31.45)
 drops(t,zone,home?0:level/3,turn,at<0?approach>.31:at>24.61&&at<54.12)
 if(vol&&ac.state==='running')vol.gain.setTargetAtTime(home?.013:zone==='canyon'?.019+.024*level:.016,ac.currentTime,.27)
 renderer.render(scene,cam)
}
$('load').hidden=true;$('enter').hidden=false
requestAnimationFrame(draw)

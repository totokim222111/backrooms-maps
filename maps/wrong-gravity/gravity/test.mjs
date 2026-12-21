import {inside,pose,start,use,tick} from './gravity.js'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const track=readFileSync(new URL('../film/path.bin',import.meta.url))
assert.equal(track.length,5688*40)
const data=new Float32Array(track.buffer,track.byteOffset,track.length/4)
assert(data.every(Number.isFinite))
const meta=JSON.parse(readFileSync(new URL('../scene.json',import.meta.url),'utf8'))
const raw=readFileSync(new URL('../film/props.bin',import.meta.url))
assert.equal(raw.length,meta.film.frames*meta.film.nodes.length*12*4)
assert(new Float32Array(raw.buffer,raw.byteOffset,raw.length/4).every(Number.isFinite))
const s=start()
assert.deepEqual(pose(s).p,meta.start)
let jump=0,angle=0
const step=(x,z)=>{
 const l=pose(s)
 const c=Math.cos(s.yaw),sn=Math.sin(s.yaw)
 const r=tick(s,1/60,x*sn-z*c,x*c+z*sn)
 jump=Math.max(jump,Math.hypot(...l.p.map((a,i)=>a-r.p[i])))
 angle=Math.max(angle,Math.acos(Math.min(1,l.up.reduce((a,v,i)=>a+v*r.up[i],0))))
 assert(inside(s),JSON.stringify(s));assert(Math.abs(Math.hypot(...r.gravity)-9.81)<1e-6)
}
const go=(x,z,until=s.zone)=>{
 let k=0
 while((Math.abs(x-s.x)>.039||Math.abs(z-s.z)>.039)&&s.zone===until){
  step(Math.sign(x-s.x)*(Math.abs(x-s.x)>.028),Math.sign(z-s.z)*(Math.abs(z-s.z)>.028))
  assert(++k<1800,'blocked '+JSON.stringify(s))
 }
}
go(-.48,0);go(1.183,0);assert(!inside(s,1.42,0));assert(use(s));go(1.6,0)
assert.equal(s.zone,'bend');go(0,-8.24);assert.equal(s.zone,'rim')
go(0,-9);go(11.16,-9);assert.equal(s.zone,'canyon')
go(0,-36.15);const checkpoint=s.distance;assert(use(s));assert.equal(s.level,0)
assert(!inside(s,-1.74,-37))
for(let k=0;k<199;k++)step(0,0)
go(-1.74,-36.18);go(-1.74,-39.09);go(-1.74,-41.1);go(-5.465,-41.1)
assert(use(s).includes('dry'));assert(!s.home)
go(-1.74,-41.1);go(-1.74,-36.18);go(0,-36.18)
assert(use(s));assert.equal(s.level,1)
go(-1.74,-36.18);go(-1.74,-41.1);go(-5.465,-41.1)
assert(use(s));assert(s.home)
console.log(JSON.stringify({toWheel:checkpoint,solution:s.distance,maxStep:jump,maxTiltDegrees:angle*180/Math.PI,home:s.home}))
assert(jump<.25)

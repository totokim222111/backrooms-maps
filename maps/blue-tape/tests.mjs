import {initial, tick, use} from './stage.mjs'
import assert from 'node:assert/strict'
for(const sign of [-1,1]){
 const s=initial()
 function move(f,r,n){for(let i=0;i<n;i++)tick(s,1/60,f,r,true)}
 move(1,0,81)
 assert(s.z>24.6)
 move(0,sign,12);use(s);use(s)
 assert.equal(s.phase,'anchors')
 move(0,-sign,24);use(s)
 assert(s.left&&s.right)
 move(0,sign,12);move(1,0,1500)
 assert(s.z< -114.2)
 use(s);assert.equal(s.phase,'rewind')
 move(0,0,338);assert.equal(s.phase,'race')
 assert(s.left&&s.right&&s.z===0)
 move(0,0,6962);assert.equal(s.phase,'rewind')
 move(0,0,338);move(1,0,1230)
 s.height=100;use(s);assert.equal(s.phase,'won')
}
console.log('Both orders, duplicate pin, door boundary, wrong height, timeout, retry and completion passed.')

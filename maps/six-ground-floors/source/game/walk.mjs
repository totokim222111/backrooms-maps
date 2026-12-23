// walk.mjs: somebody walks the mall on the simple shapes only. every stair both ways, across every floor, through a shop door, down to the basement
import fs from 'node:fs'; const B = '../../../../viewer/sixth-floor/'; const { Ground, Walker, add, dot, norm, sub, len, cross } = await import(new URL(B + 'body.js', import.meta.url)); const { parse } = await import(new URL(B + 'glb.js', import.meta.url)); const G = await import(new URL('out/gravity/gravity.js', import.meta.url));
const b = fs.readFileSync(new URL('out/six_ground_floors_collision.glb', import.meta.url)), m = parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), T = [];
for (const n of m.nodes) for (const p of m.json.meshes[n.mesh].primitives) { const v = m.read(p.attributes.POSITION), i = m.read(p.indices); for (const k of i) T.push(v[k * 3], v[k * 3 + 1], v[k * 3 + 2]); }
const g = new Ground(new Float32Array(T), new Uint8Array(T.length / 9)), w = new Walker(g), dt = 1 / 60;
// floor frames of the film (x, y, up), z up -> y up
const c = v => [v[0], v[2], -v[1]], X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], neg = v => v.map(q => -q), FR = { 1: [X, Y, Z], 2: [Z, Y, neg(X)], 3: [neg(Z), Y, X], 4: [X, Z, neg(Y)], 5: [X, neg(Z), Y], 6: [neg(X), Y, neg(Z)] };
const wp = (k, u, v, h = 0) => { const [a, b, n] = FR[k]; return c([0, 1, 2].map(i => -36 * n[i] + a[i] * u + b[i] * v + n[i] * h)); }, up = k => c(FR[k][2]), dir = (k, u, v) => c([0, 1, 2].map(i => FR[k][0][i] * u + FR[k][1][i] * v));
function go(p, k, d, sec, run = true, stop = () => false) { w.place(p, up(k), d); let low = 9; for (let i = 0; i < sec * 60; i++) { const a = G.gravityAt(w.centre); w.step(dt, a, { x: 0, z: 1, run, jump: false }); if (stop(w)) break; low = Math.min(low, G.heightAt(w.feet)); } return low; }
let bad = 0; const say = (ok, ...a) => { if (!ok) bad++; console.log(ok ? 'ok  ' : 'BAD ', ...a); };
for (const k of [1, 2, 3, 4, 5, 6]) for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const off of [6, -10]) {
  const at = v ? wp(k, off, v * 22.4, .1) : wp(k, u * 22.4, off, .1), d = dir(k, u, v), low = go(at, k, d, 14, false, w => G.floorAt(w.feet) !== k && G.heightAt(w.feet) < .3); const f = G.floorAt(w.feet); say(f !== k && G.heightAt(w.feet) < 1 && low > -1, `floor ${k} -> ${f}`, 'side', u, v, 'at', off, 'height', G.heightAt(w.feet).toFixed(2), 'lowest', low.toFixed(2), 'up', w.up.map(q => q.toFixed(2)).join(' '));
}
for (const k of [1, 2, 3, 4, 5, 6]) { let q = 0; for (let n = 0; n < 24; n++) { const a = n * Math.PI / 12, low = go(wp(k, 5.6 * Math.cos(a + .2), 5.6 * Math.sin(a + .2), .2), k, dir(k, Math.cos(a), Math.sin(a)), 8); if (low < -.6 && k !== 1 || low < -5.2) q++; } say(!q, `floor ${k}: 24 runs from the plaza,`, q, 'fell through'); }
{ go(wp(1, -11., -.95, .1), 1, dir(1, -1, 0), 12, false); say(G.heightAt(w.feet) < -4.5, 'down to the basement, height', G.heightAt(w.feet).toFixed(2), 'at', w.feet.map(q => q.toFixed(1)).join(' ')); w.look(dir(1, 1, 0)); }
console.log(bad, 'bad of all;', T.length / 9, 'triangles');

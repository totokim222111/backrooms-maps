// node game/ridetest.mjs [map folder]    a ring that paddles towards the next slide, all the way round the eight halls, and one that only drifts
import {readFileSync} from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; const MAP = path.resolve(process.argv[2] || import.meta.dirname + '/out');
globalThis.fetch = async u => { const b = readFileSync(new URL(u)); return {ok: true, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length)}; };
const {load, Ring} = await import(pathToFileURL(MAP + '/ride/ride.js').href), cfg = JSON.parse(readFileSync(MAP + '/scene.json')), map = await load(cfg, pathToFileURL(MAP + '/').href); let bad = 0; const say = (ok, t) => { console.log(ok ? 'ok  ' : 'BAD ', t); if (!ok) bad++; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], sub = (a, b) => a.map((v, i) => v - b[i]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function round(paddle, limit) {
  const r = new Ring(map); let t = 0, last = 0, seen = [0], pool = 0, fast = 0, worst = 0; const log = [];
  while (t < limit) {
    const h = cfg.halls[r.hall], l = r.state === 'float' ? h.lines.find(l => l.enter && (l.pool || 0) === r.pool) : null, to = l ? l.enter.position : h.door ? h.door.position : null; let input = {};
    if (paddle && to && r.state === 'float') { const u = h.pools[r.pool].up, d = sub(to, r.p), side = dot(cross(r.f, u), d), ahead = dot(r.f, d); input = {turn: Math.max(-1, Math.min(1, Math.atan2(side, ahead) * 2)), forward: ahead > 0 ? 1 : 0}; }
    const p0 = r.p, h0 = r.hall, l0 = r.line, s = r.step(1 / 60, input); t += 1 / 60; if (s.hall === h0 && r.line === l0) worst = Math.max(worst, Math.hypot(...sub(r.p, p0)) * 60); fast = Math.max(fast, s.speed); if (!s.position.every(Number.isFinite)) { say(false, 'not a number'); break; }
    if (s.hall !== last) { log.push(`${cfg.halls[last].id} ${t.toFixed(0)}s`); last = s.hall; seen.push(s.hall); if (s.hall === 0) break; }
  } return {seen, t, log, fast, worst, where: [cfg.halls[r.hall].id, r.state, r.p.map(v => v.toFixed(1)).join(' ')]};
}
const a = round(true, 900); say(a.seen.length === 9 && a.seen.at(-1) === 0, `paddling: ${a.log.join(', ')}. Once round in ${a.t.toFixed(0)} s, fastest ${a.fast.toFixed(1)} m/s ${a.seen.length === 9 ? '' : a.where}`);
const b = round(false, 1800); say(b.seen.length >= 7, `drifting without a hand on the paddle: ${b.log.join(', ')} ${b.where}`);
cfg.halls.forEach((h, i) => h.begin.forEach((q, k) => { const r = new Ring(map).begin(i, k); let ok = true; for (let n = 0; n < 1800; n++) { r.step(1 / 60, {forward: Math.sin(n * .01), turn: Math.cos(n * .007)}); if (r.hall !== i || r.state !== 'float') break; const P = h.pools[r.pool]; for (let c = 0; c < 3; c++) if (r.p[c] < P.min[c] - .5 && Math.abs(P.up[c]) < .5 || r.p[c] > P.max[c] + .5 && Math.abs(P.up[c]) < .5) ok = false; for (const B of h.blocks || []) if (r.p[0] > B[0] && r.p[0] < B[2] && r.p[2] > B[1] && r.p[2] < B[3]) ok = false; } say(ok, `${h.id} ${k}: half a minute of paddling about, never outside the pool or in a pillar`); }));
process.exit(bad ? 1 : 0);

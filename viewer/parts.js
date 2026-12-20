// Things that move and places that repeat. Everything here is described in scene.json:
//   loop      [{ axis, min, max, shift }]        past max you are moved back by shift, below min forward by it. The geometry on both sides is the same.
//   movers    { node: { kind: 'turn' | 'slide', open, pivot, at, seconds } }   doors. "turn" is an angle around Y, "slide" a vector. Their collision shapes have the same name.
//   follow    [{ node, base, period, ahead, keep }]  keeps its distance: jumps on by whole periods while you are not looking, and slides along when you come nearer than "keep" metres
//   passages  [{ mover, path }]                  climb through a hatch: the camera follows the path (either way) once the mover is open
//   zones     [{ enter, leave, inside, outside }] places that overlap: the parts named "inside" exist from the moment you step into an "enter" box until you step into a "leave" box, the "outside" ones the rest of the time
//   flipbook  [{ material, files, fps }]         a glowing picture that changes
// A mover of the kind 'watch' turns to face you, but never while you can see it.
export function create({ THREE, Octree, cfg, base, map, solid, camera, body }) {
  const V = a => new THREE.Vector3(...a), mine = (n, name) => n === name || n.startsWith(name + '_c') || n.startsWith(name + '-colonly');
  const find = (root, name, group) => { const r = []; root.traverse(o => { if (mine(o.name, name) && (!group || !o.isMesh || !mine(o.parent?.name || '', name))) r.push(o); }); return r; };
  const shape = objs => objs.map(o => { o.updateWorldMatrix(true, true); const g = new THREE.Group(), c = o.clone(true); c.matrixAutoUpdate = false; c.matrix.copy(o.matrixWorld); g.add(c); g.updateMatrixWorld(true); return new Octree().fromGraphNode(g); });
  const take = name => { const r = find(solid, name, true), s = shape(r); r.forEach(o => o.removeFromParent()); return s; };   // taken out of the static collision
  const movers = Object.entries(cfg.movers || {}).map(([name, m]) => ({ name, ...m, at: V(m.at || m.pivot), now: m.start || 0, to: m.start || 0, nodes: find(map, name, true).map(o => ({ o, p: o.position.clone(), r: o.rotation.y })), solids: take(name) }));
  const follow = (cfg.follow || []).map(f => ({ ...f, period: V(f.period), base: V(f.base), nodes: find(map, f.node, true).filter(o => !/_c\d+$/.test(o.name)), off: new THREE.Vector3(), solids: take(f.node).slice(0, 1) }));
  follow.forEach(f => { find(map, f.node, true).filter(o => /_c\d+$/.test(o.name)).forEach(o => { o.visible = false; }); f.nodes.forEach(o => { o.userData.home = o.position.clone(); }); });
  const loops = (cfg.loop || []).map(l => ({ ...l, axis: V(l.axis), shift: V(l.shift) })), passages = (cfg.passages || []).map(p => ({ ...p, path: p.path.map(V) }));
  const zones = (cfg.zones || []).map(z => { const part = names => names.map(n => { const r = []; map.traverse(o => { if (o.name.startsWith(n + '_') && !o.parent.name.startsWith(n + '_')) r.push(o); }); return { nodes: r, solids: take(n) }; }); return { ...z, inside: part(z.inside), outside: part(z.outside), on: null }; });
  const enter = () => { for (const z of zones) { const p = body.end, hit = b => p.x > b.min[0] && p.x < b.max[0] && p.z > b.min[2] && p.z < b.max[2], on = z.enter.some(hit) || (z.leave.some(hit) ? false : z.on === null ? !!z.start : z.on); if (on === z.on) continue; z.on = on; z.inside.forEach(q => q.nodes.forEach(o => { o.visible = on; })); z.outside.forEach(q => q.nodes.forEach(o => { o.visible = !on; })); } };
  const books = (cfg.flipbook || []).map(b => { const ms = new Set(); map.traverse(o => { if (o.isMesh && o.material.name === b.material) ms.add(o.material); }); const L = new THREE.TextureLoader(), T = b.files.map(f => L.load(base + f, t => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; })); return { ...b, ms: [...ms], T, t: 0 }; });
  const tmp = new THREE.Vector3(), dir = new THREE.Vector3(); let trip = null;
  const pose = m => { if (m.kind === 'watch') return; const e = m.now * m.now * (3 - 2 * m.now); for (const n of m.nodes) { if (m.kind === 'turn') n.o.rotation.y = n.r + m.open * e; else n.o.position.copy(n.p).addScaledVector(tmp.set(...m.open), e); } };
  movers.forEach(pose);
  function push(tree, off, vel) { if (off) body.translate(tmp.copy(off).negate()); const h = tree.capsuleIntersect(body); if (off) body.translate(tmp.copy(off)); if (!h) return; vel.addScaledVector(h.normal, -Math.min(0, h.normal.dot(vel))); body.translate(h.normal.multiplyScalar(h.depth)); }
  function place(f) { const i = Math.round(tmp.copy(body.end).sub(f.base).dot(f.period) / f.period.lengthSq()); f.off.copy(f.period).multiplyScalar(i + f.ahead); f.nodes.forEach(o => o.position.copy(o.userData.home).add(f.off)); f.set = true; }
  const near = (list, where, reach) => { camera.getWorldDirection(dir); let best = null, b = 9; for (const m of list) for (const p of where(m)) { tmp.copy(p).sub(camera.position); const d = tmp.length(); if (d > reach) continue; const s = d + 1.5 * (1 - tmp.dot(dir) / Math.max(d, 1e-3)); if (s < b) { b = s; best = m; } } return best; };
  return {
    movers, follow, get busy() { return !!trip; },
    collide(vel) { for (const m of movers) if (m.now < .4) for (const s of m.solids) push(s, null, vel); for (const f of follow) for (const s of f.solids) push(s, f.off, vel); for (const z of zones) for (const q of z.on ? z.inside : z.outside) for (const s of q.solids) push(s, null, vel); },
    wrap() { enter(); for (const l of loops) { const d = body.end.dot(l.axis), k = d > l.max ? -1 : d < l.min ? 1 : 0; if (!k) continue; body.translate(tmp.copy(l.shift).multiplyScalar(k)); for (const f of follow) { f.off.addScaledVector(l.shift, k); f.nodes.forEach(o => o.position.copy(o.userData.home).add(f.off)); } return true; } return false; },
    key(code) {
      if (code !== 'KeyE' || trip) return; const p = near(passages, q => [q.path[0], q.path[q.path.length - 1]], 2.6);
      if (p) { const m = movers.find(q => q.name === p.mover); if (m) m.to = 1; const back = camera.position.distanceTo(p.path[0]) > camera.position.distanceTo(p.path[p.path.length - 1]); trip = { t: -(m ? (1 - m.now) * (m.seconds || 1) * .8 : 0), m, c: new THREE.CatmullRomCurve3([camera.position.clone(), ...(back ? [...p.path].reverse() : p.path)]), s: p.seconds || 3.2 }; return; }
      const m = near(movers.filter(q => q.kind !== 'watch'), q => q.nodes.map(n => n.o.parent ? n.o.parent.localToWorld(q.at.clone()) : q.at), 2.4); if (m) { m.to = m.to > .5 ? 0 : 1; for (const w of m.with || []) { const q = movers.find(x => x.name === w); if (q) q.to = m.to; } }
    },
    tick(dt) {
      for (const m of movers) if (m.shut > 0 && (m.shut -= dt) <= 0) m.to = 0;
      for (const b of books) { b.t += dt * b.fps; const t = b.T[Math.floor(b.t) % b.T.length]; if (t.image) b.ms.forEach(m => { const q = m.userData.glow || m; if (q.emissiveMap) q.emissiveMap = t; }); }
      for (const m of movers) if (m.now !== m.to) { m.now = Math.min(1, Math.max(0, m.now + Math.sign(m.to - m.now) * dt / (m.seconds || 1))); if (Math.abs(m.now - m.to) < 1e-4) m.now = m.to; pose(m); }
      camera.getWorldDirection(dir); for (const m of movers) if (m.kind === 'watch') for (const n of m.nodes) { n.o.getWorldPosition(tmp).sub(camera.position); const d = Math.hypot(tmp.x, tmp.z); if (d < 16 && d > 1 && (tmp.x * dir.x + tmp.z * dir.z) / d < .3) n.o.rotation.y = n.r + Math.atan2(-tmp.x, -tmp.z) - m.front; }
      for (const f of follow) { const n = f.nodes[0]; if (!n) continue; tmp.copy(f.base).add(f.off).sub(camera.position); const far = Math.hypot(tmp.x, tmp.z), away = (tmp.x * dir.x + tmp.z * dir.z) / Math.max(far * Math.hypot(dir.x, dir.z), 1e-3) < .3; if (!f.set || far > f.period.length() * (Math.abs(f.ahead) + 3) || away) place(f);
        else if (f.keep) { const way = f.period.clone().normalize().multiplyScalar(Math.sign(f.ahead)); tmp.y += 1.6; const d = tmp.dot(way); if (d < f.keep) { f.off.addScaledVector(way, f.keep - d); f.nodes.forEach(o => o.position.copy(o.userData.home).add(f.off)); } } }
      if (trip) { trip.t += dt; const u = Math.min(1, Math.max(0, trip.t / trip.s)), e = u * u * (3 - 2 * u), p = trip.c.getPointAt(e), h = body.end.y - body.start.y; body.end.copy(p); body.start.copy(p); body.start.y -= h; if (u >= 1) { if (trip.m) trip.m.shut = .9; trip = null; } }
    },
    open(name, v = 1) { const m = movers.find(q => q.name === name); if (m) { m.now = m.to = v; pose(m); } }, settle() { body.end.copy(camera.position); enter(); follow.forEach(place); }, enter,
  };
}

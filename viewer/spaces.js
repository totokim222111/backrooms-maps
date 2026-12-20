// Places that bend. The player walks in the flat map, only the picture and the camera follow the warps (maps/<name>/warps/warps.js).
// Used when scene.json has a "spaces" entry. Everything the map needs is in there: which nodes bend how, the drum, the swap of the last corridor, the lattice.
export async function create({ THREE, cfg, base, load, U }) {
  const S = cfg.spaces, W = await import(new URL(S.warps, base).href), uni = { uTheta: { value: S.theta }, uFold: { value: 0 }, uRigid: { value: 0 }, uAlpha: { value: 0 }, uHyperR: { value: S.lattice.hyper_radius }, uHyperC: { value: new THREE.Vector3() } };
  const MODE = { twist: 'bendTwist(wP, objectNormal);', fold: 'bendFold(wP, objectNormal); turnRigid(wP, objectNormal);', rigid: 'turnRigid(wP, objectNormal);' };
  const modeOf = o => { for (let n = o; n; n = n.parent) if (S.regions[n.name]) return S.regions[n.name]; return null; };
  // vertex shader: bend position and normal before three.js puts them on screen
  function shader(s, mode) {
    Object.assign(s.uniforms, uni);
    if (mode === 'hyper') s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${W.HYPER}`)
      .replace('#include <beginnormal_vertex>', `vec3 wP = (instanceMatrix * vec4(position, 1.)).xyz, wN = normalize(mat3(instanceMatrix) * normal); if (uAlpha > 1e-4) { vec3 h = hyper(wP); wN = normalize(hyper(wP + wN * .01) - h); wP = h; } vec3 objectNormal = wN;`)
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * objectNormal;').replace('#include <begin_vertex>', 'vec3 transformed = wP;')
      .replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.); gl_Position = projectionMatrix * mvPosition;');
    else if (MODE[mode]) s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${W.GLSL}`).replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n vec3 wP = position; ${MODE[mode]}`).replace('#include <begin_vertex>', 'vec3 transformed = wP;');
  }
  // ---------------------------------------------------------------- state
  const st = { changed: false, up: false, fold: 0, foldTo: 0, theta: S.theta, thetaTo: S.theta, alpha: 0, spin: false, drum: 0, drumTo: 0, clock: 12812, fall: 0, seenHall: false, tile: 0, tilePlay: 0 };
  const lift = S.swap.lift, D = S.drum, half = D.arc / 2, nodes = {}, mix = []; let north = null, south = null, root = null, tile = null, scene = null;
  const region = p => p.x > 17.9 && p.z > 1.5 && p.z < 25.5 ? 'twist' : p.z >= 25.5 ? 'fold' : p.x < 3.1 && p.z > 1.5 ? 'rigid' : 'flat';
  async function attach(map, patched, sc) {
    scene = sc; root = map; map.traverse(o => { nodes[o.name] = o; if (o.isMesh && modeOf(o)) o.frustumCulled = false; }); nodes[S.swap.to].position.y = -lift; nodes[S.swap.to].updateMatrix(); nodes[S.swap.to].updateMatrixWorld(true);
    // the fallen tile: an animation, played backwards when somebody comes near
    const g = await load(S.tile.file); tile = g.scene; tile.traverse(o => { if (o.isMesh) o.material = patched(o, null); }); nodes[S.swap.to].add(tile); tile.position.set(S.tile.x, lift, S.tile.z); tile.updateMatrix(); const m = new THREE.AnimationMixer(tile), a = m.clipAction(g.animations[0]); a.play(); a.paused = true; mix.push({ m, a, d: g.animations[0].duration }); st.tile = mix[0].d;
    // the endless corridors
    const C = (await load(S.lattice.cells)).scene, parts = {}; C.updateMatrixWorld(true); C.traverse(o => { if (o.isMesh) { let n = o; while (n.parent && n.parent !== C && n.parent.parent !== C) n = n.parent; const k = (o.name + ' ' + (o.parent?.name || '')).match(/(farshut|far|tiny|open|shut|half|skin|door)_/)[1]; (parts[k] ||= []).push(o); } });
    const L = S.lattice, N = L.reach, lists = [{}, {}], M = new THREE.Matrix4(), v = a => new THREE.Vector3(...a);
    for (let f = 0; f < 3; f++) for (let i = -N; i <= N; i++) for (let j = -N; j <= N; j++) if (W.exists(f, i, j)) for (let k = -4 * N; k < 4 * N; k++) {
      const c = W.cell(f, i, j, k), [x, y, z] = c.centre, d = Math.hypot(x - L.eye[0], z - L.eye[2], y - Math.min(L.eye[1], Math.max(L.eye[1] - L.fall, y))), back = z > L.south, kd = W.kind(f, i, j, k), lod = d < L.near ? kd : d < L.middle ? (kd === 'open' ? 'far' : 'farshut') : 'tiny';
      (lists[back ? 1 : 0][lod] ||= []).push(M.makeBasis(v(c.x), v(c.y), v(c.z)).setPosition(...c.origin).clone());
    }
    [north, south] = lists.map(l => { const G = new THREE.Group(); for (const [k, ms] of Object.entries(l)) for (const p of parts[k]) { const I = new THREE.InstancedMesh(p.geometry, patched(p, 'hyper'), ms.length); ms.forEach((m, n) => I.setMatrixAt(n, m)); I.frustumCulled = false; G.add(I); } G.visible = false; scene.add(G); return G; });
    show();
  }
  function show() { nodes[S.swap.from].visible = !st.changed; nodes[S.swap.to].visible = st.changed && st.fall < .5; north.visible = st.changed; south.visible = st.changed && st.fall >= .5; }
  function clocks() { for (const c of S.clocks) { const t = ((st.clock % 43200) + 43200) % 43200; nodes[c.hour].rotation.y = -t / 43200 * 2 * Math.PI; nodes[c.minute].rotation.y = -(t % 3600) / 3600 * 2 * Math.PI; nodes[c.second].rotation.y = -(Math.floor(t) % 60) / 60 * 2 * Math.PI; for (const k of ['hour', 'minute', 'second']) { nodes[c[k]].updateMatrix(); nodes[c[k]].updateMatrixWorld(true); } } }
  function apply() {
    uni.uTheta.value = st.theta; uni.uRigid.value = Math.abs(Math.sin(st.theta / 2)) < 1e-5 ? 0 : st.theta; const f = st.fold; uni.uFold.value = f * f * (3 - 2 * f); uni.uAlpha.value = st.alpha; nodes.drum.rotation.y = st.drum; nodes.drum.updateMatrix(); nodes.drum.updateMatrixWorld(true); mix[0].a.time = st.tile; mix[0].m.update(0); tile.traverse(o => o.updateMatrix()); tile.updateMatrixWorld(true); clocks(); show();
  }
  // ---------------------------------------------------------------- after every physics step
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)); let lastZ = null;
  function drumWall(body, rad) {
    const x = body.start.x - D.x, z = body.start.z - D.z, r = Math.hypot(x, z); if (r > D.radius + rad + .02 || r < 1e-3) return; const a = Math.atan2(-z, x), lo = D.radius - .085 - rad, hi = D.radius + .012 + rad, mar = Math.asin(Math.min(1, rad / D.radius));
    if (r <= lo) return; for (const mid of D.leaves) { const d = wrap(a - (mid + st.drum)); if (Math.abs(d) >= half + mar) continue; let R = r, A = a; if (Math.abs(d) < half) R = r < D.radius - .04 ? lo : hi; else A = mid + st.drum + Math.sign(d) * (half + mar); const nx = D.x + R * Math.cos(A), nz = D.z - R * Math.sin(A); body.translate(new THREE.Vector3(nx - body.start.x, 0, nz - body.start.z)); return; }
  }
  function update(dt, body, vel, rad) {
    const p = body.start, inD = p.x < 3.1 && p.z > -1.7 && p.z < 25.5 && p.y < lift / 2; drumWall(body, rad);
    // the glass is the middle of the loop: whoever has come north through it finds the changed corridor
    if (inD && lastZ !== null && Math.abs(p.x - D.x) < D.radius) { if (lastZ > D.z && p.z <= D.z) st.changed = true; if (lastZ < D.z && p.z >= D.z) st.changed = false; } lastZ = p.z;
    if (st.changed && !st.up && p.x < .2 && p.z < S.swap.z - .2 && p.y < lift / 2) { body.translate(new THREE.Vector3(0, lift, 0)); st.up = true; } else if (st.up && p.x < .2 && p.z > S.swap.z + .2 && p.y > lift - 1) { body.translate(new THREE.Vector3(0, -lift, 0)); st.up = false; }
    const near = Math.hypot(p.x - D.x, p.z - D.z) < 2.9 && p.y < lift / 2; if (near && st.drumTo % Math.PI < .1) st.drumTo += Math.PI / 2; else if (!near && st.drumTo % Math.PI > .1) st.drumTo += Math.PI / 2; st.drum = Math.min(st.drumTo, st.drum + dt * 1.05);
    if (!st.seenHall && p.z > S.fold_at.z && p.x < S.fold_at.x && p.y < lift / 2) { st.seenHall = true; st.foldTo = 1; } st.fold += Math.sign(st.foldTo - st.fold) * Math.min(Math.abs(st.foldTo - st.fold), dt / 11); st.theta += Math.sign(st.thetaTo - st.theta) * Math.min(Math.abs(st.thetaTo - st.theta), dt * .55);
    if (st.spin) { st.alpha += dt * .62; if (st.alpha >= 2 * Math.PI) { st.alpha = 0; st.spin = false; } }
    const past = st.up || (inD && p.z < D.z); st.clock += past ? -dt : dt; if (st.up && !st.tilePlay && Math.hypot(p.x - S.tile.x, p.z - S.tile.z) < 2.6) st.tilePlay = 1; if (st.tilePlay) st.tile = Math.max(0, st.tile - dt);
    // off the edge: through the lattice, and back to the first corridor
    if (st.up && p.y < lift - .6) { st.fall += dt; vel.y = Math.max(vel.y, -11); if (p.y < lift - L_.fall) return 'start'; } return null;
  }
  const L_ = S.lattice, fade = () => st.up && st.fall > 0 ? Math.max(0, 1 - st.fall / 2.6) : Math.min(1, st.dawn ?? 1);
  // ---------------------------------------------------------------- the camera goes where the place is drawn
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), V = a => new THREE.Vector3(...a);
  function bendCamera(cam) { const p = cam.position.clone(), q = cam.quaternion.clone(); if (p.y > lift / 2 || st.up) cam.position.y -= lift; const c = cam.position, reg = st.up ? 'flat' : region(c), F = W.frame([c.x, c.y, c.z], reg, { theta: reg === 'twist' ? st.theta : uni.uRigid.value, fold: uni.uFold.value }); if (reg !== 'flat') { cam.position.set(...F.p); cam.quaternion.premultiply(q4.setFromRotationMatrix(m4.makeBasis(V(F.x), V(F.y), V(F.z)))); } return () => { cam.position.copy(p); cam.quaternion.copy(q); }; }
  function key(code, cam) { if (code === 'KeyF') { st.foldTo = st.foldTo ? 0 : 1; st.seenHall = true; } if (code === 'KeyT' && region(cam.position) !== 'rigid' && !st.up) st.thetaTo = st.thetaTo ? 0 : S.theta; if (code === 'KeyH' && st.up && !st.spin) { st.spin = true; uni.uHyperC.value.set(...S.lattice.hyper_centre); } }
  function reset() { Object.assign(st, { changed: false, up: false, fall: 0, spin: false, alpha: 0, tile: mix[0].d, tilePlay: 0, dawn: 0 }); lastZ = null; }
  function set(s = {}, cam) { Object.assign(st, { changed: false, up: false, fold: 0, theta: S.theta, alpha: 0, drum: 0, tile: mix[0].d, fall: 0, dawn: 1 }, s); st.foldTo = st.fold; st.thetaTo = st.theta; st.drumTo = st.drum; uni.uHyperC.value.set(...S.lattice.hyper_centre); apply(); }
  return { st, S, shader, modeOf, attach, apply, update, bendCamera, key, reset, set, fade, tick(dt) { if (st.dawn !== undefined && st.dawn < 1) st.dawn += dt / 1.2; } };
}

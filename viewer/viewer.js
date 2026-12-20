// Walk through a map. Everything specific to a map comes from maps/<name>/scene.json.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Octree } from 'three/addons/math/Octree.js';
import { Capsule } from 'three/addons/math/Capsule.js';

// a little more contrast and colour than plain AgX, as in the film
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('color = agxDefaultContrastApprox( color );',
  'color = agxDefaultContrastApprox( color ); color = pow(max(color, vec3(0.)), vec3(LOOK_POWER)); color = mix(vec3(dot(color, vec3(.2126, .7152, .0722))), color, LOOK_SAT);')
  .replace('vec3 AgXToneMapping', '#define LOOK_POWER 1.18\n#define LOOK_SAT 1.22\nvec3 AgXToneMapping');

const query = new URLSearchParams(location.search);
const mapName = (query.get('map') || 'mottom-station').replace(/[^\w-]/g, '');
const base = new URL(`../maps/${mapName}/`, import.meta.url).href;
const $ = id => document.getElementById(id);

const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, Number(query.get('dpr')) || 1.5));
renderer.toneMapping = THREE.AgXToneMapping;
renderer.info.autoReset = false;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
const camera = new THREE.PerspectiveCamera(66, 1, 0.05, 220);   // scene.json can ask for a longer view with "far"
camera.rotation.order = 'YXZ';

// ------------------------------------------------------------------ shading
// Baked light (uv1 lightmap or the per-vertex _LIGHT attribute) gives the diffuse part.
// Lamp rows add highlights on every bevel; a box-projected probe adds the rest of the reflections.
const U = {
  lampRow: { value: new THREE.Vector4(0, 0, 1, 0) },   // |x|, height, pitch, first lamp along -z
  lampDim: { value: new THREE.Vector4(0, 0.58, 0.05, 0) }, // count, half length, radius, radiance
  lampColor: { value: new THREE.Color(1, 1, 1) },
  lampDead: { value: new THREE.Vector4(-9, -9, -9, -9) },
  spot: { value: new THREE.Vector4(0, 0, 0, 0) },           // a small lamp beside the hall: |x|, height, z, strength
  hall: { value: new THREE.Vector4(1, 1, 1, 1) },      // half width, crown height, length, floor of the probe box
  probe: { value: new THREE.Vector3() },
  boxLo: { value: new THREE.Vector3() }, boxHi: { value: new THREE.Vector3() }, boxOn: { value: 0 },   // plain box for the reflection probe, used by rooms without a lamp row
  refLight: { value: 1 },
  mirrorMap: { value: null }, mirrorOn: { value: 0 }, screen: { value: new THREE.Vector2(1, 1) },
  trainLight: { value: 0 }, trainPos: { value: new THREE.Vector3(0, 0, 999) },
};

const FRAG_HEAD = /* glsl */`
varying vec3 vWorld; varying vec3 vBaked;
uniform vec4 lampRow, lampDim, lampDead, hall, spot; uniform vec3 lampColor, probe, trainPos, boxLo, boxHi; uniform float boxOn; uniform float refLight, mirrorOn, trainLight; uniform sampler2D mirrorMap; uniform vec2 screen;
float inHall() { return step(abs(vWorld.x), hall.x + .02) * smoothstep(.05, -.05, vWorld.z) * smoothstep(-hall.z - .05, -hall.z + .05, vWorld.z); }
float rowTerm(vec3 n, float side) { vec2 d = vec2(side * lampRow.x, lampRow.y) - vWorld.xy; float r = max(length(d), .25); return max(dot(n.xy, d / r), 0.) / r; }
vec3 lampSpec(vec3 N, vec3 V, vec3 f0, float rough, float side) {
  vec3 R = reflect(-V, N); vec2 d = vec2(side * lampRow.x, lampRow.y) - vWorld.xy; float t = max(dot(d, R.xy) / max(dot(R.xy, R.xy), 1e-4), 0.);
  float zi = vWorld.z + R.z * min(t, 60.); float k = clamp(floor((-zi - lampRow.w) / lampRow.z + .5), 0., lampDim.x - 1.);
  if (any(lessThan(abs(vec4(k) - lampDead), vec4(.5)))) return vec3(0.);
  float zc = -(lampRow.w + k * lampRow.z); vec3 A = vec3(d, zc - vWorld.z);
  vec3 p0 = A - vec3(0., 0., lampDim.y), p1 = vec3(0., 0., 2. * lampDim.y); float a = dot(R, p1); vec3 rp0 = p0 - dot(p0, R) * R, rp1 = p1 - a * R;
  float s = clamp(-dot(rp0, rp1) / max(dot(rp1, rp1), 1e-4), 0., 1.); vec3 P = p0 + p1 * s; vec3 toRay = dot(P, R) * R - P; P += toRay * clamp(lampDim.z / max(length(toRay), 1e-4), 0., 1.);
  float dist = length(P); vec3 L = P / dist, H = normalize(L + V); float nl = max(dot(N, L), 0.), nv = max(dot(N, V), .02), nh = max(dot(N, H), 0.), vh = max(dot(V, H), 0.);
  float al = max(rough * rough, .003), a1 = clamp(al + lampDim.z / (2. * dist), 0., 1.), a2 = clamp(al + lampDim.y / (3. * dist), 0., 1.); float q = nh * nh * (al * al - 1.) + 1.; float D = al * al / (PI * q * q) * (al / a1) * (al / a2);
  float vis = .5 / (nl * sqrt(nv * nv * (1. - al * al) + al * al) + nv * sqrt(nl * nl * (1. - al * al) + al * al) + 1e-4);
  vec3 F = f0 + (1. - f0) * pow(1. - vh, 5.); float omega = 4. * lampDim.y * lampDim.z / max(dist * dist, .05);
  return F * min(D * vis * nl * omega, 1.) * lampDim.w * lampColor;
}
`;

function patch(m, { lit = false, water = false, bend = null } = {}) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); if (bend) spaces.shader(s, bend);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\n varying vec3 vWorld; varying vec3 vBaked; ${lit ? 'attribute vec4 _light;' : ''}`)
      .replace('#include <fog_vertex>', `#include <fog_vertex>\n vWorld = (modelMatrix * vec4(transformed, 1.)).xyz; vBaked = ${lit ? '_light.rgb' : 'vec3(0.)'};`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\n${FRAG_HEAD}`)
      .replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
        'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
        `reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
         if (boxOn > .5) { vec3 r = reflectVec + vec3(1e-5) * sign(reflectVec + 1e-6), t = (mix(boxLo, boxHi, step(0., r)) - clamp(vWorld, boxLo, boxHi)) / r; reflectVec = normalize(mix(normalize(clamp(vWorld, boxLo, boxHi) + r * min(min(t.x, t.y), t.z) - probe), normalize(r), min(length(max(max(boxLo - vWorld, vWorld - boxHi), 0.)) / 1.5, 1.))); }
         else { vec3 p = vWorld, r = reflectVec; float sx = p.x < 0. ? -1. : 1.; p.x *= sx; r.x *= sx;
           vec3 lo = vec3(-hall.x, hall.w, -60.), hi = vec3(hall.x, hall.y, 60.); p.z = mod(p.z - probe.z + .5 * lampRow.z, lampRow.z) - .5 * lampRow.z;
           vec3 t = (mix(lo, hi, step(0., r)) - p) / (r + vec3(1e-5) * sign(r + 1e-6)); float k = min(min(max(t.x, 0.), max(t.y, 0.)), max(t.z, 0.)); vec3 q = p + r * k - vec3(probe.x, probe.y, 0.); reflectVec = normalize(q); }`))
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
        #ifdef USE_NORMALMAP_TANGENTSPACE
        { float tl = clamp(length(texture2D(normalMap, vNormalMapUv).xyz * 2. - 1.), .05, 1.), al = material.roughness * material.roughness, sp = max(2. / (al * al) - 2., 0.), ft = tl / mix(sp, 1., tl); material.roughness = clamp(sqrt(sqrt(2. / (ft * sp + 2.))), material.roughness, 1.); }
        #endif`)
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
        irradiance += vBaked * PI;
        vec3 wN = inverseTransformDirection(normal, viewMatrix), wG = inverseTransformDirection(nonPerturbedNormal, viewMatrix), wV = normalize(cameraPosition - vWorld); float hallK = inHall();
        float g0 = rowTerm(wG, 1.) + rowTerm(wG, -1.), g1 = rowTerm(wN, 1.) + rowTerm(wN, -1.); irradiance *= mix(1., clamp((g1 + .10) / (g0 + .10), .35, 2.2), hallK);
        if (spot.w > 0. && abs(vWorld.x) > hall.x - .6) { vec3 q = vec3(sign(vWorld.x) * spot.x, spot.y, spot.z) - vWorld; float qd = length(q); q /= qd; float k = (1. - hallK) * step(qd, 7.); irradiance *= mix(1., clamp((max(dot(wN, q), 0.) + .12) / (max(dot(wG, q), 0.) + .12), .3, 2.4), k);
          vec3 qh = normalize(q + wV); float al = max(material.roughness * material.roughness, .003), a1 = clamp(al + .04 / qd, 0., 1.), nh = max(dot(wN, qh), 0.), nl = max(dot(wN, q), 0.), nv = max(dot(wN, wV), .05), e = nh * nh * (al * al - 1.) + 1.; vec3 F = material.specularColor + (1. - material.specularColor) * pow(1. - max(dot(wV, qh), 0.), 5.); reflectedLight.directSpecular += k * F * min(al * al / (PI * e * e) * (al / a1) * (al / a1) * .25 / nv * .035 / (qd * qd + .02), 1.) * spot.w * vec3(1., .80, .52) * step(0., nl); }
        float lum = dot(irradiance, vec3(.2126, .7152, .0722)) / refLight; float reach = clamp(lum * 2.2, 0., 1.);
        #ifdef USE_ENVMAP
          iblIrradiance = vec3(0.); radiance *= mix(clamp(lum * 1.2, 0., 1.), 1., .12 * hallK);
        #endif
        ${water ? `{ vec2 uv = gl_FragCoord.xy / screen; uv.y = 1. - uv.y; uv += (wN.xz - wG.xz) * .05; vec3 mir = textureLod(mirrorMap, uv, 1.1 + 8. * material.roughness).rgb; radiance = mix(radiance, mir, mirrorOn * smoothstep(.40, .06, material.roughness)); }` : ''}
        if (lampDim.x > 0.) { vec3 sp = lampSpec(wN, wV, material.specularColor, material.roughness, 1.) + lampSpec(wN, wV, material.specularColor, material.roughness, -1.); reflectedLight.directSpecular += sp * hallK * reach ${water ? '* (1. - mirrorOn * smoothstep(.40, .06, material.roughness))' : ''}; }
        if (trainLight > 0.) { vec3 tl = vec3(clamp(vWorld.x, trainPos.x - 1.2, trainPos.x + 1.2), 1.2, clamp(vWorld.z, trainPos.z - trainPos.y, trainPos.z)) - vWorld; float td = length(tl); irradiance += vec3(1., .86, .62) * trainLight * max(dot(wN, tl / td), 0.) / (td * td + 1.); }`);
    m.userData.shader = s;
  };
  m.customProgramCacheKey = () => `map:${lit}:${water}:${bend}`;
  m.needsUpdate = true;
}

// ------------------------------------------------------------------ loading
const gltf = new GLTFLoader();
const load = (path, bar) => new Promise((ok, no) => gltf.load(base + path, ok, e => { if (bar && e.total) $('bar').style.transform = `scaleX(${e.loaded / e.total})`; }, no));
const cfg = await fetch(base + 'scene.json').then(r => { if (!r.ok) throw new Error(`scene.json: ${r.status}`); return r.json(); });
const tex = new THREE.TextureLoader();
$('name').textContent = cfg.title || mapName;
const sheets = cfg.files.lightmaps || (cfg.files.lightmap ? [{ file: cfg.files.lightmap, scale: cfg.lightmap_scale }] : []);   // several sheets: the first one whose "nodes" prefix fits the object
const [station, solid, spaces, ...lightmaps] = await Promise.all([load(cfg.files.map, true), load(cfg.files.collision), cfg.spaces ? import('./spaces.js').then(m => m.create({ THREE, cfg, base, load, U })) : null, ...sheets.map(s => tex.loadAsync(base + s.file))]);
for (const lightmap of lightmaps) { lightmap.flipY = false; lightmap.channel = 1; lightmap.colorSpace = THREE.SRGBColorSpace; lightmap.anisotropy = 8; lightmap.generateMipmaps = true; lightmap.minFilter = THREE.LinearMipmapLinearFilter; }

const R = cfg.lamp;
if (R) {
  U.lampRow.value.set(R.x, R.height, R.pitch, R.first); U.lampDim.value.set(R.count, R.half_length ?? 0.58, 0.05, R.radiance ?? 34);
  U.lampColor.value.setRGB(...(R.color || [0.95, 1, 0.86])); (R.dead || []).slice(0, 4).forEach((d, i) => U.lampDead.value.setComponent(i, d));
}
U.hall.value.set(cfg.half_width ?? -1, cfg.crown ?? 1, cfg.length ?? 1, cfg.probe_floor ?? -1.1); U.probe.value.set(...(cfg.probe || [4.4, 1.6, -cfg.length / 2]));
if (cfg.probe_box) { U.boxLo.value.set(...cfg.probe_box.min); U.boxHi.value.set(...cfg.probe_box.max); U.boxOn.value = 1; }
if (cfg.far) { camera.far = cfg.far; camera.updateProjectionMatrix(); } U.refLight.value = cfg.reference_light ?? 1;

if (cfg.passage_lamp) U.spot.value.set(...cfg.passage_lamp);
const seen = new Map(); let water = []; const aniso = renderer.capabilities.getMaxAnisotropy();
function dress(o, bend = null) {
  const g = o.geometry, lit = !!g.attributes._light, sheet = !lit && !!g.attributes.uv1 ? sheets.findIndex(s => !s.nodes || s.nodes.some(n => o.name.startsWith(n))) : -1, mapped = sheet >= 0, isWater = /water/.test(o.material.name + o.name) || /overlay/.test(o.material.name) || (cfg.mirror_objects || []).some(n => n === o.name || n === o.parent?.name);
  const key = `${o.material.uuid}:${lit}:${sheet}:${isWater}:${bend}`;
  if (!seen.has(key)) {
    const m = o.material.clone();
    if (mapped) { m.lightMap = lightmaps[sheet]; m.lightMapIntensity = Math.PI * sheets[sheet].scale; }
    for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) if (m[k]) m[k].anisotropy = Math.min(aniso, 8);
    if (m.transparent) { m.depthWrite = false; if (isWater) { m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -2; } }
    patch(m, { lit, water: isWater, bend }); seen.set(key, m);
  }
  if (isWater) water.push(o); return seen.get(key);
}
station.scene.traverse(o => { if (!o.isMesh) return; o.material = dress(o, spaces?.modeOf(o)); o.matrixAutoUpdate = false; o.updateMatrix(); if (water.includes(o)) o.renderOrder = 1; });
scene.add(station.scene); station.scene.updateMatrixWorld(true); if (spaces) await spaces.attach(station.scene, dress, scene);
// the map again, larger by a fixed factor around a fixed point, for places that contain themselves
const lids = []; if (cfg.lid) station.scene.traverse(o => { if (cfg.lid.nodes.includes(o.name)) lids.push(o); });
if (cfg.nested) { const q = station.scene.clone(true), k = cfg.nested.scale, f = cfg.nested.fixed_point; q.scale.setScalar(k); q.position.set(...f.map(v => v * (1 - k))); q.traverse(o => { if (cfg.lid?.nodes.includes(o.name)) lids.push(o); }); scene.add(q); q.updateMatrixWorld(true); }
let lidOpen = false, lidAngle = 0; const moveLid = dt => { if (!lids.length) return; const to = lidOpen ? cfg.lid.max : 0; if (Math.abs(to - lidAngle) < 1e-4) return; lidAngle += Math.sign(to - lidAngle) * Math.min(Math.abs(to - lidAngle), dt * cfg.lid.speed); for (const o of lids) { o.rotation.x = -lidAngle; o.updateMatrixWorld(true); } };
for (const [id, on] of [['train', cfg.train], ['lid', cfg.lid], ['spaces', cfg.spaces], ['movers', cfg.movers]]) document.querySelectorAll(`.${id}`).forEach(e => { e.hidden = !on; });
const EYE = 1.6, RAD = 0.24; const body = new Capsule(new THREE.Vector3(), new THREE.Vector3(), RAD);
solid.scene.updateMatrixWorld(true); const parts = cfg.movers || cfg.loop || cfg.follow || cfg.zones || cfg.flipbook ? (await import('./parts.js')).create({ THREE, Octree, cfg, base, map: station.scene, solid: solid.scene, camera, body }) : null;   // doors, repeating places
const octree = new Octree(); const moving = []; solid.scene.traverse(o => { if ((cfg.spaces?.drum.collision || []).some(n => o.name.startsWith(n))) moving.push(o); }); moving.forEach(o => o.removeFromParent()); octree.fromGraphNode(solid.scene);   // the drum turns, spaces.js handles it

// ------------------------------------------------------------------ reflections
const cubeRT = new THREE.WebGLCubeRenderTarget(512, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
const cube = new THREE.CubeCamera(0.05, 200, cubeRT); cube.position.copy(U.probe.value); const pm = new THREE.PMREMGenerator(renderer);
const tone = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
const tubes = []; if (R) station.scene.traverse(o => { if (/^lamp_\d+/.test(o.name)) tubes.push(o); });   // drawn analytically by lampSpec, so not a second time in the probe
[...water, ...tubes].forEach(w => w.visible = false); for (let i = 0; i < 2; i++) { cube.update(renderer, scene); const env = pm.fromCubemap(cubeRT.texture).texture; seen.forEach(m => { m.envMap = env; m.envMapIntensity = 1; m.needsUpdate = true; }); } [...water, ...tubes].forEach(w => w.visible = true);
renderer.toneMapping = tone;

const mirrorRT = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); U.mirrorMap.value = mirrorRT.texture; const mirrorCam = new THREE.PerspectiveCamera(); const clip = [new THREE.Plane(new THREE.Vector3(0, 1, 0), 0.0)];
function mirror() {
  if (!water.length || camera.position.y < 0.05) { U.mirrorOn.value = 0; return; }
  // reflect the camera in the floor (y = 0): flip the view, then flip the picture back so it lines up with the screen
  mirrorCam.projectionMatrix.copy(camera.projectionMatrix); const S = new THREE.Matrix4().makeScale(1, -1, 1); const w = new THREE.Matrix4().multiplyMatrices(S, camera.matrixWorld).multiply(S);
  mirrorCam.matrixAutoUpdate = false; mirrorCam.matrixWorldAutoUpdate = false; mirrorCam.matrixWorld.copy(w); mirrorCam.matrixWorldInverse.copy(w).invert(); mirrorCam.projectionMatrix.elements[9] *= -1; mirrorCam.projectionMatrixInverse.copy(mirrorCam.projectionMatrix).invert();
  water.forEach(o => o.visible = false); const t = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; renderer.clippingPlanes = clip; U.mirrorOn.value = 0; const glint = U.lampDim.value.w; U.lampDim.value.w = glint * .12;   // tiny tile glints would only sparkle in the puddles
  renderer.setRenderTarget(mirrorRT); renderer.clear(); renderer.render(scene, mirrorCam); renderer.setRenderTarget(null); renderer.clippingPlanes = []; renderer.toneMapping = t; water.forEach(o => o.visible = true); U.mirrorOn.value = 1; U.lampDim.value.w = glint;
}

// ------------------------------------------------------------------ picture
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera)); const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.10, 0.7, 2.2); composer.addPass(bloom); composer.addPass(new OutputPass());
renderer.toneMappingExposure = cfg.exposure ?? 1; scene.fog = cfg.fog ? new THREE.FogExp2(new THREE.Color(...cfg.fog.color), cfg.fog.density) : null;
function size() {
  const w = innerWidth, h = innerHeight; camera.aspect = w / h; camera.fov = w > h ? 62 : 78; camera.updateProjectionMatrix(); renderer.setSize(w, h); composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h);
  const p = renderer.getPixelRatio(); U.screen.value.set(Math.floor(w * p), Math.floor(h * p)); mirrorRT.setSize(Math.ceil(w * p * .6), Math.ceil(h * p * .6));
}
addEventListener('resize', size); size();

// ------------------------------------------------------------------ walking
const vel = new THREE.Vector3(); let ground = false, bob = 0; const keys = new Set(), spawn = cfg.spawn, look = cfg.look ?? 0;
function put(x, y, z, yaw, pitch = 0) { body.start.set(x, y + RAD + .01, z); body.end.set(x, y + EYE, z); vel.set(0, 0, 0); camera.position.copy(body.end); camera.rotation.set(pitch, yaw, 0); }
put(...spawn, look); parts?.enter();
const lock = new PointerLockControls(camera, renderer.domElement); lock.pointerSpeed = 0.8;
$('enter').addEventListener('click', () => { hum(); lock.lock(); }); lock.addEventListener('lock', () => document.body.classList.add('walking')); lock.addEventListener('unlock', () => document.body.classList.remove('walking'));
addEventListener('keydown', e => { if (e.repeat) return; keys.add(e.code); if (e.code === 'KeyR') { spaces?.reset(); put(...spawn, look); } if (e.code === 'KeyT') callTrain(); if (e.code === 'KeyL') lidOpen = !lidOpen; spaces?.key(e.code, camera); parts?.key(e.code); if (e.code === 'KeyM' && audio) audio.state === 'running' ? audio.suspend() : audio.resume(); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
function step(dt) {
  if (parts?.busy) { vel.set(0, 0, 0); camera.position.copy(body.end); return; }
  const f = new THREE.Vector3(); camera.getWorldDirection(f); f.y = 0; f.normalize(); const r = new THREE.Vector3(-f.z, 0, f.x); const k = (a, b) => (keys.has(a) || keys.has(b) ? 1 : 0); const a = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown'), b = k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft'); const v = (keys.has('ShiftLeft') ? 3.6 : 1.7), want = f.multiplyScalar(a).addScaledVector(r, b); if (want.lengthSq() > 1) want.normalize(); want.multiplyScalar(v);
  const q = 1 - Math.exp(-dt * 10); vel.x += (want.x - vel.x) * q; vel.z += (want.z - vel.z) * q; vel.y = ground ? Math.max(vel.y, -.5) : vel.y - 9.8 * dt; if (ground && keys.has('Space')) { vel.y = 4.9; ground = false; }
  body.translate(new THREE.Vector3().copy(vel).multiplyScalar(dt)); const hit = octree.capsuleIntersect(body); ground = false; if (hit) { ground = hit.normal.y > .5; if (!ground) vel.addScaledVector(hit.normal, -hit.normal.dot(vel)); else vel.y = -.4; if (ground && want.lengthSq() < 1e-4) body.translate(new THREE.Vector3(0, hit.depth / hit.normal.y, 0)); else body.translate(hit.normal.multiplyScalar(hit.depth)); }
  if (parts) { parts.collide(vel); parts.wrap(); }
  if (body.end.y < -20) put(...spawn, look); if (spaces?.update(dt, body, vel, RAD) === 'start') { spaces.reset(); put(...spawn, look); } const sp = Math.hypot(vel.x, vel.z); bob += dt * sp * 4.4; camera.position.copy(body.end); camera.position.y += Math.sin(bob) * .010 * Math.min(sp, 2);
}

// ------------------------------------------------------------------ train (separate props put together here)
let train = null, trainT = -1; const T = cfg.train;
async function callTrain() {
  if (!T || trainT >= 0) return; trainT = 0;
  if (!train) {
    const [cab, car] = await Promise.all([load(T.cab), load(T.car)]); train = new THREE.Group(); const L = T.car_pitch;
    for (let i = 0; i < T.cars; i++) { const c = (i ? car : cab).scene.clone(true); c.position.z -= i * L; train.add(c); }
    train.traverse(o => { if (o.isMesh) { const k = 'train:' + o.material.uuid; if (!seen.has(k)) { const m = o.material.clone(); m.envMap = [...seen.values()][0].envMap; m.lightMap = null; m.emissiveIntensity *= .9; m.side = THREE.DoubleSide; if (!m.emissiveMap && m.emissive.getHex() === 0) { m.emissive.copy(m.color); m.emissiveMap = m.map; m.emissiveIntensity = .035; } patch(m); seen.set(k, m); } o.material = seen.get(k); } }); scene.add(train);
  }
  trainT = 0; train.visible = true;
}
function runTrain(dt) { if (trainT < 0 || !train) return; trainT += dt; const z = T.from_z + T.speed * trainT; train.position.set(T.track_x, 0, z); U.trainLight.value = 9; U.trainPos.value.set(T.track_x, T.cars * T.car_pitch, z); if (z > T.to_z + T.cars * T.car_pitch) { trainT = -1; train.visible = false; U.trainLight.value = 0; } if (rumble) { const d = Math.max(0, Math.max(z - T.cars * T.car_pitch - camera.position.z, camera.position.z - z)); rumble.gain.setTargetAtTime(trainT < 0 ? 0 : .9 / (1 + d * d * .004), audio.currentTime, .1); } }

// ------------------------------------------------------------------ room tone
let audio = null, rumble = null;
function hum() {
  if (audio) return; audio = new AudioContext(); const n = audio.sampleRate * 6, b = audio.createBuffer(2, n, audio.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { l = l * .985 + (Math.random() * 2 - 1) * .015; d[i] = l * 6; } for (let i = 0; i < 4000; i++) { const k = i / 4000; d[n - 4000 + i] = d[n - 4000 + i] * (1 - k) + d[i] * k; } }
  const src = () => { const s = audio.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = 4000 / audio.sampleRate; s.start(); return s; }; const bed = audio.createGain(); bed.gain.value = .22; const lp = audio.createBiquadFilter(); lp.frequency.value = 420; src().connect(lp).connect(bed).connect(audio.destination);
  for (const [f, g] of [[100, .012], [200, .006], [300, .0035], [500, .002]]) { const o = audio.createOscillator(), a = audio.createGain(); o.frequency.value = f; a.gain.value = g; o.connect(a).connect(audio.destination); o.start(); }
  rumble = audio.createGain(); rumble.gain.value = 0; const l2 = audio.createBiquadFilter(); l2.frequency.value = 900; src().connect(l2).connect(rumble).connect(audio.destination);
}

// ------------------------------------------------------------------ loop
const clock = new THREE.Clock(); let frames = 0, acc = 0; const shots = cfg.views || {};
function draw() { let back = null; if (spaces) { spaces.apply(); back = spaces.bendCamera(camera); renderer.toneMappingExposure = (cfg.exposure ?? 1) * spaces.fade(); } camera.updateMatrixWorld(); renderer.info.reset(); mirror(); composer.render(); if (back) { back(); camera.updateMatrixWorld(); } }
function loop() { const dt = Math.min(clock.getDelta(), 1 / 30); if (!document.hidden && !window.hold) { for (let i = 0; i < 3; i++) step(dt / 3); runTrain(dt); moveLid(dt); parts?.tick(dt); spaces?.tick(dt); draw(); acc += dt; if (++frames % 60 === 0) { window.stats = { fps: 60 / acc, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }; acc = 0; } } requestAnimationFrame(loop); }
window.viewer = { THREE, scene, camera, renderer, U, put, draw, step, keys, body, shots, callTrain, cfg, bloom, octree, spaces, parts, lid(a) { lidAngle = a; for (const o of lids) { o.rotation.x = -a; o.updateMatrixWorld(true); } }, view(n) { const v = shots[n]; spaces?.set(v.state, camera); for (const m of v.open || []) parts?.open(m); camera.position.set(...v.pos); camera.rotation.set(v.pitch, v.yaw, 0); if (v.fov) { camera.fov = v.fov; camera.updateProjectionMatrix(); } } };
if (query.get('view') && shots[query.get('view')]) { window.hold = true; document.body.classList.add('walking'); viewer.view(query.get('view')); draw(); draw(); }
$('load').remove(); $('enter').hidden = false; document.body.dataset.ready = '1'; loop();

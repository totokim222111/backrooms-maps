// Surfaces, lines, people, sound and film of The Hum.  One rule runs through all of it: waves() says how real a point is.
// Every surface is drawn twice, once as a photograph (linear light, uD = 0) and once as a painting (display colours, uD = 1), each weighted with its share.
export const MATS = ['wall', 'carpet', 'ceil', 'lens', 'base', 'metal', 'door', 'frame', 'paper', 'dark', 'plate', 'peel'];
export const NE = 24, NF = 12, NO = 8;
export const HEAD = `precision highp float; precision highp int; precision highp sampler2D;
uniform vec3 uCam; uniform float uT, uSeed, uBoil, uPx; uniform int uD, uNE; uniform vec4 uEa[${NE}], uEb[${NE}], uEc[${NE}]; uniform vec4 uHum, uPap; uniform sampler2D tG;
uniform vec4 uLat, uLatC; uniform vec3 uSrc; uniform vec3 uAmb; uniform vec4 uOa[${NO}], uOb[${NO}]; uniform int uNO; uniform vec3 uFog; uniform float uFogK;
const float PI = 3.14159265; const vec3 LAMP = vec3(1., .92, .72) * 29.4; const vec3 LUM = vec3(.2126, .7152, .0722);
float hash(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
float ga(float x, float w){ return exp(-x * x / (w * w)); }
// ---- how real is a point, and how much sound lies on it
struct Wave { float m; vec3 g; vec3 push; };
Wave waves(vec3 p, vec2 U){
  Wave o; o.m = uHum.y; o.g = vec3(0.); o.push = vec3(0.); vec4 a = texture(tG, U * .55), b = texture(tG, U * .16 + .37); float spk = smoothstep(.50, .86, texture(tG, U * 1.9).a) * smoothstep(.35, .6, a.a), br = a.g * .55 + b.g * .45 - .5, wob = (vn(p * 2.1) - .5) * .16 + (vn(p * 9. + 7.) - .5) * .035, px = distance(p, uCam) * uPx;
  for (int i = 0; i < uNE; i++) {
    vec3 q = p - uEa[i].xyz; float d = length(q), r = uEa[i].w, R = uEb[i].x, k = clamp(R * .12, .5, 12.), x = r - d + wob * min(k * 1.3, 2.) * min(r * .22, 1.); if (x < -.9 * k) continue;
    float reach = 1. - smoothstep(R * .60, R, d + br * R * .55), old = smoothstep(uEb[i].y, uEb[i].y + uEb[i].z, x + br * uEb[i].z * 1.1);
    o.m = max(o.m, smoothstep(-.015 * k, .015 * k, x) * smoothstep(.30, .52, reach) * (1. - smoothstep(.42, .58, old)) * uEc[i].w);
    float e = uEb[i].w * reach * (1. - .75 * smoothstep(.25, 1., r / R)); if (e < .002) continue; float w = max(.0055 * k, px * .75), sp = .40 + 2.6 * spk * spk, f = x + (vn(p * 7. / k + uEa[i].w * .7) - .5) * .11 * k * min(r * .5, 1.);
    float l = 3.0 * ga(x, w) * sp + .8 * ga(f, w * .7) * sp + .45 * ga(x - .22 * k, w) * sp + .22 * ga(x - .45 * k, w * 1.2); float soft = .10 * exp(-abs(x) / (.05 * k)) + .05 * exp(-max(x, 0.) / (.45 * k)) * step(0., x);
    o.g += uEc[i].rgb * e * (l + soft * .55); o.push += q / max(d, .05) * e * (ga(x - .04 * k, .05 * k) - ga(x + .05 * k, .06 * k));
  }
  float h = 1. - smoothstep(-.18, .18, p.y - uHum.x + br * 2.2 + (vn(vec3(p.xz * .9, 3.)) - .5) * 1.2); o.m = max(o.m, h);
  if (uHum.z > .001) { float f = .5 + .5 * sin(1.5 * length(p - uSrc) - uT * 2.1 + 1.3 * sin(.7 * p.x + .9 * p.z + uT * .6)), s = smoothstep(.47, .53, f + br * .55 + (uHum.z - 1.) * .6); o.m = max(o.m, s); float ed = f + br * .30 + (uHum.z - 1.) * .6 - .5, hz = uHum.z * uHum.z; vec3 hue = .5 + .5 * cos(6.2832 * (vec3(0., .36, .68) + 1.6 * f + .09 * p.y + .05 * p.x - .11 * uT)); hue = mix(vec3(1., .62, .20), hue * hue * 1.5, clamp(hz * 1.1, 0., .85)); o.g += hue * (uHum.z * .12 * ga(ed, .02) + hz * (.34 * ga(ed, .035) + .20 * ga(ed + .10, .012) + .13 * ga(ed + .17, .012) + .07 * ga(ed + .24, .015) + .045 * s)); }
  o.m = clamp(o.m, 0., 1.); return o;
}
// how far the painting has gone back to bare paper
float bare(vec3 p, vec2 U){ if (uPap.w < -5.) return 0.; float br = texture(tG, U * vec2(.35, .5)).g * .7 + texture(tG, U * .11 + .2).g * .3 - .5; float d = distance(p, uPap.xyz); return smoothstep(-.12, .12, uPap.w - d - br * 4.5 - (vn(p * .55) - .5) * 3.); }
// ---- light of the lamps for things that have no light sheet: a lattice of panels in the ceiling. uLat first lamp and pitch, uLatC last index and height (x < 0: no lamps)
vec3 lampAt(vec3 p, vec3 n){ vec3 E = uAmb * (.72 + .28 * n.z); if (uLatC.x < 0.) return E * 3.; vec2 i0 = floor((p.xy - uLat.xy) / uLat.zw + .5); for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { vec2 k = i0 + vec2(i, j); if (k.x < 0. || k.y < 0. || k.x > uLatC.x || k.y > uLatC.y) continue; vec3 l = vec3(uLat.xy + k * uLat.zw, uLatC.z) - p; float d = dot(l, l) + .12; l /= sqrt(d); E += LAMP * .63 * max(l.z, 0.) / d * (max(dot(n, l), 0.) * .86 + .14 * (.5 + .5 * dot(n, l))) / PI; } return E; }
// what a smooth surface sees of them
vec3 lampSpec(vec3 p, vec3 r, float rough){ if (r.z < .02 || uLatC.x < 0.) return uAmb * .35; float t = (uLatC.z - p.z) / r.z; if (t < 0. || t > 60.) return uAmb * .35; vec2 q = p.xy + r.xy * t - uLat.xy, k = clamp(floor(q / uLat.zw + .5), vec2(0.), uLatC.xy), e = abs(q - k * uLat.zw) - vec2(.29, .59); float s = max(rough * rough * t * 1.3, .004), a = (1. - smoothstep(-s, s, e.x)) * (1. - smoothstep(-s, s, e.y)), area = (.58 / (.58 + s)) * (1.18 / (1.18 + s)); return uAmb * .6 + LAMP * a * area * .7; }
float bodies(vec3 p, vec3 n){ float o = 1.; for (int i = 0; i < uNO; i++) { vec3 a = uOa[i].xyz, ba = uOb[i].xyz - a, pa = p - a; float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-5), 0., 1.); vec3 d = h * ba - pa; float l = max(length(d), uOa[i].w), k = max(dot(d / l, n), 0.) * uOa[i].w * uOa[i].w / (l * l); o *= 1. - clamp(k, 0., 1.) * uOb[i].w; } return o; }
vec2 envAB(float nv, float r){ vec4 c = r * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(c.x * c.x, exp2(-9.28 * nv)) * c.x + c.y; return vec2(-1.04, 1.04) * a + c.zw; }
vec3 relief(vec3 P, vec2 U, vec3 ng, vec3 tn){ vec3 dp1 = dFdx(P), dp2 = dFdy(P); vec2 du1 = dFdx(U), du2 = dFdy(U); vec3 q1 = cross(dp2, ng), q2 = cross(ng, dp1), T = q1 * du1.x + q2 * du2.x, B = q1 * du1.y + q2 * du2.y; float im = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec3 n = normalize(T * im * tn.x + B * im * tn.y + ng * max(tn.z, .2)); return dot(n, n) > .5 ? n : ng; }
vec3 bump(vec3 P, vec3 n, float h){ vec3 dx = dFdx(P), dy = dFdy(P), r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1); if (abs(det) < 1e-16) return n; vec3 r = normalize(abs(det) * n - sign(det) * (dFdx(h) * r1 + dFdy(h) * r2)); return dot(r, r) > .5 ? r : n; }
// ---- the painting: tone in three steps with a brushed border, tooth of the paper
vec3 paint(vec3 c, float l, vec2 U, float ao){ vec4 g = texture(tG, U * .31), h = texture(tG, U * 1.1); float q = l + (g.g - .5) * .13 + (h.g - .5) * .06 + (g.b - .5) * .16; vec3 sh = vec3(.66, .53, .47), lo = mix(sh * vec3(.62, .52, .50), sh, smoothstep(.12, .24, q)); vec3 t = mix(lo, vec3(1.), smoothstep(.36, .50, q)); t *= mix(vec3(.92, .88, .82), vec3(1.05, 1.04, .98), clamp(l * .75, 0., 1.)); t = mix(t, t * vec3(1.08, 1.07, 1.02), smoothstep(.92, 1.06, q)); c *= t; return c * mix(vec3(.78, .68, .60), vec3(1.), smoothstep(.25, .8, ao)); }
float tooth(vec2 U, float dist){ float s = log2(max(dist * uPx * 1400., .06)), a = floor(s), f = s - a; return mix(texture(tG, U / exp2(a) * 1.3).r, texture(tG, U / exp2(a + 1.) * 1.3).r, f) - .5; }
const vec3 SHEETP = vec3(.957, .922, .862);
`;

// the place breathes: the same small movement for walls, lines and everything in them
export const WARP = `uniform float uWarp, uTwist, uBend; uniform vec3 uPiv;
vec3 sway(vec3 p, inout vec3 n){ if (uWarp > 0.) { float a = uWarp; p += a * vec3(.085 * sin(.62 * p.y + 1.1 * p.z + uT * 1.15) + .04 * sin(1.7 * p.y - uT * .8), .07 * sin(.55 * p.x - 1.3 * p.z + uT * .95), (.10 * sin(.48 * p.x + .41 * p.y + uT * 1.05) + .05 * sin(.9 * p.y - .7 * p.x - uT * 1.4))); }
  float d = p.y - uPiv.y; if (uTwist != 0.) { float a = uTwist * d * abs(d) / (abs(d) + 5.), c = cos(a), s = sin(a); mat2 r = mat2(c, s, -s, c); p.xz = r * (p.xz - uPiv.xz) + uPiv.xz; n.xz = r * n.xz; }
  if (uBend != 0.) { float k = uBend, a = k * d * abs(d) / (abs(d) + 3.), h = 1. / k - (p.z - uPiv.z), c = cos(a), s = sin(a); p.y = uPiv.y + s * h; p.z = uPiv.z + 1. / k - c * h; n.yz = vec2(c * n.y - s * n.z, s * n.y + c * n.z); } return p; }`;
export const SURFV = `precision highp float; precision highp int; uniform float uT; ${WARP}
in vec3 aP; in vec3 aN; in vec2 aU, aW; invariant gl_Position; uniform mat4 uVP, uM; uniform float uFlip; out vec3 vP, vN, vL, vO; out vec2 vU, vW;
#ifdef INST
in vec4 iA, iB, iC; mat4 im(){ return mat4(iA.x, iB.x, iC.x, 0., iA.y, iB.y, iC.y, 0., iA.z, iB.z, iC.z, 0., iA.w, iB.w, iC.w, 1.); }
#endif
void main(){ mat4 M = uM;
#ifdef INST
  M = uM * im();
#endif
  vL = aP; vO = (M * vec4(aP, 1.)).xyz; vec3 n = mat3(M) * aN, p = sway(vO, n); vP = p; vN = n; vU = aU; vW = aW; if (uFlip > .5) p.z = -p.z; gl_Position = uVP * vec4(p, 1.); }`;
// what a motif opens into: a small corridor with the same wallpaper.  q place in the cell, d direction into the wall (z), returns colour as paint
const INTERIOR = `
vec3 inside(vec2 q, vec3 d, float seed, out float lamp){
  vec2 h = vec2(.118, .135); vec3 o = vec3(q, 0.); vec3 t3 = vec3((sign(d.x) * h.x - o.x) / (abs(d.x) < 1e-4 ? 1e-4 : d.x), (sign(d.y) * h.y - o.y) / (abs(d.y) < 1e-4 ? 1e-4 : d.y), 1.7 / max(d.z, .02)); float t = min(t3.x, min(t3.y, t3.z)); vec3 p = o + d * t; float far = exp(-p.z * 1.05), L; lamp = 0.; vec3 c; float cell = .21;
  float lz = abs(fract(p.z / cell) - .5) * cell;
  if (t == t3.y && d.y > 0.) { c = vec3(.70, .52, .24); float a = (1. - smoothstep(.026, .029, abs(p.x))) * (1. - smoothstep(.040, .044, lz)); lamp = a; c = mix(c, vec3(1., .95, .70), a); L = .75; }
  else if (t == t3.y) { c = vec3(.40, .22, .09) * (.85 + .3 * vn(p * 160. + seed)); L = .8; }
  else if (t == t3.x) { c = texture(tP, vec2(p.z * 3.1 + seed, p.y * 3.1)).rgb; L = .62 + .38 * ga(lz, .07); }
  else { c = texture(tP, vec2(p.x * 3.1 + .06, p.y * 3.1 + seed)).rgb * 1.05; L = .8; }
  return mix(vec3(.80, .52, .12), c * L, far) * (1. + .0 * lamp);
}`;
export const surfF = (mat, o = {}) => HEAD + `#define M_${mat}
${o.band ? '#define BAND' : ''}
in vec3 vP, vN, vL, vO; in vec2 vU, vW; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; uniform sampler2D tL, tC, tP, tN, tM, tMir; uniform float uDim, uOpen, uWet, uLensOn; uniform vec2 uRes; uniform int uNF, uSt[13]; uniform vec4 uFr[${NF}]; uniform vec3 uFc; uniform vec4 uTint, uCut, uPort; uniform int uMirror; uniform vec2 uWobble;
${INTERIOR}
float lineAt(float d, float w){ float f = fwidth(d) + 1e-5; return 1. - smoothstep(w, w + f * 1.2, abs(d)); }
void main(){
  if (uMirror == 1 && vP.z < .002) discard;
#ifdef INST
  if (vL.z > 2.695) discard;
#endif
  if (uPort.y > uPort.x && uCam.y < uPort.w) { float k = (uPort.w - uCam.y) / (vO.y - uCam.y); if (k < 0. || k > 1.) discard; vec3 q = mix(uCam, vO, k); if (q.x < uPort.x || q.x > uPort.y || q.z > uPort.z || q.z < -.02) discard; } if (uCut.w > 1.5) { if (vO.y > uCut.z) { vec3 c = mix(uCam, vO, (uCut.z - uCam.y) / (vO.y - uCam.y)); if (c.x > uCut.x && c.x < uCut.y && c.z < 2.06) discard; } } else if (uCut.w > .5 && vO.x > uCut.x && vO.x < uCut.y && vO.y > uCut.z) discard;
  vec3 ng = normalize(vN), v = (uMirror == 1 ? vec3(uCam.xy, -uCam.z) : uCam) - vP; float dist = length(v); v /= dist; bool wall = abs(vN.z) < .5;
  Wave w = waves(vO, vU); float st = -1.; int state = -1;
#ifdef BAND
  { int n = 0; float px = dist * uPx; vec3 g = vec3(0.); float wob = (vn(vO * 1.7) - .5) * .22, bb = texture(tG, vU * .5).g - .5; for (int i = 0; i < uNF; i++) { float x = uFr[i].w - distance(vO, uFr[i].xyz) + wob; n += x > 0. ? 1 : 0; float wd = max(.0085, px * .75), sk = smoothstep(.50, .86, texture(tG, vU * 1.9).a), sp = .45 + 2.4 * sk * sk; g += 1.7 * ga(x, wd) * sp + .55 * ga(x + (vn(vP * 14.) - .5) * .13, wd * .7) * sp + .26 * ga(x - .26, wd) + .13 * ga(x - .52, wd * 1.3) + .07 * exp(-abs(x) / .10); } state = uSt[n]; w.m = max(w.m * 0., state == 0 ? 0. : 1.); w.g += uFc * g; }
#endif
  float m = uMirror == 1 ? 1. : w.m, mine = uD == 1 ? 1. - m : m; S = vec4(uD == 1 ? vec3(0.) : w.g, 1.); O = vec4(0.); if (mine < .002) return;
  vec4 LM = texture(tL, vW); vec3 E = LM.rgb * uDim; float ao = clamp(LM.a, 0., 1.), body = bodies(vO, ng), l = dot(LM.rgb, LUM) * 1.35; vec4 g1 = texture(tG, vU * .22), g2 = texture(tG, vU * .9 + .4); float cloud = texture(tG, vU * .083 + .11).b * .65 + g1.b * .35;
  vec3 c, n = ng; float rough = .8, spec = 1., lineD = 0., lensA = 0.; vec3 emi = vec3(0.); float pap = uD == 1 ? bare(vO, vU) : 0.;
  // ------------------------------------------------ what it is made of
#if defined(M_wall) || defined(M_peel)
  vec2 U = vU / 1.6; vec4 nt = texture(tN, U); vec3 tn = nt.xyz * 2. - 1.; float z = vU.y, hole = 0., pm = -1., low = smoothstep(.55, .0, z);
  #ifdef M_wall
  pm = cloud + .05 * (g2.r - .5) + .12 * (g1.r - .5) + (.30 - z) * .40 - .66; pm = max(pm, texture(tG, vU * .061 + .7).b * .8 + .25 * (g1.b - .5) + .03 * (g2.r - .5) - .70 - smoothstep(1.2, 2.6, z) * .05); hole = smoothstep(0., .006, pm);
  #endif
  if (uD == 1) { c = texture(tP, U).rgb; c = mix(c, vec3(.80, .66, .42) * (.94 + .12 * g2.g), hole); lineD = max(lineD, hole > .0 ? lineAt(pm, .0035) * .8 : 0.); c *= 1. - .16 * low * smoothstep(.45, .62, cloud); }
  else { c = lin(texture(tC, U).rgb); c = mix(vec3(dot(c, LUM)), c, .74) * vec3(.98, 1.06, 1.25); float st_ = smoothstep(.50, .74, cloud), run = smoothstep(.58, .80, texture(tG, vec2(vU.x * .9, vU.y * .05)).b) * smoothstep(1.2, 2.7, z); c *= mix(vec3(1.), vec3(.66, .55, .40), clamp(st_ * .75 + run * .5 + low * .55 * smoothstep(.35, .7, cloud) + (1. - ao) * .55, 0., 1.)); c = mix(c, vec3(.36, .29, .19) * (.75 + .5 * g2.r) * (.8 + .4 * g1.b), hole); rough = mix(nt.a, .95, hole); tn = mix(tn, vec3(0., 0., 1.), hole * .8); n = relief(vP, vU, ng, tn); n = bump(vP, n, -hole * .0022 + (g2.r - .5) * .0012 * hole); spec = 1. - .7 * hole; float lip = ga(pm, .010) * (1. - hole); c *= 1. + .25 * lip; c *= 1. - .45 * ga(pm - .012, .012) * hole; E *= clamp(tn.z + tn.y * .7, .45, 1.5); }
#elif defined(M_carpet)
  float k = smoothstep(.42, .58, texture(tG, vU * .071).b); vec2 U = vU / 1.6, U2 = vec2(-vU.y, vU.x) / 1.6 + .43; vec4 n1 = texture(tN, U), n2 = texture(tN, U2); vec3 a1 = n1.xyz * 2. - 1., a2 = n2.xyz * 2. - 1.; a2 = vec3(a2.y, -a2.x, a2.z); vec3 tn = mix(a1, a2, k);
  if (uD == 1) { c = mix(texture(tP, U).rgb, texture(tP, U2).rgb, k); c *= .92 + .22 * (cloud - .3); }
  else { c = mix(lin(texture(tC, U).rgb), lin(texture(tC, U2).rgb), k) ; c = mix(vec3(dot(c, LUM)), c, .62) * vec3(1.75, 1.66, 1.50); c *= mix(1.25, .55, smoothstep(.36, .70, cloud)); rough = .95; n = relief(vP, vU, ng, tn); E *= clamp(.35 + .75 * tn.z + .25 * (tn.x + tn.y), .4, 1.45); spec = .25; }
#elif defined(M_ceil)
  vec2 q = vU / .6, id = floor(q), f = fract(q); float h1 = hash(vec3(id, 1.)), h2 = hash(vec3(id, 2.)); vec2 e = min(f, 1. - f) * .6; float bar = min(e.x, e.y), s = smoothstep(.80, .97, h1); vec2 t = h2 < .25 ? f : h2 < .5 ? vec2(1. - f.y, f.x) : h2 < .75 ? 1. - f : vec2(f.y, 1. - f.x); vec2 tu = s > 0. ? t : t * .74 + vec2(0., .02); tu.y = tu.y; float stain = smoothstep(.56, .68, texture(tG, vU * .047 + .31).b);
  if (uD == 1) { c = mix(textureLod(tP, tu, 8.).rgb, textureGrad(tP, tu, dFdx(vU) / .6, dFdy(vU) / .6).rgb, .55) * vec3(.80, .70, .50) * (.96 + .08 * h2); c = mix(c, c * vec3(.80, .66, .46), stain * .8); float fw = fwidth(vU.x) + fwidth(vU.y), fade = 1. - smoothstep(.05, .22, fw); lineD = max(lineAt(bar - .012, .0016), lineAt(bar - .0, .0012) * .0) * fade * .85 + (1. - fade) * .10; c = mix(c, vec3(.90, .80, .58) * .86, (1. - smoothstep(.011, .012 + fw, bar)) * fade * .6); vec2 kq = (vO.xy - uLat.xy) / uLat.zw; vec2 kk = abs((kq - clamp(floor(kq + .5), vec2(0.), uLatC.xy)) * uLat.zw) - vec2(.3, .6); float ld = length(max(kk, 0.)); c = mix(c, vec3(1., .90, .60), .42 * exp(-ld * 3.2) * uLensOn); l = l * .5 + .42; }
  else { vec4 nt = textureGrad(tN, tu, dFdx(vU) / .6, dFdy(vU) / .6); vec3 tn = nt.xyz * 2. - 1.; c = mix(lin(textureLod(tC, tu, 8.).rgb), lin(textureGrad(tC, tu, dFdx(vU) / .6, dFdy(vU) / .6).rgb), .26) * vec3(1.12, 1.08, .96) * (.90 + .20 * h2); c = mix(c, c * vec3(.55, .40, .22), stain * .85); n = relief(vP, vU, ng, tn); float b = 1. - smoothstep(.0112, .0128, bar); c = mix(c, vec3(.60, .54, .40), b); c *= 1. - .75 * (1. - b) * exp(-(bar - .012) / .006); rough = mix(.95, .45, b); n = normalize(mix(n, ng, b)); spec = .5 + b; vec2 sg = vec2(.5) - f; n = normalize(n + vec3(sg * .05 * (h1 - .3) * (1. - b), 0.)); }
#elif defined(M_lens)
  float on = vU.y < 1.5 ? uLensOn : 0.; vec2 q = vec2(vU.x, fract(vU.y)); float tube = exp(-pow((abs(q.x - .5) - .20) / .15, 2.)); if (uD == 1) { c = mix(vec3(.80, .72, .50), vec3(1., .965, .78) * (.97 + .05 * tube), on); l = 1.; ao = 1.; lineD = 0.; } else { vec2 pr = abs(fract(q * vec2(44., 88.)) - .5); c = vec3(.55, .5, .4); E *= .4; float nv = max(dot(ng, v), 0.); emi = LAMP * on * (.52 + .55 * tube) * (.55 + .45 * nv) * (.92 + .16 * smoothstep(.2, .5, max(pr.x, pr.y))) * uDim; lensA = on; spec = .3; rough = .3; }
#elif defined(M_door) || defined(M_frame) || defined(M_base)
  #ifdef M_door
  vec3 col = vec3(.235, .118, .046), pc = vec3(.60, .345, .13); vec2 d1 = abs(vU - vec2(.454, .56)) - vec2(.314, .36), d2 = abs(vU - vec2(.454, 1.48)) - vec2(.314, .40); float sd = min(max(d1.x, d1.y), max(d2.x, d2.y)), dep = smoothstep(0., -.03, sd); vec2 gU = vU;
  #elif defined(M_frame)
  vec3 col = vec3(.165, .082, .030), pc = vec3(.47, .26, .10); float dep = 0.; vec2 gU = vU.x > 1e3 ? vU : (fwidth(vU.x) > fwidth(vU.y) ? vU : vU.yx);
  #else
  vec3 col = vec3(.130, .062, .022), pc = vec3(.42, .21, .085); float dep = 0.; vec2 gU = vU.yx * vec2(1., .5);
  #endif
  float wfw = fwidth(gU.x) + fwidth(gU.y) * .1, wk = .55 * vn(vec3(gU * vec2(5., .7), 2.)) + .06 * gU.y, gr = .5 + .55 * (vn(vec3(gU.x * 34. + wk * 9., gU.y * .8, 1.)) - .5) * (1. - smoothstep(.01, .03, wfw)) + .45 * (vn(vec3(gU.x * 120. + wk * 14., gU.y * 2.2, 4.)) - .5) * (1. - smoothstep(.003, .009, wfw)) + .35 * (vn(vec3(gU.x * 420., gU.y * 7., 7.)) - .5) * (1. - smoothstep(.001, .003, wfw)) + .35 * (vn(vec3(gU.x * 7. + wk * 3., gU.y * .5, 11.)) - .5), sc = texture(tG, gU * 1.7).a; if (uD == 1) { c = pc * (.90 + .24 * gr); } else { c = col * 1.45 * (.50 + 1.0 * gr) * mix(1., .55, (1. - ao)); c = mix(c, vec3(.34, .26, .16), smoothstep(.74, .84, sc) * .35); rough = .42 + .25 * gr; n = bump(vP, ng, dep * -.006 + (gr - .5) * .0010); }
#elif defined(M_metal)
  if (uD == 1) c = vec3(.80, .70, .48); else { c = vec3(.50, .45, .33); rough = .35; }
  #ifndef BAND
  if (vU.x == 0. && vU.y == 0.) { if (uD == 1) c = vec3(.86, .62, .22); else { c = vec3(.75, .50, .18); rough = .25; spec = 8.; } }
  #endif
#elif defined(M_plate)
  vec2 a = abs(vU - .5); float s = max(smoothstep(.012, .0, abs(abs(vU.y - .5) - .2) - .11) * smoothstep(.02, 0., abs(abs(vU.x - .5) - .12) - .03), 0.); if (uD == 1) c = mix(vec3(.90, .80, .55), vec3(.25, .13, .06), s); else { c = mix(vec3(.52, .44, .28), vec3(.02), s); rough = .4; }
#else
  if (uD == 1) { c = SHEETP * vec3(.97, .93, .84) * (.95 + .10 * g2.g); lineD = .12 * smoothstep(.62, .80, texture(tG, vU * vec2(.4, 1.3)).g); } else { c = vec3(.56, .48, .34) * (.86 + .28 * g1.b) * (.94 + .12 * g2.r); rough = .9; n = bump(vP, ng, (g2.r - .5) * .0012); }
#endif
  #ifdef INST
  { float y = vL.y, fo = mix(1.5, .30, smoothstep(0., 14., y)); E *= fo; l *= mix(1.15, .6, smoothstep(1., 12., y)); }
#endif
  // ------------------------------------------------ the painting
  if (uD == 1) {
#if defined(M_wall) || defined(M_peel)
    if (uOpen > 0.) { vec4 mo = texture(tM, vU / 1.6); vec2 cell = vU / .4; float col_ = floor(cell.x); cell.y += mod(col_, 2.) > .5 ? .5 : 0.; vec2 q = (fract(cell + vec2(0., .0)) - .5); q.y = fract(cell.y + .5 + (mod(col_, 2.) > .5 ? 0. : 0.)) - .5; float gate = clamp(uOpen * 1.5 - .5 * vn(vec3(floor(cell + vec2(0., .5)), 3.)), 0., 1.); float sd = (mo.b - .5) * .24, a = smoothstep(.0, .004, sd - .052 + .100 * gate + .004); if (a > 0.) { vec3 T = abs(ng.x) > .5 ? vec3(0., sign(ng.x), 0.) : vec3(-sign(ng.y), 0., 0.); vec3 d = vec3(dot(-v, T), -v.z, dot(v, ng)); float lp; vec3 ic = inside(q * .4, d, hash(vec3(floor(cell), 5.)), lp); c = mix(c, ic, a); l = mix(l, 1., a); ao = mix(ao, 1., a); lineD = max(lineD * (1. - a), lineAt(sd - .052 + .100 * gate, .0022)); } }
#endif
    c = paint(c, l * mix(.55, 1., body), vU, ao); c = mix(c, vec3(.50, .27, .13), lineAt(body - .62, .0) * 0.); float tt = tooth(vU, dist); c *= 1. + .07 * tt; c = mix(c, vec3(.86, .60, .20), (1. - exp(-dist * .0085)) * .75); c = mix(c, vec3(.16, .075, .03), clamp(lineD, 0., 1.) * .85);
    vec3 pc2 = SHEETP * (1. + .030 * tt); c = mix(c, pc2, pap); O = vec4(clamp(c, 0., 1.) * mine, mine); return;
  }
  // ------------------------------------------------ the photograph
#ifdef BAND
  if (state == 2) { float hh = wall ? vU.y : 0., dq = vn(vO * 1.15 + 3.) * .55 + vn(vO * 2.9 + 8.) * .28 + vn(vO * 7.3) * .12 + .10 * (g1.b - .5) + (wall ? .30 - .20 * hh : .06), d1 = smoothstep(.48, .56, dq) * .45 + smoothstep(.66, .80, dq) * .55 + .35 * ga(dq - .555, .012) + .30 * ga(dq - .47, .010), run = texture(tG, vec2(vU.x * 1.3, vU.y * .07)).b; c *= mix(vec3(.80, .72, .58), vec3(.22, .17, .10), clamp(d1 * .82 + (wall ? smoothstep(.5, .75, run) * .5 : 0.), 0., 1.)); E *= vec3(.62, .66, .56) * (.80 + .20 * smoothstep(.25, .55, vn(vec3(floor(vO.y / 3.6) * 7.3, uT * 3.1, 1.)))); }
  if (state == 3) { E *= .012; emi *= .0; }
#endif
#if defined(M_wall) || defined(M_peel)
  if (uHum.w > 0.) { vec2 q = vU; float t = uT * .55, a = sin(q.x * 2.3 + q.y * 1.9 - t) + sin(-q.x * 2.1 + q.y * 2.2 + t * .8 + 1.3 * sin(q.x * .7)) + .6 * sin(q.x * 5.1 - q.y * 3.7 + t * 1.7), b = pow(clamp(a * .30 + .40, 0., 1.), 3.); E *= 1. + uHum.w * (b * 2.1 - .42) * vec3(1., .86, .50); n = bump(vP, n, a * .010 * uHum.w); }
  if (uOpen > 0.) { vec4 mo = texture(tM, vU / 1.6); vec2 cell = vU / .4; float cx = floor(cell.x); cell.y += mod(cx, 2.) > .5 ? .5 : 0.; vec2 q = vec2(fract(cell.x) - .5, fract(cell.y + .5) - .5); float gate = clamp(uOpen * 1.5 - .5 * vn(vec3(floor(cell + vec2(0., .5)), 3.)), 0., 1.), sd = (mo.b - .5) * .24, a = smoothstep(.0, .004, sd - .052 + .100 * gate + .004); if (a > 0.) { vec3 T = abs(ng.x) > .5 ? vec3(0., sign(ng.x), 0.) : vec3(-sign(ng.y), 0., 0.); float lp; vec3 ic = lin(inside(q * .4, vec3(dot(-v, T), -v.z, dot(v, ng)), hash(vec3(floor(cell), 5.)), lp)); c *= 1. - a; emi += a * (ic * .62 + lp * LAMP * .10); spec *= 1. - a; } c *= 1. - .6 * ga(sd - .052 + .100 * gate + .004, .006) * (1. - a); }
#endif
  if (dot(w.push, w.push) > 1e-6) n = normalize(n - w.push * .55);
  E *= body; float nv = clamp(dot(n, v), .03, 1.); vec2 ab = envAB(nv, rough); float so = smoothstep(.0, .6, l) * (.35 + .65 * ao) * body; vec3 r = reflect(-v, n); vec3 sp = lampSpec(vO, r, rough) * (.04 * ab.x + ab.y) * spec * so * uDim;
#ifdef BAND
  if (state == 3) sp *= .01;
#endif
  vec3 x = c * E + sp + emi + c * w.g * 2.4;
#if defined(M_carpet)
  float wet = uWet;
  #ifdef BAND
  wet = state == 2 ? 1. : 0.;
  #endif
  if (wet > 0. && uMirror == 0) { float pd = smoothstep(.36, .52, cloud + .16 * (g1.r - .5) + (wet - 1.) * .4); x *= mix(1., .42, smoothstep(0., .6, pd)); if (pd > .02) { vec2 rp = vec2(0.); float z = vn(vec3(vP.xy * 3., uT * .9)), z2 = vn(vec3(vP.xy * 3. + 9., uT * .9)); rp = (vec2(z, z2) - .5) * .020 + w.push.xy * .05; vec2 su = gl_FragCoord.xy / uRes + rp * (1. + 2. / max(dist, .6)); vec3 mi = texture(tMir, clamp(su, .002, .998)).rgb; float F = .035 + .965 * pow(1. - max(dot(ng, v), 0.), 5.); x = mix(x, x * .75 + mi * F * 1.35, pd); } }
#endif
  float fo = 1. - exp(-uFogK * dist); x = mix(x, uFog * uDim, fo); O = vec4(min(x, vec3(120.)) * mine, mine);
}`;

// ------------------------------------------------------------------ ink: every contour is a strip that a hand could have drawn
export const INKV = `precision highp float; precision highp int; uniform float uT, uBoil, uPx; uniform vec3 uCam; ${WARP}
in vec2 aQ; in vec3 iP, iQ; in float iW; uniform mat4 uVP, uM; uniform vec2 uRes; uniform float uInkW, uPen; out vec3 vP; out vec4 vI; out vec2 vU;
#ifdef INST
in vec4 iA, iB, iC; mat4 im(){ return mat4(iA.x, iB.x, iC.x, 0., iA.y, iB.y, iC.y, 0., iA.z, iB.z, iC.z, 0., iA.w, iB.w, iC.w, 1.); }
#endif
float h1(float n){ return fract(sin(n) * 43758.5453); } float n1(float x, float s){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h1(i * 1.37 + s), h1((i + 1.) * 1.37 + s), f); }
void main(){ mat4 M = uM;
#ifdef INST
  M = uM * im();
#endif
  vec3 nn = vec3(0.), a = (M * vec4(iP, 1.)).xyz, b = (M * vec4(iQ, 1.)).xyz, oa = a, ob = b; a = sway(a, nn); b = sway(b, nn); float L = distance(a, b), s = dot(iP, vec3(12.99, 78.2, 37.7)) + dot(iQ, vec3(3.1, 9.7, 21.3)); s = fract(s * .0137) * 100.; vec3 e = (b - a) / max(L, 1e-5); float ov = min(.045, L * .12) * h1(s + 3.);
  a -= e * ov; b += e * min(.045, L * .12) * h1(s + 5.); vec4 A = uVP * vec4(a, 1.), B = uVP * vec4(b, 1.); float nr = .03; if (A.w < nr && B.w < nr) { gl_Position = vec4(2., 2., 2., 1.); vP = a; vI = vec4(0.); vU = vec2(0.); return; } float ta = 0., tb = 1.; if (A.w < nr) ta = (nr - A.w) / (B.w - A.w); if (B.w < nr) tb = 1. - (nr - B.w) / (A.w - B.w);
  float t = mix(ta, tb, aQ.x); vec3 p = mix(a, b, t); float u = t * L; float bo = floor(uBoil); p += (vec3(n1(u * 2.3, s), n1(u * 2.3, s + 11.), n1(u * 2.3, s + 23.)) - .5) * .010; p += (vec3(n1(u * 5. + bo * 7.1, s + bo), n1(u * 5. + bo * 3.3, s + 2. * bo), n1(u * 5., s + 5. * bo)) - .5) * .0035; vec3 c = uCam - p; float d = length(c); p += c / d * (.004 + .0022 * d); vec4 P = uVP * vec4(p, 1.);
  vec2 sa = (uVP * vec4(mix(a, b, clamp(t - .01, ta, 1.)), 1.)).xy, dir; vec4 P2 = uVP * vec4(p + e * .02, 1.); dir = (P2.xy / P2.w - P.xy / P.w) * uRes; dir = length(dir) > 1e-6 ? normalize(dir) : vec2(1., 0.); vec2 nrm = vec2(-dir.y, dir.x);
  float wd = iW * uInkW * (.75 + 2.1 / (1. + d * .42)) * (uRes.y / 1080.) * (.55 + .9 * n1(u * 1.7 + 3., s + 7.)) * smoothstep(-.02, .05, min(t, 1. - t) * max(L, .2) + .03 * h1(s)); wd *= uPen; float hw = max(wd, .55) + .8; vI = vec4(aQ.y * hw, wd, min(1., wd / .55) * mix(1., .40, smoothstep(9., 46., d)), s); vP = mix(oa, ob, t); vU = vec2(u, aQ.y); P.xy += nrm * aQ.y * hw / uRes * 2. * P.w; gl_Position = P; }`;
export const INKF = HEAD + `in vec3 vP; in vec4 vI; in vec2 vU; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; uniform float uKeep; uniform int uNF, uSt[13]; uniform vec4 uFr[${NF}]; uniform vec4 uCut, uPort; uniform float uBandOn;
void main(){ if (uCut.w > 1.5) { if (vP.y > uCut.z) { vec3 c = mix(uCam, vP, (uCut.z - uCam.y) / (vP.y - uCam.y)); if (c.x > uCut.x && c.x < uCut.y && c.z < 2.06) discard; } } else if (uCut.w > .5 && vP.x > uCut.x && vP.x < uCut.y && vP.y > uCut.z) discard; if (uPort.y > uPort.x && uCam.y < uPort.w) { float k = (uPort.w - uCam.y) / (vP.y - uCam.y); if (k < 0. || k > 1.) discard; vec3 q = mix(uCam, vP, k); if (q.x < uPort.x || q.x > uPort.y || q.z > uPort.z || q.z < -.02) discard; } Wave w = waves(vP, vP.xy + vP.z); float m = w.m; if (uBandOn > .5) { int n = 0; float wob = (vn(vP * 1.7) - .5) * .22; for (int i = 0; i < uNF; i++) n += uFr[i].w - distance(vP, uFr[i].xyz) + wob > 0. ? 1 : 0; m = uSt[n] == 0 ? 0. : 1.; }
  float a = (1. - smoothstep(vI.y * .5 - .35, vI.y * .5 + .65, abs(vI.x))) * vI.z; float pa = bare(vP, vP.xy + vP.z), gr = texture(tG, vec2(vU.x * .31, vI.w + vU.y * .02)).r, g2 = texture(tG, gl_FragCoord.xy / 340.).r, g3 = texture(tG, vec2(vU.x * .13, vI.w * .7)).b; a *= mix(smoothstep(.05, .40, gr + .30), smoothstep(.16, .58, g2 + (g3 - .5) * .5) * .95, pa); if (pa > .5) a *= step(fract(vI.w * 7.77), uKeep);
  vec3 c = mix(vec3(.135, .062, .028), vec3(.27, .245, .23), pa); float k = a * (1. - m); if (k < .004) discard; O = vec4(c * k, k); S = vec4(0.); }`;

// ------------------------------------------------------------------ people and things: skinned, photographed or painted, with a contour from a swollen back
export const FIGV = (hull) => `precision highp float; precision highp int; precision highp sampler2D; uniform float uT, uBoil; uniform vec3 uCam; ${WARP}
in vec3 aP; in vec4 aN; in vec4 aC; in vec2 aU; in uvec4 aB; in vec4 aBw; uniform mat4 uVP, uM; uniform sampler2D tB; uniform int uSkin, uRow; uniform float uFlip, uHull; uniform vec2 uFlex; uniform vec2 uRes; out vec3 vP, vN, vL, vO; out vec4 vC; out vec2 vU;
mat4 bone(uint b){ int x = int(b) * 3; vec4 a = texelFetch(tB, ivec2(x, uRow), 0), c = texelFetch(tB, ivec2(x + 1, uRow), 0), d = texelFetch(tB, ivec2(x + 2, uRow), 0); return transpose(mat4(a, c, d, vec4(0., 0., 0., 1.))); }
float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void main(){ vec3 p = aP, n = normalize(aN.xyz); vL = aP;
  if (uFlex.x != 0.) { float d = max(p.y - .07, 0.), a = uFlex.x * d * 9., c = cos(a), s = sin(a); p.y -= d; p = vec3(p.x, p.y + d * cos(a * .6), p.z * c - d * sin(a * .6)); n = vec3(n.x, c * n.y + s * n.z, c * n.z - s * n.y); }
  if (uFlex.y != 0.) { float a = uFlex.y * smoothstep(.02, -.05, aP.y), c = cos(a), s = sin(a), y = p.y - .0; if (p.y < .02) { p = vec3(p.x, y * c + p.z * s, p.z * c - y * s); n = vec3(n.x, n.y * c + n.z * s, n.z * c - n.y * s); } }
  if (uSkin == 1) { mat4 B = bone(aB.x) * aBw.x + bone(aB.y) * aBw.y + bone(aB.z) * aBw.z + bone(aB.w) * aBw.w; p = (B * vec4(p, 1.)).xyz; n = normalize(mat3(B) * n); } vC = aC; vU = aU; p = (uM * vec4(p, 1.)).xyz; n = normalize(mat3(uM) * n); vO = p; p = sway(p, n); vP = p; vN = n; if (uFlip > .5) p.z = -p.z; vec4 q = uVP * vec4(p, 1.);
  ${hull ? 'vec4 e = uVP * vec4(n, 0.); vec2 s = normalize(e.xy * uRes + 1e-6); float w = uHull * (.65 + .7 * h(floor(aP * 26.) + floor(uBoil))) * (uRes.y / 1080.); q.xy += s * w / uRes * 2. * q.w; q.z -= .0 * q.w;' : ''} gl_Position = q; }`;
export const FIGF = (hull) => HEAD + `in vec3 vP, vN, vL, vO; in vec4 vC; in vec2 vU; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; uniform sampler2D tC, tP; uniform vec2 uStage; uniform int uTex, uMirror, uState, uNF, uSt[13]; uniform vec4 uFr[${NF}]; uniform float uBandOn, uDim, uAlpha, uLo; uniform vec4 uErase; uniform vec3 uTint; uniform float uForce, uInk, uPen2;
void main(){ if (uAlpha < .999 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))) + uSeed) >= uAlpha) discard; Wave w = waves(vO, vL.xy * 1.7 + vL.z); float m = w.m; if (uBandOn > .5) { int n = 0; float wob = (vn(vO * 1.7) - .5) * .22; for (int i = 0; i < uNF; i++) n += uFr[i].w - distance(vO, uFr[i].xyz) + wob > 0. ? 1 : 0; int s = uSt[n]; if (uState >= 0 && s != uState) discard; m = s == 0 ? 0. : 1.; } if (uForce >= 0.) m = uForce; if (uStage.x > 0.) m = 1. - smoothstep(-.01, .01, vL.y - uStage.y + (texture(tG, vL.xy * vec2(6., 2.)).g - .5) * .07); if (uMirror == 1) m = 1.;
  float er = 0.; if (uErase.w > -90.) er = smoothstep(-.012, .012, dot(vL, uErase.xyz) - uErase.w + (texture(tG, vL.xy * vec2(2., 6.) + vL.z * 3.).g - .5) * .10 + (vn(vL * 60.) - .5) * .016); float mine = uD == 1 ? 1. - m : m; S = vec4(uD == 1 ? vec3(0.) : w.g * .8, 1.); O = vec4(0.);
  vec3 v = normalize(uCam - vP), n = dot(vN, vN) < 1e-4 ? v : normalize(vN); if (dot(n, v) < 0. && ${hull ? 'false' : 'true'}) n = -n; vec3 a = uTex == 1 ? (uD == 1 ? texture(tP, vU).rgb : texture(tC, vU).rgb) : vC.rgb; a *= uTint; float ao = vC.a;
  ${hull ? `if (mine < .002 || uD == 0) discard; vec3 ic = mix(vec3(.115, .052, .025), vec3(.42, .39, .37), er); float g = mix(1., smoothstep(.35, .6, texture(tG, vP.xz * 5. + vP.y * 3.).r), er); if (g < .3) discard; O = vec4(ic * mine, mine);` : `
  if (mine < .002) return; if (uInk > .5) { float bo = floor(uBoil), nv = abs(dot(n, v)), an = vL.x * 2.6 + vL.y * 2.1, h1_ = texture(tG, vec2(an * 1.9 + bo * .31, vL.z * .10 + bo * .13)).r, h2_ = vn(vec3(an * 95. + bo * 5., vL.z * 2.2 + bo, 1.)), h3_ = vn(vec3(an * 210. - bo * 3., vL.z * 5. + an * 20., 5.)), hk = .6 * h2_ + .4 * h3_; if (nv * 1.25 + (hk - .5) * 1.5 + (h1_ - .5) * .3 < .34) discard; float gap = smoothstep(.60, .72, hk + .10 * n.x) * (1. - smoothstep(.75, 1., nv) * .4); if (er < -1.) discard; vec3 c = mix(vec3(.040, .030, .027), mix(vec3(.46, .34, .22), vec3(.80, .76, .70), uPen2), gap * .75); O = vec4(c * mine, mine); return; }
  if (uD == 1) { float pen = 0.; if (er > .01 && uTex == 1) { vec2 q1 = dFdx(vU) * 1.3, q2 = dFdy(vU) * 1.3, jx = (texture(tG, gl_FragCoord.xy / 700. + floor(uBoil) * .17).rb - .5) * .004, uq = vU + jx; float g1_ = dot(textureLod(tC, uq + q1, 1.).rgb - textureLod(tC, uq - q1, 1.).rgb, LUM), g2_ = dot(textureLod(tC, uq + q2, 1.).rgb - textureLod(tC, uq - q2, 1.).rgb, LUM), tone = dot(textureLod(tC, uq, 3.).rgb, LUM), hat = smoothstep(.56, .72, texture(tG, vec2(dot(gl_FragCoord.xy, vec2(.7, -.7)) / 60., dot(gl_FragCoord.xy, vec2(.7, .7)) / 900.)).r); pen = smoothstep(.035, .10, length(vec2(g1_, g2_))) * .85 + hat * smoothstep(.34, .12, tone) * .40; pen *= .55 + .9 * texture(tG, gl_FragCoord.xy / 300.).r; } vec3 E = lampAt(vO, n); float l = dot(E, LUM) * .95 * (.45 + .55 * ao); vec2 U = vL.xy * 1.3 + vL.zx * vec2(.7, .9); float q = l + (texture(tG, U).g - .5) * .16; vec3 t = mix(vec3(.62, .54, .56), vec3(1.), smoothstep(.26, .34, q)); t = mix(t, vec3(1.12, 1.09, 1.03), smoothstep(.92, 1.0, q)); vec3 c = a * t * (.97 + .06 * texture(tG, U * 2.).g); c = mix(c, SHEETP * (1. + .04 * (texture(tG, vP.xz * 2.2 + vP.y).r - .5)) * mix(vec3(1.), vec3(.27, .245, .23), clamp(pen, 0., .9)), er); O = vec4(clamp(c, 0., 1.) * mine, mine); return; }
  if (uTex == 1) n = bump(vP, n, dot(a, LUM) * .004); vec3 al = lin(a); vec3 E = lampAt(vO, n) * uDim * (.30 + .70 * ao); float rough = .62; float nv = clamp(dot(n, v), .03, 1.); vec2 ab = envAB(nv, rough); vec3 x = al * E + lampSpec(vO, reflect(-v, n), rough) * (.04 * ab.x + ab.y) * .8 * ao * uDim + al * w.g * 2.4; if (uBandOn > .5 && uState == 3) x = al * E * .02 + al * w.g * 2.4; float d = distance(uCam, vP); x = mix(x, uFog * uDim, 1. - exp(-uFogK * d)); O = vec4(min(x, vec3(3.)) * mine, mine);`}
}`;

// ------------------------------------------------------------------ sound that hangs in the air: thin sheets, coloured like oil
export const SHEETV = `precision highp float; precision highp int; uniform float uT, uSheet; uniform mat4 uVP; uniform vec3 uCam; uniform vec4 uSh; in vec2 aQ; out vec3 vP, vN; out vec2 vQ; out float vD;
float hgt(vec2 p, float i){ float t = uT; return .20 * sin(.42 * p.x + .31 * p.y + t * .7 + i * 2.1) + .16 * sin(-.36 * p.x + .55 * p.y - t * .9 + i * 1.3) + .09 * sin(1.1 * p.x + .2 * p.y + t * 1.3 + i) + .05 * sin(1.9 * p.y - .8 * p.x - t * 1.7 + i * 4.); }
void main(){ float i = uSh.x; vec2 p = uSh.zw + aQ * vec2(26., 34.); float k = mix(.35, 1.25, uSheet); vec3 q = vec3(p, uSh.y + hgt(p, i) * k); float e = .05; vec2 g = vec2(hgt(p + vec2(e, 0.), i) - hgt(p - vec2(e, 0.), i), hgt(p + vec2(0., e), i) - hgt(p - vec2(0., e), i)) / (2. * e) * k; vP = q; vN = normalize(vec3(-g, 1.)); vQ = p; vD = length(q - uCam); gl_Position = uVP * vec4(q, 1.); }`;
export const SHEETF = `precision highp float; precision highp int; precision highp sampler2D; uniform float uT, uSheet; uniform vec3 uCam; uniform sampler2D tG; uniform vec4 uSh; in vec3 vP, vN; in vec2 vQ; in float vD; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S;
void main(){ vec3 n = normalize(vN), v = normalize(uCam - vP); float nv = abs(dot(n, v)), f = pow(1. - nv, 2.6), th = 260. + 190. * (.5 + .5 * sin(vQ.x * .9 + vP.z * 5. + uSh.x * 2.)) + 150. * texture(tG, vQ * .05).b; float ph = 4. * 3.14159 * 1.33 * th * sqrt(1. - (1. - nv * nv) / 1.77); vec3 ir = .5 + .5 * cos(ph / vec3(640., 540., 450.)); vec3 amber = vec3(1., .60, .20), c = mix(amber, amber * .25 + ir * vec3(1., .62, .85), .30 + .45 * smoothstep(.02, .4, f)); float th1 = vQ.x * 2.6 + .9 * sin(vQ.y * .5 + uT * .6 + uSh.x) + vP.z * 5., l1 = abs(fract(th1) - .5), w1 = fwidth(th1) * .9 + .006, l2 = abs(fract(th1 * .37 + .2) - .5), w2 = fwidth(th1) * .37 + .004; float ln = (1. - smoothstep(w1 * .4, w1 * 1.6, l1)) * .012 / max(w1, .012) * 1.1 + (1. - smoothstep(w2 * .4, w2 * 1.6, l2)) * .010 / max(w2, .010) * 1.6; float a = (.004 + .20 * f * f + ln * .42) * smoothstep(.5, 2.2, vD) * exp(-vD * .075) * uSheet; a *= .65 + .7 * texture(tG, vQ * vec2(.03, .11)).g; O = vec4(0.); S = vec4(c * a * 1.05, 0.); }`;
// rings standing one above the other where something drips
export const DRIPV = `precision highp float; precision highp int; uniform float uT; uniform mat4 uVP; uniform vec3 uCam; uniform vec4 uDr; uniform float uPx; in vec2 aQ; in float iI; out vec2 vQ; out float vA;
void main(){ float k = iI / 26., z = mix(2.64, .02, k), ph = fract(uT * .62) , g = exp(-pow((k - ph * 1.25) * 5., 2.)), r = mix(.03, .34, pow(k, 2.2)) * (1. + .5 * g) + .012 * sin(uT * 3. + iI); float a = aQ.x * 6.2831853; vec3 p = uDr.xyz + vec3(cos(a) * r, sin(a) * r, z); vec3 c = uCam - p; float d = length(c), w = max(.0035, d * uPx * .9); p += vec3(cos(a), sin(a), .0) * aQ.y * w + vec3(0., 0., aQ.y * w * .6); vQ = aQ; vA = (.35 + 1.5 * g) * min(1., .0035 / w) ; gl_Position = uVP * vec4(p, 1.); }`;
export const DRIPF = `precision highp float; in vec2 vQ; in float vA; uniform vec4 uDr; uniform vec3 uDc; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; void main(){ O = vec4(0.); S = vec4(uDc * vA * (1. - vQ.y * vQ.y) * uDr.w, 0.); }`;

// ------------------------------------------------------------------ full screen
export const Q = `precision highp float; in vec2 aQ; out vec2 u; void main(){ u = aQ * .5 + .5; gl_Position = vec4(aQ, .5, 1.); }`;
const F = s => `precision highp float; precision highp int; precision highp sampler2D; in vec2 u; ` + s;
export const POST = {
  add: F(`layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; uniform sampler2D t0, t1; void main(){ O = texture(t0, u); S = texture(t1, u); }`),
  bright: F(`out vec4 O; uniform sampler2D tR, tS; uniform float k; void main(){ vec3 c = vec3(0.); vec2 px = 1. / vec2(textureSize(tR, 0)); for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { vec2 q = u + (vec2(i, j) * 2. - 1.) * px; c += max(texture(tR, q).rgb * k - vec3(.0), 0.) + texture(tS, q).rgb * k * 1.6; } O = vec4(min(c * .25, vec3(40.)), 1.); }`),
  down: F(`out vec4 O; uniform sampler2D t; void main(){ vec2 px = 1. / vec2(textureSize(t, 0)); vec3 c = vec3(0.); for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) c += texture(t, u + (vec2(i, j) * 2. - 1.) * px).rgb; O = vec4(c * .25, 1.); }`),
  blur: F(`out vec4 O; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = vec3(0.); float w = 0.; for (int i = -9; i <= 9; i++) { float g = exp(-float(i * i) / 26.); c += texture(t, u + d * float(i)).rgb * g; w += g; } O = vec4(c / w, 1.); }`),
  meter: F(`out vec4 O; uniform sampler2D t; uniform float k; void main(){ float s = 0., w = 0.; for (int j = 0; j < 27; j++) for (int i = 0; i < 48; i++) { vec2 p = (vec2(i, j) + .5) / vec2(48., 27.); vec4 x = texture(t, p) * k; if (x.a < .5) continue; vec2 q = p * 2. - 1.; float g = exp(-dot(q, q)); s += g * log2(clamp(dot(x.rgb / x.a, vec3(.21, .72, .07)), .003, 4.)); w += g; } O = vec4(w > 0. ? exp2(s / w) : -1., 0., 0., 1.); }`),
  grade: F(`out vec4 O; uniform sampler2D tR, tD, tS, b1, b2, b3, b4; uniform float kR, kD, ev, fr, fade; const vec3 L = vec3(.2126, .7152, .0722);
float h(uvec3 p){ p = p * uvec3(1664525u, 22695477u, 2891336453u) + 1013904223u; p.x += p.y * p.z; p.y += p.z * p.x; p.z += p.x * p.y; p ^= p >> 16u; p.x += p.y * p.z; return float(p.x >> 8u) / 16777216.; }
float ns(vec2 c, float s, uint q){ vec2 g = c / s, i = floor(g), f = fract(g); f = f * f * (3. - 2. * f); uvec2 a = uvec2(i + 64.); uint z = uint(fr) * 7u + q; return mix(mix(h(uvec3(a, z)), h(uvec3(a + uvec2(1, 0), z)), f.x), mix(h(uvec3(a + uvec2(0, 1), z)), h(uvec3(a + uvec2(1, 1), z)), f.x), f.y) - .5; }
vec3 agx(vec3 v){ const mat3 A = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104); v = A * v; v = clamp(log2(max(v, 1e-10)), -12.47393, 4.026069); v = (v + 12.47393) / 16.5; vec3 x2 = v * v, x4 = x2 * x2; v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + .4298 * x2 + .1191 * v - .00232; float l; v = pow(max(v, 0.), vec3(1.36)) * 1.07; l = dot(v, L); v = l + 1.14 * (v - l); const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); return clamp(I * v, 0., 1.); }
void main(){ vec2 p = u * 2. - 1.; p.y *= .5625; float r2 = dot(p, p); vec4 R = texture(tR, u) * kR, D = texture(tD, u) * kD; vec2 ca = p * r2 * .0011; vec3 S = texture(tS, u).rgb * kR; R.r = texture(tR, u + ca).r * kR; R.b = texture(tR, u - ca).b * kR;
  vec3 bl = texture(b1, u).rgb * .050 + texture(b2, u).rgb * .050 * vec3(1.08, 1., .92) + texture(b3, u).rgb * .045 * vec3(1.14, 1., .84) + texture(b4, u).rgb * .035 * vec3(1.15, 1., .82); float wR = max(R.a, 1e-4), wD = D.a, vg = 1. - .34 * pow(r2, 1.15);
  vec3 x = agx((R.rgb / wR + bl + S) * ev * vg); float l = dot(x, L); vec2 f = gl_FragCoord.xy; float k = .034 * (1.15 - .8 * l), n = ns(f, 1.5, 1u) * .60 + ns(f, 2.8, 2u) * .50; x += n * k + vec3(ns(f, 2.1, 3u), ns(f + 99., 2.1, 4u), ns(f + 333., 2.1, 5u)) * k * .3;
  vec3 d = D.rgb / max(wD, 1e-4) * (1. - .16 * r2); vec3 gl = 1. - exp(-(bl * .55 + S) * ev * 1.25); d = 1. - (1. - d) * (1. - gl); d += ns(f, 1.8, 9u) * .012; vec3 c = (x * R.a + d * wD) / max(R.a + wD, 1e-3); c += (h(uvec3(f, uint(fr))) - .5) / 255.; O = vec4(clamp(c, 0., 1.) * fade, 1.); }`),
};
// ------------------------------------------------------------------ for walking about: depth alone, and the memory of the pictures before
export const PREF = `precision highp float; layout(location = 0) out vec4 O; layout(location = 1) out vec4 S; void main(){ O = vec4(0.); S = vec4(0.); }`;
export const RESOLVE = `precision highp float; precision highp sampler2D; uniform sampler2D t0, t1, h0, h1, tZ; uniform mat4 uInv, uPrev; uniform float uK; uniform vec2 uZ; layout(location = 0) out vec4 O; layout(location = 1) out vec4 P;
vec4 sq(vec4 c){ return c / (1. + max(c.r, max(c.g, c.b))); } vec4 un(vec4 c){ return c / max(1. - max(c.r, max(c.g, c.b)), 1e-3); }
void main(){ ivec2 q = ivec2(gl_FragCoord.xy), sz = textureSize(t0, 0); vec4 c = sq(texelFetch(t0, q, 0)), s = sq(texelFetch(t1, q, 0)), a = c, b = c, d = s, e = s; float z = 0.;
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { ivec2 r = clamp(q + ivec2(i, j), ivec2(0), sz - 1); vec4 x = sq(texelFetch(t0, r, 0)), y = sq(texelFetch(t1, r, 0)); a = min(a, x); b = max(b, x); d = min(d, y); e = max(e, y); z = max(z, texelFetch(tZ, r, 0).r); }
  vec4 w = uPrev * (uInv * vec4(gl_FragCoord.xy / vec2(sz) * 2. - 1., z * uZ.x + uZ.y, 1.)); vec2 u = w.xy / w.w * .5 + .5; float k = w.w <= 0. || any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.))) ? 1. : uK;
  O = un(mix(clamp(sq(texture(h0, u)), a, b), c, k)); P = un(mix(clamp(sq(texture(h1, u)), d, e), s, k)); }`;

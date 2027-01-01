// Shading for rooms whose light is stored with them: every corner carries the light that falls on it, things carry one mean light, and small pictures of the surroundings give the reflections. MIT
/* water that runs: for every cell of a room its height, its flow and its foam (foam below zero: no water near), and how far the height is off at this moment. uGrid: first cell x, z, size, height; uWaveK: lowest, range, between the two moments, 0 or 1, and how many cells share one value */
const STREAM = `
uniform sampler2D uLevel, uWave, uRipple; uniform vec4 uGrid, uWaveK; uniform float uWaveG;
vec4 stream(vec2 p){ vec2 c = (p - uGrid.xy)/uGrid.z + .5; vec4 a = textureLod(uLevel, c/vec2(textureSize(uLevel, 0)), 0.); if (uWaveK.w > .5) { vec2 w = textureLod(uWave, c/uWaveG/vec2(textureSize(uWave, 0)), 0.).rg; a.r += uWaveK.x + uWaveK.y*mix(w.r, w.g, uWaveK.z); } a.r += uGrid.w; return a; }`;
/* air that is thicker near the ground: two layers, each with its density and its height. tauz: how much of it lies on the way */
const AIRS = `
uniform vec4 uAir; uniform vec3 uFogB;
float tauz(float z, float dz, float t, float s, float H){ z = max(z, 0.); return clamp(abs(dz) < 1e-4 ? s*exp(-z/H)*t : s*H/dz*(exp(-z/H) - exp(-max(z + dz*t, 0.)/H)), 0., 30.); }`;
/* light of lamps that the wet air throws back, along the way from o by d over t. P: place, size; D: way, how narrow; C: light; K: density and height of the air, metres of a lamp's unit */
const HALO = `
vec3 halo(vec3 o, vec3 d, float t, vec4 P[14], vec4 D[14], vec3 C[14], vec3 K, vec4 A){ vec3 L = vec3(0); if (K.x <= 0.) return L; if (o.y < 0. && d.y > 0.) { float k = -o.y/d.y; o += d*k; t -= k; } for (int i = 0; i < 14; i++) { vec3 e = P[i].xyz - o; float s0 = dot(e, d), h = sqrt(max(dot(e, e) - s0*s0, 0.) + P[i].w*P[i].w*1.5), w = atan((t - s0)/h) + atan(s0/h), m = clamp(s0, 0., t); vec3 c = d*m - e; float lo = mix(.35, 1., pow(max(dot(c, D[i].xyz)/max(length(c), 1e-4), 0.), D[i].w*.5)); L += C[i]*lo*K.x*exp(-max(P[i].y, 0.)/K.y)*K.z*w/(12.566*h)*exp(-tauz(o.y, d.y, m, A.x, A.y) - tauz(o.y, d.y, m, A.z, A.w)); } return L; }`;
/* towers of glass: a box each, whose floors are pictures of whole rooms, one for a look from below and one from above. uTowP: place x, z, height, floors; uTowR: floors from, to that stand there as models; uTowS: half length, half width, height of a floor, 1: leave the models out; uFloors: for every floor room, light, turned */
const TOWERS = `
uniform sampler2D uFloors, uRooms, uPicA, uPicB; uniform vec4 uPic, uTowP[13], uTowR[13], uTowS, uCellS; uniform vec3 uTowM[13]; uniform vec2 uRoomK;
vec3 heaven(vec3 r){ vec2 u = vec2(atan(r.x, -r.z)/6.2831853 + .5, clamp(1. - asin(clamp(r.y, 0., 1.))/1.5707963, .002, .998)); vec3 s = mix(pow(textureLod(uPicA, u, 2.).rgb, vec3(2.4))*uPic.y, pow(textureLod(uPicB, u, 2.).rgb, vec3(2.4))*uPic.z, uPic.x); return mix(uFogB*.8, s, smoothstep(-.05, .12, r.y)); }
/* light of tower k at p on the side with normal nf, seen along d. gx, gy: how far a pixel reaches along the side and up */
vec3 floorlight(int k, vec3 p, vec3 nf, vec3 d, vec2 gx, vec2 gy, out float fl){
  vec4 P = uTowP[k]; bool side = abs(nf.z) > .5; float q = (P.z - p.y)/uTowS.z, n = floor(q); fl = P.w - 1. - n; if (fl < 0.) return vec3(.004); vec4 F = texelFetch(uFloors, ivec2(int(fl), k - 1), 0);
  float a = side ? (p.x - P.x)/(2.*uTowS.x) + .5 : (p.z - P.y)/(2.*uTowS.y) + .5; bool b = side ? nf.z < 0. : nf.x > 0.; if (b) a = 1. - a; if (F.b > .5) b = !b; a = clamp(a, .002, .998); float v = clamp(q - n, .01, .99), w = side ? uCellS.x : uCellS.y, x0 = mod(F.r, 2.)*(uCellS.x + uCellS.y) + (side ? 0. : uCellS.x), row = floor(F.r*.5)*4. + (b ? 1. : 0.);
  vec2 dx = vec2(gx.x*w, gx.y*uCellS.z), dy = vec2(gy.x*w, gy.y*uCellS.z), T = vec2(textureSize(uRooms, 0)); float m = max(length(dx*T), length(dy*T)), fp = max(abs(gx.y), abs(gy.y)), s = min(1., 24./max(m, 1e-3)); dx *= s; dy *= s;
  vec3 up = pow(textureGrad(uRooms, vec2(x0 + a*w, (row + v)*uCellS.z), dx, dy).rgb, vec3(2.4)), dn = pow(textureGrad(uRooms, vec2(x0 + a*w, (row + 2. + v)*uCellS.z), dx, dy).rgb, vec3(2.4));
  return mix(mix(dn, up, smoothstep(-.25, .15, d.y))*uRoomK.x*F.g, uTowM[k], smoothstep(.45, 1.6, fp)); }
/* what a pane of tower me mirrors: another tower or the surroundings */
vec3 mirrored(int me, vec3 p, vec3 r, float px){ float best = 1e9; int j = 0; vec3 nf = vec3(0), iv = 1./(r + vec3(1e-5)); for (int k = 1; k < 13; k++) { vec4 P = uTowP[k]; if (k == me || P.z < .05) continue; vec3 a = (vec3(P.x - uTowS.x, 0., P.y - uTowS.y) - p)*iv, b = (vec3(P.x + uTowS.x, P.z, P.y + uTowS.y) - p)*iv, lo = min(a, b), hi = max(a, b); float t0 = max(lo.x, max(lo.y, lo.z)), t1 = min(hi.x, min(hi.y, hi.z)); if (t0 > .01 && t0 < t1 && t0 < best) { best = t0; j = k; nf = lo.x > lo.z ? vec3(-sign(r.x), 0., 0.) : vec3(0., 0., -sign(r.z)); if (lo.y > max(lo.x, lo.z)) nf = vec3(0, 1, 0); } }
  if (j == 0) return mix(around(r, .03), heaven(r), smoothstep(12., 50., p.y)); if (nf.y > .5) return uFogB; float fl; float g = px*best; return floorlight(j, p + r*best, nf, r, vec2(g/(2.*(abs(nf.z) > .5 ? uTowS.x : uTowS.y)), 0.), vec2(0., g/uTowS.z), fl)*.85; }
/* light that lit floors throw on the ground next to them, and how much of the rest of the world they hide */
vec4 beside(vec3 p){ vec4 o = vec4(0, 0, 0, 1); for (int k = 1; k < 13; k++) { vec4 P = uTowP[k]; float up = P.z - max(p.y, 0.); if (up < .05) continue; vec2 l = vec2(p.x - P.x, abs(p.z - P.y) - uTowS.y); float ex = abs(l.x) - uTowS.x, d = max(max(l.y, ex), .03), w = l.y > ex ? (atan((uTowS.x - l.x)/d) + atan((uTowS.x + l.x)/d))/3.1416 : 2.*atan(uTowS.y/d)/3.1416, f = .5*(1. - d/sqrt(d*d + up*up))*clamp(w, 0., 1.); o.rgb += uTowM[k]*f*o.a; o.a *= 1. - f; } return vec4(o.rgb, clamp(o.a*1.35 - .35, 0., 1.)); }`;
export const VERT = `
attribute vec4 aCol, aLight, aLight2; attribute vec3 iLight; attribute vec4 iShape; attribute vec2 iTall;
uniform vec2 uCode; uniform vec3 uOpen; uniform mat4 uSunM;
#ifdef AIR
uniform float uDay;
#else
#define uDay 1.
#endif
varying vec3 vP, vN, vC; centroid varying vec3 vL; varying vec2 vU; varying vec4 vS; varying vec3 vSun; varying float vH;
#if KIND == 16
attribute float iNum; uniform vec2 uCells;
#endif
#if KIND == 17
${STREAM}
#endif
void main(){
  #ifdef USE_INSTANCING
  mat4 I = instanceMatrix; vec4 q = I*vec4(position, 1.); vN = normalize(mat3(I)*(normal/vec3(dot(I[0].xyz, I[0].xyz), dot(I[1].xyz, I[1].xyz), dot(I[2].xyz, I[2].xyz)))); vH = clamp((q.y - iTall.x)/max(iTall.y - iTall.x, .001)*2. - 1., -1., 1.); vL = iLight.x < 0. ? -iLight*pow(aLight.rgb, vec3(uCode.x))*uCode.y : iLight; vS = iShape;
  #else
  vec4 q = vec4(position, 1.); vN = normal; vH = 0.; vS = vec4(0); vL = (pow(aLight.rgb, vec3(uCode.x))*uDay + uOpen*pow(aLight2.rgb, vec3(uCode.x)))*uCode.y;
  #endif
  #if KIND == 17
  q.y = stream(q.xz).r;
  #endif
  vP = q.xyz; vU = uv; vC = aCol.rgb;
  #if KIND == 16
  vU += vec2(mod(iNum, uCells.x), floor(iNum/uCells.x))/uCells;
  #endif
  vSun = (uSunM*vec4(vP + vN*.03, 1.)).xyz; gl_Position = projectionMatrix*(viewMatrix*(modelMatrix*q)); /* in this order: far from the origin the depth would be off by more than a label is thick */
}`;
export const SKY = `
uniform vec4 uSunD; uniform vec3 uSunC, uSkyT, uSkyB; uniform float uSkyOn, uGlow_; uniform mat3 uSkyR;
vec3 sky(vec3 d){ d = uSkyR*d; float z = max(d.y, 0.), m = max(dot(d, uSunD.xyz), 0.); vec3 s = mix(uSkyB, uSkyT, 1. - exp(-z*2.6)); s += uSunC/max(dot(uSunC, vec3(.2126, .7152, .0722)), 1e-4)*dot(uSkyB, vec3(.2126, .7152, .0722))*uGlow_*(.25*pow(m, 6.) + .9*pow(m, 90.)); return s + uSunC*2.2*smoothstep(cos(max(uSunD.w*1.35, .009)), cos(max(uSunD.w*1.05, .007)), m); }`;
export const FRAG = `
varying vec3 vP, vN, vC; centroid varying vec3 vL; varying vec2 vU; varying vec4 vS; varying vec3 vSun; varying float vH;
uniform sampler2D uMap, uNor; uniform vec3 uCol, uGlow, uAmb, uFog, uEye, uDeep; uniform float uDense, uRough, uF0, uMetal, uT, uRel, uPlain, uSoft, uLamps; uniform vec4 uWater; uniform vec3 uWN; uniform samplerCube uEnv0, uEnv1, uEnv2; uniform vec3 uBoxA, uBoxB, uAt0, uAt1, uAt2; uniform vec4 uLampP[8]; uniform vec3 uLampC[8]; uniform vec2 uMove; uniform sampler2D uSunS; uniform float uSunN;
#ifdef GLOWOWN
uniform sampler2D uLit;
#endif
#ifdef LIVE
/* lamps that move: a head lamp with a cone and six small ones. place and size, light */
uniform vec4 uLive[6]; uniform vec3 uLiveC[6]; uniform vec4 uHead, uHeadD; uniform vec3 uHeadC;
/* a hall seen from another one: only what lies between its own ends (x), behind the air of the hall one stands in. uSpan: from, to, density of that air, end of that hall */
uniform vec4 uSpan; uniform vec3 uFog2;
#endif
${SKY}
float hash(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 one(samplerCube e, vec3 at, vec3 r, float lod){ vec3 a = (uBoxA - vP)/r, b = (uBoxB - vP)/r, m = max(a, b); float t = max(min(m.x, min(m.y, m.z)), .01); return textureLod(e, vP + r*t - at, lod).rgb; }
vec3 around(vec3 r, float rough){ r += vec3(1e-4); float lod = rough*6.5, a = 1./(dot(vP - uAt0, vP - uAt0) + .5), b = 1./(dot(vP - uAt1, vP - uAt1) + .5), c = 1./(dot(vP - uAt2, vP - uAt2) + .5); a *= a; b *= b; c *= c; return (one(uEnv0, uAt0, r, lod)*a + one(uEnv1, uAt1, r, lod)*b + one(uEnv2, uAt2, r, lod)*c)/(a + b + c); }
/* a lamp has a glint only where its light arrives: the stored light knows what stands between */
#ifdef STREAMS
#define SEEN(Q) clamp(3.*dot(e, vec3(.33))/max(dot(Q, vec3(.33)), 1e-5) - .5, 0., 1.)
#else
#define SEEN(Q) 1.
#endif
#ifdef STREAMS
${STREAM}
/* spray: soft balls of it. uMist: place and how thick, uMistR: size */
uniform vec4 uMist[8]; uniform vec3 uMistR[8], uMistC;
vec4 spray(vec3 o, vec3 d, float t){ vec3 L = vec3(0); float T = 1.; for (int i = 0; i < 8; i++) { if (uMist[i].w <= 0.) break; vec3 e = (uMist[i].xyz - o)/uMistR[i], k = d/uMistR[i]; float kk = dot(k, k), s = dot(e, k)/kk, m = dot(e, e) - s*s*kk; if (m > 4.) continue; float w = inversesqrt(kk), a = exp(-.5*(tanh(clamp(1.2*(t - s)/w, -9., 9.)) + tanh(clamp(1.2*s/w, -9., 9.)))*1.772*w*max(exp(-m) - .0183, 0.)*uMist[i].w); L += T*(1. - a)*uMistC; T *= a; } return vec4(L, T); }
float web(vec3 p){ vec2 q = p.xz*.55 + p.y*vec2(.31, .23); float r = 1. - min(abs(textureLod(uRipple, q + uT*vec2(.021, .013), .5).b - textureLod(uRipple, q.yx*1.13 - uT*vec2(.017, .024) + .4, .5).b)*6.5, 1.); return r*r*r*2.6; }
#endif
#if KIND == 18
uniform sampler2D uStrand;
#endif
#if KIND == 17
uniform vec2 uClip; uniform float uWide;
vec4 rip(vec2 p, vec2 v, float s){ const float P = 1.1; float a = fract(uT/P), b = fract(uT/P + .5); return mix(texture2D(uRipple, (p - v*(b - .5)*P)/s + .37), texture2D(uRipple, (p - v*(a - .5)*P)/s), 1. - abs(2.*a - 1.)); }
#endif
float shade(){ if (uSunN < .5) return 1.; vec3 s = vSun*.5 + .5; if (any(lessThan(s, vec3(0))) || any(greaterThan(s, vec3(1)))) return 1.; float w = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) w += step(s.z - .00035, texture2D(uSunS, s.xy + vec2(x, y)*.9/uSunN).r); return w/9.; }
#if KIND == 12
uniform vec4 uView; uniform vec4 uBurst[4]; uniform vec3 uBurstC[4]; const float DEG = 57.29578;
/* fireworks: sparks on a ball that slows down and sinks. uBurst: direction (degrees), age in seconds, size */
vec3 fire(vec2 p){ vec3 o = vec3(0); for (int i = 0; i < 4; i++) { float t = uBurst[i].z; if (t <= 0. || t > 3.2) continue; vec2 d = p - uBurst[i].xy; float R = uBurst[i].w*(1. - exp(-t*2.4)); d.y += t*t*1.4; if (dot(d, d) > 700.) continue; for (int j = 0; j < 46; j++) { float g = float(j), z = 1. - (g + .5)/23., a = g*2.39996 + uBurst[i].w; vec2 e = d - vec2(cos(a), sin(a))*sqrt(1. - z*z)*R; o += uBurstC[i]*exp(-t*1.5)*(.10/(dot(e, e) + .05)); } o += vec3(1., .9, .75)*6.*exp(-t*16.)/(dot(d, d)*.3 + 1.); } return min(o, vec3(9.)); }
#endif
#if KIND == 14
/* floors that run: every lane is a metre wide and lane n slides at n times the same speed. uLane: how far each has come (within its pattern), uRun: shift of the floor, lane of the walker, metres a second and lane, seconds of blur */
uniform sampler2D uLane, uDig, uRefl; uniform vec4 uRun, uStone, uShore; uniform vec3 uFloorE, uNumC; uniform vec2 uRes2; uniform float uMetres, uCoat, uPool, uMirror, uLast;
/* noise that comes again after per cells along the lane, so that it does not jump when a lane has run through its pattern */
float vr(vec3 p, float per){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); vec3 a = vec3(mod(i.x, per), i.yz), b = vec3(mod(i.x + 1., per), i.yz); vec2 o = vec2(1, 0); return mix(mix(mix(hash(a), hash(b), f.x), mix(hash(a + o.yxy), hash(b + o.yxy), f.x), f.y), mix(mix(hash(a + o.yyx), hash(b + o.yyx), f.x), mix(hash(a + o.yxx), hash(b + o.yxx), f.x), f.y), f.z); }
vec2 swell(vec3 p, float per){ return vec2(vr(p + vec3(.15, 0, 0), per) - vr(p - vec3(.15, 0, 0), per), vr(p + vec3(0, .15, 0), per) - vr(p - vec3(0, .15, 0), per))*3.3; }
float digit(vec2 q, int d, vec2 gx, vec2 gy){ if (abs(q.x) > .5 || abs(q.y) > .5) return 0.; vec2 k = vec2(.875/11., .875); return textureGrad(uDig, vec2((q.x*.875 + .5 + float(d))/11., .5 - q.y*.875), gx*k, gy*k).r; }
float number(vec2 q, int w, float h, vec2 gx, vec2 gy){ int n = w < 10 ? 1 : w < 100 ? 2 : w < 1000 ? 3 : 4; float b = h*.66, x = q.x + b*.5*float(n - 1); int k = clamp(int(floor(x/b + .5)), 0, n - 1), p = n - 1 - k; for (int i = 0; i < p; i++) w /= 10; return digit(vec2(x - float(k)*b, q.y)/h, w - w/10*10, gx/h, gy/h); }
#endif
#ifdef AIR
${AIRS}
uniform vec4 uHaloP[14], uHaloD[14]; uniform vec3 uHaloC[14], uHaloK;
${HALO}
/* what is left of a colour behind so much air, and what the air adds */
vec3 through(vec3 c, float far, vec3 d, out float f){ if (d.y < 0.) far = min(far, max(uEye.y, 0.)/-d.y); float a = tauz(uEye.y, d.y, far, uAir.x, uAir.y), b = tauz(uEye.y, d.y, far, uAir.z, uAir.w); f = 1. - exp(-a - b); return mix(c, (uFog*a + uFogB*b)/max(a + b, 1e-6), f) + halo(uEye, d, far, uHaloP, uHaloD, uHaloC, uHaloK, uAir); }
/* light of the lamps on a surface; uFarL: what lamps far above send down here */
uniform vec4 uSpotP[8], uSpotD[8]; uniform vec3 uSpotC, uFarL;
vec3 signal(vec3 p, vec3 n){ vec3 e = uFarL*max(n.y, 0.);
#ifdef INDOORS
  if (p.y < -.02 || abs(mod(p.z + 1.8, 3.6) - 1.8) < .865) return vec3(0.);
#endif
#ifdef FARLIT
  for (int i = 0; i < 14; i++) { vec3 o = uHaloP[i].xyz - p; float d2 = dot(o, o)/9. + .05; o = normalize(o); e += uHaloC[i]*pow(max(-dot(o, uHaloD[i].xyz), 0.), uHaloD[i].w)*max(dot(n, o), 0.)/(d2*3.1416); } return e;
#endif
  for (int i = 0; i < 8; i++) { vec3 o = uSpotP[i].xyz - p; float d2 = dot(o, o)/9. + .05; o = normalize(o); e += uSpotC*pow(max(-dot(o, uSpotD[i].xyz), 0.), 1.5)*max(dot(n, o), 0.)/(d2*3.1416); } return e; }
#endif
#if KIND == 19 || KIND == 20 || KIND == 21
${TOWERS}
#endif
#if KIND == 20
/* wet ground. uWetT: stones, tone and large spots of the asphalt; uRefl: the street upside down; uCrack: cracks of the paint (town one, town two) */
uniform sampler2D uWetT, uRefl, uCrack0, uCrack1; uniform vec2 uRes2; uniform float uMirror, uRain;
float smo(float a, float b, float x){ x = clamp((x - a)/(b - a), 0., 1.); return x*x*(3. - 2.*x); }
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
float ring(vec2 p, float t){ vec2 g = floor(p); float s = 0.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 c = g + vec2(i, j); float a = h2(c + 31.), u = t*(.55 + .4*a) + a*7., k = floor(u); u -= k; vec2 q = c + vec2(h2(c + k*17.), h2(c + k*29. + 5.)); float d = length(p - q), r = u*.95; s += sin((d - r)*34.)*exp(-pow((d - r)*9., 2.))*(1. - u)*(1. - u); } return s; }
#endif
void main(){
  #if defined(LIVE) && !defined(MOVES)
  if (vP.x < uSpan.x || vP.x > uSpan.y) discard;
  #endif
  vec3 v = normalize(uEye - vP), n = normalize(vN); bool back = dot(n, v) < 0.; if (back) n = -n; float far = length(uEye - vP); vec3 col = uCol*vC, glow = uGlow, face = n; float a = 1., rough = uRough, metal = uMetal; vec2 uv = vU + uMove*uT;
  #if KIND == 15
  { float f = 1. - exp(-far*uDense*1.5); gl_FragColor = vec4(mix(vL, vec3(1.), max(f, smoothstep(50., 110., far))), 1.); return; }
  #endif
  #if defined(MAP) && KIND != 14
  vec4 t = texture2D(uMap, uv); col *= t.rgb;
    #if KIND == 11
    if (t.a < .5) discard;
    #endif
    #if KIND == 16
    a = t.a; if (a < .01) discard;
    #endif
    #ifdef GLOWOWN
    glow *= texture2D(uLit, uv).rgb;
    #elif defined(GLOWMAP)
    glow *= t.rgb;
    #endif
  #endif
  #if KIND == 12
  { vec3 d = -v; float az = atan(-d.z, -d.x)*DEG, el = asin(clamp(d.y, -1., 1.))*DEG, q = az/uView.z + 4.5, k = mod(q, 2.); vec3 w = pow(texture2D(uMap, vec2(k > 1. ? 2. - k : k, 1. - clamp(.97 - abs(.94 - abs(el/uView.y + uView.x - .03)), .03, .97))).rgb, vec3(1.))*uView.w; if (el > -2.) w += fire(vec2(az, el)); float fr = .04 + .96*pow(1. - clamp(dot(n, v), 0., 1.), 5.); if (uPlain > .5) { gl_FragColor = vec4(w, 1.); return; } gl_FragColor = vec4(w*(1. - fr) + around(reflect(-v, n), .02)*fr*.5, 1.); return; }
  #endif
  #if KIND == 19 || KIND == 21
  { int k = int(vS.x + .5); vec2 g = vec2(abs(face.z) > .5 ? vP.x/(2.*uTowS.x) : vP.z/(2.*uTowS.y), vP.y/uTowS.z); float fl, px = fwidth(vP.y) + 1e-4; vec2 gx = dFdx(g), gy = dFdy(g); vec3 L = floorlight(k, vP, face, -v, gx, gy, fl); if (vP.y < -.01 || vP.y > uTowP[k].z) discard; bool model = uTowS.w > .5 && fl >= uTowR[k].x - .5 && fl <= uTowR[k].y + .5;
    #if KIND == 19
    if (model) discard;
    #else
    if (!model) discard;
    #endif
    float fr = .055 + .945*pow(1. - clamp(dot(n, v), 0., 1.), 5.); vec3 m = mirrored(k, vP, reflect(-v, n), .0015*(far*.0 + 1.)), c;
    #if KIND == 19
    c = L*(1. - fr) + m*fr; a = 1.;
    #else
    c = m; a = fr;
    #endif
    #if KIND == 19
    float f; c = through(c, far, -v, f);
    #endif
    gl_FragColor = vec4(min(c, vec3(60.)), a); return; }
  #endif
  #ifdef VGLOW
  glow *= vC;
  #endif
  #ifdef EACH
  glow *= vL;
  #endif
  #if defined(NOR) && KIND != 14
  { vec3 k = texture2D(uNor, uv).xyz*2. - 1., px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vU), uy = dFdy(vU); vec3 A = cross(py, n), B = cross(n, px), T_ = A*ux.x + B*uy.x, B_ = A*ux.y + B*uy.y; float s = inversesqrt(max(max(dot(T_, T_), dot(B_, B_)), 1e-20)); n = normalize(T_*s*k.x*uRel - B_*s*k.y*uRel + n); }
  #endif
  #if KIND == 20
  vec3 e = vL; float sun = 0.;
  #else
  vec3 e = vL*max(.22, 1. + dot(vS.xyz, n) + vS.w*vH); float sun = 0.;
  #if defined(AIR) && KIND != 19 && KIND != 21
  e += signal(vP, n);
  #endif
  #endif
  #ifdef LIVE
  { vec3 q = uHead.xyz - vP; float d2 = dot(q, q) + .01; q /= sqrt(d2); e += uHeadC*uHead.w*uHead.w/d2*max(dot(n, q), 0.)*smoothstep(uHeadD.w, mix(uHeadD.w, 1., .55), -dot(q, uHeadD.xyz)); for (int i = 0; i < 6; i++) { q = uLive[i].xyz - vP; d2 = dot(q, q) + .01; e += uLiveC[i]*uLive[i].w*uLive[i].w/max(d2, uLive[i].w*uLive[i].w)*max(dot(n, q)/sqrt(d2), 0.); } }
  #endif
  if (uSunN > .5) { sun = max(dot(uSkyR*n, uSunD.xyz), 0.)*step(0., dot(uSkyR*face, uSunD.xyz)); if (sun > 0.) { sun *= shade(); e += uSunC*sun; } }
  if (uPlain > .5) { gl_FragColor = vec4(min(min(col, vec3(.92))*max(e, uAmb*.15) + glow, vec3(24.)), 1.); return; }
  float nv = max(dot(n, v), .02); vec3 F0 = mix(vec3(uF0), min(col*1.05, vec3(1.)), metal), c = glow;
  #if KIND == 2
  { vec3 up = face, tx = normalize(cross(up, abs(up.z) < .9 ? vec3(0,0,1) : vec3(1,0,0))), ty = cross(up, tx); vec2 g = vec2(0), p = vec2(dot(vP, tx), dot(vP, ty)); vec3 q = vec3(p*.9, uT*.23); for (int k = 0; k < 3; k++) { float w = vn(q); g += vec2(vn(q + vec3(.1,0,0)) - w, vn(q + vec3(0,.1,0)) - w)*10.*pow(.62, float(k)); q = q*2.1 + 17.; } n = normalize(up - (tx*g.x + ty*g.y)*uWater.w); nv = max(dot(n, v), .02); float fr = .02 + .98*pow(1. - nv, 5.); if (back) fr = .25 + .75*fr; c = around(reflect(-v, n), .02)*fr + uDeep*(e + uAmb*.6)*(1. - fr); a = mix(uSoft, 1., fr); }
  #elif KIND == 8
  { float tt = uT*1.3; float w = vn(vec3(vU.x*9., vU.y*1.3 + tt, 3.)), w2 = vn(vec3(vU.x*27., vU.y*2.6 + tt*1.35, 8.)), foam = smoothstep(.50, .90, w*.55 + w2*.55)*.62 + .06, fr = .03 + .97*pow(1. - nv, 5.); c = (e + uAmb*.8)*vec3(.86, .95, .97)*foam + around(reflect(-v, normalize(n + vec3(w - .5, 0., w2 - .5)*.3)), .1)*min(fr*1.6, 1.); a = min(foam + fr + .10, 1.); }
  #elif KIND == 1
  { float fr = uF0 + (1. - uF0)*pow(1. - nv, 5.), uSoft_ = 0.;
    #ifdef STREAMS
    fr = min(fr, .30);
    c = min(around(reflect(-v, n), .02), e*6. + .03)*fr + col*e*uSoft; { vec4 W = stream(vP.xz - v.xz*.14); float in_ = W.a > -.4 ? .26*smoothstep(0., .03, W.r - vP.y)*smoothstep(.15, .5, length(v.xz)) : 0.; c = mix(c, vec3(.0019, .0184, .0200) + e*vec3(.07, .20, .18), in_); uSoft_ = in_; }
    #else
    c = around(reflect(-v, n), .02)*fr + col*e*uSoft;
    #endif
    a = clamp(max(fr + uSoft, uSoft_ + fr), 0., 1.); }
  #elif KIND == 7
  { float fr = .02 + .98*pow(1. - nv, 5.); c = around(reflect(-v, n), .05)*fr + around(refract(-v, n, .75), .05)*.9; }
  #elif KIND == 14
  { vec2 q = vec2(vP.x, -vP.z), gx = dFdx(q), gy = dFdy(q); float halo = 0.; if (uStone.z > 0.) { vec2 w = vec2(mod(q.x + uRun.x - uStone.x + 12., 24.) - 12., q.y - uStone.y); float r = length(w/uStone.zw), k = 1./pow(max(r, 1.), 1.35); q += w*vec2(k, -k); halo = smoothstep(1.35, 1., r); }
    float l = floor(q.y + .5), m = clamp(l, 0., uLast), fy = q.y + .5 - l; vec4 own = texture2D(uLane, vec2((m + .5)/512., .5)); float xi = q.x + own.r + uRun.x, s = abs(m - uRun.y)*uRun.z*uRun.w, ey = abs(gx.y) + abs(gy.y), ex = abs(gx.x) + abs(gy.x), edge = min(fy, 1. - fy); if (abs(gx.x) > abs(gy.x)) gx.x += sign(gx.x)*s; else gy.x += (gy.x < 0. ? -1. : 1.)*s;
    vec2 w = vec2(xi, -q.y - m*3.7)/uMetres; gx.y = -gx.y; gy.y = -gy.y; vec4 t = textureGrad(uMap, w, gx/uMetres, gy/uMetres); vec3 N = vec3(0., 1., 0.), c0 = uCol*t.rgb*(.84 + .32*vr(vec3(xi, q.y + m*3., 1.), 4.)); float coat = uCoat, sh = uShore.x, wet = 0.;
    #ifdef NOR
    { vec2 k = textureGrad(uNor, w, gx/uMetres, gy/uMetres).xy*2. - 1.; N = normalize(vec3(k.x*uRel, 1., -k.y*uRel)); }
    #endif
    if (uPool > .5) { float mine = 1. - smoothstep(.35, 1.1, abs(q.y - uRun.y)), deep = smoothstep(0., .16, edge - .06), cs = vr(vec3(xi*2., q.y*2., uT*.22), 8.)*.6 + vr(vec3(xi*5., q.y*5., uT*.3 + 7.), 20.)*.4, soft = smoothstep(.35, .05, ex + ey); vec2 g = swell(vec3(xi*2., q.y*2., uT*.35), 8.)*.022 + swell(vec3(xi*6., q.y*6., uT*.6), 24.)*.020 + swell(vec3(xi*15., q.y*15., uT*.9), 60.)*.012*smoothstep(.06, .01, ex + ey); c0 = mix(vec3(.60, .62, .60), c0*(.72 + .9*pow(1. - abs(cs - .5)*2., 5.)*soft), deep); coat = mix(.35, 1., deep); N = normalize(vec3(vec2(g.x, -g.y)*deep*mix(1., .15, mine)*soft, 1.).xzy); rough = .05; }
    if (l > uLast - .5 && q.y > sh - 1.2) { wet = smoothstep(-.42, -.02, q.y - sh + .16*(vn(vec3(q*1.3, 2.)) - .5)); float deep = smoothstep(-.004, .012, q.y - sh); c0 *= mix(1., .42, wet); coat = mix(coat, 1., wet); rough = mix(rough, .03, wet); vec3 p = vec3(q*2.3, uT*.25), p2 = vec3(q*.5, uT*.12); vec2 g = vec2(vn(p + vec3(.1, 0, 0)) - vn(p - vec3(.1, 0, 0)), vn(p + vec3(0, .1, 0)) - vn(p - vec3(0, .1, 0)))*3. + vec2(vn(p2 + vec3(.1, 0, 0)) - vn(p2 - vec3(.1, 0, 0)), vn(p2 + vec3(0, .1, 0)) - vn(p2 - vec3(0, .1, 0)))*6.; c0 = mix(c0, vec3(.020, .027, .026)*(.5 + 8.*t.g), deep); N = normalize(mix(N, vec3(g.x*.020, 1., -g.y*.020), deep)); }
    else { float P = 4., lx = xi - (floor(xi/P) + .5)*P; int k = int(m*5. + .5); float h = k > 999 ? .52 : .60, a = 0.; vec2 dx = vec2(dFdx(vP.x), -dFdx(vP.z)), dy = vec2(dFdy(vP.x), -dFdy(vP.z)); if (s < .03) a = number(vec2(lx, fy - .5), k, h, dx, dy); else for (int i = 0; i < 6; i++) { float x = lx + s*((float(i) + .5)/6. - .5); x -= floor(x/P + .5)*P; a += number(vec2(x, fy - .5), k, h, dx, dy)/6.; } if (k < 100 && s < .5) a = max(a, .85*digit((vec2(lx, fy - .5) - vec2(k < 10 ? .42 : .60, -.19))/.34, 10, dx/.34, dy/.34)); c0 = mix(c0, uNumC, a*(.72 + .28*smoothstep(.3, .55, vr(vec3(xi*3., q.y*3., 5.), 12.)))); float sl = .011, b = max(sl, ey*1.2), z = smoothstep(b, b*.5, edge)*min(sl/b, 1.); c0 *= 1. - .96*z; coat *= 1. - z; }
    c0 *= 1. - .55*halo; e += uFloorE*own.gba; c = c0*e; float ny = max(dot(N, v), .02), fr = (uF0 + (1. - uF0)*pow(1. - ny, 5.)*(1. - rough))*coat; if (uMirror > .5) { vec2 o = N.xz*vec2(.55, .9); vec3 r = textureLod(uRefl, clamp(gl_FragCoord.xy/uRes2 + vec2(dot(o, normalize(vec2(-v.z, v.x) + 1e-5)), -abs(dot(o, normalize(v.xz + 1e-5))))*min(3./(far + 1.) + .25, 1.), vec2(.002), vec2(.998)), rough*7.).rgb; c = c*(1. - fr) + min(r, vec3(24.))*fr; if (sun > 0.) { vec3 L_ = uSunD.xyz, h = normalize(L_ + v); float a_ = max(rough*rough, .006), nh = max(dot(N, h), 0.), dn = nh*nh*(a_*a_ - 1.) + 1.; c += uSunC*shade()*coat*min(a_*a_/(dn*dn)*.25, 40.)*(.04 + .96*pow(1. - max(dot(h, v), 0.), 5.))*smoothstep(.0, .02, L_.y); } }
  }
  #elif KIND == 18
  { float tau = 1. - vU.y, wh = smoothstep(.10, 1.5, tau), w2 = smoothstep(.45, 1.5, tau); vec2 q = vec2(vU.x, tau - uT); vec4 A = texture2D(uStrand, q/vec2(2.1, 1.3)), B = texture2D(uStrand, q/vec2(.83, .9) + vec2(.3, 0)), C = texture2D(uStrand, q/vec2(9.7, 3.1)); float fo = max(clamp((.30 + .75*wh)*smoothstep(.62 - .55*wh, .95 - .45*wh, A.b*.5 + B.b*.3 + C.b*.35), 0., 1.), .34*(1. - smoothstep(.02, .16, tau))*(.6 + .8*A.b));
    if (w2 > 0.) fo = mix(fo, smoothstep(.36, .60, texture2D(uStrand, q/vec2(.62, 3.9) + vec2(0, .37)).b*.42 + texture2D(uStrand, q/vec2(.23, 1.9) + vec2(.7, 0)).b*.30 + texture2D(uStrand, q/vec2(2.7, 1.1) + vec2(.2, 0)).b*.28)*.90, w2);
    vec3 tx = normalize(cross(n, vec3(0, 1, 0)) + 1e-4), N = normalize(n + ((A.r - .5)*tx + (B.g - .5)*cross(n, tx))*.8); float fr = (.02 + .98*pow(1. - max(dot(N, v), .02), 5.))*(1. - .93*w2)*(1. - fo); vec3 px = dFdx(vP), py = dFdy(vP), A3 = cross(py, n), B3 = cross(n, px), dn3 = -(A3*dFdx(vU.y) + B3*dFdy(vU.y)); float back_ = v.y > 0. ? smoothstep(-.10, .25, dot(normalize(dn3.xz + 1e-9), v.xz)) : 1.; a = (fo + fr + .04)*mix(back_, 1., smoothstep(.5, 1.4, tau)); { vec4 W = stream(vP.xz); if (W.a > -.4) a *= smoothstep(.14, 0., W.r - vP.y); } vec3 o = (vec3(.74, .80, .79)*(e + .0175)*(fo + .03) + min(around(reflect(-v, N), .1), e*6. + .03)*fr)*a/(fo + fr + .04); float f = 1. - exp(-far*uDense); vec4 mi = spray(uEye, -v, far); gl_FragColor = vec4(mix(min(o, vec3(40.)), uFog*a, f)*mi.a + mi.rgb*a, a); return; }
  #elif KIND == 17
  { vec2 p = vP.xz; if (p.x < uClip.x || p.x > uClip.y) discard; vec4 A = stream(p); const float E_ = .05; vec2 g = vec2(stream(p + vec2(E_, 0)).r - stream(p - vec2(E_, 0)).r, stream(p + vec2(0, E_)).r - stream(p - vec2(0, E_)).r)/(2.*E_), v2 = A.gb; float fo = clamp(A.a, 0., 1.), am = .035 + .10*smoothstep(.15, 2.2, length(v2)) + .22*fo; vec2 d2 = ((rip(p, v2, 1.7).xy - .5) + (rip(p.yx + 5.3, v2.yx, .56).yx - .5)*.75 + (rip(p + 2.1, v2, 6.1).xy - .5)*.9)*2.*am; n = normalize(vec3(-g - d2, 1.).xzy); if (back) n = -n; nv = max(dot(n, v), .02);
    float pat = rip(p + 9., v2, 1.3).a*.62 + rip(p*1.7 + 3., v2*1.7, 1.3).a*.38, w = fo*smoothstep(1. - fo*1.05, 1.30 - fo*.85, pat + .14*fo), fr = .02 + .98*pow(1. - nv, 5.); if (back) fr = .25 + .75*fr; vec3 r = reflect(-v, n); if (!back) r.y = max(r.y, .02); vec3 env = mix(e*vec3(.06, .10, .10), min(around(r, .03), mix(e*.9 + .006, vec3(40.), uWide)), mix(smoothstep(.02, .45, r.y)*.7, 1., uWide)); vec3 sp = vec3(0);
    for (int i = 0; i < 8; i++) { vec3 q = uLampP[i].xyz - vP; float d = dot(q, q) + .02; q /= sqrt(d); float R = uLampP[i].w/sqrt(d), s = R + .025 + .003*far; sp += uLampC[i]*SEEN(uLampC[i]*R*R*max(dot(n, q), 0.))*fr*1.6*R*R/(s*s)*smoothstep(s*s, s*s*.12, 2. - 2.*dot(reflect(-v, n), q)); }
    vec3 o = mix(env*fr + min(sp, vec3(8.)), vec3(.74, .80, .79)*(e + uAmb*.3), w); a = mix(fr, 1., w); float f = 1. - exp(-far*uDense); vec4 mi = spray(uEye, -v, far); gl_FragColor = vec4(mix(min(o, vec3(40.)), uFog*a, f)*mi.a + mi.rgb*a, a); return; }
  #elif KIND == 20
  { vec2 q = vec2(vP.x, -vP.z)/3.; float b1 = texture2D(uWetT, q/11.7).b, b2 = texture2D(uWetT, q/3.1 + .3).b, pu = 0., coat = .7; vec3 em = vec3(0); bool calm_ = false;
    #if WET == 1
    { float gut = min(q.y - .25, 15.35 - q.y), pv = b1*.55 + b2*.45 + (q.y > .2 && q.y < 15.4 ? .10*smo(1.1, 0., gut) : 0.) + (texture2D(uWetT, q).r - .5)*.05, damp = smo(.34, .56, pv); pu = smo(.56, .595, pv)*uRain; col *= (.6 + .8*b1)*mix(.78, .42, damp); rough = mix(mix(.42, .26, damp), .015, pu); coat = mix(.55 + .45*damp, 1., pu)*max(uRain, .6); }
    #elif WET == 2
    pu = smo(.58, .61, texture2D(uWetT, q/3.7 + .1).b)*uRain; col *= mix(.80, .55, pu); rough = mix(.30, .02, pu); coat = mix(.7, 1., pu)*max(uRain, .6);
    #elif WET == 5
    { int K = int(vS.x + .5); bool big = vS.w > 1.5; vec2 u = vec2(vU.x*4. - 2., .3 - vU.y*.6), w = vec2(u.x/4. + .5, u.y/.6 + .5); if (K == 3 || K == 7 || K == 9 || K == 12) w.x = 1. - w.x; if (K == 4 || K == 7 || K == 10) w.y = 1. - w.y; w.y = 1. - w.y; vec3 c1 = (K == 1 ? texture2D(uCrack0, w) : texture2D(uCrack1, w)).rgb; float fk = float(K), b0 = texture2D(uWetT, u*.9 + fk*.37).b, b3 = texture2D(uWetT, u*3.3 + fk*.21).b, h_ = texture2D(uWetT, u).r, dt = texture2D(uWetT, (u*1.7 + fk*.13).yx).g, oy = K == 7 ? .08 : 0.; vec2 g = abs(u - vec2(vS.y, oy)), hw = vec2(.25, .15); bool pane = g.x < hw.x && g.y < hw.y, bar = false; if (pane) { vec2 z = vec2(mod(u.x - vS.y + hw.x, hw.x*.5), mod(u.y - oy + hw.y, hw.y)); bar = min(z.x, hw.x*.5 - z.x) < .0035 || min(z.y, hw.y - z.y) < .0035 || hw.x - g.x < .008 || hw.y - g.y < .008; }
      float edge = min(2. - abs(u.x), .3 - abs(u.y)), wn = b0*.55 + b3*.45 + (h_ - .5)*.10 + .16*smo(.05, 0., edge), ho = smo(.690, .700, wn); if (K == 6) ho = smo(.62, .628, wn + .07*smo(1.5, .5, abs(u.x + .45)) + .34*smo(.95, .55, abs(u.x + .45))*smo(.30, .20, abs(u.y))); float ray = abs(mod(u.x + 2., .25) - .125); if (ray > .119 || edge < .006 || big) ho = 0.;
      float ck = big ? c1.r*.92 : smo(.72, 1.05, c1.r + (h_ - .5)*.6)*(.16 + .5*smo(.42, .66, b0)); col = vec3(.70, .71, .70)*mix(1., .5, smo(.40, .75, dt)*.5 + smo(.35, .8, b3)*.3)*(.82 + .16*h_); col = mix(col, vec3(.045, .046, .05), ck)*(1. - (big ? .25 : .10)*c1.b); if (big) { em = vec3(1., .56, .22)*c1.g; coat = 0.; } else { pu = smo(.58, .62, texture2D(uWetT, u/3.1 + fk*.3).b)*uRain; rough = mix(.36, .02, pu); coat = uRain*mix(.75, 1., pu); col *= mix(1., .7, pu); }
      em += vec3(1., .78, .50)*vS.z*(.030 + .05*smo(.45, .7, b0))*mix(1., .45, smo(.105, .122, ray))*(1. - c1.r*.6)*2.4; if (bar) { col = vec3(.10); em = vec3(0); coat = 0.; rough = .4; } else if (pane || ho > .5) { if (vS.w > .5 && !big) discard; col = vec3(.01); em = vec3(1., .74, .45)*vS.z*.55; coat = 1.; rough = .02; pu = 1.; calm_ = true; }
      e += signal(vP, n); }
    #elif WET == 4
    rough = uRough; coat = .72*max(uRain, .6);
    #endif
    n = normalize(mix(n, face, pu)); if (uRain > .01 && pu > .05 && far < 16. && !calm_) { vec2 k = vec2(.002, 0), p = q*4.2; n = normalize(n - vec3(ring(p + k.xy*4., uT) - ring(p - k.xy*4., uT), 0., ring(p - k.yx*4., uT) - ring(p + k.yx*4., uT))*.09*pu*uRain*smo(16., 5., far)); }
    vec4 T_ = beside(vP); e = e*mix(.10, 1., T_.a) + T_.rgb; nv = max(dot(n, v), .02); float fr = (uF0 + (1. - uF0)*pow(1. - nv, 5.)*(1. - rough*.8))*coat, al = rough*rough; vec2 uv0 = gl_FragCoord.xy/uRes2, o = (n - face).xz; vec2 flat_ = normalize(vec2(-v.z, v.x) + 1e-5); uv0 += vec2(dot(o, flat_), -abs(dot(o, normalize(v.xz + 1e-5))))*.55*pu; float sy = al*1.1, sx = max(al*nv*1.2, .0006); vec3 r = vec3(0); float W_ = float(textureSize(uRefl, 0).x);
    if (abs(vP.y - uMirror) < .5 && face.y > .6) { if (sy < .004) r = textureLod(uRefl, clamp(uv0, .002, .998), 0.).rgb; else { float l = log2(max(max(sx, sy*.22)*W_, 1.)), s = 0.; for (int i = -4; i <= 4; i++) { float t = float(i)/4., w = exp(-t*t*2.2); r += min(textureLod(uRefl, clamp(uv0 + vec2(0., t*sy*1.7), .002, .998), l).rgb, vec3(24.))*w; s += w; } r /= s; } } else r = mix(around(reflect(-v, n), max(rough, .3)), heaven(reflect(-v, n)), smoothstep(12., 50., vP.y));
    vec3 sp = vec3(0); if (coat > .01) for (int i = 0; i < 14; i++) { vec3 o = uHaloP[i].xyz - vP; float rr = length(o); o /= rr; float nl = dot(n, o); if (nl <= 0.) continue; float g = pow(max(-dot(o, uHaloD[i].xyz), 0.), uHaloD[i].w)*5./(rr*rr); vec3 h = normalize(o + v); float w = max(al, .0012), nh = max(dot(n, h), 0.); w = min(w + uHaloP[i].w/rr*.6, 1.); float dn = nh*nh*(w*w - 1.) + 1., D_ = w*w/(3.1416*dn*dn), F_ = uF0 + (1. - uF0)*pow(1. - max(dot(v, h), 0.), 5.), kk = al*.5, s = coat*min(D_*F_/((nl*(1. - kk) + kk)*(nv*(1. - kk) + kk)*4.), 400.)*g*nl; if (s*max(uHaloC[i].r, uHaloC[i].g) < .002) continue;
      vec3 iv = 1./(o + vec3(1e-5)); bool shut = false; for (int k = 1; k < 13 && !shut; k++) { vec4 P = uTowP[k]; if (P.z < vP.y + .05) continue; vec3 a_ = (vec3(P.x - uTowS.x, 0., P.y - uTowS.y) - vP)*iv, b_ = (vec3(P.x + uTowS.x, P.z, P.y + uTowS.y) - vP)*iv, lo = min(a_, b_), hi = max(a_, b_); float t0 = max(lo.x, max(lo.y, lo.z)), t1 = min(hi.x, min(hi.y, hi.z)); shut = t1 > max(t0, .02) && t0 < rr; } if (!shut) sp += uHaloC[i]*s; }
    c = col*e*(1. - fr*.9) + min(r, vec3(24.))*fr + min(sp, vec3(24.)) + em; }
  #elif KIND == 13
  c = vec3(0.); a = vC.r;
  #ifdef FADES
  a *= vS.w;
  #endif
  #elif KIND != 3
  { vec3 Fq = F0 + (max(vec3(1. - rough), F0) - F0)*pow(1. - nv, 5.), sp = vec3(0);
    #ifdef THING
    Fq = mix(F0, Fq, .45);
    #endif
    #ifdef STREAMS
    vec3 env_; { vec4 A = stream(vP.xz); vec3 R = reflect(-v, n); env_ = around(R, rough); if (A.a > -.4 && A.r > vP.y) Fq *= .12; else if (R.y < 0.) { vec2 h = vP.xz + R.xz*clamp((vP.y - (A.a > -.4 ? A.r : uGrid.w))/max(-R.y, .05), 0., 6.); vec4 B = stream(h); env_ = mix(env_, vec3(.0035, .0235, .0235) + e*(vec3(.05, .22, .20) + .5*max(B.a, 0.))*(1. - .65*metal), smoothstep(-.5, -.3, B.a)*smoothstep(0., -.06, R.y)); } }
    env_ = mix(env_, e*.42, .75*metal);
    #define ENV env_
    #define ENVMAX mix(e*9. + .03, e*1.2 + .004, metal)
    #else
    #define ENV around(reflect(-v, n), rough)
    #define ENVMAX vec3(16.)
    #endif
    float a_ = max(rough*rough, .012);
    if (uLamps > .5) for (int i = 0; i < 8; i++) { vec3 q = uLampP[i].xyz - vP; float d2 = dot(q, q) + .02; q /= sqrt(d2); vec3 h = normalize(q + v); float nl = max(dot(n, q), 0.), nh = max(dot(n, h), 0.), w = min(a_ + uLampP[i].w/sqrt(d2)*.5, 1.), dn = nh*nh*(w*w - 1.) + 1.; sp += uLampC[i]*SEEN(uLampC[i]*uLampP[i].w*uLampP[i].w/d2*nl)*uLampP[i].w*uLampP[i].w/d2*nl*(F0 + (1. - F0)*pow(1. - max(dot(h, v), 0.), 5.))*min(a_*a_/(dn*dn)*.5/mix(2.*nl*nv + 1e-3, nl + nv, a_), 40.); }
    if (sun > 0.) { vec3 l = uSunD.xyz*uSkyR, h = normalize(l + v); float nh = max(dot(n, h), 0.), dn = nh*nh*(a_*a_ - 1.) + 1.; sp += uSunC*sun*(F0 + (1. - F0)*pow(1. - max(dot(h, v), 0.), 5.))*min(a_*a_/(dn*dn)*.25/max(nv, .1), 30.); }
    float lit = min(dot(e, vec3(.33))/max(dot(uAmb, vec3(.5)), .02), 1.);
    c += (metal > .5 ? col*.25 : col*(1. - Fq.g))*e + min(sp, vec3(16.))*max(lit, .2) + min(ENV, ENVMAX)*Fq*mix(1., .35, smoothstep(.45, .9, rough))*clamp(lit + .15, 0., 1.);
  }
  #endif
  #if defined(STREAMS) && KIND != 17 && KIND != 18 && KIND != 1
  { vec4 A = stream(vP.xz); float u = A.r - vP.y, on = smoothstep(-.6, -.2, A.a); if (on > 0. && u > 0.) { const vec3 SOAK = vec3(.62, .135, .115); vec3 T_ = exp(-SOAK*u/max(abs(v.y), .35)); c = mix(c, c*exp(-SOAK*u*1.15)*(.42 + .55*web(vP)*smoothstep(0., .1, u))*T_ + vec3(.0019, .0184, .0200)*(1. - T_), on); } else if (on > 0.) c *= mix(1., (KIND == 0 ? mix(1., .74, smoothstep(.16, .04, -u)) : 1.)*(1. + .12*(web(vP*.7 + 3.) - .55)*smoothstep(6., 0., -u)), on); }
  #endif
  if (uWater.x > .5 && KIND != 2) { float dep = uWater.y - dot(vP, uWN); if (dep > .01) c *= exp(-dep*vec3(.34, .060, .048)*1.6)*(1. + uWater.z*pow(1. - abs(vn(vec3(vP.xz*1.9 + vP.y, uT*.5)) - .5)*2., 6.)); }
  float f = 1. - exp(-far*uDense);
  #ifdef AIR
  c = through(c, far, -v, f); gl_FragColor = vec4(min(c, vec3(60.)), a); return;
  #endif
  #ifdef LIVE
  if (uSpan.z > 0.) { float s = clamp((uSpan.w - uEye.x)/(vP.x - uEye.x), 0., 1.); c = mix(mix(c, uFog, 1. - exp(-far*(1. - s)*uDense)), uFog2, 1. - exp(-far*s*uSpan.z)); f = 0.; }
  #endif
  c = mix(c, uSkyOn > .5 ? mix(uFog, sky(-v), .35) : uFog, f);
  #ifdef STREAMS
  { vec4 mi = spray(uEye, -v, far); c = c*mi.a + mi.rgb; }
  #endif
  gl_FragColor = vec4(min(c, vec3(60.)), mix(a, 1., f*.6));
}`;
export const DOME = [`varying vec3 vD; void main(){ vD = (modelMatrix*vec4(position, 0.)).xyz; gl_Position = projectionMatrix*viewMatrix*modelMatrix*vec4(position, 1.); gl_Position.z = gl_Position.w*.99999; }`, `varying vec3 vD; ${SKY} uniform sampler2D uCloud; uniform vec3 uCloudC; uniform float uClouds, uStars, uT;
#ifdef PICTURES
uniform sampler2D uPicA, uPicB; uniform vec4 uPic, uPicR;
vec3 pic(sampler2D t, vec3 d, float turn, float most){ return pow(textureLod(t, vec2(atan(d.x, -d.z)/6.2831853 + .5 - turn, clamp(1. - asin(clamp(d.y, 0., 1.))/1.5707963, .002, .998)), 0.).rgb, vec3(2.4))*most; }
#endif
#ifdef AIR
${AIRS}
uniform vec3 uFog, uEye, uEyeB; uniform float uGround; uniform vec4 uAirB, uHaloP[14], uHaloD[14], uHaloBP[14], uHaloBD[14]; uniform vec3 uHaloC[14], uHaloK, uHaloBC[14], uHaloBK;
${HALO}
#endif
float h3(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); } float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void main(){ vec3 d = normalize(vD), s = sky(d), w = uSkyR*d;
#ifdef PICTURES
s = mix(pic(uPicA, d, uPicR.x, uPic.y), pic(uPicB, d, uPicR.y, uPic.z), uPic.x) + uSunC*14.*smoothstep(cos(uSunD.w*1.5), cos(uSunD.w*1.1), dot(d, uSunD.xyz));
#endif
 if (uClouds > 0. && w.y > .02) { vec2 p = w.xz/(w.y + .22)*1.6; float q = 0., g = .5; vec3 r = vec3(p, uT*.01); for (int i = 0; i < 5; i++) { q += g*n3(r); r = r*2.1 + 7.; g *= .5; } float cl = smoothstep(.50, .80, q)*uClouds*smoothstep(.02, .25, w.y); s = mix(s, mix(uCloudC, s*.75, smoothstep(.55, .95, q)), cl); } if (uStars > 0.) { vec3 g = floor(w*190.); s += uStars*smoothstep(.9968, 1., h3(g))*smoothstep(.45, 0., length(fract(w*190.) - .5))*vec3(.8, .9, 1.); }
#ifdef AIR
s *= mix(1., smoothstep(-.03, -.006, d.y), uGround); s = mix(uFog, s, exp(-min(uAir.x*uAir.y*exp(-max(uEye.y, 0.)/uAir.y)/max(d.y, .004), 30.))) + halo(uEye, d, 2e4, uHaloP, uHaloD, uHaloC, uHaloK, uAir) + halo(uEyeB, d, 2e4, uHaloBP, uHaloBD, uHaloBC, uHaloBK, uAirB);
if (uEye.y < 12.) s *= smoothstep(-.35, -.12, d.y);
#endif
 gl_FragColor = vec4(min(s, vec3(60.)), 1.); }`];
const FULL = `varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export const DOWN = [FULL, `varying vec2 vU; uniform sampler2D uTex; uniform vec2 uPx; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec3 q = texture2D(uTex, vU + vec2(x, y)*uPx*1.2).rgb; c += min(q, vec3(60.))*float((2 - abs(x))*(2 - abs(y)))/16.; } gl_FragColor = vec4(c, 1.); }`];
export const UP = [FULL, `varying vec2 vU; uniform sampler2D uTex, uLow; uniform vec2 uPx; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture2D(uLow, vU + vec2(x, y)*uPx).rgb*float((2 - abs(x))*(2 - abs(y)))/16.; gl_FragColor = vec4(mix(texture2D(uTex, vU).rgb, c, .62), 1.); }`];
export const LAST = [FULL, `varying vec2 vU; uniform sampler2D uTex, uGlowT; uniform float uExpo, uTime, uBloom, uAgx, uContrast, uSat, uLift; uniform vec2 uRes;
vec3 aces(vec3 x){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); x = a*x; vec3 p = x*(x + .0245786) - .000090537, q = x*(.983729*x + .4329510) + .238081; return clamp(b*(p/q), 0., 1.); }
vec3 agx(vec3 v){ const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104), N = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); v = clamp((log2(max(M*v, vec3(1e-10))) + 12.47393)/16.5, 0., 1.); vec3 x2 = v*v, x4 = x2*x2; v = 15.5*x4*x2 - 40.14*x4*v + 31.96*x4 - 6.868*x2*v + .4298*x2 + .1191*v - .00232; v = pow(max(v, 0.), vec3(uContrast)); v = mix(vec3(dot(v, vec3(.2126, .7152, .0722))), v, uSat); return clamp(N*v, 0., 1.); }
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
void main(){ vec2 c = vU - .5; vec3 h = mix(texture2D(uTex, vU).rgb, texture2D(uGlowT, vU).rgb, uBloom)*uExpo*(1. - dot(c, c)*.5), l; if (uAgx > .5) l = agx(h); else if (uAgx < -.5) { l = clamp(h, 0., 1.); l = mix(l*12.92, 1.055*pow(l, vec3(1./2.4)) - .055, step(.0031308, l)); } else { l = pow(aces(h), vec3(1./2.2)); l = mix(l, l*l*(3. - 2.*l), .30*uContrast); l = mix(vec3(dot(l, vec3(.3, .59, .11))), l, uSat); } if (uLift > 0.) { l = pow(max(l, 0.), vec3(2.2))*uLift; l = pow(l*(1. + l/(uLift*uLift))/(1. + l), vec3(1./2.2)); } l += (hs(vU*uRes + fract(uTime)*61.) - .5)*.014; gl_FragColor = vec4(l, 1.); }`];

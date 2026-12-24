// The Infinite Toy Store: one vertex shader and one fragment shader for everything
export const VERT = /* glsl */`
#include <batching_pars_vertex>
varying vec3 vP, vN, vL, vG, vC, vO; varying vec2 vU; varying float vD;
uniform vec3 uNear; uniform vec2 uCell; uniform float uFar, uPix; uniform vec3 uFlatL, uFlatG;
#ifdef BAKED
attribute vec4 _light, _glow;
#endif
attribute vec4 color;
#ifdef BULB
attribute vec4 bulb; attribute vec4 tint;
#endif
void main() {
  mat4 m = modelMatrix; vec3 p = position, n = normal; vC = color.rgb; vL = uFlatL; vG = uFlatG; vU = uv; vO = position;
#ifdef USE_BATCHING
  mat4 b = getBatchingMatrix(getIndirectIndex(gl_DrawID)); vG = vec3(b[0][3], b[1][3], b[2][3]); b[0][3] = b[1][3] = b[2][3] = 0.; vL = getBatchingColor(getIndirectIndex(gl_DrawID)).rgb; m = m * b;
#endif
#ifdef BAKED
  vL = _light.rgb * _light.rgb * 4.; vG = _glow.rgb * _glow.rgb * 4.;
#endif
#ifdef BULB
  vec3 c = (m * vec4(bulb.xyz, 1.)).xyz; float d = distance(c, cameraPosition), r = max(bulb.w, d * uPix * .9); vC = tint.rgb * min(1., bulb.w * bulb.w / (r * r) * 1.6); vU = vec2(tint.a, 0.); vec4 w = vec4(c + position * r, 1.);
#else
  vec4 w = m * vec4(p, 1.);
#endif
#ifdef FARTOYS
  /* the shelves round the player hold the real toys: their coarse copies fold up */
  vec2 q = p.xz + uCell, lo = vec2(floor((p.x + 12.) / 1.5) * 1.5 - 12., p.z < 0. ? -12. : 0.) + uCell, hi = lo + vec2(1.5, 12.); vec2 e = max(max(lo - uNear.xz, uNear.xz - hi), 0.);
  if (uFar > 0. && length(e) < uFar) w = vec4(0., -50., 0., 1.);
#endif
  vP = w.xyz; vN = mat3(m) * n; vec4 v = viewMatrix * w; vD = length(v.xyz); gl_Position = projectionMatrix * v;
}`;
export const FRAG = /* glsl */`
precision highp float; precision highp int;
varying vec3 vP, vN, vL, vG, vC, vO; varying vec2 vU; varying float vD;
uniform sampler2D map, iris, seen; uniform vec4 uM; uniform vec3 uE, uFog, uSky, uUp; uniform float uFront, uT, uExpo, uKind, uPupil, uScale; uniform vec2 uRes, uStr; uniform vec4 uSpot, uSpotD; uniform mat3 uBall;
float hs(vec3 p){ p = fract(p*.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y)*p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + vec3(1,1,1)), f.x), f.y), f.z); }
float on(float z){ return 1. - smoothstep(uFront - 1.5, uFront + 1.5, abs(z)); }
/* the ceiling lamps as a rough surface mirrors them */
float lampsAt(vec3 p, vec3 r, float blur){ if (r.y < .02) return 0.; float k = (3.6 - p.y)/r.y; vec2 q = p.xz + r.xz*k; float w = .02 + blur*k; vec2 g = vec2(mod(q.x, 3.) - 1.5, mod(q.y, 6.) - 3.); if (length(q - vec2(0., 4.2)) < 3.4) return 0.;
  vec2 s = vec2(.3, .6), a = smoothstep(-s - w, -s + w, g) - smoothstep(s - w, s + w, g); return a.x*a.y*on(q.y)*exp(-k*.02); }
vec3 aces(vec3 x){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); x = a*x; vec3 p = x*(x + .0245786) - .000090537, q = x*(.983729*x + .4329510) + .238081; return clamp(b*(p/q), 0., 1.); }
vec4 done(vec3 c){ vec2 u = gl_FragCoord.xy/uRes - .5; c = aces(c*uExpo*(1. - dot(u, u)*.62)); c = pow(c, vec3(1./2.2)); return vec4(c + (hs(vec3(gl_FragCoord.xy, uT)) - .5)*.012, 1.); }
/* one eye, in units of its radius, looking along -z. the coloured part lies behind a clear bulge */
vec3 eyeball(vec3 p, vec3 d, vec3 n, out float shine){ float r = length(p.xy); vec3 white = vec3(.62, .56, .50)*(.92 + .12*vn(p*9.)); { float a = atan(p.y, p.x), wob = vn(p*4.)*1.2; for (int k = 0; k < 3; k++) { float f = 5. + 6.*float(k), x = abs(fract(a*f/6.2831853 + wob*.55 + r*.8 + .37*float(k)) - .5); white = mix(white, vec3(.50, .10, .07), smoothstep(.035, 0., x)*smoothstep(.50, 1.0, r)*.35); } }
  vec3 col = white; if (r < .56) { vec3 t = refract(d, n, 1./1.336); float k = (-.862 - p.z)/max(t.z, 1e-3); vec2 q = (p + t*k).xy/.497; float R = length(q), R2 = R < uPupil ? R/uPupil*.24 : .24 + (R - uPupil)/(1. - uPupil)*.76; vec3 ir = pow(texture2D(iris, vec2(.5) + q/max(R, 1e-5)*R2*.47).rgb, vec3(2.2)); ir = mix(ir*1.25, vec3(.004), smoothstep(uPupil + .02, uPupil - .012, R)); ir *= 1. - .75*smoothstep(.80, 1.0, R); col = mix(white, ir, smoothstep(.515, .455, r)); }
  vec3 q = reflect(d, n); vec2 w = q.xy/max(-q.z, .05) - vec2(-.62, .60); shine = q.z < 0. && r < .6 ? smoothstep(.21, .13, max(abs(w.x)*.8, abs(w.y)*1.15)) : 0.; return col; }
void main(){
  vec3 V = normalize(vP - cameraPosition), N = normalize(vN); if (dot(N, V) > 0.) N = -N; float day = on(vP.z); vec3 c;
#ifdef BULB
  c = vC*3.6*(vU.x < .5 ? uStr.x : uStr.y); gl_FragColor = done(mix(uFog, c, exp(-vD*uScale*.0125))); return;
#endif
  if (uKind > 4.5 && uKind < 5.5) { gl_FragColor = vec4(texture2D(seen, gl_FragCoord.xy/uRes).rgb, 1.); return; }   /* a hole or a window into the other store */
  vec3 a = vC; vec4 t = vec4(1.); float turn = 1.;
#if !defined(BAKED) || defined(FARTOYS)
  turn = .80 + .42*N.y;
#endif
#ifdef PICTURE
  t = texture2D(map, vU); a *= pow(t.rgb, vec3(2.2));
#endif
  vec3 e = vL*day*turn + vG*mix(.55, 1., 1. - day)*(uStr.x + uStr.y)*.58; vec3 E = uE;
  if (uKind > .5 && uKind < 1.5) { E *= day*pow(t.rgb, vec3(2.2)); a *= .6; }                        /* ceiling lamp */
  if (uKind > 1.5 && uKind < 2.5) E *= vC*(uStr.x + uStr.y)*.5;                                     /* small bulbs and strips */
  { vec3 d = uSpot.xyz - vP; float l = length(d); d /= l; float s = smoothstep(uSpotD.w, 1., dot(-d, uSpotD.xyz)); e += vec3(1., .86, .62)*uSpot.w*s*max(dot(N, d), 0.)/(.05 + l*l); }   /* head lamp of the train */
  if (uKind > 2.5 && uKind < 4.5) {                                                                  /* the giant: lit from below, through the hole */
    float up = max(0., .5 - .5*N.y); e = (uUp*(.22 + up) + vec3(.03, .024, .026))*(uKind > 3.5 ? .85 : .42);
    if (uKind > 3.5) { vec3 l = uBall*V, m = uBall*N; float sh; a = eyeball(vec3(vO.x, -vO.z, vO.y)/.012, vec3(l.x, -l.z, l.y), normalize(vec3(m.x, -m.z, m.y)), sh); E = vec3(1., .97, .9)*1.7*sh*(.25 + uUp.g); }
  }
  c = a*e*(uM.w > .5 ? .25 : 1. - uM.y) + E;
  { vec3 R = reflect(V, N); float ci = max(dot(N, -V), 0.); vec3 F0 = uM.w > .5 ? a : vec3(uM.y), F = F0 + (max(vec3(1. - uM.x), F0) - F0)*pow(1. - ci, 5.); vec3 s = vec3(6.2, 5.9, 5.2)*lampsAt(vP, R, .05 + uM.x*uM.x*.9); s += (e*.32 + uFog*.25)*(uM.z > .5 ? 1. : .4); c += F*s; }
  gl_FragColor = done(mix(uFog, c, exp(-vD*uScale*.0125)));
}`;

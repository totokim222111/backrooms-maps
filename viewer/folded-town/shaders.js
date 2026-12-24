// Shaders of The Folded Town. Everything is reckoned with z up, as in the film; the files are y up. MIT, totokim222111
export { QUADV, DOWNF, UPF, POSTF } from '../six-ground-floors/shaders.js';
const HEAD = `precision highp float; precision highp int; precision highp sampler2DArray;
#define PI 3.14159265
`;
const SKY = `
uniform vec3 cam, sk0, sk1, sunD, amb, fill; uniform float skyK, skA, fogk;
vec3 sky(vec3 d){ float h = clamp(d.z, -1., 1.); vec3 c = mix(sk1, sk0, pow(clamp(h*1.15 + .05, 0., 1.), .55)); c = mix(c, sk1*.55, smoothstep(0., -.35, h)); float w = max(dot(normalize(vec3(d.xy, .001)), sunD), 0.); c += vec3(.95, .42, .20)*.30*w*w*exp(-abs(h - .02)*9.); return c*skyK; }
vec3 mist(vec3 d){ return sky(vec3(d.xy, abs(d.z)))*.8*skA + amb; }`;
const LAMPS = `
uniform vec4 lp[24], lc[24]; uniform int nl;                                             // place, reach squared | candela, 1: a street lamp, 2: a head lamp, 0: a bulb
uniform vec3 ld[24];
float shape(int i, vec3 l){ float k = lc[i].w; if (k < .5) return 1.; float c = -dot(l, ld[i]); return k < 1.5 ? clamp(c*1.1 + .06, 0., 1.) : pow(max(c, 0.), 26.) + .02*max(c, 0.); }`;
export const TOWNV = HEAD + `in vec3 position, normal; in vec2 uv; in vec4 color, light, light2; in vec4 a0, a1, a2; uniform mat4 vp; out vec3 P; centroid out vec3 N, C; centroid out vec2 T; flat out int mt; flat out float cold; centroid out vec4 L1, L2;
void main(){ vec4 p = vec4(position.x, -position.z, position.y, 1.); vec3 n = vec3(normal.x, -normal.z, normal.y); P = vec3(dot(a0, p), dot(a1, p), dot(a2, p)); N = vec3(dot(a0.xyz, n), dot(a1.xyz, n), dot(a2.xyz, n)); T = uv; C = color.rgb*color.rgb*2.3; int m = int(color.a*255. + .5); mt = m; L1 = light; L2 = light2; cold = COLD; gl_Position = vp*vec4(P, 1.); }`.replace('COLD', 'a3x').replace('in vec4 a0', 'in float a3x; in vec4 a0');
export const TOWNF = HEAD + `in vec3 P; centroid in vec3 N, C; centroid in vec2 T; flat in int mt; flat in float cold; centroid in vec4 L1, L2; out vec4 o;
uniform vec4 ma[64], mb[64], mc[64]; uniform sampler2DArray pics, bumps, roughs; uniform vec3 tints[8]; uniform sampler2D mirror; uniform vec2 res; uniform vec4 plane; uniform float mirrorOn, clipOn, power, far, time; ` + SKY + LAMPS + `
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
vec3 cub(vec3 v){ v = clamp(v, 0., 1.); return v*v*v*8.; }
void main(){
  if (clipOn > .5 && dot(P, plane.xyz) - plane.w < .004) discard;
  vec4 a = ma[mt], b = mb[mt], e = mc[mt]; int kind_ = int(b.z + .5); vec3 rd = P - cam; float dist = length(rd); rd /= dist; vec3 n = dot(N, N) > 1e-8 ? normalize(N) : vec3(0, 0, 1); if (dot(n, rd) > 0.) n = -n; vec3 g = n, alb = max(C, vec3(0)); vec4 tx = vec4(1);
  if (kind_ == 3) { o = vec4(0, 0, 0, (1. - L2.a)*.92*exp(-dist*fogk)); return; } if (cold < -.5) alb *= tints[int(-cold - .5)];
  if (a.x >= 0.) { tx = texture(pics, vec3(T, a.x)); alb *= lin(tx.rgb); } int kind = int(b.z + .5); if (kind == 2 && tx.a < .5) discard;
  if (b.w > 1.5 && b.w < 2.5) { float w = fwidth(P.z), q = fract(T.y*1.25/.125); alb *= 1. - .30*far*smoothstep(.75, 1., q)*(1. - smoothstep(.02, .10, fwidth(T.y))); }      // clapboards that are flat from afar
  if (a.y >= 0. && dist < 18.) { vec3 m = texture(bumps, vec3(T, a.y)).xyz*2. - 1., dp = dFdx(P), dq = dFdy(P); vec2 du = dFdx(T), dv = dFdy(T); vec3 t = dp*dv.y - dq*du.y, u = dq*du.x - dp*dv.x; float l = max(dot(t, t), dot(u, u)); if (l > 1e-16) { l = inversesqrt(l); l *= du.x*dv.y - du.y*dv.x < 0. ? -1. : 1.; vec3 q = t*l*m.x - u*l*m.y + g*max(m.z, .2); if (dot(q, q) > 1e-6) n = normalize(q); } }
  float rough = a.z, wetk = 0.; if (b.w > 9.5) rough = clamp(texture(roughs, vec3(T, b.w - 10.)).g, .06, 1.); if (b.w > .5 && b.w < 1.5) { vec2 w = T*2.4; float q = vn(w*.55)*.46 + vn(w*1.4 + vn(w*3.)*.8)*.32 + vn(w*5.1)*.22; wetk = smoothstep(.40, .74, q); rough = mix(.36, .05, sqrt(wetk)); alb *= mix(.92, .60, wetk); if (wetk > .3) n = normalize(mix(n, g, wetk*.93)); }
  vec3 tone = cold > .5 ? vec3(.50, 1.32, 4.) : vec3(1.); float ao = clamp(L2.a, 0., 1.), dl = clamp(L1.a, 0., 1.); bool thing = cold < -.5; vec3 W = cub(L1.rgb)*power, I = cub(L2.rgb)*tone*power, D = dl*dl*dl*8.*vec3(1.66, .80, .24)*tone*power;
  vec3 E = thing ? vec3(0) : W + I + D*(.55 + .45*clamp(dot(n, g)*3. - 2., 0., 1.)); E += (sky(normalize(g + vec3(0, 0, .35)))*skA*ao*ao + fill*ao)*PI*.55; vec3 spec = vec3(0); float cs = clamp(-dot(n, rd), .05, 1.), r2 = max(rough*rough, .02), a2 = r2*r2; vec3 F0 = b.y > .5 ? alb : vec3(a.w);
  if (thing || (rough < .5 && dist < 60.)) for (int i = 0; i < nl; i++) { vec3 d = lp[i].xyz - P; float l2 = dot(d, d); if (l2 > lp[i].w) continue; d *= inversesqrt(l2); float q = dot(n, d); if (q <= 0. || dot(g, d) <= 0.) continue; float cut = 1. - l2/lp[i].w; vec3 J = lc[i].rgb*shape(i, d)*cut*cut/max(l2, .03)*q; if (thing) E += J; vec3 h = normalize(d - rd); float nh = max(dot(n, h), 0.), z = nh*nh*(a2 - 1.) + 1.; spec += J*min(a2/(PI*z*z)*.25/max(cs*max(q, .15), .06), 60.)*(F0 + (1. - F0)*pow(1. - max(dot(h, d), 0.), 5.)); }
  vec3 F = F0 + (max(vec3(1. - rough), F0) - F0)*pow(1. - cs, 5.), c = b.y > .5 ? alb*E/PI*.3 : alb*(1. - F.g)*E/PI; c += spec*.8;
  if (b.x > .5) { vec3 r = reflect(rd, n), m = mist(r); if (mirrorOn > .5 && abs(dot(P, plane.xyz) - plane.w) < .05 && dot(g, plane.xyz) > .9) { vec2 q = gl_FragCoord.xy/res + (n - g).xy*.35*(1. - wetk); m = textureLod(mirror, q, rough*9. + (1. - wetk)*1.5).rgb; } c += m*F; } else c += F*E/PI*.5;
  if (dot(e.rgb, vec3(1)) > 0.) c += e.rgb*C*lin(tx.rgb)*power*(e.w < .5 ? tone : vec3(1.));
  float f = exp(-dist*fogk); if (kind == 1) { vec3 r = reflect(rd, g); float k = .04 + .96*pow(1. - clamp(-dot(g, rd), 0., 1.), 5.); o = vec4((mist(r)*k + spec*.5)*f, min(k*1.5, .9)); return; }
  c = c*f + mist(rd)*(1. - f); if (!(dot(c, c) < 1e7)) c = vec3(0); o = vec4(min(c, vec3(60.)), dist); }`;
export const SKYF = HEAD + `in vec2 uv; out vec4 o; uniform vec3 X, Y, Z; ` + SKY + ` void main(){ vec2 q = uv*2. - 1.; vec3 d = normalize(Z + X*q.x + Y*q.y); o = vec4(mix(mist(d), sky(d), exp(-400.*fogk)), 400.); }`;
// the light of the lamps in the mist, in closed form along every view ray; the way each ray goes is the alpha of the picture
export const HALOF = HEAD + `in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec3 X, Y, Z; uniform float halk; ` + SKY + LAMPS + `
void main(){ vec2 q = uv*2. - 1.; vec3 d = normalize(Z + X*q.x + Y*q.y); float tm = textureLod(src, uv, 0.).a; vec3 L = vec3(0); for (int i = 0; i < nl; i++) { vec3 k = lp[i].xyz - cam; float b = dot(k, d), h2 = max(dot(k, k) - b*b, .012); if (h2 > lp[i].w || b < -20.) continue; float h = sqrt(h2), A = (atan((tm - b)/h) + atan(b/h))/h; vec3 m = normalize(k - d*clamp(b, 0., tm)); float s = lc[i].w < .5 ? 1. : .22 + .78*shape(i, m); L += lc[i].rgb*s*A*exp(-max(b, 0.)*fogk)*max(1. - h2/lp[i].w, 0.); } o = vec4(L*fogk*.055*halk, 1.); }`;
export const ADDF = HEAD + `in vec2 uv; out vec4 o; uniform sampler2D src; void main(){ o = vec4(textureLod(src, uv, 0.).rgb, 0.); }`;

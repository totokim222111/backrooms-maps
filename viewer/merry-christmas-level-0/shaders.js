// Shaders of Merry Christmas, Level 0. Two sets of baked light in every corner of the mesh, seven lamps that can be turned one by one. MIT, totokim222111
export { QUADV, DOWNF, UPF, POSTF } from '../six-ground-floors/shaders.js';
const HEAD = `precision highp float; precision highp sampler2DArray; precision highp samplerCube;
`;
export const PLACEV = HEAD + `in vec3 position, normal; in vec2 uv; in vec4 color, light, light2; uniform mat4 vp, at; out vec3 P, N; out vec2 T; out vec3 C; flat out int mt; out vec4 L1, L2;
void main(){ vec4 p = at*vec4(position, 1.); P = p.xyz; N = mat3(at)*normal; T = uv; C = color.rgb*color.rgb*2.3; mt = int(color.a*255. + .5); L1 = light; L2 = light2; gl_Position = vp*p; }`;
export const PLACEF = HEAD + `in vec3 P, N; in vec2 T; in vec3 C; flat in int mt; in vec4 L1, L2; out vec4 o;
uniform vec4 ma[80], mb[80], mc[80]; uniform sampler2DArray pics, bumps; uniform samplerCube env; uniform sampler2D tape, back; uniform vec3 cam, cTv, cFire, cTube[3], tubes; uniform float time, fireK, tvOn, backK, cordK, tint, asleep; uniform vec4 blow;
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
vec3 cub(vec3 v){ return v*v*v*16.; }
float row(float z){ return z > 22. ? tubes.x : z > 12. ? tubes.y : tubes.z; }
void main(){
  vec4 a = ma[mt], b = mb[mt], e = mc[mt]; vec3 n = dot(N, N) > 1e-8 ? normalize(N) : vec3(0, 1, 0), rd = P - cam; float dist = length(rd); rd /= dist; if (dot(n, rd) > 0.) n = -n; vec3 alb = C, g = n; vec4 tx = vec4(1);
  if (a.x >= 0.) { tx = texture(pics, vec3(T, a.x)); alb *= lin(tx.rgb); }
  int kind = int(b.z + .5); if (kind == 2 && tx.a < .08) discard;
  if (a.y >= 0. && dist < 14.) { vec3 m = texture(bumps, vec3(T, a.y)).xyz*2. - 1., dp = dFdx(P), dq = dFdy(P); vec2 du = dFdx(T), dv = dFdy(T); vec3 t = dp*dv.y - dq*du.y, u = dq*du.x - dp*dv.x; float l = max(dot(t, t), dot(u, u)); if (l > 1e-16) { l = inversesqrt(l); vec3 q = t*l*m.x + u*l*m.y + g*max(m.z, .2); if (dot(q, q) > 1e-6) n = normalize(q); } }
  vec3 S = cub(L1.rgb)*cordK; vec4 q = L2*L2*L2*16.; float tv = L1.a*L1.a*L1.a*16.; vec3 E = S + tv*cTv*tvOn + q.x*cFire*fireK + q.y*cTube[0]*tubes.x + q.z*cTube[1]*tubes.y + q.w*cTube[2]*tubes.z; E *= .55 + .45*clamp(dot(n, g)*2. - 1., 0., 1.);
  vec3 F0 = b.y > .5 ? alb : vec3(a.w); float cs = clamp(-dot(n, rd), 0., 1.), rough = a.z; vec3 F = F0 + (max(vec3(1. - rough), F0) - F0)*pow(1. - cs, 5.);
  vec3 c = b.y > .5 ? vec3(0) : alb*E/3.14159; vec3 r = reflect(rd, n); if (b.x > .5 || rough < .45) c += textureLod(env, r, rough*6.).rgb*F*(b.x > .5 ? 1. : .5); else c += E/3.14159*F0*.35;
  if (e.w > 8.5) {                                                                          // television
    vec2 k = T; k.y = 1. - k.y; vec2 w = T - .5; float edge = smoothstep(.5, .47, abs(w.x))*smoothstep(.5, .47, abs(w.y));
    vec3 v = pow(texture(tape, T).rgb, vec3(2.2))*vec3(1.05, 1., 1.02)*2.1*(.86 + .14*sin(T.y*480.*3.14159)); vec3 m = pow(texture(back, T).rgb, vec3(2.2))*backK; c = c*.5 + mix(m, v + vec3(.010, .014, .022), tvOn)*edge; }
  else if (e.w > 7.5) { vec2 u = T*vec2(1., 1.); vec3 s = lin(tx.rgb)*1.1; for (int i = 0; i < 4; i++) { float f = float(i), z = 60. + f*34.; vec2 p = T*z + vec2(sin(time*.3 + f)*.8 + rd.x*6., time*(2.6 + f*.5)); vec2 h = floor(p); float k = hs(h + f*17.); vec2 d = fract(p) - .3 - .4*vec2(k, fract(k*7.3)); s += vec3(.8, .86, 1.)*smoothstep(.16, .05, length(d))*step(.80, k)*.5; } c = s; }
  else if (e.w > 6.5) c += lin(tx.rgb)*e.rgb;                                               // signs, digits
  else if (e.w > 5.5) c += e.rgb*C*row(P.z);                                                // tubes
  else if (e.w > 4.5) { float t = sin(dot(P, vec3(31.7, 47.3, 23.1))*7.); bool tree = P.z < -3.5 && P.y > .1; c += e.rgb*C*cordK*(tree ? .35 + .65*(.5 + .5*sin(time*1.05 + t*6.)) : 1.)*(dist > 14. ? 1.6 : 1.); }
  else if (e.w > 3.5) c += e.rgb*C*(.55 + .65*vn(P.xz*60. + time*vec2(.5, .3)))*fireK;      // embers
  else if (e.w > 2.5) c += e.rgb*C*(.8 + .3*vn(vec2(time*7., P.x*40.)));                    // candles
  else c += e.rgb*C;
  float al = 1.; if (kind == 1) { c = textureLod(env, r, 1.).rgb*(.04 + .7*pow(1. - cs, 5.)); al = .06; } if (kind == 2) al = tx.a*tint; c = mix(c, vec3(.0035, .0028, .0016)*(1. + tubes.x + tubes.y + tubes.z), 1. - exp(-dist*.012)); if (!(dot(c, c) < 1e7)) c = vec3(0); o = vec4(min(c, vec3(60.)), al); }`;
export const FIREV = HEAD + `uniform mat4 vp; uniform vec3 at, cam; uniform vec2 size; out vec2 uv; void main(){ vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1); uv = p; vec3 d = cam - at; d.y = 0.; d = normalize(d); vec3 x = vec3(d.z, 0, -d.x); gl_Position = vp*vec4(at + x*(p.x - .5)*size.x + vec3(0, p.y*size.y, 0), 1.); }`;
export const FIREF = HEAD + `in vec2 uv; out vec4 o; uniform float time, k, what;
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p){ return vn(p)*.55 + vn(p*2.1 + 3.7)*.28 + vn(p*4.3 + 9.1)*.17; }
void main(){ vec2 p = uv; if (what > .5) { float d = (fb(vec2(p.x*3. + time*.05, p.y*2.2 - time*.45)) - .42)*2.6; d = clamp(d, 0., 1.)*smoothstep(0., .15, p.y)*smoothstep(1., .35, p.y)*smoothstep(.5, .1, abs(p.x - .5)); o = vec4(vec3(.16, .13, .11)*d*k, d*.10); return; }
  float y = p.y, w = 0.; vec3 c = vec3(0); for (int i = 0; i < 3; i++) { float f = float(i), x = (p.x - .5 - (f - 1.)*.20)*(2.6 + f*.3); x += (fb(vec2(p.x*3. + f*9., y*2.2 - time*(1.7 + f*.25))) - .5)*(.35 + y)*1.1; float h = .62 + .22*sin(time*(1.3 + f*.4) + f*2.1) + .12*vn(vec2(time*3.1, f*5.)); float e = 1. - y/h; float body = smoothstep(0., .5, e*1.05 - abs(x)*1.35/(.35 + .8*(1. - y))); body *= .55 + .75*fb(vec2(x*2.4 + f, y*3.2 - time*2.6)); w = max(w, body); }
  w *= smoothstep(0., .05, y)*smoothstep(1., .7, y); c = mix(vec3(1.7, .24, .02), vec3(2.6, 1.05, .22), smoothstep(.25, .85, w)); c = mix(c, vec3(3.2, 2.1, .9), smoothstep(.75, 1.15, w)); o = vec4(c*w*k*2.6, w*.35); }`;

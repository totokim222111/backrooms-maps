#define PI 3.14159265
struct Tri { vec4 v0, e1, e2; };                       // v0.w kind
struct Vert { uint n, c; float u, v; };
struct Mat { vec4 a, b, c, d; };                       // tex nrm scale rough | f0 refl metal group | colour, asset | emission, level
struct Inst { vec4 r0, r1, r2; ivec4 k; vec4 t; };     // world to local | first triangle, solid ones, light offset (-1 none), room | emission level (mirror: its number), tint
layout(std430, binding=1) readonly buffer B1 { Tri tr[]; };
layout(std430, binding=2) readonly buffer B2 { uvec4 ix[]; };
layout(std430, binding=3) readonly buffer B3 { Vert vt[]; };
layout(std430, binding=5) readonly buffer B5 { Inst si[]; };
layout(std430, binding=7) readonly buffer B7 { Inst mi[]; };
layout(std430, binding=8) readonly buffer B8 { Mat mats[]; };
layout(std430, binding=9) readonly buffer B9 { uint lit[]; };            // for each corner: bounced light, straight light
// F: rooms 8 each (0 shadow factors a b, first lamp, lamps | 1 ambient, density of air | 2 colour of air, beams | 3 water level, caustics, rain rings first, count | 4 origin ...) | mirrors at 100, 8 each (3 rows, room it leads to, turns colours, lens, ripple) | lamps at 300, 4 each | rings at 1100
layout(std430, binding=19) readonly buffer BF { vec4 F[]; };
layout(binding=17) uniform accelerationStructureEXT world;
uniform float time;
uint pcg(inout uint s){ s = s*747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s)*277803737u; return (w >> 22u) ^ w; }
uint rs; float rnd(){ return float(pcg(rs) >> 8)*5.9604645e-8; }
struct Hit { float t; vec2 uv; int tri, inst; bool mv; };
Hit nohit(float t){ return Hit(t, vec2(0), -1, -1, false); }
// mode 0 the camera and mirrors, 1 light that is gathered
bool want(float k, int mode){ return mode == 0 ? true : (k == 0. || k == 4. || k == 5. || k == 9.); }
int trib(int id, bool mv, int geo, int prim){ ivec4 k = mv ? mi[id].k : si[id].k; return k.x + (geo == 1 ? k.y : 0) + prim; }
void castr(inout Hit h, vec3 o, vec3 d, int mode, uint mask){ rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsNoneEXT, mask, o, 1e-5, d, h.t);
  while (rayQueryProceedEXT(q)) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, false); int t = trib(cu & 0x7fffff, (cu & 0x800000) != 0, rayQueryGetIntersectionGeometryIndexEXT(q, false), rayQueryGetIntersectionPrimitiveIndexEXT(q, false)); if (want(tr[t].v0.w, mode)) rayQueryConfirmIntersectionEXT(q); }
  if (rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionTriangleEXT) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, true); h.t = rayQueryGetIntersectionTEXT(q, true); h.uv = rayQueryGetIntersectionBarycentricsEXT(q, true); h.inst = cu & 0x7fffff; h.mv = (cu & 0x800000) != 0; h.tri = trib(h.inst, h.mv, rayQueryGetIntersectionGeometryIndexEXT(q, true), rayQueryGetIntersectionPrimitiveIndexEXT(q, true)); } }
bool blocked(vec3 o, vec3 d, float tm){ if (tm <= 1e-4) return false; rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsCullNoOpaqueEXT, 4u, o, 1e-5, d, tm); while (rayQueryProceedEXT(q)) {} return rayQueryGetIntersectionTypeEXT(q, true) != gl_RayQueryCommittedIntersectionNoneEXT; }
vec3 oct(uint e){ vec2 f = unpackSnorm2x16(e); vec3 n = vec3(f, 1. - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.); n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0))); return normalize(n); }
vec3 un9(uint c){ return vec3(c & 511u, (c >> 9) & 511u, (c >> 18) & 511u)*exp2(float(c >> 27) - 24.); }
uint pk9(vec3 c){ c = clamp(c, vec3(0), vec3(6.5e4)); float m = max(max(c.x, c.y), max(c.z, 1e-6)); float e = clamp(ceil(log2(m)), -15., 16.); float s = exp2(9. - e); if (floor(m*s + .5) > 511.) { e += 1.; s *= .5; } uvec3 q = uvec3(floor(c*s + .5)); return q.x | (q.y << 9) | (q.z << 18) | (uint(e + 15.) << 27); }
vec3 vcol(uint c){ return vec3(c & 1023u, (c >> 10) & 1023u, (c >> 20) & 1023u)/1023.*4.; }
mat3 basis(vec3 n){ float s = n.z >= 0. ? 1. : -1., a = -1./(s + n.z), b = n.x*n.y*a; return mat3(vec3(1. + s*n.x*n.x*a, s*b, -s*n.x), vec3(b, s + n.y*n.y*a, -n.y), n); }
vec3 cosw(vec3 n, vec2 r){ float p = 6.2831853*r.x, s = sqrt(r.y); return normalize(basis(n)*vec3(s*cos(p), s*sin(p), sqrt(max(0., 1. - r.y)))); }
vec3 h3(ivec3 p){ uvec3 v = uvec3(p)*1664525u + 1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; return vec3(v & 0xffffffu)/16777215.; }
float vn(vec3 p){ ivec3 i = ivec3(floor(p)); vec3 f = fract(p); f = f*f*(3. - 2.*f); float r = 0.; for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2); vec3 w = mix(1. - f, f, vec3(o)); r += h3(i + o).x*w.x*w.y*w.z; } return r; }
uniform sampler2DArray texc, texn, texa;
vec3 lin(vec3 c){ return c*(c*(c*.305306011 + .682171111) + .012522878); }
float lum(vec3 c){ return dot(c, vec3(.30, .55, .15)); }
vec3 compl_(vec3 c){ return 2.*lum(c) - c; }                                 // the colour across the wheel, as bright as before
struct Surf { vec3 p, n, ng, alb, emi; vec2 uv; float rough, f0, refl, metal, kind; int mat, gr, room; vec3 ei, ed, tu, tv; bool baked, back; float em; };
const float TEXN = 2048.;
Surf surf(Hit h, vec3 ro, vec3 rd, float lw){
  Surf s; s.p = ro + rd*h.t; Inst I; if (h.mv) I = mi[h.inst]; else I = si[h.inst]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv.x, h.uv.y); uvec4 q = ix[h.tri]; Vert a = vt[q.x], b = vt[q.y], c = vt[q.z]; vec3 e1 = tr[h.tri].e1.xyz, e2 = tr[h.tri].e2.xyz; s.kind = tr[h.tri].v0.w; s.room = I.k.w;
  mat3 Mt = mat3(I.r0.xyz, I.r1.xyz, I.r2.xyz), Mi = inverse(transpose(Mt));                                                  // Mt: normals local -> world, Mi: directions local -> world
  vec3 n = oct(a.n)*bc.x + oct(b.n)*bc.y + oct(c.n)*bc.z, g = cross(e1, e2); vec2 u0 = vec2(a.u, a.v), d1 = vec2(b.u, b.v) - u0, d2 = vec2(c.u, c.v) - u0; float de = d1.x*d2.y - d1.y*d2.x, ar = length(g); vec3 tu = abs(de) > 1e-14 ? (e1*d2.y - e2*d1.y)/de : e1, tv = abs(de) > 1e-14 ? (e2*d1.x - e1*d2.x)/de : e2; float isc = length(I.r0.xyz); tu = Mi*tu; tv = Mi*tv; s.tu = tu; s.tv = tv;
  s.n = normalize(Mt*n); s.ng = normalize(Mt*g); if (dot(s.ng, s.n) < 0.) s.ng = -s.ng; s.back = false; if (dot(s.ng, rd) > 0.) { s.ng = -s.ng; s.n = -s.n; s.back = true; } if (dot(s.n, rd) > 0.) s.n = normalize(s.n - rd*dot(s.n, rd)*1.02);
  s.uv = u0*bc.x + vec2(b.u, b.v)*bc.y + vec2(c.u, c.v)*bc.z; s.mat = int(q.w & 0xffffu); Mat m = mats[s.mat]; vec3 col = clamp(vcol(a.c)*bc.x + vcol(b.c)*bc.y + vcol(c.c)*bc.z, 0., 4.); s.gr = int(m.b.w + .5); s.em = I.t.x;
  s.alb = m.c.rgb*col*I.t.yzw; s.rough = m.a.w; s.f0 = m.b.x; s.refl = m.b.y; s.metal = m.b.z; s.emi = m.d.rgb*m.d.w; vec2 uv = m.a.z > 0. ? s.uv/m.a.z : s.uv; float dens = m.a.z > 0. ? 1./m.a.z : sqrt(abs(de)/max(ar, 1e-12)); float fw = lw*isc/max(.12, sqrt(abs(dot(s.ng, rd)))); float lod = log2(max(fw*dens*TEXN, 1e-3)); vec3 bump = vec3(0, 0, 1);
  if (s.gr == 4) { vec2 g_ = s.uv/.9, i_ = floor(g_), f_ = (g_ - i_)*.9; bool blk = mod(i_.x + i_.y, 2.) > .5; vec3 r_ = h3(ivec3(i_, 7)); vec2 e_ = min(f_, .9 - f_); float ed = min(e_.x, e_.y), w_ = max(fw, .0008); uv = (r_.x < .5 ? f_ : f_.yx)/m.a.z + r_.yz*7.; s.alb *= blk ? vec3(.052, .054, .062) : vec3(1.); float gr_ = 1. - smoothstep(.0016 - w_, .0016 + w_, ed); s.alb = mix(s.alb, vec3(.10, .085, .07), gr_); float bv = (1. - smoothstep(.002, .0075 + w_, ed))*clamp(.006/w_, 0., 1.); vec2 di = e_.x < e_.y ? vec2(f_.x < .45 ? -1. : 1., 0.) : vec2(0., f_.y < .45 ? -1. : 1.); bump.xy = di*bv*.5 + (h3(ivec3(i_, 3)).xy - .5)*.0045; s.rough = mix(s.rough, .8, gr_) ; }
  if (s.gr == 3) { vec4 t = textureLod(texa, vec3(s.uv, m.c.w), max(lod, 0.)); s.alb = mix(s.alb*lin(t.rgb), vec3(.95, .62, .22)*.85, t.a*.92); if (t.a > .5) s.rough = .34; }
  else if (m.c.w >= 0.) { vec3 t = lin(textureLod(texa, vec3(s.uv, m.c.w), max(lod, 0.)).rgb); s.alb *= t; if (s.gr == 2) s.emi *= t*2.; }
  else if (m.a.x >= 0.) { vec4 t = textureLod(texc, vec3(uv, m.a.x), lod); t.rgb = lin(t.rgb); s.alb *= t.rgb; if (dot(m.d.rgb, vec3(1)) > 0.) s.emi *= t.rgb*2.*col*I.t.yzw; }
  else if (dot(s.emi, vec3(1)) > 0.) { s.emi *= col*I.t.yzw; s.alb = vec3(.25); }
  if (m.a.y >= 0. && lod < 6.) { vec3 k = textureLod(texn, vec3(uv, m.a.y), lod).xyz*2. - 1.; bump.xy += k.xy; bump.z = max(k.z, .2); }
  if (dot(bump.xy, bump.xy) > 0.) { vec3 T = normalize(tu - s.n*dot(s.n, tu)), B = normalize(tv - s.n*dot(s.n, tv)); vec3 w = normalize(T*bump.x + B*bump.y + s.n*bump.z); if (dot(w, rd) < 0.) s.n = w; }
  s.baked = I.k.z >= 0; s.ei = s.ed = vec3(0); if (s.baked) { uvec3 w = uvec3(ivec3(q.xyz) + I.k.z)*2u; s.ei = un9(lit[w.x])*bc.x + un9(lit[w.y])*bc.y + un9(lit[w.z])*bc.z; s.ed = un9(lit[w.x + 1u])*bc.x + un9(lit[w.y + 1u])*bc.y + un9(lit[w.z + 1u])*bc.z; }
  return s; }
vec4 RM(int room, int k){ return F[room*8 + k]; }
vec4 PT(int p, int k){ return F[100 + p*8 + k]; }
// through mirror p: place and direction on the other side
void hop(int p, inout vec3 o, inout vec3 d){ vec4 a = PT(p, 0), b = PT(p, 1), c = PT(p, 2), q = vec4(o, 1); o = vec3(dot(a, q), dot(b, q), dot(c, q)); d = vec3(dot(a.xyz, d), dot(b.xyz, d), dot(c.xyz, d)); o += d*.0006; }
float schlick(float c, float f0){ return f0 + (1. - f0)*pow(1. - clamp(c, 0., 1.), 5.); }
// light straight from the lamps of a room (E / pi). One lamp is picked by how much it could give. Rooms behind the fourth mirror: light falls only where it cannot reach
vec3 nee(vec3 p, vec3 n, int room, vec3 r, float back, vec3 v, float rough, vec3 F0, inout vec3 spec){
  vec4 R = RM(room, 0); int a = int(R.z + .5), c = int(R.w + .5), sel = -1; float W = 0., ws = 0.; bool inv = R.y > 0.; float u = r.z;
  for (int i = 0; i < c; i++) { vec4 P = F[300 + (a + i)*4], C = F[301 + (a + i)*4]; vec3 q = P.xyz - p; float d2 = dot(q, q) + .01, nl = dot(n, q)/sqrt(d2); float s_ = C.w/sqrt(d2); float g = inv ? abs(nl) + .1*s_ : max(back > 0. ? abs(nl)*(nl > 0. ? 1. : back) : nl + (P.w > .5 ? .35 : 1.)*s_, 0.); if (g <= 0.) continue; float w = lum(C.rgb)*g*C.w*C.w/d2; if (P.w > .5) { vec3 z = normalize(cross(F[302 + (a + i)*4].xyz, F[303 + (a + i)*4].xyz)); float cl = -dot(z, q); if (cl <= 0.) continue; w *= cl/sqrt(d2) + .03; } float N = W + w, k = w/N; if (u < k) { sel = i; ws = w; u /= k; } else u = (u - k)/(1. - k); W = N; }
  if (sel < 0) return vec3(0); vec4 P = F[300 + (a + sel)*4], C = F[301 + (a + sel)*4]; vec3 q = P.xyz - p, e; float l, hf; if (P.w < .5) { l = length(q); vec3 z = q/l; float ph = 6.2831853*r.x, rr = C.w*sqrt(r.y); q += basis(z)*vec3(rr*cos(ph), rr*sin(ph), 0.); l = max(length(q), C.w*1.05); hf = C.w*C.w/(l*l); q = normalize(q); l -= C.w + .03; }
  else { vec3 U = F[302 + (a + sel)*4].xyz, V = F[303 + (a + sel)*4].xyz; q += U*(r.x*2. - 1.) + V*(r.y*2. - 1.); l = length(q); q /= l; vec3 z = cross(U, V); hf = 4.*max(-dot(z, q), 0.)/(PI*l*l + .02); l -= .012; }
  float nl = dot(n, q), g = nl; if (hf <= 0. || (!inv && nl <= 0. && back <= 0.)) return vec3(0); bool vis = !(inv && nl <= 0. && back <= 0.) && !blocked(p + n*.003*sign(nl), q, l); float k = vis ? R.x : R.y; if (nl < 0. && !inv) g = -nl*back; else g = abs(nl); if (k <= 0.) return vec3(0); e = C.rgb*hf*(W/ws)*k; 
  if (vis && nl > 0. && rough > .17) { vec3 hv = normalize(q + v); float nh = max(dot(n, hv), 0.), nv = max(dot(n, v), .02), a_ = rough*rough, dn = nh*nh*(a_*a_ - 1.) + 1.; vec3 Fr = F0 + (1. - F0)*pow(1. - max(dot(hv, v), 0.), 5.); spec += min(e*nl*Fr*(a_*a_/(dn*dn))*.5/mix(2.*nl*nv, nl + nv, a_), vec3(12.)); }
  return e*g; }
vec3 amb(int room){ return RM(room, 1).rgb; }
// what a surface shows when light is only looked at from afar: baked light
vec3 plain(Surf s){ vec3 e = s.baked ? s.ei + s.ed : amb(s.room); return min(s.alb, vec3(.92))*e*(s.metal > .5 ? .8 : 1.) + (s.gr == 1 ? vec3(0) : s.emi*s.em); }
// one look around: light that comes from other surfaces
vec3 gather(vec3 p, vec3 n, int room, vec2 r){ vec3 d = cosw(n, r), o = p + n*.003, T = vec3(1); for (int b = 0; b < 3; b++) { Hit h = nohit(300.); castr(h, o, d, 1, 2u); if (h.tri < 0) return amb(room); Surf s = surf(h, o, d, .03 + h.t*.15); if (s.kind == 9.) { if (s.back) { o = s.p + d*.0006; continue; } o = s.p; hop(int(s.em + .5), o, d); continue; } return min(plain(s), vec3(9.)); } return vec3(0); }

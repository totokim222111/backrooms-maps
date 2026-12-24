#version 430
#pragma optionNV(unroll none)
#pragma optionNV(inline none)
#define PI 3.14159265
struct Node { vec4 a, b, c, d; };
struct Tri { vec4 v0, e1, e2; };                       // v0.w kind
struct Vert { uint n, c; float u, v; };
struct Mat { vec4 a, b, c, d; };                       // tex nrm scale rough | f0 refl metal group | colour, asset | emission, level
struct Inst { vec4 r0, r1, r2; ivec4 k; vec4 t; };     // shell to local | root, flags, light offset (-1 none), kind | emission level, tint
layout(std430, binding=0) readonly buffer B0 { Node nd[]; };
layout(std430, binding=1) readonly buffer B1 { Tri tr[]; };
layout(std430, binding=2) readonly buffer B2 { uvec4 ix[]; };
layout(std430, binding=3) readonly buffer B3 { Vert vt[]; };
layout(std430, binding=4) readonly buffer B4 { Node sn[]; };              // tree of the things that stand still in their shell
layout(std430, binding=5) readonly buffer B5 { Inst si[]; };
layout(std430, binding=6) readonly buffer B6 { Node mn[]; };              // tree of the things that move
layout(std430, binding=7) readonly buffer B7 { Inst mi[]; };
layout(std430, binding=8) readonly buffer B8 { Mat mats[]; };
layout(std430, binding=9) readonly buffer B9 { uint lit[]; };             // 4 groups for each corner
uniform mat3 R[4];                                                         // shell A, B, C, globe -> master frame of the world
uniform int sroot[3], mroot[3];
const float RA_OUT = 225., RG = .25, K = 900., HA = 42., RB_OUT = 60., RB = 55., RW = 52.3, RC_OUT = 18., RC = 14.2, ZW = 16.5;
uint pcg(inout uint s){ s = s*747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s)*277803737u; return (w >> 22u) ^ w; }
uint rs; float rnd(){ return float(pcg(rs) >> 8)*5.9604645e-8; }
struct Hit { float t; vec2 uv; int tri, inst, sh; bool mv; };              // sh shell, mv moving thing
Hit nohit(float t){ return Hit(t, vec2(0), -1, -1, 0, false); }
vec3 safe(vec3 d){ return vec3(abs(d.x) < 1e-7 ? 1e-7 : d.x, abs(d.y) < 1e-7 ? 1e-7 : d.y, abs(d.z) < 1e-7 ? 1e-7 : d.z); }
void box2(in Node n, vec3 ro, vec3 ri, float tm, out float t0, out float t1){
  vec3 a = (n.a.xyz - ro)*ri, b = (n.b.xyz - ro)*ri, l = min(a, b), h = max(a, b); float x = max(max(l.x, l.y), max(l.z, 0.)), y = min(min(h.x, h.y), min(h.z, tm)); t0 = x <= y ? x : 1e30;
  a = (n.c.xyz - ro)*ri; b = (n.d.xyz - ro)*ri; l = min(a, b); h = max(a, b); x = max(max(l.x, l.y), max(l.z, 0.)); y = min(min(h.x, h.y), min(h.z, tm)); t1 = x <= y ? x : 1e30; }
bool tri1(Tri q, vec3 o, vec3 d, float tm, out float t, out vec2 uv){
  vec3 p = cross(d, q.e2.xyz); float de = dot(q.e1.xyz, p), f = 1./de; vec3 s = o - q.v0.xyz; uv.x = f*dot(s, p); vec3 r = cross(s, q.e1.xyz); uv.y = f*dot(d, r); t = f*dot(q.e2.xyz, r);
  return uv.x >= 0. && uv.y >= 0. && uv.x + uv.y <= 1. && t > 1e-5 && t < tm; }
// mode 0 picture, 1 bake, 2 shadow
bool want(float k, int mode){ return mode == 0 ? k != 5. : mode == 1 ? (k != 6. && k != 1. && k != 7.) : (k == 0. || k == 3. || k == 4.); }
#define WALK(NODES, ROOT, O, RI, TM, CAP, LEAF) { int st_[CAP]; int sp = 0, cur = ROOT; for (int g_ = 0; g_ < 1500; g_++) { Node n = NODES[cur]; float t0, t1; box2(n, O, RI, TM, t0, t1); int c0 = floatBitsToInt(n.a.w), n0 = floatBitsToInt(n.b.w), c1 = floatBitsToInt(n.c.w), n1 = floatBitsToInt(n.d.w); \
  if (t0 < 1e29 && n0 > 0) { for (int i = c0; i < c0 + n0; i++) { LEAF } t0 = 1e30; } if (t1 < 1e29 && n1 > 0) { for (int i = c1; i < c1 + n1; i++) { LEAF } t1 = 1e30; } \
  if (t0 < 1e29 && t1 < 1e29) { bool f_ = t1 < t0; cur = f_ ? c1 : c0; if (sp < CAP) st_[sp++] = f_ ? c0 : c1; } else if (t0 < 1e29) cur = c0; else if (t1 < 1e29) cur = c1; else { if (sp == 0) break; cur = st_[--sp]; } } }
void near_blas(inout Hit h, Inst I, int id, int sh, bool mv, vec3 ro, vec3 rd, int mode){ vec4 p = vec4(ro, 1); vec3 o = vec3(dot(I.r0, p), dot(I.r1, p), dot(I.r2, p)), d = safe(vec3(dot(I.r0.xyz, rd), dot(I.r1.xyz, rd), dot(I.r2.xyz, rd))), ri = 1./d; float t; vec2 uv; WALK(nd, I.k.x, o, ri, h.t, 32, Tri q = tr[i]; if (tri1(q, o, d, h.t, t, uv) && want(q.v0.w, mode)) { h.t = t; h.uv = uv; h.tri = i; h.inst = id; h.sh = sh; h.mv = mv; }) }
bool any_blas(Inst I, vec3 ro, vec3 rd, float tm){ vec4 p = vec4(ro, 1); vec3 o = vec3(dot(I.r0, p), dot(I.r1, p), dot(I.r2, p)), d = safe(vec3(dot(I.r0.xyz, rd), dot(I.r1.xyz, rd), dot(I.r2.xyz, rd))), ri = 1./d; float t; vec2 uv; WALK(nd, I.k.x, o, ri, tm, 32, Tri q = tr[i]; if (tri1(q, o, d, tm, t, uv) && want(q.v0.w, 2)) return true;) return false; }
// flags: 2 casts no shadow, 4 not seen by the camera itself
void near_tl(inout Hit h, int s, vec3 o, vec3 d, int mode, int skip){ d = safe(d); vec3 ri = 1./d; if (sroot[s] >= 0) WALK(sn, sroot[s], o, ri, h.t, 24, Inst q_ = si[i]; if ((q_.k.y & skip) == 0) near_blas(h, q_, i, s, false, o, d, mode);) if (mode != 1 && mroot[s] >= 0) WALK(mn, mroot[s], o, ri, h.t, 20, Inst q_ = mi[i]; if ((q_.k.y & skip) == 0) near_blas(h, q_, i, s, true, o, d, mode);) }
bool any_tl(int s, vec3 o, vec3 d, float tm, bool stat, bool move){ d = safe(d); vec3 ri = 1./d; if (stat && sroot[s] >= 0) WALK(sn, sroot[s], o, ri, tm, 24, Inst q_ = si[i]; if ((q_.k.y & 2) == 0 && any_blas(q_, o, d, tm)) return true;) if (move && mroot[s] >= 0) WALK(mn, mroot[s], o, ri, tm, 20, Inst q_ = mi[i]; if ((q_.k.y & 2) == 0 && any_blas(q_, o, d, tm)) return true;) return false; }
vec2 ball(vec3 o, vec3 d, float r){ float b = dot(o, d), c = dot(o, o) - r*r, q = b*b - c; if (q < 0.) return vec2(1e30, -1e30); q = sqrt(q); return vec2(-b - q, -b + q); }
// everything of one world, ray in its master frame
void near_all(inout Hit h, vec3 o, vec3 d, int mode, int skip){ vec2 c = ball(o, d, RC_OUT + .4); if (c.y > 0. && c.x < h.t) near_tl(h, 2, o*R[2], d*R[2], mode, skip); vec2 b = ball(o, d, RB_OUT + .6); if (b.y > 0. && b.x < h.t) near_tl(h, 1, o*R[1], d*R[1], mode, skip); if (max(b.y, 0.) < h.t || dot(o, o) > 55.*55.) near_tl(h, 0, o, d, mode, skip); }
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
struct Surf { vec3 p, n, ng, alb, emi; vec2 uv; float rough, f0, refl, metal, kind; int mat, gr; vec3 ea, eb, ec, ed; bool baked; float em; };
// ray and result in the master frame. lw: width of a pixel at the hit, in metres
Surf surf(Hit h, vec3 ro, vec3 rd, float lw){
  Surf s; s.p = ro + rd*h.t; Inst I; if (h.mv) I = mi[h.inst]; else I = si[h.inst]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv.x, h.uv.y); uvec4 q = ix[h.tri]; Vert a = vt[q.x], b = vt[q.y], c = vt[q.z]; vec3 e1 = tr[h.tri].e1.xyz, e2 = tr[h.tri].e2.xyz; s.kind = tr[h.tri].v0.w;
  mat3 M = transpose(mat3(I.r0.xyz, I.r1.xyz, I.r2.xyz)), Mi = R[h.sh]*inverse(M), Mn = R[h.sh]*transpose(M);                     // local -> master
  vec3 n = oct(a.n)*bc.x + oct(b.n)*bc.y + oct(c.n)*bc.z, g = cross(e1, e2); vec2 u0 = vec2(a.u, a.v), d1 = vec2(b.u, b.v) - u0, d2 = vec2(c.u, c.v) - u0; float de = d1.x*d2.y - d1.y*d2.x, ar = length(g); vec3 tu = abs(de) > 1e-14 ? (e1*d2.y - e2*d1.y)/de : e1, tv = abs(de) > 1e-14 ? (e2*d1.x - e1*d2.x)/de : e2; float isc = length(I.r0.xyz); tu = Mi*tu; tv = Mi*tv;
  s.n = normalize(Mn*n); s.ng = normalize(Mn*g); if (dot(s.ng, s.n) < 0.) s.ng = -s.ng; if (dot(s.ng, rd) > 0.) { s.ng = -s.ng; s.n = -s.n; } if (dot(s.n, rd) > 0.) s.n = normalize(s.n - rd*dot(s.n, rd)*1.02);
  s.uv = u0*bc.x + vec2(b.u, b.v)*bc.y + vec2(c.u, c.v)*bc.z; s.mat = int(q.w & 0xffffu); Mat m = mats[s.mat]; vec3 col = clamp(vcol(a.c)*bc.x + vcol(b.c)*bc.y + vcol(c.c)*bc.z, 0., 4.); s.gr = int(m.b.w + .5); s.em = I.t.x;
  s.alb = m.c.rgb*col*I.t.yzw; s.rough = m.a.w; s.f0 = m.b.x; s.refl = m.b.y; s.metal = m.b.z; s.emi = m.d.rgb*m.d.w; vec2 uv = m.a.z > 0. ? s.uv/m.a.z : s.uv; float dens = m.a.z > 0. ? 1./m.a.z : sqrt(abs(de)/max(ar, 1e-12)); float fw = lw*isc/max(.12, sqrt(abs(dot(s.ng, rd)))); float lod = log2(max(fw*dens*1024., 1e-3));
  if (s.kind == 3.) { float w = length(tu), hh = length(tv), dz = max(-dot(rd, s.ng), .08); vec2 q_ = s.uv*vec2(w, hh) + vec2(dot(rd, tu)/w, dot(rd, tv)/hh)/dz*2.4 - .5*vec2(w, hh); int rm = int(vcol(a.c).x*8.); float L = vcol(a.c).y; vec2 U = clamp(.5 + q_/vec2(4.6, 3.2), .01, .99); vec3 pic = lin(textureLod(texa, vec3((vec2(float(rm % 3), float(1 - rm/3)) + U)/vec2(3., 2.), 0.), clamp(log2(lw*230.), 0., 6.)).rgb);
    float x = min(s.uv.x, 1. - s.uv.x)*w, cw = min(.30, w*.24)*(1. + .10*sin(s.uv.y*9. + float(h.inst))); float f = .55 + .45*sin(s.uv.x*w*46. + 1.7*sin(s.uv.x*w*13.)); vec3 cu = vec3(1., .82, .60)*.16*(.45 + .55*f); s.emi = mix(pic, cu, smoothstep(cw, cw - .012, x))*m.d.w*L; s.alb = vec3(.02); }
  else if (m.c.w >= 0.) { s.alb *= lin(textureLod(texa, vec3(s.uv, m.c.w), max(lod, 0.)).rgb); }
  else if (m.a.x >= 0.) { vec4 t = textureLod(texc, vec3(uv, m.a.x), lod); t.rgb = lin(t.rgb); s.alb *= t.rgb; if (dot(m.d.rgb, vec3(1)) > 0.) s.emi *= t.rgb*2.; }
  else if (dot(s.emi, vec3(1)) > 0.) { s.emi *= col; s.alb = vec3(.25); }
  if (s.gr == 5) { float c = abs(dot(s.ng, rd)); if (h.sh == 1) s.emi *= mix(.38, 1.10, pow(c, .75)); else { vec3 q = R[2]*s.p*0. + s.p*R[2]; s.emi *= mix(.42, 1.12, c)*mix(.62, 1.22, vn(q*.21 + 3.))*mix(vec3(1), vec3(1.10, .84, .52), smoothstep(.48, 1.0, vn(q*.27 + 11.))); } }
  if (m.a.y >= 0. && lod < 5.) { vec3 k = textureLod(texn, vec3(uv, m.a.y), lod).xyz*2. - 1.; vec3 T = normalize(tu - s.n*dot(s.n, tu)), B = normalize(tv - s.n*dot(s.n, tv)); vec3 w = normalize(T*k.x + B*k.y + s.n*k.z); if (dot(w, rd) < 0.) s.n = w; }
  s.baked = I.k.z != 2147483647; s.ea = s.eb = s.ec = s.ed = vec3(0); if (s.baked) { uvec3 w = uvec3(ivec3(q.xyz) + I.k.z)*4u; s.ea = un9(lit[w.x])*bc.x + un9(lit[w.y])*bc.y + un9(lit[w.z])*bc.z; s.eb = un9(lit[w.x + 1u])*bc.x + un9(lit[w.y + 1u])*bc.y + un9(lit[w.z + 1u])*bc.z; s.ec = un9(lit[w.x + 2u])*bc.x + un9(lit[w.y + 2u])*bc.y + un9(lit[w.z + 2u])*bc.z; s.ed = un9(lit[w.x + 3u])*bc.x + un9(lit[w.y + 3u])*bc.y + un9(lit[w.z + 3u])*bc.z; }
  else if (I.k.w > 0) { uint w = uint(I.k.w - 1)*4u; float f = .5 + .5*dot(s.n, R[h.sh]*normalize(I.r2.xyz)); s.ea = mix(un9(lit[w + 4u]), un9(lit[w]), f); s.eb = mix(un9(lit[w + 5u]), un9(lit[w + 1u]), f); s.ec = mix(un9(lit[w + 6u]), un9(lit[w + 2u]), f); s.ed = mix(un9(lit[w + 7u]), un9(lit[w + 3u]), f); s.baked = true; } return s; }

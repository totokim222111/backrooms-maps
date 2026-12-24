#version 430
#pragma optionNV(unroll none)
#pragma optionNV(inline none)
#define PI 3.14159265
struct Node { vec4 a, b, c, d; };
struct Tri { vec4 v0, e1, e2; };                       // v0.w kind (0 solid, 5 only for the bake, 6 not in the bake)
struct Vert { uint n, c; float u, v; };
struct Mat { vec4 a, b, c, d; };                       // tex nrm scale rough | f0 refl metal group | colour, asset | emission rgb, level
struct Inst { vec4 r0, r1, r2; ivec4 k; vec4 t; };     // world to local | root, flags, special, - | emission level, tint rgb
layout(std430, binding=0) readonly buffer B0 { Node sn[]; };
layout(std430, binding=1) readonly buffer B1 { Tri st[]; };
layout(std430, binding=2) readonly buffer B2 { uvec4 si[]; };
layout(std430, binding=3) readonly buffer B3 { Vert sv[]; };
layout(std430, binding=4) readonly buffer B4 { Node tn[]; };
layout(std430, binding=5) readonly buffer B5 { Inst inst[]; };
layout(std430, binding=6) readonly buffer B6 { Node dn[]; };
layout(std430, binding=7) readonly buffer B7 { Tri dt[]; };
layout(std430, binding=8) readonly buffer B8 { uvec4 di[]; };
layout(std430, binding=9) readonly buffer B9 { Vert dv[]; };
layout(std430, binding=10) readonly buffer B10 { Mat mats[]; };
const float CELL = 24., RS = 3., ZT = 4.8, KS = 1./300., RH = .01; const vec3 HO = vec3(0., -2.6, .52); const vec2 WC = vec2(0., -4.2);
uniform int roots[2]; uniform int troot[6];                               // trees of the moving things of level -2..3, -1 none
uint pcg(inout uint s){ s = s*747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s)*277803737u; return (w >> 22u) ^ w; }
uint rs; float rnd(){ return float(pcg(rs) >> 8)*5.9604645e-8; }
struct Hit { float t; vec2 uv; int tri, inst; ivec2 cell; };
Hit nohit(float t){ return Hit(t, vec2(0), -1, -1, ivec2(0)); }
void box2(in Node n, vec3 ro, vec3 ri, float tm, out float t0, out float t1){
  vec3 a = (n.a.xyz - ro)*ri, b = (n.b.xyz - ro)*ri, l = min(a, b), h = max(a, b); float x = max(max(l.x, l.y), max(l.z, 0.)), y = min(min(h.x, h.y), min(h.z, tm)); t0 = x <= y ? x : 1e30;
  a = (n.c.xyz - ro)*ri; b = (n.d.xyz - ro)*ri; l = min(a, b); h = max(a, b); x = max(max(l.x, l.y), max(l.z, 0.)); y = min(min(h.x, h.y), min(h.z, tm)); t1 = x <= y ? x : 1e30; }
bool tri1(Tri q, vec3 o, vec3 d, float tm, out float t, out vec2 uv){
  vec3 p = cross(d, q.e2.xyz); float de = dot(q.e1.xyz, p), f = 1./de; vec3 s = o - q.v0.xyz; uv.x = f*dot(s, p); vec3 r = cross(s, q.e1.xyz); uv.y = f*dot(d, r); t = f*dot(q.e2.xyz, r);
  return uv.x >= 0. && uv.y >= 0. && uv.x + uv.y <= 1. && t > 1e-6 && t < tm; }
#define TRAV(NODES, TRIS, ROOT, O, D, RI, ONHIT) { int st_[40]; int sp = 0, cur = ROOT; for (int g = 0; g < 2048; g++) { Node n = NODES[cur]; float t0, t1; box2(n, O, RI, h.t, t0, t1); \
  int c0 = floatBitsToInt(n.a.w), n0 = floatBitsToInt(n.b.w), c1 = floatBitsToInt(n.c.w), n1 = floatBitsToInt(n.d.w); \
  if (t0 < 1e29 && n0 > 0) { for (int i = c0; i < c0 + n0; i++) { Tri q = TRIS[i]; float t; vec2 uv; if (tri1(q, O, D, h.t, t, uv)) { ONHIT } } t0 = 1e30; } \
  if (t1 < 1e29 && n1 > 0) { for (int i = c1; i < c1 + n1; i++) { Tri q = TRIS[i]; float t; vec2 uv; if (tri1(q, O, D, h.t, t, uv)) { ONHIT } } t1 = 1e30; } \
  if (t0 < 1e29 && t1 < 1e29) { if (t1 < t0) { cur = c1; st_[sp++] = c0; } else { cur = c0; st_[sp++] = c1; } } else if (t0 < 1e29) cur = c0; else if (t1 < 1e29) cur = c1; else { if (sp == 0) break; cur = st_[--sp]; } } }
bool want(float k, int mode){ return mode == 0 ? k != 5. : mode == 1 ? k != 6. : k == 0.; }     // 0 picture, 1 bake, 2 shadow
vec3 safe(vec3 d){ return vec3(abs(d.x) < 1e-7 ? 1e-7 : d.x, abs(d.y) < 1e-7 ? 1e-7 : d.y, abs(d.z) < 1e-7 ? 1e-7 : d.z); }
// the store repeats every 24 m, only cell 0,0 is different
void near_static(inout Hit h, vec3 o, vec3 d, int mode){ d = safe(d); vec3 ri = 1./d; ivec2 c = ivec2(floor((o.xy + 12.)/CELL)); 
  for (int k = 0; k < 18; k++) { vec2 lo = vec2(c)*CELL - 12., e = vec2(d.x > 0. ? lo.x + CELL : lo.x, d.y > 0. ? lo.y + CELL : lo.y), te = (e - o.xy)*ri.xy; float tx = min(te.x, te.y); vec3 oc = o - vec3(vec2(c)*CELL, 0.); int root = (c.x == 0 && c.y == 0) ? roots[1] : roots[0];
    TRAV(sn, st, root, oc, d, ri, if (want(q.v0.w, mode)) { h.t = t; h.uv = uv; h.tri = i; h.inst = -1; h.cell = c; } )
    if (h.t <= tx) return; if (te.x < te.y) c.x += d.x > 0. ? 1 : -1; else c.y += d.y > 0. ? 1 : -1; } }
bool any_static(vec3 o, vec3 d, float tm){ d = safe(d); Hit h = nohit(tm); vec3 ri = 1./d; ivec2 c = ivec2(floor((o.xy + 12.)/CELL)); for (int k = 0; k < 6; k++) { vec2 lo = vec2(c)*CELL - 12., e = vec2(d.x > 0. ? lo.x + CELL : lo.x, d.y > 0. ? lo.y + CELL : lo.y), te = (e - o.xy)*ri.xy; float tx = min(te.x, te.y); vec3 oc = o - vec3(vec2(c)*CELL, 0.); int root = (c.x == 0 && c.y == 0) ? roots[1] : roots[0];
    TRAV(sn, st, root, oc, d, ri, if (q.v0.w == 0.) return true; )
    if (tm <= tx) return false; if (te.x < te.y) c.x += d.x > 0. ? 1 : -1; else c.y += d.y > 0. ? 1 : -1; } return false; }
void near_blas(inout Hit h, int k, vec3 ro, vec3 rd){ Inst q_ = inst[k]; vec4 p = vec4(ro, 1); vec3 o = vec3(dot(q_.r0, p), dot(q_.r1, p), dot(q_.r2, p)), d = safe(vec3(dot(q_.r0.xyz, rd), dot(q_.r1.xyz, rd), dot(q_.r2.xyz, rd))); vec3 ri = 1./d; TRAV(dn, dt, q_.k.x, o, d, ri, if (q.v0.w != 5.) { h.t = t; h.uv = uv; h.tri = i; h.inst = k; } ) }
bool any_blas(int k, vec3 ro, vec3 rd, float tm){ Inst q_ = inst[k]; vec4 p = vec4(ro, 1); vec3 o = vec3(dot(q_.r0, p), dot(q_.r1, p), dot(q_.r2, p)), d = safe(vec3(dot(q_.r0.xyz, rd), dot(q_.r1.xyz, rd), dot(q_.r2.xyz, rd))); Hit h = nohit(tm); vec3 ri = 1./d; TRAV(dn, dt, q_.k.x, o, d, ri, if (q.v0.w == 0.) return true; ) return false; }
// flags: 2 casts no shadow, 4 seen only in mirrors, 8 not seen in mirrors
void near_dyn(inout Hit h, vec3 o, vec3 d, int root, int skip){ if (root < 0) return; d = safe(d); vec3 ri = 1./d; int s[24]; int sp = 0, cur = root; for (int g = 0; g < 1024; g++) { Node n = tn[cur]; float t0, t1; box2(n, o, ri, h.t, t0, t1); int c0 = floatBitsToInt(n.a.w), n0 = floatBitsToInt(n.b.w), c1 = floatBitsToInt(n.c.w), n1 = floatBitsToInt(n.d.w);
  if (t0 < 1e29 && n0 > 0) { if ((inst[c0].k.y & skip) == 0) near_blas(h, c0, o, d); t0 = 1e30; } if (t1 < 1e29 && n1 > 0) { if ((inst[c1].k.y & skip) == 0) near_blas(h, c1, o, d); t1 = 1e30; }
  if (t0 < 1e29 && t1 < 1e29) { if (t1 < t0) { cur = c1; s[sp++] = c0; } else { cur = c0; s[sp++] = c1; } } else if (t0 < 1e29) cur = c0; else if (t1 < 1e29) cur = c1; else { if (sp == 0) break; cur = s[--sp]; } } }
bool any_dyn(vec3 o, vec3 d, float tm, int root, int skip){ if (root < 0) return false; d = safe(d); vec3 ri = 1./d; int s[24]; int sp = 0, cur = root; for (int g = 0; g < 1024; g++) { Node n = tn[cur]; float t0, t1; box2(n, o, ri, tm, t0, t1); int c0 = floatBitsToInt(n.a.w), n0 = floatBitsToInt(n.b.w), c1 = floatBitsToInt(n.c.w), n1 = floatBitsToInt(n.d.w);
  if (t0 < 1e29 && n0 > 0) { if ((inst[c0].k.y & skip) == 0 && any_blas(c0, o, d, tm)) return true; t0 = 1e30; } if (t1 < 1e29 && n1 > 0) { if ((inst[c1].k.y & skip) == 0 && any_blas(c1, o, d, tm)) return true; t1 = 1e30; }
  if (t0 < 1e29 && t1 < 1e29) { cur = c0; s[sp++] = c1; } else if (t0 < 1e29) cur = c0; else if (t1 < 1e29) cur = c1; else { if (sp == 0) break; cur = s[--sp]; } } return false; }
vec3 oct(uint e){ vec2 f = unpackSnorm2x16(e); vec3 n = vec3(f, 1. - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.); n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0))); return normalize(n); }
vec3 un9(uint c){ return vec3(c & 511u, (c >> 9) & 511u, (c >> 18) & 511u)*exp2(float(c >> 27) - 24.); }
uint pk9(vec3 c){ c = clamp(c, vec3(0), vec3(6.5e4)); float m = max(max(c.x, c.y), max(c.z, 1e-6)); float e = clamp(ceil(log2(m)), -15., 16.); float s = exp2(9. - e); if (floor(m*s + .5) > 511.) { e += 1.; s *= .5; } uvec3 q = uvec3(floor(c*s + .5)); return q.x | (q.y << 9) | (q.z << 18) | (uint(e + 15.) << 27); }
vec3 vcol(uint c){ return vec3(c & 1023u, (c >> 10) & 1023u, (c >> 20) & 1023u)/1023.*4.; }
mat3 basis(vec3 n){ float s = n.z >= 0. ? 1. : -1., a = -1./(s + n.z), b = n.x*n.y*a; return mat3(vec3(1. + s*n.x*n.x*a, s*b, -s*n.x), vec3(b, s + n.y*n.y*a, -n.y), n); }
vec3 cosw(vec3 n, vec2 r){ float p = 6.2831853*r.x, s = sqrt(r.y); return normalize(basis(n)*vec3(s*cos(p), s*sin(p), sqrt(max(0., 1. - r.y)))); }
vec3 h3(ivec3 p){ uvec3 v = uvec3(p)*1664525u + 1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; return vec3(v & 0xffffffu)/16777215.; }
float vn(vec3 p){ ivec3 i = ivec3(floor(p)); vec3 f = fract(p); f = f*f*(3. - 2.*f); float r = 0.; for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2); vec3 w = mix(1. - f, f, vec3(o)); r += h3(i + o).x*w.x*w.y*w.z; } return r; }
uniform sampler2DArray texc, texn, texa, texm;
vec3 lin(vec3 c){ return c*(c*(c*.305306011 + .682171111) + .012522878); }
struct Surf { vec3 p, n, ng, alb, emi; vec2 uv; float rough, f0, refl, metal, kind; int mat, tri, inst; vec3 b; int gr; float em; vec3 tu, tv; ivec2 cell; int sp; };
// lw: width of a pixel at the hit, in metres of this level
Surf surf(Hit h, vec3 ro, vec3 rd, float lw){
  Surf s; s.p = ro + rd*h.t; s.tri = h.tri; s.inst = h.inst; s.cell = h.cell; s.sp = 0; s.b = vec3(1. - h.uv.x - h.uv.y, h.uv.x, h.uv.y); uvec4 q; Vert a, b, c; vec3 e1, e2; s.em = 1.; vec3 tint = vec3(1);
  if (h.inst < 0) { q = si[h.tri]; a = sv[q.x]; b = sv[q.y]; c = sv[q.z]; e1 = st[h.tri].e1.xyz; e2 = st[h.tri].e2.xyz; } else { q = di[h.tri]; a = dv[q.x]; b = dv[q.y]; c = dv[q.z]; e1 = dt[h.tri].e1.xyz; e2 = dt[h.tri].e2.xyz; }
  vec3 n = oct(a.n)*s.b.x + oct(b.n)*s.b.y + oct(c.n)*s.b.z, g = cross(e1, e2); vec2 u0 = vec2(a.u, a.v), d1 = vec2(b.u, b.v) - u0, d2 = vec2(c.u, c.v) - u0; float de = d1.x*d2.y - d1.y*d2.x; float ar = length(g); s.tu = abs(de) > 1e-14 ? (e1*d2.y - e2*d1.y)/de : e1; s.tv = abs(de) > 1e-14 ? (e2*d1.x - e1*d2.x)/de : e2; float isc = 1.;
  if (h.inst >= 0) { Inst I = inst[h.inst]; mat3 M = transpose(mat3(I.r0.xyz, I.r1.xyz, I.r2.xyz)); n = transpose(M)*n; g = transpose(M)*g; s.em = I.t.x; tint = I.t.yzw; s.sp = I.k.z; mat3 iv = inverse(M); s.tu = iv*s.tu; s.tv = iv*s.tv; isc = length(I.r0.xyz); }
  s.n = normalize(n); s.ng = normalize(g); if (dot(s.ng, s.n) < 0.) s.ng = -s.ng; if (dot(s.ng, rd) > 0.) { s.ng = -s.ng; s.n = -s.n; } 
  s.uv = u0*s.b.x + vec2(b.u, b.v)*s.b.y + vec2(c.u, c.v)*s.b.z; s.mat = int(q.w & 0xffffu); Mat m = mats[s.mat]; vec3 col = vcol(a.c)*s.b.x + vcol(b.c)*s.b.y + vcol(c.c)*s.b.z; s.gr = int(m.b.w + .5);
  s.alb = m.c.rgb*col*tint; s.rough = m.a.w; s.f0 = m.b.x; s.refl = m.b.y; s.metal = m.b.z; s.emi = m.d.rgb*m.d.w; vec2 uv = m.a.z > 0. ? s.uv/m.a.z : s.uv; float dens = m.a.z > 0. ? 1./m.a.z : sqrt(abs(de)/max(ar, 1e-12)); float fw = lw*isc/max(.12, sqrt(abs(dot(s.ng, rd)))); float lod = log2(max(fw*dens*1024., 1e-3));
  if (m.c.w >= 0.) { s.alb *= lin(textureLod(texa, vec3(s.uv, m.c.w), min(lod + 1., 4.)).rgb); if (s.rough > .8) s.rough = .9; }
  else if (m.a.x >= 0.) { vec4 t = textureLod(texc, vec3(uv, m.a.x), m.a.z > 0. ? lod : min(lod, 4.)); t.rgb = lin(t.rgb); s.alb *= t.rgb; if (dot(m.d.rgb, vec3(1)) > 0.) s.emi *= t.rgb; }
  else if (dot(s.emi, vec3(1)) > 0.) { s.emi *= col; s.alb = vec3(.25); }
  if (m.a.y >= 0. && lod < 5.) { vec3 k = textureLod(texn, vec3(uv, m.a.y), lod).xyz*2. - 1.; vec3 T = normalize(s.tu - s.n*dot(s.n, s.tu)), B = normalize(s.tv - s.n*dot(s.n, s.tv)); vec3 w = normalize(T*k.x + B*k.y + s.n*k.z); if (dot(w, rd) < 0.) s.n = w; }
  return s; }

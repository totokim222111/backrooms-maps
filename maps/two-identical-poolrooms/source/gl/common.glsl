#version 430
#define PI 3.14159265
#define NR 25
struct Tri { vec4 v0, e1, e2; };                       // v0.w kind
struct Vert { uint n, c; float u, v; };
struct Mat { vec4 a, b, c, d; };                       // tex nrm scale rough | f0 refl metal group | colour, asset | emission, level
struct Inst { vec4 r0, r1, r2; ivec4 k; vec4 t; };     // world to local | first triangle, solid ones, light offset (none: 2147483647), - | emission level, tint
struct Lamp { vec4 c, u, v, L; };                      // middle, half sides, light; faces cross(u, v)
layout(std430, binding=1) readonly buffer B1 { Tri tr[]; };
layout(std430, binding=2) readonly buffer B2 { uvec4 ix[]; };
layout(std430, binding=3) readonly buffer B3 { Vert vt[]; };
layout(std430, binding=5) readonly buffer B5 { Inst si[]; };
layout(std430, binding=6) readonly buffer B6 { Lamp la[]; };
layout(std430, binding=7) readonly buffer B7 { Inst mi[]; };
layout(std430, binding=8) readonly buffer B8 { Mat mats[]; };
layout(std430, binding=9) readonly buffer B9 { uint lit[]; };              // 4 groups for each corner: bounced light of the own lamps, light of other rooms, straight light of the own lamps, -
uniform vec4 og[NR];                                                      // where the frame of a cell stands
uniform vec4 rw[NR];                                                       // level in small rooms outside, unrest, light level, caustics
uniform vec4 wp[NR];                                                       // plane of the water: up, distance
uniform vec4 fg[NR];                                                       // air: colour, density
uniform vec4 dl[NR];                                                       // light through the outer door, clock
uniform ivec4 lr[NL];                                                      // lamps: first, how many
uniform vec4 pA[NP], pB[NP], pC[NP], pD[NP], pE[NP], pF[NP];                       // sheets to other places: three rows, way of the outside and its repeat, start and end of the way in this picture, cell behind, colours
uniform float time;
uniform vec4 bl[28];                                                      // floating water: middle in the frame of its room, radius; 14 for each of the twins
uniform vec4 hv;                                                          // star: height above it, pull on light
uniform vec4 bm;                                                          // bent light: start height, bend, strength, radius at the start
uint pcg(inout uint s){ s = s*747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s)*277803737u; return (w >> 22u) ^ w; }
uint rs; float rnd(){ return float(pcg(rs) >> 8)*5.9604645e-8; }
struct Hit { float t; vec2 uv; int tri, inst, sh; bool mv; };              // sh room, mv moving thing
Hit nohit(float t){ return Hit(t, vec2(0), -1, -1, 0, false); }
// mode 0 picture
vec3 oct(uint e){ vec2 f = unpackSnorm2x16(e); vec3 n = vec3(f, 1. - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.); n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0))); return normalize(n); }
vec3 un9(uint c){ return vec3(c & 511u, (c >> 9) & 511u, (c >> 18) & 511u)*exp2(float(c >> 27) - 24.); }
uint pk9(vec3 c){ c = clamp(c, vec3(0), vec3(6.5e4)); float m = max(max(c.x, c.y), max(c.z, 1e-6)); float e = clamp(ceil(log2(m)), -15., 16.); float s = exp2(9. - e); if (floor(m*s + .5) > 511.) { e += 1.; s *= .5; } uvec3 q = uvec3(floor(c*s + .5)); return q.x | (q.y << 9) | (q.z << 18) | (uint(e + 15.) << 27); }
vec3 vcol(uint c){ return vec3(c & 1023u, (c >> 10) & 1023u, (c >> 20) & 1023u)/1023.*4.; }
mat3 basis(vec3 n){ float s = n.z >= 0. ? 1. : -1., a = -1./(s + n.z), b = n.x*n.y*a; return mat3(vec3(1. + s*n.x*n.x*a, s*b, -s*n.x), vec3(b, s + n.y*n.y*a, -n.y), n); }
vec3 cosw(vec3 n, vec2 r){ float p = 6.2831853*r.x, s = sqrt(r.y); return normalize(basis(n)*vec3(s*cos(p), s*sin(p), sqrt(max(0., 1. - r.y)))); }
vec3 h3(ivec3 p){ uvec3 v = uvec3(p)*1664525u + 1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; return vec3(v & 0xffffffu)/16777215.; }
float vn(vec3 p){ ivec3 i = ivec3(floor(p)); vec3 f = fract(p); f = f*f*(3. - 2.*f); float r = 0.; for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2); vec3 w = mix(1. - f, f, vec3(o)); r += h3(i + o).x*w.x*w.y*w.z; } return r; }
uniform sampler2DArray texc, texn, texa;
float lum(vec3 c){ return dot(c, vec3(.25, .6, .15)); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011 + .682171111) + .012522878); }
struct Surf { vec3 p, n, ng, alb, emi, up; vec2 uv; float rough, f0, refl, metal, kind, dep; int mat, gr; vec3 ea, eb, ec, ed; bool baked, small, back; float em; };
Surf surf(Hit h, vec3 ro, vec3 rd, float lw){
  Surf s; s.p = ro + rd*h.t; Inst I; if (h.mv) I = mi[h.inst]; else I = si[h.inst]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv.x, h.uv.y); uvec4 q = ix[h.tri]; Vert a = vt[q.x], b = vt[q.y], c = vt[q.z]; vec3 e1 = tr[h.tri].e1.xyz, e2 = tr[h.tri].e2.xyz; s.kind = tr[h.tri].v0.w;
  mat3 M = transpose(mat3(I.r0.xyz, I.r1.xyz, I.r2.xyz)), Mi = inverse(M), Mn = transpose(M);
  vec3 n = oct(a.n)*bc.x + oct(b.n)*bc.y + oct(c.n)*bc.z, g = cross(e1, e2); vec2 u0 = vec2(a.u, a.v), d1 = vec2(b.u, b.v) - u0, d2 = vec2(c.u, c.v) - u0; float de = d1.x*d2.y - d1.y*d2.x, ar = length(g); vec3 tu = abs(de) > 1e-14 ? (e1*d2.y - e2*d1.y)/de : e1, tv = abs(de) > 1e-14 ? (e2*d1.x - e1*d2.x)/de : e2; float isc = length(I.r0.xyz); tu = Mi*tu; tv = Mi*tv;
  s.n = normalize(Mn*n); s.ng = normalize(Mn*g); s.back = dot(s.ng, rd) > 0.; s.up = normalize(I.r2.xyz); s.small = I.k.w == 1; s.dep = h.sh == VOID ? -1. : s.small ? -.12 - dot(I.r2, vec4(s.p, 1.)) : wp[h.sh].w - dot(wp[h.sh].xyz, s.p); if (dot(s.ng, s.n) < 0.) s.ng = -s.ng; if (dot(s.ng, rd) > 0.) { s.ng = -s.ng; s.n = -s.n; } if (dot(s.n, rd) > 0.) s.n = normalize(s.n - rd*dot(s.n, rd)*1.02);
  s.uv = u0*bc.x + vec2(b.u, b.v)*bc.y + vec2(c.u, c.v)*bc.z; s.mat = int(q.w & 0xffffu); Mat m = mats[s.mat]; vec3 col = clamp(vcol(a.c)*bc.x + vcol(b.c)*bc.y + vcol(c.c)*bc.z, 0., 4.); s.gr = int(m.b.w + .5); s.em = I.t.x;
  s.alb = m.c.rgb*col*I.t.yzw; s.rough = m.a.w; s.f0 = m.b.x; s.refl = m.b.y; s.metal = m.b.z; s.emi = m.d.rgb*m.d.w; vec2 uv = m.a.z > 0. ? s.uv/m.a.z : s.uv; float dens = m.a.z > 0. ? 1./m.a.z : sqrt(abs(de)/max(ar, 1e-12)); float fw = lw*isc/max(.12, sqrt(abs(dot(s.ng, rd)))); float lod = log2(max(fw*dens*(m.c.w >= 0. ? 2048. : 1024.), 1e-3)); vec3 nm = s.n;
  if (m.c.w >= 0.) s.alb *= lin(textureLod(texa, vec3(s.uv, m.c.w), clamp(lod, 0., 5.)).rgb);
  else if (m.a.x >= 0.) { vec3 t = lin(textureLod(texc, vec3(uv, m.a.x), lod).rgb); s.alb *= t; if (dot(m.d.rgb, vec3(1)) > 0.) s.emi *= t*2.; }
  if (dot(s.emi, vec3(1)) > 0.) { s.emi *= col; s.alb = vec3(.25); }
  if (m.a.y >= 0. && lod < 5.) { vec3 k = textureLod(texn, vec3(uv, m.a.y), lod).xyz*2. - 1.; vec3 T = normalize(tu - s.n*dot(s.n, tu)), B = normalize(tv - s.n*dot(s.n, tv)); vec3 w = normalize(T*k.x + B*k.y + s.n*k.z); if (dot(w, rd) < 0.) s.n = w; }
  s.baked = I.k.z != 2147483647; s.ea = s.eb = s.ec = s.ed = vec3(0); if (s.baked) { uvec3 w = uvec3(ivec3(q.xyz) + I.k.z)*4u; s.ea = un9(lit[w.x])*bc.x + un9(lit[w.y])*bc.y + un9(lit[w.z])*bc.z; s.eb = un9(lit[w.x + 1u])*bc.x + un9(lit[w.y + 1u])*bc.y + un9(lit[w.z + 1u])*bc.z; s.ec = un9(lit[w.x + 2u])*bc.x + un9(lit[w.y + 2u])*bc.y + un9(lit[w.z + 2u])*bc.z; s.ed = un9(lit[w.x + 3u])*bc.x + un9(lit[w.y + 3u])*bc.y + un9(lit[w.z + 3u])*bc.z; }
  if (s.small && s.back && s.kind == 0.) { s.alb *= .10; s.emi *= .15; }
  return s; }
// straight light of the lamps of room r on a place: one lamp picked by its weight, one point of it (E / pi)
vec3 lamps(vec3 p, vec3 n, vec3 ng, int ls, int r, vec2 u, float pick, float back, uint mask){
  int a = lr[ls].x, m = lr[ls].y; if (m == 0 || rw[r].z <= 0.) return vec3(0); float W = 0., w[40]; m = min(m, 40);
  for (int i = 0; i < m; i++) { Lamp l = la[a + i]; vec3 d = l.c.xyz - p; float r2 = max(dot(d, d), .02); d *= inversesqrt(r2); vec3 k = cross(l.u.xyz, l.v.xyz); float A = length(k); float cs = dot(n, d); cs = cs > 0. ? cs : -cs*back; float cl = dot(-d, k)/A; float e = sqrt(A)*1.5/sqrt(r2); w[i] = lum(l.L.rgb)*A/r2*max(cs, e*.10)*max(cl, e*.04)*(cl > -.2*e ? 1. : 0.); W += w[i]; }
  if (W <= 0.) return vec3(0); float x = pick*W; int j = m - 1; for (int i = 0; i < m; i++) { x -= w[i]; if (x <= 0.) { j = i; break; } } if (w[j] <= 0.) return vec3(0);
  Lamp l = la[a + j]; vec3 q = l.c.xyz + l.u.xyz*(u.x*2. - 1.) + l.v.xyz*(u.y*2. - 1.), d = q - p; float r2 = max(dot(d, d), 1e-4), ds = sqrt(r2); d /= ds; vec3 k = cross(l.u.xyz, l.v.xyz); float A = length(k)*4.; float cl = dot(-d, k)*4./A, cs = dot(n, d); cs = cs > 0. ? cs : -cs*back; if (cl <= 0. || cs <= 0.) return vec3(0); if (back == 0. && dot(ng, d) <= 0.) return vec3(0);
  if (any_hit(p + ng*.003*sign(dot(ng, d)), d, ds - .035, mask)) return vec3(0); return min(l.L.rgb*A*cl*cs/(r2*PI)*W/w[j], vec3(60.))*rw[r].z; }
// ---- places without walls
float h1(vec3 p){ p = fract(p*.3183099 + vec3(.1, .2, .3)); p *= 17.; return fract(p.x*p.y*p.z*(p.x + p.y + p.z)); }
vec3 stars(vec3 d, float s){ vec3 L = vec3(0); for (int k = 0; k < 2; k++) { float g = k == 0 ? 90. : 210.; vec3 a = abs(d); vec3 u = a.x > a.y && a.x > a.z ? vec3(d.yz/a.x, d.x > 0. ? 1. : 2.) : a.y > a.z ? vec3(d.xz/a.y, d.y > 0. ? 3. : 4.) : vec3(d.xy/a.z, d.z > 0. ? 5. : 6.); vec2 q = u.xy*g, i = floor(q); vec3 H = h3(ivec3(ivec2(i) + 4096, int(u.z) + 8*k)); if (H.z < .90) continue; vec2 c = i + .2 + .6*H.xy; float r = length(q - c)/g/s, m = pow((H.z - .90)/.10, 7.); L += mix(vec3(.75, .86, 1.), vec3(1., .86, .66), H.x)*(.12 + 5.*m)*exp(-r*r*1.1)*(k == 0 ? 1. : .4); } return L; }
float fbm(vec3 p){ return vn(p)*.5 + vn(p*2.1 + 7.)*.25 + vn(p*4.3 + 3.)*.13 + vn(p*9.1)*.12; }
// a heavy star of glowing tiles right below: light falls towards it, so its rim climbs all round
vec3 heavy(vec3 o, vec3 d, float px){ const float R = 420.; vec3 C = vec3(0, 0, -R - hv.x); vec3 p = o, v = d; float len = 0.; for (int i = 0; i < 90; i++) { vec3 q = p - C; float r = length(q); if (r < R) { float back_ = (R - r)/max(-dot(v, q/r), .02); p -= v*back_; len -= back_; vec3 n = normalize(p - C); vec2 u = vec2(atan(n.x, n.z), atan(n.y, n.z))*R/7.; float w = clamp(len*px/7.*1.6/max(-dot(v, n), .05), 0., .5); vec2 f = abs(fract(u) - .5); float g = 1. - smoothstep(.455 - w, .462 + w, max(f.x, f.y)); g = mix(g, .85, clamp(w*3., 0., 1.)); vec3 H = h3(ivec3(ivec2(floor(u)) + 9000, 5)); float far_ = 1. - clamp(w*3., 0., 1.), cel_ = fbm(vec3(u*.21 + 40., time*.09)), te = .20 + 1.05*fbm(vec3(u*.045, time*.05)) + .55*(cel_ - .35) + .22*(H.x - .5)*far_; if (H.y > .93) te *= mix(1., .55, far_); te *= .72 + .28*max(-dot(v, n), 0.); vec3 c = vec3(1., .20, .025)*pow(te, 4.)*1.15 + vec3(1., .52, .16)*pow(te, 13.)*.9; vec3 seam = vec3(1., .36, .08)*(.25 + 4.2*te*te*te); vec2 lo = (fract(u) - .5); c *= 1. + far_*.5*(.25 - dot(lo, lo)); c += far_*vec3(1., .55, .25)*.10*smoothstep(.30, .42, lo.y)*smoothstep(.46, .43, max(abs(lo.x), abs(lo.y))); return mix(seam, c, g); }
    if (r > R*4.5 && dot(v, q) > 0.) break; float ds = max(3., (r - R)*.22 + 2.); v = normalize(v - q/r*(R*R*hv.y/(r*r))*ds*.62); p += v*ds; len += ds; }
  return stars(v, .0013)*1.2 + vec3(.50, .20, .06)*.16*pow(max(1. - max(dot(v, normalize(p - C)), 0.), 0.), 3.); }
vec3 env(int c, vec3 o, vec3 d, float px){ if (c == STAR) return heavy(o - og[c].xyz, d, px); if (c == VOID) return stars(d, max(.0011, px*1.1)) + vec3(.010, .016, .022)*(.4 + fbm(d*3.)); return fg[c].rgb*(rw[c].z*.9 + .1); }
// which sheet a ray meets: 0..7 outer doors, 8.. ends of the corridors; true when it goes on behind it
int sheet(int c, vec3 p, vec3 d, vec3 ng){ if (c == 4 || c == 5) { float x = p.x + d.x*(og[4].y + 9.5 - p.y)/(abs(d.y) > .02 ? d.y : .02); return x - og[4].x > 4.6 ? 5 : 4; } return c < 8 ? c : 8 + 2*(c - 8) + (dot(ng, vec3(1, 0, 0)) < 0. ? 1 : 0); }
void through(int i, float j, inout vec3 o, inout vec3 d, inout int c, inout vec3 T){ vec4 p = vec4(o, 1.); vec3 q = vec3(dot(pA[i], p), dot(pB[i], p), dot(pC[i], p)); d = normalize(vec3(dot(pA[i].xyz, d), dot(pB[i].xyz, d), dot(pC[i].xyz, d))); float s = mix(pE[i].x, pE[i].y, j); if (pD[i].w > 0.) s = mod(s, pD[i].w); o = q + pD[i].xyz*s + d*.002; c = int(pE[i].z + .5); if (pE[i].w > 0.) T *= exp(vec3(-.9, -.1, 1.1)*d.z*pE[i].w); T *= pF[i].y; }

// ---- water of the rooms: a plane that may lean. Answers how far, tells whose
int pairof(int c){ return c < 8 ? c/2 : c - 8; }
float wat(int c, vec3 o, vec3 d, float tm, out int wc){ wc = -1; if (c > 11 || c == 4 || c == 5 || c == 10) return -1.; int p = pairof(c)*2; for (int k = p; k < p + 2; k++) { vec4 P = wp[k]; float e = dot(P.xyz, d); if (abs(e) < 1e-6) continue; float t = (P.w - dot(P.xyz, o))/e; if (t <= 2e-4 || t >= tm) continue; vec3 q = o + d*t - og[k].xyz; if (abs(q.x) < 4.21 && q.y > -.20 && q.y < 9.03 && q.z > -1.42 && q.z < 3.6) { tm = t; wc = k; } } return wc < 0 ? -1. : tm; }
// floating water: balls that run together
float drops(int k, vec3 p, float t, out vec3 g){ float S = 0.; g = vec3(0); for (int i = 0; i < 14; i++) { vec4 b = bl[k*14 + i]; if (b.w <= 0.) continue; vec3 q = p - b.xyz; float l = max(length(q), 1e-4), e = exp(-(l - b.w)/.10); S += e; g += q/l*e; } g /= max(S, 1e-37); vec3 w = vec3(6.1, 5.3, 6.7)*p + vec3(t*1.3, -t*1.1, t*.9); g += .075*vec3(cos(w.x)*sin(w.y + 1.), cos(w.y)*sin(w.z + 2.), cos(w.z)*sin(w.x)); return -.10*log(max(S, 1e-37)) + .010*(sin(w.x)*sin(w.y + 1.) + sin(w.y)*sin(w.z + 2.) + sin(w.z)*sin(w.x)); }
float blob(int k, vec3 o, vec3 d, float tm, bool ins, float ck, int steps, out vec3 n){ n = vec3(0, 0, 1); if (bl[k*14].w <= 0.) return -1.; vec3 a = (vec3(-4.2, .0, -1.25) - o)/d, b = (vec3(4.2, 13.8, 3.6) - o)/d, lo = min(a, b), hi = max(a, b); float t = ins ? 0. : max(max(lo.x, max(lo.y, lo.z)), 0.), te = min(min(hi.x, min(hi.y, hi.z)), tm); if (t >= te) return -1.; if (ins) t = .004;
  for (int i = 0; i < steps; i++) { float v = drops(k, o + d*t, ck, n); if (ins) v = -v; if (v < .0010) { if (i > 0 || ins) { n = normalize(n); return t; } v = .004; } t += max(v*.92, .0012); if (t > te) return -1.; } return -1.; }
int twin(int c, vec3 o, vec3 d){ return c == 4 ? 0 : c == 5 ? 1 : (o.x + d.x*max((og[4].y - o.y)/(abs(d.y) > 1e-3 ? d.y : 1e-3), 0.) - og[4].x > 4.6 ? 1 : 0); }
// light that bends: what the air of a stretch of a ray sends, and what falls on a surface
const float BX = -3.30, BY = 5.0;
vec3 beam(int c, vec3 o, vec3 d, float t, float j, int n){ vec3 L = vec3(0); if (c != 6 && c != 7 && c != 11) return L; for (int k = 6; k < 8; k++) { vec3 q = o - og[k].xyz, a = (vec3(BX + .02, BY - .42, .3) - q)/d, b = (vec3(4.2, BY + .42, 2.62) - q)/d, lo = min(a, b), hi = max(a, b); float t0 = max(max(lo.x, max(lo.y, lo.z)), 0.), t1 = min(min(hi.x, min(hi.y, hi.z)), t); if (t0 >= t1) continue; float h = (t1 - t0)/float(n), s = 0.; for (int i = 0; i < n; i++) { vec3 p = q + d*(t0 + (float(i) + fract(j + float(i)*.618034))*h); float x = p.x - BX, sl = 2.*bm.y*x, z = bm.x - bm.y*x*x, R = bm.w + .0185*x, dz = (p.z - z)/sqrt(1. + sl*sl), dd = (dz*dz + (p.y - BY)*(p.y - BY))/(R*R); if (dd < 7.) s += exp(-dd*1.3)/(R*R)*(.72 + .55*vn(p*2.3 + vec3(0, 0, -dl[k].w*.22))); } L += vec3(1., .95, .82)*s*h*bm.z*.0062*rw[k].z; } return L; }
vec3 spot(int r, vec3 p, vec3 n){ if (r != 6 && r != 7) return vec3(0); vec3 q = p - og[r].xyz; float x = q.x - BX; if (x < .10) return vec3(0); float sl = 2.*bm.y*x, z = bm.x - bm.y*x*x, k = 1./sqrt(1. + sl*sl), R = bm.w + .0185*x, dz = (q.z - z)*k, dd = (dz*dz + (q.y - BY)*(q.y - BY))/(R*R); return vec3(1., .95, .82)*exp(-pow(dd, 2.2))*max(dot(n, vec3(-k, 0, sl*k)), 0.)/(R*R)*bm.z*.30*rw[r].z; }

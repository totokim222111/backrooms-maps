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
layout(std430, binding=10) readonly buffer B10 { vec4 pr[]; };             // wet footprints: x, y (room frame, y of the world), direction, time | side, strength, -, -
uniform vec4 rc[NR];                                                       // cos, sin of the room, y from, y to
uniform vec4 rw[NR];                                                       // level of the water, unrest, light level, caustics
uniform ivec4 lr[NR];                                                      // lamps: first, how many | prints: first, how many
uniform float time;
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
int room(float y){ for (int i = 0; i < NR; i++) if (y < rc[i].w + .25) return i; return NR - 1; }
struct Surf { vec3 p, n, ng, alb, emi; vec2 uv; float rough, f0, refl, metal, kind; int mat, gr; vec3 ea, eb, ec; bool baked; float em; };
// a bare foot: q in metres, x to the right of the foot's middle line (big toe side negative), y forward
float foot(vec2 q){ float d = (length((q - vec2(.001, -.088))*vec2(1., .80)) - .0295); vec2 e = q - vec2(-.002, .043); e = vec2(e.x*.94 - e.y*.34, e.x*.34 + e.y*.94); d = min(d, (length(e*vec2(.70, 1.)) - .0300)); vec2 a = vec2(.013, -.075), b = vec2(.025, .03), w = q - a, l = b - a; float h = clamp(dot(w, l)/dot(l, l), 0., 1.); d = -log(exp(-d*160.) + exp(-(length(w - l*h) - .0125 - .006*h*h)*160.))/160.; const vec3 T[5] = vec3[5](vec3(-.0275, .0985, .0140), vec3(-.0055, .1050, .0092), vec3(.0105, .1000, .0084), vec3(.0245, .0905, .0077), vec3(.0365, .0770, .0070)); for (int i = 0; i < 5; i++) d = min(d, length((q - T[i].xy)*vec2(1., i == 0 ? .82 : .9)) - T[i].z); return d; }
Surf surf(Hit h, vec3 ro, vec3 rd, float lw){
  Surf s; s.p = ro + rd*h.t; Inst I; if (h.mv) I = mi[h.inst]; else I = si[h.inst]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv.x, h.uv.y); uvec4 q = ix[h.tri]; Vert a = vt[q.x], b = vt[q.y], c = vt[q.z]; vec3 e1 = tr[h.tri].e1.xyz, e2 = tr[h.tri].e2.xyz; s.kind = tr[h.tri].v0.w;
  mat3 M = transpose(mat3(I.r0.xyz, I.r1.xyz, I.r2.xyz)), Mi = inverse(M), Mn = transpose(M);
  vec3 n = oct(a.n)*bc.x + oct(b.n)*bc.y + oct(c.n)*bc.z, g = cross(e1, e2); vec2 u0 = vec2(a.u, a.v), d1 = vec2(b.u, b.v) - u0, d2 = vec2(c.u, c.v) - u0; float de = d1.x*d2.y - d1.y*d2.x, ar = length(g); vec3 tu = abs(de) > 1e-14 ? (e1*d2.y - e2*d1.y)/de : e1, tv = abs(de) > 1e-14 ? (e2*d1.x - e1*d2.x)/de : e2; float isc = length(I.r0.xyz); tu = Mi*tu; tv = Mi*tv;
  s.n = normalize(Mn*n); s.ng = normalize(Mn*g); if (dot(s.ng, s.n) < 0.) s.ng = -s.ng; if (dot(s.ng, rd) > 0.) { s.ng = -s.ng; s.n = -s.n; } if (dot(s.n, rd) > 0.) s.n = normalize(s.n - rd*dot(s.n, rd)*1.02);
  s.uv = u0*bc.x + vec2(b.u, b.v)*bc.y + vec2(c.u, c.v)*bc.z; s.mat = int(q.w & 0xffffu); Mat m = mats[s.mat]; vec3 col = clamp(vcol(a.c)*bc.x + vcol(b.c)*bc.y + vcol(c.c)*bc.z, 0., 4.); s.gr = int(m.b.w + .5); s.em = I.t.x;
  s.alb = m.c.rgb*col*I.t.yzw; s.rough = m.a.w; s.f0 = m.b.x; s.refl = m.b.y; s.metal = m.b.z; s.emi = m.d.rgb*m.d.w; vec2 uv = m.a.z > 0. ? s.uv/m.a.z : s.uv; float dens = m.a.z > 0. ? 1./m.a.z : sqrt(abs(de)/max(ar, 1e-12)); float fw = lw*isc/max(.12, sqrt(abs(dot(s.ng, rd)))); float lod = log2(max(fw*dens*(m.c.w >= 0. ? 2048. : 1024.), 1e-3)); vec3 nm = s.n;
  if (m.c.w >= 0.) s.alb *= lin(textureLod(texa, vec3(s.uv, m.c.w), clamp(lod, 0., 5.)).rgb);
  else if (m.a.x >= 0.) { vec3 t = lin(textureLod(texc, vec3(uv, m.a.x), lod).rgb); s.alb *= t; if (dot(m.d.rgb, vec3(1)) > 0.) s.emi *= t*2.; }
  if (dot(s.emi, vec3(1)) > 0.) { s.emi *= col; s.alb = vec3(.25); }
  if (m.a.y >= 0. && lod < 5.) { vec3 k = textureLod(texn, vec3(uv, m.a.y), lod).xyz*2. - 1.; vec3 T = normalize(tu - s.n*dot(s.n, tu)), B = normalize(tv - s.n*dot(s.n, tv)); vec3 w = normalize(T*k.x + B*k.y + s.n*k.z); if (dot(w, rd) < 0.) s.n = w; }
  if (s.gr == 1 && !h.mv && lw < .03) { int r = h.sh; float x = s.p.x*rc[r].x - s.p.z*rc[r].y, z = s.p.x*rc[r].y + s.p.z*rc[r].x + 1.25; if (abs(z) < .02) for (int i = lr[r].z; i < lr[r].z + lr[r].w; i++) { vec4 A = pr[2*i], B = pr[2*i + 1]; vec2 d = vec2(x, s.p.y) - A.xy; if (dot(d, d) > .09 || time < A.w) continue; float cs = cos(A.z), sn = sin(A.z); vec2 k = vec2(d.x*cs - d.y*sn, d.x*sn + d.y*cs); k.x *= B.x; float f = foot(k) + (vn(vec3(k*70., float(i))) - .5)*.0065 + (vn(vec3(k*260., float(i) + 9.)) - .5)*.0030; float dr = 1.; for (int j = 0; j < 4; j++) { vec3 H = h3(ivec3(i, j, 7)); dr = min(dr, length(k - (H.xy - .5)*vec2(.34, .46)) - .003 - .008*H.z*H.z); } f = min(f, dr); float w = smoothstep(.0016, -.0022, f)*B.y*smoothstep(0., .12, time - A.w), rim = smoothstep(-.0065, -.001, f); if (w > 0.) { s.alb *= mix(vec3(1), vec3(.60, .65, .68) - vec3(.16)*rim - .10*vn(vec3(k*38., float(i) + 3.)), w); s.rough = mix(s.rough, .02, w); s.n = normalize(mix(s.n, nm, w*.85)); s.f0 = mix(s.f0, .06, w); } } }
  s.baked = I.k.z != 2147483647; s.ea = s.eb = s.ec = vec3(0); if (s.baked) { uvec3 w = uvec3(ivec3(q.xyz) + I.k.z)*4u; s.ea = un9(lit[w.x])*bc.x + un9(lit[w.y])*bc.y + un9(lit[w.z])*bc.z; s.eb = un9(lit[w.x + 1u])*bc.x + un9(lit[w.y + 1u])*bc.y + un9(lit[w.z + 1u])*bc.z; s.ec = un9(lit[w.x + 2u])*bc.x + un9(lit[w.y + 2u])*bc.y + un9(lit[w.z + 2u])*bc.z; }
  return s; }
// straight light of the lamps of room r on a place: one lamp picked by its weight, one point of it (E / pi)
vec3 lamps(vec3 p, vec3 n, vec3 ng, int r, vec2 u, float pick, float back, uint mask){
  int a = lr[r].x, m = lr[r].y; if (m == 0 || rw[r].z <= 0.) return vec3(0); float W = 0., w[34]; m = min(m, 34);
  for (int i = 0; i < m; i++) { Lamp l = la[a + i]; vec3 d = l.c.xyz - p; float r2 = max(dot(d, d), .02); d *= inversesqrt(r2); vec3 k = cross(l.u.xyz, l.v.xyz); float A = length(k); float cs = dot(n, d); cs = cs > 0. ? cs : -cs*back; float cl = dot(-d, k)/A; float e = sqrt(A)*1.5/sqrt(r2); w[i] = lum(l.L.rgb)*A/r2*max(cs, e*.10)*max(cl, e*.04)*(cl > -.2*e ? 1. : 0.); W += w[i]; }
  if (W <= 0.) return vec3(0); float x = pick*W; int j = m - 1; for (int i = 0; i < m; i++) { x -= w[i]; if (x <= 0.) { j = i; break; } } if (w[j] <= 0.) return vec3(0);
  Lamp l = la[a + j]; vec3 q = l.c.xyz + l.u.xyz*(u.x*2. - 1.) + l.v.xyz*(u.y*2. - 1.), d = q - p; float r2 = max(dot(d, d), 1e-4), ds = sqrt(r2); d /= ds; vec3 k = cross(l.u.xyz, l.v.xyz); float A = length(k)*4.; float cl = dot(-d, k)*4./A, cs = dot(n, d); cs = cs > 0. ? cs : -cs*back; if (cl <= 0. || cs <= 0.) return vec3(0); if (back == 0. && dot(ng, d) <= 0.) return vec3(0);
  if (any_hit(p + ng*.003*sign(dot(ng, d)), d, ds - .035, mask)) return vec3(0); return min(l.L.rgb*A*cl*cs/(r2*PI)*W/w[j], vec3(60.))*rw[r].z; }

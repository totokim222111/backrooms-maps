// light for every corner and every side of a probe, 12 groups: 0-3 the four nearest rows of ceiling lamps, 4 rows before, 5 rows after, 6 7 strings, 8 sky, 9 village, 10 -, 11 always
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // position in its own cell, cell kind | normal
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float acc[]; };
layout(std430, binding=13) buffer B13 { uint lit[]; };
layout(std430, binding=15) buffer B15 { uint res[]; };
uniform int mode, first, count, rays, pass_, bounce, total;
int r0of(float y){ return int(floor((y + 9.)/6.)); }
int grp(int r, int r0){ int j = r - r0 + 1; return j < 0 ? 4 : j > 3 ? 5 : j; }
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; ivec2 own = pts[v].p.w > .5 ? ivec2(0) : ivec2(4, 4); rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + vec3(vec2(own)*CELL, 0.) + n*.003; int r0 = r0of(p.y) + own.y*4;
  if (mode == 2) { float w = 1./float(total); for (int k = 0; k < 12; k++) { vec3 c = vec3(acc[i*37u + uint(k*3)], acc[i*37u + uint(k*3 + 1)], acc[i*37u + uint(k*3 + 2)])*w; res[v*12 + k] = pk9(c); } return; }
  vec3 A[12]; for (int k = 0; k < 12; k++) A[k] = vec3(0); float bad = 0.;
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec2 r = fract(vec2(m*.7548776662466927, m*.5698402909980532) + h3(ivec3(v, bounce, 5)).xy); vec3 d = cosw(n, r); Hit h = nohit(90.); near_static(h, o, d, 1); if (h.tri < 0) continue;
    uvec4 q = si[h.tri]; vec3 g = cross(st[h.tri].e1.xyz, st[h.tri].e2.xyz); vec3 vn_ = oct(sv[q.x].n); if (dot(vn_, d) > 0. && st[h.tri].v0.w < .5) { bad += 1.; continue; }
    Surf s = surf(h, o, d, .01); vec3 e = s.emi; if (dot(e, vec3(1)) > 0.) { int G = s.gr == 1 ? grp(int(round((s.p.y + 9.)/6.)), r0) : s.gr == 2 ? 6 : s.gr == 3 ? 7 : s.gr == 4 ? 9 : s.gr == 5 ? 8 : 11; A[G] += min(e, vec3(40.)); }
    if (bounce > 0 && st[h.tri].v0.w < .5) { vec3 al = min(s.alb, vec3(.88))*(s.metal > .5 ? .6 : 1.); Tri T = st[h.tri]; for (int c = 0; c < 3; c++) { uint u = q[c]*12u; float w = s.b[c]; vec3 wa = al*w; int rh = r0of(T.v0.y + (c == 1 ? T.e1.y : c == 2 ? T.e2.y : 0.)) + h.cell.y*4; for (int k = 0; k < 4; k++) A[grp(rh - 1 + k, r0)] += un9(lit[u + uint(k)])*wa; A[grp(rh - 3, r0)] += un9(lit[u + 4u])*wa; A[grp(rh + 4, r0)] += un9(lit[u + 5u])*wa; for (uint k = 6u; k < 12u; k++) A[k] += un9(lit[u + k])*wa; } } }
  for (int k = 0; k < 12; k++) { acc[i*37u + uint(k*3)] += A[k].x; acc[i*37u + uint(k*3 + 1)] += A[k].y; acc[i*37u + uint(k*3 + 2)] += A[k].z; } acc[i*37u + 36u] += bad; }

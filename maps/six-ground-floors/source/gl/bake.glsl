// light for every corner of the mesh (or probe side): 12 groups. 0-3 own floor by quarter, 4-9 floors 1-6, 10 lamp (without the direct part), 11 always on
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // position, own floor | normal, valid
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float acc[]; };
layout(std430, binding=13) buffer B13 { uint lit[]; }; // 12 per static corner, light of the bounce before
layout(std430, binding=14) buffer B14 { float vis[]; };
layout(std430, binding=15) buffer B15 { uint res[]; };
uniform int mode, first, count, rays, pass_, bounce, total; uniform vec4 emk[256];
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; int own = int(pts[v].p.w); rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.004;
  if (mode == 0) { vec3 q = o; float a = 0.; int k = 24; for (int j = 0; j < k; j++) { vec3 r = normalize(vec3(rnd(), rnd(), rnd()) - .5)*.25; vec3 d = r - q; float l = length(d); d /= l; if (dot(d, n) > 0. && !any_static(q, d, l - .7)) a += 1.; } vis[v] = a/float(k); return; }
  if (mode == 2) { float w = 1./float(total); for (int k = 0; k < 12; k++) { vec3 c = vec3(acc[i*37u + uint(k*3)], acc[i*37u + uint(k*3 + 1)], acc[i*37u + uint(k*3 + 2)])*w; res[v*12 + k] = pk9(c); } return; }
  vec3 A[12]; for (int k = 0; k < 12; k++) A[k] = vec3(0); float bad = 0.;
  vec2 cp = vec2(rnd(), rnd());
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec2 r = fract(vec2(m*.7548776662466927, m*.5698402909980532) + h3(ivec3(v, bounce, 5)).xy); vec3 d = cosw(n, r); Hit h = Hit(200., vec2(0), -1, -1); near_static(h, o, d, true); if (h.tri < 0) continue;
    uvec4 q = si[h.tri]; vec3 g = cross(st[h.tri].e1.xyz, st[h.tri].e2.xyz); vec3 vn_ = oct(sv[q.x].n); if (dot(vn_, d) > 0.) { bad += 1.; continue; }
    Surf s = surf(h, o, d, .02); vec3 e = s.emi*emk[s.mat].x; int f = s.fl >> 2, b = s.fl & 3; if (emk[s.mat].y < .5) f = 0; if (f == 0) A[11] += e; else if (f == own) A[b] += e; else A[3 + f] += e;
    int hf = s.fl >> 2; vec3 al = min(s.alb, vec3(.9))*(s.metal > .5 ? .6 : 1.); float lv = vis[q.x]*s.b.x + vis[q.y]*s.b.y + vis[q.z]*s.b.z; float l2 = dot(s.p, s.p); A[10] += al*lampI/PI*lv*max(0., dot(s.n, -normalize(s.p)))/max(l2, .3)*vec3(1., .72, .42);
    if (bounce > 0) { vec3 L[12]; for (int k = 0; k < 12; k++) L[k] = (un9(lit[q.x*12u + uint(k)])*s.b.x + un9(lit[q.y*12u + uint(k)])*s.b.y + un9(lit[q.z*12u + uint(k)])*s.b.z)*al; vec3 ow = L[0] + L[1] + L[2] + L[3]; A[10] += L[10]; A[11] += L[11];
      if (hf == own) { for (int k = 0; k < 10; k++) A[k] += L[k]; } else { if (hf > 0) A[3 + hf] += ow; else A[11] += ow; for (int k = 1; k <= 6; k++) { if (k == own) { for (int z = 0; z < 4; z++) A[z] += L[3 + k]*.25; } else A[3 + k] += L[3 + k]; } } } }
  for (int k = 0; k < 12; k++) { acc[i*37u + uint(k*3)] += A[k].x; acc[i*37u + uint(k*3 + 1)] += A[k].y; acc[i*37u + uint(k*3 + 2)] += A[k].z; } acc[i*37u + 36u] += bad; }

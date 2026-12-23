// light for every corner of the mesh and every probe side, in 12 groups (irradiance). A group is the number painted on the lamp's faces.
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };    // position, - | normal, -   and   position, group | colour * candela
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float acc[]; };
layout(std430, binding=13) buffer B13 { uint lit[]; }; // of the bounce before
layout(std430, binding=14) buffer B14 { float vis[]; };
layout(std430, binding=15) buffer B15 { uint res[]; };
layout(std140, binding=2) uniform U2 { vec4 lampP[700]; vec4 lampC[700]; };
uniform int mode, first, count, rays, pass_, bounce, total, nlamp; layout(std140, binding=1) uniform U1 { vec4 emk[256]; vec4 gc4[12]; vec4 cups[4]; vec4 puff[6]; }; uniform vec3 fireP, fireS, fireC;
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.003;
  if (mode == 0) { float a = 0.; for (int j = 0; j < 32; j++) { vec3 r = fireP + (vec3(rnd(), rnd(), rnd())*2. - 1.)*fireS; vec3 d = r - o; float l = length(d); d /= l; if (dot(d, n) > 0. && !any_static(o, d, l - .02)) a += 1.; } vis[v] = a/32.; return; }
  if (mode == 2) { float good = max(1. - acc[i*37u + 36u]/float(total), .06), w = PI/float(total); for (int k = 0; k < 12; k++) { vec3 c = vec3(acc[i*37u + uint(k*3)], acc[i*37u + uint(k*3 + 1)], acc[i*37u + uint(k*3 + 2)])*w/good; res[v*12 + k] = pk9(c); } return; }
  vec3 A[12]; for (int k = 0; k < 12; k++) A[k] = vec3(0); float bad = 0.;
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec2 r = fract(vec2(m*.7548776662466927, m*.5698402909980532) + h3(ivec3(v, bounce, 5)).xy); vec3 d = cosw(n, r); vec3 oo = o; Hit h = Hit(200., vec2(0), -1, -1); Surf s; s.p = vec3(0); s.n = n; s.alb = vec3(0); s.emi = vec3(0); s.metal = 0.; s.mat = 0; s.b = vec3(0); s.fl = 0; bool ok = false; for (int q = 0; q < 6; q++) { h = Hit(200., vec2(0), -1, -1); near_static(h, oo, d, true); if (h.tri < 0) break; s = surf(h, oo, d, .02); if (s.al < .5) { oo = s.p + d*.002; continue; } ok = true; break; } if (!ok) continue;
    uvec4 q = si[h.tri]; vec3 vn_ = oct(sv[q.x].n); Mat mt = mats[s.mat]; if (dot(vn_, d) > 0. && emk[s.mat].z < .5) { bad += 1.; continue; }
    if (emk[s.mat].y > .5 && s.fl > 3) A[s.fl] += min(s.emi*emk[s.mat].x, vec3(30.));
    vec3 al = min(s.alb, vec3(.88))*(s.metal > .5 ? .6 : 1.)/PI; float fv = vis[q.x]*s.b.x + vis[q.y]*s.b.y + vis[q.z]*s.b.z; vec3 fd = fireP - s.p; float l2 = dot(fd, fd); A[5] += al*fireC*fv*max(0., dot(s.n, fd)/sqrt(l2))/max(l2, .05);
    if (bounce > 0) for (int k = 0; k < 12; k++) A[k] += (un9(lit[q.x*12u + uint(k)])*s.b.x + un9(lit[q.y*12u + uint(k)])*s.b.y + un9(lit[q.z*12u + uint(k)])*s.b.z)*al; }
  if (pass_ == 0) for (int k = 0; k < nlamp; k++) { vec3 d = lampP[k].xyz - o; float l = length(d), c = dot(d, n)/l; float ta = lampC[k].w > .5 ? max(d.z/l, 0.)/max(l*l, .06) : 1./max(l*l, .0016); if (c > 0. && lampC[k].r*c*ta > 2e-5 && !any_static(o, d/l, l - .015)) A[int(lampP[k].w)] += lampC[k].rgb*c*ta*float(total)/PI*max(1. - bad/float(rays), .06); }
  for (int k = 0; k < 12; k++) { acc[i*37u + uint(k*3)] += A[k].x; acc[i*37u + uint(k*3 + 1)] += A[k].y; acc[i*37u + uint(k*3 + 2)] += A[k].z; } acc[i*37u + 36u] += bad; }

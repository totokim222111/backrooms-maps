// light of one piece alone, for every corner of its mesh: W windows and tubes, I second-hand light of the lamps, D straight light of the lamps
layout(local_size_x=64) in; layout(std140, binding=1) uniform U1 { vec4 emk[256]; };
struct Pt { vec4 p, n; }; struct Lamp { vec4 p, c, d; };
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) readonly buffer B12 { Lamp lp[]; };
layout(std430, binding=13) readonly buffer B13 { uint lit[]; };
layout(std430, binding=14) buffer B14 { float acc[]; };
layout(std430, binding=15) buffer B15 { uint res[]; };
uniform int mode, first, count, rays, pass_, bounce, total, nl, base;
float shape(int i, vec3 l){ float k = lp[i].c.w; if (k < .5) return 1.; float c = -dot(l, lp[i].d.xyz); return clamp(c*1.1 + .06, 0., 1.); }
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.004;
  if (mode == 0) { vec3 D = vec3(0); for (int k = 0; k < nl; k++) { vec3 d = lp[k].p.xyz - o; float l2 = dot(d, d); if (l2 > lp[k].p.w) continue; float l = sqrt(l2), c = dot(d, n)/l, cut = 1. - l2/lp[k].p.w; if (c <= 0.) continue; vec3 I = lp[k].c.rgb*shape(k, d/l)*cut*cut*c/max(l2, .03); if (dot(I, vec3(1)) < 1e-4) continue; float f = 0.; for (int j = 0; j < 4; j++) { vec3 e = lp[k].p.xyz + (vec3(rnd(), rnd(), rnd())*2. - 1.)*lp[k].d.w - o; float q = length(e); f += any_blas(0, o, e/q, q - .30) ? 0. : .25; } D += I*f; } res[v*3 + 2] = pk9(D); return; }
  if (mode == 2) { float good = max(1. - acc[i*7u + 6u]/float(total), .08), w = PI/float(total)/good; res[v*3] = pk9(vec3(acc[i*7u], acc[i*7u + 1u], acc[i*7u + 2u])*w); res[v*3 + 1] = pk9(vec3(acc[i*7u + 3u], acc[i*7u + 4u], acc[i*7u + 5u])*w); return; }
  vec3 A = vec3(0), B = vec3(0); float bad = 0.;
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec2 r = fract(vec2(m*.7548776662466927, m*.5698402909980532) + h3(ivec3(v, bounce, 5)).xy); vec3 d = cosw(n, r), oo = o; Hit h; Surf s; bool ok = false; for (int q = 0; q < 6; q++) { h = Hit(200., vec2(0), -1, -1); near_blas(h, 0, oo, d, true); if (h.tri < 0) break; s = surf(h, oo, d, .02); if (s.al < .5) { oo = s.p + d*.002; continue; } ok = true; break; } if (!ok) continue;
    uvec4 q = di[h.tri]; if (dot(oct(dv[q.x].n), d) > 0. && emk[s.mat].z < .5) { bad += 1.; continue; } if (emk[s.mat].y > .5) A += min(s.emi*emk[s.mat].x, vec3(30.)); vec3 al = min(s.alb, vec3(.85))*(s.metal > .5 ? .6 : 1.)/PI; uvec3 e = uvec3(q.xyz) - uint(base);
    B += al*(un9(lit[e.x*3u + 2u])*s.b.x + un9(lit[e.y*3u + 2u])*s.b.y + un9(lit[e.z*3u + 2u])*s.b.z); if (bounce > 0) { A += al*(un9(lit[e.x*3u])*s.b.x + un9(lit[e.y*3u])*s.b.y + un9(lit[e.z*3u])*s.b.z); B += al*(un9(lit[e.x*3u + 1u])*s.b.x + un9(lit[e.y*3u + 1u])*s.b.y + un9(lit[e.z*3u + 1u])*s.b.z); } }
  acc[i*7u] += A.x; acc[i*7u + 1u] += A.y; acc[i*7u + 2u] += A.z; acc[i*7u + 3u] += B.x; acc[i*7u + 4u] += B.y; acc[i*7u + 5u] += B.z; acc[i*7u + 6u] += bad; }

// light for every corner (E / pi): 0 bounced light of the own lamps, 1 everything from other cells, 2 straight light of the own lamps, 3 light that comes in through the outer door
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // place, cell | normal, 16384*lamp set + copy
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float ac[]; };
layout(std430, binding=13) buffer B13 { uint prev[]; };
layout(std430, binding=15) buffer B15 { uint outp[]; };
uniform int mode, first, count, rays, pass_, bounce, total;
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; int r = int(pts[v].p.w + .5), code = int(pts[v].n.w + .5), ls = code/16384, me = code % 16384; rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.004;
  if (mode == 2) { float w = 1./float(total); for (int k = 0; k < 4; k++) outp[v*4 + k] = pk9(vec3(ac[i*12u + uint(k*3)], ac[i*12u + uint(k*3 + 1)], ac[i*12u + uint(k*3 + 2)])*w); return; }
  if (mode == 3) { uint c = 0u; for (int k = 0; k < 16; k++) { vec3 d = cosw(n, vec2((float(k) + .5)/16., fract(float(k)*.618034))); Hit h = nohit(.03); near_all(h, o, d, 2); if (h.tri >= 0 && tr[h.tri].v0.w != 9.) c++; } outp[v*4 + 3] = c; return; }
  vec3 A[4]; for (int k = 0; k < 4; k++) A[k] = vec3(0);
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec3 H = h3(ivec3(v, bounce, 5)); vec2 q = fract(vec2(m*.7548776662466927, m*.5698402909980532) + H.xy);
    vec3 d = cosw(n, q), ro = o, rd = d, T = vec3(1); int cel = r; bool gone = false, only3 = false; Hit h; int st = r < 12 ? 2 : 1;
    for (int b = 0; b < 6; b++) { h = nohit(400.); near_all(h, ro, rd, st); if (h.tri < 0) { if (gone) A[3] += T*min(env(cel, ro, rd, .002), vec3(9.)); else if (r >= 12) A[1] += env(cel, ro, rd, .002)*.55; break; }
      if (tr[h.tri].v0.w == 9.) { vec3 at = ro + rd*h.t; Tri t_ = tr[h.tri]; vec3 g = cross(t_.e1.xyz, t_.e2.xyz); if (dot(g, rd) > 0.) { ro = at + rd*.003; continue; } if (h.sh >= 8) break; ro = at; through(sheet(h.sh, at, rd, g), rnd(), ro, rd, cel, T); gone = true; st = 1; continue; }
      Surf s = surf(h, ro, rd, .05); vec3 al = min(s.alb, vec3(.86))*(s.metal > .5 ? .6 : 1.), e[4]; for (int g = 0; g < 4; g++) e[g] = vec3(0); if (bounce > 0 && s.baked) { uvec4 t = ix[h.tri]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv); int off = h.mv ? mi[h.inst].k.z : si[h.inst].k.z; for (uint g = 0u; g < 4u; g++) for (int c = 0; c < 3; c++) e[g] += un9(prev[uint(int(t[c]) + off)*4u + g])*bc[c]; }
      if (gone) { A[3] += T*(min(s.emi, vec3(14.)) + al*(e[0] + e[1] + e[2])); break; }
      bool own = r < 12 ? h.sh == r : h.inst == me; if (!only3) { if (!own) A[1] += min(s.emi, vec3(14.)); if (own || r >= 12) { A[0] += al*(e[0] + e[2]); A[1] += al*e[1]; } else A[1] += al*(e[0] + e[1] + e[2]); }
      if (h.mv) { st = 1; only3 = true; continue; }                            // a leaf of the door: go on behind it for the light of the open door
      A[3] += al*e[3]; break; }
    A[2] += lamps(p, n, n, ls, r, fract(vec2(m*.5698402909980532, m*.7548776662466927) + H.yz), fract(m*.618034 + H.x*3.7), 0., 4u); }
  for (int k = 0; k < 4; k++) { ac[i*12u + uint(k*3)] += A[k].x; ac[i*12u + uint(k*3 + 1)] += A[k].y; ac[i*12u + uint(k*3 + 2)] += A[k].z; } }

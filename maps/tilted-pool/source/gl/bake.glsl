// light for every corner (E / pi): 0 bounced light of the own lamps, 1 everything from other rooms, 2 straight light of the own lamps
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // place, room | normal
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float ac[]; };
layout(std430, binding=13) buffer B13 { uint prev[]; };
layout(std430, binding=15) buffer B15 { uint outp[]; };
uniform int mode, first, count, rays, pass_, bounce, total;
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; int r = int(pts[v].p.w + .5); rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.004;
  if (mode == 2) { float w = 1./float(total); for (int k = 0; k < 4; k++) outp[v*4 + k] = k == 3 ? 0u : pk9(vec3(ac[i*9u + uint(k*3)], ac[i*9u + uint(k*3 + 1)], ac[i*9u + uint(k*3 + 2)])*w); return; }
  if (mode == 3) { uint c = 0u; for (int k = 0; k < 16; k++) { vec3 d = cosw(n, vec2((float(k) + .5)/16., fract(float(k)*.618034))); Hit h = nohit(.03); near_all(h, o, d, 1); if (h.tri >= 0) c++; } outp[v*4 + 3] = c; return; }      // how much of the sky of this corner is shut in: it lies under a strip or a plate
  vec3 A[3]; for (int k = 0; k < 3; k++) A[k] = vec3(0);
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec3 H = h3(ivec3(v, bounce, 5)); vec2 q = fract(vec2(m*.7548776662466927, m*.5698402909980532) + H.xy);
    vec3 d = cosw(n, q); Hit h = nohit(200.); near_all(h, o, d, 1); if (h.tri >= 0) { Surf s = surf(h, o, d, .05); bool own = h.sh == r; if (!own) A[1] += min(s.emi, vec3(14.));
      vec3 al = min(s.alb, vec3(.86))*(s.metal > .5 ? .6 : 1.); if (bounce > 0 && s.baked) { uvec4 t = ix[h.tri]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv); int off = si[h.inst].k.z; vec3 e[3]; for (uint g = 0u; g < 3u; g++) { e[g] = vec3(0); for (int c = 0; c < 3; c++) e[g] += un9(prev[uint(int(t[c]) + off)*4u + g])*bc[c]; } if (own) { A[0] += al*(e[0] + e[2]); A[1] += al*e[1]; } else A[1] += al*(e[0] + e[1] + e[2]); } }
    A[2] += lamps(p, n, n, r, fract(vec2(m*.5698402909980532, m*.7548776662466927) + H.yz), fract(m*.618034 + H.x*3.7), 0., 4u); }
  for (int k = 0; k < 3; k++) { ac[i*9u + uint(k*3)] += A[k].x; ac[i*9u + uint(k*3 + 1)] += A[k].y; ac[i*9u + uint(k*3 + 2)] += A[k].z; } }

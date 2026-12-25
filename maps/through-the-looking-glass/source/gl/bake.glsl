// light for every corner (E/pi): what comes from other surfaces, what comes straight from the lamps
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // place, room | normal
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float ac[]; };
layout(std430, binding=15) buffer B15 { uint outp[]; };
uniform int mode, first, count, rays, pass_, bounce, total;
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i);
  if (mode == 2) { float w = 1./float(total); vec3 e = vec3(ac[i*3u], ac[i*3u + 1u], ac[i*3u + 2u])*w; outp[v*2 + (bounce == 0 ? 1 : 0)] = pk9(e); if (bounce == 0) outp[v*2] = 0u; return; }
  vec3 p = pts[i].p.xyz, n = pts[i].n.xyz; int room = int(pts[i].p.w + .5); rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 A = vec3(0), sp = vec3(0); vec3 H = h3(ivec3(v, bounce, 5));
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec3 r = fract(vec3(m*.7548776662466927, m*.5698402909980532, m*.6180339887) + H); A += bounce == 0 ? nee(p + n*.004, n, room, r, 0., n, 0., vec3(0), sp) : gather(p + n*.004, n, room, r.xy); }
  if (any(isnan(A)) || any(isinf(A))) A = vec3(0); if (pass_ == 0) { ac[i*3u] = A.x; ac[i*3u + 1u] = A.y; ac[i*3u + 2u] = A.z; } else { ac[i*3u] += A.x; ac[i*3u + 1u] += A.y; ac[i*3u + 2u] += A.z; } }

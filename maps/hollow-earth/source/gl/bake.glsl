// light for every corner (E/pi): 0 bounced light of the ball, 1 lamps and what they bounce, 2 windows (C: third sector ...), 3 straight light of the ball. C: 0 1 2 three sectors of lamps, 3 always
layout(local_size_x=64) in;
struct Pt { vec4 p, n; };                              // place in the frame of its shell | normal
struct Lamp { vec4 p, d; };                            // place, power | direction, cosine where it ends (< -1: all round)
layout(std430, binding=11) readonly buffer B11 { Pt pts[]; };
layout(std430, binding=12) buffer B12 { float ac[]; };
layout(std430, binding=13) buffer B13 { uint prev[]; };
layout(std430, binding=14) readonly buffer B14 { Lamp lamps[]; };
layout(std430, binding=15) buffer B15 { uint outp[]; };
uniform int mode, first, count, rays, pass_, bounce, total, nlamp, shell; uniform vec3 lampc; uniform int total_c;
int sector(vec3 p){ return int(floor(fract(atan(p.y, p.x)/6.2831853 + 1.)*3.)) % 3; }
const vec3 LA = vec3(1., .94, .84)*3.0, LB = vec3(.86, .97, 1.)*4.6;
void main(){ uint i = gl_GlobalInvocationID.x; if (i >= uint(count)) return; int v = first + int(i); vec3 p = pts[v].p.xyz, n = pts[v].n.xyz; rs = uint(v)*7919u + uint(pass_)*104729u + uint(bounce)*31337u + 1u; pcg(rs); vec3 o = p + n*.006;
  if (mode == 2) { float w = 1./float(total); for (int k = 0; k < 4; k++) outp[v*4 + k] = pk9(vec3(ac[i*13u + uint(k*3)], ac[i*13u + uint(k*3 + 1)], ac[i*13u + uint(k*3 + 2)])*w); return; }
  vec3 A[4]; for (int k = 0; k < 4; k++) A[k] = vec3(0); float bad = 0., rb = shell == 0 ? RB_OUT : RC_OUT; 
  for (int j = 0; j < rays; j++) { float m = float(pass_*rays + j) + .5; vec2 r = fract(vec2(m*.7548776662466927, m*.5698402909980532) + h3(ivec3(v, bounce, 5)).xy);
    if (shell < 2 && (j & 1) == 0) { float d = length(p); vec3 w = -p/d; float a = 6.2831853*r.x, q = rb*sqrt(r.y); vec3 to = basis(w)*vec3(cos(a)*q, sin(a)*q, 0.) - p; float l = length(to); to /= l; float c = dot(n, to); if (c > 0. && !any_tl(shell, o, to, min(l, ball(o, to, rb + .8).x) - .05, true, false)) A[3] += 2.*(shell == 0 ? LA : LB)*rb*rb/(d*d)*c; }
    vec3 d = cosw(n, r); Hit h = nohit(700.); float tb = shell < 2 ? ball(o, d, rb).x : 1e30; if (tb > 0. && tb < h.t) h.t = tb; near_tl(h, shell, o, d, 1, 0); if (h.tri < 0) continue; Surf s = surf(h, o, d, .02); 
    if (s.gr == 2) A[2] += min(s.emi, vec3(4.)); else if (s.gr == 3 || shell == 2) { } else if (s.gr == 4 && shell != 1) A[1] += min(s.emi, vec3(12.));
    vec3 al = min(s.alb, vec3(.85))*(s.metal > .5 ? .6 : 1.); if (bounce > 0 && s.baked) { uvec4 q = ix[h.tri]; vec3 bc = vec3(1. - h.uv.x - h.uv.y, h.uv); int off = (h.mv ? mi[h.inst] : si[h.inst]).k.z; vec3 e[4]; for (uint g = 0u; g < 4u; g++) { e[g] = vec3(0); for (int c = 0; c < 3; c++) e[g] += un9(prev[uint(int(q[c]) + off)*4u + g])*bc[c]; } if (shell < 2) { A[0] += al*(e[0] + e[3]); A[1] += al*e[1]; A[2] += al*e[2]; } else for (int g = 0; g < 4; g++) A[g] += al*e[g]; }
    else if (!s.baked && shell == 0) A[0] += al*.10*LA; }
  if (nlamp > 0) for (int k = 0; k < nlamp; k++) { vec3 d = lamps[k].p.xyz - p; float r = length(d); if (r > 45.) continue; d /= r; float c = dot(n, d); if (c <= 0.) continue; float f = lamps[k].d.w > 2. ? max(dot(-d, lamps[k].d.xyz), 0.) : lamps[k].d.w < -1. ? 1. : smoothstep(lamps[k].d.w, lamps[k].d.w + .35, dot(-d, lamps[k].d.xyz)); if (f <= 0.) continue; vec3 jt = (h3(ivec3(v, pass_, k)) - .5)*(lamps[k].d.w > 2. ? .5 : .18); if (lamps[k].d.w > 2.) jt -= lamps[k].d.xyz*(dot(jt, lamps[k].d.xyz) - .01); vec3 q = lamps[k].p.xyz + jt - o; float l = length(q); q /= l; if (!any_tl(shell, o, q, l - .22, true, false)) A[shell == 2 && total_c == 1 ? sector(lamps[k].p.xyz) : 1] += float(rays)*lampc*lamps[k].p.w*c*f/(r*r + .06); }
  for (int k = 0; k < 4; k++) { ac[i*13u + uint(k*3)] += A[k].x; ac[i*13u + uint(k*3 + 1)] += A[k].y; ac[i*13u + uint(k*3 + 2)] += A[k].z; } }

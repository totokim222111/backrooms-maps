// 12 groups -> one colour per corner for this frame
layout(local_size_x=256) in;
layout(std430, binding=11) readonly buffer B11 { uint own[]; };          // four corners per word
layout(std430, binding=13) readonly buffer B13 { uint lit[]; };
layout(std430, binding=15) writeonly buffer B15 { uint now[]; };
uniform float lv[28]; uniform float lampL, alwaysL; uniform int count, row, probes;
void main(){ uint i = gl_GlobalInvocationID.x + gl_GlobalInvocationID.y*uint(row); if (i >= uint(count)) return; uint f = (own[i >> 2] >> ((i & 3u)*8u)) & 255u; vec3 c = un9(lit[i*12u + 10u])*lampL*((f > 0u && f < 7u ? lf[f] : 1.)*.45 + (lf[1] + lf[2] + lf[3] + lf[4] + lf[5] + lf[6])*.0916667) + un9(lit[i*12u + 11u])*alwaysL; for (uint k = 0u; k < 4u; k++) c += un9(lit[i*12u + k])*lv[f*4u + k]; for (uint k = 1u; k <= 6u; k++) c += un9(lit[i*12u + 3u + k])*(lv[k*4u] + lv[k*4u + 1u] + lv[k*4u + 2u] + lv[k*4u + 3u])*.25; now[i] = pk9(c); }

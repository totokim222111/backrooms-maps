// 12 groups -> one colour per corner for this frame
layout(local_size_x=256) in;
layout(std430, binding=13) readonly buffer B13 { uint lit[]; };
layout(std430, binding=15) writeonly buffer B15 { uint now[]; };
uniform vec3 gc[12]; uniform int count, row;
void main(){ uint i = gl_GlobalInvocationID.x + gl_GlobalInvocationID.y*uint(row); if (i >= uint(count)) return; vec3 c = vec3(0); for (uint k = 0u; k < 12u; k++) c += un9(lit[i*12u + k])*gc[k]; now[i] = pk9(c); }

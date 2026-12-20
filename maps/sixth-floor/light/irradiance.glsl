// Reads the baked light of The Sixth Floor. glTF axes (Y up), metres, linear values.
// Every grid is one 3D texture: half float RGBA, size.x * size.y * (size.z * 7). The seven slabs lie one after the other along z:
// light that arrives on a surface facing +x, -x, +y, -y, +z, -z, and the mean of the six. Filter linearly, clamp, no mipmaps.
// scene.json, light.volumes: size, origin, step, world_to_grid (column major) and offset for each grid.
struct Grid { vec3 size; vec3 origin; float step; mat4 toGrid; float offset; };

vec3 slab(sampler3D t, Grid g, vec3 p, int s) {                          // p in the grid's own axes
  vec3 q = clamp((p - g.origin) / g.step + .5, vec3(.5), g.size - .5);
  return textureLod(t, vec3(q.xy / g.size.xy, (q.z + float(s) * g.size.z) / (g.size.z * 7.)), 0.).rgb;
}
// light arriving at world position p on a surface with normal n. Multiply it with the surface colour.
vec3 irradiance(sampler3D t, Grid g, vec3 p, vec3 n) {
  vec3 d = normalize(mat3(g.toGrid) * n), q = (g.toGrid * vec4(p, 1.)).xyz + d * g.offset, w = d * d;
  return w.x * slab(t, g, q, d.x > 0. ? 0 : 1) + w.y * slab(t, g, q, d.y > 0. ? 2 : 3) + w.z * slab(t, g, q, d.z > 0. ? 4 : 5);
}
// mean light at a point, for haze, smoke and particles
vec3 ambient(sampler3D t, Grid g, vec3 p) { return slab(t, g, (g.toGrid * vec4(p, 1.)).xyz, 6); }
// 1 inside a grid, 0 outside, soft over `edge` metres. Use the house or the hall where this is above 0 and the city everywhere else
float inside(Grid g, vec3 p, float edge) { vec3 q = (g.toGrid * vec4(p, 1.)).xyz, a = q - g.origin, b = (g.size - 1.) * g.step - a, m = min(a, b) / edge; return clamp(min(m.x, min(m.y, m.z)) + 1., 0., 1.); }

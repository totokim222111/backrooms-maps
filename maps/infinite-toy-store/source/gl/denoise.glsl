#version 430
// edge-stopping filter: light divided by surface colour is smoothed where the samples of a pixel disagree, and nowhere else
layout(local_size_x=8, local_size_y=8) in; layout(rgba32f, binding=0) writeonly uniform image2D o; uniform sampler2D src, ga, gn; uniform ivec2 res; uniform int step_, first, last; uniform float n;
float lum(vec3 c){ return dot(c, vec3(.25, .6, .15)); }
void main(){ ivec2 p = ivec2(gl_GlobalInvocationID.xy); if (any(greaterThanEqual(p, res))) return; vec4 A = texelFetch(ga, p, 0)/n, N = texelFetch(gn, p, 0)/n; vec3 al = max(A.rgb, vec3(.02));
  #define GET(q) (first == 1 ? vec4(texelFetch(src, q, 0).rgb/n/max(texelFetch(ga, q, 0).rgb/n, vec3(.02)), 0.) : texelFetch(src, q, 0))
  vec4 c = GET(p); float l = lum(c.rgb), v = 0., W = 0.;
  if (first == 1) { for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec2 q = clamp(p + ivec2(x, y), ivec2(0), res - 1); float w = float((2 - abs(x))*(2 - abs(y))); float m = lum(GET(q).rgb), s = texelFetch(ga, q, 0).a/n; v += w*max(s - m*m, 0.)/n; W += w; } v /= W; c.a = v; } else v = c.a;
  float sd = 2.6*sqrt(v) + .004*l + 1e-4; float ln = length(N.xyz); vec3 nn = N.xyz/max(ln, 1e-4); vec2 dz = vec2(0); { float a = texelFetch(gn, clamp(p + ivec2(1, 0), ivec2(0), res - 1), 0).w/n - N.w, b = N.w - texelFetch(gn, clamp(p - ivec2(1, 0), ivec2(0), res - 1), 0).w/n; dz.x = abs(a) < abs(b) ? a : b; a = texelFetch(gn, clamp(p + ivec2(0, 1), ivec2(0), res - 1), 0).w/n - N.w; b = N.w - texelFetch(gn, clamp(p - ivec2(0, 1), ivec2(0), res - 1), 0).w/n; dz.y = abs(a) < abs(b) ? a : b; }
  vec3 s = c.rgb; float sv = v; W = 1.; const float K[3] = float[3](1., .6667, .1667);
  if (ln > .3) for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { if (x == 0 && y == 0) continue; ivec2 q = p + ivec2(x, y)*step_; if (any(lessThan(q, ivec2(0))) || any(greaterThanEqual(q, res))) continue; vec4 d = GET(q), M = texelFetch(gn, q, 0)/n; float lm = length(M.xyz); if (lm < .3) continue;
    float w = K[abs(x)]*K[abs(y)]*pow(max(dot(nn, M.xyz/lm), 0.), 48.); vec2 of = vec2(x, y)*float(step_); w *= exp(-abs(M.w - N.w - dot(dz, of))/(.004*N.w + .35*(abs(dz.x*of.x) + abs(dz.y*of.y)) + 1e-3)); w *= exp(-abs(lum(d.rgb) - l)/sd); s += d.rgb*w; W += w; sv += (first == 1 ? v : d.a)*w*w; }
  s /= W; sv /= W*W; imageStore(o, p, last == 1 ? vec4(s*al*n, 1.) : vec4(s, sv)); }

// The surfaces and the lens of the One Hour Walk. The light is baked; what is worked out here is how a surface takes it, the water, the polish and the picture.
export const VERT = /* glsl */`
in vec2 uv1; in vec3 _light; out vec3 vP, vN, vC, vE; out vec2 vU, vL;
void main() { vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vN = mat3(modelMatrix) * normal; vU = uv; vL = uv1; vC = vec3(1.); vE = vec3(0.);
#ifdef LAMP
  vC = color;
#endif
#ifdef CHAIR
  vE = _light;
#endif
  gl_Position = projectionMatrix * viewMatrix * w; }`;
export const FRAG = /* glsl */`
precision highp float; in vec3 vP, vN, vC, vE; in vec2 vU, vL; out vec4 O;
uniform sampler2D tC, tN, tR, tS, tG, tD, tM, tW; uniform float kS, kG, uSpec, uFog, uWater, uMirror, uOn, uT, uPlane, uRoof, uCap; uniform mat4 uVP; uniform vec3 uG, uTint, uHaze, uFlat, uEye; uniform vec4 uStep[6];
const vec3 LUM = vec3(.2126, .7152, .0722);
vec3 relief(vec3 N) {
#ifdef BUMP
  vec3 x = dFdx(vP), y = dFdy(vP); vec2 a = dFdx(vU), b = dFdy(vU); float det = a.x * b.y - a.y * b.x; vec3 T = (x * b.y - y * a.y) * sign(det), B = (y * a.x - x * b.x) * sign(det); float l = max(dot(T, T), dot(B, B)); if (l < 1e-18) return N; float k = inversesqrt(l);
  vec3 n = texture(tN, vU).xyz * 2. - 1.; n.xy *= 1. / (1. + length(a) * 40.); return normalize(T * k * n.x - B * k * n.y + N * max(n.z, .2));
#else
  return N;
#endif
}
float ripple(vec2 q, float l) { return textureLod(tW, q * .35 + vec2(uT * .011, uT * .007), max(l - 1.5, 4.) - 3.).r + textureLod(tW, q * .52 - vec2(uT * .009, -uT * .013) + .3, max(l - .9, 4.5) - 3.).r * .8 + textureLod(tW, q * 1.3 + vec2(-uT * .021, uT * .017), max(l + .4, 5.2) - 3.).r * .35; }
/* where the picture from under the floor shows what a tilted surface gives back */
vec3 seen(vec3 n, vec3 v, float y, float lod) { vec3 R = reflect(-v, n); R.y = max(R.y, .004); R = normalize(R); vec3 X = vP + R * clamp(uRoof / R.y, .5, 40.); X.y = 2. * y - X.y; vec4 c = uVP * vec4(X, 1.); vec2 q = c.xy / max(c.w, .05) * .5 + .5; q.y = 1. - q.y; return textureLod(tM, clamp(q, .002, .998), lod).rgb; }
void main() {
  vec3 N = normalize(vN), v = uEye - vP; float dist = length(v); v /= dist; if (dot(N, v) < 0. && !gl_FrontFacing) N = -N; vec3 col; float a = 1.;
#if defined(LAMP)
  vec2 e = min(vU, 1. - vU); float tube = exp(-pow((abs(vU.x - .5) - .22) / .13, 2.)), ends = smoothstep(0., .10, e.y); col = vC * 40. * uOn * (.55 + .50 * tube * (.55 + .45 * ends)) * (.5 + .5 * abs(v.y)) + vec3(.5, .47, .4) * texture(tS, vL).rgb * kS; col *= min(1., uCap / max(col.r, 1e-3));   /* no brighter than white film, so that its edge is smooth; the bloom gets the rest back */
#elif defined(WATER)
  vec2 p = vP.xz; float h = max(.012, dist * .004), l = max(log2(length(vec2(length(dFdx(p)), length(dFdy(p)))) * .7 * 1024.), 0.), m = ripple(p, l); vec2 g = vec2(ripple(p + vec2(h, 0.), l) - m, ripple(p + vec2(0., h), l) - m) / h * .0085;
  for (int i = 0; i < 6; i++) { float age = uT - uStep[i].z; if (age < 0. || age > 7. || uStep[i].w < .5) continue; vec2 q = p - uStep[i].xy; float r = length(q), f = (r - age * .62) / (.16 + .05 * age); g += q / max(r, .05) * cos((r - age * .62) * 34.) * exp(-age * .55 - f * f) * .10 / (1. + r * .8); }
  g /= 1. + dist * .13; vec3 n = normalize(vec3(-g.x, 1., -g.y)); float fr = .02 + .98 * pow(1. - max(dot(v, n), 0.), 5.); col = uMirror > .5 ? seen(n, v, vP.y, min(dist * .03, 1.)) : uHaze; a = fr; float f = 1. - exp(-dist * uFog); O = vec4(mix(col, uHaze, f) * a, a); return;
#else
  vec3 alb = uFlat; float rough = .6;
  #ifdef TEXED
    alb = texture(tC, vU).rgb; rough = texture(tR, vU).g;
  #endif
  vec3 n = relief(N), L, d; float s;
  #ifdef CHAIR
    L = vE; d = normalize(vec3(.1, 1., .1)); s = .45;
  #else
    L = texture(tS, vL).rgb * kS + uTint * dot(texture(tG, vL).rgb, uG) * kG; d = (texture(tD, vL).xyz * 255. - 128.) / 127.; s = length(d); d = normalize(d / max(s, 1e-3) + N * .05);
  #endif
  float nd = clamp(dot(n, d) / max(dot(N, d), .12), .25, 2.2), ni = clamp(1. + (n.y - N.y) * .6, .5, 1.5); col = alb * L * mix(ni, mix(1., nd, .85), clamp(s, 0., 1.));
  float rim = pow(1. - max(dot(v, N), 0.), 4.);
  #ifdef CHAIR
    col *= 1. + .8 * rim;
  #else
    float hl = pow(max(dot(n, normalize(d + v)), 0.), 28.) * 4.; col += L * (hl * s + .5 * rim) * uSpec * .16;
  #endif
  #ifdef POLISH
    if (abs(vP.y - uPlane) < .02 && N.y > .5 && uMirror > .5) { vec3 nn = normalize(N + (n - N) * .25); float gl = .34 * clamp((.62 - rough) / .30, 0., 1.), fr = .04 + .96 * pow(1. - max(dot(v, nn), 0.), 5.); col = col * (1. - fr * gl) + min(seen(nn, v, uPlane, 1.2), vec3(7.)) * fr * gl * 2.2; }
  #endif
#endif
  if (vP.y < uWater && uEye.y > uWater) col *= exp(-vec3(.85, .62, 1.05) * (uWater - vP.y) / sqrt(1. - (1. - v.y * v.y) / 1.77));
  col = mix(col, uHaze, 1. - exp(-dist * uFog)); O = vec4(min(col, vec3(60.)), 1.);
}`;
const HEAD = /* glsl */`precision highp float; precision highp int; in vec2 u; out vec4 O; uniform sampler2D t;`;
export const QUAD = /* glsl */`in vec3 position; out vec2 u; void main() { u = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`;
// bloom, light meter and film: the same steps as in the film
export const POST = {
  bright: HEAD + /* glsl */`uniform float cap; void main() { vec3 c = vec3(0.); vec2 p = 1. / vec2(textureSize(t, 0)); for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) c += texture(t, u + (vec2(i, j) * 2. - 1.) * p).rgb; c *= .25; c *= 1. + 3. * smoothstep(.5 * cap, cap, c.r); O = vec4(min(c, vec3(40.)), 1.); }`,
  blur: HEAD + /* glsl */`uniform vec2 d; void main() { vec3 c = vec3(0.); float w = 0.; for (int i = -9; i <= 9; i++) { float g = exp(-float(i * i) / 26.); c += texture(t, u + d * float(i)).rgb * g; w += g; } O = vec4(c / w, 1.); }`,
  meter: HEAD + /* glsl */`void main() { float s = 0., w = 0.; for (int j = 0; j < 27; j++) for (int i = 0; i < 48; i++) { vec2 p = (vec2(i, j) + .5) / vec2(48., 27.), q = p * 2. - 1.; float g = exp(-dot(q, q) * .8); s += g * log2(clamp(dot(texture(t, p).rgb, vec3(.21, .72, .07)), .0008, 1.5)); w += g; } O = vec4(exp2(s / w), 0., 0., 1.); }`,
  grade: HEAD + /* glsl */`uniform sampler2D b1, b2, b3, b4; uniform float ev, fr, fade, asp; const vec3 L = vec3(.2126, .7152, .0722);
float h(uvec3 p) { p = p * uvec3(1664525u, 22695477u, 2891336453u) + 1013904223u; p.x += p.y * p.z; p.y += p.z * p.x; p.z += p.x * p.y; p ^= p >> 16u; p.x += p.y * p.z; return float(p.x >> 8u) / 16777216.; }
float ns(vec2 c, float s, uint q) { vec2 g = c / s, i = floor(g), f = fract(g); f = f * f * (3. - 2. * f); uvec2 a = uvec2(i + 64.); uint z = uint(fr) * 7u + q; return mix(mix(h(uvec3(a, z)), h(uvec3(a + uvec2(1, 0), z)), f.x), mix(h(uvec3(a + uvec2(0, 1), z)), h(uvec3(a + uvec2(1, 1), z)), f.x), f.y) - .5; }
vec3 agx(vec3 v) { const mat3 A = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104); v = A * v; v = clamp(log2(max(v, 1e-10)), -12.47393, 4.026069); v = (v + 12.47393) / 16.5; vec3 x2 = v * v, x4 = x2 * x2; v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + .4298 * x2 + .1191 * v - .00232; float l; v = pow(max(v, 0.), vec3(1.36)) * 1.07; l = dot(v, L); v = l + 1.14 * (v - l); const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); return clamp(I * v, 0., 1.); }
void main() { vec2 p = u * 2. - 1.; if (asp > 1.) p.y /= asp; else p.x *= asp; float r2 = dot(p, p); vec2 ca = p * r2 * .0010; vec3 R = texture(t, u).rgb; R.r = texture(t, u + ca).r; R.b = texture(t, u - ca).b; vec3 bl = texture(b1, u).rgb * .045 + texture(b2, u).rgb * .045 * vec3(1.08, 1., .92) + texture(b3, u).rgb * .040 * vec3(1.14, 1., .84) + texture(b4, u).rgb * .032 * vec3(1.15, 1., .82); float vg = 1. - .34 * pow(r2, 1.15);
  vec3 x = agx((R + bl) * ev * vg); float l = dot(x, L), k = .020 * (1.15 - .8 * l); vec2 f = gl_FragCoord.xy; x += (ns(f, 1.7, 1u) * .60 + ns(f, 3.1, 2u) * .55) * k; x += (h(uvec3(f, uint(fr))) - .5) / 255. * 1.2; O = vec4(clamp(x, 0., 1.) * fade, 1.); }`,
};

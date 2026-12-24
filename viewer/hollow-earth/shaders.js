// The Hollow Earth: one vertex and one fragment shader for all solid things, and one for the sea. All positions are in the frame of the town (the outermost shell). MIT
export const VERT = /* glsl */`
varying vec3 vP, vN, vL, vG, vC, vO; varying vec2 vU; attribute vec4 color; uniform vec2 uLG;
#ifdef BAKED
attribute vec4 _light, _glow;
#endif
#ifdef THING
attribute vec3 iL, iT;
#endif
#ifdef PLANT
attribute vec3 iT, iLA, iLB, iGA, iGB;
#endif
uniform vec3 uAxis[3];
void main() {
  mat4 m = modelMatrix;
#ifdef USE_INSTANCING
  m = m * instanceMatrix;
#endif
  vec4 w = m * vec4(position, 1.); vP = w.xyz; vN = mat3(m) * normal; vC = color.rgb; vL = vec3(0.); vG = vec3(0.); vO = position; vU = uv;
  vec3 ax = uAxis[SHELL], up = -normalize(vP - ax * dot(vP, ax)); float h = .5 + .5 * dot(normalize(vN), up);
#ifdef BAKED
  vL = _light.rgb * _light.rgb * uLG.x; vG = _glow.rgb * _glow.rgb * uLG.y;
#endif
#ifdef THING
  vL = iL * (.45 + .75 * h); vC *= iT;
#endif
#ifdef PLANT
  vL = mix(iLB, iLA, h); vG = mix(iGB, iGA, h); vC *= iT;
#endif
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const COMMON = /* glsl */`
precision highp float; precision highp int;
uniform vec3 uAxis[3], uFlat; uniform vec2 uRes; uniform float uT, uExpo, uLamps, uWet; uniform mat3 uPool;
const vec3 LA = vec3(1., .94, .84)*3.0, LB = vec3(.86, .97, 1.)*4.6; const float RB_OUT = 60., RC_OUT = 18., RW = 52.3, ZW = 16.5;
float hs(vec3 p){ p = fract(p*.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y)*p.z); }
/* noise with its slope */
vec4 vnd(vec3 p){ vec3 i = floor(p), f = fract(p), u = f*f*(3. - 2.*f), d = 6.*f*(1. - f); float a = hs(i), b = hs(i + vec3(1,0,0)), c = hs(i + vec3(0,1,0)), e = hs(i + vec3(1,1,0)), g = hs(i + vec3(0,0,1)), h = hs(i + vec3(1,0,1)), j = hs(i + vec3(0,1,1)), k = hs(i + vec3(1,1,1));
  float k1 = b - a, k2 = c - a, k3 = g - a, k4 = a - b - c + e, k5 = a - c - g + j, k6 = a - b - g + h, k7 = -a + b + c - e + g - h - j + k; return vec4(a + k1*u.x + k2*u.y + k3*u.z + k4*u.x*u.y + k5*u.y*u.z + k6*u.z*u.x + k7*u.x*u.y*u.z, d*vec3(k1 + k4*u.y + k6*u.z + k7*u.y*u.z, k2 + k5*u.z + k4*u.x + k7*u.z*u.x, k3 + k6*u.x + k5*u.y + k7*u.x*u.y)); }
vec2 ball(vec3 o, vec3 d, float r){ float b = dot(o, d), c = dot(o, o) - r*r, q = b*b - c; if (q < 0.) return vec2(1e30, -1e30); q = sqrt(q); return vec2(-b - q, -b + q); }
vec3 aces(vec3 x){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); x = a*x; vec3 p = x*(x + .0245786) - .000090537, q = x*(.983729*x + .4329510) + .238081; return clamp(b*(p/q), 0., 1.); }
vec3 tone(vec3 c){ vec2 u = gl_FragCoord.xy/uRes - .5; c = aces(c*uExpo*(1. - dot(u, u)*.55)); c = pow(c, vec3(1./2.2)); float y = dot(c, vec3(.3, .59, .11)); return mix(vec3(y), c, 1.06) + (hs(vec3(gl_FragCoord.xy, uT)) - .5)*.012; }
/* the air of the three shells along a ray: haze, and the light of the two balls in it. L gets what it adds, T what it lets through */
void air(vec3 o, vec3 d, float t, inout vec3 L, inout vec3 T){
  vec2 a = ball(o, d, 57.), b = ball(o, d, 16.2); float c[5]; bool na = a.y < 0. || a.x > 1e29, nb = b.y < 0. || b.x > 1e29; c[0] = na ? t : clamp(a.x, 0., t); c[3] = na ? t : clamp(a.y, 0., t); c[1] = nb ? c[3] : clamp(b.x, 0., t); c[2] = nb ? c[3] : clamp(b.y, 0., t); c[4] = t; float s = 0., tc = -dot(o, d), bb = max(sqrt(max(dot(o, o) - tc*tc, 0.)), 1.);
  for (int k = 0; k < 5; k++) { float l = c[k] - s; if (l > 1e-4) { vec3 S; float w;
      if (k == 0 || k == 4) { float r = max(bb, 60.); w = .0014; S = vec3(.036, .058, .108)*(.55*1.45 + .45*10.5*.4) + vec3(1., .86, .68)*3.*1.45*.10*3600.*(atan((c[k] - tc)/r) - atan((s - tc)/r))/r/l; }
      else if (k == 2) { w = .0019; S = vec3(.55, .50, .36)*1.7*uLamps; }
      else { float r = max(bb, 18.); w = .0028; S = vec3(.045, .15, .18)*.36 + LB*.36*.14*324.*(atan((c[k] - tc)/r) - atan((s - tc)/r))/r/l; }
      float f = exp(-l*w); L += T*(1. - f)*S; T *= f; } s = max(s, c[k]); } }
/* what a smooth surface mirrors: the ball in the middle, and a soft guess for the rest */
vec3 around(vec3 p, vec3 r, int sh){ if (sh == 2) return vec3(.95, .82, .52)*.55*uLamps; vec3 ax = uAxis[sh], up = -normalize(p - ax*dot(p, ax)); float h = .5 + .5*dot(r, up); float rb = sh == 0 ? RB_OUT : RC_OUT; vec2 b = ball(p, r, rb); vec3 q = normalize(p + r*b.x); float hit = b.x > 0. && b.x < 1e29 ? 1. : 0., rim = hit*smoothstep(0., .25, abs(dot(q, r)));
  return sh == 0 ? mix(mix(vec3(.05, .045, .03), vec3(.26, .22, .15), h), LA*1.05, rim) : mix(mix(vec3(.06, .16, .16), vec3(.20, .27, .24), h) + vec3(.12, .10, .06)*smoothstep(.62, .9, vnd(r*9. + 3.).x), LB*.36*1.05, rim); }
float caustic(vec3 b){ vec3 q = b*1.05; float v = 0.; for (int k = 0; k < 2; k++) { vec4 n = vnd(q*1.3 + vec3(0., uT*.45, uT*.3)); float a = abs(vnd(q*1.5 + n.yzw*.55 + uT*.18).x - .5)*2.; v += pow(1. - a, 9.); q = q.yzx*1.63 + 11.; } return v*1.5; }
vec3 under(vec3 c, float t){ vec3 a = exp(-t*vec3(.42, .085, .066)); return c*a + (1. - a)*vec3(.012, .20, .25)*LB*.36*.22; }
`;
export const FRAG = COMMON + /* glsl */`
varying vec3 vP, vN, vL, vG, vC, vO; varying vec2 vU; uniform sampler2D map, nmap; uniform vec4 uM; uniform vec3 uE, uTint; uniform float uGroup;
void main(){
  vec3 V = vP - cameraPosition; float D = length(V); V /= D; vec3 Ng = normalize(vN); if (dot(Ng, V) > 0.) Ng = -Ng; vec3 N = Ng, a = vC*uTint, E = uE, t = vec3(1.); vec3 bp = uPool*vP;
#if defined(PICTURE) && !defined(WINDOW)
  t = pow(texture2D(map, vU).rgb, vec3(2.2)); a *= t;
#endif
#if defined(RELIEF) || defined(WINDOW)
  vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vU), uy = dFdy(vU); float de = ux.x*uy.y - ux.y*uy.x; vec3 Tu = (px*uy.y - py*ux.y)/(abs(de) > 1e-20 ? de : 1e20), Tv = (py*ux.x - px*uy.x)/(abs(de) > 1e-20 ? de : 1e20);
#endif
#ifdef RELIEF
  if (abs(de) > 1e-20) { vec3 k = texture2D(nmap, vU).xyz*2. - 1.; vec3 A = normalize(Tu - N*dot(N, Tu)), B = -normalize(Tv - N*dot(N, Tv)); N = normalize(A*k.x + B*k.y + N*max(k.z, .2)); if (dot(N, V) > 0.) N = Ng; }
#endif
  vec3 ax = uAxis[SHELL], up = -normalize(vP - ax*dot(vP, ax)); vec3 e;
#if SHELL == 2
  float turn = (.45 + .55*max(dot(N, up), 0.) + .25*max(dot(N, -V), 0.))/(.45 + .55*max(dot(Ng, up), 0.) + .25*max(dot(Ng, -V), 0.)); e = vL*turn*uLamps + vG;
#else
  vec3 w = -normalize(vP); float turn = (.30 + .70*max(dot(N, w), 0.))/(.30 + .70*max(dot(Ng, w), 0.)), tg = (.4 + .6*max(dot(N, -V), 0.))/(.4 + .6*max(dot(Ng, -V), 0.)); e = vL*turn + vG*tg;
#endif
#if SHELL == 1 && defined(BAKED)
  { float dep = length(bp.xz) - RW; if (dep > 0. && abs(bp.y) < ZW) { e *= exp(-dep*vec3(.30, .05, .04)*1.3); e *= mix(1., .55 + caustic(bp), clamp(dep*1.2, 0., 1.)); if (dep > .25) a *= mix(.62, 1.08, smoothstep(.25, .72, vnd(bp*.17).x*.7 + vnd(bp*.61 + 4.).x*.3)); }
    else if (dep <= 0. && dep > -16. && abs(bp.y) < 34.) e += LB*.36*.20*caustic(bp*.55 + 3.)*exp(dep*.20)*exp(-max(abs(bp.y) - 17., 0.)*.12)*(.4 + .6*clamp(.55 - dot(N, up), 0., 1.)); }
#endif
#ifdef LEAF
  e *= .72; float back = pow(max(dot(V, normalize(-vP)), 0.), 2.); a *= 1. + .5*back;
#endif
#ifdef WINDOW
  { vec2 g = vec2(3., 2.), cellv = floor(vU*g), q = (fract(vU*g) - .03)/.94; vec2 size = vec2(length(Tu)/g.x, length(Tv)/g.y)*.94; float dz = max(-dot(V, Ng), .08); vec2 s = (q - .5)*size + vec2(dot(V, normalize(Tu)), dot(V, normalize(Tv)))/dz*2.4*smoothstep(90., 25., D); vec2 r = clamp(.5 + s/vec2(4.6, 3.2), .02, .98); vec3 pic = pow(textureGrad(map, (cellv + r)/g, dFdx(vU), dFdy(vU)).rgb, vec3(2.2)); float x = min(q.x, 1. - q.x)*size.x, cw = min(.30, size.x*.24); vec3 cu = vec3(1., .82, .60)*.16*(.72 + .27*sin(q.x*size.x*46.)); E = mix(pic, cu, smoothstep(cw, cw - .03, x)*smoothstep(80., 30., D))*vC.r*1.25*1.6*4.6; a = vec3(.02); }
#endif
  /* things that shine: 1 street lamps, 2 windows, 3 office lamps, 4 pool lamps, 5 the ball itself */
  float facing = abs(dot(Ng, V));
  if (uGroup > .5 && uGroup < 1.5) { E *= vC*10.5; a = vec3(.25); } else if (uGroup > 2.5 && uGroup < 3.5) { E *= t*2.*vC*1.7*uLamps; } else if (uGroup > 3.5 && uGroup < 4.5) { E *= vC*14.; a = vec3(.25); }
  else if (uGroup > 4.5) { E *= t*(dot(t, vec3(1.)) < 2.99 ? 2. : 1.);
#if SHELL == 1
    E *= 1.45*mix(.38, 1.10, pow(facing, .75)); e = vec3(.62, .55, .42)*(.55 + .45*facing);
#else
    vec3 q = vO; E *= .36*vC*1.138*mix(.42, 1.12, facing)*mix(.62, 1.22, vnd(q*.21 + 3.).x)*mix(vec3(1.), vec3(1.10, .84, .52), smoothstep(.48, 1.0, vnd(q*.27 + 11.).x)); e = LB*.36*.12*vec3(1.);
#endif
  } else if (dot(E, vec3(1.)) > 0.) E *= t*(uGroup < .5 ? 1. : 1.);
  float ci = max(dot(N, -V), 1e-3); vec3 F0 = uM.w > .5 ? min(a*1.05, vec3(1.)) : vec3(uM.y), F = F0 + (max(vec3(1. - uM.x), F0) - F0)*pow(1. - ci, 5.); vec3 c = E + (uM.w > .5 ? a*.25 : a*(1. - F.g))*e;
  { vec3 R = reflect(V, N); float lit = clamp(dot(e, vec3(.33))*4., 0., 1.); c += F*(uM.z > .5 ? around(vP, R, SHELL)*(.35 + .65*lit) : e*.5); }
#ifdef GLASS
  { float al = clamp(F.g + .10, 0., 1.); vec3 L = vec3(0.), T = vec3(1.); air(cameraPosition, V, D, L, T); gl_FragColor = vec4(tone(around(vP, reflect(V, N), SHELL)*F.g/al + a*e*.05), al); return; }
#endif
  if (uWet > .5) { c = under(c, D); } else { vec3 L = vec3(0.), T = vec3(1.); air(cameraPosition, V, D, L, T); c = c*T + L; }
  gl_FragColor = vec4(tone(min(c, vec3(60.))), 1.);
}`;
export const SEA_VERT = /* glsl */`varying vec3 vP, vB; void main(){ vB = position; vec4 w = modelMatrix*vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`;
export const SEA_FRAG = COMMON + /* glsl */`
varying vec3 vP, vB; uniform mat3 uPoolOut;
void main(){ vec3 V = vP - cameraPosition; float D = length(V); V /= D; vec3 n0 = -vec3(normalize(vB.xz), 0.).xzy, g = vec3(0.); float am = 1., f = .55; for (int k = 0; k < WAVES; k++) { if (D*f*.0022 > .5) break; vec4 q = vnd(vB*f + vec3(uT*.32, -uT*.27, uT*.21)*(1. + .5*float(k)) + float(k)*17.); g += am*q.yzw; am *= .72; f *= 2.17; }
  g -= n0*dot(g, n0); vec3 n = uPoolOut*normalize(n0 - g*.085); bool below = dot(uPoolOut*n0, V) > 0.; if (below) n = -n; float c = max(dot(n, -V), .02); vec3 R = reflect(V, n), L = vec3(0.), T = vec3(1.);
  if (below) { vec3 rf = refract(V, n, 1.333); float F = dot(rf, rf) < .5 ? 1. : .02 + .98*pow(1. - c, 5.); vec3 col = mix(around(vP, rf + 1e-4, 1), vec3(.012, .20, .25)*LB*.36*.4, F); gl_FragColor = vec4(tone(under(col, D)), mix(.55, .97, F)); return; }
  float F = .02 + .98*pow(1. - c, 5.); vec3 rf = refract(V, n, 1./1.333); float len = 2.7/max(dot(rf, -(uPoolOut*n0)), .2); vec3 a = exp(-len*vec3(.42, .085, .066)); float al = 1. - (1. - F)*dot(a, vec3(.2, .5, .3)); vec3 s = around(vP, R, 1)*F + (1. - F)*(1. - a)*vec3(.012, .20, .25)*LB*.36*.75; air(cameraPosition, V, D, L, T); gl_FragColor = vec4(tone((s*T + L*al)/max(al, .05)), al); }`;
/* an opening into another size of the world: the picture that was drawn from there, pixel for pixel */
export const HOLE_FRAG = COMMON + /* glsl */`
varying vec3 vP, vB; uniform sampler2D seen; uniform float uOn; uniform vec3 uElse;
void main(){ vec3 V = vP - cameraPosition; float D = length(V); V /= D; vec3 L = vec3(0.), T = vec3(1.); air(cameraPosition, V, D, L, T); vec3 far = uOn > .5 ? texture2D(seen, gl_FragCoord.xy/uRes).rgb : tone(uElse); float t = dot(T, vec3(.33)); gl_FragColor = vec4(uOn > .5 ? mix(tone(L/max(1. - t, .02)), far, t) : far, 1.); }`;

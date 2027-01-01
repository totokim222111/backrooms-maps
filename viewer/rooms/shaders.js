// Shading for rooms whose light is stored with them: every corner carries the light that falls on it, things carry one mean light, and small pictures of the surroundings give the reflections. MIT
export const VERT = `
attribute vec4 aCol, aLight, aLight2; attribute vec3 iLight; attribute vec4 iShape; attribute vec2 iTall;
uniform vec2 uCode; uniform vec3 uOpen; uniform mat4 uSunM;
varying vec3 vP, vN, vL, vC; varying vec2 vU; varying vec4 vS; varying vec3 vSun; varying float vH;
void main(){
  #ifdef USE_INSTANCING
  mat4 I = instanceMatrix; vec4 q = I*vec4(position, 1.); vN = normalize(mat3(I)*(normal/vec3(dot(I[0].xyz, I[0].xyz), dot(I[1].xyz, I[1].xyz), dot(I[2].xyz, I[2].xyz)))); vH = clamp((q.y - iTall.x)/max(iTall.y - iTall.x, .001)*2. - 1., -1., 1.); vL = iLight.x < 0. ? pow(aLight.rgb, vec3(uCode.x))*uCode.y : iLight; vS = iShape;
  #else
  vec4 q = vec4(position, 1.); vN = normal; vH = 0.; vS = vec4(0); vL = (pow(aLight.rgb, vec3(uCode.x)) + uOpen*pow(aLight2.rgb, vec3(uCode.x)))*uCode.y;
  #endif
  vP = q.xyz; vU = uv; vC = aCol.rgb; vSun = (uSunM*vec4(vP + vN*.03, 1.)).xyz; gl_Position = projectionMatrix*viewMatrix*modelMatrix*q;
}`;
export const SKY = `
uniform vec4 uSunD; uniform vec3 uSunC, uSkyT, uSkyB; uniform float uSkyOn, uGlow_; uniform mat3 uSkyR;
vec3 sky(vec3 d){ d = uSkyR*d; float z = max(d.y, 0.), m = max(dot(d, uSunD.xyz), 0.); vec3 s = mix(uSkyB, uSkyT, 1. - exp(-z*2.6)); s += uSunC/max(dot(uSunC, vec3(.2126, .7152, .0722)), 1e-4)*dot(uSkyB, vec3(.2126, .7152, .0722))*uGlow_*(.25*pow(m, 6.) + .9*pow(m, 90.)); return s + uSunC*2.2*smoothstep(cos(max(uSunD.w*1.35, .009)), cos(max(uSunD.w*1.05, .007)), m); }`;
export const FRAG = `
varying vec3 vP, vN, vL, vC; varying vec2 vU; varying vec4 vS; varying vec3 vSun; varying float vH;
uniform sampler2D uMap, uNor; uniform vec3 uCol, uGlow, uAmb, uFog, uEye, uDeep; uniform float uDense, uRough, uF0, uMetal, uT, uRel, uPlain, uSoft, uLamps; uniform vec4 uWater; uniform vec3 uWN; uniform samplerCube uEnv0, uEnv1, uEnv2; uniform vec3 uBoxA, uBoxB, uAt0, uAt1, uAt2; uniform vec4 uLampP[8]; uniform vec3 uLampC[8]; uniform vec2 uMove; uniform sampler2D uSunS; uniform float uSunN;
${SKY}
float hash(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 one(samplerCube e, vec3 at, vec3 r, float lod){ vec3 a = (uBoxA - vP)/r, b = (uBoxB - vP)/r, m = max(a, b); float t = max(min(m.x, min(m.y, m.z)), .01); return textureLod(e, vP + r*t - at, lod).rgb; }
vec3 around(vec3 r, float rough){ r += vec3(1e-4); float lod = rough*6.5, a = 1./(dot(vP - uAt0, vP - uAt0) + .5), b = 1./(dot(vP - uAt1, vP - uAt1) + .5), c = 1./(dot(vP - uAt2, vP - uAt2) + .5); a *= a; b *= b; c *= c; return (one(uEnv0, uAt0, r, lod)*a + one(uEnv1, uAt1, r, lod)*b + one(uEnv2, uAt2, r, lod)*c)/(a + b + c); }
float shade(){ if (uSunN < .5) return 1.; vec3 s = vSun*.5 + .5; if (any(lessThan(s, vec3(0))) || any(greaterThan(s, vec3(1)))) return 1.; float w = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) w += step(s.z - .00035, texture2D(uSunS, s.xy + vec2(x, y)*.9/uSunN).r); return w/9.; }
#if KIND == 12
uniform vec4 uView; uniform vec4 uBurst[4]; uniform vec3 uBurstC[4]; const float DEG = 57.29578;
/* fireworks: sparks on a ball that slows down and sinks. uBurst: direction (degrees), age in seconds, size */
vec3 fire(vec2 p){ vec3 o = vec3(0); for (int i = 0; i < 4; i++) { float t = uBurst[i].z; if (t <= 0. || t > 3.2) continue; vec2 d = p - uBurst[i].xy; float R = uBurst[i].w*(1. - exp(-t*2.4)); d.y += t*t*1.4; if (dot(d, d) > 700.) continue; for (int j = 0; j < 46; j++) { float g = float(j), z = 1. - (g + .5)/23., a = g*2.39996 + uBurst[i].w; vec2 e = d - vec2(cos(a), sin(a))*sqrt(1. - z*z)*R; o += uBurstC[i]*exp(-t*1.5)*(.10/(dot(e, e) + .05)); } o += vec3(1., .9, .75)*6.*exp(-t*16.)/(dot(d, d)*.3 + 1.); } return min(o, vec3(9.)); }
#endif
void main(){
  vec3 v = normalize(uEye - vP), n = normalize(vN); bool back = dot(n, v) < 0.; if (back) n = -n; float far = length(uEye - vP); vec3 col = uCol*vC, glow = uGlow, face = n; float a = 1., rough = uRough, metal = uMetal; vec2 uv = vU + uMove*uT;
  #ifdef MAP
  vec4 t = texture2D(uMap, uv); col *= t.rgb;
    #if KIND == 11
    if (t.a < .5) discard;
    #endif
    #ifdef GLOWMAP
    glow *= t.rgb;
    #endif
  #endif
  #if KIND == 12
  { vec3 d = -v; float az = atan(-d.z, -d.x)*DEG, el = asin(clamp(d.y, -1., 1.))*DEG, q = az/uView.z + 4.5, k = mod(q, 2.); vec3 w = pow(texture2D(uMap, vec2(k > 1. ? 2. - k : k, 1. - clamp(el/uView.y + uView.x, .03, .97))).rgb, vec3(1.))*uView.w; if (el > -2.) w += fire(vec2(az, el)); float fr = .04 + .96*pow(1. - clamp(dot(n, v), 0., 1.), 5.); if (uPlain > .5) { gl_FragColor = vec4(w, 1.); return; } gl_FragColor = vec4(w*(1. - fr) + around(reflect(-v, n), .02)*fr*.5, 1.); return; }
  #endif
  #ifdef VGLOW
  glow *= vC;
  #endif
  #ifdef EACH
  glow *= vL;
  #endif
  #ifdef NOR
  { vec3 k = texture2D(uNor, uv).xyz*2. - 1., px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vU), uy = dFdy(vU); vec3 A = cross(py, n), B = cross(n, px), T_ = A*ux.x + B*uy.x, B_ = A*ux.y + B*uy.y; float s = inversesqrt(max(max(dot(T_, T_), dot(B_, B_)), 1e-20)); n = normalize(T_*s*k.x*uRel - B_*s*k.y*uRel + n); }
  #endif
  vec3 e = vL*max(.22, 1. + dot(vS.xyz, n) + vS.w*vH); float sun = 0.;
  if (uSunN > .5) { sun = max(dot(uSkyR*n, uSunD.xyz), 0.)*step(0., dot(uSkyR*face, uSunD.xyz)); if (sun > 0.) { sun *= shade(); e += uSunC*sun; } }
  if (uPlain > .5) { gl_FragColor = vec4(min(min(col, vec3(.92))*max(e, uAmb*.15) + glow, vec3(24.)), 1.); return; }
  float nv = max(dot(n, v), .02); vec3 F0 = mix(vec3(uF0), min(col*1.05, vec3(1.)), metal), c = glow;
  #if KIND == 2
  { vec3 up = face, tx = normalize(cross(up, abs(up.z) < .9 ? vec3(0,0,1) : vec3(1,0,0))), ty = cross(up, tx); vec2 g = vec2(0), p = vec2(dot(vP, tx), dot(vP, ty)); vec3 q = vec3(p*.9, uT*.23); for (int k = 0; k < 3; k++) { float w = vn(q); g += vec2(vn(q + vec3(.1,0,0)) - w, vn(q + vec3(0,.1,0)) - w)*10.*pow(.62, float(k)); q = q*2.1 + 17.; } n = normalize(up - (tx*g.x + ty*g.y)*uWater.w); nv = max(dot(n, v), .02); float fr = .02 + .98*pow(1. - nv, 5.); if (back) fr = .25 + .75*fr; c = around(reflect(-v, n), .02)*fr + uDeep*(e + uAmb*.6)*(1. - fr); a = mix(uSoft, 1., fr); }
  #elif KIND == 8
  { float tt = uT*1.3; float w = vn(vec3(vU.x*9., vU.y*1.3 + tt, 3.)), w2 = vn(vec3(vU.x*27., vU.y*2.6 + tt*1.35, 8.)), foam = smoothstep(.50, .90, w*.55 + w2*.55)*.62 + .06, fr = .03 + .97*pow(1. - nv, 5.); c = (e + uAmb*.8)*vec3(.86, .95, .97)*foam + around(reflect(-v, normalize(n + vec3(w - .5, 0., w2 - .5)*.3)), .1)*min(fr*1.6, 1.); a = min(foam + fr + .10, 1.); }
  #elif KIND == 1
  { float fr = uF0 + (1. - uF0)*pow(1. - nv, 5.); c = around(reflect(-v, n), .02)*fr + col*e*uSoft; a = clamp(fr + uSoft, 0., 1.); }
  #elif KIND == 7
  { float fr = .02 + .98*pow(1. - nv, 5.); c = around(reflect(-v, n), .05)*fr + around(refract(-v, n, .75), .05)*.9; }
  #elif KIND == 13
  c = vec3(0.); a = vC.r;
  #elif KIND != 3
  { vec3 Fq = F0 + (max(vec3(1. - rough), F0) - F0)*pow(1. - nv, 5.), sp = vec3(0); float a_ = max(rough*rough, .012);
    if (uLamps > .5) for (int i = 0; i < 8; i++) { vec3 q = uLampP[i].xyz - vP; float d2 = dot(q, q) + .02; q /= sqrt(d2); vec3 h = normalize(q + v); float nl = max(dot(n, q), 0.), nh = max(dot(n, h), 0.), w = min(a_ + uLampP[i].w/sqrt(d2)*.5, 1.), dn = nh*nh*(w*w - 1.) + 1.; sp += uLampC[i]*uLampP[i].w*uLampP[i].w/d2*nl*(F0 + (1. - F0)*pow(1. - max(dot(h, v), 0.), 5.))*min(a_*a_/(dn*dn)*.5/mix(2.*nl*nv + 1e-3, nl + nv, a_), 40.); }
    if (sun > 0.) { vec3 l = uSunD.xyz*uSkyR, h = normalize(l + v); float nh = max(dot(n, h), 0.), dn = nh*nh*(a_*a_ - 1.) + 1.; sp += uSunC*sun*(F0 + (1. - F0)*pow(1. - max(dot(h, v), 0.), 5.))*min(a_*a_/(dn*dn)*.25/max(nv, .1), 30.); }
    float lit = min(dot(e, vec3(.33))/max(dot(uAmb, vec3(.5)), .02), 1.);
    c += (metal > .5 ? col*.25 : col*(1. - Fq.g))*e + min(sp, vec3(16.))*max(lit, .2) + min(around(reflect(-v, n), rough), vec3(16.))*Fq*mix(1., .35, smoothstep(.45, .9, rough))*clamp(lit + .15, 0., 1.);
  }
  #endif
  if (uWater.x > .5 && KIND != 2) { float dep = uWater.y - dot(vP, uWN); if (dep > .01) c *= exp(-dep*vec3(.34, .060, .048)*1.6)*(1. + uWater.z*pow(1. - abs(vn(vec3(vP.xz*1.9 + vP.y, uT*.5)) - .5)*2., 6.)); }
  float f = 1. - exp(-far*uDense); c = mix(c, uSkyOn > .5 ? mix(uFog, sky(-v), .35) : uFog, f);
  gl_FragColor = vec4(min(c, vec3(60.)), mix(a, 1., f*.6));
}`;
export const DOME = [`varying vec3 vD; void main(){ vD = (modelMatrix*vec4(position, 0.)).xyz; gl_Position = projectionMatrix*viewMatrix*modelMatrix*vec4(position, 1.); gl_Position.z = gl_Position.w*.99999; }`, `varying vec3 vD; ${SKY} uniform sampler2D uCloud; uniform float uClouds, uStars, uT;
float h3(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); } float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void main(){ vec3 d = normalize(vD), s = sky(d), w = uSkyR*d; if (uClouds > 0. && w.y > .02) { vec2 p = w.xz/(w.y + .22)*1.6; float q = 0., g = .5; vec3 r = vec3(p, uT*.01); for (int i = 0; i < 5; i++) { q += g*n3(r); r = r*2.1 + 7.; g *= .5; } float cl = smoothstep(.50, .80, q)*uClouds*smoothstep(.02, .25, w.y); s = mix(s, mix(uSkyB*1.5 + uSunC*.05, s*.75, smoothstep(.55, .95, q)), cl); } if (uStars > 0.) { vec3 g = floor(w*190.); s += uStars*smoothstep(.9968, 1., h3(g))*smoothstep(.45, 0., length(fract(w*190.) - .5))*vec3(.8, .9, 1.); } gl_FragColor = vec4(min(s, vec3(60.)), 1.); }`];
const FULL = `varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export const DOWN = [FULL, `varying vec2 vU; uniform sampler2D uTex; uniform vec2 uPx; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec3 q = texture2D(uTex, vU + vec2(x, y)*uPx*1.2).rgb; c += min(q, vec3(60.))*float((2 - abs(x))*(2 - abs(y)))/16.; } gl_FragColor = vec4(c, 1.); }`];
export const UP = [FULL, `varying vec2 vU; uniform sampler2D uTex, uLow; uniform vec2 uPx; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture2D(uLow, vU + vec2(x, y)*uPx).rgb*float((2 - abs(x))*(2 - abs(y)))/16.; gl_FragColor = vec4(mix(texture2D(uTex, vU).rgb, c, .62), 1.); }`];
export const LAST = [FULL, `varying vec2 vU; uniform sampler2D uTex, uGlowT; uniform float uExpo, uTime, uBloom, uAgx, uContrast, uSat; uniform vec2 uRes;
vec3 aces(vec3 x){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); x = a*x; vec3 p = x*(x + .0245786) - .000090537, q = x*(.983729*x + .4329510) + .238081; return clamp(b*(p/q), 0., 1.); }
vec3 agx(vec3 v){ const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104), N = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); v = clamp((log2(max(M*v, vec3(1e-10))) + 12.47393)/16.5, 0., 1.); vec3 x2 = v*v, x4 = x2*x2; v = 15.5*x4*x2 - 40.14*x4*v + 31.96*x4 - 6.868*x2*v + .4298*x2 + .1191*v - .00232; v = pow(max(v, 0.), vec3(uContrast)); v = mix(vec3(dot(v, vec3(.2126, .7152, .0722))), v, uSat); return clamp(N*v, 0., 1.); }
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
void main(){ vec2 c = vU - .5; vec3 h = mix(texture2D(uTex, vU).rgb, texture2D(uGlowT, vU).rgb, uBloom)*uExpo*(1. - dot(c, c)*.5), l; if (uAgx > .5) l = agx(h); else if (uAgx < -.5) { l = clamp(h, 0., 1.); l = mix(l*12.92, 1.055*pow(l, vec3(1./2.4)) - .055, step(.0031308, l)); } else { l = pow(aces(h), vec3(1./2.2)); l = mix(l, l*l*(3. - 2.*l), .30*uContrast); l = mix(vec3(dot(l, vec3(.3, .59, .11))), l, uSat); } l += (hs(vU*uRes + fract(uTime)*61.) - .5)*.014; gl_FragColor = vec4(l, 1.); }`];

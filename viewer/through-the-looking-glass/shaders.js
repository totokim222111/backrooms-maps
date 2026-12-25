// The looks of Through the Looking-Glass. Baked light in the corners of the rooms, mean light for things, three small pictures of the surroundings per room for reflections. MIT
export const VERT = `
attribute vec3 aCol; attribute vec3 aLight; attribute vec3 iLight; attribute vec4 iShape; attribute vec2 iTall;
varying vec3 vP, vN, vL, vC; varying vec2 vU; varying vec4 vS; varying float vH;
void main(){
  #ifdef USE_INSTANCING
  mat4 I = instanceMatrix; vec4 q = I*vec4(position, 1.); vN = normalize(mat3(I)*(normal/vec3(dot(I[0].xyz, I[0].xyz), dot(I[1].xyz, I[1].xyz), dot(I[2].xyz, I[2].xyz)))); vH = clamp((q.y - iTall.x)/max(iTall.y - iTall.x, .001)*2. - 1., -1., 1.); vL = iLight; vS = iShape;
  #else
  vec4 q = vec4(position, 1.); vN = normal; vH = 0.; vS = vec4(0); vL = aLight*aLight*4.;
  #endif
  vP = q.xyz; vU = uv; vC = aCol; gl_Position = projectionMatrix*viewMatrix*modelMatrix*q;
}`;
export const FRAG = `
varying vec3 vP, vN, vL, vC; varying vec2 vU; varying vec4 vS; varying float vH;
uniform sampler2D uMap, uNor; uniform vec3 uCol, uGlow, uAmb, uFog, uEye, uUp; uniform vec3 uFwd; uniform vec4 uBeam; uniform vec2 uLens; uniform mat4 uGate[4]; uniform vec4 uGateS[4]; uniform float uDense, uRough, uF0, uMetal, uShine, uT, uOther, uWater, uExpo; uniform samplerCube uEnv0, uEnv1, uEnv2; uniform vec3 uBoxA, uBoxB, uAt0, uAt1, uAt2;
uniform vec4 uLampP[8]; uniform vec3 uLampC[8]; uniform float uPlain;
float hash(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 other(vec3 c){ return max(2.*dot(c, vec3(.30, .55, .15)) - c, vec3(0)); }            /* the colour across the wheel, as bright as before */
vec3 one(samplerCube e, vec3 at, vec3 r, float lod){ vec3 a = (uBoxA - vP)/r, b = (uBoxB - vP)/r, m = max(a, b); float t = max(min(m.x, min(m.y, m.z)), .01); return textureLod(e, vP + r*t - at, lod).rgb; }
vec3 around(vec3 r, float rough){ r += vec3(1e-4); float lod = rough*6.5, z = clamp((uAt0.z - vP.z)/max(uAt0.z - uAt2.z, .01), 0., 1.)*2.; return z < 1. ? mix(one(uEnv0, uAt0, r, lod), one(uEnv1, uAt1, r, lod), z) : mix(one(uEnv1, uAt1, r, lod), one(uEnv2, uAt2, r, lod), z - 1.); }
void main(){
  vec3 eye = uEye; if (uLens.x > 0.) { vec3 q = vP - uEye; float d = dot(q, uFwd); eye += (q - uFwd*d)*uLens.x/(uLens.x + uLens.y*d); }      /* where the ray of this pixel begins: beside the eye when the lens is turned round */
  for (int i = 0; i < 4; i++) { vec4 s = uGateS[i]; if (s.z < .5) continue; vec3 a = (uGate[i]*vec4(eye, 1.)).xyz, b = (uGate[i]*vec4(vP, 1.)).xyz; bool through = false; if (a.z > 0. && b.z < 0.) { vec2 h = abs(mix(a, b, a.z/(a.z - b.z)).xy); through = h.x < s.x && h.y < s.y; } if (s.z > 1.5 ? !through : through) discard; }      /* glasses: 1 hides what stands behind them in the same room, 2 shows a room only through them */
  vec3 v = normalize(eye - vP), n = normalize(vN); if (dot(n, v) < 0.) n = -n; float far = length(eye - vP); vec3 col = uCol*vC, glow = uGlow;
  #if KIND != 10
  glow *= vC;
  #endif
  float a = 1., rough = uRough;
  #ifdef MAP
  vec4 t = texture2D(uMap, vU); col *= t.rgb;
    #ifdef GLOWMAP
    glow *= t.rgb*2.;
    #endif
  #endif
  #ifdef NOR
  { vec3 k = texture2D(uNor, vU).xyz*2. - 1., px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vU), uy = dFdy(vU); vec3 A = cross(py, n), B = cross(n, px), T_ = A*ux.x + B*uy.x, B_ = A*ux.y + B*uy.y; float s = inversesqrt(max(max(dot(T_, T_), dot(B_, B_)), 1e-20)); n = normalize(T_*s*k.x*.8 + B_*s*k.y*.8 + n); }
  #endif
  vec3 e = vL;
  e *= max(.22, 1. + dot(vS.xyz, n) + vS.w*vH);
  if (uPlain > .5) { vec3 c = min(col, vec3(.92))*max(e, uAmb*.2) + glow; gl_FragColor = vec4(min(c, vec3(24.)), 1.); return; }
  float nv = max(dot(n, v), .02); vec3 F0 = mix(vec3(uF0), min(col*1.05, vec3(1.)), uMetal), c = glow;
  #if KIND == 2
  { float s = 0.; vec2 g = vec2(0); vec3 q = vec3(vP.xz*.9, uT*.23); for (int k = 0; k < 3; k++) { float w = vn(q); g += vec2(vn(q + vec3(.1,0,0)) - w, vn(q + vec3(0,.1,0)) - w)*10.*pow(.62, float(k)); q = q*2.1 + 17.; } n = normalize(vec3(-g.x*.02, 1., -g.y*.02)); if (dot(n, v) < 0.) n = -n; nv = max(dot(n, v), .02); float fr = .02 + .98*pow(1. - nv, 5.); c = around(reflect(-v, n), .02)*fr + uAmb*vec3(.12, .62, .62)*.75; a = mix(.36, 1., fr); }
  #elif KIND == 8
  { float tt = uT*vC.r*4.; float w = vn(vec3(vU.x*19., vU.y*1.3 - tt, 3.)), w2 = vn(vec3(vU.x*47., vU.y*2.6 - tt*1.35, 8.)), foam = smoothstep(.56, .92, w*.55 + w2*.55)*.62 + .06, fr = .03 + .97*pow(1. - nv, 5.); c = (vL + uAmb*1.2)*vec3(.86, .95, .97)*foam + around(reflect(-v, normalize(n + vec3(w - .5, 0., w2 - .5)*.3)), .1)*min(fr*1.6, 1.); a = min(foam + fr + .06, 1.); }
  #elif KIND == 10
  { float tt = uT*1.6, n1 = vn(vec3(vU.x*3.2, vU.y*2.1 - tt*1.7, tt*.4)), n2 = vn(vec3(vU.x*7.5, vU.y*4.6 - tt*2.9, 1.)), x = (vU.x - .5)*2. + (n1 - .5)*1.1*vU.y, y = vU.y*1.05 + (n2 - .5)*.35, body = smoothstep(1., .25, abs(x)/max(.95 - y*.85, .02))*smoothstep(1., .55, y + n1*.35)*smoothstep(0., .08, vU.y); c = mix(vec3(1., .20, .025), vec3(1., .74, .34), smoothstep(.25, .95, body))*body*uGlow; a = body*.6; }
  #elif KIND == 1
  { float fr = uF0 + (1. - uF0)*pow(1. - nv, 5.); c = around(reflect(-v, n), .02)*fr; a = clamp(fr + .05, 0., 1.); }
  #elif KIND == 7
  { float fr = .02 + .98*pow(1. - nv, 5.); c = around(reflect(-v, n), .05)*fr + around(refract(-v, n, .75), .05)*.9; }
  #else
  { vec3 Fq = F0 + (max(vec3(1. - rough), F0) - F0)*pow(1. - nv, 5.), sp = vec3(0); float a_ = max(rough*rough, .012);
    for (int i = 0; i < 8; i++) { vec3 q = uLampP[i].xyz - vP; float d2 = dot(q, q) + .02; q /= sqrt(d2); vec3 h = normalize(q + v); float nl = max(dot(n, q), 0.), nh = max(dot(n, h), 0.), w = min(a_ + uLampP[i].w/sqrt(d2)*.5, 1.), dn = nh*nh*(w*w - 1.) + 1.; sp += uLampC[i]*uLampP[i].w*uLampP[i].w/d2*nl*(F0 + (1. - F0)*pow(1. - max(dot(h, v), 0.), 5.))*min(a_*a_/(dn*dn)*.5/mix(2.*nl*nv + 1e-3, nl + nv, a_), 40.); }
    float lit = min(dot(e, vec3(.33))/max(dot(uAmb, vec3(.5)), .02), 1.);
    c += (uMetal > .5 ? col*.25 : col*(1. - Fq.g))*e + min(sp, vec3(16.))*lit*uShine ;
    #if SHINY == 1
    c += min(around(reflect(-v, n), rough), vec3(16.))*Fq*mix(.35, 1., uShine)*clamp(lit + .15, 0., 1.);
    #else
    c += Fq*e*.5;
    #endif
    #if KIND == 4
    c += col*e*.35;
    #endif
  }
  #endif
  if (uWater > -90.) { float dep = (uWater - vP.y); if (dep > .01 && KIND != 2) c *= exp(-dep*vec3(.34, .060, .048)*1.6)*(1. + .8*pow(1. - abs(vn(vec3(vP.xz*1.9 + vP.y, uT*.5)) - .5)*2., 6.)); }
  float f = 1. - exp(-far*uDense); c = mix(c, uFog, f); if (uBeam.w > 0.) { vec3 rd = normalize(vP - eye), q = uBeam.xyz - eye; float b = dot(q, rd), h = sqrt(max(dot(q, q) - b*b, .02)); c += vec3(1., .80, .55)*uBeam.w/h*(atan((far - b)/h) + atan(b/h)); }      /* the air round the lamp */
  if (uLens.y < 0.) c = mix(c, uAmb*3., smoothstep(.70, .97, -far*uLens.y/uLens.x));      /* where the rays of the turned lens meet there is only light */
  if (uOther > .5) c = other(c); c *= uExpo;
  gl_FragColor = vec4(min(c, vec3(60.)), a);
}`;
const FULL = `varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export const DOWN = [FULL, `varying vec2 vU; uniform sampler2D uTex; uniform vec2 uPx; uniform float uFirst; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec3 q = texture2D(uTex, vU + vec2(x, y)*uPx*1.2).rgb; c += min(q, vec3(60.))*float((2 - abs(x))*(2 - abs(y)))/16.; } gl_FragColor = vec4(c, 1.); }`];
export const UP = [FULL, `varying vec2 vU; uniform sampler2D uTex, uLow; uniform vec2 uPx; void main(){ vec3 c = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture2D(uLow, vU + vec2(x, y)*uPx).rgb*float((2 - abs(x))*(2 - abs(y)))/16.; gl_FragColor = vec4(mix(texture2D(uTex, vU).rgb, c, .62), 1.); }`];
export const LAST = [FULL, `varying vec2 vU; uniform sampler2D uTex, uGlowT; uniform float uFade, uTime; uniform vec2 uRes;
vec3 aces(vec3 x){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); x = a*x; vec3 p = x*(x + .0245786) - .000090537, q = x*(.983729*x + .4329510) + .238081; return clamp(b*(p/q), 0., 1.); }
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
void main(){ vec2 c = vU - .5; float r2 = dot(c, c); vec3 h = mix(texture2D(uTex, vU).rgb, texture2D(uGlowT, vU).rgb, .10)*uFade; h *= 1. - r2*.5; vec3 l = pow(aces(h), vec3(1./2.2)); l = mix(l, l*l*(3. - 2.*l), .30); l += (hs(vU*uRes + fract(uTime)*61.) - .5)*.016; gl_FragColor = vec4(l, 1.); }`];
// the glass itself: a little dust, a worn edge, and rings where somebody went through
export const GLASS = [`varying vec2 vU; varying vec3 vP; void main(){ vU = uv; vP = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position, 1.); }`, `varying vec2 vU; uniform vec2 uSize; uniform float uSeed, uRing, uT; uniform vec3 uDust;
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hash(i), hash(i + vec2(1,0)), f.x), mix(hash(i + vec2(0,1)), hash(i + vec2(1,1)), f.x), f.y); }
void main(){ vec2 q = vU*uSize, w = min(q, uSize - q); float ed = min(w.x, w.y), ag = vn(q*7. + uSeed)*.6 + vn(q*24. + uSeed)*.4, fx = smoothstep(.055, 0., ed - .05*ag*ag), du = smoothstep(.45, .9, vn(q*2.5 + uSeed*3.))*.05; float l = length(q - uSize*.5), ring = uRing > 0. ? max(0., sin(l*17. - uRing*9.))*exp(-uRing*1.6)*smoothstep(0., .15, l)*.35 : 0.; gl_FragColor = vec4(uDust*(du*3. + ring*2.) + fx*uDust*.4, clamp(fx*.75 + du + ring, 0., .9)); }`];

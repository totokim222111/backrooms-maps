// shaders of the tomb valley. z is up, metres.
export const K = 24;                                                     // directions of the sky that have a shadow map of their own
const H = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;
`;
export const NOISE = `
uint hu(uint x){ x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16; return x; }
float h1(uvec3 p){ return float(hu(p.x+hu(p.y+hu(p.z))))*2.3283064e-10; }
vec4 h4(uvec3 p){ uint a=hu(p.x+hu(p.y+hu(p.z))); uint b=hu(a+17U), c=hu(b+31U), d=hu(c+57U); return vec4(a,b,c,d)*2.3283064e-10; }
float vn(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*(3.-2.*f); uvec2 u=uvec2(ivec2(i)+65536); float a=h1(uvec3(u,7U)), b=h1(uvec3(u+uvec2(1,0),7U)), c=h1(uvec3(u+uvec2(0,1),7U)), d=h1(uvec3(u+uvec2(1,1),7U)); return mix(mix(a,b,f.x),mix(c,d,f.x),f.y); }
float fb(vec2 p){ return vn(p)*.5+vn(p*2.03+7.1)*.27+vn(p*4.1+3.3)*.15+vn(p*8.3+1.7)*.08; }
`;
export const U = `
uniform mat4 uVP; uniform vec3 uCam; uniform float uT, uSeed, uSub; uniform vec4 uMap; uniform vec2 uMapN; uniform float uClip;
uniform sampler2D uHeight, uCover;
uniform vec4 uMnd[3];
float baseZ(vec2 p){ vec2 u=(p-uMap.xz)/(uMap.yw-uMap.xz); return texture(uHeight,(u*(uMapN-1.)+.5)/uMapN).r; }
const vec2 DR=vec2(-.92050,-.39073);
bool slot(vec2 p){ vec2 d=p-uMnd[2].xy; return uMnd[2].z>0.&&abs(d.x*DR.y-d.y*DR.x)<.53&&dot(d,DR)>4.32; }
float onMound(vec2 p){ if(slot(p)) return 9.; float k=9.; for(int i=0;i<3;i++) k=min(k,distance(p,uMnd[i].xy)/max(uMnd[i].z,.01)); return k; }
float moundZ(vec2 p, vec4 m){ float r=min(distance(p,m.xy),m.z); vec2 q=(p-m.xy)*1.7; return baseZ(m.xy)+.30+m.w*pow(1.-pow(r/m.z,2.15),.48)+.035*sin(q.x+1.)*sin(q.y*1.3+2.)+.02*sin(q.x*2.7)*sin(q.y*2.3); }
float groundZ(vec2 p){ if(slot(p)) return baseZ(p); for(int i=0;i<3;i++) if(distance(p,uMnd[i].xy)<uMnd[i].z) return moundZ(p,uMnd[i]); return baseZ(p); }
vec4 cover(vec2 p){ if(onMound(p)<1.) return vec4(1,0,0,0); vec2 u=(p-uMap.xz)/(uMap.yw-uMap.xz); return texture(uCover,(u*(uMapN-1.)+.5)/uMapN); }
`;
// ---- light: sun or moon, sky seen through 24 shadow maps, the lamp on the camera, a few small lights, haze
export const LIGHT = `
uniform vec3 uSun, uSunC, uSkyT, uSkyH, uSkyG, uBounce; uniform sampler2DShadow uSh0, uSh1; uniform mat4 uSM0, uSM1; uniform sampler2DArrayShadow uSky; uniform mat4 uSkyM[${K}]; uniform vec3 uSkyD[${K}];
uniform vec4 uHaze; uniform float uShaft, uScat; uniform vec2 uRes; uniform int uTap;
uniform vec4 uLamp; uniform vec3 uLampP, uLampD; uniform mat4 uLampM; uniform sampler2DShadow uLampS; uniform vec4 uPt[6]; uniform vec3 uPc[6]; uniform int uPn;
float box(vec3 q){ vec3 a=abs(q-.5); return step(max(a.x,max(a.y,a.z)),.497); }
float sunSeen(vec3 p, vec2 j){ vec3 q=(uSM0*vec4(p,1)).xyz; if(box(q)>.5) return texture(uSh0,vec3(q.xy+j*.0011,q.z-.00012)); q=(uSM1*vec4(p,1)).xyz; if(box(q)>.5) return texture(uSh1,vec3(q.xy+j*.0005,q.z-.0004)); return 1.; }
vec3 skyCol(vec3 d){ float e=max(d.z,0.); vec3 c=mix(uSkyH,uSkyT,1.-exp(-e*3.2)); float g=max(dot(d,uSun),0.); return c+uSkyG*(pow(g,6.)*.35+pow(g,40.)*.9); }
vec3 skyLight(vec3 p, vec3 n, vec4 r, float two, out float open){
  vec3 s=vec3(0.); open=0.; int a=int(h1(uvec3(gl_FragCoord.xy,uint(uSeed)+3U))*float(${K}))+int(uSub)*uTap; float w1=1./float(uTap);
  for(int i=0;i<uTap;i++){ int k=(a+i)%${K}; vec3 d=uSkyD[k]; float c=dot(n,d); c=two>0.?mix(max(c,0.),abs(c)*.75+.12,two):max(c,0.); vec3 q=(uSkyM[k]*vec4(p+d*.10,1)).xyz; float v=box(q)>.5?texture(uSky,vec4(q.xy+(r.zw-.5)*.0016,float(k),q.z-.0009)):.75; open+=v*w1; s+=skyCol(d)*c*v; }
  return s*6.28318*w1; }
vec3 lampLight(vec3 p, vec3 n, float two, vec2 j){ if(uLamp.w<=0.) return vec3(0.); vec3 l=uLampP-p; float d=length(l); l/=d; float c=dot(-l,uLampD); float cone=smoothstep(.70,.965,c); if(cone<=0.) return vec3(0.); vec4 q=uLampM*vec4(p+n*.02*(1.-two),1); vec3 e=q.xyz/q.w; float v=box(e)>.5?texture(uLampS,vec3(e.xy+j*.0016,e.z-.00035)):1.; float nl=dot(n,l); nl=mix(max(nl,0.),abs(nl)*.7+.2,two); return uLamp.rgb*uLamp.w*cone*(.25+.75*pow(c,24.))*nl*v*exp(-d*.03)/(d*d+.35); }
vec3 points(vec3 p, vec3 n, float two){ vec3 s=vec3(0.); for(int i=0;i<uPn;i++){ vec3 l=uPt[i].xyz-p; float d2=dot(l,l), d=sqrt(d2); float f=max(0.,1.-d2/(uPt[i].w*uPt[i].w)); l/=d; float nl=dot(n,l); nl=mix(max(nl*.8+.2,0.),abs(nl)*.6+.3,two); s+=uPc[i]*nl*f*f/(d2+.12); } return s; }
vec3 haze(vec3 c, vec3 p, vec4 r){ vec3 v=p-uCam; float d=length(v); v/=d; float hh=exp(-max(0.,(uCam.z+p.z)*.5-6.)*.012); float a=1.-exp(-d*uHaze.w*hh); float g=dot(v,uSun); float ph=.35+1.5*pow(max(g,0.),5.); float sh=0.; float m=min(d,uShaft); vec3 lamp=vec3(0.);
  for(int i=0;i<3;i++){ float t=m*(float(i)+r[i])/3.; vec3 q=uCam+v*t; sh+=sunSeen(q,r.xy-.5)/3.; if(uLamp.w>0.){ vec3 l=q-uLampP; float dd=length(l); float cc=smoothstep(.72,.97,dot(l/max(dd,.01),uLampD)); lamp+=uLamp.rgb*uLamp.w*cc/(dd*dd+1.2)*m/3.*uHaze.w*uScat; } }
  vec3 f=uHaze.rgb*(.55+.45*sh)+uSunC*ph*sh*.055; return c*(1.-a)+f*a+lamp; }
`;
export const POS = `vec4 r=fract(h4(uvec3(gl_FragCoord.xy,uint(uSeed)))+uSub*vec4(.6180340,.7548777,.5698403,.8191725));`;
const INST = `
layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; layout(location=2) in vec2 aU; layout(location=3) in vec4 aC; layout(location=4) in uvec4 aM; layout(location=5) in vec4 iA; layout(location=6) in vec4 iB;
vec3 place(vec3 p, out mat2 R){ float c=cos(iA.w), s=sin(iA.w); R=mat2(c,s,-s,c); p*=iB.x; p.x+=iB.z*p.z; p.xy=R*p.xy; return p+iA.xyz; }
`;
// ---- a photograph thrown back onto the place it was made from
export const PROJ = `
uniform sampler2DArray uPjT; uniform sampler2DShadow uPjS; uniform mat4 uPjM; uniform vec4 uPj;
float dim(vec3 p){ if(uPj.x<=0.||uPj.y>.5) return 1.; vec2 d=p.xy-vec2(135.6,-295.0); vec2 j=vec2(d.x*.98511-d.y*.17193,d.x*.17193+d.y*.98511); return abs(j.x+4.8)<1.10&&j.y>-1.70&&j.y<1.9?mix(1.,.15,uPj.x):1.; }
vec4 photo(vec3 p, float land){ if(uPj.x<=0.||land>.5&&uPj.y>1.5&&distance(p.xy,uMnd[2].xy)>4.56) return vec4(0.); vec4 q=uPjM*vec4(p,1); if(q.w<=.1) return vec4(0.); vec3 e=q.xyz/q.w; vec2 b=min(e.xy,1.-e.xy); float k=smoothstep(.035,.11,min(b.x,b.y)); float sh=texture(uPjS,vec3(e.xy,e.z-uPj.w*.0009)); if(uPj.y>1.5&&land>.5){ sh=1.; if(e.x>.322&&e.x<.532) e.x=.644-e.x; else if(e.x>=.532&&e.x<.745) e.x=1.49-e.x; } if(abs(uPj.y-1.)<.1&&e.x>.33&&e.x<.70&&e.y>.345&&e.y<.485) k=0.; if(k<=0.) return vec4(0.); k*=sh; vec3 c=texture(uPjT,vec3(e.x,1.-e.y,uPj.y)).rgb; c=min(c,.985); vec3 y=c; for(int i=0;i<3;i++) y=y-(mix(y,y*y*(3.-2.*y),.42)-c)/(.58+.42*6.*y*(1.-y)+.02); y=clamp(y,0.,.985); vec2 d=(e.xy-.5)*vec2(1.5,1.)*.62; return vec4(-log(1.-y)/1.55*uPj.z/(1.-.55*dot(d,d)),k*uPj.x); }
`;
// ---- buildings, stones, trunks
export const SOLIDV = H + NOISE + U + INST + `
out vec3 vP, vN; out vec2 vU; out vec4 vC; flat out uint vM; flat out float vF;
void main(){ mat2 R; vec3 p=place(aP,R); vN=vec3(R*aN.xy,aN.z); vP=p; vU=aU; vC=aC; vM=aM.x; vF=iB.w; gl_Position=uVP*vec4(p,1); }`;
export const SOLIDF = H + NOISE + U + LIGHT + PROJ + `
in vec3 vP, vN; in vec2 vU; in vec4 vC; flat in uint vM; flat in float vF; uniform sampler2DArray uTex, uNrm; uniform vec4 uMat[32]; uniform vec4 uTint[32]; uniform float uDoors, uFire; out vec4 o;
void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; if(vF>0.&&r.w>vF||vF<0.&&r.w<-vF) discard;
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 v=normalize(uCam-vP), a; float rough=.9, spec=.03; vec3 e=vec3(0.);
   vec4 m=uMat[vM], t=uTint[vM]; float layer=m.x; vec2 u=m.y>0.?vU/m.y:vU; vec4 s=texture(uTex,vec3(u,layer)); if(int(layer)==4){ s.rgb=mix(s.rgb,textureLod(uTex,vec3(u,layer),6.).rgb,.42); } a=s.rgb*t.rgb*vC.rgb*2.; vec3 nm=texture(uNrm,vec3(u,layer)).rgb; if(m.y>0.){ float b=dot(texture(uTex,vec3(u*.217+.31,layer)).rgb,vec3(.333)); float mean=dot(textureLod(uTex,vec3(u,layer),9.).rgb,vec3(.333)); a*=mix(1.,clamp(b/max(mean,.01),.5,1.6),.55); }
    vec3 dx=dFdx(vP), dy=dFdy(vP); vec2 ux=dFdx(u), uy=dFdy(u); vec3 T=cross(dy,n)*ux.x+cross(n,dx)*uy.x, B=cross(dy,n)*ux.y+cross(n,dx)*uy.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); vec2 g=(nm.xy-.502)*m.w*1.6; n=normalize(n-(T*g.x+B*g.y)*k*step(1e-9,dot(T,T)));
    rough=clamp(m.z-(nm.z-.5)*.3,.05,1.); if(t.w==1.&&vC.a<.6){ float l=dot(s.rgb,vec3(.33)); float w=smoothstep(.42,.62,l)+.05; e=vec3(1.,.47,.15)*w*uDoors*.42*(.75+.5*fb(vP.xz*.7+vP.y)); } if(t.w==2.) e=vC.rgb*2.*uFire; if(t.w>=3.) spec=.045;
  vec3 ng=normalize(vN)*(gl_FrontFacing?1.:-1.); float damp=smoothstep(.0,.9,vP.z-groundZ(vP.xy)); a*=mix(.72,1.,damp*.7+.3*fb(vP.xy*3.+vP.z*2.)); float open; vec3 P=vP+ng*.035; vec3 L=skyLight(P,n,r,0.,open)*vC.a+uBounce*(.5-.5*n.z*.8)*(.25+.75*open)*vC.a; float nl=max(dot(n,uSun),0.); float sh=nl>0.?sunSeen(P,r.xy-.5):0.; L+=uSunC*nl*sh; L+=lampLight(P,n,0.,r.zw-.5)+points(P,n,0.);
  vec3 h=normalize(v+uSun); float al=rough*rough, nh=max(dot(n,h),0.), dn=nh*nh*(al*al-1.)+1.; float D=min(al*al/(3.1416*dn*dn),40.); float f=pow(1.-max(dot(n,v),0.),5.); vec3 S=uSunC*nl*sh*D*spec*.25*3.14; vec3 rd=reflect(-v,n); S+=skyCol(rd)*(spec+f*.5*(1.-rough))*(1.-rough*.85)*open*vC.a; if(uLamp.w>0.){ vec3 l=normalize(uLampP-P), hh=normalize(v+l); float q=max(dot(n,hh),0.); dn=q*q*(al*al-1.)+1.; S+=lampLight(P,n,0.,r.zw-.5)*min(al*al/(3.1416*dn*dn),30.)*spec*.5; }
  vec3 C=haze((a*L/3.14159+S+e)*dim(vP),vP,r.yzwx); vec4 ph=photo(vP,0.); o=vec4(mix(C,ph.rgb,ph.a),1); }`;
// ---- foliage cards
export const LEAFV = H + NOISE + U + INST + `
uniform float uWind; uniform float uCell; out vec3 vP, vN; out vec2 vU; out vec4 vC; flat out uint vM; flat out float vF; out float vD;
void main(){ mat2 R; vec3 p=place(aP,R); vec3 q=p; float s=aC.x*6.283, w=uWind*(.4+.6*sin(uT*.43+p.x*.05+p.y*.04)); q+=vec3(sin(uT*1.9+s+p.x*.6),cos(uT*1.6+s*1.7+p.y*.6),sin(uT*2.7+s*2.3)*.7)*.022*w*(.3+min(p.z-iA.z,8.)*.16); q.xy+=vec2(.8,.5)*sin(uT*.8+iA.x*.3+iA.y*.2)*.010*w*max(p.z-iA.z,0.);
  vN=vec3(R*aN.xy,aN.z); vP=q; uint l=aM.x&15u, tl=aM.x>>4; float k=floor(fract(iB.y*3.+(aC.x<.72?0.:aC.y*4.)*.25)*4.); vec2 c=vec2(mod(k,2.),floor(k/2.)); vU=tl>0u?aU*float(tl)+floor(aC.xy*4.)*.5:(c+clamp(aU,.012,.988))*.5; vC=aC; vC.g=iB.y; vM=l; vF=iB.w; vD=distance(q,uCam); gl_Position=uVP*vec4(q,1); }`;
export const LEAFF = H + NOISE + U + LIGHT + `
in vec3 vP, vN; in vec2 vU; in vec4 vC; flat in uint vM; flat in float vF; in float vD; uniform sampler2DArray uLeaf; uniform vec3 uLeafC; out vec4 o;
void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; if(vF>0.&&r.w>vF||vF<0.&&r.w<-vF) discard; vec4 s=texture(uLeaf,vec3(vU,float(vM))); float cut=mix(.30,.62,r.x)-.18*smoothstep(8.,70.,vD); if(s.a<cut) discard;
  vec3 a=s.rgb; float g=dot(a,vec3(.35,.5,.15)); float hue=vC.g; if(vM==2u) a=mix(a,mix(vec3(g),a,.8)*mix(vec3(.92,.9,.9),vec3(1.05,1.,.85),fract(hue*7.3)),.8)*.80; else if(vM==3u) { float q=fract(hue*5.1); vec3 k=q<.35?mix(vec3(.62,.50,.40),vec3(.78,.60,.42),q/.35):q<.75?mix(vec3(.78,.60,.42),vec3(.92,.80,.55),(q-.35)/.4):mix(vec3(.60,.66,.40),vec3(.80,.80,.50),(q-.75)/.25); a=mix(vec3(g),a,.55)*k*.80; } else if(vM==4u) a=mix(vec3(g),a,.72)*vec3(.72,.78,.66)*.80; else if(vM==7u) a=mix(vec3(g),a,.6)*vec3(.75,.68,.6)*.8; a*=uLeafC*(.72+.56*vC.b*2.*.5); a*=mix(.8,1.12,vC.r);
  vec3 n=normalize(vN), v=normalize(uCam-vP); float open; vec3 L=skyLight(vP,n,r,.75,open)*mix(.45,1.,vC.a)+uBounce*.45*(.3+.7*open); float nl=dot(n,uSun), sh=sunSeen(vP+uSun*.06,(r.xy-.5)*1.6); float back=pow(max(dot(-v,uSun),0.),4.); vec3 tr=a*vec3(1.25,1.0,.7); L+=uSunC*sh*mix(.35,1.,vC.a)*(max(nl,0.)*.62+.20); vec3 T=tr*uSunC*sh*mix(.4,1.,vC.a)*(.16+.75*back+.25*max(-nl,0.)); L+=lampLight(vP,n,1.,r.zw-.5)+points(vP,n,1.);
  o=vec4(haze((a*L+T)/3.14159,vP,r.yzwx),1); }`;
// ---- the ground near and far
export const GROUNDV = H + NOISE + U + `
layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; uniform int uPatch, uMi; out vec3 vP, vN; const vec2 Q[6]=vec2[6](vec2(0,0),vec2(1,0),vec2(1,1),vec2(0,0),vec2(1,1),vec2(0,1));
void main(){ vP=aP; if(uPatch==1){ int c=gl_VertexID/6; vec2 g=vec2(c%180,c/180)-90.+Q[gl_VertexID%6]; vec2 p=floor((uCam.xy-uMap.xz)/.25)*.25+uMap.xz+g*.25; vP=vec3(p,baseZ(p)); } if(uPatch==3){ int c=gl_VertexID/6; vec2 g=vec2(c%64,c/64)+Q[gl_VertexID%6]; float a=g.x/64.*6.2831853, r=uMnd[uMi].z*sin(min(g.y/18.,1.)*1.5707963)*.9995; vec2 p=uMnd[uMi].xy+r*vec2(cos(a),sin(a)); vP=vec3(p,g.y>18.5?baseZ(p)-.4:moundZ(p,uMnd[uMi])); } vN=aN.xyz; gl_Position=uVP*vec4(vP,1); }`;
export const GROUNDV2 = H + NOISE + U + `
layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; out vec3 vP, vN; void main(){ vP=aP; vN=aN.xyz; gl_Position=uVP*vec4(aP,1); }`;
export const GROUNDF = H + NOISE + U + LIGHT + PROJ + `
in vec3 vP, vN; uniform sampler2DArray uTex, uNrm; uniform float uFar; uniform int uPatch; out vec4 o;
vec3 pick(vec2 p, float layer, float scale, inout vec3 nm){ float k=smoothstep(.35,.65,vn(p*.31+layer*3.)); vec2 u=p/scale, w=(p.yx*vec2(1,-1))/scale*.93+.37; vec3 a=texture(uTex,vec3(u,layer)).rgb, b=texture(uTex,vec3(w,layer)).rgb; vec3 na=texture(uNrm,vec3(u,layer)).rgb, nb=texture(uNrm,vec3(w,layer)).rgb; nm=mix(na,vec3(1.-nb.y,nb.x,nb.z),k); return mix(a,b,k); }
void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; if(uPatch==2){ vec2 q=abs(vP.xy-uCam.xy); if(max(q.x,q.y)<21.8) discard; } if(uPatch==1||uPatch==2){ if(onMound(vP.xy)<.97) discard; } if(uPatch==3&&slot(vP.xy)) discard; vec3 n=normalize(vN), v=normalize(uCam-vP); vec2 p=vP.xy; if(uFar<.5){ float e=.3; n=normalize(vec3(groundZ(p-vec2(e,0))-groundZ(p+vec2(e,0)),groundZ(p-vec2(0,e))-groundZ(p+vec2(0,e)),2.*e)); } vec4 c=uFar>.5?vec4(0,0,1,0):cover(p); vec3 n0,n1,n2,n3; vec3 lawn=pick(p,0.,1.15,n0), dirt=pick(p,1.,1.9,n1), lit=pick(p,2.,1.25,n2), mud=pick(p,3.,1.5,n3); float big=fb(p*.13), mid=fb(p*.7);
  if(uPatch==3){ vec2 q=p-uMnd[0].xy; for(int i=1;i<3;i++) if(distance(p,uMnd[i].xy)<length(q)) q=p-uMnd[i].xy; vec3 nn; vec3 b=pick(vec2(atan(q.y,q.x)*4.4,vP.z*1.15),0.,1.15,nn); float k=1.-smoothstep(.45,.72,n.z); lawn=mix(lawn,b,k); n0=mix(n0,nn,k); } float gl=dot(lit,vec3(.333)); lit=mix(vec3(gl),lit,.62)*vec3(.74,.64,.56)*(.62+.55*mid); lit=mix(lit,mud*1.1,smoothstep(.55,.72,mid)*.45); float dl=dot(lawn,vec3(.333)); lawn=mix(vec3(dl),lawn,.8)*mix(vec3(.80,.76,.66),vec3(1.0,.95,.80),big)*(.72+.5*mid); dirt=dirt*vec3(.80,.76,.72)*(.74+.42*mid); mud*=.8;
  vec4 w=vec4(c.x*(n0.z+.35),c.y*(n1.z+.42),c.z*(n2.z+.35),0.); w=pow(max(w,0.),vec4(3.)); w/=w.x+w.y+w.z+1e-5; vec3 a=lawn*w.x+dirt*w.y+lit*w.z; vec3 nm=n0*w.x+n1*w.y+n2*w.z; a=mix(a,mud*.75,c.w*.8); a*=mix(1.,.55,c.w); if(uFar>.5){ a=mix(vec3(.17,.11,.05),vec3(.10,.10,.045),fb(p*.05))*(.6+.8*mid); nm=vec3(.5); }
  n=normalize(n-vec3((nm.xy-.502)*vec2(1.5),0.)); float open; vec3 P=vP+vec3(0,0,.03); vec3 L=skyLight(P,n,r,0.,open)+uBounce*(.12*open+(.10+.62*smoothstep(.97,.70,normalize(vN).z))*(1.-.6*open)); float nl=max(dot(n,uSun),0.), sh=nl>0.?sunSeen(P,r.xy-.5):0.; if(uFar>.5){ L*=.8; } L+=uSunC*nl*sh+lampLight(P,n,0.,r.zw-.5)+points(P,n,0.);
  vec3 C=haze(a*L/3.14159,vP,r.yzwx); vec4 ph=photo(vP,1.); o=vec4(mix(C,ph.rgb,ph.a),1); }`;
// ---- small things strewn over the ground near the camera: mode 0 fallen leaves, 1 grass tufts, 2 leaves on the water, 3 leaves in the air
export const STREWV = H + NOISE + U + `
layout(location=7) in vec2 aCe; uniform int uMode, uG, uPer; uniform float uC, uWind, uFallT, uFallN; uniform vec4 uSmoke; out vec3 vP, vN; out vec2 vU; out vec4 vC; flat out uint vM; flat out float vF; out float vD;
const vec2 Q[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
mat3 turn(vec3 a){ vec3 s=sin(a), c=cos(a); return mat3(c.z,s.z,0,-s.z,c.z,0,0,0,1)*mat3(1,0,0,0,c.x,s.x,0,-s.x,c.x)*mat3(c.y,0,-s.y,0,1,0,s.y,0,c.y); }
void main(){ int id=gl_InstanceID, v=gl_VertexID; vec2 q; vec3 p; mat3 R; vF=0.; gl_Position=vec4(9,9,9,1); vU=vec2(0); vC=vec4(0); vM=0u; vD=0.; vP=vec3(0); vN=vec3(0,0,1);
  if(uMode==4){ float a=fract(uT*.045+float(id)/90.), k=floor(uT*.045+float(id)/90.); vec4 b=h4(uvec3(id,int(k)+9,5)); vec3 c=uSmoke.xyz+vec3(1.5*a*a*9.+(b.x-.5)*2.6*a,.9*a*a*7.+(b.y-.5)*2.6*a,a*11.-2.5*a*a)+vec3(sin(uT*.7+a*9.)*.35*a,cos(uT*.6+a*8.)*.3*a,0.); vec3 f=normalize(c-uCam), x=normalize(cross(f,vec3(0,0,1))), y=cross(x,f); q=Q[v]; float s=.14+1.9*a; float an=b.z*6.28; vec2 w=mat2(cos(an),sin(an),-sin(an),cos(an))*q; vP=c+(x*q.x+y*q.y)*s; vN=normalize(-f+vec3(0,0,.7)+x*q.x+y*q.y); vM=9u; vU=w; vC=vec4(b.w,a,.5,uSmoke.w*smoothstep(0.,.03,a)*pow(1.-a,1.6)*.62); }
  else if(uMode==3){ vec4 a=h4(uvec3(id,3,11)), b=h4(uvec3(id,5,23));  float sp=.55+.5*b.x; vec3 B=vec3(34.,34.,13.); vec3 w=vec3(.35*uFallT+2.0*sin(uFallT*.23+a.x*6.),.12*uFallT+1.4*cos(uFallT*.19+a.y*5.),-sp*uFallT); w.xy+=vec2(sin(uFallT*(1.1+b.y)+a.x*40.),cos(uFallT*(.9+b.z)+a.y*40.))*.35; p=a.xyz*B+w; vec3 c=vec3(uCam.xy,uCam.z+3.5); p=mod(p-c+B*.5,B)-B*.5+c; if(p.z<groundZ(p.xy)+.03||distance(p,uCam)<.9) return; R=turn(vec3(uFallT*(1.4+2.*b.w)+a.x*20.,uFallT*(1.1+1.7*b.y)+a.y*20.,uFallT*.8+a.z*20.)); q=Q[v]; float s=.034+.022*b.z; vec3 l=vec3(q*s,.35*s*(q.x*q.x-.4)); vP=p+R*l; vN=R*vec3(0,0,1); vM=b.x<.8?0u:1u; float k=floor(b.w*16.); vU=(vec2(mod(k,4.),floor(k/4.))+q*.47+.5)*.25; vC=vec4(b.x,a.x,.5,1.); }
  else { int k=id%uPer; ivec2 ce=ivec2(floor(aCe+.5)); vec4 a=h4(uvec3(ivec3(ce+50000,k*7+uMode*101))), b=h4(uvec3(ivec3(ce+90000,k*13+uMode*57+3))); vec2 P=(vec2(ce)+a.xy)*uC; float R0=uC*float(uG)*.5, d=distance(P,uCam.xy); if(d>R0*.98) return; float grow=1.-smoothstep(R0*.72,R0*.98,d); vec4 cv=cover(P); q=Q[v%6];
    if(uMode==1){ int f=v/6; float om=onMound(P); if(om>.62&&om<1.02) return; float dens=cv.x*(.55+.6*vn(P*1.3)); if(a.z>dens) return; float an=a.w*6.283+float(f)*1.57; vec2 t=vec2(cos(an),sin(an)); float s=(.10+.10*b.x)*grow, h=(.055+.075*b.y*b.y)*grow; float z=groundZ(P); float up=q.y*.5+.5; vP=vec3(P+t*q.x*s,z-.012+up*h)+vec3(vec2(.6,.35)*sin(uT*1.7+P.x*1.1+P.y*.7)*.012*uWind*up,0); vN=normalize(vec3(t.y*.25,-t.x*.25,1.)); vM=5u; float kk=floor(b.z*4.); vU=(vec2(mod(kk,2.),floor(kk/2.))+vec2(q.x*.48+.5,1.-up*.55))*.5; vC=vec4(b.w,a.x,.5,.55+.45*up); }
    else { float dens; float z; if(uMode==0){ dens=cv.z*(.35+.65*vn(P*.8))+cv.y*.22*smoothstep(.35,.8,vn(P*.55+3.))+cv.x*.035+.02; z=groundZ(P); if(cv.w>.95) return; } else { if(z=groundZ(P),z>.0) return; dens=.10+.75*smoothstep(.52,.72,vn(P*.22+9.)); z=${'.352'}; } if(a.z>dens) return; float s=(.032+.03*b.x)*(uMode==2?1.:grow); float tilt=uMode==2?.05:.55; R=turn(vec3((b.y-.5)*tilt*2.,(b.z-.5)*tilt*2.,a.w*6.283)); vec3 l=vec3(q*s,(uMode==2?.08:.45)*s*(q.x*q.x*.8+q.y*q.y*.4-.2)); float e=.6; vec3 gn=normalize(vec3(groundZ(P-vec2(e,0))-groundZ(P+vec2(e,0)),groundZ(P-vec2(0,e))-groundZ(P+vec2(0,e)),2.*e)); vP=vec3(P,z+.012+s*.25*b.w*(uMode==2?.0:1.))+R*l; if(uMode==0) vP.z-=dot((R*l).xy,gn.xy)/gn.z; vN=normalize(R*vec3(0,0,1)+(uMode==0?gn-vec3(0,0,1):vec3(0))); vM=b.y<.52?0u:1u; float kk=floor(b.w*16.); vU=(vec2(mod(kk,4.),floor(kk/4.))+q*.47+.5)*.25; vC=vec4(a.w,a.x,.42,1.); } }
  vD=distance(vP,uCam); gl_Position=uVP*vec4(vP,1); }`;
export const STREWF = H + NOISE + U + LIGHT + `
in vec3 vP, vN; in vec2 vU; in vec4 vC; flat in uint vM; flat in float vF; in float vD; uniform sampler2DArray uLeaf; uniform vec3 uLeafC; out vec4 o;
void main(){ ${POS} if(vM==9u){ float d=length(vU); float al=vC.a*smoothstep(1.,.15,d)*(.35+1.1*fb(vU*2.1+vC.x*17.)); if(r.y>al) discard; float op; vec3 n=normalize(vN); vec3 L=skyLight(vP,n,r.zwxy,.9,op)+uSunC*sunSeen(vP,r.xy-.5)*(.35+.9*pow(max(dot(normalize(vP-uCam),uSun),0.),6.)); o=vec4(haze(vec3(.62,.63,.66)*L/3.14159,vP,r.yzwx),1); return; } vec4 s=texture(uLeaf,vec3(vU,float(vM))); if(s.a<mix(.3,.6,r.x)) discard; vec3 a=s.rgb; float g=dot(a,vec3(.35,.5,.15)); a=vM==5u?mix(vec3(g),a,.75)*vec3(.86,.82,.70)*.92:mix(vec3(g),a,.70)*mix(vec3(.55,.50,.46),vec3(.92,.86,.8),vC.r)*(vM==0u?.86:.72); a*=mix(vec3(1),uLeafC,.6);
  vec3 n=normalize(vN); vec3 v=normalize(uCam-vP); if(vM!=5u&&dot(n,v)<0.) n=-n; float open; vec3 L=skyLight(vP+vec3(0,0,.02),n,r,.5,open)*vC.a+uBounce*(.2*open+.6*(1.-open)); float nl=dot(n,uSun), sh=sunSeen(vP+uSun*.02,r.xy-.5); L+=uSunC*sh*(max(nl,0.)*.85+.1)*vC.a; float back=pow(max(dot(-v,uSun),0.),4.); vec3 T=a*vec3(1.2,1.,.7)*uSunC*sh*(max(-nl,0.)*.5+back*.4); L+=lampLight(vP,n,.6,r.zw-.5)+points(vP,n,.6); o=vec4(haze((a*L+T)/3.14159,vP,r.yzwx),1); }`;
// ---- stone figures: painted pictures that always turn to the camera
export const CARDV = H + `
layout(location=5) in vec4 iA; layout(location=6) in vec4 iB; uniform mat4 uVP; uniform vec3 uFace; out vec3 vP, vN; out vec2 vU; flat out float vL; const vec2 Q[6]=vec2[6](vec2(-1,0),vec2(1,0),vec2(1,1),vec2(-1,0),vec2(1,1),vec2(-1,1));
void main(){ vec2 q=Q[gl_VertexID], d=normalize(iA.xy-uFace.xy), r=vec2(d.y,-d.x); vP=vec3(iA.xy+r*q.x*iB.x,iA.z+q.y*iB.y); vN=vec3(-d*.72+r*q.x*.75,.14+.5*smoothstep(.8,1.,q.y)); vU=vec2(q.x*iB.z*.5+.5,1.-q.y); vL=iA.w; gl_Position=uVP*vec4(vP,1); }`;
export const CARDF = H + NOISE + U + LIGHT + `
in vec3 vP, vN; in vec2 vU; flat in float vL; uniform sampler2DArray uCard; out vec4 o;
void main(){ ${POS} vec4 s=texture(uCard,vec3(vU,vL)); if(s.a<mix(.35,.65,r.x)) discard; vec2 e=vec2(1./512.,0.); float gx=dot(texture(uCard,vec3(vU+e,vL)).rgb-texture(uCard,vec3(vU-e,vL)).rgb,vec3(.33)), gy=dot(texture(uCard,vec3(vU+e.yx,vL)).rgb-texture(uCard,vec3(vU-e.yx,vL)).rgb,vec3(.33)); vec3 n=normalize(vN); vec3 T=normalize(cross(vec3(0,0,1),n)); n=normalize(n-(T*gx-vec3(0,0,1)*gy)*.9); float open; vec3 a=s.rgb*vec3(.92,.90,.86); a*=mix(.62,1.,smoothstep(0.,.35,vP.z-groundZ(vP.xy)));
  vec3 L=skyLight(vP+normalize(vN)*.25,n,r,.3,open)+uBounce*.3; float nl=max(dot(n,uSun),0.); L+=uSunC*nl*sunSeen(vP+normalize(vN)*.3,r.xy-.5)+lampLight(vP+normalize(vN)*.06,n,.15,r.zw-.5)+points(vP,n,.2); o=vec4(haze(a*L/3.14159,vP,r.yzwx),1); }`;
export const CARDD = H + `in vec2 vU; in vec3 vP; flat in float vL; uniform sampler2DArray uCard; void main(){ if(textureLod(uCard,vec3(vU,vL),1.).a<.5) discard; }`;
// ---- apartment blocks
export const TOWERV = H + U + `
layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; layout(location=5) in vec4 iA; layout(location=6) in vec4 iB; out vec3 vP, vN; out vec2 vU; flat out vec3 vS; flat out float vI;
void main(){ float c=cos(iB.w), s=sin(iB.w); mat2 R=mat2(c,s,-s,c); vec3 p=aP*vec3(iB.x,iB.y,iB.z); vU=abs(aN.x)>.5?vec2(p.y*sign(aN.x),p.z):vec2(-p.x*sign(aN.y),p.z); vS=vec3(abs(aN.x),abs(aN.z),iB.x); vI=iA.w; p.xy=R*p.xy; vP=p+iA.xyz; vN=vec3(R*aN.xy,aN.z); gl_Position=uVP*vec4(vP,1); }`;
export const TOWERF = H + NOISE + U + LIGHT + `
in vec3 vP, vN; in vec2 vU; flat in vec3 vS; flat in float vI; uniform sampler2DArray uTex; uniform float uLit; uniform vec4 uOne; uniform float uTowerK; out vec4 o;
void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; vec3 n=normalize(vN), v=normalize(uCam-vP), a; vec3 e=vec3(0.); float gl=0.; if(vS.y>.5) a=vec3(.3); else if(vS.x>.5){ a=vec3(.52,.50,.46)*(.85+.2*fb(vU*.3)); float st=vU.y/2.9; if(abs(fract(vU.x*.35)-.5)<.16&&fract(st)>.35&&fract(st)<.72){ a=vec3(.05); gl=.6; } a=mix(a,vec3(.42,.30,.24),step(abs(vU.x),1.1)*.7); }
  else { vec2 c=vec2(vU.x/15.,vU.y/23.2); a=texture(uTex,vec3(c.x,-c.y,14.)).rgb*.92; vec2 w=vec2(floor(vU.x/7.5),floor(vU.y/2.9)); float l=dot(a,vec3(.333)); gl=1.-smoothstep(.10,.22,l); vec4 q=h4(uvec3(ivec3(w+500.,int(vI)*31))); float on=step(q.x,uLit); if(uOne.w!=0.&&int(vI)==int(uOne.x)) on=max(on,(int(w.x)==int(uOne.y)&&int(w.y)==int(uOne.z)&&n.y*uOne.w>0.)?1.8:0.); e=mix(vec3(1.,.72,.40),vec3(.85,.95,1.),step(.7,q.y))*on*gl*(.35+.5*q.z)*uTowerK; }
  float open; vec3 L=skyLight(vP+n*.3,n,r,0.,open); if(distance(vP.xy,uCam.xy)>120.) L=(uSkyT*.5+uSkyH*.6)*3.14159*.5*(.7+.3*n.z)+uBounce*.3; float nl=max(dot(n,uSun),0.); L+=uSunC*nl; vec3 rd=reflect(-v,n); rd.z=abs(rd.z); float f=.04+.6*pow(1.-max(dot(n,v),0.),4.); vec3 S=skyCol(rd)*gl*f*1.2; o=vec4(haze(a*L/3.14159+S+e,vP,r.yzwx),1); }`;
// ---- pond
export const WATERFS = H + NOISE + U + LIGHT + `
in vec3 vP, vN; uniform sampler2D uRefl; uniform mat4 uRVP; uniform float uWind; out vec4 o;
void main(){ ${POS} vec3 v=normalize(uCam-vP); vec2 p=vP.xy; vec2 g=vec2(0.); for(int i=0;i<5;i++){ float f=float(i); vec2 d=vec2(cos(f*2.3+.4),sin(f*2.3+.4)); float k=1.6*pow(1.75,f); g+=d*cos(dot(p,d)*k+uT*(.5+.32*f)+f*1.9+3.*vn(p*.3+f))*.010*pow(.82,f); } g*=.35+1.1*uWind*vn(p*.12+uT*.04); vec3 n=normalize(vec3(-g,1.)); float f=.02+.98*pow(1.-max(dot(n,v),0.),5.); vec4 q=uRVP*vec4(vP,1); vec2 u=q.xy/q.w*.5+.5; u+=g*vec2(1.1,2.2)*min(1.,6./(length(uCam-vP)+2.))+g*.35; vec3 R=textureLod(uRefl,clamp(u,.002,.998),0.).rgb; float open; vec3 L=skyLight(vP+vec3(0,0,.1),vec3(0,0,1),r,0.,open); float sh=sunSeen(vP+vec3(0,0,.05),r.xy-.5); L+=uSunC*uSun.z*sh; vec3 body=vec3(.030,.034,.018)*L/3.14159*(.7+.6*fb(p*.2)); body+=vec3(.05,.045,.03)*lampLight(vP,vec3(0,0,1),0.,r.zw-.5)/3.14159; o=vec4(haze(mix(body,R,clamp(f*1.05,0.,1.)),vP,r.yzwx),1); }`;
// ---- sky
export const FULLV = H + `out vec2 vU; void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; vU=p; gl_Position=vec4(p*2.-1.,1.,1.); }`;
export const SKYF = H + NOISE + U + LIGHT + `
in vec2 vU; uniform mat3 uRay; uniform float uCloud, uStars; out vec4 o;
void main(){ ${POS} vec3 d=normalize(uRay*vec3(vU*2.-1.,1.)); vec3 c=skyCol(d); if(d.z>.01){ vec2 q=d.xy/(d.z+.18)*1.4+uT*.002; float f=fb(q*1.3)*.6+fb(q*3.1+4.)*.4; float k=smoothstep(.46,.78,f)*uCloud*smoothstep(.0,.25,d.z); c=mix(c,mix(uSkyH*1.05,uSkyH*1.35+uSunC*.05,smoothstep(.4,.9,f)),k*.75); } if(uStars>0.&&d.z>0.){ vec3 g=floor(d*260.); vec4 h=h4(uvec3(ivec3(g)+1000)); c+=vec3(.8,.9,1.)*step(.9965,h.x)*uStars*h.y*smoothstep(.05,.4,d.z); } float m=dot(d,uSun); c+=uSunC*smoothstep(.99985,.99996,m)*3.; float hz=1.-exp(-uHaze.w*900.*exp(-max(d.z,0.)*9.)); c=mix(c,uHaze.rgb+uSunC*pow(max(m,0.),5.)*.06,hz*.7); o=vec4(c,1); }`;
// ---- depth first: the same cut-outs as in the real pass, no light
export const PRES = H + NOISE + U + `flat in float vF; in vec3 vP; void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; if(vF>0.&&r.w>vF||vF<0.&&r.w<-vF) discard; }`;
export const PREL = H + NOISE + U + `in vec3 vP; in vec2 vU; flat in uint vM; flat in float vF; in float vD; uniform sampler2DArray uLeaf; void main(){ ${POS} if(uClip>-90.&&vP.z<uClip) discard; if(vF>0.&&r.w>vF||vF<0.&&r.w<-vF) discard; float cut=mix(.30,.62,r.x)-.18*smoothstep(8.,70.,vD); if(texture(uLeaf,vec3(vU,float(vM))).a<cut) discard; }`;
export const PREG = H + NOISE + U + `in vec3 vP; uniform int uPatch; void main(){ if(uClip>-90.&&vP.z<uClip) discard; if(uPatch==2){ vec2 q=abs(vP.xy-uCam.xy); if(max(q.x,q.y)<21.8) discard; } if(uPatch==1||uPatch==2){ if(onMound(vP.xy)<.97) discard; } if(uPatch==3&&slot(vP.xy)) discard; }`;
export const PRET = H + NOISE + U + `in vec2 vU; flat in uint vM; uniform sampler2DArray uLeaf; void main(){ ${POS} if(texture(uLeaf,vec3(vU,float(vM))).a<mix(.3,.6,r.x)) discard; }`;
// ---- shadow passes
export const DEPTHF = H + NOISE + `in vec3 vP; in vec2 vU; flat in uint vM; flat in float vF; void main(){ }`;
export const DEPTHL = H + NOISE + `in vec3 vP; in vec2 vU; flat in uint vM; flat in float vF; uniform sampler2DArray uLeaf; void main(){ if(textureLod(uLeaf,vec3(vU,float(vM)),2.).a<.42) discard; }`;
export const DEPTHT = H + NOISE + U + `in vec3 vP; uniform int uPatch; void main(){ if(uPatch==3&&slot(vP.xy)) discard; }`;
// ---- picture: add up, glow, camcorder
export const COPYF = H + `in vec2 vU; uniform sampler2D t; uniform float k; out vec4 o; void main(){ vec3 c=min(texture(t,vU).rgb,vec3(60.)); o=vec4(c*k,1); }`;
export const DOWNF = H + `in vec2 vU; uniform sampler2D t; uniform float k; out vec4 o; void main(){ vec2 s=1./vec2(textureSize(t,0)); vec3 c=vec3(0.); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) c+=texture(t,vU+vec2(x,y)*s*1.5).rgb*(x==0?2.:1.)*(y==0?2.:1.); c/=16.; if(k>0.) c=max(c-k,0.); o=vec4(c,1); }`;
export const UPF = H + `in vec2 vU; uniform sampler2D t, b; uniform float k; out vec4 o; void main(){ vec2 s=1./vec2(textureSize(b,0)); vec3 c=vec3(0.); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) c+=texture(b,vU+vec2(x,y)*s).rgb*(x==0?2.:1.)*(y==0?2.:1.); o=vec4(texture(t,vU).rgb+c/16.*k,1); }`;
export const TONEF = H + NOISE + `
in vec2 vU; uniform sampler2D t, b; uniform float uE, uSat, uGlow, uFade; uniform vec3 uWB; out vec4 o;
vec3 film(vec3 x){ x=max(x,0.); x=x*(1.+x*.012)/(1.+x*.0); vec3 c=1.-exp(-x*1.55); c=mix(c,c*c*(3.-2.*c),.42); return c; }
void main(){ vec2 q=vU-.5; float r2=dot(q*vec2(1.,.5625),q*vec2(1.,.5625)); vec2 u=.5+q*(1.-.035+.11*r2); vec3 c; c.r=texture(t,.5+(u-.5)*1.0012).r; c.g=texture(t,u).g; c.b=texture(t,.5+(u-.5)*.9988).b; c+=texture(b,u).rgb*uGlow; c*=uE*uWB*(1.-.75*r2); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,uSat); c=film(c)*uFade; o=vec4(pow(c,vec3(1./2.2)),1); }`;
export const TAPEF = H + NOISE + `
in vec2 vU; uniform sampler2D t; uniform float uN, uGrain, uSoft, uTear; uniform vec2 uOut; out vec4 o; const mat3 Y=mat3(.299,-.169,.5,.587,-.331,-.419,.114,.5,-.081);
vec3 yc(vec2 u){ return Y*texture(t,u).rgb; }
void main(){ vec2 s=1./uOut; vec2 u=vU; float row=floor(vU.y*uOut.y/3.); u.x+=(h1(uvec3(uint(row),uint(uN),5U))-.5)*s.x*(.5+uTear*120.*step(.86,h1(uvec3(uint(row/9.),uint(uN),9U)))); float k=uSoft; vec3 c0=yc(u); float y=c0.x*.42+(yc(u+vec2(s.x*k,0)).x+yc(u-vec2(s.x*k,0)).x)*.19+(yc(u+vec2(0,s.y*k)).x+yc(u-vec2(0,s.y*k)).x)*.10; float wide=(yc(u+vec2(s.x*k*3.2,0)).x+yc(u-vec2(s.x*k*3.2,0)).x+yc(u+vec2(0,s.y*k*2.6)).x+yc(u-vec2(0,s.y*k*2.6)).x)*.25; y+=(y-wide)*.42; vec2 ch=vec2(0.); float w=0.; for(int i=-4;i<=4;i++){ float g=exp(-float(i*i)*.11); ch+=yc(u+vec2(float(i)*s.x*2.1+s.x*1.5,s.y*.5)).yz*g; w+=g; } ch/=w;
  uvec3 p=uvec3(gl_FragCoord.xy/1.5,uint(uN)); float n=(h1(p)+h1(p+uvec3(0,0,77))-1.); float n2=(h1(uvec3(gl_FragCoord.xy/3.,uint(uN)+7U))-.5); y+=(n*.55+n2*.6)*uGrain*(.35+1.1*(1.-y)*.8); ch+=(vec2(h1(uvec3(gl_FragCoord.xy/5.,uint(uN)+31U)),h1(uvec3(gl_FragCoord.xy/5.,uint(uN)+53U)))-.5)*uGrain*.5; ch=clamp(ch,-.42,.42); y=mix(.022,.985,clamp(y,0.,1.)); vec3 c=vec3(y+1.402*ch.y,y-.344*ch.x-.714*ch.y,y+1.772*ch.x); o=vec4(clamp(c,0.,1.),1); }`;

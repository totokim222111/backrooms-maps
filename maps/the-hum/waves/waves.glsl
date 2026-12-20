// What can be heard is real: the same rule as waves.js, for a fragment shader.
//   vec4 ring; float real = heard(worldPosition, ring);
//   color = mix(drawn, photographed, real) + ring.rgb;
// Fill the uniforms with waves.uniforms(). Units are those of your world.
const int WAVES = 24;
uniform vec4 uEa[WAVES];   // xyz place of the sound, w radius of the front now
uniform vec4 uEb[WAVES];   // x reach, y length that stays real behind the front, z length of the fade, w brightness of the ring
uniform vec4 uEc[WAVES];   // rgb colour, w how real it makes things
uniform int uNE;           // how many of them are in use

float heard(vec3 p, out vec4 ring) {
  float real = 0.; ring = vec4(0.);
  for (int i = 0; i < WAVES; i++) {
    if (i >= uNE) break;
    float d = distance(p, uEa[i].xyz), x = uEa[i].w - d, reach = 1. - smoothstep(.6, 1., d / uEb[i].x);
    if (x > 0.) real = max(real, uEc[i].w * reach * (1. - smoothstep(uEb[i].y, uEb[i].y + uEb[i].z, x)));
    float front = uEb[i].w * reach * exp(-x * x / .0032); ring += vec4(uEc[i].rgb * front, front);
  }
  return real;
}

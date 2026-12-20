"""python game/viewer_shaders.py <viewer/sixth-floor/shaders.js>    the film's shaders turned to glTF axes and stripped of the film's people"""
import pathlib, sys
RT = pathlib.Path(__file__).resolve().parent.parent; s = (RT / 'web/shaders.js').read_text(encoding='utf8')
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
def cut(a, b):
    """from a up to (not with) b"""
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + s[j:]
sub('// Surfaces, light, air, water and people of The Sixth Floor.', '// Surfaces, light, air and water of The Sixth Floor, as in the film, in glTF axes (y up on floor 1).\n// Written by source/game/viewer_shaders.py from the film\'s own shaders.')
sub(' uniform vec4 uCA[26], uCB[26], uFig[2];', ''); cut('float capOcc(', 'vec3 envAt('); sub(' * bodies(vP, ng)', '')
sub('if (p.y > 128.2) return 1.;', 'if (p.z < -128.2) return 1.;', 3)
sub('(128. - p.y) / max(uSunD.y, .05)', '(p.z + 128.) / max(-uSunD.z, .05)'); sub('cross(uSunD, vec3(0., 0., 1.))', 'cross(uSunD, vec3(0., 1., 0.))')
sub('e = d.z; vec3 z = mix', 'e = d.y; vec3 z = mix'); sub('vec2 q = d.xz / max(d.y, .05);', 'vec2 q = d.xy / max(-d.z, .05);')
sub('vUp = normalize(vec3(iA.z, iB.z, iC.z));', 'vUp = normalize(vec3(iA.y, iB.y, iC.y));')
sub('vec3 up = normalize(vec3(iA.z, iB.z, iC.z)), fw = -normalize(vec3(iA.y, iB.y, iC.y));', 'vec3 up = normalize(vec3(iA.y, iB.y, iC.y)), fw = normalize(vec3(iA.z, iB.z, iC.z));')
sub('.xyz * 2. - 1.; tn.xy *= uMa[m].w;', '.xyz * 2. - 1.; tn.y = -tn.y; tn.xy *= uMa[m].w;')
cut('// ------------------------------------------------------------------ somebody', '// ------------------------------------------------------------------ full screen')
sub("  copy: F(`uniform sampler2D t; void main(){ O = vec4(texture(t, u).rgb, 1.); }`),\n", '')
# this frame blended with the ones before it, so that a handful of samples per pixel looks like many
taa = """  taa: F(`uniform sampler2D t, h, z; uniform mat4 inv, old; uniform vec3 cam; uniform vec2 px; uniform float ev, keep;
vec3 k(vec3 c){ return c / (1. + dot(c, vec3(.21, .72, .07)) * ev); } vec3 w(vec3 c){ return c / max(1. - dot(c, vec3(.21, .72, .07)) * ev, 1e-3); }
void main(){ vec3 c = k(texture(t, u).rgb), a = c, b = c * c; float d = textureLod(z, u, 0.).r; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (i != 0 || j != 0) { vec2 q = u + vec2(i, j) * px; vec3 s = k(texture(t, q).rgb); a += s; b += s * s; d = max(d, textureLod(z, q, 0.).r); }
  a /= 9.; b = sqrt(max(b / 9. - a * a, 0.)); vec4 p = inv * vec4(u * 2. - 1., max(d, 1e-6), 1.); vec4 o = old * vec4(p.xyz / p.w, 1.); vec2 v = o.xy / o.w * .5 + .5; float ok = keep * step(0., o.w) * step(0., min(min(v.x, v.y), min(1. - v.x, 1. - v.y))); vec3 e = k(texture(h, v).rgb); vec3 r = e - a, m = abs(r) / max(b * 1.5, vec3(2e-3)); float f = max(m.x, max(m.y, m.z)); e = f > 1. ? a + r / f : e; float move = length((v - u) / px); O = vec4(min(w(mix(c, e, ok * mix(.94, .86, clamp(move / 12., 0., 1.)))), vec3(400.)), 1.); }`),
"""
sub("  add: F(`", taa + "  add: F(`"); sub("  add: F(`uniform sampler2D t; uniform float k; void main(){ O = vec4(min(texture(t, u).rgb, vec3(240.)) * k, 1.); }`),\n", '')
assert 'uCA' not in s and 'FIG' not in s
out = pathlib.Path(sys.argv[1]); out.write_text(s, encoding='utf8', newline='\n'); print(out, len(s))

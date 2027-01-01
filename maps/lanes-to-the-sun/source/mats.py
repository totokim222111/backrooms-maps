"""mats.py: every surface. kind (gl/path.comp), three numbers | colour, rough | metal, light, f0, relief"""
import numpy as np
M = {}; NAMES = []
def m(n, kind, col=(.5, .5, .5), rough=.7, metal=0., light=0., f0=.04, bump=0., p=(0, 0, 0)): M[n] = [kind, *p, *col, rough, metal, light, f0, bump]; NAMES.append(n)
# pictures of surfaces: layer in tex/surf_c.npy and surf_n.npy
SURF = ['wall', 'carpet', 'ceil', 'brick', 'wood', 'rug', 'plaid', 'wool', 'twill', 'curtain', 'stone', 'knit']
T = lambda n, layer, s, c=(1, 1, 1), r=.7, b=1., **k: m(n, 18, c, r, bump=b, p=(SURF.index(layer), s, 0), **k)
T('wall', 'wall', 1.2, (.95, .90, .80), .75); T('ceil', 'ceil', .6, (.92, 1.02, 1.36), .9); T('wood', 'wood', 1.4, (1, 1, 1), .38); T('woodd', 'wood', 1.4, (.42, .36, .32), .34); T('brick', 'brick', 1.6, (1, 1, 1), .85); T('cloth', 'twill', .5, (1, 1, 1), .9); T('knit', 'knit', .6, (1, 1, 1), .9); T('curtain', 'curtain', 1., (1, 1, 1), .85); T('plaid', 'plaid', .9, (1, 1, 1), .9)
m('lane', 20, (1., 1., 1.), .6); m('stone', 21, (.022, .023, .026), .30, f0=.045)
m('trim', 0, (.42, .33, .17), .35); m('grid', 0, (.50, .47, .40), .5); m('white', 2, (.72, .72, .70), .5); m('plaster', 2, (.62, .60, .55), .85); m('tilew', 14, (.78, .80, .79), .16, p=(.15, .004, .06), bump=.01); m('tileb', 14, (.10, .28, .36), .16, p=(.15, .004, .10), bump=.01)
m('plain', 0, (1, 1, 1), .5); m('matt', 0, (1, 1, 1), .85); m('gloss', 0, (1, 1, 1), .10); m('metal', 0, (1, 1, 1), .25, 1., f0=.6); m('steel', 0, (.55, .56, .57), .26, 1., f0=.6); m('brass', 0, (.72, .52, .25), .24, 1., f0=.6); m('black', 0, (.015, .015, .017), .35)
m('china', 0, (.80, .79, .75), .06, f0=.05); m('tea', 0, (.115, .032, .008), .03, f0=.03); m('glass', 3, (.93, .96, .95), .02)
m('panel', 4, (1., .92, .70), light=9.); m('paneld', 2, (.55, .52, .42), .6); m('shade', 4, (1., .66, .33), light=6.); m('bulb', 4, (1., .72, .42), light=30.); m('winw', 4, (1., .50, .17), light=2.6); m('tvs', 4, (.45, .66, 1.), light=3.); m('orb', 4, (1., .62, .30), light=9.); m('hot', 4, (1., .25, .06), light=6.)
m('steam', 22, (.95, .95, .95), .9); m('face', 23, (.86, .83, .74), .5, p=(0, 1., 0)); m('leaf', 0, (.09, .16, .05), .5); m('void', 0, (.0, .0, .0), .9)
ASSET = ['sofa', 'armchair', 'tv', 'sofa_grey', 'mailbox', 'hydrant', 'umbrella', 'car_wagon', 'suitcase']
for i, n in enumerate(ASSET): m('a_' + n, 13, (.7071, .7071, .7071), .5, p=(i, 0, 0))
mid = lambda n: n if isinstance(n, (int, np.integer)) else NAMES.index(n)

"""light.py: what shines, and how much, at a second of the film. groups: 0 1 2 the tubes along the way (far, middle, near), 3 the others, 4 cord on the carpet, 5 fire, 6 7 tree, 8 television, 9 window, 10 candles, garland and lamp, 11 embers"""
import json, numpy as np
SP = json.load(open('data/spots.json')) if __import__('os').path.exists('data/spots.json') else {}
FIRE = dict(P=SP.get('fire', (0, 5.3, .4)), S=(.17, .06, .09), C=(5.2, 2.05, .52), a=SP.get('fbox', [(-.36, 5.13, .2)])[0], b=SP.get('fbox', [0, (.36, 5.46, .96)])[-1], k=1.)
def n1(t, s): i = int(np.floor(t)); f = t - i; f = f * f * (3 - 2 * f); h = lambda q: np.random.default_rng((q * 7919 + s * 104729) & 0xffffffff).random(); return h(i) * (1 - f) + h(i + 1) * f
def flick(t): return float(.80 + .22 * n1(t * 2.3, 1) + .20 * (n1(t * 6.1, 2) - .5) + .10 * (n1(t * 13., 3) - .5))
def fire(t, k=1.): q = flick(t) * k; d = dict(FIRE); d['P'] = [FIRE['P'][0] + .05 * (n1(t * 3.1, 5) - .5), FIRE['P'][1] + .02 * (n1(t * 2.7, 6) - .5), FIRE['P'][2] + .05 * (n1(t * 3.7, 7) - .5)]; d['k'] = q; return d
def groups(t, tubes=(1, 1, 1, 1), cord=1., tree=1., tv=(0, 0, 0), window=1., warm=1., f=None):
    f = flick(t) if f is None else f; a, b = .5 + .5 * np.sin(t * 1.05), .5 - .5 * np.sin(t * 1.05); G = np.zeros((12, 3)); G[:4] = np.array(tubes)[:, None]; G[4] = cord; G[5] = f; G[6] = tree * (.45 + .75 * a); G[7] = tree * (.45 + .75 * b); G[8] = tv; G[9] = window; G[10] = warm * (.97 + .06 * n1(t * 5, 9)); G[11] = .75 + .4 * n1(t * 1.7, 4); return G

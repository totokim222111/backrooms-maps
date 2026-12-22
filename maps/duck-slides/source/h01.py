"""python h01.py    the small pool (h0) and the same pool four times as large (h1)"""
import sys; from scene import *
DECK = .11; W0, W1, Y0, Y1, ZC = -5.0, 3.0, -1.6, 12.6, 2.95; SK = dict(x0=-1.9, x1=1.9, y0=3.2, y1=9.2, z=3.75); STEP = .075; BLUE = (.10, .30, .62, 0)
# lines of the slides. A: blue, out of h0 at its far end. T: the toy (quarter size in h0, ours in h1). I: the little yellow inlet in the right wall
A_, As = Q.curve([(.55, 8.3, .36), (.62, 9.6, .36), (.95, 11.2, .37), (1.9, 12.9, .34), (3.6, 14.4, .1), (5.8, 15.2, -.5), (8.4, 15.0, -1.5), (10.8, 14.0, -2.7), (12.6, 12.2, -3.9), (13.6, 9.6, -5.1), (13.4, 6.8, -6.2), (12.0, 4.4, -7.2)], .12)
T4, T4s = Q.curve([(-50, 2.0, 12.0), (-46.5, 6.5, 10.8), (-42.0, 10.0, 9.5), (-36.5, 13.0, 8.3), (-31., 15.0, 7.2), (-26., 17.2, 6.0), (-21.5, 18.4, 4.2), (-17.2, 18.2, 2.35), (-14.2, 18.0, 1.55), (-11.2, 18.0, 1.36)], .2)       # in the measures of h1
I4, I4s = Q.curve([(11.7, 30.0, .42), (13.2, 30.05, .40), (15.6, 30.6, .30), (18.4, 32.0, -.1), (21, 34.4, -.9), (22.8, 37.6, -2.1), (23.4, 41.4, -3.6), (22.6, 45.2, -5.2), (20.6, 48.4, -6.8)], .2)
def room(h, k):
    """k: 1 or 4. everything is built once and grown"""
    st = STEP; G = []; T = lambda m: turn(m, s=k) if k != 1 else m; FULL = Y1 - Y0
    b = inner((-3, .0, -1.25), (3, Y1, DECK - .03), 'tile', st, '+z +x +y'); G += [tint(m, (.80, .93, .95)) for m in b]
    right = plane((3, Y0, -1.25), (0, 0, ZC + 1.25), (0, FULL, 0), 'tile', st); far = plane((W0, Y1, -1.25), (W1 - W0, 0, 0), (0, 0, ZC + 1.25), 'tile', st); left = plane((W0, Y0, DECK), (0, FULL, 0), (0, 0, ZC - DECK), 'tile', st); near = plane((W0, Y0, -1.25), (0, 0, ZC + 1.25), (W1 - W0, 0, 0), 'tile', st)
    for m in (right, far): z = m['P'][:, 2]; m['C'] = np.where((z < .02)[:, None], np.uint8([204, 237, 242, 0]), m['C']).astype(np.uint8)
    right = cut(right, I4 / 4, .255); far = cut(far, A_, .93); left = cut(left, T4 / 4, .25); G += [right, far, left, near]
    G += [cut(plane((2.996, Y0, .0), (0, 0, .15), (0, FULL, 0), 'tile', st, BLUE), I4 / 4, .27), cut(plane((W0, Y1 - .004, .0), (W1 - W0, 0, 0), (0, 0, .15), 'tile', st, BLUE), A_, .95), plane((-2.996, 0, -.075), (0, Y1, 0), (0, 0, .15), 'tile', st, BLUE), plane((-3, .004, -.075), (0, 0, .15), (6, 0, 0), 'tile', st, BLUE)]
    for x in (-2, -1, 0, 1, 2): G.append(plane((x - .13, .5, -1.246), (.26, 0, 0), (0, Y1 - 1.2, 0), 'tile', st, (.12, .34, .62, 0)))           # lane lines
    G += [plane((W0, Y0, DECK), (-3.0 - W0 - .02, 0, 0), (0, FULL, 0), 'deck', st, (1, 1, 1, .75)), plane((-3.02, Y0, DECK), (6.02, 0, 0), (0, -Y0 - .02, 0), 'deck', st, (1, 1, 1, .75))]
    G += [rbox((-3.32, -.02, DECK - .05), (-2.965, Y1, DECK + .018), 'plastic', .016, .1, 3, (.93, .94, .92, 0), '-z'), rbox((-3.3, -.32, DECK - .05), (3.0, .035, DECK + .018), 'plastic', .016, .1, 3, (.93, .94, .92, 0), '-z')]
    for lo, hi in (((W0, Y0), (SK['x0'], Y1)), ((SK['x1'], Y0), (W1, Y1)), ((SK['x0'], Y0), (SK['x1'], SK['y0'])), ((SK['x0'], SK['y1']), (SK['x1'], Y1))): G.append(plane((lo[0], lo[1], ZC), (0, hi[1] - lo[1], 0), (hi[0] - lo[0], 0, 0), 'plaster', st))
    G += inner((SK['x0'], SK['y0'], ZC - .001), (SK['x1'], SK['y1'], SK['z'] + .06), 'plaster', st, '-z +z')
    e = .05; G += [rbox((SK['x0'] - e, SK['y0'] - e, ZC - .03), (SK['x0'] + .012, SK['y1'] + e, ZC + .01), 'plastic', .008, .2, 2), rbox((SK['x1'] - .012, SK['y0'] - e, ZC - .03), (SK['x1'] + e, SK['y1'] + e, ZC + .01), 'plastic', .008, .2, 2), rbox((SK['x0'], SK['y0'] - e, ZC - .03), (SK['x1'], SK['y0'] + .012, ZC + .01), 'plastic', .008, .2, 2), rbox((SK['x0'], SK['y1'] - .012, ZC - .03), (SK['x1'], SK['y1'] + e, ZC + .01), 'plastic', .008, .2, 2)]
    G += [rbox((x - .03, SK['y0'], SK['z'] - .10), (x + .03, SK['y1'], SK['z'] - .012), 'plastic', .01, .2, 2) for x in np.linspace(SK['x0'], SK['x1'], 5)] + [rbox((SK['x0'], y - .03, SK['z'] - .095), (SK['x1'], y + .03, SK['z'] - .012), 'plastic', .01, .2, 2) for y in np.linspace(SK['y0'], SK['y1'], 6)]
    glass = lamp(plane((SK['x0'], SK['y0'], SK['z']), (0, SK['y1'] - SK['y0'], 0), (SK['x1'] - SK['x0'], 0, 0), 'emit', .3), (.90, .97, 1.), 1.)
    lad = Q.ladder(1.0); L = Q.lounger(); G += [turn(lad, (-3.0, 2.6, DECK), np.pi), turn(L, (-4.15, 1.2, DECK), np.pi / 2 + .08), turn(L, (-4.2, 8.6, DECK), np.pi / 2 - .05), turn(L, (-4.1, 11.1, DECK), np.pi / 2 + .22), turn(Q.buoy(), (W0, 3.35, 1.55))]
    G += [turn(Q.plate(.34, 0), (3.0, 5.35, .62), np.pi), turn(Q.plate(.34, 1), (W0, 6.75, 1.62)), turn(Q.plate(.30, 0), (W0, 10.0, 1.60)), turn(Q.plate(.30, 3), (-.75, Y1, 1.15), -np.pi / 2)]
    for y in np.arange(Y0 + .3, Y1 - .6, 1.0): G.append(turn(Q.grate(.96, .20, DECK + .006), (-3.56, y, 0)))
    G += [tube(bend([(W0 + .07, Y0, 2.72), (W0 + .07, Y1, 2.72)], 2), .035, 'plastic', 12), collar((3.0, 7.5, .105), (-1, 0, 0), .222, .055, .022, COL['yellow'], 'gel')]
    h.add('room', [T(m) for m in G], chunk=4. * k if k > 1 else 0); h.add('glass', T(glass), em=0, k=5.2, noshade=True)
def lights(h, k, sun=9.0):
    h.lamp('g0', 'AREA', ((SK['x0'] + SK['x1']) / 2 * k, (SK['y0'] + SK['y1']) / 2 * k, (SK['z'] - .11) * k), 5.2, (.88, .96, 1.), (3.7 * k, 5.9 * k)); h.par['sun'] = dict(dir=unit(vec(.84, .20, .52)).tolist(), e=[sun * 1.0, sun * .93, sun * .80], at=[-1. * k, 6.2 * k, .8 * k], half=7.4 * k, deep=10. * k, soft=.0022, air=.22)
    for y in (2.6, 5.4, 8.0, 10.8):
        for x, s in ((-3., 1), (3., -1)):
            p = (x * k, y * k, -.62 * k); h.lamp('g1', 'SPOT', ((x + s * .07) * k, y * k, -.62 * k), 1.1 * k * k, (.62, .95, 1.), aim=(s, 0, 0), r=.09 * k, cone=2.7); c = lamp(turn(lathe([(.095, 0), (.085, .015), (.07, .032), (.004, .035)], 'emit', 24), ry=s * np.pi / 2), (.75, .97, 1.), 1.); h.add('poollamp', turn(c, p, s=k), em=1, k=14.); h.add('ring', turn(turn(lathe([(.13, 0), (.13, .018), (.10, .03), (.095, .01)], 'steel', 28), ry=s * np.pi / 2), p, s=k))
    h.pool((-3.02 * k, -.02 * k, -1.3 * k), (3.02 * k, (Y1 + .02) * k, 0)); h.air((W0 * k, Y0 * k, -1.2 * k), (W1 * k, Y1 * k, ZC * k), .5 * k)
def h0():
    h = Hall('h0', 1., age=.35); room(h, 1); lights(h, 1); slide(h, 'blue', A_, As, 'blue', link=[4.75, 1., 5., 24.]); F = Q.frames(T4, bank=.3); h.add('toy', [turn(m, s=.25) for m in Q.pipe(T4[100:], T4s[100:], tuple(f[100:] for f in F), .86, COL['blue'], 1., caps=(False, True))])
    [h.add('toy', turn(q, s=.25)) for i in (150, 185, 215) if i < len(T4) and (q := Q.rest(T4, F, i, .86, DECK * 4)) is not None]; h.add('inlet', [turn(m, s=.25) for m in Q.pipe(I4, I4s, Q.frames(I4), .86, COL['yellow'], 1., caps=(False, False))])
    ducky(h, (.1, 2.57, .237), .10, -np.pi / 2, dyn=1, scum=.15); myraft(h); h.add('toyraft', turn(Q.raft(), s=.25), base=mat4(rotz(0), (-2.4, 4.5, 0)), move='toyraft', dyn=1); h.write()
def h1():
    h = Hall('h1', 4., age=.5, fog=[.0022, 1., 2.5, 900.]); h.scale(4.); h.par['water'] = dict(loss=[.16, .024, .019], back=[.0024, .016, .0175], lamp=.40, caus=[1.5, 1., .5, .85], wave=[1., 1., .020, 2.6]); room(h, 4); lights(h, 4)
    F = slide(h, 'toy', T4, T4s, 'blue', F=Q.frames(T4, bank=.3), caps=(False, True), link=[34.2, -1., 5., 28.]); [h.add('toy', q) for i in (150, 185, 215) if (q := Q.rest(T4, F, i, .86, DECK * 4)) is not None]; slide(h, 'inlet', I4, I4s, 'yellow', caps=(False, False), link=[.6, 1., 5., 27.])
    slide(h, 'blue', A_ * 4, As * 4, 'blue', k=4., r=3.44); ducky(h, (2., 24., 0), .41, -np.pi / 2, dyn=1, scum=.3, dust=.1); myraft(h); lid(h, I4); h.write()
if __name__ == '__main__': [globals()[n]() for n in (sys.argv[1:] or ['h0', 'h1'])]

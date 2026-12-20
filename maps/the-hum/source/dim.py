"""Every measure of The Hum, in metres, z up.
The hall is an endless office.  A door in one of its partitions opens on a corridor that cannot be there, the corridor ends in a room with a window, and the
window looks into a hollow folded out of the same halls, where the same room hangs a second time.  Its door leads back into the hall."""
import numpy as np
H = 2.7; CELL = .6; BASE = .11                                                  # ceiling, ceiling tile, skirting
HALL = dict(x0=-31.2, x1=31.2, y0=-13.2, y1=58.8); LAMP = (.6, 1.2); LX, LY = 3.6, 4.8                                                # lamps: .6 across, 1.2 along y
lamp_x = [round(-28.8 + LX * i, 3) for i in range(17)]; lamp_y = [round(-10.8 + LY * j, 3) for j in range(15)]                         # centres
DOOR = dict(x=2.4, y=15.6, w=.92, h=2.06, t=.3)                                  # the drawn door, in the south face of a partition of thickness t
DOOR2 = dict(x=0., y=-13.2, w=1.2, h=2.16)                                       # open doorway in the south wall of the hall
CORR = dict(x=2.4, y0=15.9, y1=59.1, w=2.4, pitch=3.6)                           # corridor behind the door
ROOM = dict(w=6., d=6., h=3., t=.12); ROOM_Y = 59.4                              # room C: local x -3..3, y 0..6. doorway in y = 0, window in y = 6
WIN = dict(x0=-2.2, x1=2.2, z0=.52, z1=2.46); RDOOR = dict(w=1.2, h=2.16)
GAP = 46.                                                                        # between the two windows while the hollow is open
SLAB = dict(w=28.8, d=14.4)                                                      # one leaf of the hollow
# partitions of the hall: x0, x1, y0, y1 (full height boxes)
def partitions(seed=5):
    g = np.random.default_rng(seed); P = [(-2.7, -2.4, -12.0, -3.0), (-.9, 6.3, DOOR['y'], DOOR['y'] + DOOR['t'])]                         # the wall beside the first picture, the wall with the door
    P += [(6.6, 9.6, 2.4, 2.7), (-9.6, -5.4, 4.8, 5.1), (9.3, 9.6, 2.7, 7.5), (-13.2, -9.6, 12.3, 12.6), (-6.3, -6.0, 12.0, 18.0), (12.0, 18.0, 13.2, 13.5), (9.6, 9.9, 18.0, 24.0)]
    keep = lambda b: not (b[1] > -2.2 and b[0] < 5.4 and b[3] > -13 and b[2] < 15.2)                                                       # the way I take stays open
    tries = 0
    while len(P) < 92 and tries < 6000:
        tries += 1; L = float(g.choice([2.4, 3., 3.6, 4.8, 6., 7.2], p=[.2, .2, .2, .2, .12, .08])); t = float(g.choice([.3, .3, .6, 1.2], p=[.5, .2, .2, .1])); x = round(g.uniform(-30, 27) / .6) * .6; y = round(g.uniform(-12, 56) / .6) * .6; b = (x, x + L, y, y + t) if g.random() < .55 else (x, x + t, y, y + L)
        if b[1] > 30.6 or b[3] > 58.2 or not keep(b): continue
        m = 1.5
        if any(b[0] < q[1] + m and b[1] > q[0] - m and b[2] < q[3] + m and b[3] > q[2] - m for q in P): continue
        if any(b[0] < cx + 1.2 and b[1] > cx - 1.2 and b[2] < cy + 1.2 and b[3] > cy - 1.2 for cx, cy in columns()): continue
        if b[0] < -1.0 and b[1] > -5.6 and b[3] > 0: continue                                                                              # one long view stays, down to the far wall
        P.append(b)
    return [tuple(round(float(v), 3) for v in b) for b in P]
def columns(): return [(x, y) for x in (-25.8, -18.6, -11.4, -4.2, 3.0, 10.2, 17.4, 24.6) for y in (-5.4, 1.8, 9.0, 21.0, 28.2, 35.4, 42.6, 49.8) if not (x == 3.0 and y in (9.0,))]
COL = .6

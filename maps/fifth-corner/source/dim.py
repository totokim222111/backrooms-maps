"""Every measure of The Fifth Corner, in metres, z up.
Four corridors and a hall form one loop.  A goes east, B south (it turns about its own axis), C is the hall that folds over, D goes north through the
two-coloured room back to the start of A.  E is the same corner and the same first steps of A, found changed: it stands Z_E metres higher in the file."""
import numpy as np
C = H = 3.0; WT = .20                                            # corridors are square in section, so that any side can be the floor
A = dict(x0=0., x1=18., y=0.)                                     # corridor A; corner 4 is the cell before x0, corner 1 the cell after x1
B = dict(x=19.5, y0=-1.5, y1=-25.5, t0=-4.5, t1=-22.5, z=1.5)    # corridor B; twists between t0 and t1 about the line (x, z)
HALL = dict(x0=-21., x1=39., y0=-25.5, y1=-109.5)                # no ceiling
FOLD = dict(y=-37.5, R=13., arc=np.pi * 13.)                      # the hall bends upward south of this line
D = dict(x=-1.5, y0=-25.5, y1=-1.5, r0=-22.5, r1=-4.5, ym=-13.5, hx=4.5)   # corridor D with the room r0..r1, the glass at ym, half width of the room
DRUM = dict(x=-1.5, y=-13.5, r=1.28, arc=104.)
Z_E = 40.; OPEN = (6., 9.); STUB = 4.7                           # the fifth corner: opening in the north wall of A, length of the stub behind it
PATCH = dict(x=7.5, z=1.42, w=1.5, h=1.5)                         # wallpaper that gives way, north wall of A
TILE = dict(x=4.2, y=-.6)                                        # the ceiling tile that falls in E (centre)
LAMP = (.6, 1.2)                                                  # width across, length along
PITCH = 12.                                                       # lattice: three families of endless corridors
def a_cells(): return [(A['x0'] + 1.5 + 3 * i) for i in range(6)]
def b_cells(): return [(B['y0'] - 1.5 - 3 * i) for i in range(8)]
def maze(seed=7):
    """floor plan of the hall on the 3 m grid: wall segments ((x0, y0), (x1, y1)), lamps (x, y, on)"""
    g = np.random.default_rng(seed); nx, ny = 20, 28; V = np.zeros((nx + 1, ny), bool); U = np.zeros((nx, ny + 1), bool)               # V: walls along y at grid line i; U: walls along x at grid line j (j counts south)
    def split(i0, i1, j0, j1, d=0):
        w, h = i1 - i0, j1 - j0
        if max(w, h) <= 2 or min(w, h) < 2 or (max(w, h) <= 4 and g.random() < .30) or d > 9: return
        if w > h or (w == h and g.random() < .5):
            k = int(np.clip(round(g.normal((i0 + i1) / 2, w * .16)), i0 + 1, i1 - 1)); V[k, j0:j1] = True
            for _ in range(1 + (h > 6) + (h > 14)): a = int(g.integers(j0, j1)); V[k, a:a + 1 + int(h > 8)] = False
            split(i0, k, j0, j1, d + 1); split(k, i1, j0, j1, d + 1)
        else:
            k = int(np.clip(round(g.normal((j0 + j1) / 2, h * .16)), j0 + 1, j1 - 1)); U[i0:i1, k] = True
            for _ in range(1 + (w > 6) + (w > 14)): a = int(g.integers(i0, i1)); U[a:a + 1 + int(w > 8), k] = False
            split(i0, i1, j0, k, d + 1); split(i0, i1, k, j1, d + 1)
    split(0, nx, 2, ny)
    gx = lambda x: int(round((x - HALL['x0']) / 3)); lane = (gx(12), gx(18))                                                            # an open street to the south, so that the far end can be seen before it lifts
    V[:, :2] = False; U[:, :2] = False; U[lane[0]:lane[1], 2:9] = False; V[lane[0] + 1:lane[1], 2:9] = False; U[:, 2] &= g.random(nx) < .55; U[lane[0]:lane[1], 2] = False
    i = gx(18); U[i, 2] = True; V[gx(-3), 0] = True; V[gx(-3), 1] = True; U[gx(-3):gx(0), 2] = False; V[gx(21), 0:2] = True; V[gx(21), 1] = False
    for a in (gx(0), gx(6)): V[a, 2:4] = V[a, 2:4] & (g.random(2) < .5)
    segs = []
    for a in range(nx + 1):
        j = 0
        while j < ny:
            if V[a, j]:
                k = j
                while k < ny and V[a, k]: k += 1
                x = HALL['x0'] + 3 * a; segs.append(((x, HALL['y0'] - 3 * j), (x, HALL['y0'] - 3 * k))); j = k
            else: j += 1
    for b in range(ny + 1):
        i = 0
        while i < nx:
            if U[i, b]:
                k = i
                while k < nx and U[k, b]: k += 1
                y = HALL['y0'] - 3 * b; segs.append(((HALL['x0'] + 3 * i, y), (HALL['x0'] + 3 * k, y))); i = k
            else: i += 1
    lamps = []
    for a in range(nx):
        for b in range(ny):
            if (a + b) % 2: continue
            x, y = HALL['x0'] + 3 * a + 1.5, HALL['y0'] - 3 * b - 1.5; on = g.random() > .10 and np.hypot(a - 4, b - 17) > 2.3 and np.hypot(a - 15, b - 24) > 2.; near = b < 8 and lane[0] - 1 <= a <= lane[1]; lamps.append((x, y, bool(on or near)))
    return segs, lamps

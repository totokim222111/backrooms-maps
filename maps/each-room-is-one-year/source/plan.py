"""plan.py : the law and the walk. No Blender needed.
A year lived at age n is 1/n of the life so far: the room of that year is 105/n metres long, and the walk is 1.5 m/s from the first step to the last. 1990 is age five, 2027 is the first year of somebody new (n = 1)."""
import math, bisect, os
SHORT = os.environ.get('LY_SHORT') == '1'; SFX = '_short' if SHORT else ''          # the Short: every door is five years, no cut-open house at the start, upright picture
FPS, V, OPEN = 24, 1.5, 0. if SHORT else 5.0                       # frames, walking speed, seconds of the cut-open house before the walk
Y0, BORN, NEW = 1990, 1985, 2027
YEARS = [1996, 2001, 2006, 2011, 2016, 2021, 2026, 2027] if SHORT else list(range(Y0, NEW + 1)); NEXT = dict(zip(YEARS, YEARS[1:])); age = lambda y: 1 if y == NEW else y - BORN; L = {y: 105 / age(y) for y in YEARS}
START = {}; s = 0.
for y in YEARS: START[y] = s; s += L[y]
END_WALK = START[NEW] + 1.5 * (12.9 if SHORT else 63.)                 # the film stops here, about ten metres before the next (closed) door
T_DOOR = {y: OPEN + START[y] / V for y in YEARS}; TOTAL = OPEN + END_WALK / V
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
sm5 = lambda a, b, x: (lambda t: t ** 3 * (10 - 15 * t + 6 * t * t))(min(1, max(0, (x - a) / (b - a))))
def lerp(K, x):
    """smooth curve through (x, value) pairs (monotone cubic)"""
    X = [k[0] for k in K]; Y = [k[1] for k in K]
    if x <= X[0]: return Y[0]
    if x >= X[-1]: return Y[-1]
    i = bisect.bisect_right(X, x) - 1; d = lambda j: (Y[j + 1] - Y[j]) / (X[j + 1] - X[j]); n = len(X)
    def m(j):
        if j in (0, n - 1): return 0.
        a, b = d(j - 1), d(j); return 0. if a * b <= 0 else 2 * a * b / (a + b)
    h = X[i + 1] - X[i]; t = (x - X[i]) / h; return (2*t**3 - 3*t*t + 1) * Y[i] + (t**3 - 2*t*t + t) * h * m(i) + (3*t*t - 2*t**3) * Y[i + 1] + (t**3 - t*t) * h * m(i + 1)
HEIGHT = {1990: 1.09, 1991: 1.15, 1992: 1.21, 1993: 1.27, 1994: 1.33, 1995: 1.385, 1996: 1.44, 1997: 1.50, 1998: 1.565, 1999: 1.63, 2000: 1.685, 2001: 1.72, 2002: 1.74, 2003: 1.75}   # pencil marks: how tall at that New Year
NEWMARK = .50
def eye(t):
    a = lerp([(OPEN + START[y] / V, h - .09) for y, h in {**HEIGHT, 2006: 1.75}.items() if y in START], t); k = sm5(T_DOOR[NEW] - 2.7, T_DOOR[NEW] + .7, t); return a * (1 - k) + .56 * k
def room(t): return YEARS[max(0, bisect.bisect_right([T_DOOR[y] for y in YEARS], t) - 1)]
_t = lambda y, f=0., s=0.: T_DOOR[y] + f * L[y] / V + s
# where the eyes go: degrees, + = right (sofa side), - = left (window side)
if not SHORT:
    YAW = [(OPEN, 9), (OPEN + 2.6, 13), (OPEN + 6.0, -17), (OPEN + 9.2, -13), (OPEN + 11.6, 3), (_t(1991), 0), (_t(1991, .3), 12), (_t(1991, .62), -11), (_t(1991, .93), 2), (_t(1992, .35), -15), (_t(1992, .8), 4), (_t(1993, .4), 13), (_t(1993, .9), 0), (_t(1994, .28), 15), (_t(1994, .5), 13), (_t(1994, .95), 0), (_t(1995, .5), -12), (_t(1995, .97), 3), (_t(1996, .5), 10), (_t(1997, 0), 1), (_t(1997, .5), -9), (_t(1998, .2), 2), (_t(1999, .3), 8), (_t(2000, .3), 0), (_t(2001, .5), -7), (_t(2003, 0), 3), (_t(2005, 0), 6), (_t(2007, 0), -5), (_t(2010, 0), 2), (_t(2014, 0), -4), (_t(2018, 0), 1), (_t(2022, 0), 0), (_t(2027, 0, -2.4), 0), (_t(2027, 0, -.9), 9), (_t(2027, 0, .3), 3), (_t(2027, 0, 5.), 0), (_t(2027, 0, 11.), -20), (_t(2027, 0, 18.), -16), (_t(2027, 0, 25.), 12), (_t(2027, 0, 32.), 15), (_t(2027, 0, 38.), 0), (_t(2027, 0, 41.5), -8), (_t(2027, 0, 45.8), 8), (_t(2027, 0, 48.6), 13), (_t(2027, 0, 54.5), 0), (_t(2027, 0, 64.), 0)]
    PITCH = [(OPEN, 1.5), (OPEN + 5, 0), (_t(1991), -1.), (_t(1994, .28), -5), (_t(1994, .55), -5), (_t(1995), -1), (_t(2003), -1.5), (_t(2025), -2), (_t(2027, 0, -.9), -9), (_t(2027, 0, .5), -4), (_t(2027, 0, 5.), 5.), (_t(2027, 0, 14.), 7), (_t(2027, 0, 26.), 3), (_t(2027, 0, 40.), 6), (_t(2027, 0, 45.8), -9), (_t(2027, 0, 48.4), -13), (_t(2027, 0, 54.5), 4.5), (_t(2027, 0, 64.), 5)]
else:
    YAW = [(0, 4), (1.4, 8), (3.4, -9), (5.4, 1), (_t(2001), 0), (_t(2001, .45), 6), (_t(2006), 0), (_t(2006, .5), -4), (_t(2011), 0), (_t(2026), 0), (_t(2027), 0), (_t(2027, 0, 3.), -7), (_t(2027, 0, 7.), 6), (_t(2027, 0, 13.), 3)]
    PITCH = [(0, -3), (_t(2001), -3), (_t(2026), -3), (_t(2027, 0, -.9), -9), (_t(2027, 0, .6), -4), (_t(2027, 0, 5), 3), (_t(2027, 0, 13), 5)]
STEP = .75                                        # one foot every .75 m = two steps a second
def view(t):
    """x, y, z, yaw(+right), pitch(+up), roll"""
    y = V * (t - OPEN); p = math.pi * y / STEP; soft = 1 - .45 * sm(_t(2027), _t(2027, 0, 6), t); on = sm(OPEN, OPEN + 1.2, t)
    x = .022 * math.sin(p) * soft * on; z = eye(t) + (.012 * math.cos(2 * p) - .004) * soft * on
    return x, y + .35, z, lerp(YAW, t) + .28 * math.sin(p + .7) * soft * on, lerp(PITCH, t) + .16 * math.sin(2 * p + 1.1) * soft * on, .22 * math.sin(p + .3) * soft * on
def people(y): return {**{1990: 7, 1991: 7, 1992: 7, 1993: 6, 1994: 6, 1995: 6, 1996: 5, 1997: 5, 1998: 5, 1999: 4, 2000: 4, 2001: 4, 2002: 4, 2003: 3, 2004: 3, 2005: 3, 2006: 3}, **{q: 2 for q in range(2007, 2016)}}.get(y, 1)
steps = lambda: [OPEN + STEP * (k + .5) / V for k in range(int(END_WALK / STEP))]
if __name__ == '__main__':
    print('total', round(TOTAL, 2), 's', round(TOTAL * FPS), 'frames, walk', round(END_WALK, 1), 'm')
    for y in YEARS: print(y, 'n', age(y), 'L %.2f' % L[y], 'sec %.2f' % (L[y] / V), 'door at %.2f' % T_DOOR[y], 'eye %.2f' % eye(T_DOOR[y] + .1), 'people', people(y))
    v = [view(i / FPS) for i in range(int(OPEN * FPS), int(TOTAL * FPS))]; w = [abs(b[3] - a[3]) * FPS for a, b in zip(v, v[1:])]; q = [abs(b[4] - a[4]) * FPS for a, b in zip(v, v[1:])]; print('fastest turn', round(max(w), 1), 'deg/s at', round(OPEN + w.index(max(w)) / FPS, 1), ' pitch', round(max(q), 1), 'at', round(OPEN + q.index(max(q)) / FPS, 1))

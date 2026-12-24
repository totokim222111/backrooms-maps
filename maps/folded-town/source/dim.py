"""dim.py: the sheet of the town, its creases, and where every piece is at any second.
Folds: 1 the right half stands up (crease x = 0), 2 its upper part comes over (crease 48 m up), 3..7 the road ahead folds (creases across the road). 8 = all of them open again.
Every leg n of the way has its own frame: s forward, x to the right, h up. The space overhead on leg n is G[n]; it halves at every crease by itself, because the crease in the upper sheet lies G[n] before the one in the lower sheet."""
import numpy as np
BX = 48.                                                   # from one street's dashed line to the next
G = [48., 24., 12., 6., 3., 2.7]                          # space overhead
L = [80., 140., 74., 46., 40., 60.]                       # length of the legs of the lower sheet
S = [0, 1, 1, -1, 1, 0]                                   # crease before leg n: 1 the road ahead goes up, -1 it goes over the brink, 0 it simply goes on
START = 12.
sm = lambda x: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(np.clip(x, 0, 1))
def ramp(t, a, b): return float(sm((t - a) / (b - a)))
T_FOLD = {2: (10., 46.), 3: (52., 78.), 4: (0., 0.), 5: (0., 0.), 6: (0., 0.), 7: (0., 0.)}   # filled by story.py; (0, 0) means: found folded
def frames(A):
    """A: angle of the creases 3..7 in degrees, 0..90 (before leg 1..5) -> for every leg a 4x4 (s, x, h, 1) -> world (x, y, z) and for the upper sheet its s range"""
    p, th, out = np.zeros(2), 0., []
    for n in range(len(L)):
        if n: p = p + L[n - 1] * np.array([np.cos(th), np.sin(th)]); th += S[n] * np.radians(A[n - 1])
        d = np.array([np.cos(th), np.sin(th)]); u = np.array([-d[1], d[0]]); M = np.eye(4); M[:3, 0] = (0, *d); M[:3, 1] = (1, 0, 0); M[:3, 2] = (0, *u); M[:3, 3] = (0, *p); out.append(M)
    return out
def upper(A):
    """the upper sheet: for every leg a 4x4 of its own (s along, x, h pointing DOWN to us is -h): origin at its crease; and its length"""
    F = frames(A); out = []; Q = F[0][:3, 3] + F[0][:3, 2] * G[0]; s0 = 0.
    for n in range(len(L)):
        if n: Q = Q + F[n - 1][:3, 0] * ln
        a = 0. if n == 0 else S[n] * G[n - 1]              # where its crease is on leg n once folded
        b = L[n] - (S[n + 1] * G[n + 1] if n + 1 < len(L) else 0.); ln = b - a; M = np.eye(4); M[:3, 0] = F[n][:3, 0]; M[:3, 1] = F[n][:3, 1]; M[:3, 2] = F[n][:3, 2]; M[:3, 3] = Q; out.append((M, ln))
    return out
if __name__ == '__main__':
    A = [90] * 5; F = frames(A); U = upper(A)
    for n in range(len(L)):
        M, ln = U[n]; k = np.linalg.inv(F[n]) @ np.r_[M[:3, 3], 1]; print('leg', n, 'dir', np.round(F[n][1:3, 0], 2), 'up', np.round(F[n][1:3, 2], 2), 'from', np.round(F[n][1:3, 3], 1), '| upper sheet starts s %.1f h %.1f length %.1f' % (k[0], k[2], ln))
    # lower and upper sheet as thick slabs in the (y, z) plane while everything moves: do they cut each other?
    def seg(A):
        s = []
        for n, M in enumerate(frames(A)): a = M[1:3, 3]; s.append(('F%d' % n, a, a + M[1:3, 0] * L[n], M[1:3, 2]))
        for n, (M, ln) in enumerate(upper(A)): a = M[1:3, 3]; s.append(('C%d' % n, a, a + M[1:3, 0] * ln, -M[1:3, 2]))
        return s
    def cut(a, b, c, d):
        r, q = b - a, d - c; k = r[0] * q[1] - r[1] * q[0]
        if abs(k) < 1e-9: return False
        t = ((c - a)[0] * q[1] - (c - a)[1] * q[0]) / k; w = ((c - a)[0] * r[1] - (c - a)[1] * r[0]) / k; return .001 < t < .999 and .001 < w < .999
    bad = {}
    for name, P in (('one after another', [[90 * min(max(k / 40 - i, 0), 1) for i in range(5)] for k in range(201)]), ('all open together', [[90 * (1 - k / 100)] * 5 for k in range(101)])):
        for k, A in enumerate(P):
            s = seg(A)
            for i in range(len(s)):
                for j in range(i + 1, len(s)):
                    if cut(s[i][1], s[i][2], s[j][1], s[j][2]): bad.setdefault((name, s[i][0], s[j][0]), []).append(k)
    print({k: (v[0], v[-1]) for k, v in bad.items()} or 'no sheet cuts another one')

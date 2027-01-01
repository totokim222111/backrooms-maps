"""sim.py [room ...]: rigid things on wet tiles, room by room -> data/sim_<room>.npz (place and turn 60 times a second, splashes, knocks, rubbing). Room frame; the pull points downhill. Real friction, water that carries."""
import numpy as np, sys, time, numba as nb
from dim import *; import things
HZ, SUB = 60, 40; DT = 1 / HZ / SUB; G = 9.81
# kind: points, mass, half sizes (for the inertia), friction of the feet, volume in litres that floats, radius of the ball round it for pushing each other
def spec(kind, r=.17):
    if kind == 'sign': return things.pts_sign(), .9, (.15, .12, .30), .10, 3.2, .16
    if kind == 'chair': return things.pts_chair(), 3.6, (.26, .36, .45), .16, 11., .30
    if kind == 'lounger': return things.pts_lounger(), 6.5, (.33, .90, .30), .16, 22., .42
    if kind == 'buoy': a = np.arange(8) * np.pi / 4; return np.concatenate([np.stack([np.cos(a) * .27, np.sin(a) * .27, 0 * a + z], 1) for z in (-.055, .055)]), 1.4, (.30, .30, .06), .2, 9., .28
    return np.zeros((1, 3)), .16 + 4. * r ** 3, (r * .8,) * 3, .45, 4188. * r ** 3, r
@nb.njit(cache=True, fastmath=True)
def qrot(q, v): w, x, y, z = q; tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]); return np.array((v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx))
@nb.njit(cache=True, fastmath=True)
def run(P, np_, Q, V, O, T0, m, I, mu, vol, rad, sph, fr, boxes, solid, g, up, lev, steps, sub, dt, t0, push):
    n = len(P); out = np.zeros((steps, n, 7), np.float32); slide = np.zeros((steps, n), np.float32); knock = np.zeros((steps, n), np.float32); wet = np.zeros((steps, n), np.float32); F = np.zeros((n, 3)); M = np.zeros((n, 3))
    for s in range(steps):
        t = t0 + s / 60.
        for u in range(sub):
            tt = t + u * dt; F[:] = 0; M[:] = 0
            for i in range(n):
                if tt < T0[i]: continue
                for k in range(3): F[i, k] += m[i] * g[k]
                kn = m[i] * 9.81 / (.0025 if not sph[i] else .004) / (1. if sph[i] else 2.5); cn = 2 * .32 * np.sqrt(kn * m[i]) if not sph[i] else 2 * .22 * np.sqrt(kn * m[i]); np1 = np_[i]
                for j in range(np1):
                    rr = qrot(Q[i], fr[i, j]); p = P[i] + rr; R = rad[i] if sph[i] else 0.; v = np.array((V[i, 0] + O[i, 1] * rr[2] - O[i, 2] * rr[1], V[i, 1] + O[i, 2] * rr[0] - O[i, 0] * rr[2], V[i, 2] + O[i, 0] * rr[1] - O[i, 1] * rr[0]))
                    best = 1e9; d0 = 0.; d1 = 0.; d2 = 0.                                       # nearest place inside the room
                    for b in range(len(boxes)):
                        a0 = min(max(p[0], boxes[b, 0] + R), boxes[b, 3] - R) - p[0]; a1 = min(max(p[1], boxes[b, 1] + R), boxes[b, 4] - R) - p[1]; a2 = min(max(p[2], boxes[b, 2] + R), boxes[b, 5] - R) - p[2]; q = a0 * a0 + a1 * a1 + a2 * a2
                        if q < best: best = q; d0 = a0; d1 = a1; d2 = a2
                    for b in range(len(solid)):
                        e0 = min(p[0] - solid[b, 0] + R, solid[b, 3] + R - p[0]); e1 = min(p[1] - solid[b, 1] + R, solid[b, 4] + R - p[1]); e2 = min(p[2] - solid[b, 2] + R, solid[b, 5] + R - p[2]); e = min(e0, min(e1, e2))
                        if e > 0:
                            if e == e0: d0 += e if p[0] > (solid[b, 0] + solid[b, 3]) / 2 else -e
                            elif e == e1: d1 += e if p[1] > (solid[b, 1] + solid[b, 4]) / 2 else -e
                            else: d2 += e if p[2] > (solid[b, 2] + solid[b, 5]) / 2 else -e
                    d = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
                    if d > 1e-7:
                        n0, n1, n2 = d0 / d, d1 / d, d2 / d; c = np.array((rr[0] - n0 * R, rr[1] - n1 * R, rr[2] - n2 * R)); vc = np.array((V[i, 0] + O[i, 1] * c[2] - O[i, 2] * c[1], V[i, 1] + O[i, 2] * c[0] - O[i, 0] * c[2], V[i, 2] + O[i, 0] * c[1] - O[i, 1] * c[0])); vn = vc[0] * n0 + vc[1] * n1 + vc[2] * n2; fn = max(kn * min(d, .02) - cn * vn, 0.); a0 = vc[0] - vn * n0; a1 = vc[1] - vn * n1; a2 = vc[2] - vn * n2; vt = np.sqrt(a0 * a0 + a1 * a1 + a2 * a2) + 1e-9
                        ft = min(mu[i] * fn, 60. * m[i] * vt); f = np.array((fn * n0 - ft * a0 / vt, fn * n1 - ft * a1 / vt, fn * n2 - ft * a2 / vt)); F[i] += f; M[i, 0] += c[1] * f[2] - c[2] * f[1]; M[i, 1] += c[2] * f[0] - c[0] * f[2]; M[i, 2] += c[0] * f[1] - c[1] * f[0]
                        if fn > 0: slide[s, i] = max(slide[s, i], vt if not sph[i] else 0.); knock[s, i] = max(knock[s, i], -vn)
                    h = lev - (p[0] * up[0] + p[1] * up[1] + p[2] * up[2]); hh = R if sph[i] else .05; sb = min(max((h + hh) / (2 * hh), 0.), 1.)       # water
                    if sb > 0:
                        w = vol[i] / np1 * 9.81 * sb; cd = (3.2 * m[i] / np1 + (30. * R * R if sph[i] else 14. * vol[i] / 100 / np1) * np.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) * 10) * sb; f = np.array((up[0] * w - cd * v[0], up[1] * w - cd * v[1], up[2] * w - cd * v[2])); F[i] += f; M[i, 0] += rr[1] * f[2] - rr[2] * f[1]; M[i, 1] += rr[2] * f[0] - rr[0] * f[2]; M[i, 2] += rr[0] * f[1] - rr[1] * f[0]; wet[s, i] = max(wet[s, i], sb)
                        for k in range(3): M[i, k] -= O[i, k] * I[i, k] * 3. * sb
            for i in range(n):
                if tt < T0[i]: continue
                for j in range(n):
                    if j == i or not push: continue
                    e0 = P[i, 0] - P[j, 0]; e1 = P[i, 1] - P[j, 1]; e2 = P[i, 2] - P[j, 2]; q = e0 * e0 + e1 * e1 + e2 * e2; R = rad[i] + rad[j]
                    if q < R * R and q > 1e-9: d = np.sqrt(q); a = m[i] * m[j] / (m[i] + m[j]); vn = ((V[i, 0] - V[j, 0]) * e0 + (V[i, 1] - V[j, 1]) * e1 + (V[i, 2] - V[j, 2]) * e2) / d; f = max(a * 2600. * (R - d) - a * 26. * vn, 0.) / d; F[i, 0] += f * e0; F[i, 1] += f * e1; F[i, 2] += f * e2; knock[s, i] = max(knock[s, i], -vn * .7)
            for i in range(n):
                if tt < T0[i]: continue
                for k in range(3): V[i, k] += F[i, k] / m[i] * dt; P[i, k] += V[i, k] * dt; 
                w, x, y, z = Q[i]; iq = np.array((w, -x, -y, -z)); L = qrot(iq, M[i]); o = qrot(iq, O[i])
                for k in range(3): o[k] = min(max(o[k] + L[k] / I[i, k] * dt, -30.), 30.)
                O[i] = qrot(Q[i], o); a, b, c = O[i] * (.5 * dt); q0 = w - a * x - b * y - c * z; q1 = x + a * w + b * z - c * y; q2 = y + b * w + c * x - a * z; q3 = z + c * w + a * y - b * x; q = np.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3); Q[i, 0] = q0 / q; Q[i, 1] = q1 / q; Q[i, 2] = q2 / q; Q[i, 3] = q3 / q
        for i in range(n): out[s, i, :3] = P[i]; out[s, i, 3:] = Q[i]
    return out, slide, knock, wet
def simulate(r, L, t0, t1, solid=(), name=None, push=True, mu=None, theta=None):
    """L: [(kind, look, place on the floor (x, y) or (x, y, z), yaw, time it lets go, radius, first speed)]"""
    n = len(L); mp = 16; fr = np.zeros((n, mp, 3)); np_ = np.zeros(n, int); P = np.zeros((n, 3)); Q = np.zeros((n, 4)); V = np.zeros((n, 3)); O = np.zeros((n, 3)); T0 = np.zeros(n); m = np.zeros(n); I = np.zeros((n, 3)); mu_ = np.zeros(n); vol = np.zeros(n); rad = np.zeros(n); sph = np.zeros(n, bool)
    for i, q in enumerate(L):
        kind, lk, p, yaw, T, *more = q; R = more[0] if more else .17; v = more[1] if len(more) > 1 else (0, 0, 0); pt, m[i], h, mu_[i], vl, rad[i] = spec(kind, R); vol[i] = vl; k = len(pt); np_[i] = k; fr[i, :k] = pt; sph[i] = kind == 'ball'; h = np.array(h); I[i] = m[i] / 3 * np.array((h[1] ** 2 + h[2] ** 2, h[0] ** 2 + h[2] ** 2, h[0] ** 2 + h[1] ** 2)); z = p[2] if len(p) > 2 else (R if sph[i] else -pt[:, 2].min() + 1e-4); P[i] = p[0], p[1], z; Q[i] = yaw if np.ndim(yaw) else (np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)); T0[i] = T; V[i] = v
    if mu is not None: mu_[:] = np.where(sph, mu_, mu)
    c, s = (C[r], S[r]) if theta is None else (np.cos(np.radians(theta)), np.sin(np.radians(theta))); up = np.array((-s, 0., c)); boxes = [(-XU[r], 0, 0, XD[r], LEN[r], H[r])] + [(a, y0, -e, b, y1, H[r]) for a, b, y0, y1, e in pools(r)]; lev = LEV[r] + ZC * c; steps = int((t1 - t0) * HZ); solid = np.array(solid, float).reshape(-1, 6)
    out, sl, kn, wet = run(P, np_, Q, V, O, T0, m, I, mu_, vol, rad, sph, fr, np.array(boxes, float), solid, -G * up, up, lev, steps, SUB, DT, t0, push); np.savez(f'data/sim_{name or r}.npz', out=out, slide=sl, knock=kn, wet=wet, t0=t0, look=np.array([q[1] for q in L]), rad=np.where(sph, rad, 1.), r=r, kind=np.array([q[0] for q in L]), T0=T0); return out
# ---- where things are at home in every room
HOME = dict(sign=(-.95, 4.2, 1.35), chair=(-2.7, 6.0, -1.45), ball=(-1.8, 2.7, 0.))
def trio(T_sign, T_chair, T_ball, n=''): a, b, c = HOME['sign'], HOME['chair'], HOME['ball']; return [('sign', 'sign', a[:2], a[2], T_sign), ('chair', 'chair', b[:2], b[2], T_chair), ('ball', 'ball0', c[:2], c[2], T_ball, .17)]
if __name__ == '__main__':
    import plan
    t = time.time()
    for k in (sys.argv[1:] or list(plan.SIMS)): plan.SIMS[k](); print(k, round(time.time() - t, 1), 's', flush=True)

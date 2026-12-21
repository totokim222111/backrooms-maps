"""The ground of the tomb valley in metres. x east, y north, z up; laid out after the OpenStreetMap plan of Gimpo Jangneung (c OpenStreetMap contributors, ODbL)."""
import numpy as np
from kit import *
A0 = 3.8; TC = np.array([9.5, -134.5]); JC = np.array([135.6, -295.0]); JA = -9.9          # shrine axis and centre, lodge centre and turn
def fr(o, deg, z=0.): return rot(deg, (o[0], o[1], z))
def l2w(o, deg, p):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); p = np.asarray(p, float); return np.stack([o[0] + p[..., 0] * c - p[..., 1] * s, o[1] + p[..., 0] * s + p[..., 1] * c], -1)
def w2l(o, deg, x, y):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); u, v = np.asarray(x) - o[0], np.asarray(y) - o[1]; return u * c + v * s, -u * s + v * c
POND = np.array([(34.2,-276.5),(32.1,-297.8),(31.5,-303),(32.2,-305.9),(34.1,-308.3),(38.1,-310.9),(42.3,-312.1),(87.7,-319.8),(92.9,-320),(96.4,-319.3),(98.4,-317.3),(99.6,-313.7),(101.0,-299.5),(100.4,-294),(98.6,-288.8),(95.2,-285),(89.5,-279.5),(84.2,-276.3),(77.1,-273.3),(69.5,-271.3),(64.2,-270.8),(56.7,-270.5),(44.1,-269.7),(38.6,-269.5),(36.2,-270.4),(34.9,-272.1)])
ISLE = np.array([(58.5,-296.8),(61.9,-299.1),(66.3,-299.2),(69.8,-297.7),(73.2,-295.7),(74.9,-293.2),(77.2,-290.1),(77.2,-287.7),(74.4,-285.1),(71.4,-283.6),(66.9,-283.4),(63.3,-284.8),(60.5,-286.1),(58.6,-288.9),(57.5,-291.9),(57.5,-294.6)])
LAWN = np.array([(-20.8,-36.5),(-23.7,-42),(-26.7,-50.9),(-29.1,-60),(-30.2,-71.8),(-30.6,-85),(-29.8,-98.3),(-27.7,-110),(-23.2,-127.2),(-18.8,-145.6),(-15.7,-159.5),(-12.6,-169.9),(-9.5,-185),(-6.9,-196.3),(-4.4,-203.6),(-1,-207.9),(4.6,-213),(12,-219),(20,-216),(23.9,-203),(30.2,-190.4),(36.5,-179.6),(41.6,-169.1),(45.6,-158.5),(47.8,-151.6),(48.5,-146),(48.3,-138.9),(45.5,-125.2),(40.9,-99.6),(40,-91.1),(39.6,-82.2),(39.3,-61.1),(39.3,-52),(38.5,-45.3),(36.3,-38.8),(32.8,-32.1),(27.2,-26.4),(22,-23.7),(15.7,-22.2),(1.6,-22.3),(-6,-24.3),(-12.2,-26.8),(-17.1,-31.2)])
GOK = np.array([(-12.0,-50.5),(-12.7,-35.9),(-9.0,-31.4),(11.9,-29.9),(15.6,-33.0),(16.7,-49.5)])
MOUND = [(-3.3, -42.2), (7.4, -41.7)]; MR, MH = 4.75, 3.25; WATER = .35
def seg(x, y, P):
    """distance to a polyline and how far along it"""
    x, y = np.asarray(x, float), np.asarray(y, float); D = np.full(x.shape, 1e9); T = np.zeros(x.shape); L = 0.
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; l = np.linalg.norm(d); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l**2, 0, 1); q = np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t); T = np.where(q < D, L + t * l, T); D = np.minimum(D, q); L += l
    return D, T
def soften(P, k=3):
    P = np.asarray(P, float)
    for _ in range(k):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): Q += [a * .75 + b * .25, a * .25 + b * .75]
        P = np.array(Q + [P[-1]])
    return P
class Road:
    def __init__(s, pts, w):
        s.P = soften(np.array(pts, float), 3); s.w = w; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.L = run[-1]; s.t = np.linspace(0, s.L, 90); px, py = np.interp(s.t, run, s.P[:, 0]), np.interp(s.t, run, s.P[:, 1]); z = valley(px, py); s.run = run
        for _ in range(40): z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
        s.zs = z
    def z(s, t): return np.interp(t, s.t, s.zs)
    def at(s, t): return np.stack([np.interp(t, s.run, s.P[:, 0]), np.interp(t, s.run, s.P[:, 1])], -1)
def sd(x, y, P):
    """signed distance to a polygon, negative inside"""
    x, y = np.asarray(x, float), np.asarray(y, float); C = np.r_[P, P[:1]]; d, _ = seg(x, y, C); ins = np.zeros(x.shape, bool)
    for a, b in zip(C[:-1], C[1:]):
        if a[1] == b[1]: continue
        ins ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(ins, -d, d)
def valley(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); ax = np.interp(y, [-330, -214, -140, -60], [14, 14, 9.5, 2]); z = np.interp(y, [-420, -330, -300, -268, -240, -214, -150, -126, -100, -20, 60], [.6, .9, 1.0, 1.1, 2.4, 4.0, 7.0, 7.3, 9.5, 15, 27]); w = np.interp(y, [-330, -270, -214, -170, -130, -60], [130, 120, 16, 30, 36, 34]); e = np.abs(x - ax) - w; k = np.interp(y, [-330, -275, -240, -60], [.05, .12, 1., 1.])
    r = np.where(x > ax, 11., 15.); z = z + k * r * smooth(0, 62, e) * (1 - .55 * smooth(62, 112, e) * (x > ax)); return z + (fbm(x / 27, y / 27, 3) - .5) * 4.5 * smooth(2, 30, e) * k + (fbm(x / 7, y / 7, 5) - .5) * .5
ROADS = [Road([(15.5,-216),(19,-224),(24,-240),(31,-255),(52,-262.5),(81,-264),(102,-264)], 1.7), Road([(102,-264),(106.5,-250),(105.4,-226),(106.5,-203),(116.3,-191),(142,-179),(171,-169),(205,-154),(242,-138)], 2.5), Road([(102,-264),(105.5,-282),(106,-300),(103,-316),(112,-330),(150,-334),(190,-330)], 1.9), Road([(15.5,-216),(3,-234),(-9,-248),(-12,-275),(-22,-300),(-10,-345),(0,-373)], 1.4), Road([(105.6,-293.5),(107.6,-297),(111,-298.4),(116,-299.3)], 1.5)]
ROADS[0].zs[:9] = np.linspace(3.9, ROADS[0].zs[9], 9); ROADS[3].zs[:9] = np.linspace(3.9, ROADS[3].zs[9], 9)
TOP = [(-53.5, 19.45), (-60.5, 19.2), (-1e9, 18.95)]
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = valley(x, y); lx, ly = w2l(TC, A0, x, y)
    p = np.interp(y, [-128, -120, -92, -78, -70], [0, .02, .80, .98, 1.]); lat = 1 - smooth(17, 41, np.abs(x - 2.5)); back = 1 - smooth(-24, -6, y); top = np.where(y > -53.5, 19.45, np.where(y > -60.5, 19.2, 18.95)); z = np.maximum(z, 7.2 + (top - 7.2) * p * lat * back)
    k = (1 - smooth(10, 24, np.abs(lx))) * smooth(-96, -84, ly) * (1 - smooth(4, 12, ly)); z = z * (1 - k) + np.interp(ly, [-92, -79, -13, 8], [3.7, 4.0, 7.05, 7.3]) * k          # the even lawn below the hill
    for r in ROADS: d, t = seg(x, y, r.P); k = 1 - smooth(r.w + .3, r.w + 6, d); z = z * (1 - k) + r.z(t) * k - .05 * (1 - smooth(r.w * .6, r.w + .4, d))
    jx, jy = w2l(JC, JA, x, y); k = (1 - smooth(20, 30, np.abs(jx - 1))) * (1 - smooth(18, 28, np.abs(jy + 2))); z = z * (1 - k) + 1.75 * k
    s = sd(x, y, POND); b = smooth(2, 9, s); z = np.where(s < 9, z * b + 1.0 * (1 - b), z); i = sd(x, y, ISLE); z = np.where(s < 0, -.55, z); z = np.where(i < .3, np.interp(-i, [-.3, .25, 2.5, 7], [-.5, .72, 1.1, 1.45]), z)
    return z
MOUND3 = (188.6, -161.2)          # one more mound stands on the maple road at night, with a door in it
def mound_z(x, y, c): r = np.hypot(np.asarray(x) - c[0], np.asarray(y) - c[1]) / 4.53; return .30 + MH * np.clip(1 - np.clip(r, 0, 1) ** 2.15, 0, 1) ** .48
def masks(x, y):
    """lawn, dirt, litter, wet"""
    x, y = np.asarray(x, float), np.asarray(y, float); n = fbm(x / 3.1, y / 3.1, 11); n2 = fbm(x / 1.1, y / 1.1, 17, 3); lawn = 1 - smooth(-1.6, 1.4, sd(x, y, LAWN) + (n - .5) * 4); dirt = np.zeros(x.shape)
    for r in ROADS: d, _ = seg(x, y, r.P); dirt = np.maximum(dirt, 1 - smooth(r.w - .7, r.w + .7, d + (n2 - .5) * 1.7))
    jx, jy = w2l(JC, JA, x, y); dirt = np.maximum(dirt, 1 - smooth(-.8, .6, np.maximum(np.maximum(-19.5 - jx, jx - 20), np.maximum(-18 - jy, jy - 15)) + (n2 - .5) * .8)); lx, ly = w2l(TC, A0, x, y)
    dirt = np.maximum(dirt, .95 * (1 - smooth(1.0, 3.4, np.maximum(np.abs(lx) - 7.2, np.maximum(-11.5 - ly, ly - 5)) + (n - .5) * 3))); dirt = np.maximum(dirt, 1 - smooth(3, 6, np.hypot(lx, ly + 82) + (n - .5) * 3))
    s = sd(x, y, POND); wet = 1 - smooth(.2, 2.4, s + (n - .5) * 1.5); wet = np.where(sd(x, y, ISLE) < 0, .35, wet); lawn = lawn * (1 - dirt); return lawn, dirt * (1 - wet * .7), np.clip(1 - lawn - dirt, 0, 1), wet

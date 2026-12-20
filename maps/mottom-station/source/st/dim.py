"""Station dimensions in metres and the vault profile. Plain numpy, shared by map and scene code.
x = across the vault (0 = between the tracks, + = our platform), y = along the tracks, z = up (0 = platform floor)."""
import numpy as np
L = 56.0; HW = 7.05; SPR = 1.7; CROWN = 5.2; LOW = 4.2; EDGE = 3.05; BED = -1.22; RAIL = -1.0; TRK = 1.70; GAUGE = 1.435
OPEN_Y = 9.0; OPEN_W = 2.6; OPEN_H = 2.35          # passage opening in the side wall
PY, PS = .1525, .0775                                # tile pitch along y / along the arc
LAMP_X, LAMP_Z, LAMP_P = 4.85, 3.12, 3.10
_z = np.linspace(0, SPR, 500, endpoint=False); _x = HW * np.sqrt(1 - ((SPR - _z) / LOW) ** 2)
_t = np.linspace(0, np.pi / 2, 3500); _P = np.concatenate([np.stack([_x, _z], 1), np.stack([HW * np.cos(_t), SPR + (CROWN - SPR) * np.sin(_t)], 1)])
_S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]); S = float(_S[-1])
_T = np.gradient(_P, axis=0); _T /= np.linalg.norm(_T, axis=1)[:, None]
def vault(s):
    """arc length from the floor -> (x, z, tangent_x, tangent_z, normal_x, normal_z); the normal points into the hall."""
    s = np.asarray(s, float); f = lambda a: np.interp(s, _S, a)
    tx, tz = f(_T[:, 0]), f(_T[:, 1]); n = np.hypot(tx, tz); tx, tz = tx / n, tz / n
    return f(_P[:, 0]), f(_P[:, 1]), tx, tz, -tz, tx
def s_at_z(z): return float(np.interp(z, _P[:, 1], _S))
def wall_x(z): return float(np.interp(z, _P[:, 1], _P[:, 0]))
def opening(y, z, grow=0.):
    """True inside the arched passage opening."""
    r = OPEN_W / 2; spring = OPEN_H - .55; dy = np.abs(y - OPEN_Y); g = grow
    return (dy < r + g) & ((z < spring) | (((dy / (r + g)) ** 2 + ((z - spring) / (.55 + g)) ** 2) < 1))
POSTERS = [(17.2, 3.0), (25.0, 3.0), (39.4, 3.0)]      # centre y, width
SIGNS = [21.1, 43.5]; LEAKS = [(13.4, 8.9, 1.0), (19.2, 7.4, .6), (23.0, 9.6, .8), (29.8, 8.2, 1.2), (34.1, 9.9, .5), (41.0, 7.9, .9), (47.5, 9.2, .8), (52.6, 8.0, 1.1), (4.6, 8.6, .7)]

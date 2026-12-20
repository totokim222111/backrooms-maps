"""every measure of the place. 1 unit = 1 m for the small me, 1/150 m in the kitchen"""
import numpy as np
U = 150.; FPS = 24
IN = dict(x=43., y0=0., y1=400., z0=-95., z1=95.); RACK = 52.; LOW = -48.; BULB = np.array([0., 60., 84.]); BULB_R = 4.6
OUT = dict(x=54., y0=-8., y1=95., z0=-108., z1=107.); FLOOR = -117.; CEIL = 243.; WALL = 100.; HINGE = (-50., -9.)
ROOM = dict(x0=-260., x1=340., y0=-420.); COUNTER = dict(x0=62., x1=340., y0=10., y1=100., z=18.); TAP = np.array([200., 62., 62.])
HOLE = np.array([0., 330., 14.]); RS = 4.; DISC = (3 * RS, 9.5 * RS); SAG_R = 150.
def sag(x, y):
    r = np.maximum(np.hypot(np.asarray(x, float) - HOLE[0], np.asarray(y, float) - HOLE[1]), RS * 1.02); z = 2 * np.sqrt(RS * (r - RS)) - 2 * np.sqrt(RS * (SAG_R - RS)); k = np.clip((SAG_R - r) / 60, 0, 1); k = k * k * (3 - 2 * k)
    return np.where(r < SAG_R, z * k, 0.)

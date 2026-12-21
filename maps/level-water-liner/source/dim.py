"""every measure of the ship, in metres. x starboard, y aft, z up; the still water of the pool is z = 0"""
import numpy as np
FPS = 24; HX = 22.; LY = 104.; DECK = .30; POOL = dict(x=9., y0=22., y1=80., z0=-1.4, z1=-4.6); PORT = [32., 42., 52., 62., 72.]; PR = 1.7
BAL = [4., 7.6, 11.2, 14.8, 18.4]; EDGE = 16.6; SPR = 22.; RISE = 12.; RIB = 6.5; CHY = [13., 32.5, 52., 71.5, 91.]; ROD = 9.0; COLY = [6.5 + 13 * k for k in range(8)]; COLX = 15.55
DOORY = [2.6 + 5.2 * k for k in range(20)]; DOORS = 75.4                                    # the door that is laid open
HATCH = [2.6 + 5.2 * k for k in range(11)]; HDROP = 2.6 + 5.2 * 5                            # doors to the port corridor; the one that gives way
CZ, CH = 4., 2.5; CX0, CX1 = 22.6, 24.8; CY0, CY1 = -2.4, 84.; XY0, XY1 = -4.6, -2.4; PY1 = 60.
CAB = dict(x0=24.95, x1=28.6, y0=44.2, y1=48.8, z0=4., z1=6.4)
edge = lambda y: EDGE + .7 * np.cos(2 * np.pi * np.asarray(y, float) / 26)
floorz = lambda y: POOL['z0'] + (POOL['z1'] - POOL['z0']) * np.clip((np.asarray(y, float) - POOL['y0']) / 34., 0, 1)
vault = lambda x: SPR + RISE * np.sqrt(np.maximum(1 - (np.asarray(x, float) / HX) ** 2, 0))
up = lambda f: np.stack([-np.sin(f), np.zeros_like(np.asarray(f, float)), np.cos(f)], -1)     # where up is in the ship when it has rolled by f (starboard down is +)

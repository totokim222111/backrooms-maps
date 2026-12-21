// Level water in a ship that rolls. No dependencies. Axes of the map: +X starboard, +Y up when she stands straight, -Z aft. Angles in radians, starboard side down is +.
/** where up is, seen from the ship */
export const up = roll => [-Math.sin(roll), Math.cos(roll), 0];
/** how far a point is above the water of the hall; below zero it is under water */
export const above = (p, roll, level = 0) => -Math.sin(roll) * p[0] + Math.cos(roll) * p[1] - level;
/** the plane of the water as [nx, ny, nz, d]: n.p = d */
export const plane = (roll, level = 0) => [...up(roll), level];
/** pull on a body, in g. In the water it gets lighter until it floats with the head out */
export function pull(p, roll, level = 0) { const u = up(roll), deep = Math.max(0, Math.min(1, -above(p, roll, level) / .9)), k = -1 + 1.02 * deep; return u.map(v => v * k); }
/** a chandelier hangs along gravity, but never more than 48 degrees out of the straight */
export const hang = roll => Math.max(-.84, Math.min(.84, roll));
/** shares of the three pictures of the chandelier light: straight, 35 to starboard, 35 to port */
export function chandelierMix(roll) { const k = Math.min(1, Math.abs(roll) / .6108652); return roll >= 0 ? [1 - k, k, 0] : [1 - k, 0, k]; }
/** eases the roll towards a wanted angle, slowly at first; returns the new { roll, speed } */
export function ease(roll, speed, want, dt, most = .16) { const d = want - roll, s = Math.sign(d) * Math.min(most, Math.sqrt(2 * .035 * Math.abs(d))); const v = speed + Math.max(-.05 * dt, Math.min(.05 * dt, s - speed)); return Math.abs(d) < .002 ? { roll: want, speed: 0 } : { roll: roll + v * dt, speed: v }; }

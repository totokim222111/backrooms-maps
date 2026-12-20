// Gravity of The Sixth Floor. Plain JavaScript without dependencies, glTF axes, metres. Vectors are arrays [x, y, z].
// The place is the inside of a cube with round edges. Every inner face is ground, so "down" points at the nearest one.
export const HALF = 128, EDGE = 20, FLAT = HALF - EDGE, WEIGHTLESS = 24;
export const SIDE = 2 * FLAT + Math.PI / 2 * EDGE, RING = 4 * SIDE;          // one floor and one round edge along the ring road, and all the way round
// floor number -> the direction in which things fall there
export const FLOORS = { 1: [0, -1, 0], 2: [1, 0, 0], 3: [-1, 0, 0], 4: [0, 0, -1], 5: [0, 0, 1], 6: [0, 1, 0] };

/** Unit vector in which things fall at p, or [0, 0, 0] in the middle of the place where nothing falls. */
export function gravityAt(p, weightless = WEIGHTLESS) {
  if (Math.hypot(...p) < weightless) return [0, 0, 0];
  const d = p.map(v => v - Math.max(-FLAT, Math.min(FLAT, v))), l = Math.hypot(...d);
  if (l > 1e-6) return d.map(v => v / l);                                        // near a face, an edge or a corner: away from the inner cube. along an edge this turns smoothly
  const a = p.map(Math.abs), k = a.indexOf(Math.max(...a)), g = [0, 0, 0]; g[k] = Math.sign(p[k]) || -1; return g;
}
/** Number of the floor that p belongs to. */
export function floorAt(p) { const a = p.map(Math.abs), k = a.indexOf(Math.max(...a)), s = p[k] < 0 ? -1 : 1; return [[3, 2], [1, 6], [4, 5]][k][s < 0 ? 0 : 1]; }
/** Metres above the ground under p. */
export function heightAt(p) { const d = p.map(v => v - Math.max(-FLAT, Math.min(FLAT, v))), l = Math.hypot(...d); return l > 1e-6 ? EDGE - l : HALF - Math.max(...p.map(Math.abs)); }

/** Ring road: s metres along it (s = x on floor 1, then up floor 2, over the sea, down floor 3), side = z, h metres up.
 *  Returns the point, the direction of the road and the local up. */
export function ring(s, side = 8, h = 0) {
  const q = s + FLAT, k = Math.floor(q / SIDE), r = q - k * SIDE, e = Math.max(r - 2 * FLAT, 0) / EDGE, u = Math.min(r, 2 * FLAT) - FLAT, a = k * Math.PI / 2, c = Math.cos(a), t = Math.sin(a);
  const x = e > 0 ? FLAT + (EDGE - h) * Math.sin(e) : u, y = e > 0 ? -FLAT - (EDGE - h) * Math.cos(e) : h - HALF, b = a + e;
  return { point: [x * c - y * t, x * t + y * c, side], along: [Math.cos(b), Math.sin(b), 0], up: [-Math.sin(b), Math.cos(b), 0] };
}

/** The concourse is a cube of 30 m in which three people can stand upright in three directions.
 *  Inside it, keep the gravity somebody came in with, and change it only when the game says so. h is scene.json's gravity.hall. */
export function insideHall(p, h) { const m = h.to_hall; return [0, 1, 2].every(i => { const v = m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]; return v >= h.low[i] - .05 && v <= h.high[i] + .05; }); }
/** The one of the hall's three directions that is closest to a direction, without the one that holds now. */
export function hallDown(direction, h, now = null) {
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], c = h.downs.filter(d => !now || dot(d, now) < .5);
  return c.reduce((a, b) => dot(b, direction) > dot(a, direction) ? b : a);
}

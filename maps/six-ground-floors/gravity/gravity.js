// Gravity of Six Ground Floors. Plain JavaScript without dependencies, glTF axes, metres. Vectors are arrays [x, y, z].
// The mall is the inside of a cube. Each of its six walls is a ground floor, and where two of them meet, stairs of 45 degrees belong to both.
export const HALF = 36, FLAT = 24, WEIGHTLESS = 9;                                // middle to floor, middle to the foot of the stairs, radius in which nothing falls
// floor number -> the direction in which things fall there
export const FLOORS = { 1: [0, -1, 0], 2: [1, 0, 0], 3: [-1, 0, 0], 4: [0, 0, -1], 5: [0, 0, 1], 6: [0, 1, 0] };
const BASEMENT = { min: [-28.7, -41, -2], max: [-11.4, -36.1, 2] };              // the yellow room under floor 1 reaches under the stairs and keeps the gravity of floor 1

/** Unit vector in which things fall at p, or [0, 0, 0] in the middle. On the stairs it turns by 90 degrees from the lowest step to the highest. */
export function gravityAt(p, weightless = WEIGHTLESS) {
  if (p.every((v, i) => v > BASEMENT.min[i] && v < BASEMENT.max[i])) return [0, -1, 0];
  if (Math.hypot(...p) < weightless) return [0, 0, 0];
  const d = p.map(v => v - Math.max(-FLAT, Math.min(FLAT, v))), l = Math.hypot(...d); if (l > 1e-6) return d.map(v => v / l);
  const a = p.map(Math.abs), k = a.indexOf(Math.max(...a)), g = [0, 0, 0]; g[k] = Math.sign(p[k]) || -1; return g;
}
/** Number of the floor that p belongs to. */
export function floorAt(p) { const a = p.map(Math.abs), k = a.indexOf(Math.max(...a)); return [[3, 2], [1, 6], [4, 5]][k][p[k] < 0 ? 0 : 1]; }
/** Metres above the floor under p. */
export function heightAt(p) { return HALF - Math.max(...p.map(Math.abs)); }

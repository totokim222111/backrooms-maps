// Which way is down, how strong, how big you are and how fast your clock runs, on The Cold Shelf.  glTF axes, units of the map.  No dependencies.  MIT.
export const HOLE = [0, 14, -330], RS = 4, OPENING = [0, 0, 8], PULL = 34;           // PULL: distance at which the hole pulls as hard as the ground
const len = v => Math.hypot(v[0], v[1], v[2]), clamp = (x, a, b) => Math.max(a, Math.min(b, x));

/** Acceleration in metres per second squared, for somebody of the given size (1 on the shelf, 150 in the kitchen). */
export function gravityAt([x, y, z], size = 1) {
  const d = [HOLE[0] - x, HOLE[1] - y, HOLE[2] - z], r = Math.max(len(d), RS), inside = z < 2 && Math.abs(x) < 44 && Math.abs(y) < 96 ? 1 : 0;
  const k = inside * 9.81 * (PULL / r) ** 2;
  return [d[0] / r * k * size, (-9.81 + d[1] / r * k) * size, d[2] / r * k * size];
}
/** How fast a clock runs beside the hole, seen from far away. 1 far off, 0 at the edge. */
export const timeRate = p => Math.sqrt(Math.max(0, 1 - RS / Math.max(len([p[0] - HOLE[0], p[1] - HOLE[1], p[2] - HOLE[2]]), RS)));
/** A size for every place in front of the shelf, so that a walk from the kitchen to its edge and the shrinking are one movement. */
export const sizeAt = p => clamp(len([p[0] - OPENING[0], p[1] - OPENING[1], p[2] - OPENING[2]]) / 1.6, 1, 150);
/** Height of the glass shelf: it sinks towards the hole like the sheet in the textbook drawing (Flamm's paraboloid). */
export function shelfHeight(x, z) {
  const r = Math.max(Math.hypot(x - HOLE[0], z - HOLE[2]), RS * 1.02); if (r >= 150) return 0;
  const k = clamp((150 - r) / 60, 0, 1); return (2 * Math.sqrt(RS * (r - RS)) - 2 * Math.sqrt(RS * (150 - RS))) * k * k * (3 - 2 * k);
}

// The Folded Town: where every piece of the town is for any state of its folds, and what is under your feet.
// The town is one sheet of paper. You always walk on the flat sheet (place, x, y); a fold only changes where that sheet lies in space.
// So nobody falls while a street folds, and "down" is always the paper under your feet. No dependencies. MIT, totokim222111
//
// All numbers here are metres with z up (x across the street, y along it). toGltf() turns a matrix over to the y-up space of the GLB files.
// Matrices are arrays of three rows with four numbers: [[a, b, c, x], [d, e, f, y], [g, h, i, z]].

export const BLOCK = 48;                                 // from one dashed line to the next
export const SPACE = [48, 24, 12, 6, 3, 2.7];            // overhead on every leg of the way: half of the one before
export const LEG = [80, 140, 74, 46, 40, 60];            // length of the legs
const TURN = [0, 1, 1, -1, 1, 0];                        // fold before leg n: 1 the road ahead stands up, -1 it goes over the brink, 0 it goes on
export const STREETS = ['1st St', '2nd St', '3rd St', '4th St', '5th St', '6th St', '7th St'];

// ---- small matrices
export const mul = (a, b) => a.map(r => [0, 1, 2, 3].map(c => r[0] * b[0][c] + r[1] * b[1][c] + r[2] * b[2][c] + (c === 3 ? r[3] : 0)));
export const apply = (m, p) => m.map(r => r[0] * p[0] + r[1] * p[1] + r[2] * p[2] + r[3]);
export const turn = (m, v) => m.map(r => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
export const back = (m, v) => [0, 1, 2].map(c => m[0][c] * v[0] + m[1][c] * v[1] + m[2][c] * v[2]);      // direction in space -> direction on the sheet
export const move = (x = 0, y = 0, z = 0) => [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]];
const D2R = Math.PI / 180, bend = a => { const c = Math.cos(a * D2R), s = Math.sin(a * D2R); return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0]]; };   // about the dashed line (y)
const inverse = m => { const t = [0, 1, 2].map(c => [m[0][c], m[1][c], m[2][c]]), p = [m[0][3], m[1][3], m[2][3]]; return t.map(r => [...r, -(r[0] * p[0] + r[1] * p[1] + r[2] * p[2])]); };
const MIRROR = [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], UPSIDE = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0]];
/** column by column, for a y-up engine: blender x, y, z -> x, z, -y */
export function toGltf(m) { const o = new Float32Array(16), A = [[1, 0, 0], [0, 0, 1], [0, -1, 0]], R = [0, 1, 2].map(r => [0, 1, 2].map(c => m[r][c])); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { let s = 0; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) s += A[r][i] * R[i][j] * A[c][j]; o[c * 4 + r] = s; } const p = [m[0][3], m[2][3], -m[1][3]]; o.set([...p, 1], 12); return o; }

// ---- folds
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (6 * x - 15) + 10); };
/** f: how many times the town is folded, 0..4 and anything between. The folds at 5th, 6th and 7th St were made before you came. */
export function angles(f) { return { a1: 90 * ease(f), a2: 90 * ease(f - 1), a3: 90 * ease(f - 2), ahead: [90 * ease(f - 3), 90, 90, 90, 0] }; }
/** the lower sheet: a matrix for every leg (x across, y along, z up) */
export function lower(A) { let p = [0, 0], t = 0; return LEG.map((_, n) => { if (n) { p = [p[0] + LEG[n - 1] * Math.cos(t), p[1] + LEG[n - 1] * Math.sin(t)]; t += TURN[n] * A[n - 1] * D2R; } const c = Math.cos(t), s = Math.sin(t); return [[1, 0, 0, 0], [0, c, -s, p[0]], [0, s, c, p[1]]]; }); }
/** the sheet overhead: z still points away from the lower one, so a piece on it has to be turned over (UPSIDE) */
export function upper(A) { const F = lower(A); let q = [F[0][1][2] * SPACE[0], F[0][2][2] * SPACE[0]], ln = 0; return LEG.map((_, n) => { if (n) q = [q[0] + F[n - 1][1][1] * ln, q[1] + F[n - 1][2][1] * ln]; const a = n ? TURN[n] * SPACE[n - 1] : 0, b = LEG[n] - (n < 5 ? TURN[n + 1] * SPACE[n + 1] : 0); ln = b - a; return { m: [[...F[n][0].slice(0, 3), 0], [...F[n][1].slice(0, 3), q[0]], [...F[n][2].slice(0, 3), q[1]]], length: ln }; }); }
const C90 = inverse(mul(mul(bend(-90), move(BLOCK)), bend(-90))), Z0 = mul(mul(C90, upper([0, 0, 0, 0, 0])[1].m), UPSIDE), J3 = mul(inverse(Z0), move(BLOCK, 56));

/** the large sheets for a state of the folds: left, right (stands up at 1st St), roof (comes over at 2nd St), far (comes down at 3rd St), and the legs of the way */
export function sheets(a) {
  const F = lower(a.ahead), U = upper(a.ahead), right = bend(-a.a1), roof = mul(mul(right, move(BLOCK)), bend(-a.a2)), far = mul(mul(roof, move(BLOCK)), bend(-a.a3));
  return { left: move(), right, roof, far, F, over1: mul(mul(mul(roof, C90), U[1].m), UPSIDE), over2: mul(U[2].m, UPSIDE), over3: mul(mul(F[3], move(0, 0, 6)), UPSIDE) };
}
/** every piece of the town: [name of the file, matrix, cold lamps?]. leg: where you are (0..4) */
export function pieces(a, leg, S = sheets(a)) {
  const { left, right, roof, far, F, over1: Q, over2: R } = S, B = BLOCK, O = [], on = (n, m, x, y, cold = 0, flip = 0) => O.push([n, flip ? mul(mul(m, move(x, y)), MIRROR) : mul(m, move(x, y)), cold]);
  if (leg <= 1) {
    on('block1', left, -B, 0); on('block2', left, -B, -80); on('block2', left, -2 * B, 0); on('block3', left, -2 * B, -80);
    on('block3', right, 0, -80); on('block2', right, 0, 0); on('block1', right, 0, 80); on('block1', roof, 0, -104, 1); on('block3', roof, 0, -24, 1); on('block2', far, 0, -104, 1); on('block1', far, 0, -24, 1); on('block3', far, 0, 56, 1);
  }
  if (leg <= 2) {
    on('block3', F[1], -B, 0); on('block4', F[1], -B, 80); on('block1', F[1], -2 * B, 0); on('block3', F[1], -2 * B, 80); on('block2', F[1], 0, 0); on('block4', F[1], B, 80, 0, 1); on('block1', F[1], B, 60);
    on('block2', Q, -B, 0, 1); if (a.a2 > 89.9) { on('block1', Q, 0, 0, 1); on('block3', Q, B, 0, 1); } if (a.a3 > .01) O.push(['block3', mul(Q, J3), 1]);
  }
  if (leg <= 3 && (leg >= 2 || a.ahead[0] > 45)) { on('low', F[2], -B, 0); on('low', F[2], B, 0, 0, 1); on('low', F[2], B, 0); if (leg <= 2) on('low', F[2], -2 * B, 0); on('high', R, -B, 0, 1); on('high', R, B, 0, 1, 1); on('high', R, B, 0, 1); on('cube', F[1], 0, LEG[1]); }
  if (leg >= 1) on('arcade', F[3], 0, 0); if (leg >= 2) on('morph', F[4], 0, 0);
  return O;
}
/** the street signs: [number, matrix] */
export function signs(a, S = sheets(a)) { const { left, right, roof, F } = S, at = (m, x, y, z, r) => { const c = Math.cos(r * D2R), s = Math.sin(r * D2R); return mul(mul(m, move(x, y, z)), [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]); }; return [[1, at(left, -4.55, 17.6, .16, 6)], [2, at(right, 43.4, 41, .16, 90)], [3, at(roof, 43.4, 33, .16, 90)], [4, at(left, -4.62, 73.2, .16, 8)], [5, at(F[1], -5.1, 131.2, .16, 4)], [6, at(F[2], 4.75, 68.6, .16, -6)], [7, at(F[3], -3.3, 41.2, .13, 5)]]; }

// ---- walking. place: a part of the flat sheet, a rectangle in its own x, y. Its edges lead to other places.
export const PLACES = {
  left: { leg: 0, box: [-92, -76, 0, 80] }, right: { leg: 0, box: [0, -76, 48, 80] }, roof: { leg: 0, box: [0, -100, 48, 56] }, far: { leg: 0, box: [0, -100, 48, 80] },
  leg1: { leg: 1, box: [-92, 0, 92, 140] }, over1: { leg: 1, box: [-92, 0, 92, 80] }, leg2: { leg: 2, box: [-92, 0, 92, 74] }, over2: { leg: 2, box: [-92, 0, 92, 56] }, leg3: { leg: 3, box: [-4.2, 0, 4.2, 46] }, over3: { leg: 3, box: [-4.2, -12, 4.2, 46] }, leg4: { leg: 4, box: [-15, 0, 15, 99] } };
// an edge: [place, 0 for x or 1 for y, its value, which way out, how far it goes along the other axis]; then the edge it meets, and how a point is carried over and back
const END = -1e9, LINKS = [
  [['left', 0, 0, 1, -76, 80], ['right', 0, 0, -1, -76, 80], p => p, p => p],
  [['right', 0, 48, 1, -76, 56], ['roof', 0, 0, -1, -76, 56], p => [p[0] - 48, p[1]], p => [p[0] + 48, p[1]]],
  [['roof', 0, 48, 1, -76, 56], ['far', 0, 0, -1, -76, 56], p => [p[0] - 48, p[1]], p => [p[0] + 48, p[1]]],
  [['far', 0, 48, 1, -76, 80], ['left', 0, -48, -1, -76, 80], p => [p[0] - 96, p[1]], p => [p[0] + 96, p[1]]],                       // once round the town
  [['left', 1, 80, 1, -92, 0], ['leg1', 1, 0, -1, -92, 0], p => [p[0], p[1] - 80], p => [p[0], p[1] + 80]],
  [['right', 1, 80, 1, 0, 48], ['leg1', 1, 0, -1, 0, 48], p => [p[0], p[1] - 80], p => [p[0], p[1] + 80]],
  [['leg1', 0, 0, 1, 0, 48], ['right', 1, 80, 1, 0, 48], p => [p[1], 80 - p[0]], p => [80 - p[1], p[0]]],                             // the corner where three streets meet
  [['leg1', 0, -48, -1, 0, 48], ['far', 1, 80, 1, 0, 48], p => [48 - p[1], 128 + p[0]], p => [p[1] - 128, 48 - p[0]]],
  [['roof', 1, 56, 1, 0, 48], ['over1', 1, 0, -1, -48, 0], p => [-p[0], p[1] - 56], p => [-p[0], p[1] + 56]],
  [['leg1', 1, 140, 1, -92, 92], ['leg2', 1, 0, -1, -92, 92], p => [p[0], p[1] - 140], p => [p[0], p[1] + 140]],
  [['leg2', 1, 74, 1, -4.2, 4.2], ['leg3', 1, 0, -1, -4.2, 4.2], p => [p[0], p[1] - 74], p => [p[0], p[1] + 74]],
  [['leg3', 1, 46, 1, -4.2, 4.2], ['leg4', 1, 0, -1, -4.2, 4.2], p => [p[0], p[1] - 46], p => [p[0], p[1] + 46]],
  [['over1', 1, END, 1, -92, 92], ['over2', 1, 0, -1, -92, 92], (p, e) => [p[0], p[1] - e], (p, e) => [p[0], p[1] + e]],
  [['over2', 1, END, 1, -4.2, 4.2], ['over3', 1, -12, -1, -4.2, 4.2], (p, e) => [p[0], p[1] - e - 12], (p, e) => [p[0], p[1] + e + 12]]];
/** matrix of a place */
export function matrixOf(place, a, S = sheets(a)) { return { left: S.left, right: S.right, roof: S.roof, far: S.far, leg1: S.F[1], leg2: S.F[2], leg3: S.F[3], leg4: S.F[4], over1: S.over1, over2: S.over2, over3: S.over3 }[place]; }
/** ways out of a place that are open in this state: both sheets have to touch there.
 *  [{ side: 0 the edge is at x = at, 1 at y = at; out: 1 or -1; to; range: how far it goes along the other axis; carry: [x, y] here -> [x, y] there }] */
export function exits(place, a, S = sheets(a)) {
  const O = [], U = upper(a.ahead), ends = { over1: U[1].length, over2: U[2].length };
  for (const [A, B, there, home] of LINKS) {
    if (A[0] !== place && B[0] !== place) continue; const at = A[2] === END ? ends[A[0]] : A[2], M = matrixOf(A[0], a, S), N = matrixOf(B[0], a, S);
    const open = [.1, .5, .9].every(k => { const p = [0, 0]; p[A[1]] = at; p[1 - A[1]] = A[4] + (A[5] - A[4]) * k; const x = apply(M, [...p, 0]), y = apply(N, [...there(p, at), 0]); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]) < .05; }); if (!open) continue;
    if (A[0] === place) O.push({ side: A[1], at, out: A[3], to: B[0], range: [A[4], A[5]], carry: p => there(p, at) }); if (B[0] === place) O.push({ side: B[1], at: B[2], out: B[3], to: A[0], range: [B[4], B[5]], carry: p => home(p, at) });
  }
  return O;
}
/** parts of a place that lie behind another sheet, as rectangles [x0, y0, x1, y1]: nobody can go there */
export function behind(place, a) {
  const O = [], up = a.ahead[0] > 89; if (place === 'left' && a.a3 > 89) O.push([-93, -77, -48.6, 81]);
  if (place === 'leg1') { if (a.a1 > 89) O.push([.6, -1, 93, up ? 47.4 : 79.4]); if (a.a3 > 89) O.push([-93, -1, -48.6, up ? 47.4 : 79.4]); } return O;
}
/** pieces that lie on a place with their feet: [{ name, x, y }: point of the piece], for walls and floors (walls.json) */
export function onPlace(place, p, list, S) {
  if (place === 'over3') return [{ name: 'arcade_upper', x: p[0], y: p[1] }];
  const w = apply(matrixOf(place, null, S), [p[0], p[1], 0]), n = turn(matrixOf(place, null, S), [0, 0, 1]), O = [];
  for (const [name, m] of list) { const q = back(m, [w[0] - m[0][3], w[1] - m[1][3], w[2] - m[2][3]]); if (Math.abs(q[2]) < .05 && m[0][2] * n[0] + m[1][2] * n[1] + m[2][2] * n[2] > .9) O.push({ name, x: q[0], y: q[1] }); }
  if (place === 'leg2' && Math.abs(p[0]) < 6 && p[1] < 9) O.push({ name: 'cube_upper', x: p[0], y: p[1] }); return O;
}

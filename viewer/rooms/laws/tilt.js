// Every room is turned five degrees more than the one before, and the water of every room stays level. MIT
export default (A, q) => {
  let floor = true; const Z = A.zones, rad = Math.PI / 180, w = 1.1;
  const angle = z => { for (let k = 0; k < Z.length; k++) { const a = Z[k].q.inside[0][0][2], b = Z[k].q.inside[0][1][2]; if (z < a && k < Z.length - 1) continue; const t = Z[k].q.turned, p = Math.max(0, k - 1), n = Math.min(Z.length - 1, k + 1), u = (b - z) / w, v = (z - a) / w; return u < 1 ? t + (Z[p].q.turned - t) * .5 * (1 - A.sm(0, 1, u)) : v < 1 ? t + (Z[n].q.turned - t) * .5 * (1 - A.sm(0, 1, v)) : t; } return 0; };
  const up = p => { if (!floor) return [0, 1, 0]; const a = angle(p[2]) * rad; return [Math.sin(a), Math.cos(a), 0]; };
  return { up, down: p => up(p).map(v => -v), key: c => { if (c === 'KeyG') { floor = !floor; A.say(floor ? 'Down is where the floor is' : 'Down is where the water says'); } }, reset: () => { floor = true; } };
};

// Every room is one year and as long as that year feels. The eyes grow with the child that walks here, and there are fireworks outside. MIT
export default (A, q) => {
  const K = q.eyes, height = z => { const y = -z; if (y <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (y < K[i][0]) { const [a, p] = K[i - 1], [b, r] = K[i]; return p + (r - p) * A.sm(a, b, y); } return K[K.length - 1][1]; };
  const B = [0, 1, 2, 3].map(i => ({ next: .8 + i * 1.3, at: 0, age: 9, c: [1, 1, 1] })), C = [[1, .62, .25], [1, .3, .25], [.35, .6, 1], [.45, 1, .5], [1, .45, .85], [1, .95, .8]]; const flash = A.V();
  return {
    eyes: () => height(A.me.centre[2]) - A.dot(A.sub(A.me.eye, A.me.feet), A.me.up),
    after: dt => { flash.set(0, 0, 0); B.forEach((b, i) => { b.age += dt; if ((b.next -= dt) < 0) { b.next = 2.6 + Math.random() * 3.4; b.age = 0; b.c = C[Math.floor(Math.random() * C.length)]; A.bursts[0].value[i].set(-70 + Math.random() * 140, 15 + Math.random() * 26, 0, 9 + Math.random() * 7); A.bursts[1].value[i].set(...b.c); if (Math.random() < .6) { const g = A.zones[A.state.zone].q.opens ? .5 : 0; if (g) A.sound?.play('firework_far', g * (.5 + Math.random() * .5), .9 + Math.random() * .2, 3.5 * Math.floor(Math.random() * 2), 3.5); } } A.bursts[0].value[i].z = b.age; if (b.age < 2.4) { const k = Math.min(1, b.age / .05) * Math.exp(-b.age * 2.3) * .9; flash.add(A.V(...b.c).multiplyScalar(k)); } });
      for (const z of A.zones) if (z.w) { const d = Math.max(0, Math.abs(z.k - A.state.zone) - 5); z.w.uOpen.value.copy(flash).multiplyScalar(z.q.opens ? 1 / (1 + d) : 0); } },
    draw: () => { const r = A.zones.find(z => z.q.row); if (r?.g) for (const o of r.g.children) { const y = +o.name.slice(5); o.visible = !A.zones.find(z => z.q.year === y)?.on; } },          // rooms that are drawn in full are left out of the simple row
  };
};

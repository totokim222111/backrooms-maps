// The order of the rooms: chance, but the same for the same seed. The first room of the list comes first and again after every third room; the others come out of a bag that is filled anew when it is empty.
export const number = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
export const chance = a => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export class Order {
  constructor(n, seed, round = 3) { this.n = n; this.round = round; this.r = chance(number(seed)); this.list = [0]; this.last = 0; this.bag = []; }
  /** the next room out of the bag. when it is empty all the others go in again, and none comes twice in a row */
  draw() { if (!this.bag.length) { const b = Array.from({length: this.n - 1}, (_, k) => k + 1); for (let k = b.length - 1; k > 0; k--) { const j = Math.floor(this.r() * (k + 1)); [b[k], b[j]] = [b[j], b[k]]; } if (b.length > 1 && b[0] === this.last) b.push(b.shift()); this.bag = b; } return this.last = this.bag.shift(); }
  at(i) { while (this.list.length <= i) { for (let k = Math.min(this.round, this.n - 1); k > 0; k--) this.list.push(this.draw()); this.list.push(0); } return this.list[i]; }
  /** the visitor asks for a room: it comes next, the rest stays as it was, and it does not come twice in a row */
  put(i, k) { this.at(i); if (this.list[i] !== k) this.list.splice(i, 0, k); }
}

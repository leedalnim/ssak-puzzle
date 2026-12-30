/**
 * 새 방식 세 가지의 판 → pixel/modes.json.   node tools/gen_modes.mjs
 * 거품: 어디에 멈추든 처음 자리로 돌아올 수 있어서 막히지 않는 판만.
 * 고양이: 막다른 칸이 없고, 아무렇게나 돌아다닌 뒤에도 풀리는 판만.
 * 물건은 한 판에 셋까지, 셋 다 다른 것으로(같은 물건이 되풀이되면 지저분하다).
 * 한붓: 모든 칸을 한 번씩만 지나는 길이 있되, 뒤로 갈수록 그 길이 드문 판.
 */
import fs from 'node:fs'; import { slides, foamWay, catWay, catStep, WAY } from '../pixel/modes.js';
const N = 5, ALL = [...Array(25).keys()]; let seed = 20261230; const rnd = (n) => (seed = seed * 16807 % 2147483647) % n;
const freeIn = (w) => (x, y) => x >= 0 && y >= 0 && x < N && y < N && !w.has(y * N + x), XY = (c) => [c % N, Math.floor(c / N)];
const twin = (w) => { let best = ''; for (let t = 0; t < 8; t++) { const a = ALL.map(i => { let [x, y] = XY(i); if (t & 1) x = 4 - x; if (t & 2) y = 4 - y; if (t & 4) [x, y] = [y, x]; return w.has(y * N + x) ? '#' : '.'; }).join(''); if (a > best) best = a; } return best; };   // 돌리거나 뒤집은 판은 같은 판
const walls = (n) => { const w = new Set(); while (w.size < n) w.add(rnd(25)); return w; }, cellsOf = (w) => ALL.filter(i => !w.has(i)), spot = (w) => { let s; do s = rnd(25); while (w.has(s)); return s; };
const joined = (w) => { const f = freeIn(w), c = cellsOf(w), s = new Set([c[0]]), q = [c[0]]; while (q.length) { const [x, y] = XY(q.pop()); for (const [a, b] of Object.values(WAY)) { const e = (y + b) * N + x + a; if (f(x + a, y + b) && !s.has(e)) { s.add(e); q.push(e); } } } return s.size === c.length; };
const exits = (f, c) => { const [x, y] = XY(c); return Object.values(WAY).filter(([a, b]) => f(x + a, y + b)).length; };
const make = {
  foam() {
    const w = walls(2 + rnd(2)), s = spot(w), f = freeIn(w), to = slides(f, ...XY(s)), keys = Object.keys(to).map(Number); if (keys.length < 5) return;
    let all = 1 << s; for (const k of keys) for (const e of to[k]) all |= e[2]; if (cellsOf(w).some(i => !(all >> i & 1))) return;
    const home = new Set([s]); for (let more = true; more;) { more = false; for (const k of keys) if (!home.has(k) && to[k].some(e => home.has(e[1]))) { home.add(k); more = true; } } if (home.size < keys.length) return;
    let way = foamWay(f, ...XY(s), all & ~(1 << s)), dirt = all & ~(1 << s); const cut = 3 + rnd(12);   // 앞쪽 판은 몇 번만 밀면 되게 거품을 덜 깐다
    if (cut < way.length) { dirt = 0; let c = s; for (const k of way.slice(0, cut)) { const e = to[c].find(q => q[0] === k); dirt |= e[2]; c = e[1]; } dirt &= ~(1 << s); way = foamWay(f, ...XY(s), dirt); }
    return { w, s, way, dirt, hard: way.length };
  },
  cat() {
    const w = walls(2 + rnd(2)), f = freeIn(w), c = cellsOf(w); if (!joined(w) || c.some(i => exits(f, i) < 2)) return; const s = spot(w), k = spot(w); if (s === k || Math.abs(s % N - k % N) + Math.abs(Math.floor(s / N) - Math.floor(k / N)) < 3) return;
    const some = 4 + rnd(7), all = c.reduce((m, i) => rnd(10) < some || i === k ? m | 1 << i : m, 0) & ~(1 << s), way = catWay(f, s, k, all, 1); if (!way) return;
    for (let t = 0; t < 6; t++) { let h = s, q = k, l = all; for (let i = 0; i < 40; i++) { const r = catStep(f, h, q, Object.values(WAY)[rnd(4)]); if (!r) continue; l &= ~(1 << r[0]); if (r[1] !== q) l |= 1 << r[1]; [h, q] = r; } if (!catWay(f, h, q, l)) return; }
    return { w, s, k, way, dirt: all, hard: way.length };
  },
  rub() {
    const w = walls(2 + rnd(2)), c = cellsOf(w), f = freeIn(w), s = spot(w); if (!joined(w)) return; let wins = 0, dead = 0, way = null; const full = c.reduce((m, i) => m | 1 << i, 0);
    const go = (h, m, p) => { if (m === full) { wins++; way ||= p; return; } const [x, y] = XY(h); let n = 0; for (const k in WAY) { const a = x + WAY[k][0], b = y + WAY[k][1], e = b * N + a; if (f(a, b) && !(m >> e & 1)) { n++; go(e, m | 1 << e, [...p, k]); } } if (!n) dead++; }; go(s, 1 << s, []);
    if (!wins) return; return { w, s, way, hard: Math.round(Math.log2((wins + dead) / wins) * 10) };   // 아무 길이나 갔을 때 막힐 확률
  },
};
const TRY = { foam: 90000, cat: 14000, rub: 15000 }, WANT = { foam: [3, 5, 7, 9, 12], cat: [8, 12, 16, 20, 25], rub: [32, 45, 58, 72, 90] }, WALLS = { foam: [2, 3], cat: [2, 3], rub: [2, 3] }, out = {};
for (const m of process.argv[2] ? [process.argv[2]] : ['foam', 'cat', 'rub']) {
  const pool = [], seen = new Set(), t0 = Date.now(); for (let t = 0; t < TRY[m] && Date.now() - t0 < 40000; t++) { const q = make[m](); if (!q) continue; const id = twin(q.w); if (seen.has(id)) continue; seen.add(id); pool.push(q); }
  const tally = {}; pool.forEach(q => { tally[q.hard] = (tally[q.hard] || 0) + 1; }); console.log(m, pool.length, '판', JSON.stringify(tally), Date.now() - t0, 'ms');
  out[m] = WANT[m].map(h => { const near = pool.filter(q => q.w.size >= WALLS[m][0] && q.w.size <= WALLS[m][1]).sort((a, b) => Math.abs(a.hard - h) - Math.abs(b.hard - h)), q = near[rnd(Math.min(4, near.length))]; pool.splice(pool.indexOf(q), 1);
    const [x, y] = XY(q.s); console.log(ALL.map(i => (q.w.has(i) ? '#' : i === q.s ? '나' : i === q.k ? '냥' : '.') + (i % 5 === 4 ? '/' : '')).join(''), q.hard, q.way.length);
    return { grid: [...Array(N)].map((_, b) => [...Array(N)].map((_, a) => q.dirt ? q.dirt >> b * N + a & 1 : +!q.w.has(b * N + a))), start: { x, y }, ...(q.k >= 0 ? { cat: { x: q.k % N, y: Math.floor(q.k / N) } } : {}), obstacles: [...q.w].sort((a, b) => a - b).map((e, j) => ({ x: e % N, y: Math.floor(e / N), type: j % 3 })), way: q.way.length }; });
}
if (!process.argv[2]) fs.writeFileSync('pixel/modes.json', JSON.stringify(out).replace(/\{"grid"/g, '\n{"grid"') + '\n');

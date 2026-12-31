/**
 * 하드모드 120판 → pixel/modes.json { 장소 번호: [판…] }.   node --experimental-default-type=module tools/gen_modes.mjs
 * 거품: 닦은 칸에도 막혀 멈춘다. 뒤로 갈수록 풀리는 길이 드문 판.
 * 고양이: 벽에 몇 번 막히면 잠든다(nap 1~3). 막다른 칸이 없고, 아무렇게나 돌아다닌 뒤에도 풀리는 판만.
 * 물건은 한 판에 셋까지, 셋 다 다른 것으로(같은 물건이 되풀이되면 지저분하다).
 * 한붓: 모든 칸을 한 번씩만 지나는 길이 있되, 뒤로 갈수록 그 길이 드문 판.
 */
import fs from 'node:fs'; import { glide, foamWay, catWay, catStep, WAY } from '../pixel/modes.js';
const N = 5, ALL = [...Array(25).keys()]; let seed = 20261230; const rnd = (n) => (seed = seed * 16807 % 2147483647) % n;
const freeIn = (w) => (x, y) => x >= 0 && y >= 0 && x < N && y < N && !w.has(y * N + x), XY = (c) => [c % N, Math.floor(c / N)];
const twin = (w) => { let best = ''; for (let t = 0; t < 8; t++) { const a = ALL.map(i => { let [x, y] = XY(i); if (t & 1) x = 4 - x; if (t & 2) y = 4 - y; if (t & 4) [x, y] = [y, x]; return w.has(y * N + x) ? '#' : '.'; }).join(''); if (a > best) best = a; } return best; };   // 돌리거나 뒤집은 판은 같은 판
const walls = (n) => { const w = new Set(); while (w.size < n) w.add(rnd(25)); return w; }, cellsOf = (w) => ALL.filter(i => !w.has(i)), spot = (w) => { let s; do s = rnd(25); while (w.has(s)); return s; };
const joined = (w) => { const f = freeIn(w), c = cellsOf(w), s = new Set([c[0]]), q = [c[0]]; while (q.length) { const [x, y] = XY(q.pop()); for (const [a, b] of Object.values(WAY)) { const e = (y + b) * N + x + a; if (f(x + a, y + b) && !s.has(e)) { s.add(e); q.push(e); } } } return s.size === c.length; };
const exits = (f, c) => { const [x, y] = XY(c); return Object.values(WAY).filter(([a, b]) => f(x + a, y + b)).length; };
const make = {
  foam() {
    const w = walls(1 + rnd(3)), c = cellsOf(w), s = spot(w); if (!joined(w)) return; const all = c.reduce((m, i) => m | 1 << i, 0) & ~(1 << s), way = foamWay(...XY(s), all); if (!way) return;
    let wins = 0, dead = 0, forks = 0; const go = (h, l) => { if (!l) { wins++; return; } let n = 0; for (const k in WAY) { const p = glide((a, b) => a >= 0 && b >= 0 && a < N && b < N && l >> b * N + a & 1, ...XY(h), ...WAY[k]); if (!p.length) continue; n++; const [a, b] = p[p.length - 1]; go(b * N + a, p.reduce((m, [u, v]) => m & ~(1 << v * N + u), l)); } if (!n) dead++; }; go(s, all);
    return { w, s, way, hard: Math.round((wins + dead) / wins) };   // 아무렇게나 밀었을 때 몇 번에 한 번 풀리나
  },
  cat() {
    const w = walls(2 + rnd(2)), f = freeIn(w), c = cellsOf(w); if (!joined(w) || c.some(i => exits(f, i) < 2)) return; const s = spot(w), k = spot(w); if (s === k || Math.abs(s % N - k % N) + Math.abs(Math.floor(s / N) - Math.floor(k / N)) < 3) return;
    const some = 2 + rnd(7), nap = 1 + rnd(3), all = c.reduce((m, i) => rnd(10) < some || i === k ? m | 1 << i : m, 0) & ~(1 << s), way = catWay(f, s, k, all, nap, 1, 60000); if (!way) return;
    for (let t = 0; t < 8; t++) { let h = s, q = k, l = all, z = nap; for (let i = 0; i < 30; i++) { const r = catStep(f, h, q, Object.values(WAY)[rnd(4)], z); if (!r) continue; l &= ~(1 << r[0]); if (r[1] !== q) l |= 1 << r[1]; [h, q, z] = r; } if (!catWay(f, h, q, l, z, 3, 60000)) return; }
    return { w, s, k, nap, way, dirt: all, hard: way.length };
  },
  rub() {
    const w = walls(2 + rnd(2)), c = cellsOf(w), f = freeIn(w), s = spot(w); if (!joined(w)) return; let wins = 0, dead = 0, way = null; const full = c.reduce((m, i) => m | 1 << i, 0);
    const go = (h, m, p) => { if (m === full) { wins++; way ||= p; return; } const [x, y] = XY(h); let n = 0; for (const k in WAY) { const a = x + WAY[k][0], b = y + WAY[k][1], e = b * N + a; if (f(a, b) && !(m >> e & 1)) { n++; go(e, m | 1 << e, [...p, k]); } } if (!n) dead++; }; go(s, 1 << s, []);
    if (!wins) return; return { w, s, way, hard: Math.round(Math.log2((wins + dead) / wins) * 10) };   // 아무 길이나 갔을 때 막힐 확률
  },
};
// 장소마다: 방식, 판마다 바라는 어려움(거품·한붓은 아무렇게나 갔을 때 몇 번에 한 번 풀리나, 고양이는 가장 짧은 걸음 수), 고양이가 몇 번 막히면 자나
const ramp = (a, b, n) => [...Array(n)].map((_, i) => Math.round(a + (b - a) * (i / (n - 1)) ** 1.2)), naps = (n, ...t) => [...Array(n)].map((_, i) => 1 + t.filter(q => i >= q).length);
const PLAN = { 2: ['cat', ramp(6, 20, 20), naps(20, 7, 14)], 4: ['foam', ramp(1, 11, 20)], 6: ['cat', ramp(7, 21, 20), naps(20, 6, 13)], 7: ['foam', ramp(2, 14, 20)], 8: ['rub', ramp(28, 85, 20)], 9: ['cat', ramp(8, 23, 20), naps(20, 5, 12)] };
const TRY = { foam: 200000, cat: 160000, rub: 15000 }, pools = {}, out = {};
for (const m of ['foam', 'cat', 'rub']) {
  const pool = pools[m] = [], seen = new Set(), t0 = Date.now(); for (let t = 0; t < TRY[m]; t++) { const q = make[m](); if (!q) continue; const id = twin(q.w) + (m === 'cat' ? q.nap : ''); if (seen.has(id)) continue; seen.add(id); pool.push(q); }
  console.log(m, pool.length, '판', Date.now() - t0, 'ms');
}
for (const [area, [m, want, nap]] of Object.entries(PLAN)) {
  const pool = pools[m], got = want.map((h, i) => { const near = pool.filter(q => !nap || q.nap === nap[i]).sort((a, b) => Math.abs(a.hard - h) - Math.abs(b.hard - h)), q = near[0]; pool.splice(pool.indexOf(q), 1); return q; });
  console.log(area, m, got.map(q => (q.nap ? `${q.hard}(${q.nap})` : `${q.hard}`)).join(' '));
  out[area] = got.map((q, i) => { const [x, y] = XY(q.s);
    return { mode: m, grid: [...Array(N)].map((_, b) => [...Array(N)].map((_, a) => q.dirt ? q.dirt >> b * N + a & 1 : +!q.w.has(b * N + a))), start: { x, y }, ...(q.k >= 0 ? { cat: { x: q.k % N, y: Math.floor(q.k / N), nap: q.nap } } : {}), obstacles: [...q.w].sort((a, b) => a - b).map((e, j) => ({ x: e % N, y: Math.floor(e / N), type: (j + i) % 3 })), way: q.way.length }; });
}
fs.writeFileSync('pixel/modes.json', JSON.stringify(out).replace(/\{"mode"/g, '\n{"mode"') + '\n');

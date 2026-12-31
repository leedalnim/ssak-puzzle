/**
 * 하드모드 120판 → pixel/modes.json { 장소 번호: [판…] }.   node --experimental-default-type=module tools/gen_modes.mjs [foam|cat|rub]
 * 손은 적게, 머리는 더: 거품·한붓은 두 겹 칸을 섞어, 걸음은 조금 늘고 풀리는 길은 확 드문 판을 고른다. 처음 몇 판은 한 겹뿐.
 * 고양이: 벽에 몇 번 막히면 잠들고 다섯 걸음 뒤에 깬다. 막다른 칸이 없고, 아무렇게나 돌아다닌 뒤에도 풀리는 판만.
 * 물건은 한 판에 셋까지, 셋 다 다른 것으로. 돌리거나 뒤집어 같은 판은 한 번만 쓴다.
 */
import fs from 'node:fs'; import { catWay, catStep, WAY } from '../pixel/modes.js';
const N = 5, ALL = [...Array(25).keys()]; let seed = 20261230; const rnd = (n) => (seed = seed * 16807 % 2147483647) % n;
const freeIn = (w) => (x, y) => x >= 0 && y >= 0 && x < N && y < N && !w.has(y * N + x), XY = (c) => [c % N, Math.floor(c / N)];
const twin = (w) => { let best = ''; for (let t = 0; t < 8; t++) { const a = ALL.map(i => { let [x, y] = XY(i); if (t & 1) x = 4 - x; if (t & 2) y = 4 - y; if (t & 4) [x, y] = [y, x]; return w.has(y * N + x) ? '#' : '.'; }).join(''); if (a > best) best = a; } return best; };   // 돌리거나 뒤집은 판은 같은 판
const walls = (n) => { const w = new Set(); while (w.size < n) w.add(rnd(25)); return w; }, cellsOf = (w) => ALL.filter(i => !w.has(i)), spot = (w) => { let s; do s = rnd(25); while (w.has(s)); return s; };
const joined = (w) => { const f = freeIn(w), c = cellsOf(w), s = new Set([c[0]]), q = [c[0]]; while (q.length) { const [x, y] = XY(q.pop()); for (const [a, b] of Object.values(WAY)) { const e = (y + b) * N + x + a; if (f(x + a, y + b) && !s.has(e)) { s.add(e); q.push(e); } } } return s.size === c.length; };
const exits = (f, c) => { const [x, y] = XY(c); return Object.values(WAY).filter(([a, b]) => f(x + a, y + b)).length; };
/** 아무렇게나 했을 때 풀릴 확률과 가장 짧은 수. g: 칸마다 남은 겹 */
function odds(mode, g, h, cap) {
  const memo = new Map(); let over = false;
  const go = (g, h) => {
    if (over) return [0, 99]; if (g.every(v => !v)) return [1, 0]; const id = h + g.join(''); if (memo.has(id)) return memo.get(id); if (memo.size > cap) { over = true; return [0, 99]; } let n = 0, p = 0, d = 99;
    for (const [a, b] of Object.values(WAY)) { let [x, y] = XY(h), t = null; while (x + a >= 0 && y + b >= 0 && x + a < N && y + b < N && (t || g)[(y + b) * N + x + a] > 0) { t ||= g.slice(); x += a; y += b; t[y * N + x]--; if (mode === 'rub') break; } if (!t) continue; n++; const r = go(t, y * N + x); p += r[0]; d = Math.min(d, r[1] + 1); }
    const r = [n ? p / n : 0, d]; memo.set(id, r); return r;
  };
  const r = go(g, h); return over || !r[0] ? null : { hard: 1 / r[0], way: r[1] };
}
const layered = (mode, ws, most, cap) => {
  const w = walls(ws), s = spot(w); if (!joined(w)) return; const two = rnd(most + 1), c = cellsOf(w).filter(i => i !== s), g = ALL.map(i => +(!w.has(i) && i !== s)); for (let k = 0; k < two;) { const i = c[rnd(c.length)]; if (g[i] === 1) { g[i] = 2; k++; } }
  const r = odds(mode, g, s, cap); return r && { w, s, two, g, ...r };
};
const make = {
  foam: () => layered('foam', 1 + rnd(3), 5, 20000),
  rub: () => layered('rub', 2 + rnd(2), 3, 12000),
  cat() {
    const w = walls(2 + rnd(2)), f = freeIn(w), c = cellsOf(w); if (!joined(w) || c.some(i => exits(f, i) < 2)) return; const s = spot(w), k = spot(w); if (s === k || Math.abs(s % N - k % N) + Math.abs(Math.floor(s / N) - Math.floor(k / N)) < 3) return;
    const some = 2 + rnd(7), nap = 1 + rnd(3), all = c.reduce((m, i) => rnd(10) < some || i === k ? m | 1 << i : m, 0) & ~(1 << s), way = catWay(f, s, k, all, nap, nap, 1, 40000); if (!way) return;
    for (let t = 0; t < 4; t++) { let h = s, q = k, l = all, z = nap; for (let i = 0; i < 30; i++) { const r = catStep(f, h, q, Object.values(WAY)[rnd(4)], z, nap); if (!r) continue; l &= ~(1 << r[0]); if (r[1] !== q) l |= 1 << r[1]; [h, q, z] = r; } if (!catWay(f, h, q, l, z, nap, 3, 60000)) return; }
    return { w, s, k, nap, way: way.length, dirt: all, hard: way.length };
  },
};
// 장소마다: 방식, 판마다 바라는 어려움(거품·한붓은 아무렇게나 갔을 때 몇 번에 한 번 풀리나, 고양이는 가장 짧은 걸음 수), 두 겹 칸 수나 고양이가 몇 번 막히면 자나
const ramp = (a, b) => [...Array(20)].map((_, i) => a + (b - a) * (i / 19) ** 1.2), climb = (a, b) => ramp(Math.log(a), Math.log(b)).map(Math.exp), by = (from, ...t) => [...Array(20)].map((_, i) => from + t.filter(q => i >= q).length);
const PLAN = { 2: ['cat', ramp(7, 21), by(1, 7, 14)], 4: ['foam', climb(1.5, 60), by(0, 3, 6, 10, 15)], 6: ['cat', ramp(8, 22), by(1, 6, 13)], 7: ['foam', climb(3, 90), by(0, 2, 4, 8, 12, 17)], 8: ['rub', climb(9, 400), by(0, 5, 10, 16)], 9: ['cat', ramp(9, 24), by(1, 5, 12)] };
const SEC = { foam: 25, cat: 45, rub: 40 }, pools = {}, only = process.argv[2], made = {};
for (const m of ['foam', 'cat', 'rub'].filter(m => !only || m === only)) {
  const pool = pools[m] = [], t0 = Date.now(); let t = 0; for (; Date.now() - t0 < SEC[m] * 1000; t++) { const q = make[m](); if (q) pool.push(q); }
  console.log(m, t, '번에', pool.length, '판');
}
const used = new Set();
for (const [area, [m, want, step]] of Object.entries(PLAN)) {
  if (!pools[m]) continue; const got = want.map((h, i) => {   // 바라는 어려움에 가깝고, 그중 걸음이 적은 판
    const cost = (q) => Math.abs(Math.log(q.hard / h)) + (m === 'cat' ? 0 : q.way * .02), q = pools[m].filter(q => (m === 'cat' ? q.nap : q.two) === step[i] && !used.has(m + twin(q.w))).sort((a, b) => cost(a) - cost(b))[0]; if (!q) throw Error(`${area}-${i + 1} 판이 모자라요`); used.add(m + twin(q.w)); return q; });
  console.log(area, m, got.map((q, i) => `${Math.round(q.hard)}/${q.way}(${step[i]})`).join(' '));
  made[area] = got.map((q, i) => { const [x, y] = XY(q.s);
    return { mode: m, grid: [...Array(N)].map((_, b) => [...Array(N)].map((_, a) => q.dirt ? q.dirt >> b * N + a & 1 : b * N + a === q.s ? 1 : q.g[b * N + a])), start: { x, y }, ...(q.k >= 0 ? { cat: { x: q.k % N, y: Math.floor(q.k / N), nap: q.nap } } : {}), obstacles: [...q.w].sort((a, b) => a - b).map((e, j) => ({ x: e % N, y: Math.floor(e / N), type: (j + i) % 3 })), way: q.way }; });
}
const out = { ...JSON.parse(fs.readFileSync('pixel/modes.json')), ...made };
fs.writeFileSync('pixel/modes.json', JSON.stringify(out).replace(/\{"mode"/g, '\n{"mode"') + '\n');

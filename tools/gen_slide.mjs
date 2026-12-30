/**
 * 거품판 40개 → pixel/slide.json. 꽃집·세탁소·문구점·동물병원의 11~20판에 덮어쓴다(원래 판은 stages.json 에 그대로 있다).
 *     node tools/gen_slide.mjs
 * 고르는 기준: 모든 칸을 닦을 수 있고, 어디에 멈추든 처음 자리로 돌아올 수 있어서 막히는 일이 없다.
 */
import fs from 'node:fs'; import { slides, clean } from '../pixel/slide.js';
const N = 5, FIRST = [131, 151, 171, 191], WANT = [[5, 6, 7, 7, 8, 8, 9, 9, 10, 10], [6, 7, 7, 8, 8, 9, 10, 10, 11, 11], [7, 7, 8, 9, 9, 10, 10, 11, 12, 12], [7, 8, 9, 9, 10, 11, 11, 12, 13, 14]];
let seed = 20261230; const rnd = (n) => (seed = seed * 16807 % 2147483647) % n, D = { U: -N, D: N, L: -1, R: 1 };
const twin = (s) => { let best = ''; for (let t = 0; t < 8; t++) { const a = [...Array(25)].map((_, i) => { let x = i % N, y = Math.floor(i / N); if (t & 1) x = 4 - x; if (t & 2) y = 4 - y; if (t & 4) [x, y] = [y, x]; return s[y * N + x]; }).join(''); if (a > best) best = a; } return best; };   // 돌리거나 뒤집은 판은 같은 판
const pool = {}, seen = new Set();
for (let t = 0; t < 400000; t++) {
  const w = new Set(), n = 3 + rnd(5); while (w.size < n) w.add(rnd(25)); let s; do s = rnd(25); while (w.has(s));
  const free = (x, y) => x >= 0 && y >= 0 && x < N && y < N && !w.has(y * N + x), to = slides(free, s % N, Math.floor(s / N)), keys = Object.keys(to).map(Number); if (keys.length < 5) continue;
  let all = 1 << s; for (const k of keys) for (const e of to[k]) all |= e[2]; if ([...Array(25).keys()].some(i => !w.has(i) && !(all >> i & 1))) continue;
  const back = new Set([s]); for (let more = true; more;) { more = false; for (const k of keys) if (!back.has(k) && to[k].some(e => back.has(e[1]))) { back.add(k); more = true; } } if (back.size < keys.length) continue;
  const id = twin([...Array(25).keys()].map(i => w.has(i) ? '#' : '.')); if (seen.has(id)) continue; seen.add(id);
  const way = clean(to, s, all & ~(1 << s)), fork = keys.reduce((a, k) => a + to[k].length, 0) / keys.length; (pool[way.length] ||= []).push({ w: [...w], s, way, fork, all });
}
console.log('찾은 판', Object.entries(pool).map(([k, v]) => `${k}번 ${v.length}`).join(', '));
const out = {};
FIRST.forEach((first, p) => WANT[p].forEach((len, i) => {
  let L = len; while (!pool[L]?.length) L--; pool[L].sort((a, b) => b.fork - a.fork || a.w.length - b.w.length); const [q] = pool[L].splice(rnd(Math.min(12, pool[L].length)), 1), { w, s, way } = q;
  const grid = [...Array(N)].map((_, y) => [...Array(N)].map((_, x) => w.includes(y * N + x) ? 0 : 1)), when = {}; let c = s;
  [...way].forEach((k, j) => { for (let e = c + D[k]; e >= 0 && e < 25 && !(D[k] === 1 && e % N === 0) && !(D[k] === -1 && e % N === 4) && !w.includes(e); e += D[k]) { when[e] ??= j + 1; c = e; } });
  // 물건 셋: 길의 앞·중간·끝쯤에서 처음 지나는 칸. 뒤로 갈수록 여유가 적다
  const cells = Object.entries(when).map(([e, j]) => [+e, j]).filter(([e]) => e !== s).sort((a, b) => a[1] - b[1]), slack = i < 3 ? 4 : i < 7 ? 3 : 2, spots = [.25, .6, .95].map(f => cells[Math.min(cells.length - 1, Math.floor(cells.length * f))]).map(([e, j]) => [e % N, Math.floor(e / N), j + slack]);
  out[first + i] = { grid, start: { x: s % N, y: Math.floor(s / N) }, obstacles: w.sort((a, b) => a - b).map((e, j) => ({ x: e % N, y: Math.floor(e / N), type: j % 3 })), spots, way, par: way.length * 3, time: Math.ceil((way.length * 7 + 25) / 5) * 5 };
}));
fs.writeFileSync('pixel/slide.json', '{\n' + Object.entries(out).map(([k, v]) => `"${k}":${JSON.stringify(v)}`).join(',\n') + '\n}\n');
for (const f of FIRST) console.log(f, [...Array(10)].map((_, i) => out[f + i].way.length).join(' '), '|', [...Array(10)].map((_, i) => out[f + i].obstacles.length).join(' '));

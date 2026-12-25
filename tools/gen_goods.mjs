/**
 * 줍는 물건의 자리와 '고양이가 물어가기까지' 걸음 수 → pixel/goods.json
 *   node tools/gen_goods.mjs
 * 판마다 끝까지 닦는 길을 많이 뽑아, 세 물건을 모두 제때 줍는 길이 꼭 하나는 있게 정한다(그 길이 힌트가 된다).
 * 아무렇게나 닦으면 놓치고, 물건으로 곧장 달려가기만 하면 길이 막히는 자리를 고른다. 뒤로 갈수록 빠듯하다.
 * 결과: { 판: [[[x, y, 걸음], …셋], 'RDLU…' 길] }. 첫 판은 걸음 수 없이 그냥 줍는다.
 */
import fs from 'fs'; import { solve } from '../pixel/solve.js';
const read = (f) => JSON.parse(fs.readFileSync(f)), all = [...read('pixel/room/stages.json'), ...read('pixel/stages.json')], out = {}, D = { R: [1, 0], L: [-1, 0], D: [0, 1], U: [0, -1] };
let seed = 20261225; const rnd = (n) => (seed = seed * 48271 % 2147483647) % n, near = (v, t) => Math.abs(Math.log((v + .01) / (t + .01))), log = [];
for (const st of all) {
  const d = st.grid.map(r => r.slice()), { x: sx, y: sy } = st.start; st.obstacles.forEach(o => { d[o.y][o.x] = 0; }); d[sy][sx]--;
  const cells = [], far = {}, q = [[sx, sy]]; far[[sx, sy]] = 0;
  while (q.length) { const [x, y] = q.shift(); for (const [a, b] of Object.values(D)) { const k = [x + a, y + b]; if (!(k in far) && d[k[1]]?.[k[0]] > 0) { far[k] = far[[x, y]] + 1; q.push(k); cells.push(k); } } }
  const ways = []; for (let i = 0; i < 700; i++) { const p = solve(d, sx, sy, 3000, 1 + rnd(2e9)); if (p) ways.push({ p, at: p.reduce((m, c, i) => { m[c] ??= i + 1; return m; }, {}) }); }
  const len = ways[0].p.length, sub = (st.id - 1) % 20, hard = st.id < 6 ? .1 : Math.min(1, .3 + sub / 40 + (st.id - 1) / 600);   // 장소마다 처음은 조금 쉽게
  const goal = [.5 - .25 * hard, .3 - .2 * hard, .16 - .12 * hard], ok = (w, s) => s.every(([x, y, n]) => w.at[[x, y]] <= n), rush = {};
  /** 물건으로 달려간 다음에도 끝까지 닦을 수 있는 비율 */
  const run = ([x, y, n]) => rush[[x, y, n]] ??= (() => { let hit = 0, good = 0; for (let t = 0; t < 160 && hit < 30; t++) { const e = d.map(r => r.slice()); let a = sx, b = sy, k = 0; while (k < n && (a !== x || b !== y)) { const o = Object.values(D).map(([u, v]) => [a + u, b + v]).filter(([u, v]) => e[v]?.[u] > 0); if (!o.length) break; const c = o.filter(([u, v]) => Math.abs(u - x) + Math.abs(v - y) < Math.abs(a - x) + Math.abs(b - y)), g = c.length && rnd(4) ? c : o; [a, b] = g[rnd(g.length)]; e[b][a]--; k++; } if (a !== x || b !== y) continue; hit++; if (solve(e, a, b, 400)) good++; } return hit ? good / hit : 0; })();
  let best = null;
  for (let t = 0; t < 900; t++) {
    const w = ways[rnd(ways.length)], c = [0, 0, 0].map(() => cells[rnd(cells.length)]); if (new Set(c.map(String)).size < 3) continue;
    c.sort((a, b) => w.at[a] - w.at[b]); if (far[c[0]] < 3 || c.some((a, i) => c.some((b, j) => i < j && Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) < 2))) continue;
    const s = c.map(k => [...k, w.at[k] + rnd(hard < .2 ? 5 : 3)]); if (s[0][2] > len * .5 || s[2][2] > len * .75 || s[2][2] < s[1][2] || s[1][2] < s[0][2]) continue;
    const p = [1, 2, 3].map(n => ways.filter(v => ok(v, s.slice(0, n))).length / ways.length), cost = near(p[0], goal[0]) * 1.5 + near(p[1], goal[1]) + near(p[2], goal[2]);
    if (best && cost > best.cost) continue; const r = run(s[0]), c2 = cost + near(r, .65 - .3 * hard) * .8; if (!best || c2 < best.cost) best = { cost: c2, s, p, r, w };
  }
  let x = sx, y = sy; const path = best.w.p.map(([a, b]) => { const k = Object.keys(D).find(k => D[k][0] === a - x && D[k][1] === b - y); x = a; y = b; return k; }).join('');
  out[st.id] = [best.s.map(([x, y, n]) => (st.id === 1 ? [x, y] : [x, y, n])), path]; log.push([st.id, best.s.map(v => v[2]).join('/'), ...best.p, best.r]);
}
fs.writeFileSync('pixel/goods.json', '{\n' + Object.entries(out).map(([k, v]) => `"${k}":${JSON.stringify(v)}`).join(',\n') + '\n}\n');
for (let a = 0; a < 6; a++) for (const [n, l] of [['앞', log.slice(a * 20, a * 20 + 10)], ['뒤', log.slice(a * 20 + 10, a * 20 + 20)]]) console.log(`장소 ${a} ${n} 열 판: 아무렇게나 닦아 주울 확률 1개 ${avg(l, 2)} 2개 ${avg(l, 3)} 3개 ${avg(l, 4)} · 곧장 달려가도 되는 비율 ${avg(l, 5)}`);
function avg(l, i) { return Math.round(l.reduce((a, v) => a + v[i], 0) / l.length * 100) + '%'; }
console.log(log.filter((_, i) => i % 9 === 0).map(v => `${v[0]}판 ${v[1]}`).join(' · '));

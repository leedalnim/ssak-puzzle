// 거품판 길 찾기: 한 번 밀면 벽이나 물건에 닿을 때까지 미끄러진다. 닦은 칸도 다시 지나갈 수 있다.
// 게임(힌트)과 tools/gen_slide.mjs 가 함께 쓴다
const N = 5, WAY = { U: [0, -1], R: [1, 0], D: [0, 1], L: [-1, 0] };
/** (x, y) 에서 한쪽으로 밀었을 때 지나는 칸들. free(x, y): 갈 수 있는 칸인가 */
export function glide(free, x, y, dx, dy) { const a = []; while (free(x + dx, y + dy)) { x += dx; y += dy; a.push([x, y]); } return a; }
/** 멈출 수 있는 자리마다 갈 수 있는 곳. to[칸] = [[글자, 닿는 칸, 지나는 칸들(비트)], …] */
export function slides(free, x, y) {
  const to = {}, q = [y * N + x];
  while (q.length) { const c = q.pop(); if (to[c]) continue; to[c] = []; for (const k in WAY) { const p = glide(free, c % N, Math.floor(c / N), ...WAY[k]); if (!p.length) continue; const [a, b] = p[p.length - 1], e = b * N + a; to[c].push([k, e, p.reduce((m, [u, v]) => m | 1 << v * N + u, 0)]); q.push(e); } }
  return to;
}
/** 남은 칸(비트)을 모두 닦는 가장 짧은 길을 글자로. 없으면 null */
export function clean(to, start, left) {
  if (!left) return ''; let now = [[start, left, null, '']]; const seen = new Set([start * 33554432 + left]);
  while (now.length) { const next = []; for (const s of now) for (const [k, e, m] of to[s[0]]) { const l = s[1] & ~m, id = e * 33554432 + l; if (seen.has(id)) continue; const n = [e, l, s, k]; if (!l) { let w = ''; for (let q = n; q[2]; q = q[2]) w = q[3] + w; return w; } seen.add(id); next.push(n); } now = next; }
  return null;
}

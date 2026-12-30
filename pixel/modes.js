// 새 방식 세 가지의 길 찾기: 거품(foam), 고양이 발자국(cat), 한붓 지우개(rub).
// 게임(힌트)과 tools/gen_modes.mjs 가 함께 쓴다. 한붓 지우개는 원래 규칙(solve.js)과 같다
const N = 5; export const WAY = { up: [0, -1], right: [1, 0], down: [0, 1], left: [-1, 0] };
/** 거품: (x, y) 에서 한쪽으로 밀었을 때 지나는 칸들. free(x, y) 는 갈 수 있는 칸인가 */
export function glide(free, x, y, dx, dy) { const a = []; while (free(x + dx, y + dy)) { x += dx; y += dy; a.push([x, y]); } return a; }
/** 멈출 수 있는 자리마다 갈 수 있는 곳. to[칸] = [[방향, 닿는 칸, 지나는 칸들(비트)], …] */
export function slides(free, x, y) {
  const to = {}, q = [y * N + x];
  while (q.length) { const c = q.pop(); if (to[c]) continue; to[c] = []; for (const k in WAY) { const p = glide(free, c % N, Math.floor(c / N), ...WAY[k]); if (!p.length) continue; const [a, b] = p[p.length - 1], e = b * N + a; to[c].push([k, e, p.reduce((m, [u, v]) => m | 1 << v * N + u, 0)]); q.push(e); } }
  return to;
}
const back = (n) => { const w = []; for (; n.from; n = n.from) w.push(n.k); return w.reverse(); };
/** 거품: 남은 칸(비트)을 모두 닦는 가장 짧은 길. 방향 이름의 배열, 없으면 null */
export function foamWay(free, x, y, left) {
  if (!left) return []; const to = slides(free, x, y), at = y * N + x; let now = [{ c: at, l: left }]; const seen = new Set([at * 33554432 + left]);
  while (now.length) { const next = []; for (const s of now) for (const [k, e, m] of to[s.c]) { const l = s.l & ~m, id = e * 33554432 + l; if (seen.has(id)) continue; const n = { c: e, l, from: s, k }; if (!l) return back(n); seen.add(id); next.push(n); } now = next; }
  return null;
}
/** 고양이: 내가 (dx, dy) 로 가면 고양이는 반대로 한 칸. 막히면 제자리. 못 가는 걸음이면 null */
export function catStep(free, h, c, [dx, dy]) {
  const x = h % N + dx, y = Math.floor(h / N) + dy; if (!free(x, y) || y * N + x === c) return null;
  const a = c % N - dx, b = Math.floor(c / N) - dy, go = free(a, b) && !(a === x && b === y); return [y * N + x, go ? b * N + a : c];
}
/** 고양이: 고양이가 앉은 칸만 빼고 다 닦는 길. 남은 칸이 적은 쪽부터 살핀다(w 가 0 이면 가장 짧은 길) */
export function catWay(free, h, c, left, w = 2, most = 400000) {
  const seen = new Set(), box = [], id = (n) => (n.h * 25 + n.c) * 33554432 + n.l; let f = 0;
  const put = (n) => { let k = 0; for (let v = n.l & ~(1 << n.c); v; v &= v - 1) k++; const g = n.g + k * w; (box[g] ||= []).push(n); f = Math.min(f, g); return !k; };
  const first = { h, c, l: left, g: 0 }; if (put(first)) return []; seen.add(id(first));
  for (; f < box.length; f++) while (box[f]?.length) {
    const s = box[f].pop(); if (seen.size > most) return null;
    for (const k in WAY) { const r = catStep(free, s.h, s.c, WAY[k]); if (!r) continue; let l = s.l & ~(1 << r[0]); if (r[1] !== s.c) l |= 1 << r[1]; const n = { h: r[0], c: r[1], l, g: s.g + 1, from: s, k }, q = id(n); if (seen.has(q)) continue; seen.add(q); if (put(n)) return back(n); }
  }
  return null;
}

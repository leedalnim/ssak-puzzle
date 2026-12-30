// 새 방식 세 가지의 길 찾기: 거품(foam), 고양이 발자국(cat), 한붓 지우개(rub).
// 게임(힌트)과 tools/gen_modes.mjs 가 함께 쓴다
const N = 5; export const WAY = { up: [0, -1], right: [1, 0], down: [0, 1], left: [-1, 0] };
/** 거품: (x, y) 에서 한쪽으로 밀었을 때 지나는 칸들. free(x, y) 는 거품이 남은 칸인가 */
export function glide(free, x, y, dx, dy) { const a = []; while (free(x + dx, y + dy)) { x += dx; y += dy; a.push([x, y]); } return a; }
const back = (n) => { const w = []; for (; n.from; n = n.from) w.push(n.k); return w.reverse(); };
/** 거품: 닦은 칸은 벽이 된다. 남은 칸(비트)을 모두 닦는 길. 방향 이름의 배열, 없으면 null */
export function foamWay(x, y, left, bad = new Set()) {
  if (!left) return []; const id = (y * N + x) * 33554432 + left; if (bad.has(id)) return null; const on = (l) => (a, b) => a >= 0 && b >= 0 && a < N && b < N && l >> b * N + a & 1;
  for (const k in WAY) { const p = glide(on(left), x, y, ...WAY[k]); if (!p.length) continue; const [a, b] = p[p.length - 1], w = foamWay(a, b, p.reduce((m, [u, v]) => m & ~(1 << v * N + u), left), bad); if (w) return [k, ...w]; }
  bad.add(id); return null;
}
/** 고양이: 내가 (dx, dy) 로 가면 고양이는 반대로 한 칸. 막히면 제자리에서 졸음이 하나 준다. nap 이 0 이면 잠들어 움직이지 않는다. 못 가는 걸음이면 null */
export function catStep(free, h, c, [dx, dy], nap) {
  const x = h % N + dx, y = Math.floor(h / N) + dy; if (!free(x, y) || y * N + x === c) return null;
  if (!nap) return [y * N + x, c, 0]; const a = c % N - dx, b = Math.floor(c / N) - dy, go = free(a, b) && !(a === x && b === y); return [y * N + x, go ? b * N + a : c, go ? nap : nap - 1];
}
/** 고양이: 고양이가 앉은 칸만 빼고 다 닦는 길. 남은 칸이 적은 쪽부터 살핀다(w 가 0 이면 가장 짧은 길) */
export function catWay(free, h, c, left, nap, w = 2, most = 400000) {
  const seen = new Set(), box = [], id = (n) => ((n.h * 25 + n.c) * 8 + n.z) * 33554432 + n.l; let f = 0;
  const put = (n) => { let k = 0; for (let v = n.l & ~(1 << n.c); v; v &= v - 1) k++; const g = n.g + k * w; (box[g] ||= []).push(n); f = Math.min(f, g); return !k; };
  const first = { h, c, z: nap, l: left, g: 0 }; if (put(first)) return []; seen.add(id(first));
  for (; f < box.length; f++) while (box[f]?.length) {
    const s = box[f].pop(); if (seen.size > most) return null;
    for (const k in WAY) { const r = catStep(free, s.h, s.c, WAY[k], s.z); if (!r) continue; let l = s.l & ~(1 << r[0]); if (r[1] !== s.c) l |= 1 << r[1]; const n = { h: r[0], c: r[1], z: r[2], l, g: s.g + 1, from: s, k }, q = id(n); if (seen.has(q)) continue; seen.add(q); if (put(n)) return back(n); }
  }
  return null;
}
/** 한붓 지우개: 남은 칸을 한 번씩만 밟는 길. solve.js 는 가끔 놓치므로 빠짐없이 살핀다. 방향 이름의 배열, 없으면 null */
export function rubWay(x, y, left, bad = new Set()) {
  if (!left) return []; const id = (y * N + x) * 33554432 + left; if (bad.has(id)) return null;
  for (const k in WAY) { const a = x + WAY[k][0], b = y + WAY[k][1]; if (a < 0 || b < 0 || a >= N || b >= N || !(left >> b * N + a & 1)) continue; const w = rubWay(a, b, left & ~(1 << b * N + a), bad); if (w) return [k, ...w]; }
  bad.add(id); return null;
}

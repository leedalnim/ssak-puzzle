// 한붓 길 찾기. 게임(힌트·갈림길)과 tools/gen_goods.mjs 가 함께 쓴다
const N = 5;
/**
 * (hx, hy) 에서 남은 칸 d 를 모두 닦는 길. 못 찾으면 null.
 * 걸어 보며 찾지 않는다. 칸마다 '들어오는 횟수 = 나가는 횟수'가 되게 화살표를 먼저 깔고(안 되면 불가능),
 * 화살표가 여러 덩어리로 나뉘어 있으면 하나가 될 때까지 조금씩 바꾼 다음, 한붓에 잇는다.
 */
export function solve(d, hx, hy, tries = 9000, seed = 7) {
  const M = N + 2, Z = M * M, nb = [1, M, -1, -M], g = new Uint8Array(Z), sup = new Int8Array(Z), flow = new Int8Array(Z * 4), used = new Uint8Array(Z), h = (hy + 1) * M + hx + 1, cells = [];
  let sum = 0, odd = 0; const rnd = (n) => (seed = seed * 16807 % 2147483647) % n;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const v = d[y][x], c = (y + 1) * M + x + 1; g[c] = sup[c] = v; if (v) cells.push(c); sum += v; if ((x + y + hx + hy) % 2) odd += v; }
  if (!sum) return []; if (odd - (sum - odd) >> 1) return null;   // 바둑판 색은 번갈아 밟는다
  sup[h]++;                                            // flow[칸*4+k]: k 쪽 이웃에서 이 칸으로 들어오는 횟수, sup: 아직 안 쓴 나가는 횟수
  const feed = (c) => {
    for (let i = 0, r = rnd(4); i < 4; i++) {
      const k = (r + i) % 4, u = c + nb[k]; if (used[u] || !g[u] && u !== h) continue; used[u] = 1;
      if (sup[u] > 0) { sup[u]--; flow[c * 4 + k]++; return true; }
      for (let j = 0, q = rnd(4); j < 4; j++) { const m = (q + j) % 4, w = u - nb[m]; if (w !== c && flow[w * 4 + m] > 0 && feed(w)) { flow[w * 4 + m]--; flow[c * 4 + k]++; return true; } }
    }
    return false;
  };
  for (const c of cells) for (let v = g[c]; v > 0; v--) { used.fill(0); if (!feed(c)) return null; }
  const seen = new Uint8Array(Z), q = [];
  const parts = () => {                                // 화살표로 이어진 덩어리 수
    seen.fill(0); let n = 0;
    for (const s of [h, ...cells]) { if (seen[s]) continue; n++; seen[s] = 1; q.length = 0; q.push(s); while (q.length) { const c = q.pop(); for (let k = 0; k < 4; k++) { const u = c + nb[k]; if (!seen[u] && (flow[c * 4 + k] > 0 || flow[u * 4 + (k + 2) % 4] > 0)) { seen[u] = 1; q.push(u); } } } }
    return n;
  };
  let now = parts();
  for (let t = 0; now > 1 && t < tries; t++) {
    const c = cells[rnd(cells.length)], k = rnd(4); if (!flow[c * 4 + k]) continue;
    const f0 = flow.slice(), s0 = sup.slice(); flow[c * 4 + k]--; sup[c + nb[k]]++; used.fill(0); feed(c);
    const n = parts(); if (n <= now || !rnd(12)) now = n; else { flow.set(f0); sup.set(s0); }
  }
  if (now > 1) return null;
  const stack = [h], out = [];                         // 한붓그리기(오일러 길)
  while (stack.length) { const c = stack[stack.length - 1], k = nb.findIndex((o, i) => flow[(c - o) * 4 + i] > 0); if (k < 0) out.push(stack.pop()); else { flow[(c - nb[k]) * 4 + k]--; stack.push(c - nb[k]); } }
  return out.reverse().slice(1).map(c => [c % M - 1, Math.floor(c / M) - 1]);
}

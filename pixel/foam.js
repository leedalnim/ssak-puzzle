// 거품: 칸마다 그림을 붙이지 않고 판 전체를 한 덩어리로 그린다. 옆 칸의 거품과 이어지고, 가장자리는 뭉게뭉게 둥글다.
// 방울은 칸과 상관없이 흩뿌려 두고, 거품 안에 온전히 들어오는 것만 그린다. 그래서 잘린 방울이 없다(걸친 칸을 닦으면 통째로 터진다)
const T = 29, hex = (c) => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const WHITE = hex('#ffffff'), SOFT = hex('#e9f6fd'), LOW = hex('#b4dbf1'), LINE = hex('#5b9fce'), EDGE = hex('#a3d0ec'), DEEP = hex('#7fb9e0'), SHADE = [40, 84, 120];
const TINT = [['#eef8fe', '#d3ebf9'], ['#fdeff6', '#f7d7e8'], ['#f1effe', '#dcd7f8'], ['#eafaf4', '#cdeee2'], ['#eef8fe', '#d3ebf9']].map(a => a.map(hex));
const ROSE = ['#ffe2ec', '#fbd0df', '#f2aac4'].map(hex), BLUSH = ['#fff3f7', '#f3eaf4', '#d6c0dc'].map(hex), CLOUD = [[-6, -5, 5], [5, -6, 6], [-5, 6, 6], [6, 5, 5], [0, 0, 9], [-9, 1, 4], [9, -1, 4]];
const CLEAR = hex('#d9effb');
// 맑은 방울 도트: o 테두리, w 속, W 반짝임. 작은 것부터
const DROP = [['.oo.', 'oWwo', 'owwo', '.oo.'], ['.ooo.', 'oWWwo', 'oWwwo', 'owwwo', '.ooo.'], ['..ooo..', '.owwwo.', 'owWWwwo', 'owWwwwo', 'owwwwwo', '.owwwo.', '..ooo..']];
const LEFT = [[4, 4, 2], [17, 17, 2], [17, 3, 1], [6, 20, 1], [11, 11, 1], [21, 11, 0], [3, 13, 0]];   // 한 칸에 남는 작은 방울 [왼쪽, 위, 크기]. 타일 한가운데(13.5, 13.5)를 두고 마주 보게
const spread = {};
/** w×h 칸에 흩뿌린 방울 [x, y, 반지름, 색]. 큰 것부터 놓고 틈을 작은 것으로 메운다. 늘 같은 자리 */
function beads(w, h) {
  return spread[w + 'x' + h] ||= (() => {
    let s = 97; const rnd = (n) => (s = s * 16807 % 2147483647) % n, a = [], n = w * h;
    for (const [r, count, gap] of [[7, n * .35, 5], [5, n * .8, 1], [4, n * 1, 0], [3, n * 1.6, 0], [2, n * 2.4, 0], [1, n * 2, 1]]) for (let k = 0, t = 0; k < count && t < 900; t++) {
      const x = 3 + r + rnd(w * T - 6 - r * 2), y = 3 + r + rnd(h * T - 7 - r * 2); if (a.some(([u, v, q]) => Math.hypot(u - x, v - y) < r + q + gap)) continue; a.push([x, y, r, rnd(TINT.length)]); k++;
    }
    return a;
  })();
}
const noise = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
/** cell(x, y) 는 그 칸의 거품 크기 0~1(닦이는 동안 줄어든다). tick 이 바뀌면 방울 몇 개가 살짝 움직인다 */
export function froth(g, w, h, cell, tick = 0, pink = () => 0, rest = () => 0) {
  const PW = w * T, PH = h * T, img = g.createImageData(PW, PH), d = img.data, on = new Uint8Array(PW * PH), at = (x, y) => x >= 0 && y >= 0 && x < w && y < h ? cell(x, y) : 0;
  const put = (i, c, a = 255) => { d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = a; };
  const puff = (cx, cy, r) => { for (let y = Math.max(1, Math.ceil(cy - r)); y <= Math.min(PH - 3, cy + r); y++) for (let x = Math.max(1, Math.ceil(cx - r)); x <= Math.min(PW - 2, cx + r); x++) if (Math.hypot(x - cx, y - cy) <= r) on[y * PW + x] = 1; };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const s = at(x, y); if (!s) continue; const X = x * T + 14, Y = y * T + 14, q = (k) => Math.round(noise(x * 7 + k, y * 5 + k * 3) * 2 - 1), right = Math.min(s, at(x + 1, y)), down = Math.min(s, at(x, y + 1)), both = Math.min(right, down, at(x + 1, y + 1));
    for (const [a, b, r] of [[-6, -6, 6], [5, -6, 7], [-6, 5, 7], [6, 5, 6], [0, 0, 9]]) puff(X + (a + q(a + b)) * s, Y + (b + q(a - b)) * s, r * s);
    if (right) { puff(X + 14, Y - 4, 5.5 * right); puff(X + 15, Y + 4, 5.5 * right); puff(X + 14, Y, 9 * right); }
    if (down) { puff(X - 4, Y + 15, 5.5 * down); puff(X + 4, Y + 14, 5.5 * down); puff(X, Y + 14, 9 * down); }
    if (both) puff(X + 14, Y + 14, 10 * both);
  }
  for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) {
    const i = y * PW + x; if (on[i]) { put(i, !on[i + PW] || !on[i + PW * 2] ? LOW : !on[i + PW * 4] || Math.hypot(x % T - 14, y % T - 14) > 16 ? SOFT : WHITE); continue; }   // 칸이 만나는 귀퉁이만 아주 옅게 눌러 칸을 짐작하게 한다
    if (x && on[i - 1] || x < PW - 1 && on[i + 1] || y && on[i - PW] || y < PH - 1 && on[i + PW]) put(i, LINE); else if (y > 1 && on[i - PW * 2]) put(i, SHADE, 60);
  }
  // 두 겹인 칸은 같은 거품에 분홍빛이 구름 모양으로 돈다
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (pink(x, y) && at(x, y) > .3) for (let b = 0; b < T; b++) for (let a = 0; a < T; a++) {
    const i = (y * T + b) * PW + x * T + a, e = Math.min(...CLOUD.map(([u, v, r]) => Math.hypot(a - 14 - u, b - 14 - v) - r)); if (on[i] && e <= 2) put(i, (e <= 0 ? ROSE : BLUSH)[d[i * 4] === LOW[0] ? 2 : d[i * 4] === SOFT[0] ? 1 : 0]);
  }
  const bead = (cx, cy, r, c) => {
    const [light, dark] = TINT[c];
    if (r === 1) { for (const [a, b] of [[0, -1], [-1, 0], [1, 0], [0, 1]]) put((cy + b) * PW + cx + a, EDGE); put(cy * PW + cx, WHITE); return; }
    for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const e = Math.hypot(a, b); if (e > r + .3) continue; put((cy + b) * PW + cx + a, e > r - .7 ? (a + b > r * .5 ? DEEP : EDGE) : a + b > r * .6 && e > r - 2.2 && r > 2 ? dark : light); }
    const z = r > 4 ? 2 : 1, m = -Math.floor(r / 2); for (let b = 0; b < z; b++) for (let a = 0; a < z; a++) put((cy + m + b) * PW + cx + m + a, WHITE); if (r > 4) { put((cy + m + 2) * PW + cx + m, WHITE); put((cy - m) * PW + cx - m, WHITE); }
  };
  const inside = (x, y, r) => { for (let k = 0; k < 12; k++) { const a = Math.round(x + Math.cos(k * Math.PI / 6) * (r + 1.5)), b = Math.round(y + Math.sin(k * Math.PI / 6) * (r + 1.5)); if (a < 0 || b < 0 || a >= PW || b >= PH || !on[b * PW + a]) return false; } return true; };
  beads(w, h).forEach(([cx, y0, r, c], k) => {
    const cy = y0 - (r < 5 && (k + tick) % 11 === 0 ? 1 : 0); if (inside(cx, cy, r)) bead(cx, cy, r, c);
  });
  const clear = (x, y, k) => DROP[k].forEach((r, b) => [...r].forEach((c, a) => { if (c !== '.') put((y + b) * PW + x + a, c === 'o' ? DEEP : c === 'w' ? CLEAR : WHITE); }));
  // 두 겹 거품의 윗겹을 닦은 자리: 타일이 비치고 작은 방울만 옹기종기 남는다
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = rest(x, y); if (s > .05) LEFT.forEach(([a, b, r], k) => { if (k < LEFT.length * s) clear(x * T + a, y * T + b - ((k + tick) % 5 === 0 ? 1 : 0), r); }); }
  g.putImageData(img, 0, 0);
}

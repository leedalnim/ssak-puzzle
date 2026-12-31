// 도트 버전 — 가로 180px 저해상도 캔버스(방·게임) 위에 HTML 화면(메인·상점·팝업)을 얹는다.
// 그림은 tools/gen_pixel.py 가 만든다. 스테이지·규칙은 본편과 같다.
import { initInput, DIRS } from './input.js?v=85';
import * as Sfx from './sfx.js?v=85';
import { ROOM, RW, RH } from './room.js?v=85';
import { froth } from './foam.js?v=85';
import { solve } from './solve.js?v=85';
import { WAY, glide, foamWay, rubWay, catWay, catStep } from './modes.js?v=85';
import { TEST, HARD, hardOpen, hardDone, ALL, starFrom, coinsFor, STARCOIN, backPay, DAILY, dueDay, checkIn, settle, itemGifts, hidden, save, store, HAIR, WEAR, ACC, seen, isCat, lockOf, waitOf, sawOf, isNew, TOOL, ITEMS, GOAL, have, full, short, progress, give, nextPieces, newTrophies, gifts, starGifts, starsIn, starNeed, suit, PLACE, areaOf, placeOf, pack, unpack, restore, backup, saved, catchUp } from './data.js?v=85';

const V = '?v=85', W = 180, T = 29, N = 5, BX = 17, TOP = 110;   // BX·BY 는 배경의 나무 테두리 안쪽
const MIN_H = 312, MAX_H = 450;                    // 390 기준. 짧은 화면은 벽 위쪽만 잘린다
const FW = 56, FH = 48, AX = 25, AY = 45;          // 주인공 프레임과 발 기준점
const MOVE_MS = 150, WIPE_MS = 260;
const OBS = { books: 0, basket_rd: 1, basket_sq: 1, boxes: 1, plant: 2, stool: 2 };   // 새 장소의 장애물은 번호를 바로 쓴다
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

const $ = (id) => document.getElementById(id);
const el = (tag, cls = '', ...kids) => { const e = document.createElement(tag); e.className = cls; e.append(...kids); return e; };
const MARK = ['play', 'next', 'redo', 'fork', 'home', 'shop', 'note', 'snd', 'help', 'down', 'up', 'copy', 'paste', 'close', 'ok', 'grid', 'skip', 'time', 'back', 'pin', 'share', 'save'];
const mark = (n, k = 1) => n === 'coin' ? pic('coin', 12, 11, k) : cut('ui', MARK.indexOf(n), 11, 11, MARK.length, k);
const btn = (text, fn, cls = '', icon = '') => { const b = el('button', `btn ${cls}`, ...(icon ? [mark(icon, cls.includes('gold') ? 1 : .7)] : []), text);   // 작은 단추의 아이콘은 글자 크기에 맞춘다
  b.type = 'button'; b.onclick = () => { Sfx.unlock(); Sfx.tap(); fn(); }; return b; };
const later = (fn, ms) => setTimeout(fn, ms);
const cv = $('game'), ctx = cv.getContext('2d'), IMG = {}, SRC = {};
const APP = !!(navigator.standalone || matchMedia('(display-mode: standalone)').matches);
let lift = 0, H = 390, OY = 0, BY = 176, stages = [], sols = {}, cur = 0, st, dur, wall, hero, trail, undo, left, timeLeft, elapsed, state = 'title';
let items = [], heist = [], fx = [], wipes = [], guide = null, plan = [], wrong = null, gloom = 0, dusk = 0, P = PLACE[0], last = 0, clock = 0, scene = 'title';

// 1배가 아닌 그림(1.6배 고양이 등)도 도트 한 칸을 화면 픽셀의 정수배로 맞춘다
const SCALE = new Set(), dotName = (k) => `--d${Math.round(k * 100)}`, dotSize = (k) => `${Math.max(1, Math.round(k * unit)) / ratio}px`; let unit = 2, ratio = 1;
const dot = (k) => { if (k === 1) return 'var(--px)'; if (!SCALE.has(k)) { SCALE.add(k); document.documentElement.style.setProperty(dotName(k), dotSize(k)); } return `var(${dotName(k)})`; };
/** 가운데 맞춘 글씨가 반 픽셀에 걸치면 번진다. 그런 줄만 한 픽셀 들여 써서(가운데 정렬이라 반 픽셀 움직인다) 칸에 맞춘다 */
let snap = false, asked = 0;
function crisp() {
  asked = 0; if (!snap) return; const it = document.createTreeWalker($('stage'), NodeFilter.SHOW_TEXT), g = document.createRange(), todo = new Set();
  while (it.nextNode()) {
    if (!it.currentNode.data.trim()) continue; g.selectNodeContents(it.currentNode); const q = g.getClientRects()[0]; if (!q) continue;
    const x = q.left * ratio, off = Math.abs(x - Math.round(x)); if (off < .3) continue;
    let e = it.currentNode.parentElement; while (e && getComputedStyle(e).display === 'inline') e = e.parentElement; if (e) todo.add(e);
  }
  todo.forEach(e => { e.style.textIndent = e.style.textIndent ? '' : `${1 / ratio}px`; });
}
const askCrisp = () => { asked ||= requestAnimationFrame(crisp); };
new MutationObserver(askCrisp).observe($('stage'), { childList: true, subtree: true, characterData: true }); document.fonts?.addEventListener?.('loadingdone', askCrisp);
function fit() {
  const vw = innerWidth, vh = innerHeight;
  let w = Math.min(vw, vw > vh ? vh * W / 390 : vh * W / MIN_H);   // 폰은 폭을 꽉, PC는 폰 비율의 세로 칸
  // 옆이 남는 화면(PC·태블릿)에서는 도트 한 칸을 실제 화면 픽셀의 정수배로 맞춘다. 2.5배면 어떤 칸은 2, 어떤 칸은 3이 되어 얼굴이 깨져 보인다
  const r = devicePixelRatio || 1, wide = w < vw - 1; if (wide) { const u = w / W * r; let k = Math.max(1, Math.round(u)); if (k > u && (W * k / r > vw || vh * r / k < MIN_H)) k--; w = W * Math.max(1, k) / r; }
  $('stage').style.marginLeft = wide ? `${Math.floor((vw - w) / 2 * r) / r}px` : ''; document.body.style.justifyContent = wide ? 'flex-start' : '';
  H = Math.max(MIN_H, Math.min(MAX_H, Math.round(W * vh / w))); OY = H - 390; BY = 176 + OY;
  cv.width = W; cv.height = H; cv.style.width = `${w}px`; cv.style.height = `${w * H / W}px`;
  const root = document.documentElement.style, u = w / W * r; unit = u; ratio = r; snap = wide;
  root.setProperty('--px', `${w / W}px`); root.setProperty('--hp', `${1 / r}px`); SCALE.forEach(k => root.setProperty(dotName(k), dotSize(k)));
  // 글씨도 도트라 글꼴의 한 칸(Galmuri11 은 1/12, Galmuri9 는 1/10)이 화면 픽셀의 정수배여야 또렷하다. 폰은 칸이 촘촘해 그대로 둔다
  for (const n of [6, 7, 8, 9, 10, 12]) {
    let best = [n * u, 'Galmuri11', 9];
    if (wide && u >= 2) for (const [cell, name, cost] of [[12, 'Galmuri11', 0], [10, 'Galmuri9H', n === 9 ? .3 : .08]]) for (let m = 1; m < 12; m++) { const e = Math.abs(Math.log(cell * m / (n * u))) + cost; if (e < best[2]) best = [cell * m, name, e]; }
    root.setProperty(`--f${n}`, `${best[0] / r}px`); root.setProperty(`--n${n}`, `'${best[1]}', 'Galmuri11', sans-serif`);
  }
  askCrisp();
  const ch = w * H / W, tall = wide && ch < vh; $('stage').style.height = tall ? `${ch}px` : ''; $('stage').style.marginTop = tall ? `${Math.floor((vh - ch) / 2 * r) / r}px` : '';
  lift = Math.min(8, Math.round((parseFloat(getComputedStyle($('safe')).paddingBottom) || 0) * .4 / (w / W)));   // 홈 화면 앱: 아이폰 아래쪽 막대를 피한다
}

// ═════════════════════════════ 게임 규칙 ═════════════════════════════
const at = (x, y) => `${x},${y}`;
// 실수: 막힘, 시간 끝, 되돌리기. 이어서 하면 따라오고, 처음부터 다시 하면 별 3개로 새로 시작한다
// 시간은 첫 걸음부터 잰다(going). 물건을 주우면 5초를 번다 — 제한 시간도, 별을 매기는 시간도
const GAIN = 5, gained = () => items.filter(i => i.got).length * GAIN; let going = false;
let kit = null, paw = {}, want = null;   // 하드모드: 고양이 자리, 발자국 방향, 미리 누른 방향
let miss = 0, slips = {}, slip = false, shown = 3, ouch = 0;
const oops = (k) => { miss++; slips[k] = (slips[k] || 0) + 1; };
function load(i) {
  miss = 0; slips = {}; shown = 3; ouch = 0; slip = going = false;
  if (st && !st.hard && state !== 'end' && scene === 'play' && undo.length) save.run = 0;   // 중간에 다시 하면 연속 기록은 처음부터
  cur = i; st = i.mode ? i : stages[i]; P = PLACE[st.zone ?? areaOf(st.id)]; want = null; paw = {}; kit = st.cat ? { x: st.cat.x, y: st.cat.y, px: st.cat.x, py: st.cat.y, fx: 0, fy: 0, t: 1, no: 0, nap: st.cat.nap, full: st.cat.nap } : null; dur = st.grid.map(r => r.slice()); wall = {};
  st.obstacles.forEach(o => { dur[o.y][o.x] = 0; wall[at(o.x, o.y)] = o; });
  hero = { x: st.start.x, y: st.start.y, px: st.start.x, py: st.start.y, fx: 0, fy: 0, t: 1, dir: 'down', step: 0, bump: 0, idle: 0 };
  undo = []; heist = []; trail = [[hero.x, hero.y]]; fx = []; wipes = []; guide = wrong = null; timeLeft = st.time; elapsed = 0;
  sweep(`play${st.id}`, 3 + st.id / 1e4);
  if (st.mode) st.grid.forEach((r, y) => r.forEach((_, x) => { paw[at(x, y)] = (x * 3 + y * 5 + x * y) % 4; }));
  // 처음 깨는 판에서만 물건 조각이 나온다 — 남은 판에 골고루 나눠서
  const area = areaOf(st.id), lack = short(area), n = !st.mode && st.id > save.cleared && lack ? Math.min(3, Math.max(1, Math.ceil(lack / ((area + 1) * 20 - save.cleared)))) : 0;
  // 깬 판에는 지난번에 고양이가 물어간 것만 다시 놓인다. n 걸음 안에 줍지 못하면 고양이가 물어간다
  const back = st.mode ? [] : st.id > save.cleared ? nextPieces(n, area) : ITEMS.filter(it => !full(it) && save.miss[st.id]?.includes(it.name));
  items = back.map((it, k) => ({ x: st.spots[k][0], y: st.spots[k][1], n: st.spots[k][2] || 0, i: it.i, name: it.name, got: false, gone: false, pop: 0 }));
  dur[hero.y][hero.x] = Math.max(0, dur[hero.y][hero.x] - 1); scene = 'play'; state = 'play'; $('labels').classList.remove('hidden'); Sfx.music(P.song); skin(P.wall); count(); gloom = dusk = left; }
const count = () => { left = dur.flat().filter((v, i) => v > 0 && !(kit && i === kit.y * N + kit.x)).length; };
const free = (x, y) => x >= 0 && y >= 0 && x < N && y < N && !wall[at(x, y)], bits = (d = dur, n = 0) => d.flat().reduce((m, v, i) => v > n ? m | 1 << i : m, 0), pile = (d = dur) => bits(d, 1);   // pile: 두 겹이 남은 칸
const open = (x, y) => x >= 0 && y >= 0 && x < N && y < N && !wall[at(x, y)] && dur[y][x] > 0;

function move(dir) {
  hero.idle = 0; if (st.mode && state === 'play' && hero.t < 1) want = dir; if (state !== 'play' || hero.t < 1) return; want = null; if (st.mode === 'foam') return skate(dir); if (st.mode) return stepNew(dir);
  const d = DIRS[dir], x = hero.x + d.x, y = hero.y + d.y;
  if (!open(x, y)) { hero.bump = 1; hero.bdir = d; Sfx.bump(); return; }
  slip = false; going = true; undo.push({ dur: dur.map(r => r.slice()), x: hero.x, y: hero.y, dir: hero.dir, got: items.map(i => i.got) });
  Object.assign(hero, { fx: hero.x, fy: hero.y, x, y, t: 0, dir }); hero.step ^= 1; trail.push([x, y]); wrong = null;
  if (guide) { guide = guide[0][0] === x && guide[0][1] === y && guide.length > 1 ? guide.slice(1) : null; }
  const from = dur[y][x]--, done = dur[y][x] === 0, cx = BX + x * T + 14, cy = BY + y * T + 16;
  wipes.push({ x, y, from, t: 0 }); Sfx.wipe(undo.length - 1, done);
  for (let i = 0; i < 6; i++) fx.push({ x: cx, y: cy, vx: (Math.random() - .5) * 60, vy: -Math.random() * 40, t: .45, c: ['#d8b58e', '#bf8b68', '#83603a', '#54371f'][Math.min(3, from - 1)] });
  if (done) for (let i = 0; i < 4; i++) fx.push({ x: cx + (Math.random() - .5) * 22, y: cy + (Math.random() - .5) * 20, vx: 0, vy: -8, t: .6 + Math.random() * .3 });
  navigator.vibrate?.(done ? 14 : 7);
  const it = items.find(i => !i.got && !i.gone && i.x === x && i.y === y); if (it) { it.got = true; it.pop = 1; timeLeft += GAIN; for (const [tx, ty, vy] of [[cx, cy - 30, -9], [57, 29, 0]]) fx.push({ tag: `+${GAIN}`, x: tx, y: ty, vx: 0, vy, t: 1.1 }); later(Sfx.item, 90); }
  items.forEach(i => { if (late(i) && !i.gone) { i.gone = true; heist.push({ i, t: 0 }); later(Sfx.steal, 260); } });
  count();
  if (!left) win(); else if (!Object.values(DIRS).some(v => open(x + v.x, y + v.y))) lose(true);
}
const remember = () => { going = true; wrong = null; undo.push({ dur: dur.map(r => r.slice()), x: hero.x, y: hero.y, dir: hero.dir, got: [], kit: kit && [kit.x, kit.y, kit.nap], paw: { ...paw } }); }, bumpTo = (dir) => { hero.bump = 1; hero.bdir = DIRS[dir]; Sfx.bump(); };
const bits4 = (x, y, colors, n = 6, wait = 0) => { for (let i = 0; i < n; i++) fx.push({ x: BX + x * T + 14, y: BY + y * T + 16, vx: (Math.random() - .5) * 64, vy: -Math.random() * 44, t: .5, wait, c: colors[i % colors.length] }); };
/** 거품: 벽이나 물건, 이미 닦은 칸에 닿을 때까지 쭉 미끄러진다. 지나는 차례대로 거품이 터진다 */
function skate(dir) {
  const d = DIRS[dir], way = glide(open, hero.x, hero.y, d.x, d.y); if (!way.length) return bumpTo(dir);
  remember(); const [x, y] = way[way.length - 1], ms = 70 + way.length * 62; Object.assign(hero, { fx: hero.x, fy: hero.y, x, y, t: 0, ms, dir }); hero.step ^= 1; trail.push([x, y]); Sfx.slide(way.length); let k = 0;
  way.forEach(([a, b], i) => { if (!dur[b][a]) return; const wait = ms * (i + .4) / way.length / 1000, n = k++, from = dur[b][a]--; wipes.push({ x: a, y: b, from, t: -wait * 1000 / WIPE_MS }); later(() => Sfx.pop(n), wait * 1000);
    for (let j = 0; j < 5; j++) fx.push({ bub: 1 + j % 3, x: BX + a * T + 6 + Math.random() * 18, y: BY + b * T + 6 + Math.random() * 16, vx: (Math.random() - .5) * 26, vy: -14 - Math.random() * 26, t: .55 + Math.random() * .4, wait }); });
  navigator.vibrate?.(way.map(() => 8).flatMap(v => [v, 40])); plan = guide && plan[0] === dir ? plan.slice(1) : []; guide = plan.length ? glide(open, hero.x, hero.y, ...WAY[plan[0]]) : null; count(); if (!left) win(); else if (!Object.values(DIRS).some(v => open(x + v.x, y + v.y))) lose(true, ms);
}
/** 고양이 발자국·한붓 지우개: 한 칸씩 */
function stepNew(dir) {
  const d = DIRS[dir], x = hero.x + d.x, y = hero.y + d.y, isKit = !!kit; if (isKit ? !free(x, y) || kit.x === x && kit.y === y : !open(x, y)) return bumpTo(dir);
  remember(); const from = dur[y][x], hx = hero.x, hy = hero.y; Object.assign(hero, { fx: hx, fy: hy, x, y, t: 0, ms: 0, dir }); hero.step ^= 1; trail.push([x, y]);
  if (guide) guide = guide[0][0] === x && guide[0][1] === y && guide.length > 1 ? guide.slice(1) : null;
  if (from) { dur[y][x]--; wipes.push({ x, y, from, t: 0, paw: paw[at(x, y)] }); bits4(x, y, isKit ? ['#a9744e', '#8a5a3c'] : ['#f0a0ac', '#8fb6f2', '#ffffff'], isKit ? 6 : 9); for (let i = 0; i < 4; i++) fx.push({ x: BX + x * T + 14 + (Math.random() - .5) * 22, y: BY + y * T + 14 + (Math.random() - .5) * 20, vx: 0, vy: -8, t: .6 + Math.random() * .3 }); }
  if (isKit) {
    const [, c, nap] = catStep(free, hy * N + hx, kit.y * N + kit.x, WAY[dir], kit.nap, kit.full), a = c % N, b = Math.floor(c / N), go = a !== kit.x || b !== kit.y;
    if (go) { Object.assign(kit, { fx: kit.x, fy: kit.y, x: a, y: b, t: 0 }); dur[b][a] = 1; paw[at(a, b)] = { up: 2, down: 0, left: 1, right: 3 }[dir]; Sfx.paw(); } else if (kit.nap > 0) { kit.no = .7; if (nap > 0) Sfx.tap(); else later(Sfx.doze, 200); } else if (nap > 0) { kit.no = .7; later(Sfx.tap, 120); } kit.nap = nap;
    from ? Sfx.wipe(undo.length - 1, false) : Sfx.tick();
  } else Sfx.rub(undo.length - 1);
  navigator.vibrate?.(from ? 12 : 5); count(); if (!left) win(); else if (!isKit && !Object.values(DIRS).some(v => open(x + v.x, y + v.y))) lose(true);
}
/** 걸음 수를 다 써서 고양이 차지가 된 물건 */
const late = (i) => !i.got && i.n > 0 && undo.length >= i.n;
/** 걷는 중에 눌러도 씹히지 않게, 걷던 걸음을 바로 끝내고 되돌린다 */
function back() { if (state === 'play' && undo.length) { hero.t = 1; want = null; if (!slip && !st.mode) { slip = true; oops('되돌리기'); } step(); Sfx.undo(); } }
function step() {
  const s = undo.pop(); dur = s.dur; if (s.kit) Object.assign(kit, { x: s.kit[0], y: s.kit[1], px: s.kit[0], py: s.kit[1], t: 1, no: 0, nap: s.kit[2] }); if (s.paw) paw = s.paw; trail.pop(); wipes = []; guide = wrong = null; timeLeft = Math.max(1, timeLeft - items.filter((i, k) => i.got && !s.got[k]).length * GAIN); items.forEach((i, k) => { i.got = s.got[k]; i.pop = 0; i.gone = late(i); }); heist = heist.filter(h => h.i.gone);
  Object.assign(hero, { x: s.x, y: s.y, px: s.x, py: s.y, dir: s.dir, t: 1 }); count();
}
/** 아직 끝까지 풀 수 있던 마지막 걸음 수. 풀리는 자리의 앞은 모두 풀리므로 반씩 좁혀 찾는다 */
function fork() {
  let ok = 0, no = undo.length;
  while (no - ok > 1) { const m = ok + no >> 1, s = undo[m]; if (st.mode === 'foam' ? foamWay(s.x, s.y, bits(s.dur), pile(s.dur)) : st.mode ? rubWay(s.x, s.y, bits(s.dur), pile(s.dur)) : solve(s.dur, s.x, s.y)) ok = m; else no = m; }
  return ok;
}
/** 갈림길까지 걸음을 되감고, 그때 잘못 고른 칸에 ✕ 를 띄운다(다음 걸음을 떼면 사라진다) */
function rewind(k) {
  const bad = trail[k + 1]; state = 'rewind'; Sfx.undo();
  const go = () => { if (scene !== 'play' || state !== 'rewind') return; if (undo.length > k) { step(); later(go, Math.max(35, 90 - (undo.length - k) * 6)); } else { wrong = bad; state = 'play'; Sfx.item(); } }; later(go, 160);
}

/** 지금 자리에서 끝까지 가는 길. 정답 경로 위면 바로, 벗어났으면 잠깐 탐색한다. */
function route() {
  if (st.mode === 'foam') { const w = foamWay(hero.x, hero.y, bits(), pile()); return w && glide(open, hero.x, hero.y, ...WAY[w[0]]); }
  if (kit) { const w = catWay(free, hero.y * N + hero.x, kit.y * N + kit.x, bits(), kit.nap, kit.full); let { x, y } = hero; return w && w.map(k => [x += WAY[k][0], y += WAY[k][1]]); }
  if (st.mode) { const w = rubWay(hero.x, hero.y, bits(), pile()); let { x, y } = hero; return w && w.map(k => [x += WAY[k][0], y += WAY[k][1]]); }
  const s = st.solution || sols[st.id], k = trail.length;
  if (s && trail.every((p, i) => p[0] === s[i][0] && p[1] === s[i][1])) return s.slice(k);
  // 여러 길을 찾아보고, 남은 물건을 제때 가장 많이 줍는 길을 알려준다
  const want = items.filter(i => !i.got && !i.gone && i.n); let best = null, most = -1;
  for (let seed = 7; seed < 47 && most < want.length; seed++) { const p = solve(dur, hero.x, hero.y, 9000, seed); if (!p) break; const n = want.filter(i => p.slice(0, i.n - undo.length).some(q => q[0] === i.x && q[1] === i.y)).length; if (n > most) { most = n; best = p; } }
  return best;
}
function useHint() {
  if (state !== 'play' || hero.t < 1 || guide) return;
  if (!st.taste && !save.bag.hint) return need('길 힌트가 없어요', '고양이 상점에서 살 수 있다냥.');
  const p = route();
  if (!p) return need('여기선 길이 없다냥', '몇 걸음 되돌린 다음\n다시 물어보라냥. 힌트는 안 썼다냥!', '알겠어요', 'shock');
  if (!st.taste) { save.bag.hint--; store(); } guide = p.slice(0, 4); if (st.mode === 'foam') { plan = foamWay(hero.x, hero.y, bits(), pile()).slice(0, 3); guide = p; } hero.idle = 0; Sfx.item();
}
function useTime() {
  if (state !== 'play') return;
  if (st.hard) {
    if (timeStars() === 3) return need('아직 별 3개라냥!', '별이 줄면 그때 쓰라냥.\n시계를 30초 되돌려 준다냥.', '알겠어요');
    if (!save.bag.time) return need('시간 아이템이 없어요', '고양이 상점에서 살 수 있다냥.');
    save.bag.time--; store(); elapsed = Math.max(0, elapsed - 30); shown = starsFor(); ouch = 0; Sfx.coin(); return;
  }
  if (!st.time) return need('시간 제한이 없는 판', '천천히 닦아도 된다냥.\n이건 아껴 두라냥!', '알겠어요');
  if (!save.bag.time) return need('시간 아이템이 없어요', '고양이 상점에서 살 수 있다냥.');
  save.bag.time--; store(); timeLeft += 30; Sfx.coin(); fx.push({ txt: 1, x: 40, y: 40, vx: 0, vy: -14, t: .9 });
}
function need(title, body, ok, mood) {
  state = 'pause'; const go = () => { state = 'play'; };
  popup(title, [catSay(body, mood)], ok ? [btn(ok, go, 'gold', 'ok')] : [btn('상점 가기', () => { goTitle(); shop('tool'); }, 'gold', 'shop'), btn('계속하기', go, '', 'play')]);
}

/** 시간 별과 실수 별 중 낮은 쪽. 실수 1~2번이면 별 2개, 3번부터 1개 */
const par = () => st.par || st.grid.flat().reduce((a, b) => a + b, 0) * .8, timeStars = () => { const t = elapsed - gained(); return t <= par() * .9 ? 3 : t <= par() * 1.5 ? 2 : 1; }, missStars = () => (miss > 2 ? 1 : miss ? 2 : 3);
const starsFor = () => Math.min(timeStars(), missStars());
/** 별이 3개가 아닐 때 완료 창에 적는 까닭과 별 3개 받는 법 */
function whyStars(s) {
  const byMiss = missStars() === s, byTime = timeStars() === s, goal = clockText(Math.floor(par() * .9 + gained()));
  return el('div', 'why', el('b', '', byMiss && byTime ? `실수 ${miss}번에 시간도 걸려서 별 ${s}개` : byMiss ? `실수 ${miss}번 해서 별 ${s}개` : `시간이 걸려서 별 ${s}개`),
    byMiss ? Object.entries(slips).map(([k, n]) => `${k} ${n}번`).join(', ') : `${goal} 안에 닦으면 별 3개!`);
}
/** 별이 줄었으면 그 자리에서 떨어뜨린다 */
function dropStar() {
  const s = starsFor(); if (s >= shown) return;
  for (let i = s; i < shown; i++) fx.push({ star: 1, x: 14 + i * 11, y: 29, vx: 14, vy: -46, t: 1.1 }); shown = s; ouch = clock + 1.1; Sfx.drop();
}
/** 하던 장소의 판 목록(1~20)으로 바로 간다 */
const listBtn = () => { if (st.taste) return btn('목록', () => { goTitle(); tastePage(); }, '', 'grid'); if (st.hard) { const a = st.zone; return btn('목록', () => { goTitle(); stagePage(a, true); }, '', 'grid'); } const a = areaOf(st.id); return btn('목록', () => { goTitle(); stagePage(a); }, '', 'grid'); };
function win() {
  if (st.hard) return winHard();
  state = 'end'; const first = st.id > save.cleared, s = starsFor(), old = save.stars[st.id] || 0, sec = elapsed;
  const coins = first ? coinsFor(s) : s > old ? (s - old) * STARCOIN : 2, got = items.filter(i => i.got).map(i => i.name), lost = items.filter(i => !i.got).map(i => i.name), area = areaOf(st.id);
  if (sec <= 10) save.fast = 1; if (save.last !== st.id) save.best = Math.max(save.best, ++save.run); save.last = st.id;
  if (first) save.cleared = st.id; settle(st.id, got, lost);
  // 별 3개 보너스: 조각 하나를 미리 당겨 받는다(판마다 한 번, 뒤쪽 판이 마르지 않을 때만)
  let extra = null;
  if (s === 3 && !save.bonus[st.id] && short(area) > Math.max(0, (area + 1) * 20 - save.cleared)) { extra = nextPieces(1, area)[0]; if (extra) { give(extra.name); save.bonus[st.id] = 1; } }
  save.stars[st.id] = Math.max(s, old); save.coins += coins; const full0 = itemGifts(), wears = gifts(), stars = starGifts(), cups = newTrophies(); store();
  later(() => {
    Sfx.clear(); const row = el('div', 'stars'), im = [0, 1, 2].map(() => { const i = pic('star_off', 14, 13, 2); row.append(i); return i; });
    // 받은 것은 가로 한 줄로: 그림 아래 결과만. 코인은 상금까지 더한 합계 하나, 도전과제도 한 칸으로 모은다
    const names = [...new Set([...got, ...(extra ? [extra.name] : [])])], tile = (im, name, out, cls = '') => { const e = el('div', cls, el('i', '', im), el('b', '', out)); e.title = name; return e; };
    const body = [row, ...(lost.length && s < 3 && H < 350 ? [] : [el('div', 'when', `${clockText(sec)}${s === 3 ? '  빠른 청소!' : ''}`)]), ...(s < 3 ? [whyStars(s)] : []), cur === stages.length - 1 || areaOf(st.id + 1) !== area ? petPic() : el('div', 'pair cheer', confetti(), joyGirl(), joyCat())];
    const shown = stars.filter(o => o.r || o.set), many = wears.length + shown.length, both = many > 1;   // 완주 선물과 별 선물을 함께 받으면 나란히, 짧게
    if (both) { body.splice(1, 1); body.push(el('div', `line gift star duo${many > 2 ? ' trio' : ''}`, ...[...wears, ...shown].map(o => el('div', '', el('div', 'art', o.r ? roomPic(o, .8) : level(girlPic(save.hair, o.k, 0, .9, [10, 0, 32, 46], false), .9, true), ...(o.star >= 0 && o.set && many < 3 ? [catPic(.9, 'happy', { catfur: save.acc.catfur, cathat: ACC.find(a => a.star === o.star).k })] : [])), el('small', '', o.star === ALL ? `온 동네 별 ${starNeed(o)}` : o.star >= 0 ? `별 ${starNeed(o)}개 선물` : '완주 선물'), el('b', '', o.name))))); }
    if (!both) wears.forEach(w => body.push(el('div', 'line gift', girlPic(save.hair, w.k, 0, 1, [10, 7, 32, 39], false), el('div', '', el('small', '', `${P.name} 완주 선물`), el('b', '', w.name), ...ACC.filter(a => a.open === w.gift).map(a => el('small', '', `상점에 ${a.name} 입고!`))))));   // 제일 반가운 것이라 그림 바로 아래
    if (!both) shown.forEach(o => { const hat = o.set && stars.find(a => a.at === 'cathat'); body.push(el('div', 'line gift star', o.r ? roomPic(o, .9) : level(girlPic(save.hair, o.k, 0, .9, [10, 0, 32, 46], false), .9, true), el('div', '', el('small', '', `${starFrom(o)} 별 ${starNeed(o)}개 선물`), el('b', '', o.name), ...(hat ? [el('small', '', `${hat.name}도 받았어요!`)] : [])))); });
    if (first) [...ROOM, ...ACC].filter(o => o.need === st.id).forEach(o => body.push(el('div', 'line fresh', pic(o.at === 'mop' ? 'ic_shop' : 'ic_room', 16, 13, .8), `${o.at === 'mop' ? '상점' : '내 방'}에 ${o.name} 입고!`)));
    const total = coins + cups.reduce((a, c) => a + c.prize, 0), slim = full0 && wears.length;
    if (slim) body.push(bonusLine({ ...full0, coin: full0.coin + total }, ...(cups.length && !(full0.hint && full0.time && full0.skip) ? [el('span', '', pic('ic_cup', 16, 14, .8), `${cups.length}개`)] : [el('i', 'hidden')]))); else if (full0) body.push(bonusLine(full0));
    if (lost.length && (st.id % 20 || !st.clear)) body.push(el('div', 'boss', `${lost.length > 1 ? `물건 ${lost.length}개는` : '이 물건은'} 내가 챙겼다냥!\n다시 하면 돌려주겠다냥.`));
    else if (!first && got.length) body.push(el('div', 'boss', el('b', '', '고양이'), '쳇, 들켰다냥.\n약속대로 돌려주겠다냥!'));
    else if (st.clear) body.push(el('div', '', st.clear)); else if (P.say) body.push(el('div', 'boss', el('b', '', P.who), P.say[(st.id * 3 + save.run) % P.say.length])); 
    if (!slim) body.push(el('div', 'got', tile(pic('coin', 12, 11), '코인', `+${total}`, 'coin'),
      ...names.map(n => { const it = ITEMS.find(q => q.name === n); return tile(middle(it), n, full(it) ? '완성!' : `${have(it)}/${it.need}`, full(it) ? 'fin' : ''); }), ...lost.map(n => tile(thing(ITEMS.find(q => q.name === n), 1, false), n, '놓침', 'lost')), ...(cups.length ? [tile(pic('ic_cup', 16, 14, .8), `도전과제: ${cups.map(c => c.name).join(', ')}`, cups.length > 1 ? `${cups.length}개` : '달성!', 'fin')] : [])));
    const lastOne = cur === stages.length - 1, leave = !lastOne && areaOf(st.id + 1) !== area;
    const news = (f) => () => { if (!(first && st.id % 20 === 0 && hardNews(f))) f(); };   // 장소를 끝냈으면 하드모드 소식부터
    popup('반짝반짝!', body, [lastOne ? btn('상점 가기', news(() => { goTitle(); shop('wear'); }), 'gold', 'shop') : btn(leave ? josa(PLACE[area + 1].name, '으로', '로') : '다음 판', news(() => start(cur + 1)), 'gold', 'next'), btn('다시', () => load(cur), '', 'redo'), listBtn(), btn('메인', goTitle, '', 'home')]);
    const card = document.querySelector('#popup .card'); for (const q of ['.boss', '.when']) if (card.scrollHeight > card.clientHeight + 1) $('popBody').querySelector(q)?.remove();   // 받은 게 많아 작은 폰에서 넘치면 인사말부터 뺀다
    for (let i = 0; i < s; i++) later(() => { im[i].src = SRC.star; im[i].classList.add('in'); Sfx.star(i); }, 900 + i * 300);
    later(Sfx.coin, 900 + s * 300 + 120);
  }, 650);
}
/** 완성 선물 한 줄: 그림과 개수 */
const bonusLine = (o, ...more) => el('div', 'line bonus', ...(more.length ? [] : [el('b', '', '완성 선물')]), ...['hint', 'time', 'skip'].filter(k => o[k]).map(k => el('span', '', cut('tools', TOOL.findIndex(t => t.k === k), 14, 14, 3), `+${o[k]}`)), ...(o.coin ? [el('span', '', pic('coin', 12, 11), `+${o.coin}`)] : []), ...more);
function lose(stuck, wait = 0) {
  state = 'end'; hero.sad = stuck ? POSE.oops : POSE.cry; if (!st.hard) { save.run = 0; store(); } oops(stuck ? '막힘' : '시간 끝');
  later(() => {
    const k = stuck ? fork() : 0, n = undo.length - k, again = (cls) => btn(stuck ? '처음부터' : '다시 하기', () => load(cur), cls, 'redo'), row = []; Sfx.fail();
    if (k) row.push(btn('갈림길로 가기', () => rewind(k), 'gold', 'fork'), again(''));
    else if (!stuck && !st.hard && save.bag.time) row.push(btn(`30초 더 쓰기 ×${save.bag.time}`, () => { save.bag.time--; store(); timeLeft = 30; state = 'play'; hero.idle = 0; Sfx.coin(); }, 'gold', 'time'), again(''));
    else row.push(again('gold'));
    if (save.bag.skip && st.id > save.cleared && cur < stages.length - 1) row.push(btn(`건너뛰기 ×${save.bag.skip}`, () => { save.bag.skip--; save.cleared = st.id; save.stars[st.id] = 0; settle(st.id, items.map(i => i.name), []); const full0 = itemGifts(), wears = gifts(), next = () => start(cur + 1); store(); if (!full0 && !wears.length) return next();
      popup('선물이 있어요!', [...wears.map(w => el('div', 'line gift', girlPic(save.hair, w.k, 0, 1, [10, 7, 32, 39], false), el('div', '', el('small', '', `${P.name} 완주 선물`), el('b', '', w.name)))), ...(full0 ? [bonusLine(full0)] : [])], [btn('고마워!', next, 'gold', 'next')]); }, '', 'skip'));
    row.push(listBtn(), btn('메인', goTitle, '', 'home'));
    if (scene !== 'play' || state !== 'end') return; popup(stuck ? '앗, 막혔어요' : '시간이 다 됐어요', [catSay(!stuck ? '아깝다냥!\n조금만 더 빨리 닦아보라냥.' : k ? `${n}걸음 전 갈림길에서\n길을 잘못 들었다냥!` : '첫걸음부터 꼬였다냥.\n처음부터 다시 해보자냥!', !stuck ? 'cry' : k ? 'shock' : 'angry'), el('div', 'why', el('b', '', k || !stuck && save.bag.time ? `이어서 깨면 별 ${starsFor()}개까지` : ''), '처음부터 하면 다시 별 3개!')], row);
  }, 550 + wait);
}
function start(i) {
  left = 0; load(i); const s = stages[i], hello = s.sub === 1 && P.intro;
  if (i === 0 && !save.cleared) { state = 'pause'; popup(s.theme, [el('div', '', s.intro)], [btn('계속', () => help(true), 'gold', 'next')]); }
  else if (hello && s.id > save.cleared) { state = 'pause'; popup(P.theme, [el('div', '', P.intro), el('div', 'pair', girlPic(save.hair, save.wear, 0, 1.5, undefined, true, save.acc), catPic(1.5, 'sing'))], [btn('시작하기', () => { state = 'play'; }, 'gold', 'play')]); }
  else if (s.intro && s.id > save.cleared) { state = 'pause'; popup(s.theme, [el('div', '', s.intro)], [btn('시작하기', () => { state = 'play'; }, 'gold', 'play')]); }
  else if (!save.tip && items.some(i => i.n)) { state = 'pause'; save.tip = 1; store(); popup('고양이가 노려요!', [catSay('숫자는 남은 걸음이다냥.\n0이 되면 물어간다냥!', 'sing'), el('div', 'why', el('b', '', '놓쳐도 다시 하면 되찾을 수 있어요'))], [btn('시작하기', () => { state = 'play'; }, 'gold', 'play')]); }
}
function help(first) {
  if (st.mode) return howTo(st.mode, false);
  state = 'pause'; const g = el('div', 'legend');
  for (const n of st.grid.flat().includes(5) ? [1, 4, 2, 5, 3, 0] : [4, 1, 3, 0, 2]) g.append(el('span', '', cut('tiles' + P.x, n, T, T, 7, .55), n ? `${n}번 닦기` : '완료!'));
  const know = el('div', 'know', el('span', '', thing({ i: items[0]?.i ?? 1 }, 1.2, true), `줍는 물건 +${GAIN}초`), el('span', '', cut('obs' + P.x, 1, 29, 38, 3, .75), '못 가는 곳'));
  popup('어떻게 하나요?', [el('div', '', '밀거나 옆 칸을 눌러 움직여요.\n다 닦인 칸은 다시 못 지나가요!\n시간은 첫 걸음부터 재요.\n막히거나 되돌리면 별이 줄어요.' + (first ? '' : '\n숫자가 0이 되면 고양이가 물건을 물어가요!')), g, know], [btn(first ? '시작하기' : '알겠어요', () => { state = 'play'; }, 'gold', first ? 'play' : 'ok')]);
}
function pause() {
  if (state !== 'play') return; state = 'pause';
  popup('잠깐 쉬는 중', [soundRows()], [btn('이어하기', () => { state = 'play'; }, 'gold', 'play'), btn('처음부터', () => load(cur), '', 'redo'), listBtn(), btn('메인', goTitle, '', 'home'), btn('도움말', () => help(false), '', 'help')]);
}
// ═════════════════════════════ 하드모드 ═════════════════════════════
// 장소의 20판을 다 깨면 열리는 추가 게임. 본판과 규칙이 다르고, 기록(save.hard)도 따로다
let hards = {};
const MODES = {
  foam: { name: '거품 대청소', tip: '거품 위에서는 쭉 미끄러져요!\n벽이나 물건, 닦은 칸에 닿으면 멈춰요.', more: '지나간 칸은 다시 못 지나가요.\n남는 거품 없이 한 번에 닦아 봐요!' },
  cat: { name: '고양이 발자국', tip: '내가 가면 고양이는 반대로 가요!\n고양이가 밟은 칸은 다시 더러워져요.', more: '숫자만큼 막히면 잠들고,\n다섯 걸음 뒤에 다시 깨요.\n자는 동안 얼른 닦아요!' },
  rub: { name: '한붓 지우개', tip: '낙서를 한 번에 이어서 지워요!\n지운 칸은 다시 못 지나가요.', more: '막히면 되돌아가면 돼요.\n되돌리기는 마음껏 써도 돼요!' },
  foam2: { name: '두 겹 거품', tip: '분홍 거품은 두 겹이에요!\n두 번 지나가야 다 닦여요.', more: '한 번 닦으면 작은 방울이 남아요.\n어디로 돌아올지 생각해 봐요!' },
  rub2: { name: '진한 낙서', tip: '까만 낙서는 두 겹이에요!\n두 번 지나가야 다 지워져요.', more: '다른 칸은 그대로 한 번만!\n언제 돌아올지 생각해 봐요.' } };
/** 칸 하나: 새 방식의 바닥과 그 위의 거품·발자국·낙서 */
function floorNew(g, mode, x, y, dirty, gx, gy, turn, p = P) {
  g.drawImage(IMG['tiles' + p.x], 0, 0, T, T, gx, gy, T, T);
  if (dirty && mode !== 'foam') g.drawImage(IMG.modes, (mode === 'cat' ? 3 + turn : 7 + (x * 2 + y * 3) % 5) * T, 0, T, T, gx, gy, T, T); if (dirty > 1 && mode === 'rub') g.drawImage(IMG.modes, (13 + (x + y) % 2) * T, 0, T, T, gx, gy, T, T);   // 거품은 판 전체를 한 번에 그린다(suds)
}
/** 거품 덩어리를 그린 캔버스. 모양이 그대로면 다시 그리지 않는다. big: 칸마다 거품 크기 0~1 을 줄줄이. pink: 두 겹인 칸, rest: 윗겹을 닦고 남은 작은 방울 */
function suds(w, h, big, old = {}, tick = Math.floor(clock * 1.5), pink = [], rest = []) {
  const key = [big.map(v => v.toFixed(2)), pink, rest.map(v => v && v.toFixed(2)), tick].join('|'); if (old.key !== key) { old.c ||= Object.assign(document.createElement('canvas'), { width: w * T, height: h * T }); old.key = key; froth(old.c.getContext('2d'), w, h, (x, y) => big[y * w + x], tick, (x, y) => pink[y * w + x], (x, y) => rest[y * w + x] || 0); }
  return old.c;
}
const board = {}, lather = () => { const pink = st.grid.flat().map(v => +(v > 1)), now = dur.flat(), big = now.map((v, i) => +(v > pink[i])), rest = now.map((v, i) => +(pink[i] && v === 1)); wipes.forEach(w => { const i = w.y * N + w.x; (w.from > pink[i] ? big : rest)[i] = 1 - Math.max(0, w.t); }); ctx.drawImage(suds(N, N, big, board, undefined, pink, rest), BX, BY); };
const lumps = {}, lump = (k) => { const i = el('i', 'px'); i.style.backgroundImage = `url(${lumps[k] ||= suds(1, 1, [1], {}, k).toDataURL()})`; i.style.backgroundSize = '100% 100%'; return sz(i, T, T); };   // 판 목록의 거품 한 덩이
/** 설명 창의 움직이는 그림: 네 칸에서 직접 보여준다 */
function demo(mode, p = P) {
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 126; c.height = 58; c.className = 'demo'; g.imageSmoothingEnabled = false; const t0 = clock, mine = {};
  const show = () => { if (!c.isConnected && clock - t0 > .5) return; const two = mode.endsWith('2'), t = (clock - t0) % 3.6, ox = 5, oy = 26, ease = (v) => 1 - (1 - Math.max(0, Math.min(1, v))) ** 2; let hx = 0, kx = 3, dir = 'right', step = 0; const dirt = [0, 1, 1, 1], turn = [3, 3, 3, 3];
    if (two) { const k = Math.max(0, Math.min(4, mode === 'foam2' ? ease((t - .6) / .6) * 3 + ease((t - 1.9) / .35) : (t - .5) / .55)), q = mode === 'foam2' ? k : Math.floor(k) + ease((k % 1) / .8); hx = q > 3 ? 6 - q : q; dir = q > 3 ? 'left' : 'right'; step = k % 1 ? 1 + Math.floor(k) % 2 : 0; dirt[2] = 2 - (q > 1.6) - (q > 3.6); if (q > .6) dirt[1] = 0; if (q > 2.6) dirt[3] = 0; }
    else if (mode === 'foam') { const e = ease((t - .7) / .55); hx = e * 3; step = e > 0 && e < 1 ? 1 : 0; for (let i = 1; i < 4; i++) if (hx > i - .4) dirt[i] = 0; }
    else if (mode === 'rub') { const k = Math.min(3, Math.max(0, (t - .5) / .6)), n = Math.floor(k); hx = n + ease((k - n) / .5); if (hx > 3) hx = 3; step = k > 0 && k < 3 && (k - n) < .5 ? 1 + n % 2 : 0; for (let i = 1; i < 4; i++) if (hx > i - .4) dirt[i] = 0; }
    else { const a = ease((t - .6) / .35), b = ease((t - 1.9) / .35); hx = a - b; kx = 3 - a + b; dir = b > 0 ? 'left' : 'right'; step = (a > 0 && a < 1) || (b > 0 && b < 1) ? 1 : 0; if (a > .5) dirt[1] = 0; dirt[2] = a > .5 ? 1 : 0; turn[2] = 3; dirt[3] = 1; turn[3] = b > .5 ? 1 : 3; }
    g.clearRect(0, 0, 126, 58); g.fillStyle = '#3b2430'; g.fillRect(ox - 1, oy - 1, 4 * T + 2, T + 2); for (let i = 0; i < 4; i++) floorNew(g, mode.slice(0, 4).replace('rub2', 'rub'), i, mode.startsWith('rub') ? 2 : 0, dirt[i], ox + i * T, oy, turn[i], p); if (mode.startsWith('foam')) g.drawImage(suds(4, 1, two ? dirt.map((v, i) => +(v > (i === 2))) : dirt.map((v, i) => i ? Math.max(0, Math.min(1, (i - hx) * 1.6)) : 0), mine, undefined, two ? [0, 0, 1, 0] : [], two ? [0, 0, +(dirt[2] === 1), 0] : []), ox, oy);
    const px = Math.round(ox + hx * T + 14), py = oy + 25, acc = mode.startsWith('rub') ? { ...save.acc, mop: 'eraser' } : save.acc; g.save(); if (dir === 'left') { g.translate(px * 2 + 1, 0); g.scale(-1, 1); } girlDraw(g, 6 + step, px - AX, py - AY, save.hair, save.wear, acc); g.restore();
    if (mode === 'cat') catDraw(g, 'basic', Math.floor(clock * 1.6) % 2, Math.round(ox + kx * T - 1), oy - 3 - Math.round(Math.sin((kx % 1) * Math.PI) * 5)); requestAnimationFrame(show); };
  show(); return sz(c, 126, 58);
}
function howTo(mode, first) {
  const m = MODES[mode === 'cat2' ? 'cat' : mode]; state = 'pause'; popup(m.name, [demo(mode === 'cat2' ? 'cat' : mode), el('div', '', el('b', '', m.tip)), el('div', '', m.more)], [btn(first ? '시작하기' : '알겠어요', () => { state = 'play'; }, 'gold', first ? 'play' : 'ok')]);
}
const EASY = { foam: 4, cat: 4, rub: 2.6 };   // 별 시간: 생각할 틈 40초에 걸음마다 몇 초씩
const hardMode = (a) => hards[a][0].mode;
function playHard(a, k, taste = 0) {
  town = slide = null; $('title').classList.add('hidden'); $('page').classList.add('hidden'); left = 0; const s = hards[a][k], m = s.mode;
  load(Object.assign(s, { id: 9000 + a * 100 + k, k, hard: 1, taste, zone: a, time: 0, par: 40 + s.way * EASY[m] + s.grid.flat().filter(v => v > 1).length * 8 }));
  const tell = m === 'cat' ? 'cat2' : save.knew.includes(m) && s.grid.flat().includes(2) ? m + '2' : m; if (!save.knew.includes(tell)) { save.knew.push(tell); store(); howTo(tell, true); }
}
// 난이도 맛보기(?try 주소에서만): 방식마다 쉬운 판부터 제일 어려운 판까지 다섯 판. 힌트는 줄지 않고, 코인과 기록에는 남지 않는다
const TASTE = [[7, 'foam2', '거품 대청소', [3, 8, 12, 15, 19]], [9, 'cat', '고양이 발자국', [4, 8, 12, 15, 19]], [8, 'rub2', '한붓 지우개', [5, 9, 13, 16, 19]]], tasted = {};
const playTaste = (r, i) => playHard(TASTE[r][0], TASTE[r][3][i], [r, i]);
function winTaste() {
  state = 'end'; const me = st, s = starsFor(), [r, i] = st.taste, last = i === 4, more = r + 1 < TASTE.length; tasted[r + '-' + i] = Math.max(tasted[r + '-' + i] || 0, s);
  later(() => {
    if (scene !== 'play' || state !== 'end' || st !== me) return; Sfx.clear(); const row = el('div', 'stars'), im = [0, 1, 2].map(() => { const q = pic('star_off', 14, 13, 2); row.append(q); return q; });
    popup('반짝반짝!', [row, el('div', 'when', `${TASTE[r][2].split(' ')[0]} ${i + 1}번  ${clockText(elapsed)}`), ...(s < 3 ? [whyStars(s)] : []), el('div', 'pair cheer', confetti(), joyGirl(), joyCat())],
      [last && !more ? btn('목록', () => { goTitle(); tastePage(); }, 'gold', 'grid') : btn(last ? TASTE[r + 1][2] : '다음 판', () => last ? playTaste(r + 1, 0) : playTaste(r, i + 1), 'gold', 'next'), btn('다시', () => load(cur), '', 'redo'), ...(last && !more ? [] : [listBtn()]), btn('메인', goTitle, '', 'home')]);
    for (let q = 0; q < s; q++) later(() => { im[q].src = SRC.star; im[q].classList.add('in'); Sfx.star(q); }, 500 + q * 300);
  }, 900);
}
function tastePage() {
  const b = page('난이도 맛보기'); b.append(el('div', 'cell tryhead', '1번은 쉽고 5번이 제일 어려워요.\n힌트는 마음껏 써도 안 줄어요!'));
  TASTE.forEach(([a, m, name, list], r) => b.append(el('div', 'cell trybox', el('b', '', name), demo(m, PLACE[a]), el('div', 'tryrow', ...list.map((_, i) => { const s = tasted[r + '-' + i], c = el('button', `cell ${s ? 'gold' : ''}`, el('b', '', String(i + 1)), el('span', 'st', ...[0, 1, 2].map(q => pic(q < (s || 0) ? 'star_s' : 'star_s_off', 7, 7)))); c.type = 'button'; c.setAttribute('aria-label', `${name} ${i + 1}번`); c.onclick = () => { Sfx.unlock(); Sfx.tap(); playTaste(r, i); }; return c; })))));
}
function winHard() {
  if (st.taste) return winTaste();
  state = 'end'; const me = st, s = starsFor(), { zone: a, k } = st, key = `${a}-${k + 1}`, old = save.hard[key] || 0, last = k === HARD[a] - 1, bonus = last && !old ? HARD[a] * 20 : 0, coins = (old ? s > old ? (s - old) * STARCOIN * 2 : 2 : coinsFor(s) * 2) + bonus;
  save.hard[key] = Math.max(old, s); save.coins += coins; store();
  later(() => {
    if (scene !== 'play' || state !== 'end' || st !== me) return; Sfx.clear(); const row = el('div', 'stars'), im = [0, 1, 2].map(() => { const i = pic('star_off', 14, 13, 2); row.append(i); return i; });
    popup(bonus ? '하드모드 완주!' : '반짝반짝!', [row, el('div', 'when', `${clockText(elapsed)}${s === 3 ? '  빠른 청소!' : ''}`), ...(s < 3 ? [whyStars(s)] : []), last ? petPic() : el('div', 'pair cheer', confetti(), joyGirl(), joyCat()),
      ...(bonus ? [el('div', 'boss', el('b', '', P.who), `${josa(MODES[st.mode].name, '을', '를')} 다 깼네요!\n축하 선물로 ${bonus}코인 더 드려요.`)] : []), el('div', 'got', el('div', 'coin', el('i', '', pic('coin', 12, 11)), el('b', '', `+${coins}`)))],
      [last ? btn('목록', () => { goTitle(); stagePage(a, true); }, 'gold', 'grid') : btn('다음 판', () => playHard(a, k + 1), 'gold', 'next'), btn('다시', () => load(cur), '', 'redo'), ...(last ? [] : [listBtn()]), btn('메인', goTitle, '', 'home')]);
    for (let i = 0; i < s; i++) later(() => { im[i].src = SRC.star; im[i].classList.add('in'); Sfx.star(i); }, 500 + i * 300); later(Sfx.coin, 620 + s * 300);
  }, 900);
}
/** 화면 가득 피어오르는 거품·발자국 */
function rise(modes) {
  const box = el('div', 'rise'); for (let i = 0; i < 26; i++) { const m = modes[i % modes.length], k = [1, .7, .5][i % 3], e = m === 'cat' ? cut('modes', 3, T, T, 13, k) : m === 'rub' ? cut('modes', 7 + i % 5, T, T, 13, k * .8) : el('i', `bub b${i % 3}`), t = 2.4 + Math.random() * 1.8; e.style.left = `${(i * 37 % 100) * .94}%`; e.style.animationDuration = `${t}s`; e.style.animationDelay = `${i % 26 / 13}s`; box.append(e); }
  return box;
}
/** 새로 열린 하드모드를 한 번만 알려 준다. then: 닫은 다음 할 일 */
function hardNews(then = () => {}) {
  const fresh = Object.keys(HARD).map(Number).filter(a => hardOpen(a) && !save.hardSaw.includes(a)); if (!fresh.length) return false; save.hardSaw.push(...fresh); store(); Sfx.clear(); const one = fresh.length === 1, a = fresh[0], modes = [...new Set(fresh.map(hardMode))];
  popup('하드모드가 열렸어요!', [...(one ? [demo(hardMode(a), PLACE[a])] : []), el('div', 'hardlist', ...fresh.map(i => el('div', '', el('b', '', PLACE[i].name), el('span', '', MODES[hardMode(i)].name), el('small', '', `${HARD[i]}판`)))), el('div', '', one ? '새로운 방식의 추가 게임이에요.\n안 해도 다음 장소로 갈 수 있어요!' : '다 깬 장소마다 새로운 방식의\n추가 게임이 생겼어요!')],
    [btn(one ? '구경하기' : '동네로 가기', () => { goTitle(); one ? stagePage(a, true) : townPage(a); }, 'gold', one ? 'grid' : 'next'), btn('나중에', then, '', 'close')]);
  $('popup').prepend(rise(modes)); return true;
}
/** 하드모드 판 목록의 아래 칸: 방식과 모은 별, 하는 방법 */
function hardFoot(a) {
  const m = MODES[hardMode(a)], n = hardDone(a); let stars = 0; for (let i = 1; i <= HARD[a]; i++) stars += save.hard[`${a}-${i}`] || 0;
  return el('div', 'cell hardfoot', el('div', '', el('b', '', m.name), el('span', '', pic('star_m', 9, 7), `${stars}/${HARD[a] * 3}`, ...(n < HARD[a] ? [pic('coin', 12, 11, .8), `완주 +${HARD[a] * 20}`] : []))), btn('방법', () => popup(m.name, [demo(hardMode(a), PLACE[a]), el('div', '', el('b', '', m.tip)), el('div', '', m.more)], [btn('알겠어요', () => {}, 'gold', 'ok')]), '', 'help'));
}
/** 받침에 맞는 조사. josa('곰', '을', '를') → '곰을' */
const josa = (w, a, b) => { const k = (w.charCodeAt(w.length - 1) - 44032) % 28; return w + (k ? a : b); };
const clockText = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

// ═════════════════════════════ 화면 조각 ═════════════════════════════
const sz = (e, w, h, k = 1) => { e.style.width = `calc(${w} * ${dot(k)})`; e.style.height = `calc(${h} * ${dot(k)})`; return e; };
const pic = (n, w, h, k = 1) => { const i = sz(new Image(), w, h, k); i.src = SRC[n]; i.alt = ''; return i; };
function cut(n, i, w, h, cols, k = 1) {
  const e = sz(el('i', 'px'), w, h, k); e.style.backgroundImage = `url(${SRC[n]})`;
  e.style.backgroundSize = `calc(${w * cols} * ${dot(k)}) calc(${h} * ${dot(k)})`; e.style.backgroundPosition = `calc(${-w * i} * ${dot(k)}) 0`; return e;
}
const thing = (it, k = 1, on = full(it)) => cut(on ? 'items' : 'items_off', it.i, 16, 16, ITEMS.length, k);
/** 물건 그림을 여백 없이 잘라 낸 것 — 글씨와 나란히 놓을 때 가운데가 맞는다 */
function middle(it) {
  const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = c.height = 16; g.drawImage(IMG[full(it) ? 'items' : 'items_off'], it.i * 16, 0, 16, 16, 0, 0, 16, 16);
  const a = g.getImageData(0, 0, 16, 16), on = [...Array(256).keys()].filter(i => a.data[i * 4 + 3] > 20), x = on.map(i => i % 16), y = on.map(i => i >> 4), x0 = Math.min(...x), y0 = Math.min(...y), w = Math.max(...x) - x0 + 1, h = Math.max(...y) - y0 + 1;
  c.width = w; c.height = h; g.putImageData(a, -x0, -y0); return sz(c, w, h);
}
/** 겹쳐 그린 주인공. crop: 얼굴만 [x,y,w,h] */
function girlPic(hair, wear, row = 0, k = 1, crop = [5, 0, 46, 47], mop = true, acc = {}) {
  const c = document.createElement('canvas'), [x, y, w, h] = crop; c.width = w; c.height = h; const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
  girlDraw(g, mop ? Math.round(row * 3) : POSE.stand, -x, -y, hair, wear, acc); return sz(c, w, h, k);
}
/** 위아래 빈칸을 똑같이 맞춘다. tight 면 빈칸을 아예 잘라 낸다 */
function level(c, k = 1, tight = false) {
  const g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height), on = [...Array(c.height).keys()].filter(y => { for (let x = 0; x < c.width; x++) if (d.data[(y * c.width + x) * 4 + 3]) return true; return false; }); if (!on.length) return c;
  const y0 = on[0], h = on[on.length - 1] - y0 + 1, w = c.width; if (tight) c.height = h; else g.clearRect(0, 0, w, c.height); g.putImageData(d, 0, tight ? -y0 : ((c.height - h) >> 1) - y0); return sz(c, w, c.height, k);
}
/** 주인공 그림 자리(가로 3칸 × 7줄). 앞 9칸은 앞·뒤·옆 걷기, 그다음이 동작 */
const POSE = { stand: 9, joy: 10, think: 12, oops: 13, cry: 14, yawn: 15, doze: 16, proud: 17, reach: 18, pet: 19 };
const girlDraw = (g, n, x, y, hair = save.hair, wear = save.wear, acc = save.acc) => layers(hair, wear, acc).forEach(k => g.drawImage(IMG[k], n % 3 * FW, Math.floor(n / 3) * FH, FW, FH, x, y, FW, FH));
const layers = (hair, wear, acc) => {
  const on = ['body', 'neck', 'face', 'head'].filter(at => acc[at] && seen(at, wear)).map(at => `acc_${acc[at]}`), base = suit(wear) ? [`wear_${wear}`, `suit_${wear}`] : [`hairb_${hair}`, `wear_${wear}`, `hair_${hair}`];
  return [...(acc.body === 'wings' ? ['accb_wings'] : []), ...base, ...(acc.mop ? [`acc_${acc.mop}`] : []), ...on];
};

/** 고양이 감정(cat.png 가로 순서) */
const MOOD = ['basic', 'blink', 'happy', 'love', 'shock', 'cry', 'angry', 'sing'];
const catDraw = (g, mood, tail, x = 0, y = 0, acc = save.acc) => {
  const m = MOOD.indexOf(mood) * 30, up = acc.cathat && (mood === 'love' || mood === 'sing') ? 9 : 0;     // 모자를 쓰면 하트·음표는 모자 옆으로 비켜 준다
  const fur = IMG[acc.catfur ? `acc_${acc.catfur}` : 'cat']; g.drawImage(fur, m, tail * 28 + up, 30, 28 - up, x, y + up, 30, 28 - up); ['cat', 'catface', 'cathat'].forEach(at => acc[at] && g.drawImage(IMG[`acc_${acc[at]}`], x, y));
  if (up) g.drawImage(fur, m + 12, tail * 28, 11, 9, x + 19, y, 11, 9);
};
const catPic = (k = 1.6, mood = 'basic', acc = save.acc) => { const c = document.createElement('canvas'); c.width = 30; c.height = 28; catDraw(c.getContext('2d'), mood, 0, 0, 0, acc); return sz(c, 30, 28, k); };
/** 만세! 두 장(서서·폴짝)을 겹쳐 두고 번갈아 보여준다 */
function joy(w, h, draw, cls = '') {
  return el('div', `joy ${cls}`, ...[0, 1].map(f => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), f); return sz(c, w, h, 1.6); }));
}
/** 꽃가루 — 팝업 위에서 발밑까지 팔랑팔랑. 그림과 글씨 뒤로 지나간다 */
function confetti(n = 38) {
  const box = el('div', 'confetti'), ink = ['#ee7f86', '#f7c948', '#7cc49c', '#8fb8e8', '#b79be0', '#f4a261'];
  for (let i = 0; i < n; i++) { const e = el('i', ['', 'long', 'wide'][i % 3]), t = 2.6 + Math.random() * 1.6; e.style.cssText = `left:${(i + .2 + Math.random() * .6) / n * 100}%;background:${ink[i % 6]};animation-duration:${t}s;animation-delay:${i % 5 < 2 ? -Math.random() * t : Math.random() * 2}s`; box.append(e); }
  return box;
}
const joyGirl = () => joy(36, 45, (g, f) => girlDraw(g, POSE.joy + f, -8, -2));
/** 한 장소를 다 끝냈을 때: 고양이 쓰다듬기 */
const petPic = () => el('div', 'pair cheer', confetti(), joy(56, 45, (g, f) => { catDraw(g, 'love', f, 28, 15); girlDraw(g, POSE.pet, -5, -3); }, 'sit pet'));
const joyCat = () => joy(30, 28, (g, f) => catDraw(g, f ? 'love' : 'happy', f), 'sit');
const catSay = (t, mood) => el('div', 'pair talk', catPic(1.6, mood), el('div', 'say', t));

function popup(title, body, row) {
  $('popup').querySelector('.rise')?.remove();
  $('popTitle').textContent = title; $('popBody').replaceChildren(...body); $('popBody').classList.toggle('hidden', !body.length);
  row.forEach(b => { const f = b.onclick; b.onclick = () => { $('popup').classList.add('hidden'); f(); }; }); row.find(b => b.classList.contains('gold'))?.classList.add('main'); $('popRow').className = row.filter(b => !b.classList.contains('main')).length === 3 ? 'three' : ''; $('popRow').replaceChildren(...row); $('popup').classList.remove('hidden');
}
/** 화면 맨 위 색. 홈 화면 앱에서는 맨 위에 불투명한 띠(#bar)를 고정해 둔다 — 이게 없으면 아이폰이 그 자리를 흐리게 덮는다 */
let top0 = '', top1 = '';
function skin(c) { top0 = c; tint(c); }
function tint(c) { if (c === top1) return; top1 = c; $('bar').style.backgroundColor = c; document.documentElement.style.background = document.body.style.background = innerWidth <= cv.clientWidth + 1 ? c : ''; document.querySelector('meta[name=theme-color]').content = c; }
/** 어둑한 방에서는 띠도 벽과 같은 만큼 어둡게 */
function dim(k) { tint(k ? mix(top0, (c, i) => c * (1 - (255 - [92, 88, 128][i]) / 255 * k)) : top0); }
function mix(c, f) { return '#' + [0, 1, 2].map(i => Math.round(f(parseInt(c.slice(1 + i * 2, 3 + i * 2), 16), i)).toString(16).padStart(2, '0')).join(''); }
function coins() { document.querySelectorAll('.coins').forEach(e => { e.textContent = save.coins; }); }
function sound() { Sfx.mute(save.mute); Sfx.musicOn(save.music); Sfx.volume(save.mvol, save.svol); }
/** 배경음악·효과음 볼륨 두 줄. 그림을 누르면 끄고 켜고, 막대나 -·+ 로 다섯 칸을 고른다. 0칸 = 끔 */
function soundRows() {
  const row = (name, icon, get, set) => {
    const bars = [1, 2, 3, 4, 5].map(k => { const b = el('button', 'lv', el('i')); b.type = 'button'; b.setAttribute('aria-label', `${name} 볼륨 ${k}`); b.onclick = () => put(k); return b; });
    const on = btn('', () => {}, '', icon), less = btn('-', () => {}), more = btn('+', () => {});
    const show = () => { const v = get(); bars.forEach((b, k) => b.classList.toggle('on', k < v)); on.classList.toggle('green', v > 0); on.classList.toggle('gray', !v); on.setAttribute('aria-label', `${name} ${v ? '끄기' : '켜기'}`); less.disabled = !v; more.disabled = v === 5; };
    const put = (v) => { Sfx.unlock(); set(v); sound(); store(); show(); if (v && name === '효과음') Sfx.coin();   // 바꾼 크기를 바로 들려준다
      };
    less.setAttribute('aria-label', `${name} 작게`); more.setAttribute('aria-label', `${name} 크게`); on.onclick = () => put(get() ? 0 : -1); less.onclick = () => put(Math.max(0, get() - 1)); more.onclick = () => put(Math.min(5, get() + 1)); show();
    return el('div', 'vol', on, el('span', '', name), less, el('div', 'lvs', ...bars), more);
  };
  return el('div', 'vols',   // 켤 때(-1)는 끄기 전 볼륨으로
    row('배경음악', 'note', () => save.music ? save.mvol : 0, (v) => { save.music = v !== 0; if (v > 0) save.mvol = v; }),
    row('효과음', 'snd', () => save.mute ? 0 : save.svol, (v) => { save.mute = v === 0; if (v > 0) save.svol = v; }));
}
function settings() { popup('설정', [soundRows(), ...(saved ? [] : [el('div', '', '지금은 저장이 막혀 있어요.\n사생활 보호 모드인지 확인해 주세요.')])], [btn('기록 저장·옮기기', () => saveBox(), '', 'down'), btn('닫기', () => {}, 'gold', 'close')]); }

// ═════════════════════════════ 기록 저장 ═════════════════════════════
const when = (t) => { const d = new Date(t); return `${d.getMonth() + 1}월 ${d.getDate()}일 ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`; };
const summary = (o) => `${o.cleared ? placeOf(o.cleared) + '까지' : '처음부터'} · 코인 ${o.coins}`;
let offline = false;
function saveBox(note = '') {
  store(); const pick = document.createElement('input'); pick.type = 'file'; pick.accept = '.txt,text/plain'; pick.onchange = async () => { if (pick.files[0]) load1(await pick.files[0].text()); };
  popup('기록 저장·옮기기', [el('div', 'cell green now', el('b', '', saved ? '이 기기에 자동 저장 중' : '저장이 막혀 있어요'), summary(save), el('span', '', `${when(save.at)}${offline ? ' · 인터넷 없이도 켜져요' : ''}`)),
    el('div', '', note || '파일이나 코드로 따로 보관하면\n다른 기기나 홈 화면 앱에서\n이어서 할 수 있어요.')],
  [btn('파일로 저장', toFile, 'gold', 'down'), btn('파일 불러오기', () => { saveBox(); pick.click(); }, '', 'up'), btn('코드 복사', toCode, '', 'copy'), btn('코드 넣기', fromCode, '', 'paste'), btn('닫기', () => {}, '', 'close')]);
}
async function toFile() {
  const d = new Date(), name = `ssak-puzzle-${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}.txt`, file = new File([pack()], name, { type: 'text/plain' }); saveBox();
  if (matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return saveBox('기록 파일을 내보냈어요!'); } catch (e) { if (e.name === 'AbortError') return; } }
  const a = document.createElement('a'); a.href = URL.createObjectURL(file); a.download = name; a.click(); later(() => URL.revokeObjectURL(a.href), 5000); saveBox('기록 파일을 저장했어요!\n다운로드 폴더를 확인해 주세요.');
}
const codeArea = (v) => { const t = el('textarea', 'code'); t.value = v; t.spellcheck = false; t.setAttribute('aria-label', '기록 코드'); return t; };
async function toCode() {
  const code = pack(); try { await navigator.clipboard.writeText(code); saveBox('코드를 복사했어요!\n옮길 곳에서 붙여넣어 주세요.'); }
  catch { const t = codeArea(code); t.readOnly = true; popup('기록 코드', [el('div', '', '길게 눌러 모두 복사해 주세요.'), t], [btn('돌아가기', () => saveBox(), 'gold', 'back')]); t.select(); }
}
function fromCode() { const t = codeArea(''); t.placeholder = 'SSAK1. 으로 시작하는 코드'; popup('코드 붙여넣기', [t], [btn('불러오기', () => load1(t.value), 'gold', 'up'), btn('돌아가기', () => saveBox(), '', 'back')]); }
/** 불러오기 전에 지금 기록과 나란히 보여주고 한 번 더 묻는다 */
function load1(text) {
  const r = unpack(text); if (!r) return saveBox('쓱싹퍼즐 기록이 아니에요.\n파일이나 코드를 다시 확인해 주세요.');
  popup('이 기록으로 바꿀까요?', [el('div', 'cell slot now', el('b', '', '지금 기록'), summary(save)), el('div', 'cell gold now', el('b', '', '불러올 기록'), summary(r)), el('div', '', '지금 기록은 사라져요.')],
    [btn('그만두기', () => saveBox(), '', 'close'), btn('바꾸기', () => { restore(r); gifts(); starGifts(); const more = backPay(); store(); sound(); goTitle(); popup('불러왔어요!', [catSay('어서 오라냥!\n기다리고 있었다냥.', 'love'), ...(more ? [el('div', 'line bonus', el('b', '', '두 배 코인'), el('span', '', pic('coin', 12, 11), `+${more}`))] : [])], [btn('좋아요', () => {}, 'gold', 'ok')]); }, 'gold', 'ok')]);
}
// ═════════════════════════════ 홈 화면에 추가 ═════════════════════════════
const UA = navigator.userAgent, IOS = /iP(hone|ad|od)/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1), PHONE = IOS || /Android/.test(UA);
const INAPP = /KAKAOTALK/i.test(UA) ? '카카오톡' : /NAVER\(/.test(UA) ? '네이버 앱' : /Instagram/.test(UA) ? '인스타그램' : /FBAN|FBAV/.test(UA) ? '페이스북' : /\bLine\//.test(UA) ? '라인' : '';
/** 브라우저가 추가 창을 띄워 주면 바로 띄우고, 아니면 그 기기에서 하는 방법을 알려준다. 아이폰 앱은 저장 공간이 따로라 기록 코드도 챙겨 준다 */
async function pin(note = '') {
  const ask = window.pinAsk, move = save.cleared > 0 && (IOS || INAPP), url = location.href.split(/[?#]/)[0];
  if (ask) { window.pinAsk = null; await ask.prompt(); return; }
  const steps = (...a) => el('div', 'steps', ...a.map(([t, i], n) => el('div', '', el('b', '', String(n + 1)), el('span', '', t), ...(i ? [mark(i)] : [])))), said = note || (move ? '새 화면에서는 기록이 비어 있어요.\n코드를 복사해 두면 이어서 해요.' : '');
  const copy = async (text, ok) => { try { await navigator.clipboard.writeText(text); pin(ok); } catch { const t = codeArea(text); t.readOnly = true; popup('길게 눌러 복사하기', [t], [btn('돌아가기', () => pin(), 'gold', 'back')]); t.select(); } };
  const row = [...(move ? [btn('기록 코드 복사', () => copy(pack(), '코드를 복사했어요!\n새 화면에서 붙여넣어 주세요.'), '', 'copy')] : [])], foot = said ? [el('div', '', said)] : [];
  if (INAPP) {
    const go = /KAKAOTALK/i.test(UA) ? `kakaotalk://web/openExternal?url=${encodeURIComponent(url + (move ? '#r=' + encodeURIComponent(pack()) : ''))}` : IOS ? '' : `intent://${url.replace(/^https?:\/\//, '')}#Intent;scheme=https;end`;
    return popup('밖에서 열어 주세요', [el('div', '', `${INAPP} 안에서는\n홈 화면에 추가할 수 없어요.`), ...(!note && move && /KAKAO/i.test(UA) ? [el('div', '', '밖에서 열면 하던 기록도\n함께 가져가요.')] : foot)], [...row, btn('닫기', () => {}, '', 'close'), go ? btn('밖에서 열기', () => { location.href = go; }, 'gold', 'next') : btn('주소 복사', () => copy(url, '주소를 복사했어요!\n사파리에 붙여넣어 주세요.'), 'gold', 'copy')]);
  }
  popup(PHONE ? '홈 화면에 추가' : '북마크에 추가', [IOS ? steps(['공유 단추 누르기', 'share'], ["'홈 화면에 추가' 고르기", 'pin'], ["'추가' 누르기", 'ok']) : PHONE ? steps(['브라우저 메뉴 열기', 'grid'], ["'홈 화면에 추가' 고르기", 'pin'], ["'추가' 누르기", 'ok']) : steps([`${/Mac/.test(UA) ? 'Cmd' : 'Ctrl'} + D 누르기`], ["'완료' 누르기", 'ok']), ...foot], [...row, btn('알겠어요', () => {}, 'gold', 'ok')]);
}
/** 주소에 실려 온 기록(#r=코드). 지금 기록과 견주어 보여주고 바꿀지 묻는다 */
function carried() {
  const m = location.hash.match(/^#r=(.+)$/); if (!m) return false; history.replaceState(null, '', location.pathname + location.search); let c = ''; try { c = decodeURIComponent(m[1]); } catch { return false; }
  const r = unpack(c); if (!r || (r.cleared === save.cleared && r.coins === save.coins)) return false; load1(c); return true;
}
/** 아이폰 홈 화면 앱을 처음 켰을 때: 사파리에서 하던 기록을 이어 할지 한 번만 묻는다 */
function moved() {
  if (!(APP && IOS) || save.cleared || localStorage.ssak_pixel_moved) return; localStorage.ssak_pixel_moved = 1;
  popup('하던 기록이 있나요?', [catSay('복사한 코드를 넣으면\n이어서 할 수 있다냥!', 'love')], [btn('처음부터', () => {}, '', 'play'), btn('코드 넣기', fromCode, 'gold', 'paste')]);
}
/** 브라우저에 기록을 지우지 말아 달라 부탁하고, 게임 파일도 기기에 받아 둔다 */
function keepOnDevice() {
  navigator.storage?.persist?.().catch(() => {}); const sw = navigator.serviceWorker; if (!sw) return;
  sw.addEventListener('message', (e) => { if (e.data === 'saved') offline = true; });
  const mark = [location.href.split(/[?#]/)[0], ...document.querySelectorAll('link[href],script[src]')].map(e => e.href || e.src || e), css = ['c_cream', 'c_gold', 'c_green', 'c_gray', 'c_slot', 'frame'].map(n => new URL(`assets/${n}.png${V}`, location.href).href);
  sw.register('sw.js').then(() => sw.ready).then(r => r.active.postMessage([...new Set([...mark, ...css, ...performance.getEntriesByType('resource').map(e => e.name)])])).catch(() => {});
}
const doneItems = () => ITEMS.filter(full).length;
/** 메인. 배경은 지금 다니는 곳으로 바뀐다 */
// 새 물건 알림: 메인 단추 → 탭 → 카드 순서로 빨간 점이 이어진다. 탭을 열면 본 것으로 치고, 카드의 점은 메인으로 나갈 때까지 남는다
let visit = {}; const dotMark = () => el('em', 'dot');
const GOODS = { hair: HAIR, wear: WEAR, acc: ACC.filter(a => !isCat(a.at)), cat: ACC.filter(a => isCat(a.at)) };
const goodsOf = (k) => GOODS[k] || (k.startsWith('r_') ? ROOM.filter(o => RTAB.find(r => 'r_' + r[0] === k)[2].includes(o.at)) : []), newIn = (k) => goodsOf(k).some(o => isNew(o, k));
let lit = []; const sawTab = (k) => { const s = goodsOf(k).filter(o => save.shine.includes(o.k)).map(o => o.k); lit.push(...s); save.shine = save.shine.filter(q => !s.includes(q)); visit[k] ??= sawOf(k); save.saw[k] = save.cleared; store(); return visit[k]; };
/** 출석 도장판. 메인에 가만히 있을 때만 뜬다(한 판이라도 깬 다음부터) */
function daily() {
  if (scene !== 'title' || town || !save.cleared || !dueDay() || !$('popup').classList.contains('hidden') || $('title').classList.contains('hidden')) return;
  const n = save.days % 7;
  popup('오늘의 출석', [catSay(n === 6 ? '일주일 다 채웠다냥!\n오늘은 많이 준다냥.' : '오늘도 와줬구냥!\n코인 받아가라냥.', 'love'),
    el('div', 'week', ...DAILY.map((c, i) => el('div', i < n ? 'past' : i === n ? 'today' : '', el('i', '', i < n ? pic('catch', 11, 9) : pic('coin', 12, 11)), el('b', '', String(c)))))],
    [btn(`${DAILY[n]}코인 받기`, () => { if (checkIn()) { coins(); later(Sfx.coin, 60); } }, 'gold', 'coin')]);
}
/** 메인에 가만히 있을 때: 새로 열린 하드모드부터 알리고, 그다음 출석 */
function greet() { if (scene !== 'title' || town || !$('popup').classList.contains('hidden') || $('title').classList.contains('hidden')) return; if (!hardNews(() => later(daily, 250))) daily(); }
/** 다른 창에서 하던 기록이 더 새것이면 맞춘다. 판을 닦는 중이면 화면은 그대로 둔다 */
function sync() { if (!catchUp()) return; sound(); if (scene === 'title') { $('popup').classList.add('hidden'); goTitle(); } }
// 전환 효과: 새 화면은 바로 바뀌고, 그 위를 벽 색으로 덮었다가 걸레로 닦듯 네모 도트로 걷어낸다. 누르는 데는 방해하지 않는다
const SWEEP = 340, CELL = 6, CALM = matchMedia('(prefers-reduced-motion: reduce)'); let here = '', depth = 0, turn = 0;
/** 화면이 정말 바뀌었을 때만. key: 화면 이름, deep: 얼마나 안쪽 화면인가(뒤로 가면 반대쪽으로 닦는다) */
function sweep(key, deep) {
  if (key === here) return; const first = !here, dir = deep < depth ? -1 : 1, me = ++turn, c = $('veil'), g = c.getContext('2d'); here = key; depth = deep; if (first || CALM.matches) return c.classList.add('hidden');
  let t0 = 0, gone; const draw = (t) => {
    if (me !== turn) return; const cols = Math.ceil(W / CELL), rows = Math.ceil(H / CELL);
    if (!t0) { t0 = t; gone = new Uint8Array(cols * rows); c.width = W; c.height = H; g.fillStyle = top0; g.fillRect(0, 0, W, H); c.classList.remove('hidden'); return requestAnimationFrame(draw); }
    const k = Math.min(1, (t - t0) / SWEEP), front = k * 1.5 - .1; if (k === 1) return c.classList.add('hidden');
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
      const i = y * cols + x; if (gone[i] === 2) continue; const far = (dir > 0 ? x : cols - 1 - x) / cols + BAYER[(y % 4) * 4 + x % 4] / 60 + y / rows * .12, a = front - far;
      if (a > .09) { gone[i] = 2; g.clearRect(x * CELL, y * CELL, CELL, CELL); } else if (a > 0 && !gone[i]) { gone[i] = 1; g.fillStyle = (x + y) % 3 ? '#ffffff' : '#d9f0fa'; g.fillRect(x * CELL, y * CELL, CELL, CELL); }
    }
    requestAnimationFrame(draw);
  };
  requestAnimationFrame(draw);
}
function goTitle() {
  sweep('title', 0);
  later(greet, 350);
  town = slide = null;  Sfx.music('title'); if (scene === 'play' && !st.hard && state === 'pause' && undo.length) { save.run = 0; store(); } scene = state = 'title'; $('labels').classList.add('hidden'); P = PLACE[areaOf(Math.min(stages.length, save.cleared + 1))];
  $('page').classList.add('hidden'); $('title').classList.remove('hidden'); const h = new Date().getHours(); skin(h >= 19 || h < 6 ? mix(P.wall, (c, i) => c * [143, 143, 196][i] / 255) : P.wall); coins();
  $('tStart').replaceChildren(mark('play'), ...(TEST ? ['난이도 맛보기'] : !save.cleared ? ['시작하기'] : save.cleared < stages.length ? ['이어하기 ', el('small', '', placeOf(save.cleared + 1))] : ['다시 하기']));
  visit = {}; lit = []; for (const [id, on] of [['tShop', Object.keys(GOODS).some(newIn)], ['tRoom', RTAB.some(r => newIn('r_' + r[0]))], ['tBag', save.news.length > 0], ['tCup', save.trophies.length > (save.saw.cup ?? 0)]]) document.querySelector(`#${id} .dot`).classList.toggle('hidden', !on);
}
function play(i) { town = slide = null; $('title').classList.add('hidden'); $('page').classList.add('hidden'); start(i); }
function page(title) { sweep(title, title === '스테이지' ? 2 : 1); document.querySelector('.hold, .stay')?.remove(); $('pBody').onscroll = null; $('title').classList.add('hidden'); $('pTitle').textContent = title; $('pTabs').replaceChildren(); $('pFoot').replaceChildren(); $('pBody').className = ''; $('pBody').replaceChildren(); $('page').classList.remove('shut', 'over'); slide = town = null; goBack = goTitle; $('pBody').scrollTop = 0; $('page').classList.remove('hidden'); skin(PLACE[0].wall); backdrop(PLACE[0]); coins(); return $('pBody'); }

/** 화면 위쪽 탭. 줄 하나: [열쇠, 이름, 잠김?] */
function tabs(list, now, go, key = '') { $('pTabs').replaceChildren(...list.map(([k, n, lock]) => { const t = el('button', `tab ${k === now ? 'gold' : lock ? 'gray' : 'slot'}`, n, ...(newIn(key + k) ? [dotMark()] : [])); t.type = 'button'; t.onclick = () => { Sfx.unlock(); Sfx.tap(); go(k); }; return t; })); }
/** 장소 넘기는 줄: < 카페 12/20 >. 장소가 늘어도 자리를 더 차지하지 않는다. 화면을 옆으로 밀어도 넘어간다 */
function placeRow(area, sub, done, go, hot = () => false) {
  const last = PLACE.length - 1, to = (d) => { if (area + d >= 0 && area + d <= last) { Sfx.unlock(); Sfx.tap(); go(area + d); } };
  const arrow = (d, name) => { const b = el('button', `btn go ${d > 0 ? 'r' : ''}`, pic('ic_back', 8, 8)); b.type = 'button'; b.disabled = area + d < 0 || area + d > last; b.classList.toggle('gray', b.disabled); b.setAttribute('aria-label', name); b.onclick = () => to(d); if (PLACE.some((_, i) => (i - area) * d > 0 && hot(i))) b.append(dotMark()); return b; };
  $('pTabs').replaceChildren(arrow(-1, '이전 장소'), el('div', 'cell mid', el('div', '', el('b', '', PLACE[area].name), save.cleared < area * 20 ? pic('lock', 10, 10, .8) : el('small', '', sub)), el('div', 'pips', ...PLACE.map((_, i) => el('i', i === area ? 'on' : done(i) ? 'ok' : '')))), arrow(1, '다음 장소'));
  slide = to;
}
let slide = null, goBack = null, town = null;          // 옆으로 밀 때 할 일, 뒤로 단추가 갈 곳, 지금 열린 지도
/** 동네 지도의 자리(자취방이 있는 아래 180×600 기준): 누르는 칸 [x, y, 폭, 높이], 이름표 가운데·위, 주인공이 서는 곳, 불 꺼진 그림. 위로 늘어난 TY 칸은 음수 */
const TY = 574, TOWN = [
  { hit: [14, 484, 62, 82], sign: [32, 553], at: [99, 568] },
  { hit: [104, 400, 72, 78], sign: [151, 462], at: [94, 470], off: [100, 400, 78, 63] },
  { hit: [12, 308, 64, 78], sign: [35, 371], at: [92, 392], off: [10, 308, 70, 63] },
  { hit: [102, 196, 64, 88], sign: [148, 269], at: [88, 284], off: [98, 190, 74, 77] },
  { hit: [12, 92, 68, 80], sign: [34, 156], at: [93, 168], off: [8, 56, 78, 100] },
  { hit: [102, 0, 70, 84], sign: [150, 68], at: [101, 97], cat: 24, off: [100, -6, 74, 72] },
  { hit: [12, -89, 70, 82], sign: [40, -16], at: [92, 0], off: [6, -104, 84, 82] },
  { hit: [102, -194, 70, 86], sign: [150, -124], at: [92, -98], cat: 24, off: [98, -204, 78, 78] },
  { hit: [12, -290, 70, 90], sign: [40, -208], at: [92, -192], off: [6, -296, 86, 82] },
  { hit: [102, -392, 70, 92], sign: [150, -316], at: [92, -290], cat: 24, off: [98, -398, 78, 80] },
  { hit: [14, -471, 66, 78], sign: [32, -410] },          // 아직 공사 중인 다음 장소
];
function townPage(area = areaOf(Math.min(stages.length, save.cleared + 1))) {
  const b = page('우리 동네'), c = el('canvas'), m = el('div', 'town', c); $('page').classList.add('over'); c.width = W; c.height = 600 + TY; m.style.height = `calc(${600 + TY} * var(--px))`; skin('#a6cb79');
  TOWN.forEach(({ hit: [x, y, w, h], sign: [sx, sy] }, i) => {
    const q = PLACE[i], n = Math.max(0, Math.min(20, save.cleared - i * 20)), shut = save.cleared < i * 20, a = el('button', 'spot'), u = (e, k, v) => { e.style[k] = `calc(${v} * var(--px))`; };
    const t = !q ? el('span', 'sign gray', '준비 중') : el('span', `sign ${shut ? 'gray' : n < 20 ? 'gold' : ''}`, q.name, shut ? pic('lock', 10, 10, .7) : n < 20 ? el('small', '', `${n}/20`)   : hardOpen(i) && hardDone(i) < HARD[i] ? el('small', 'hard', `하드 ${hardDone(i)}/${HARD[i]}`) : pic('star_m', 9, 7), ...(hardOpen(i) && hardDone(i) === HARD[i] ? [pic('star_m', 9, 7)] : []));
    a.type = 'button'; u(a, 'left', x); u(a, 'top', y + TY); u(a, 'width', w); u(a, 'height', h); u(t, 'left', sx - x); u(t, 'top', sy - y); a.append(t);
    a.setAttribute('aria-label', !q ? '준비 중인 장소' : `${q.name}${shut ? ', 잠김' : `, 20판 중 ${n}판`}`);
    a.onclick = () => { Sfx.unlock(); Sfx.tap(); if (q) return stagePage(i); t.textContent = '곧 열려요!'; setTimeout(() => { t.textContent = '준비 중'; }, 1600); }; m.append(a);
  });
  b.append(m);
  // 이름이 긴 간판도 화면 밖으로 나가지 않게 안쪽으로 민다
  const px = cv.clientWidth / W; TOWN.forEach(({ hit: [x], sign: [sx] }, i) => { const t = m.querySelectorAll('.sign')[i], half = t.offsetWidth / px / 2; t.style.left = `calc(${Math.max(half + 3, Math.min(W - 3 - half, sx)) - x} * var(--px))`; });
  town = { g: c.getContext('2d'), at: areaOf(Math.min(stages.length, save.cleared + 1)), t: -1 }; drawTown();
  const u = cv.clientWidth / W; b.scrollTop = (TOWN[area].at[1] + TY) * u - b.clientHeight * .56;
}
/** 지도는 1초에 여덟 번만 다시 그린다 — 도트가 톡톡 움직이는 맛도 나고 배터리도 아낀다 */
function drawTown() {
  const k = Math.floor(clock * 8); if (!town || town.t === k) return; town.t = k; const { g, at } = town, dot = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
  g.imageSmoothingEnabled = false; g.drawImage(IMG.town, 0, 0); TOWN.forEach((q, i) => { if (q.off && save.cleared < i * 20) { const [x, y, w, h] = q.off; g.drawImage(IMG.town_lock, x, y + TY, w, h, x, y + TY, w, h); } }); g.translate(0, TY);
  [[6, 210], [30, 199], [60, 194], [76, 192], [118, 183], [140, 176], [158, 171]].forEach(([x, y], i) => { const f = (k + i * 5) % 24; if (f < 12) dot(x + f / 3, y, f < 3 || f > 8 ? 3 : 6, 1, '#e2f7fa'); });   // 물결
  for (const [x, y, on] of [[62, 482, true], [116, 197, save.cleared >= 60], [65, 55, save.cleared >= 80]]) if (on) for (let i = 0; i < 3; i++) {     // 굴뚝 연기
    const f = (clock * .32 + i / 3) % 1, r = Math.round(1 + f * 3); g.globalAlpha = f > .75 ? .45 : .85; const cx = x + Math.sin(f * 5 + i) * 1.5 + f * 3, cy = y - f * 15; dot(cx - r, cy - r + 1, r * 2, r * 2 - 2, '#fffdf4'); dot(cx - r + 1, cy - r, r * 2 - 2, r * 2, '#fffdf4'); g.globalAlpha = 1;
  }
  [[46, 468, '#fff9ea'], [150, 322, '#ffe08a'], [66, 592, '#d9c8f4'], [112, 224, '#fff9ea'], [150, 104, '#fabcc8'], [130, -40, '#ffe08a'], [40, -100, '#fabcc8'], [140, -230, '#fff9ea'], [40, -300, '#ffe08a'], [132, -412, '#d9c8f4']].forEach(([x, y, c], i) => {   // 나비
    const bx = Math.round(x + Math.sin(clock * .5 + i * 2) * 11), by = Math.round(y + Math.sin(clock * 1.3 + i) * 5), up = (k + i) % 4 < 2; dot(bx, by, 1, 3, '#46303a'); for (const d of [-1, 1]) { dot(d < 0 ? bx - (up ? 1 : 2) : bx + 1, by - (up ? 1 : 0), up ? 1 : 2, 2, c); if (!up) dot(bx + d, by + 2, 1, 1, c); }
  });
  const star = (x, y, r) => { dot(x - r, y, r * 2 + 1, 1, '#fffdf0'); dot(x, y - r, 1, r * 2 + 1, '#fffdf0'); };          // 다 치운 곳은 반짝반짝
  TOWN.forEach((q, i) => { if (PLACE[i] && save.cleared >= (i + 1) * 20) { const [x, y, w] = q.hit; [[-1, 18], [w - 3, 8], [w * .5, 34], [4, 46]].forEach(([a, b], n) => { const f = (k + n * 5 + i * 3) % 20; if (f < 6) star(Math.round(x + a), y + b, f === 0 || f === 5 ? 1 : 2); }); } });
  const [hx, hy] = TOWN[at].at, sh = (x, y, w) => { g.fillStyle = 'rgba(58,60,50,.28)'; g.fillRect(x - w / 2 + 2, y, w - 4, 1); g.fillRect(x - w / 2, y + 1, w, 2); g.fillRect(x - w / 2 + 2, y + 3, w - 4, 1); };
  sh(hx, hy - 1, 18); girlDraw(g, [0, 1, 0, 2][Math.floor(clock * 2.2) % 4], hx - AX, hy - AY); const side = TOWN[at].cat || -25; sh(hx + side, hy + 4, 18); catDraw(g, 'basic', 0, hx + side - 15, hy - 20);
  g.translate(0, -TY); [[20, -4], [84, -8], [146, -5], [184, 3], [112, 8], [50, 12], [4, 14], [158, 17]].forEach(([x, y], i) => g.drawImage(IMG.town_cloud, Math.round(x - 32 + Math.sin(clock * .22 + i * 1.7) * 5), y));                      // 위쪽은 구름에 가려진 아직 모르는 곳
}
/** 스테이지 고르기 — 뒤에는 그 장소, 앞에는 그 장소의 바닥. 깬 판은 깨끗한 타일, 남은 판은 얼룩진 타일 */
function stagePage(area = areaOf(Math.min(stages.length, save.cleared + 1)), hard = false) {
  const b = page('스테이지'), p = PLACE[area], shut = save.cleared < area * 20, g = el('div', 'floor'), [c0, c1, c2] = p.frame; hard = hard && hardOpen(area);
  placeRow(area, hard ? `하드 ${hardDone(area)}/${HARD[area]}` : `${Math.max(0, Math.min(20, save.cleared - area * 20))}/20`, (i) => save.cleared >= (i + 1) * 20, stagePage); goBack = () => townPage(area); b.className = 'stage'; $('page').classList.toggle('shut', shut); skin(shut ? mix(p.wall, (c, i) => c * .58 + [52, 36, 66][i] * .42) : p.wall);
  g.style.setProperty('--f', c0); g.style.setProperty('--fh', c1); g.style.setProperty('--fl', c2);
  // 보통 | 하드. 아직이면 자물쇠를 보여 주고, 누르면 여는 법을 알려 준다
  const lid = el('div', 'view'), pick = (name, on, fn, ...x) => { const t = el('button', `tab ${on ? 'gold' : 'slot'}`, name, ...x); t.type = 'button'; t.onclick = () => { Sfx.unlock(); Sfx.tap(); fn(); }; return t; };
  if (HARD[area] && !shut) lid.append(el('div', 'level', pick('보통', !hard, () => stagePage(area)), pick('하드', hard, () => hardOpen(area) ? stagePage(area, true) : popup('하드모드', [demo(hardMode(area), p), el('div', '', `${p.name} 20판을 모두 깨면\n${MODES[hardMode(area)].name} ${HARD[area]}판이 열려요!`)], [btn('좋아요', () => {}, 'gold', 'ok')]), ...(hardOpen(area) ? [] : [pic('lock', 10, 10, .8)]))));
  if (hard) {
    const n = hardDone(area), m = hardMode(area), pics = { cat: [3, 4, 5, 6], rub: [7, 8, 9, 10, 11] }[m];
    hards[area].forEach((_, k) => { const done = k < n, now = k === n, t = el('button', `lvl ${done ? 'done' : now ? 'now' : 'yet'}`, cut('tiles' + p.x, 0, T, T, 7), ...(done ? [] : [m === 'foam' ? lump(k % 4) : cut('modes', pics[(k * 7 + (k / 5 | 0)) % pics.length], T, T, 13)]), el('b', '', String(k + 1))), row = el('span', 'st');
      if (done) for (let q = 0; q < 3; q++) row.append(pic(q < save.hard[`${area}-${k + 1}`] ? 'star_m' : 'star_m_off', 9, 7)); else if (!now) row.append(pic('lock', 10, 10, .8)); t.type = 'button'; t.append(row); t.disabled = !done && !now; t.setAttribute('aria-label', `${p.name} 하드 ${k + 1}판${done ? '' : now ? '' : ', 잠김'}`); t.onclick = () => { Sfx.unlock(); Sfx.tap(); playHard(area, k); }; g.append(t); });
    b.append(lid, g, hardFoot(area)); return scenery(p);
  }
  stages.slice(area * 20, area * 20 + 20).forEach((s, k) => {
    const done = s.id <= save.cleared, now = s.id === save.cleared + 1, c = cut('tiles' + p.x, done ? 0 : now ? 2 : 1 + (k * 7 + area) % 2, T, T, 7), t = el('button', `lvl ${done ? 'done' : now ? 'now' : 'yet'}`, el('b', '', String(k + 1))), row = el('span', 'st');
    if (done) for (let q = 0; q < 3; q++) row.append(pic(q < (save.stars[s.id] || 0) ? 'star_m' : 'star_m_off', 9, 7)); else if (!now) row.append(pic('lock', 10, 10, .8));
    t.type = 'button'; t.prepend(c); t.append(row); if (save.miss[s.id]) t.append(el('i', 'hid', pic('catch', 11, 9))); t.disabled = !done && !now; t.setAttribute('aria-label', `${p.name} ${k + 1}판${done ? `, 별 ${save.stars[s.id] || 0}개` : now ? '' : ', 잠김'}`); t.onclick = () => { Sfx.unlock(); Sfx.tap(); play(s.id - 1); }; g.append(t);
  });
  const w = WEAR.find(q => q.gift === area), mine = save.own.includes(w.k), n = Math.max(0, Math.min(20, save.cleared - area * 20));
  // 아래 세 칸: 다 깨면 받는 옷, 별 40개 가구, 별 60개 옷. 누르면 크게 보여 준다
  const have = starsIn(area), room = ROOM.find(o => o.star === area), star = WEAR.find(o => o.star === area), hat = ACC.find(o => o.star === area);
  const prize = (o, art, big, k, need, how, extra = '') => { const got = save.own.includes(o.k), t = el('button', `cell prize3 ${got ? 'gold' : ''}`, art, got ? el('span', '', '받았어요') : el('span', '', ...(o.star >= 0 ? [pic('star_m', 9, 7)] : ['판 ']), `${k}/${need}`)); t.type = 'button'; t.setAttribute('aria-label', `${o.name}, ${how}`); t.onclick = () => { Sfx.unlock(); Sfx.tap(); popup(o.name, [el('div', 'pair show', ...big), el('div', '', got ? `${extra}선물로 받았어요!` : `${how}\n${extra}선물로 드려요!  ${k}/${need}`)], [btn('좋아요', () => {}, 'gold', 'ok')]); }; return t; };
  const doll = (k, z) => level(girlPic(save.hair, k, 0, z, [10, 0, 32, 46], false), z, true);
  b.append(lid, g, shut ? el('div', 'cell soon gray', girlPic(save.hair, w.k, 0, 1, [11, 9, 30, 25], false), el('span', '', `${josa(PLACE[area - 1].name, '을', '를')} 모두 깨면 열려요`)) : el('div', 'prizes',
    prize(w, doll(w.k, .8), [doll(w.k, 1.6)], n, 20, `${p.name} 20판을 모두 깨면`), prize(room, roomPic(room, .8), [roomPic(room, 1.8)], Math.min(40, have), 40, `${p.name}에서 별 40개를 모으면`), prize(star, doll(star.k, .8), [doll(star.k, 1.6), catPic(1.5, 'happy', { catfur: save.acc.catfur, cathat: hat.k })], have, 60, `${p.name}에서 별 60개를 다 모으면`, '고양이 모자까지 ')));
  scenery(p);
}
/** 가구가 바닥 틀 바로 위에 서도록 배경 자리를 맞춘다 */
function scenery(p) { const u = cv.clientWidth / W, f = document.querySelector('.floor'); if (!f) return; view = p; backdrop(p, Math.min(0, Math.round((f.getBoundingClientRect().top - $('page').getBoundingClientRect().top) / u) - 283)); }
/** 목록 화면의 배경. 게임 화면과 똑같이 180칸 캔버스에 그려야 아이폰에서도 도트가 또렷하다. y 가 없으면 벽지만 */
function backdrop(p, y) {
  const c = $('back'), g = c.getContext('2d'); c.width = W; c.height = H; g.fillStyle = p.wall; g.fillRect(0, 0, W, H);
  const n = y === undefined ? '' : 'bg_title' + p.x; if (n) g.drawImage(IMG[n], 0, y); else stripes(g, H);
  melt(g, p, n, y);
}
/** 홈 화면 앱: 상태 줄은 한 가지 색만 칠할 수 있다. 벽 무늬를 위로 갈수록 점점 성기게 지워 그 색과 이어지게 한다. 벽에 걸린 물건은 건드리지 않는다 */
const FADE = {};
function melt(g, p, name, y) {
  if (!APP) return; const n = Math.floor(12 * W / cv.clientWidth), h = n + 26, key = [name, y, n].join();
  if (!FADE[key]) {
    const c = document.createElement('canvas'), q = c.getContext('2d'); c.width = W; c.height = h; q.fillStyle = p.wall; q.fillRect(0, 0, W, h);
    if (name) q.drawImage(IMG[name], 0, y); else stripes(q, h);
    const d = q.getImageData(0, 0, W, h), a = d.data, w = [1, 3, 5].map(i => parseInt(p.wall.slice(i, i + 2), 16));
    for (let i = 0; i < W * h; i++) { const x = i % W, r = Math.floor(i / W), o = i * 4, near = w.every((v, k) => Math.abs(v - a[o + k]) < 40), on = r < n || near && BAYER[(r % 4) * 4 + x % 4] >= (r - n) / 26 * 16; w.forEach((v, k) => { a[o + k] = v; }); a[o + 3] = on ? 255 : 0; }
    q.putImageData(d, 0, 0); FADE[key] = c;
  }
  g.drawImage(FADE[key], 0, 0);
}
function stripes(g, h) { g.fillStyle = '#f1d8aa'; for (let x = 0; x < W; x += 12) g.fillRect(x, 0, 4, h); }

let look = {}, view = PLACE[0];
const TABS = [['hair', '헤어'], ['wear', '옷'], ['acc', '악세서리'], ['cat', '고양이'], ['tool', '도구']];
const CATAT = ['catfur', 'cathat', 'catface', 'cat'];
// ── 내 방 꾸미기(미니룸). 자리마다 하나씩, 뒤에서 앞으로 겹쳐 그린다
const LAYER = ['floor', 'wall', 'win', 'pic', 'deco', 'rug', 'bed', 'side', 'desk', 'toy'], SPOT = { wall: '벽지', win: '창문', floor: '바닥', rug: '러그', bed: '침대', desk: '왼쪽 자리', side: '오른쪽 자리', pic: '액자', deco: '벽 장식', toy: '소품' };
const RTAB = [['wall', '벽·바닥', ['wall', 'floor', 'rug']], ['win', '창문', ['win']], ['pic', '벽장식', ['pic', 'deco']], ['bed', '침대', ['bed']], ['set', '가구', ['side', 'desk', 'toy']]];
const ROOM0 = Object.fromEntries(ROOM.filter(o => !o.price).map(o => [o.at, o.k])), inRoom = (r, at) => ROOM.find(o => o.k === (r[at] || ROOM0[at]));
function roomDraw(g, r, t = 0, mood = '') {
  g.clearRect(0, 0, RW, RH); LAYER.forEach(at => { const o = inRoom(r, at); if (o) { const [sx, sy, w, h, x, y] = o.r; g.drawImage(IMG.room, sx, sy, w, h, x, y, w, h); } });
  const sh = (cx, y, w) => { g.fillStyle = 'rgba(58,38,50,.22)'; g.fillRect(cx - w / 2 + 2, y, w - 4, 1); g.fillRect(cx - w / 2, y + 1, w, 2); g.fillRect(cx - w / 2 + 2, y + 3, w - 4, 1); };
  sh(95, 113, 18); girlDraw(g, mood ? POSE.proud : POSE.stand, 70, 70); sh(123, 115, 18); catDraw(g, mood || (t % 12 === 11 ? 'blink' : 'basic'), t >> 1 & 1, 111, 90);
}
/** 카드에 넣는 그림: 벽지와 바닥은 한 조각만 크게, 나머지는 물건 그대로 */
function roomPic(o, k = 1) {
  const [sx, sy, w, h] = o.r, big = o.at === 'wall' || o.at === 'floor', cw = big ? 44 : w, ch = big ? 34 : h, c = document.createElement('canvas'), g = c.getContext('2d'); c.width = cw; c.height = ch;
  g.drawImage(IMG.room, sx + (big ? o.at === 'wall' ? 100 : (w - cw) >> 1 : 0), sy + (big ? o.at === 'wall' ? 8 : 32 : 0), cw, ch, 0, 0, cw, ch); if (big) { g.strokeStyle = '#3b2430'; g.strokeRect(.5, .5, cw - 1, ch - 1); }
  return sz(c, cw, ch, k * (cw <= 30 && ch <= 30 ? 1.5 : Math.min(1, 46 / cw, 42 / ch)));
}
function roomPage(tab = 'wall', keep = 0, hi = false, pick = '') {
  const from = sawTab('r_' + tab);
  const b = page('내 방'), say = el('div', 'cell say slim'), foot = (...x) => { say.replaceChildren(el('span', 'what', x[0]), ...x.slice(1)); $('pFoot').replaceChildren(say); }, g = el('div', 'g3'), c = document.createElement('canvas'), x = c.getContext('2d'), box = el('div', 'fit room', c); Sfx.music('title');
  tabs(RTAB.map(r => r.slice(0, 2)), tab, (k) => roomPage(k), 'r_'); b.append(g); $('page').insertBefore(el('div', 'hold', box), b); c.width = RW; c.height = H > 350 ? RH : RH - 24;   // 짧은 화면에서는 천장과 앞바닥을 조금 잘라 낸다
  b.className = 'myroom'; c.style.aspectRatio = `${RW} / ${c.height}`;
  let view = save.room, t = 0, love = hi ? 8 : 0; const draw = () => { x.setTransform(1, 0, 0, 1, 0, H > 350 ? 0 : pick === 'rug' ? -22 : -4); roomDraw(x, view, t, love > 0 ? 'love' : ''); }; draw(); const beat = setInterval(() => { if (!c.isConnected) return clearInterval(beat); t++; love--; draw(); }, 280);
  c.onclick = () => { love = 8; Sfx.unlock(); Sfx.tap(); draw(); }; // 고양이 말풍선 대신, 물건을 골랐을 때만 얇은 줄이 뜬다
  const put = (o, k, joy = true) => { lit = lit.filter(q => q !== o.k); if (k && o.price) save.room[o.at] = k; else delete save.room[o.at]; store(); roomPage(tab, b.scrollTop, joy, o.at); };
  RTAB.find(r => r[0] === tab)[2].forEach((at, n, all) => {
    if (all.length > 1) g.append(el('h3', '', SPOT[at]));
    ROOM.filter(o => o.at === at).forEach(o => {
      const own = !o.price || save.own.includes(o.k), wait = waitOf(o), shine = lockOf(o) >= 0, on = inRoom(save.room, at) === o, e = el('button', `cell ${on ? 'green' : own ? '' : wait || shine ? 'gray locked' : 'slot'}`, roomPic(o), el('span', '', o.name), on ? el('span', 'pr', '쓰는 중') : own ? el('span', 'pr', '있음') : wait ? waitTag(o) : shine ? starTag(o) : el('span', 'pr', pic('coin', 12, 11, .8), String(o.price))); e.type = 'button'; if (isNew(o, '', from) || lit.includes(o.k)) e.append(dotMark()); g.append(e);
      e.onclick = () => {
        g.querySelectorAll('.sel').forEach(q => q.classList.remove('sel')); e.classList.add('sel'); Sfx.wear(); view = { ...save.room, [at]: o.k }; love = 0; pick = at; draw(); fold();
        if (shine) foot(`${o.name}\n${starFrom(o)} 별 ${starNeed(o)}개 선물`, starBar(o));
        else if (wait) foot(`${o.name}\n${o.need}판까지 닦으면 열려요`, waitTo(o)[1]);
        else if (on) ROOM0[at] ? foot(`${o.name}\n지금 쓰는 중`) : foot(o.name, btn('치우기', () => put(o, '', false), '', 'close'));
        else own ? foot(o.name, btn('놓기', () => put(o, o.k), 'green', 'ok')) : foot(o.name, pay(o.price, () => { save.own.push(o.k); put(o, o.k); }));
        e.scrollIntoView({ block: 'nearest' });
      };
    });
  });
  // 방은 목록 밖에 고정해 두고, 목록을 내린 만큼 높이만 줄인다(천장과 앞바닥을 가린다. 러그를 고를 때는 천장 쪽만). 맨 위로 올리면 다시 늘어난다
  const full = c.height, low = H > 350 ? 112 : 104; b.style.setProperty('--room', full); b.style.setProperty('--low', low);
  const fold = () => { const up = pick === 'rug' ? full - low - 2 : H > 350 ? 8 : 10, n = Math.max(0, Math.min(full - low, Math.floor(b.scrollTop * W / b.clientWidth))); box.style.height = `calc(${full - n} * var(--px))`; c.style.marginTop = `calc(${-Math.round(n * up / (full - low))} * var(--px))`; };
  b.onscroll = fold; b.scrollTop = keep; fold();
}
/** 고정된 미리보기나 아래 고양이를 잡고 끌어도 목록이 따라 움직인다. 손을 떼면 살짝 미끄러진다 */
function dragList() {
  const b = $('pBody'), pin = (e) => e.target.closest?.('.stay, .hold, #pFoot'); let y = null, v = 0, t = 0;
  $('page').addEventListener('touchstart', (e) => { v = 0; y = e.touches.length === 1 && pin(e) ? e.touches[0].clientY : null; t = e.timeStamp; }, { passive: true });
  $('page').addEventListener('touchmove', (e) => { if (y === null) return; const n = e.touches[0].clientY, d = y - n; b.scrollTop += d; v = v * .5 + d / Math.max(8, e.timeStamp - t) * 8; y = n; t = e.timeStamp; }, { passive: true });
  $('page').addEventListener('touchend', (e) => { if (y === null) return; y = null; if (e.timeStamp - t > 80) v = 0; const go = () => { if (Math.abs(v) < .5) return; b.scrollTop += v; v *= .94; requestAnimationFrame(go); }; go(); }, { passive: true });
  $('page').addEventListener('wheel', (e) => { if (pin(e)) b.scrollTop += e.deltaY; }, { passive: true });
}
let mirrorCat = () => {}, proud = false;                                  // 방금 갈아입었으면 거울 앞에서 뿌듯해한다
/** 잠긴 물건을 눌렀을 때: 여는 방법과 지금 얼마나 왔는지 */
const waitTo = (o) => { const n = o.need, bar = el('span', 'bar', el('u'), el('b', '', `${save.cleared}/${n}`)); bar.firstChild.style.width = `calc(${save.cleared / n} * (100% - 2 * var(--px)))`; return [`${o.name}\n${n}판까지 닦으면 들어온다냥!`, bar]; };
const waitTag = (o) => el('span', 'pr', pic('lock', 10, 10), `${o.need}판`), starTag = (o) => el('span', 'pr star', pic('star_m', 9, 7), starFrom(o));
const starBar = (o) => { const n = starNeed(o), k = Math.min(n, starsIn(o.star)), bar = el('span', 'bar', el('u'), el('b', '', `${k}/${n}`)); bar.firstChild.style.width = `calc(${k / n} * (100% - 2 * var(--px)))`; return bar; };
function keyTo(o, n) {
  if (o.star >= 0) return [`${o.name}\n${starFrom(o)} 별 ${starNeed(o)}개 선물이다냥!`, starBar(o)];
  const k = Math.max(0, Math.min(20, save.cleared - n * 20)), bar = el('span', 'bar', el('u'), el('b', '', `${k}/20`)); bar.firstChild.style.width = `calc(${k / 20} * (100% - 2 * var(--px)))`;
  return [`${o.name}\n${josa(PLACE[n].name, '을', '를')} 다 닦으면 ${o.gift >= 0 ? '선물이다냥!' : '판다냥!'}`, bar];
}
const pay = (p, fn) => btn(save.coins >= p ? `${p}코인에 사기` : `코인이 ${p - save.coins} 모자라요`, () => { if (save.coins < p) return Sfx.nope(); save.coins -= p; fn(); newTrophies(); store(); coins(); later(Sfx.buy, 60); }, save.coins >= p ? 'gold' : 'gray', 'coin');
function shop(tab, keep = 0) {
  const from = sawTab(tab);
  const slot = tab, b = page('고양이 상점'); Sfx.music('shop'); look = { hair: save.hair, wear: tab === 'hair' && suit(save.wear) ? save.plain : save.wear, acc: { ...save.acc } }; tabs(TABS, tab, (k) => shop(k));
  const say = el('div', 'cell say'), foot = (txt, ...x) => { say.replaceChildren(txt, ...x); }; $('pFoot').append(pic('wizard', 34, 28, 1.6), say);
  const mirror = el('div', 'fit stay'), g = el('div', tab === 'tool' ? 'g1' : 'g3'); if (tab !== 'tool') $('page').insertBefore(mirror, b); b.append(g);   // 미리보기는 목록 밖에 두어 늘 제자리
  const fine = proud; proud = false;
  const show = (r0 = 0) => mirror.replaceChildren(...[r0, 2, 1].map(r => girlPic(look.hair, look.wear, r, H > 350 ? 1.15 : 1, [6, 0, 46, 47], true, look.acc)));
  const showCat = () => { mirror.style.minHeight = `${mirror.offsetHeight}px`; mirror.replaceChildren(...['basic', 'happy', 'love'].map(m => catPic(H > 350 ? 1.6 : 1.4, m, look.acc))); };
  foot(tab === 'tool' ? '막힐 때 쓰면 좋다냥.\n코인은 판을 깨면 모인다냥!' : (tab === 'hair' && suit(save.wear) ? '헤어를 바꾸면\n잠옷으로 갈아입는다냥.' : tab === 'cat' ? '누구랑 청소할 거냥?\n모자랑 안경도 골라 달라냥!' : tab === 'acc' ? '빗자루도 안경도 있다냥.\n자리마다 하나씩 쓴다냥!' : '눌러서 입어보라냥.\n마음에 들면 데려가라냥!')); show(fine ? POSE.proud / 3 : 0); if (tab === 'cat') showCat();
  const list = { hair: HAIR, wear: WEAR, acc: ACC.filter(a => !isCat(a.at)), cat: ACC.filter(a => isCat(a.at)).sort((a, b) => CATAT.indexOf(a.at) - CATAT.indexOf(b.at)), tool: TOOL }[tab]; let set = null;
  const price = (n) => el('span', 'pr', pic('coin', 12, 11, .8), String(n));
  list.forEach((o) => {
    if (tab === 'wear' && set !== (set = o.set || '')) g.append(el('h3', '', { '': '편한 옷', doll: '인형옷', job: '직업옷', star: '별 선물 옷' }[set]));
    if (tab === 'acc' && set !== (set = o.at === 'mop')) g.append(el('h3', '', set ? '청소 도구' : '꾸미기'));
    if (tab === 'cat' && set !== (set = o.at)) g.append(el('h3', '', { catfur: '털색', cathat: '머리', catface: '얼굴', cat: '목' }[set]));   // 종류는 작은 제목으로만
    const first = o.price === 0 && !!o.at, own = first || save.own.includes(o.k), shut = tab === 'tool' ? -1 : lockOf(o), wait = waitOf(o), on = first ? !save.acc[o.at] : o.at ? save.acc[o.at] === o.k : save[slot] === o.k && !(tab === 'hair' && suit(save.wear));
    const art = tab === 'tool' ? cut('tools', TOOL.indexOf(o), 14, 14, 3, 1.8) : tab === 'cat' ? catPic(1.4, 'basic', first ? {} : { catfur: save.acc.catfur, [o.at]: o.k }) : o.at === 'mop' ? girlPic(save.hair, save.plain, 0, .95, [12, 5, 40, 41], true, first ? {} : { mop: o.k }) : o.at ? girlPic(save.hair === 'cap' && o.at === 'head' ? 'bun' : save.hair, save.plain, 0, .95, [6, 5, 40, 41], false, { [o.at]: o.k }) : tab === 'hair' ? girlPic(o.k, look.wear, 0, 1.15, [9, 9, 34, 30], false) : level(girlPic(save.hair, o.k, 0, .95, o.set ? [10, 0, 32, 46] : [10, 7, 32, 39], false), .95);
    const c = tab === 'tool' ? el('button', 'cell row', art, el('span', 'what', el('b', '', `${o.name}  ×${save.bag[o.k]}`), o.desc), price(o.price)) : el('button', `cell ${on ? 'green' : own ? '' : shut >= 0 || wait ? 'gray locked' : 'slot'}`, art, el('span', '', o.name), on ? el('span', 'pr', o.at === 'catfur' ? '함께 있음' : o.at === 'mop' ? '쓰는 중' : o.at ? '하는 중' : '입는 중') : own ? el('span', 'pr', '있음') : wait ? waitTag(o) : o.star >= 0 ? starTag(o) : shut >= 0 ? el('span', 'pr', pic('lock', 10, 10), PLACE[shut].name) : price(o.price)); c.type = 'button'; if (tab !== 'tool' && (isNew(o, tab, from) || lit.includes(o.k))) c.append(dotMark());
    c.onclick = () => {
      g.querySelectorAll('.sel').forEach(e => e.classList.remove('sel')); c.classList.add('sel'); Sfx.wear();
      if (tab === 'tool') return foot(`${o.name}\n${o.desc}`, pay(o.price, () => { save.bag[o.k]++; shop(tab); $('pFoot').lastElementChild.replaceChildren('고맙다냥! 잘 쓰라냥.'); }));
      if (o.at) {                                                    // 악세서리: 자리마다 하나. 쓰고 있는 것을 누르면 벗을 수 있다
        const hid = !seen(o.at, save.wear); look.acc = { ...save.acc, [o.at]: first ? '' : o.k }; look.wear = hid ? save.plain : save.wear; tab === 'cat' ? showCat() : show();
        if (wait) return foot(...waitTo(o)); if (shut >= 0) return foot(...keyTo(o, shut));
        const put = (k, txt) => { lit = lit.filter(q => q !== o.k); if (k) save.acc[o.at] = k; else delete save.acc[o.at]; store(); proud = !!k && tab !== 'cat' && !hid; shop(tab, b.scrollTop); if (tab === 'cat') { look.acc = { ...save.acc }; mirrorCat(); } $('pFoot').lastElementChild.replaceChildren(txt); };
        const nice = o.at === 'mop' ? '이걸로 닦으면\n더 반짝반짝하겠다냥!' : o.at === 'catfur' ? '잘 부탁한다냥!\n오늘부터 내가 따라다닌다냥.' : tab === 'cat' ? '나한테 딱이다냥! 고맙다냥.' : hid ? '지금 옷에는 안 보인다냥.\n다른 옷을 입으면 보인다냥!' : '잘 어울린다냥!';
        if (o.at === 'catfur' && own) return on ? foot(`${o.name}\n지금 함께 있다냥.`) : foot(`${o.name}, 불렀냥?`, btn('함께하기', () => put(first ? '' : o.k, nice), 'green', 'ok'));
        if (o.at === 'mop' && own) return on ? foot(`${o.name}\n지금 쓰고 있다냥.`) : foot(`${o.name}, 이미 있다냥.`, btn('이걸로 청소하기', () => put(first ? '' : o.k, nice), 'green', 'ok'));
        return on ? foot(`${o.name}\n지금 하고 있다냥.`, btn('벗기', () => put('', '벗었다냥. 또 쓰라냥!'), '', 'close')) : own ? foot(`${o.name}, 이미 있다냥.`, btn('이걸로 하기', () => put(o.k, nice), 'green', 'ok')) : foot(`${o.name}, 어떠냥?`, pay(o.price, () => { save.own.push(o.k); put(o.k, nice); }));
      }
      look[slot] = o.k; show(); const wear = () => { lit = lit.filter(q => q !== o.k); save[slot] = o.k; if (slot === 'wear' && !o.set) save.plain = o.k; if (tab === 'hair') save.wear = look.wear; store(); proud = true; shop(tab, b.scrollTop); $('pFoot').lastElementChild.replaceChildren('잘 어울린다냥!'); };
      if (on) foot(`${o.name}\n지금 하고 있다냥.`); else if (own) foot(`${o.name}, 이미 있다냥.`, btn('이걸로 바꾸기', wear, 'green', 'ok')); else if (shut >= 0) foot(...keyTo(o, shut)); else foot(`${o.name}, 어떠냥?`, pay(o.price, () => { save.own.push(o.k); wear(); }));
    };
    g.append(c);
  });
  b.scrollTop = keep; mirrorCat = showCat;
}
const hotBag = (i) => ITEMS.some(it => it.area === i && save.news.includes(it.name));
function bagPage(area = Math.max(-1, ...PLACE.map((_, i) => hotBag(i) ? i : -1))) {
  if (area < 0) area = areaOf(Math.min(stages.length, save.cleared + 1));      // 새로 모은 물건이 있는 장소부터 편다
  const news = save.news; save.news = news.filter(k => ITEMS.find(it => it.name === k).area !== area);
  const all = ITEMS.filter(it => it.area === area), b = page('수집함'), g = el('div', 'g3'), say = el('div', 'cell say', `지금까지 모두 ${doneItems()}/${ITEMS.length}개 모았다냥.\n완성하면 선물도 준다냥!`); save.seen = doneItems(); store();
  placeRow(area, `물건 ${all.filter(full).length}/${all.length}`, (i) => ITEMS.filter(it => it.area === i).every(full), bagPage, hotBag);
  all.forEach(it => {
    const ok = full(it), bar = el('span', 'bar', el('u'), el('b', '', `${have(it)}/${it.need}`)); bar.firstChild.style.width = `calc(${have(it) / it.need} * (100% - 2 * var(--px)))`;
    const c = el('button', `cell ${ok ? '' : 'gray'}`, thing(it, 1.9), el('span', '', ok ? it.name : '???'), ...(ok ? [] : [bar]), ...(news.includes(it.name) ? [dotMark()] : [])); c.type = 'button';
    c.onclick = () => { Sfx.tap(); g.querySelectorAll('.sel').forEach(e => e.classList.remove('sel')); c.classList.add('sel'); const at = ok ? [] : hidden(it); say.replaceChildren(ok ? it.desc : at.length ? `조각 하나를 ${placeOf(at[0])}에\n숨겨 뒀다냥. 찾아보라냥!` : `뭘까냥? 조각을 ${it.need - have(it)}개\n더 찾으면 알 수 있다냥.`, ...(at.length ? [btn('찾으러 가기', () => play(at[0] - 1), 'gold', 'play')] : [])); }; if (!ok && hidden(it).length) c.append(el('i', 'hid', pic('catch', 11, 9))); g.append(c);
  });
  const w = WEAR.find(o => o.gift === area), mine = save.own.includes(w.k), c = el('button', `cell prize ${mine ? '' : 'gray locked'}`, level(girlPic(save.hair, w.k, 0, 1, [10, 0, 32, 46], false), 1, true), el('span', '', '완주 선물')); c.type = 'button';   // 마지막 칸은 이 장소의 선물 옷
  c.onclick = () => { Sfx.tap(); g.querySelectorAll('.sel').forEach(e => e.classList.remove('sel')); c.classList.add('sel'); say.textContent = mine ? `${w.name}\n${josa(PLACE[area].name, '을', '를')} 다 닦고 받았다냥!` : `${w.name}\n${josa(PLACE[area].name, '을', '를')} 다 닦으면 준다냥!`; }; g.append(c);
  b.append(g); $('pFoot').append(catPic(), say);
}
function cupPage() {
  const b = page('도전과제'), news = save.trophies.slice(save.saw.cup ?? 0); save.saw.cup = save.trophies.length; store();
  GOAL.forEach(o => { const n = progress(o), ok = n >= o.goal, bar = el('span', 'bar', el('u'), el('b', '', `${n}/${o.goal}`)); bar.style.display = 'block'; bar.firstChild.style.width = `calc(${n / o.goal} * (100% - 2 * var(--px)))`;
    const cup = pic('ic_cup', 16, 14, 1.4); if (!ok) cup.style.filter = 'grayscale(1) opacity(.5)'; b.append(el('div', `cell goal ${ok ? 'gold' : ''}`, cup, el('div', '', el('b', '', o.name), el('br'), el('small', '', o.how), bar), el('span', 'pr', pic('coin', 12, 11, .8), ok ? '받음' : `${o.prize}`), ...(news.includes(o.i) ? [dotMark()] : []))); });
  document.querySelectorAll('.goal').forEach(e => { e.style.flexDirection = 'row'; });
}

// ═════════════════════════════ 그리기 ═════════════════════════════
const BTN = [{ k: 'in_hint', t: '힌트', x: 9, w: 34, f: useHint, n: () => save.bag.hint }, { k: 'btn_undo', t: '한 칸 뒤로', x: 48, w: 46, f: back }, { k: 'btn_redo', t: '처음부터', x: 99, w: 28, f: () => { Sfx.tap(); load(cur); } }, { k: 'in_time', t: '시간', x: 132, w: 34, f: useTime, n: () => save.bag.time }];
const btnY = () => H - 42 - lift;
/** 아래 단추의 이름표 */
function labels() { $('labels').replaceChildren(...BTN.map(b => { const e = el('span', '', b.t); e.style.left = `calc(${b.x + b.w / 2} * var(--px))`; return e; })); $('labels').style.top = `calc(${btnY() + 27} * var(--px))`; }
function num(s, cx, y) { let x = Math.round(cx - (s.length * 7 - 1) / 2); for (const c of s) { ctx.drawImage(IMG.digits, '0123456789:'.indexOf(c) * 6, 0, 6, 10, x, y, 6, 10); x += 7; } }
const tile = (lv, x, y) => st.mode ? lv === 6 ? ctx.drawImage(IMG['tiles' + P.x], 6 * T, 0, T, T, BX + x * T, BY + y * T, T, T) : floorNew(ctx, st.mode, x, y, lv < 6 ? lv : 0, BX + x * T, BY + y * T, paw[at(x, y)]) : ctx.drawImage(IMG['tiles' + P.x], lv * T, 0, T, T, BX + x * T, BY + y * T, T, T);
/** 닦이는 순간 — 이전 얼룩이 점묘(디더) 무늬로 흩어지며 사라진다 */
let layer = null; function wipe(w) {
  if (st.mode) { layer ||= Object.assign(document.createElement('canvas'), { width: T, height: T }); const g = layer.getContext('2d'); floorNew(g, st.mode, w.x, w.y, w.from, 0, 0, w.paw); for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) if (BAYER[(j % 4) * 4 + i % 4] >= w.t * 16) ctx.drawImage(layer, i, j, 1, 1, BX + w.x * T + i, BY + w.y * T + j, 1, 1); return; }
  for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) if (BAYER[(j % 4) * 4 + i % 4] >= w.t * 16) ctx.drawImage(IMG['tiles' + P.x], Math.min(5, w.from) * T + i, j, 1, 1, BX + w.x * T + i, BY + w.y * T + j, 1, 1); }
function shadow(cx, y, w, a = .28) { ctx.fillStyle = `rgba(58,38,50,${a})`; ctx.fillRect(cx - w / 2 + 2, y, w - 4, 1); ctx.fillRect(cx - w / 2, y + 1, w, 2); ctx.fillRect(cx - w / 2 + 2, y + 3, w - 4, 1); }
function person(cx, cy, dir, f, hop = 0, pose = null) {
  shadow(cx, cy - 1, 18); if (pose !== null) return girlDraw(ctx, pose, cx - AX, cy - AY - hop);
  ctx.save(); if (dir === 'left') { ctx.translate(cx * 2 + 1, 0); ctx.scale(-1, 1); }
  girlDraw(ctx, { down: 0, up: 3, left: 6, right: 6 }[dir] + f, cx - AX, cy - AY - hop, save.hair, save.wear, scene === 'play' && st.mode === 'rub' ? { ...save.acc, mop: 'eraser' } : save.acc); ctx.restore();
}
const cat = (x, y, hop = 0, mood = 'basic') => catDraw(ctx, mood === 'basic' && clock % 3.4 < .16 ? 'blink' : mood, Math.floor(clock * 1.6) % 2, x, y - hop);
const spark = (x, y, r) => { ctx.fillStyle = '#fffdf0'; ctx.fillRect(x - r, y, r * 2 + 1, 1); ctx.fillRect(x, y - r, 1, r * 2 + 1); };

function drawTitle() {
  // 양탄자는 가구 아래와 단추 사이. 짧은 화면에서는 단추에 조금 가려도 발은 가리지 않는다
  const dy = OY + 44, menu = Math.round($('tStart').offsetTop * W / cv.clientWidth + $('tStart').parentNode.offsetTop * W / cv.clientWidth), ry = Math.min(181 + dy, menu - 60); ctx.drawImage(IMG['bg_title' + P.x], 0, dy - TOP); melt(ctx, P, 'bg_title' + P.x, dy - TOP); ctx.drawImage(IMG['rug' + P.x], 26, ry); const y = ry + 46, sweep = Math.floor(clock * 2.2) % 4;
  person(78, y, 'down', [0, 1, 0, 2][sweep]); cat(101, y - 25, 0, save.music && clock % 9 > 5 ? 'sing' : 'basic');
  if (sweep % 2) spark(sweep === 1 ? 104 : 66, y - 6, 1);
  const h = new Date().getHours();
  if (h >= 19 || h < 6) {                              // 밤에 켜면 밤 — 방은 스탠드만, 가게는 천장 불만 켜져 있다
    ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#8f8fc4'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'lighter';
    if (P === PLACE[0]) for (const [r, a] of [[34, .07], [23, .08], [12, .12]]) { ctx.fillStyle = `rgba(255,196,96,${a})`; ctx.beginPath(); ctx.arc(68, 106 + dy, r, 0, 7); ctx.fill(); }
    else for (const x of [32, 92, 152]) for (const [w, a] of [[46, .05], [30, .06], [14, .08]]) { ctx.fillStyle = `rgba(255,206,120,${a})`; ctx.fillRect(x - w / 2, 48, w, 120 + dy); for (let j = 1; j < 9; j++) { ctx.fillStyle = `rgba(255,206,120,${a * j / 9})`; ctx.fillRect(x - w / 2, 12 + j * 4, w, 4); } }
    ctx.globalCompositeOperation = 'source-over';
  }
}
/** 지금 상황에 맞는 동작. 걷는 중이면 null */
function mood(won) {
  if (won) return POSE.joy + (Math.floor(clock * 3) % 2);
  if (state === 'end') return hero.sad ?? null;
  if (hero.t < 1 || hero.bump > 0) return null;
  if (guide && hero.idle < 6) return POSE.think;
  return hero.idle > 14 ? POSE.doze : hero.idle > 11 ? POSE.yawn : null;
}
const PLUS = '02720', TINY = ['75557', '26227', '71747', '71717', '55711', '74717', '74757', '71122', '75757', '75717'];
/** 물건 위의 작은 이름표: 남은 걸음. 세 걸음부터 빨갛게 깜빡인다 */
function steps(n, cx, y) {
  const hot = n <= 3; label(String(n), cx, hot && clock % .5 < .28 ? y - 1 : y, hot ? '#e0565e' : '#fff6e0', hot ? '#fffaf0' : '#5a3426');
}
function label(s, cx, y, bg, ink) {
  const w = s.length * 4 + 3, x = cx - (w >> 1);
  ctx.fillStyle = '#3b2430'; ctx.fillRect(x, y - 1, w, 11); ctx.fillRect(x - 1, y, w + 2, 9); ctx.fillRect(cx - 1, y + 10, 3, 1); ctx.fillStyle = bg; ctx.fillRect(x, y, w, 9); ctx.fillStyle = ink;
  [...s].forEach((c, k) => [...(c === '+' ? PLUS : TINY[c])].forEach((r, j) => { for (let i = 0; i < 3; i++) if (r >> (2 - i) & 1) ctx.fillRect(x + 2 + k * 4 + i, y + 2 + j, 1, 1); }));
}
function drawPlay() {
  ctx.drawImage(IMG['bg' + P.x], 0, OY - TOP); melt(ctx, P, 'bg' + P.x, OY - TOP); const won = state === 'end' && !left;
  // 닦을수록 밝아진다: 남은 칸만큼 어둑하고, 다 닦으면 잠깐 환해진다
  if (gloom <= .05) dim(0);
  if (gloom > .05) { ctx.globalCompositeOperation = 'multiply'; const k = gloom / dusk * (P === PLACE[0] ? .42 : .30); dim(Math.round(k * 40) / 40); ctx.fillStyle = `rgb(${[92, 88, 128].map(v => Math.round(255 - (255 - v) * k)).join()})`; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; }
  else if (won) { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(70,52,20,.5)'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; } if (!kit && !heist.some(h => h.t < 1)) cat(146, 142 + OY, won ? Math.round(Math.abs(Math.sin(clock * 8 + 1)) * 6) : items.some(i => !i.got && !i.gone && i.n && i.n - undo.length <= 3) ? Math.round(Math.abs(Math.sin(clock * 9)) * 2) : 0, won ? 'happy' : state === 'end' ? 'cry' : st.time && timeLeft < 10 || clock < ouch ? 'shock' : 'basic');
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) tile(wall[at(x, y)] ? 6 : Math.min(5, dur[y][x]), x, y);
  if (st.mode === 'foam') lather(); else wipes.forEach(wipe);
  if (guide) guide.forEach(([x, y], i) => { if ((clock * 5 | 0) % (guide.length + 1) < i) return; const cx = BX + x * T + 14, cy = BY + y * T + 14; ctx.fillStyle = '#3b2430'; ctx.fillRect(cx - 4, cy - 4, 9, 9); ctx.fillStyle = '#ffd866'; ctx.fillRect(cx - 3, cy - 3, 7, 7); ctx.fillStyle = '#fff6cc'; ctx.fillRect(cx - 3, cy - 3, 7, 1); });
  if (wrong) { const cx = BX + wrong[0] * T + 14, cy = BY + wrong[1] * T + 14, o = clock % .8 < .55 ? 0 : 1; for (const [c, w] of [['#fff6e0', 5], ['#d9463c', 3]]) { ctx.fillStyle = c; for (let i = -6 + o; i <= 6 - o; i++) for (const q of [i, -i]) ctx.fillRect(cx + i - (w >> 1), cy + q - (w >> 1), w, w); } }
  const list = st.obstacles.map(o => [o.y, () => { const cx = BX + o.x * T + 14, by = BY + o.y * T + 27; shadow(cx, by - 2, 29, .4); ctx.drawImage(IMG['obs' + P.x], (OBS[o.type] ?? o.type) * 29, 0, 29, 38, cx - 14, by - 38, 29, 38); }]);
  if (kit) list.push([kit.py, () => { const x = Math.round(BX + kit.px * T - 1), y = Math.round(BY + kit.py * T - 3), hop = kit.t < 1 ? Math.round(Math.sin(kit.t * Math.PI) * 6) : won ? Math.round(Math.abs(Math.sin(clock * 6)) * 3) : 0; shadow(x + 14, y + 25, 20, .24); cat(x + (kit.no > .4 ? Math.round(Math.sin(kit.no * 50)) : 0), y, hop, won ? 'love' : kit.nap < 0 && kit.no <= 0 ? 'blink' : kit.no > 0 ? 'shock' : 'basic'); if (kit.nap < 0 && !won) for (let i = 0; i < 2; i++) { const q = (clock * .6 + i * .5) % 1, zx = x + 23 + Math.round(q * 7), zy = y + 4 - Math.round(q * 14), z = i ? 3 : 4; ctx.fillStyle = '#3b2430'; ctx.fillRect(zx - 1, zy - 1, z + 2, z + 2); ctx.fillStyle = '#fff6e0'; ctx.fillRect(zx, zy, z, 1); ctx.fillRect(zx, zy + z - 1, z, 1); for (let j = 1; j < z - 1; j++) ctx.fillRect(zx + z - 1 - j, zy + j, 1, 1); } }]);
  heist.forEach((h, k) => { if (h.t >= 1) ctx.drawImage(IMG.items, h.i.i * 16, 0, 16, 16, 131 - k * 14, 156 + OY, 16, 16); });   // 물어간 것은 고양이 옆에
  for (const i of items) if (!i.gone && (!i.got || i.pop > 0) || i.gone && !heist.some(h => h.i === i && h.t >= .5)) list.push([i.y - .01, () => {
    const cx = BX + i.x * T + 14, by = BY + i.y * T + 24, up = i.got ? Math.round((1 - i.pop) * 22) : Math.round(Math.sin(clock * 4 + i.x) * 1.4 + 2); if (!i.got) shadow(cx, by - 1, 10, .22);
    ctx.globalAlpha = i.got ? Math.min(1, i.pop * 2) : 1; ctx.drawImage(IMG.items, i.i * 16, 0, 16, 16, cx - 8, by - 16 - up, 16, 16); ctx.globalAlpha = 1;
    if (!i.got) { const q = Math.floor(clock * 2.5) % 3; if (q < 2) spark(cx + [-10, 9][q], by - [15, 6][q], 1); }
  }]);
  list.push([hero.py + .01, () => {
    const f = hero.t < .8 ? 1 + hero.step : 0, b = hero.bump > 0 ? Math.round(Math.sin(hero.bump * Math.PI) * 3) : 0;
    person(Math.round(BX + hero.px * T + 14) + (hero.bdir?.x || 0) * b, Math.round(BY + hero.py * T + 23) + (hero.bdir?.y || 0) * b, hero.dir, f, won ? Math.round(Math.abs(Math.sin(clock * 9)) * 3) : 0, mood(won));
  }]);
  list.sort((a, b) => a[0] - b[0]).forEach(e => e[1]());
  if (kit && kit.t >= 1 && state !== 'end') label(String(Math.abs(kit.nap)), Math.round(BX + kit.px * T + 14), Math.round(BY + kit.py * T - 12), ...(kit.nap > 0 ? ['#dfe6fb', '#4a4a86'] : ['#54549a', '#fff6e0']));   // 몇 번 더 막히면 잠드나(밝은 표), 몇 걸음 뒤 깨나(어두운 표)
  if (state !== 'end') items.forEach(i => { if (!i.got && !i.gone && i.n) steps(i.n - undo.length, BX + i.x * T + 14, BY + i.y * T - 4); });
  const h = heist.find(h => h.t < 1); if (h) {              // 폴짝 뛰어가서, 물고, 폴짝 돌아온다
    const go = h.t < .42 ? h.t / .42 : h.t < .58 ? 1 : (1 - h.t) / .42, x = Math.round(146 + (BX + h.i.x * T - 1 - 146) * go), y = Math.round(142 + OY + (BY + h.i.y * T - 2 - 142 - OY) * go), hop = Math.round(Math.sin(go * Math.PI) * 26);
    shadow(x + 12, y + 26, 18, .22); cat(x, y, hop, h.t < .5 ? 'basic' : 'happy'); if (h.t >= .5) ctx.drawImage(IMG.items, h.i.i * 16, 0, 16, 16, x + 4, y - hop + 15, 16, 16);
  }
  for (const p of fx) { const x = Math.round(p.x), y = Math.round(p.y); if (p.tag || p.wait > 0) continue; if (p.bub) { const r = p.bub + 1; for (let b = -r; b <= r; b++) { const n = Math.floor(Math.sqrt(r * r + r * .6 - b * b)), m = Math.abs(b) === r ? -1 : Math.floor(Math.sqrt(Math.max(0, (r - 1) ** 2 + (r - 1) * .6 - b * b))); ctx.fillStyle = '#74b4de'; ctx.fillRect(x - n, y + b, n * 2 + 1, 1); if (m >= 0) { ctx.fillStyle = '#f0f9fe'; ctx.fillRect(x - m, y + b, m * 2 + 1, 1); } } ctx.fillStyle = '#fff'; ctx.fillRect(x - (r >> 1), y - (r >> 1), 1, 1); continue; } if (p.star) ctx.drawImage(IMG.star_m, x, y); else if (p.txt) { num('30', x, y); } else if (p.c) { ctx.fillStyle = p.c; ctx.fillRect(x, y, 2, 2); } else spark(x, y, p.t > .25 ? 2 : 1); }
  const hy = 8; ctx.drawImage(IMG.hud_time, 2, hy); ctx.drawImage(IMG.hud_tiles, 115, hy); ctx.drawImage(IMG.btn_pause, 159, hy); num(String(left), 142, hy + 4);
  ctx.fillStyle = '#3b2430'; ctx.fillRect(11, hy + 19, 37, 11); ctx.fillStyle = '#fff2d6'; ctx.fillRect(12, hy + 19, 35, 10); for (let i = 0; i < 3; i++) ctx.drawImage(IMG[i < shown ? 'star_m' : 'star_m_off'], 14 + i * 11, hy + 21, 9, 7);   // 지금 깨면 받을 별
  items.forEach((i, n) => { const x = Math.round(86 + (n - (items.length - 1) / 2) * 18 - 9); ctx.drawImage(IMG.slot, x, hy); ctx.drawImage(i.got ? IMG.items : IMG.items_off, i.i * 16, 0, 16, 16, x + 1, hy + 1, 16, 16); if (i.gone) ctx.drawImage(IMG.catch, x + 7, hy + 9); });
  if (!st.time || timeLeft > 15 || clock % .6 < .4) num(clockText(st.time ? Math.ceil(timeLeft) : elapsed), 35, hy + 4);
  fx.forEach(p => p.tag && label(p.tag, Math.round(p.x), Math.round(p.y), '#7cb85c', '#fffaf0'));   // 주운 자리와 시계 위에 +5
  for (const b of BTN) { ctx.globalAlpha = b.k === 'btn_undo' && !undo.length || b.n && !b.n() ? .6 : 1; ctx.drawImage(IMG[b.n ? 'btn_item' : b.k], b.x, btnY()); if (b.n) { const i = IMG[b.k], s = String(Math.min(99, b.n())), w = s.length * 7 - 1, x = b.x + Math.round((b.w - i.width - 3 - w) / 2); ctx.drawImage(i, x, btnY() + 12 - (i.height >> 1)); num(s, x + i.width + 3 + w / 2, btnY() + 7); } } ctx.globalAlpha = 1;
}
function loop(now) {
  const raw = Math.min(.5, (now - last) / 1000 || 0), dt = Math.min(.05, raw); last = now; clock += dt; ctx.imageSmoothingEnabled = false;
  if (town) drawTown(); else if (scene === 'title') drawTitle();
  else {
    if (state === 'play') hero.idle += dt; if (hero.t < 1) { hero.t = Math.min(1, hero.t + dt * 1000 / (hero.ms || MOVE_MS)); const e = 1 - (1 - hero.t) ** 2; hero.px = hero.fx + (hero.x - hero.fx) * e; hero.py = hero.fy + (hero.y - hero.fy) * e; } else { hero.px = hero.x; hero.py = hero.y; if (want && state === 'play') move(want); }
    if (kit) { if (kit.t < 1) { kit.t = Math.min(1, kit.t + dt * 1000 / 190); kit.px = kit.fx + (kit.x - kit.fx) * kit.t; kit.py = kit.fy + (kit.y - kit.fy) * kit.t; } else { kit.px = kit.x; kit.py = kit.y; } kit.no = Math.max(0, kit.no - dt); }
    if (hero.bump > 0) hero.bump = Math.max(0, hero.bump - dt * 6);
    items.forEach(i => { if (i.pop > 0) i.pop = Math.max(0, i.pop - dt * 1.8); }); const run = heist.find(h => h.t < 1); if (run) run.t = Math.min(1, run.t + dt / .95); wipes = wipes.filter(w => (w.t += dt * 1000 / WIPE_MS) < 1);
    fx = fx.filter(p => { if (p.wait > 0) { p.wait -= dt; return true; } p.x += p.vx * dt; p.y += p.vy * dt; if (p.c || p.star) p.vy += 160 * dt; return (p.t -= dt) > 0; });
    if (state === 'play') {
      if (going) elapsed += raw; if (going && st.time) { const b = Math.ceil(timeLeft); timeLeft -= raw; if (timeLeft <= 10 && Math.ceil(timeLeft) < b && timeLeft > 0) Sfx.tick(); if (timeLeft <= 0) { timeLeft = 0; lose(false); } }
    }
    if (left) dropStar(); gloom += (left - gloom) * Math.min(1, dt * 5); drawPlay();
  }
  requestAnimationFrame(loop);
}
function tap(x, y) {
  Sfx.unlock(); if (scene !== 'play' || state !== 'play') return;
  if (x >= 156 && y <= 32) { Sfx.tap(); pause(); return; }
  const b = BTN.find(b => x >= b.x - 2 && x <= b.x + b.w + 2 && y >= btnY() - 4 && y <= btnY() + 30); if (b) { b.f(); return; }
  const dx = Math.floor((x - BX) / T) - hero.x, dy = Math.floor((y - BY) / T) - hero.y;
  if (Math.abs(dx) + Math.abs(dy) === 1 || st.mode === 'foam' && !dx !== !dy && Math.max(Math.abs(dx), Math.abs(dy)) < N && y < BY + N * T && x > BX && x < BX + N * T) move(dx > 0 ? 'right' : dx < 0 ? 'left' : dy > 0 ? 'down' : 'up');
}

/** 그림 하나를 통째로 받아 둔다. 나중에 화면을 열 때는 인터넷을 쓰지 않는다. 실패하면 두 번 더 해본다 */
async function grab(k, n = 0) {
  try {
    const r = await fetch(`assets/${k}.png${V}`); if (!r.ok) throw new Error(k); const u = URL.createObjectURL(await r.blob()), i = new Image();
    await new Promise((ok, no) => { i.onload = ok; i.onerror = () => no(new Error(k)); i.src = u; }); IMG[k] = i; SRC[k] = u;
  } catch (e) { if (n > 1) throw e; await new Promise(ok => later(ok, 400)); return grab(k, n + 1); }
}
async function boot() {
  $('bar').classList.toggle('hidden', !APP); fit(); labels(); addEventListener('resize', () => { fit(); labels(); if (document.querySelector('.floor')) scenery(view); else if (!town && !$('page').classList.contains('hidden')) backdrop(PLACE[0]); }); document.addEventListener('visibilitychange', () => { Sfx.sleep(document.hidden); if (document.hidden) pause(); else { sync(); later(greet, 350); } }); addEventListener('storage', sync); addEventListener('pageshow', (e) => { if (e.persisted) sync(); });
  const names = ['town', 'town_lock', 'town_cloud', 'ic_back', 'star', 'star_off', 'star_s', 'star_s_off', 'star_m', 'star_m_off', 'lock', 'coin', 'ic_cup', 'ic_shop', 'ic_room', 'wizard', 'tools', ...PLACE.flatMap(p => ['bg', 'bg_title', 'rug', 'tiles', 'obs'].map(n => n + p.x)), 'items', 'items_off', 'room', 'modes', 'acc_eraser', 'cat', 'digits', 'catch', 'ui', 'slot', 'hud_time', 'hud_tiles', 'btn_pause', 'btn_item', ...BTN.map(b => b.k), ...HAIR.flatMap(h => [`hair_${h.k}`, `hairb_${h.k}`]), ...WEAR.map(w => `wear_${w.k}`), ...WEAR.filter(w => w.set).map(w => `suit_${w.k}`), ...ACC.filter(a => a.price !== 0).map(a => `acc_${a.k}`), 'accb_wings'];
  const json = (u) => fetch(u).then(r => r.json());
  const [, , s, q, n, more, goods] = await Promise.all([Promise.all(['12px Galmuri11', '700 10px Galmuri9H'].map(f => document.fonts?.load(f))), Promise.all([...new Set(names)].map(grab)), json('room/stages.json'), json('room/solutions.json'), json('room/items.json'), json(`stages.json${V}`), json(`goods.json${V}`)]);
  stages = [...s, ...more]; sols = q; stages.forEach(s => { const [spots, way] = goods[s.id]; let { x, y } = s.start; s.spots = spots; s.solution = [[x, y], ...[...way].map(c => [x += (c === 'R') - (c === 'L'), y += (c === 'D') - (c === 'U')])]; }); ITEMS.forEach(i => { i.need = n[i.name] || i.need; }); backup(); if (gifts().length + starGifts().length) store();
  hards = await json(`modes.json${V}`);
  dragList(); initInput(cv, { onMove: (d) => { Sfx.unlock(); if (scene === 'play') move(d); }, onTap: tap });
  const on = (id, fn) => { $(id).onclick = () => { Sfx.unlock(); Sfx.tap(); fn(); }; };
  on('tStart', () => (TEST ? tastePage() : save.cleared < stages.length ? play(save.cleared) : townPage())); $('tStages').prepend(mark('grid', .7)); on('tStages', () => townPage()); on('tShop', () => shop('hair')); on('tShop0', () => shop('hair')); on('tRoom', () => roomPage()); on('tBag', () => bagPage()); on('tCup', cupPage); on('tMute', settings); $('tPin').append(mark('pin')); $('tPin').classList.toggle('hidden', APP); on('tPin', () => pin()); $('tSave').append(mark('save')); on('tSave', () => saveBox()); addEventListener('appinstalled', () => { $('tPin').classList.add('hidden'); popup('추가했어요!', [catSay('이제 홈 화면에서\n바로 만나자냥!', 'love')], [btn('좋아요', () => {}, 'gold', 'ok')]); }); on('pBack', () => goBack()); let at0 = null; $('pBody').addEventListener('touchstart', (e) => { const t = e.touches[0]; at0 = e.touches.length === 1 ? [t.clientX, t.clientY] : null; }, { passive: true }); $('pBody').addEventListener('touchend', (e) => { const t = e.changedTouches[0], dx = at0 && t.clientX - at0[0]; if (at0 && slide && Math.abs(dx) > 44 && Math.abs(dx) > 2 * Math.abs(t.clientY - at0[1])) slide(dx < 0 ? 1 : -1); at0 = null; });
  sound(); goTitle(); const more2 = backPay(), owed = itemGifts(), thanks = () => { if (more2) popup('코인을 더 드려요!', [catSay('이제 코인을 두 배로 준다냥!\n전에 깬 판 몫도 받아라냥.', 'love'), el('div', 'line bonus', el('span', '', pic('coin', 12, 11), `+${more2}`))], [btn('고마워!', () => later(greet, 250), 'gold', 'ok')]); else later(greet, 250); }; store(); coins(); if (more2 && !owed) thanks(); if (owed) { store(); coins(); popup('선물이 밀렸어요!', [catSay('그동안 물건을 완성한\n선물이다냥!', 'love'), bonusLine(owed)], [btn('고마워!', () => later(thanks, 250), 'gold', 'ok')]); } requestAnimationFrame(loop); keepOnDevice(); if (!carried()) moved();
  window.__pixel = { layers: () => layers(save.hair, save.wear, save.acc), repack: () => unpack(pack()), mood: () => mood(state === 'end' && !left), idle: (t) => { hero.idle = t; }, move: (d) => { hero.t = 1; move(d); }, late: (n) => { elapsed = n; }, info: () => ({ state, left, miss, timeLeft, elapsed, limit: st?.time, stars: shown, offline, id: st?.id, got: items.map(i => i.got), gone: items.map(i => i.gone), items: items.map(i => [i.x, i.y, i.n]), save }), route: () => route(), back, load, fork, solve, kit: () => kit && [kit.x, kit.y, kit.nap], playHard, playTaste, demoWay: () => { const f = bits(); return st.mode === 'foam' ? foamWay(hero.x, hero.y, f, pile()) : st.mode === 'rub' ? rubWay(hero.x, hero.y, f, pile()) : catWay(free, hero.y * N + hero.x, kit.y * N + kit.x, f, kit.nap, kit.full); }, trail: () => ({ undo, trail, wrong, dur, hero: [hero.x, hero.y] }), path: () => st.solution || sols[st.id], pack, stages };   // 자동 시험용
}
boot().catch(e => { console.error(e); popup('불러오지 못했어요', [], [btn('새로고침', () => location.reload(), 'gold')]); });

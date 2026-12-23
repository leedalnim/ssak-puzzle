// 도트 자취방 — 가로 180px 저해상도 캔버스에 그리고 CSS(pixelated)로 키운다.
// 그림은 tools/gen_pixel.py 가 만든다. 규칙은 본편과 같다(칸마다 정해진 횟수만큼 밟기).
import { initInput, DIRS } from '../js/input.js';
import * as Audio from '../js/audio.js';

const W = 180, T = 29, N = 5, BX = 17, TOP = 60;   // BX·BY 는 배경의 나무 테두리 안쪽과 맞춘 값
const MIN_H = 312, MAX_H = 450;                    // 390 기준. 짧은 화면은 벽 위쪽만, 긴 화면은 벽이 더 보인다
const FW = 50, FH = 46, AX = 23, AY = 43;          // 주인공 프레임과 발 기준점
const MOVE_MS = 150, WIPE_MS = 260;
const OBS = { books: 0, laundry: 1, plant: 2 };
const ITEM = ['머그컵', '새 운동화', '장바구니'];
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const DIGITS = '0123456789:';

const $ = (id) => document.getElementById(id);
const cv = $('game'), ctx = cv.getContext('2d');
const IMG = {};
let H = 390, OY = 0, BY = 176, stages = [], cur = 0, st, dur, wall, hero, undo, left, total, timeLeft, state = 'load';
let items = [], fx = [], wipes = [], shake = 0, last = 0, clock = 0;

function fit() {
  const vw = innerWidth, vh = innerHeight;
  // 폰은 폭을 꽉 채우고, 가로로 넓은 화면(PC)은 폰 비율의 세로 칸으로 둔다
  const w = Math.min(vw, vw > vh ? vh * W / 390 : vh * W / MIN_H);
  H = Math.max(MIN_H, Math.min(MAX_H, Math.round(W * vh / w)));
  OY = H - 390; BY = 176 + OY;                     // 방 전체를 아래쪽 버튼에 맞춰 위아래로 민다
  cv.width = W; cv.height = H;
  cv.style.width = `${w}px`; cv.style.height = `${w * H / W}px`;
  document.documentElement.style.setProperty('--px', `${w / W}px`);
}

// ------------------------------------------------------------- 게임 규칙
function load(i) {
  cur = i; st = stages[i];
  dur = st.grid.map(r => r.slice());
  wall = {};
  st.obstacles.forEach(o => { dur[o.y][o.x] = 0; wall[`${o.x},${o.y}`] = o; });
  total = N * N - st.obstacles.length;
  hero = { x: st.start.x, y: st.start.y, px: st.start.x, py: st.start.y, fx: 0, fy: 0, t: 1, dir: 'down', step: 0, bump: 0 };
  items = st.items.map(i => ({ ...i, got: false, pop: 0 }));
  undo = []; fx = []; wipes = []; timeLeft = st.time;
  dur[hero.y][hero.x]--;
  state = 'play'; count();
}
function count() { left = dur.flat().filter(v => v > 0).length; }
function open(x, y) { return x >= 0 && y >= 0 && x < N && y < N && !wall[`${x},${y}`] && dur[y][x] > 0; }

function move(dir) {
  if (state !== 'play' || hero.t < 1) return;
  const d = DIRS[dir], x = hero.x + d.x, y = hero.y + d.y;
  if (!open(x, y)) { hero.bump = 1; hero.bdir = d; Audio.sfxMoveBlocked(); return; }
  undo.push({ dur: dur.map(r => r.slice()), x: hero.x, y: hero.y, dir: hero.dir, got: items.map(i => i.got) });
  hero.fx = hero.x; hero.fy = hero.y; hero.x = x; hero.y = y; hero.t = 0; hero.dir = dir; hero.step ^= 1;
  const from = dur[y][x]--;
  wipes.push({ x, y, from, t: 0 });
  const cx = BX + x * T + 14, cy = BY + y * T + 16;
  for (let i = 0; i < 6; i++) fx.push({ x: cx, y: cy, vx: (Math.random() - .5) * 60, vy: -Math.random() * 40, t: .45, k: 'dust', c: ['#d8b58e', '#bf8b68', '#83603a', '#54371f'][Math.min(3, Math.max(0, from - 1))] });
  if (dur[y][x] === 0) {
    Audio.sfxSparkle(undo.length % 8);
    for (let i = 0; i < 4; i++) fx.push({ x: cx + (Math.random() - .5) * 22, y: cy + (Math.random() - .5) * 20, vx: 0, vy: -8, t: .6 + Math.random() * .3, k: 'star' });
  } else Audio.sfxClean(undo.length % 8);
  navigator.vibrate?.(dur[y][x] === 0 ? 14 : 7);
  const it = items.find(i => !i.got && i.x === x && i.y === y);
  if (it) { it.got = true; it.pop = 1; Audio.sfxStar(2); }
  count();
  if (left === 0) end(true);
  else if (!Object.values(DIRS).some(v => open(x + v.x, y + v.y))) end(false, '갈 곳이 없어요.\n한 수만 되돌려 볼까요?');
}
function back() {
  if (state !== 'play' || !undo.length || hero.t < 1) return;
  const s = undo.pop(); dur = s.dur; wipes = []; items.forEach((i, k) => { i.got = s.got[k]; i.pop = 0; });
  Object.assign(hero, { x: s.x, y: s.y, px: s.x, py: s.y, dir: s.dir, t: 1 }); count(); Audio.sfxUI();
}
function end(ok, msg) {
  state = 'end';
  setTimeout(() => {
    if (ok) {
      Audio.sfxClear();
      const lastOne = cur === stages.length - 1;
      popup('반짝반짝!', `${items.map(i => ITEM[i.k]).join(', ')} 찾았다!\n` + (lastOne ? '준비한 3판을 모두 끝냈어요.' : `${cur + 1}판을 깨끗하게 닦았어요.`),
        [lastOne ? '처음부터' : '다음 판', () => load(lastOne ? 0 : cur + 1)], ['다시 하기', () => load(cur)]);
    } else {
      Audio.sfxFail();
      const canUndo = timeLeft > 0;
      popup('앗, 막혔어요', msg, canUndo ? ['한 수 되돌리기', () => { state = 'play'; back(); }] : ['다시 하기', () => load(cur)],
        canUndo ? ['다시 하기', () => load(cur)] : null);
    }
  }, 620);
}

// ------------------------------------------------------------- 팝업
function popup(title, body, main, sub) {
  $('popTitle').textContent = title;
  if (typeof body === 'string') $('popBody').textContent = body; else $('popBody').replaceChildren(...body);
  const bind = (b, a) => { b.hidden = !a; if (a) { b.textContent = a[0]; b.onclick = () => { Audio.unlockAudio(); Audio.sfxUI(); $('popup').classList.add('hidden'); a[1](); }; } };
  bind($('popMain'), main); bind($('popSub'), sub);
  $('popup').classList.remove('hidden');
}
function help(first) {
  state = 'pause';
  const p = document.createElement('div'); p.textContent = '밀거나 옆 칸을 눌러 움직여요.\n모든 칸을 딱 맞게 닦으면 성공!';
  const g = document.createElement('div'); g.className = 'legend';
  for (const n of [5, 2, 4, 1, 3, 0]) {
    const s = document.createElement('span'), i = document.createElement('i'); i.style.setProperty('--n', n);
    s.append(i, n ? `${n}번 밟기` : '완료!'); g.append(s);
  }
  popup(first ? '쓱싹퍼즐' : '어떻게 하나요?', [p, g], [first ? '시작하기' : '알겠어요', () => { state = 'play'; }]);
}

// ------------------------------------------------------------- 그리기
const BTN = [{ k: 'btn_help', x: 26, w: 28, f: () => help(false) }, { k: 'btn_undo', x: 62, w: 56, f: back }, { k: 'btn_redo', x: 126, w: 28, f: () => { Audio.sfxUI(); load(cur); } }];
const btnY = () => H - 38;
function pause() { state = 'pause'; popup('잠깐 쉬는 중', '', ['이어하기', () => { state = 'play'; }], ['처음부터', () => load(cur)]); }

function num(s, cx, y) {
  const w = s.length * 7 - 1; let x = Math.round(cx - w / 2);
  for (const c of s) { ctx.drawImage(IMG.digits, DIGITS.indexOf(c) * 6, 0, 6, 10, x, y, 6, 10); x += 7; }
}
function tile(lv, x, y) { ctx.drawImage(IMG.tiles, Math.min(5, lv) * T, 0, T, T, BX + x * T, BY + y * T, T, T); }
/** 닦이는 순간 — 이전 얼룩이 점묘(디더) 무늬로 흩어지며 사라진다 */
function wipe(w) {
  const k = w.t * 16, lv = Math.min(5, w.from);
  for (let j = 0; j < T; j++) for (let i = 0; i < T; i++)
    if (BAYER[(j % 4) * 4 + i % 4] >= k) ctx.drawImage(IMG.tiles, lv * T + i, j, 1, 1, BX + w.x * T + i, BY + w.y * T + j, 1, 1);
}
function shadow(cx, y, w) { ctx.fillStyle = 'rgba(58,38,50,.28)'; ctx.fillRect(cx - w / 2 + 2, y, w - 4, 1); ctx.fillRect(cx - w / 2, y + 1, w, 2); ctx.fillRect(cx - w / 2 + 2, y + 3, w - 4, 1); }

function drawHero() {
  let f = 0;
  if (hero.t < 1) f = hero.t < .8 ? 1 + hero.step : 0;
  const b = hero.bump > 0 ? Math.round(Math.sin(hero.bump * Math.PI) * 3) : 0;
  const cx = Math.round(BX + hero.px * T + 14) + (hero.bdir?.x || 0) * b, cy = Math.round(BY + hero.py * T + 23) + (hero.bdir?.y || 0) * b;
  const hop = state === 'end' && left === 0 ? Math.round(Math.abs(Math.sin(clock * 9)) * 5) : 0;
  shadow(cx, cy - 1, 18);
  const row = { down: 0, up: 1, left: 2, right: 2 }[hero.dir];
  ctx.save();
  if (hero.dir === 'left') { ctx.translate(cx * 2 + 1, 0); ctx.scale(-1, 1); }
  ctx.drawImage(IMG.girl, f * FW, row * FH, FW, FH, cx - AX, cy - AY - hop, FW, FH);
  ctx.restore();
}
function draw() {
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(IMG.bg, 0, OY - TOP);
  // 책상 앞 고양이: 가끔 눈을 깜빡이고, 다 닦으면 폴짝 뛴다
  const catHop = state === 'end' && left === 0 ? Math.round(Math.abs(Math.sin(clock * 8 + 1)) * 6) : 0;
  ctx.drawImage(IMG.cat, clock % 3.4 < .16 ? 28 : 0, 0, 28, 24, 147, 146 + OY - catHop, 28, 24);
  if (!st) return;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) tile(dur[y][x], x, y);
  wipes.forEach(wipe);
  const list = st.obstacles.map(o => [o.y, () => {
    const cx = BX + o.x * T + 14, by = BY + o.y * T + 24; shadow(cx, by - 3, 16);
    ctx.drawImage(IMG.obs, OBS[o.type] * 24, 0, 24, 24, cx - 12, by - 24, 24, 24);
  }]);
  for (const i of items) if (!i.got || i.pop > 0) list.push([i.y - .01, () => {
    const cx = BX + i.x * T + 14, by = BY + i.y * T + 22, up = i.got ? Math.round((1 - i.pop) * 22) : Math.round(Math.sin(clock * 4 + i.x) * .9 + 1);
    if (!i.got) shadow(cx, by - 2, 12);
    ctx.globalAlpha = i.got ? Math.min(1, i.pop * 2) : 1; ctx.drawImage(IMG.items, i.k * 18, 0, 18, 16, cx - 9, by - 16 - up, 18, 16); ctx.globalAlpha = 1;
    if (!i.got && clock % 1.6 < .8) { const q = clock % .8 < .4; ctx.fillStyle = '#fffbe0'; for (const [a, b] of q ? [[-10, -12], [9, -5]] : [[9, -15], [-9, -4]]) { ctx.fillRect(cx + a - 1, by + b, 3, 1); ctx.fillRect(cx + a, by + b - 1, 1, 3); } }
  }]);
  list.push([hero.py + .01, drawHero]);
  list.sort((a, b) => a[0] - b[0]).forEach(e => e[1]());
  for (const p of fx) {
    const x = Math.round(p.x), y = Math.round(p.y);
    if (p.k === 'dust') { ctx.fillStyle = p.c; ctx.fillRect(x, y, 2, 2); }
    else { const r = p.t > .25 ? 2 : 1; ctx.fillStyle = '#fffdf0'; ctx.fillRect(x - r, y, r * 2 + 1, 1); ctx.fillRect(x, y - r, 1, r * 2 + 1); }
  }
  ctx.drawImage(IMG.hud_time, 4, 8); ctx.drawImage(IMG.hud_tiles, 112, 8); ctx.drawImage(IMG.btn_pause, 157, 8); num(String(left), 139, 12);
  items.forEach((i, n) => {                             // 이 판의 물건 — 주우면 색이 들어온다
    const x = 85 + (n - (items.length - 1) / 2) * 21 - 9; ctx.drawImage(IMG.slot, Math.round(x), 8);
    ctx.drawImage(i.got ? IMG.items : IMG.items_off, i.k * 18, 0, 18, 16, Math.round(x) + 1, 9, 18, 16);
  });
  if (timeLeft > 15 || clock % .6 < .4) { const s = Math.ceil(timeLeft); num(`${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`, 37, 12); }
  for (const b of BTN) { ctx.globalAlpha = b.k === 'btn_undo' && !undo.length ? .6 : 1; ctx.drawImage(IMG[b.k], b.x, btnY()); } ctx.globalAlpha = 1;
}
function loop(now) {
  const raw = Math.min(.5, (now - last) / 1000 || 0), dt = Math.min(.05, raw); last = now; clock += dt;
  if (hero) {
    if (hero.t < 1) { hero.t = Math.min(1, hero.t + dt * 1000 / MOVE_MS); const e = 1 - (1 - hero.t) ** 2; hero.px = hero.fx + (hero.x - hero.fx) * e; hero.py = hero.fy + (hero.y - hero.fy) * e; }
    else { hero.px = hero.x; hero.py = hero.y; }
    if (hero.bump > 0) hero.bump = Math.max(0, hero.bump - dt * 6);
    items.forEach(i => { if (i.pop > 0) i.pop = Math.max(0, i.pop - dt * 1.8); });
    wipes = wipes.filter(w => (w.t += dt * 1000 / WIPE_MS) < 1);
    fx = fx.filter(p => { p.x += p.vx * dt; p.y += p.vy * dt; if (p.k === 'dust') p.vy += 160 * dt; return (p.t -= dt) > 0; });
    if (state === 'play') { timeLeft -= raw; if (timeLeft <= 0) { timeLeft = 0; end(false, '시간이 다 됐어요.\n다시 한번 해볼까요?'); } }
  }
  draw(); requestAnimationFrame(loop);
}

function tap(x, y) {
  Audio.unlockAudio();
  if (x >= 154 && y <= 32) { if (state === 'play') { Audio.sfxUI(); pause(); } return; }
  const b = BTN.find(b => x >= b.x - 3 && x <= b.x + b.w + 3 && y >= btnY() - 4 && y <= btnY() + 30);
  if (b) { if (state === 'play') b.f(); return; }
  const dx = Math.floor((x - BX) / T) - hero.x, dy = Math.floor((y - BY) / T) - hero.y;
  if (Math.abs(dx) + Math.abs(dy) === 1) move(dx > 0 ? 'right' : dx < 0 ? 'left' : dy > 0 ? 'down' : 'up');
}

async function boot() {
  fit(); addEventListener('resize', fit);
  const names = ['bg', 'girl', 'tiles', 'obs', 'cat', 'digits', 'items', 'items_off', 'slot', 'hud_time', 'hud_tiles', 'btn_pause', 'btn_help', 'btn_undo', 'btn_redo'];
  await Promise.all(names.map(n => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[n] = i; ok(); }; i.onerror = no; i.src = `assets/${n}.png?v=2`; })));
  stages = await (await fetch('stages.json')).json();
  initInput(cv, { onMove: (d) => { Audio.unlockAudio(); move(d); }, onTap: tap });
  load(0); help(true); requestAnimationFrame(loop);
}
boot().catch(e => { console.error(e); popup('불러오지 못했어요', '새로고침해 주세요.', ['새로고침', () => location.reload()]); });

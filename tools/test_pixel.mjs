// 도트판 자동 시험: 화면 캡처 + 80판 정답 재생(장소별로 동시에) + 상점·힌트·기록 저장·오프라인.  node tools/test_pixel.mjs [캡처폴더]
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.argv[2], sols = JSON.parse(fs.readFileSync(root + '/stages/solutions.json'));
const { ITEMS, PLACE, WEAR } = await import('../pixel/data.js'), room = JSON.parse(fs.readFileSync(root + '/stages/items.json')); ITEMS.forEach(i => { i.need = room[i.name] || i.need; });
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); try { r.setHeader('content-type', mime[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f)); } catch { r.statusCode = 404; r.end(); } }).listen(0);
const url = `http://localhost:${srv.address().port}/pixel/`, b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); let bad = 0;
const check = (n, ok, x = '') => { if (!ok) bad++; if (!ok || !/판 (번호|풀림)$/.test(n)) console.log(ok ? '✓' : '✗', n, ok ? '' : x); };
const walk = (p, a = 1, z = 999) => p.evaluate(([a, z]) => { const s = window.__pixel.path(); for (let i = a; i < Math.min(z, s.length); i++) { const [x, y] = s[i], [u, v] = s[i - 1]; window.__pixel.move(x > u ? 'right' : x < u ? 'left' : y > v ? 'down' : 'up'); } }, [a, z]);
const dir = ([a, c], [x, y]) => x > a ? 'right' : x < a ? 'left' : y > c ? 'down' : 'up';
async function open(w, h, save, at = '2026-12-23T04:00:00Z', ctx) {
  const p = await (ctx || await b.newContext({ serviceWorkers: 'block', viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: w < 600, timezoneId: 'Asia/Seoul' })).newPage(); p.errs = [];
  if (at) await p.clock.setFixedTime(new Date(at)); p.on('pageerror', e => p.errs.push(e.message)); p.on('response', r => { if (r.status() >= 400) p.errs.push(r.url()); });
  if (save) await p.addInitScript(s => { if (!localStorage.ssak_pixel_v1) localStorage.ssak_pixel_v1 = s; }, JSON.stringify(save)); await p.goto(url); await p.waitForSelector('#title:not(.hidden)', { timeout: 12000 }).catch(() => { throw new Error('켜지지 않음 ' + p.errs); }); await p.waitForTimeout(250); return p;
}
const info = (p) => p.evaluate(() => window.__pixel.info()), pop = (p, t) => p.click(`#popRow button:has-text("${t}")`);
const shots = async (w, h, tag) => {
  const p = await open(w, h, { cleared: 12, stars: { 1: 3, 2: 3, 3: 2, 4: 3, 5: 1, 6: 3, 7: 2, 8: 3, 9: 3, 10: 2, 11: 3, 12: 2 }, coins: 185, own: ['bun', 'check', 'bob', 'stripe'], pieces: { '구겨진 잠옷': 1, '머그컵': 2, '티슈 상자': 2, '노란 고무장갑': 3, '분무기': 3, '쿠션': 3, '탁상 램프': 4, '작은 화분': 2 }, trophies: [0, 1, 2] });
  const s = (n) => out && p.screenshot({ path: `${out}/${tag}_${n}.png` }), fits = () => p.evaluate(() => [...document.querySelectorAll('.screen:not(.hidden) *')].filter(e => { const r = e.getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(); return r.width && (r.left < s.left - 1 || r.right > s.right + 1); }).length);
  await s('title'); check(tag + ' 메인', !(await fits())); await p.click('#tStages'); await s('stages'); check(tag + ' 스테이지', !(await fits())); await p.click('#pBack');
  await p.click('#tShop'); await p.click('.g3 .cell:nth-child(4)'); await s('shop_hair'); check(tag + ' 상점', !(await fits())); await p.click('.tab:nth-child(2)'); await p.click('.g3 .cell:nth-child(6)'); await s('shop_wear'); await p.click('.tab:nth-child(3)'); await p.click('.g3 .cell:nth-child(4)'); await s('shop_doll'); check(tag + ' 인형옷', !(await fits())); await p.click('.tab:nth-child(4)'); await p.click('.g3 .cell:nth-child(5)'); await s('shop_job'); await p.click('.tab:nth-child(5)'); await s('shop_tool'); await p.click('#pBack');
  await p.click('#tBag'); await p.click('.g3 .cell:nth-child(2)'); await s('bag'); check(tag + ' 수집함', !(await fits())); await p.click('#pBack'); await p.click('#tCup'); await s('cup'); check(tag + ' 도전과제', !(await fits())); await p.click('#pBack');
  await p.click('#tStages'); await p.click('.lvl:nth-child(13)'); const so = sols[13]; for (let i = 1; i < 12; i++) await p.evaluate(d => window.__pixel.move(d), dir(so[i - 1], so[i])); await p.waitForTimeout(350); await s('play');
  for (let i = 12; i < so.length; i++) await p.evaluate(d => window.__pixel.move(d), dir(so[i - 1], so[i])); await p.waitForTimeout(2300); await s('clear'); check(tag + ' 클리어 팝업', (await p.textContent('#popTitle')) === '반짝반짝!' && !(await fits())); check(tag + ' 오류 없음', !p.errs.length, p.errs);
};
const area = async (k) => {                             // 장소 하나를 처음부터 20판 끝까지
  const p = await open(414, 896, k ? { cleared: k * 20, wear: WEAR.find(w => w.gift === k - 1).k, own: ['bun', 'check'] } : null), name = PLACE[k].name; if (out) await p.screenshot({ path: `${out}/title_${k}.png` });
  await p.click('#tStart'); await p.waitForTimeout(120); if (out) await p.screenshot({ path: `${out}/intro_${k}.png` });
  if (!k) { await pop(p, '계속'); await p.waitForTimeout(100); if (out) await p.screenshot({ path: `${out}/help.png` }); } await pop(p, '시작하기');
  for (let n = 1; n <= 20; n++) {
    const id = k * 20 + n; let r = await info(p); if (r.state === 'pause') await pop(p, '시작하기'); check(`${name} ${n}판 번호`, r.id === id, r.id);
    if (n === 16) { const h = await p.evaluate(() => [window.__pixel.route()?.length, window.__pixel.path().length - 1]); check(name + ' 힌트 경로', h[0] === h[1], h); }
    if (out && n === 14) { await walk(p, 1, 9); await p.waitForTimeout(400); await p.screenshot({ path: `${out}/play_${k}.png` }); await walk(p, 9); } else await walk(p);
    r = await info(p); check(`${name} ${n}판 풀림`, !r.left && r.got.every(Boolean), JSON.stringify(r)); await p.waitForSelector('#popup:not(.hidden)'); if (out && (n === 14 || n === 20)) { await p.waitForTimeout(1600); await p.screenshot({ path: `${out}/clear_${k}_${n}.png` }); } if (n < 20) await pop(p, '다음 판');
  }
  await pop(p, '메인'); const { save } = await info(p), mine = ITEMS.filter(i => i.area === k); check(name + ' 20판 클리어', save.cleared === k * 20 + 20); check(name + ' 물건 모두 완성, 초과 없음', mine.every(i => save.pieces[i.name] === i.need), JSON.stringify(save.pieces)); check(name + ' 선물 옷', save.own.includes(WEAR.find(w => w.gift === k).k)); console.log(' ', name, '20판 뒤 코인', save.coins);
  if (!k) { await p.click('#tShop'); await p.click('.g3 .cell:nth-child(2)'); await p.click('.say .btn'); await p.waitForTimeout(80); check('헤어 사고 입기', (await info(p)).save.hair === 'bob'); await p.click('.tab:nth-child(3)'); await p.click('.g3 .cell:nth-child(1)'); await p.click('.say .btn'); check('선물 옷 입기', (await info(p)).save.wear === 'bear'); await p.reload(); await p.waitForSelector('#title:not(.hidden)'); await p.waitForTimeout(200); const q = (await info(p)).save; check('새로고침해도 저장', q.hair === 'bob' && q.wear === 'bear'); check('빠른 청소·연속 업적', q.fast === 1 && q.best >= 5, JSON.stringify(q)); }
  check(name + ' 오류 없음', !p.errs.length, p.errs);
};
const keep = async () => {                               // 기록 저장 → 다른 기기로 옮기기 → 엉뚱한 글자 → 인터넷 끊고 켜기
  const p = await open(414, 896, { cleared: 33, coins: 777, own: ['bun', 'check', 'frog'], wear: 'frog', stars: { 1: 3 } }); await p.click('#tMute'); await pop(p, '기록 저장'); if (out) await p.screenshot({ path: `${out}/save.png` });
  const [d] = await Promise.all([p.waitForEvent('download'), pop(p, '파일로 저장')]), f = await d.path(), code = fs.readFileSync(f, 'utf8'); check('파일로 저장', code.startsWith('SSAK1.') && d.suggestedFilename().endsWith('.txt'), d.suggestedFilename());
  const cx = await b.newContext({ viewport: { width: 414, height: 896 } }), q = await open(0, 0, null, 0, cx), file = async (o) => { await q.click('#tMute'); await pop(q, '기록 저장'); const [c] = await Promise.all([q.waitForEvent('filechooser'), pop(q, '파일 불러오기')]); await c.setFiles(o); await q.waitForTimeout(150); };
  await file({ name: 'x.txt', mimeType: 'text/plain', buffer: Buffer.from('아무 글자') }); check('엉뚱한 파일은 거절', (await q.textContent('#popBody')).includes('기록이 아니에요') && (await info(q)).save.coins === 0); await pop(q, '닫기');
  await file(f); if (out) await q.screenshot({ path: `${out}/load.png` }); await pop(q, '바꾸기'); await pop(q, '좋아요'); let s = (await info(q)).save; check('파일 불러오기', s.cleared === 33 && s.coins === 777 && s.wear === 'frog' && s.stars[1] === 3, JSON.stringify(s));
  const evil = 'SSAK1.' + Buffer.from(JSON.stringify({ cleared: 9999, coins: 'abc', wear: 'zzz', own: ['x', 'dino'], pieces: { a: 1 } })).toString('base64'); await q.click('#tMute'); await pop(q, '기록 저장'); await pop(q, '코드 붙여넣기'); await q.fill('textarea', evil); await pop(q, '불러오기'); await pop(q, '바꾸기'); await pop(q, '좋아요'); s = (await info(q)).save; check('이상한 값은 걸러냄', s.cleared === 80 && s.coins === 0 && s.wear === 'check' && s.own.includes('dino') && !s.own.includes('x') && !s.pieces.a, JSON.stringify(s));
  await q.waitForFunction(() => window.__pixel.info().offline, null, { timeout: 20000 }); await cx.setOffline(true); await q.reload(); await q.waitForSelector('#title:not(.hidden)', { timeout: 15000 }).catch(async () => check('인터넷 없이 켜기', false, await q.evaluate(() => [document.body?.innerText, performance.getEntriesByType('resource').length].join('|')) + q.errs)); await q.click('#tStages'); await q.click('.lvl:nth-child(3)'); await q.waitForTimeout(200); check('인터넷 없이 켜고 플레이', (await info(q)).state === 'play'); check('저장 오류 없음', !p.errs.length && !q.errs.length, [...p.errs, ...q.errs]);
};
const stuck = async () => {                               // 막힘 → 되돌리기, 정답을 벗어난 뒤 힌트
  const p = await open(414, 896, { cleared: 3 }); await p.click('#tStart'); let r; const keys = ['right', 'down', 'left', 'up']; for (let k = 0; k < 200; k++) { await p.evaluate(d => window.__pixel.move(d), keys[Math.floor(k / 5) % 4]); r = await info(p); if (r.state !== 'play') break; }
  await p.waitForSelector('#popup:not(.hidden)'); check('막힘 안내', (await p.textContent('#popTitle')).includes('막혔어요')); await pop(p, '한 수 되돌리기'); await p.waitForTimeout(50); check('되돌리기', (await info(p)).state === 'play'); const t = Date.now(); await p.evaluate(() => window.__pixel.route()); check('힌트 탐색 1.5초 이내', Date.now() - t < 1500, Date.now() - t); check('막힘 오류 없음', !p.errs.length, p.errs);
};
const night = async () => { const p = await open(390, 844, { cleared: 5, hair: 'twin', wear: 'star', own: ['bun', 'check', 'twin', 'star'] }, '2026-12-23T13:00:00Z'); if (out) await p.screenshot({ path: `${out}/night_title.png` }); check('밤 메인 오류 없음', !p.errs.length, p.errs); };
const only = process.argv[3];   // 셋째 자리에 keep 을 주면 저장 시험만
await Promise.all((only === 'keep' ? [keep()] : [night(), shots(414, 896, 'ip11'), shots(375, 560, 'se'), shots(1440, 900, 'pc'), ...PLACE.map((_, k) => area(k)), stuck(), keep()]).map(q => q.catch(e => check('시험 중단', false, e.message.slice(0, 400)))));
await b.close(); srv.close(); process.exit(bad ? 1 : 0);

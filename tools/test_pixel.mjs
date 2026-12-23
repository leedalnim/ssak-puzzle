// 도트판 자동 시험: 화면 캡처 + 20판 정답 재생 + 상점·힌트.  node tools/test_pixel.mjs [캡처폴더]
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.argv[2], sols = JSON.parse(fs.readFileSync(root + '/stages/solutions.json'));
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); try { r.setHeader('content-type', mime[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f)); } catch { r.statusCode = 404; r.end(); } }).listen(0);
const url = `http://localhost:${srv.address().port}/pixel/`, b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); let bad = 0;
const check = (n, ok, x = '') => { if (!ok) bad++; console.log(ok ? '✓' : '✗', n, ok ? '' : x); };
const dir = ([a, c], [x, y]) => x > a ? 'right' : x < a ? 'left' : y > c ? 'down' : 'up';
async function open(w, h, save, at = '2026-12-23T04:00:00Z') {
  const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: w < 600, timezoneId: 'Asia/Seoul' })).newPage(); p.errs = [];
  await p.clock.setFixedTime(new Date(at)); p.on('pageerror', e => p.errs.push(e.message)); p.on('response', r => { if (r.status() >= 400) p.errs.push(r.url()); });
  if (save) await p.addInitScript(s => { if (!localStorage.ssak_pixel_v1) localStorage.ssak_pixel_v1 = s; }, JSON.stringify(save)); await p.goto(url); await p.waitForSelector('#title:not(.hidden)'); await p.waitForTimeout(250); return p;
}
const info = (p) => p.evaluate(() => window.__pixel.info()), pop = (p, t) => p.click(`#popRow button:has-text("${t}")`);
const shots = async (w, h, tag) => {
  const p = await open(w, h, { cleared: 12, stars: { 1: 3, 2: 3, 3: 2, 4: 3, 5: 1, 6: 3, 7: 2, 8: 3, 9: 3, 10: 2, 11: 3, 12: 2 }, coins: 185, own: ['bun', 'check', 'bob', 'stripe'], pieces: { '구겨진 잠옷': 1, '머그컵': 2, '티슈 상자': 2, '노란 고무장갑': 3, '분무기': 3, '쿠션': 3, '탁상 램프': 4, '작은 화분': 2 }, trophies: [0, 1, 2] });
  const s = (n) => out && p.screenshot({ path: `${out}/${tag}_${n}.png` }), fits = () => p.evaluate(() => [...document.querySelectorAll('.screen:not(.hidden) *')].filter(e => { const r = e.getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(); return r.width && (r.left < s.left - 1 || r.right > s.right + 1); }).length);
  await s('title'); check(tag + ' 메인', !(await fits())); await p.click('#tStages'); await s('stages'); check(tag + ' 스테이지', !(await fits())); await p.click('#pBack');
  await p.click('#tShop'); await p.click('.g3 .cell:nth-child(4)'); await s('shop_hair'); check(tag + ' 상점', !(await fits())); await p.click('.tab:nth-child(2)'); await p.click('.g3 .cell:nth-child(6)'); await s('shop_wear'); await p.click('.tab:nth-child(3)'); await s('shop_tool'); await p.click('#pBack');
  await p.click('#tBag'); await p.click('.g3 .cell:nth-child(2)'); await s('bag'); check(tag + ' 수집함', !(await fits())); await p.click('#pBack'); await p.click('#tCup'); await s('cup'); check(tag + ' 도전과제', !(await fits())); await p.click('#pBack');
  await p.click('#tStages'); await p.click('.lvl:nth-child(13)'); const so = sols[13]; for (let i = 1; i < 12; i++) await p.evaluate(d => window.__pixel.move(d), dir(so[i - 1], so[i])); await p.waitForTimeout(350); await s('play');
  for (let i = 12; i < so.length; i++) await p.evaluate(d => window.__pixel.move(d), dir(so[i - 1], so[i])); await p.waitForTimeout(2300); await s('clear'); check(tag + ' 클리어 팝업', (await p.textContent('#popTitle')) === '반짝반짝!' && !(await fits())); check(tag + ' 오류 없음', !p.errs.length, p.errs);
};
const full = async () => {                                // 처음부터 20판 끝까지
  const p = await open(414, 896); if (out) await p.screenshot({ path: `${out}/new_title.png` }); await p.click('#tStart'); await pop(p, '계속'); await p.waitForTimeout(100); if (out) await p.screenshot({ path: `${out}/help.png` }); await pop(p, '시작하기');
  for (let id = 1; id <= 20; id++) {
    const s = sols[id]; let r = await info(p); if (r.state === 'pause') await pop(p, '시작하기');
    if (id === 16) { const h = await p.evaluate(() => window.__pixel.route()?.length); check('힌트 경로', h === s.length - 1, h); }
    for (let i = 1; i < s.length; i++) await p.evaluate(d => window.__pixel.move(d), dir(s[i - 1], s[i]));
    r = await info(p); if (r.left || !r.got.every(Boolean)) check(`${id}판`, false, JSON.stringify(r)); await p.waitForSelector('#popup:not(.hidden)'); await pop(p, id < 20 ? '다음 판' : '메인');
  }
  const { save } = await info(p), need = JSON.parse(fs.readFileSync(root + '/stages/items.json')); check('20판 클리어', save.cleared === 20); check('물건 11종 모두 완성, 초과 없음', Object.entries(need).every(([k, v]) => save.pieces[k] === v), JSON.stringify(save.pieces));
  console.log('  20판 뒤 코인', save.coins, '/ 상점 헤어·옷 합계 570'); const c = save.coins; await p.click('#tShop'); await p.click('.g3 .cell:nth-child(2)'); await p.click('.say .btn'); await p.waitForTimeout(80); const a = (await info(p)).save; check('헤어 사고 입기', a.hair === 'bob' && a.coins <= c, JSON.stringify(a)); await p.reload(); await p.waitForSelector('#title:not(.hidden)'); await p.waitForTimeout(200); check('새로고침해도 저장', (await info(p)).save.hair === 'bob'); check('전체 플레이 오류 없음', !p.errs.length, p.errs);
};
const stuck = async () => {                               // 막힘 → 되돌리기, 정답을 벗어난 뒤 힌트
  const p = await open(414, 896, { cleared: 3 }); await p.click('#tStart'); let r; const keys = ['right', 'down', 'left', 'up']; for (let k = 0; k < 200; k++) { await p.evaluate(d => window.__pixel.move(d), keys[Math.floor(k / 5) % 4]); r = await info(p); if (r.state !== 'play') break; }
  await p.waitForSelector('#popup:not(.hidden)'); check('막힘 안내', (await p.textContent('#popTitle')).includes('막혔어요')); await pop(p, '한 수 되돌리기'); await p.waitForTimeout(50); check('되돌리기', (await info(p)).state === 'play'); const t = Date.now(); await p.evaluate(() => window.__pixel.route()); check('힌트 탐색 1.5초 이내', Date.now() - t < 1500, Date.now() - t); check('막힘 오류 없음', !p.errs.length, p.errs);
};
const night = async () => { const p = await open(390, 844, { cleared: 5, hair: 'twin', wear: 'star', own: ['bun', 'check', 'twin', 'star'] }, '2026-12-23T13:00:00Z'); if (out) await p.screenshot({ path: `${out}/night_title.png` }); check('밤 메인 오류 없음', !p.errs.length, p.errs); };
await Promise.all([night(), shots(414, 896, 'ip11'), shots(375, 560, 'se'), shots(1440, 900, 'pc'), full(), stuck()].map(q => q.catch(e => check('시험 중단', false, e.message.slice(0, 400)))));
await b.close(); srv.close(); process.exit(bad ? 1 : 0);

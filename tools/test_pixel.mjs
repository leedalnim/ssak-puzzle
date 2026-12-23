// 도트판을 실제 브라우저로 정답 경로대로 끝까지 플레이한다.  node tools/test_pixel.mjs [캡처폴더]
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.argv[2];
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); try { r.setHeader('content-type', mime[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f)); } catch { r.statusCode = 404; r.end(); } }).listen(0);
const url = `http://localhost:${srv.address().port}/pixel/`, sols = JSON.parse(fs.readFileSync(root + '/pixel/stages.json'));
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); let bad = 0;
await Promise.all([[414, 896, 'ip11'], [375, 560, 'se'], [1440, 900, 'pc']].map(async ([w, h, tag]) => {
  const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: w < 600 })).newPage(), errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('response', r => { if (r.status() >= 400) errs.push(r.url()); });
  const shot = (n) => out && p.screenshot({ path: `${out}/${tag}_${n}.png` });
  await p.goto(url); await p.waitForSelector('#popup:not(.hidden)'); await p.waitForTimeout(400); await shot('start'); await p.click('#popMain');
  for (const s of tag === 'ip11' ? sols : sols.slice(0, 1)) {
    for (let i = 1; i < s.solution.length; i++) {
      const [a, c] = s.solution[i - 1], [x, y] = s.solution[i];
      await p.keyboard.press(x > a ? 'ArrowRight' : x < a ? 'ArrowLeft' : y > c ? 'ArrowDown' : 'ArrowUp'); await p.waitForTimeout(210);
      if (i === 9) await shot('play' + s.id);
    }
    await p.waitForTimeout(900);
    const t = await p.textContent('#popTitle'), ok = t === '반짝반짝!'; if (!ok) bad++;
    console.log(tag, s.id + '판', ok ? '클리어' : '실패: ' + t); await shot('clear' + s.id); if (ok) await p.click('#popMain');
  }
  if (tag === 'pc') {                                  // 되돌리기 버튼, 그리고 막혔을 때 한 수 되돌리기
    await p.waitForTimeout(200); const box = await p.locator('#game').boundingBox(), k = box.width / 180, H = box.height / k;
    const at = (x, y) => p.mouse.click(box.x + x * k, box.y + y * k), px = () => p.evaluate(() => { const c = document.getElementById('game'); return c.toDataURL().length; });
    await p.keyboard.press('ArrowRight'); await p.waitForTimeout(250); await at(90, H - 25); await p.waitForTimeout(250);
    let moves = 0, title = ''; const keys = ['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp'];
    for (; moves < 160 && !title; moves++) { await p.keyboard.press(keys[Math.floor(moves / 5) % 4]); await p.waitForTimeout(165); if (await p.isVisible('#popup')) title = await p.textContent('#popTitle'); }
    const main = title && await p.textContent('#popMain'), ok = title === '앗, 막혔어요' && main === '한 수 되돌리기';
    if (ok) await p.click('#popMain'); await p.waitForTimeout(300); const closed = !(await p.isVisible('#popup'));
    console.log(tag, '막힘·되돌리기', ok && closed ? '정상' : `확인 필요 (${title}/${main})`); if (!ok || !closed) bad++; await px();
  }
  if (errs.length) { bad++; console.log(tag, errs); }
}));
await b.close(); srv.close(); process.exit(bad ? 1 : 0);

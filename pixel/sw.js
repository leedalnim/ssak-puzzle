// 게임을 기기에 저장해 두는 일꾼 — 한 번 열어 본 뒤에는 인터넷이 없어도 켜진다.
// ?v= 가 붙은 파일은 저장본을 바로 쓰고, 나머지는 새 파일을 먼저 찾다가 3초 안에 안 오면 저장본을 쓴다.
const BOX = 'ssak-pixel-2';
const mine = (u) => u.href.startsWith(self.registration.scope);   // 깃허브(/ssak-puzzle/pixel/)와 새 주소(/) 어디서든 이 게임 폴더만
const keep = async (req, res) => { if (res && res.ok) try { const copy = res.clone(); await (await caches.open(BOX)).put(req, copy); } catch { /* 저장 공간이 모자라도 게임은 돌아간다 */ } return res; };
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then(a => Promise.all(a.filter(k => k.startsWith('ssak-pixel-') && k !== BOX).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || !mine(u)) return;
  e.respondWith((async () => {
    const old = await caches.match(e.request); if (old && u.searchParams.has('v')) return old;
    const net = fetch(e.request).then(r => keep(e.request, r)); if (!old) return net;
    net.catch(() => {}); return Promise.race([net.then(r => (r.ok ? r : old), () => old), new Promise(ok => setTimeout(() => ok(old), 3000))]);
  })());
});
// 화면이 다 뜨면 지금 쓰는 파일 목록을 받아 빠진 것은 채우고, 지난 버전 파일은 지운다
self.addEventListener('message', (e) => e.waitUntil((async () => {
  const want = new Set(e.data.filter(u => mine(new URL(u)))), box = await caches.open(BOX);
  await Promise.all([...want].map(async u => { if (!await box.match(u)) await fetch(u).then(r => keep(u, r)).catch(() => {}); }));
  for (const k of await box.keys()) if (new URL(k.url).searchParams.has('v') && !want.has(k.url)) await box.delete(k);
  e.source?.postMessage('saved');
})()));

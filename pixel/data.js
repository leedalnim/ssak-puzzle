// 게임 데이터와 저장 — 본편과 섞이지 않게 따로 저장한다.
import { ROOM } from './room.js?v=93';
export const TEST = /[?&]try\b/.test(globalThis.location?.search || '');   // ?try: 다 깬 기록으로 시작하는 시험용. 진짜 기록은 건드리지 않는다
const KEY = TEST ? 'ssak_pixel_try' : 'ssak_pixel_v1';
const FRESH = { cleared: 0, stars: {}, pieces: {}, coins: 0, own: ['bun', 'check'], hair: 'bun', wear: 'check', plain: 'check', acc: {}, room: {}, roomSeen: 0, saw: null, bag: { undo: 3, hint: 2, skip: 0 }, trophies: [], seen: 0, news: [], shine: [], miss: {}, tip: 0, paid: [], day: '', days: 0, twice: 0, mute: false, music: true, mvol: 3, svol: 3, bonus: {}, fast: 0, run: 0, best: 0, last: 0, at: 0, on: -1, hard: {}, hardSaw: [], knew: [] };
if (TEST) Object.assign(FRESH, { cleared: 200, coins: 500, twice: 1, tip: 1, stars: Object.fromEntries([...Array(200)].map((_, i) => [i + 1, 3])) });
const fresh = () => JSON.parse(JSON.stringify(FRESH));
/** 이름이 바뀐 물건: 포니테일은 빡빡이가 되었다 */
const renew = (o) => { if (o) { if (o.bag && (o.bag.time >= 0 || !(o.bag.undo >= 0))) { o.bag.undo = (o.bag.undo ?? 3) + (o.bag.time || 0) * 3; delete o.bag.time; }   // 없어진 시간 아이템은 하나에 '한 칸 뒤로' 3번으로
  if (o.hair === 'pony') o.hair = 'bald'; if (Array.isArray(o.own)) o.own = o.own.map(k => (k === 'pony' ? 'bald' : k)); } return o; };
const read = (k) => { try { return renew(JSON.parse(localStorage.getItem(k))); } catch { return null; } };
export const save = Object.assign(fresh(), read(KEY) || read(KEY + '_backup') || {});
/** 빨간 알림: 탭마다 몇 판까지 닦았을 때 보았는지 적어 둔다. 그 뒤에 열린 물건이 새 물건이다. 옛 기록은 이미 본 것으로 친다 */
const sawNow = (r) => ({ shop: r.cleared, room: r.roomSeen, cup: r.trophies.length });
if (!save.saw) save.saw = sawNow(save);
export const sawOf = (k) => save.saw[k] ?? save.saw[k.startsWith('r_') ? 'room' : 'shop'] ?? 0;
export const isNew = (o, k, from = sawOf(k)) => { if (o.star >= 0) return save.shine.includes(o.k); const n = o.need || ((o.gift ?? o.open ?? -1) + 1) * 20; return n > from && n <= save.cleared; };
/** 기기에 저장한다. 저장이 막힌 환경에서도 플레이는 되고, 설정 화면이 그 사실을 알려준다 */
export let saved = true;
export const store = () => { save.at = Date.now(); try { localStorage.setItem(KEY, JSON.stringify(save)); saved = true; } catch { saved = false; } };
/** 다른 창(또는 홈 화면 앱)에서 더 나중에 저장했으면 그 기록을 가져온다. 안 그러면 옛 창이 새 기록을 덮어쓴다 */
export const catchUp = () => { const r = read(KEY); if (!r || !(r.at > save.at)) return false; Object.assign(save, fresh(), r); if (!save.saw) save.saw = sawNow(save); return true; };
/** 지난번 기록을 하나 더 남겨 둔다 — 원본이 깨졌을 때 쓴다 */
export const backup = () => { try { if (read(KEY)) localStorage.setItem(KEY + '_backup', localStorage.getItem(KEY)); } catch { /* 위와 같다 */ } };

// 기록 옮기기 — 'SSAK1.' 로 시작하는 한 줄 글자
export const pack = () => 'SSAK1.' + btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(save))));
/** 글자를 기록으로 되돌린다. 모르는 값은 버리고, 기록이 아니면 null */
export function unpack(text) {
  try {
    const m = /SSAK1\.([A-Za-z0-9+/=\s]+)/.exec(text), o = renew(JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1].replace(/\s/g, '')), c => c.charCodeAt(0))))), r = fresh();
    const int = (v, max = 1e6) => Math.max(0, Math.min(max, Math.floor(Number(v)) || 0)), nums = (v, ok, max) => Object.fromEntries(Object.entries(v || {}).filter(([k]) => ok(k)).map(([k, n]) => [k, int(n, max)]));
    const stage = (k) => +k >= 1 && +k <= PLACE.length * 20;
    r.cleared = int(o.cleared, PLACE.length * 20); r.stars = nums(o.stars, stage, 3); r.bonus = nums(o.bonus, stage, 1); r.pieces = nums(o.pieces, k => ITEMS.some(i => i.name === k), 99); r.bag = { ...r.bag, ...nums(o.bag, k => k in r.bag, 999) };
    for (const k of ['coins', 'seen', 'fast', 'run', 'best', 'last', 'roomSeen']) r[k] = int(o[k]);
    r.own = [...new Set([...r.own, ...(o.own || []).filter(k => [...HAIR, ...WEAR, ...ACC, ...ROOM].some(q => q.k === k))])]; r.trophies = [...new Set((o.trophies || []).filter(i => GOAL[i]))]; r.saw = o.saw ? nums(o.saw, k => /^(r_)?[a-z]{2,6}$/.test(k), 999) : sawNow(r);
    r.shine = r.own.filter(k => Array.isArray(o.shine) && o.shine.includes(k)); r.news = [...new Set((Array.isArray(o.news) ? o.news : []).filter(k => ITEMS.some(i => i.name === k)))];
    r.paid = [...new Set((Array.isArray(o.paid) ? o.paid : []).filter(k => ITEMS.some(i => i.name === k) || PLACE.some(p => p.name === k)))]; r.tip = o.tip ? 1 : 0; r.day = /^\d{4}-\d\d-\d\d$/.test(o.day) ? o.day : ''; r.days = int(o.days); r.twice = o.twice ? 1 : 0; for (const [k, v] of Object.entries(o.miss || {})) if (stage(k) && +k <= r.cleared && Array.isArray(v)) { const a = [...new Set(v)].filter(n => ITEMS.some(i => i.name === n)).slice(0, 3); if (a.length) r.miss[k] = a; }
    if (r.own.includes(o.hair) && HAIR.some(q => q.k === o.hair)) r.hair = o.hair; for (const k of ['wear', 'plain']) if (r.own.includes(o[k]) && WEAR.some(q => q.k === o[k])) r[k] = o[k];
    r.hard = nums(o.hard, k => { const [a, n] = k.split('-').map(Number); return HARD[a] && n >= 1 && n <= HARD[a] && r.cleared >= a * 20 + 20; }, 3); r.on = o.on === 0 || HARD[o.on] ? +o.on : -1; r.hardSaw = Object.keys(HARD).map(Number).filter(a => Array.isArray(o.hardSaw) && o.hardSaw.includes(a)); r.knew = ['foam', 'cat', 'cat2', 'rub', 'rub2'].filter(k => Array.isArray(o.knew) && o.knew.includes(k));
    for (const a of ACC) if (r.own.includes(a.k) && o.acc?.[a.at] === a.k) r.acc[a.at] = a.k;
    for (const a of ROOM) if (r.own.includes(a.k) && o.room?.[a.at] === a.k) r.room[a.at] = a.k;
    r.mute = !!o.mute; r.music = o.music !== false; for (const k of ['mvol', 'svol']) r[k] = [1, 2, 3, 4, 5].includes(o[k]) ? o[k] : 3; return r;
  } catch { return null; }
}
export const restore = (r) => { backup(); Object.assign(save, r); store(); };

/** 보너스 판: 장소 번호 → 판 수. 그 장소의 20판을 다 깨면 열린다. 별은 save.hard['장소-판'] 에 따로 적어 별 선물과 섞이지 않는다 */
export const HARD = { 2: 20, 4: 20, 6: 20, 7: 20, 8: 20, 9: 20 };
export const hardOpen = (a) => !!HARD[a] && save.cleared >= a * 20 + 20, hardDone = (a) => { let n = 0; while (n < HARD[a] && save.hard[`${a}-${n + 1}`]) n++; return n; };
// 장소: 20판씩. x 는 그림 파일 이름 뒤에 붙는 말, gift 는 끝까지 닦으면 받는 옷
export const PLACE = [
  { name: '자취방', x: '', wall: '#f6e2ba', frame: ['#c98650', '#eab277', '#8a5630'], song: 'room', gift: 'bear' },
  { name: '편의점', x: '_store', wall: '#eef0d8', frame: ['#5c9f82', '#8fcaae', '#3d7560'], song: 'store', gift: 'tux', who: '편의점 사장님', theme: '첫 아르바이트', intro: '깨끗해진 방을 보니\n문득 나가고 싶어졌어요.\n집 앞 편의점에서 일을 시작해요!',
    say: ['오늘도 수고했어요!', '완벽한 청소예요!', '역시 우리 알바생 최고!', '바닥에 내 얼굴이 비치네!', '삼각김밥 하나 먹고 해요.', '손님이 가게 옮긴 줄 알았대요.', '벌써 다 했어요? 빠르다!'] },
  { name: '카페', x: '_cafe', wall: '#f1e3cc', frame: ['#7a4a30', '#a86f48', '#54301f'], song: 'cafe', gift: 'barista', who: '카페 사장님', theme: '커피 향 나는 곳', intro: '편의점 사장님이 친구네\n카페에 소개해 줬어요.\n흘린 커피부터 닦아 볼까요?',
    say: ['커피 한 잔 내려줄게요.', '바닥에서 윤이 나네요!', '덕분에 단골이 늘었어요.', '오늘은 케이크도 가져가요.', '쉬엄쉬엄 해요, 고마워요.', '손끝이 참 야무지네요.', '표정이 많이 밝아졌어요.'] },
  { name: '빵집', x: '_bakery', wall: '#fbe3cf', frame: ['#d98a70', '#f2b498', '#a85c48'], song: 'bakery', gift: 'baker', who: '빵집 사장님', theme: '갓 구운 아침', intro: '새벽부터 문을 여는 빵집이에요.\n이제 아침 일찍 일어나는 것도\n힘들지 않아요!',
    say: ['갓 구운 빵 하나 받아요!', '밀가루가 싹 사라졌네!', '새벽부터 고생했어요.', '바닥이 빵보다 반짝여요.', '내일도 꼭 와줘요!', '이 정도면 청소 장인!', '우리 가게 보물이에요.'] },
  { name: '목욕탕', x: '_bath', wall: '#e4f1f2', frame: ['#5f9fc4', '#9accdf', '#3f7ba4'], song: 'bath', gift: 'jjim', who: '목욕탕 사장님', theme: '김이 모락모락', intro: '빵집 사장님이 다니는\n동네 목욕탕이에요.\n묵은 물때까지 싹 밀어 볼까요?',
    say: ['바나나우유 하나 마시고 가요!', '타일에서 뽀득뽀득 소리가 나네!', '묵은 때가 쏙 빠졌어요.', '뜨끈한 물에 발 좀 담가요.', '삶은 달걀 하나 까 줄게요.', '물때 하나 없네, 대단해요!', '어깨가 한결 가벼워 보여요.'] },
  { name: 'PC방', x: '_pc', wall: '#e2d8f2', frame: ['#7464a4', '#a898d0', '#544880'], song: 'pc', gift: 'gamer', who: 'PC방 사장님', theme: '한 판만 더!', intro: '밤새 불이 켜진 PC방이에요.\n과자 부스러기와 라면 국물이\n기다리고 있어요!',
    say: ['오늘 청소 1등은 우리 알바님!', '키보드 밑까지 깨끗하네요.', '라면 하나 끓여 줄까요?', '손님들이 자리가 좋대요.', '청소 실력이 만렙이에요!', '한 시간 서비스로 드릴게요.', '이제 뭐든 이길 것 같죠?'] },
  { name: '꽃집', x: '_flower', wall: '#e6f2dc', frame: ['#d8688c', '#f4a0b8', '#a84468'], song: 'flower', gift: 'florist', who: '꽃집 사장님', theme: '봄이 온 골목', intro: 'PC방을 나서니 아침이에요.\n골목 끝에서 꽃향기가 나요.\n떨어진 흙과 꽃잎을 쓸어 볼까요?',
    say: ['오늘 꽃은 당신을 닮았네요.', '흙 한 톨 없이 말끔해요!', '꽃들도 기분이 좋은가 봐요.', '튤립 한 송이 가져가요.', '향기가 더 진해진 것 같아요.', '손님들이 꽃길 같대요!', '처음보다 활짝 폈네요, 당신.'] },
  { name: '세탁소', x: '_laundry', wall: '#fdf0c0', frame: ['#3fa79b', '#84d4c8', '#2c7c74'], song: 'laundry', gift: 'washer', who: '세탁소 사장님', theme: '보송보송한 오후', intro: '꽃집 앞치마를 맡기러 왔다가\n일손이 모자란 걸 봤어요.\n넘친 거품부터 닦아 볼까요?',
    say: ['보송보송, 새것 같아요!', '바닥까지 다림질한 줄 알았네!', '양말 한 짝도 찾아 줬군요!', '햇볕 냄새가 나는 것 같아요.', '얼룩은 우리의 적이죠!', '빨래처럼 마음도 개운하죠?', '이 동네가 다 반짝여요.'] },
  { name: '문구점', x: '_stationery', wall: '#fffcf2', frame: ['#f0b040', '#ffdc88', '#b87c24'], song: 'stationery', gift: 'artist', who: '문구점 사장님', theme: '학교 앞 보물 가게', intro: '학교 끝나는 종이 울렸어요.\n문구점이 금세 북적북적해요.\n지우개 가루부터 쓸어 볼까요?',
    say: ['참 잘했어요 도장 꾹!', '바닥이 새 공책 같네!', '지우개 가루가 싹 사라졌어.', '뽑기 한 번 하고 갈래?', '어릴 때 꿈이 뭐였니?', '오늘 일기에 꼭 써야겠다!', '너는 뭐든 그릴 수 있단다.'] },
  { name: '동물병원', x: '_vet', wall: '#d4eaf8', frame: ['#f08c74', '#ffc0a8', '#b85c4c'], song: 'vet', gift: 'doctor', who: '수의사 선생님', theme: '작은 친구들의 하루', intro: '고양이 건강 검진 날이에요.\n대기실에 털이 폴폴 날려요.\n작은 친구들을 위해 닦아 볼까요?',
    say: ['다들 편안해졌어요. 고마워요!', '코가 간질거리지 않네요!', '강아지가 꼬리를 흔들어요.', '고양이도 아주 건강해요.', '무서워하던 친구도 잠들었어요.', '따뜻한 손을 가졌네요.', '돌보는 법을 이미 아시네요.'] }];
/** 별 선물이 나오는 곳의 이름. 99번은 '온 동네' — 모든 장소의 별을 합쳐서 센다 */
export const ALL = 99, starFrom = (o) => (o.star === ALL ? '온 동네' : PLACE[o.star].name);
export const areaOf = (id) => Math.min(PLACE.length - 1, Math.floor((id - 1) / 20));
export const placeOf = (id) => `${PLACE[areaOf(id)].name} ${(id - 1) % 20 + 1}판`;

export const HAIR = [
  { k: 'bun', name: '똥머리', price: 0 }, { k: 'bob', name: '단발', price: 40 }, { k: 'twin', name: '양갈래', price: 60 },
  { k: 'long', name: '긴 생머리', price: 70 }, { k: 'cap', name: '알바 모자', price: 90 },
  { k: 'mint', name: '민트 양갈래', price: 100 }, { k: 'rose', name: '장미 단발', price: 100 },
  { k: 'bald', name: '빡빡이', price: 90 }, { k: 'puff', name: '라벤더 만두머리', price: 120 },
  { k: 'tail', name: '리본 포니테일', price: 110 }, { k: 'braid', name: '땋은 머리', price: 120 }, { k: 'curl', name: '뽀글머리', price: 130 },
  { k: 'bowl', name: '바가지머리', price: 110 }, { k: 'apple', name: '풋사과머리', price: 130 }, { k: 'wave', name: '하늘 웨이브', price: 150 }];
export const WEAR = [
  { k: 'check', name: '초록 체크 잠옷', price: 0 }, { k: 'stripe', name: '하늘 줄무늬', price: 50 }, { k: 'dot', name: '살구 물방울', price: 50 },
  { k: 'pink', name: '분홍 운동복', price: 60 }, { k: 'star', name: '보라 별 잠옷', price: 70 }, { k: 'overall', name: '멜빵바지', price: 100 }, { k: 'uniform', name: '편의점 유니폼', price: 120 }, { k: 'seed', name: '딸기 잠옷', price: 80 }, { k: 'sailor', name: '세일러복', price: 130 },
  // 머리까지 한 벌인 옷. set: doll 인형옷 / job 직업옷. gift 는 사는 게 아니라 그 장소를 끝내면 받는다
  { k: 'bear', name: '곰 인형옷', set: 'doll', gift: 0 }, { k: 'bunny', name: '토끼 인형옷', set: 'doll', price: 150 }, { k: 'frog', name: '개구리 인형옷', set: 'doll', price: 150 }, { k: 'dino', name: '공룡 인형옷', set: 'doll', price: 180 }, { k: 'chick', name: '병아리 인형옷', set: 'doll', price: 170 }, { k: 'tux', name: '턱시도 고양이', set: 'doll', gift: 1 },
  { k: 'barista', name: '바리스타', set: 'job', gift: 2 }, { k: 'baker', name: '제빵사', set: 'job', gift: 3 }, { k: 'fire', name: '소방관', set: 'job', price: 160 }, { k: 'farmer', name: '농부', set: 'job', price: 150 }, { k: 'police', name: '경찰관', set: 'job', price: 190 }, { k: 'wizard', name: '마법사', set: 'job', price: 200 }, { k: 'astro', name: '우주비행사', set: 'job', price: 240 },
  { k: 'jjim', name: '양머리 찜질복', set: 'job', gift: 4 }, { k: 'gamer', name: '프로게이머', set: 'job', gift: 5 }, { k: 'post', name: '집배원', set: 'job', price: 170 }, { k: 'florist', name: '플로리스트', set: 'job', gift: 6 }, { k: 'washer', name: '세탁 달인', set: 'job', gift: 7 }, { k: 'sleuth', name: '탐정', set: 'job', price: 180 }, { k: 'artist', name: '꼬마 화가', set: 'job', gift: 8 }, { k: 'doctor', name: '수의사', set: 'job', gift: 9 },
  // star: 그 장소의 별 60개를 모두 모으면 고양이 모자와 함께 받는다
  { k: 'dream', name: '별빛 잠옷', set: 'star', star: 0 }, { k: 'onigiri', name: '삼각김밥', set: 'star', star: 1 }, { k: 'parfait', name: '체리 파르페', set: 'star', star: 2 }, { k: 'cake', name: '딸기 케이크', set: 'star', star: 3 }, { k: 'duckie', name: '고무 오리', set: 'star', star: 4 }, { k: 'hero', name: '픽셀 용사', set: 'star', star: 5 }, { k: 'tulip', name: '튤립 요정', set: 'star', star: 6 }, { k: 'bubble', name: '비누 방울', set: 'star', star: 7 }, { k: 'pencil', name: '노란 연필', set: 'star', star: 8 }, { k: 'panda', name: '아기 판다', set: 'star', star: 9 }, { k: 'king', name: '청소왕', set: 'star', star: 99, sum: 480 }, { k: 'comet', name: '별똥별', set: 'star', star: 99, sum: 600 }];
/** 악세서리. at 은 착용하는 자리 — 자리마다 하나씩 */
export const ACC = [
  // 손에 든 청소 도구. 처음은 분홍 밀대(값 0, 저장에는 비워 둔다)
  { k: 'moppink', at: 'mop', name: '분홍 밀대', price: 0 }, { k: 'mopsky', at: 'mop', name: '하늘 밀대', price: 50 }, { k: 'broom', at: 'mop', name: '싸리 빗자루', price: 80 }, { k: 'mopberry', at: 'mop', name: '딸기 밀대', price: 70 }, { k: 'duster', at: 'mop', name: '무지개 먼지떨이', price: 130, need: 43 }, { k: 'mopstr', at: 'mop', name: '마대자루', price: 90, need: 10 }, { k: 'vacuum', at: 'mop', name: '무선 청소기', price: 150, need: 32 }, { k: 'witch', at: 'mop', name: '마법 빗자루', price: 180, need: 65 }, { k: 'mopgold', at: 'mop', name: '황금 밀대', price: 250, need: 108 },
  { k: 'glasses', at: 'face', name: '둥근 안경', price: 60 }, { k: 'shades', at: 'face', name: '선글라스', price: 80 },
  { k: 'bow', at: 'head', name: '빨강 리본', price: 40 }, { k: 'flower', at: 'head', name: '데이지 핀', price: 40 }, { k: 'phones', at: 'head', name: '분홍 헤드폰', price: 100 },
  { k: 'scarf', at: 'neck', name: '줄무늬 목도리', price: 70 }, { k: 'bag', at: 'body', name: '크로스백', price: 90 }, { k: 'wings', at: 'body', name: '천사 날개', price: 150 }, { k: 'starpin', at: 'head', name: '별 머리핀', price: 50 },
  { k: 'bell', at: 'cat', name: '방울 목걸이', price: 60 }, { k: 'tie', at: 'cat', name: '나비넥타이', price: 60 },
  // 고양이 털색. 처음은 턱시도(값 0, 저장에는 비워 둔다)
  { k: 'tuxedo', at: 'catfur', name: '턱시도', price: 0 }, { k: 'fur_cream', at: 'catfur', name: '크림 줄무늬', price: 150 }, { k: 'fur_mack', at: 'catfur', name: '갈색 고등어', price: 150 }, { k: 'fur_ochre', at: 'catfur', name: '황토 고등어', price: 150 }, { k: 'fur_calico', at: 'catfur', name: '삼색이', price: 150 }, { k: 'fur_gray', at: 'catfur', name: '푸른 회색', price: 150 },
  // 고양이 것: 머리·얼굴·목에 하나씩. open 은 그 장소 20판을 모두 깨야 살 수 있다
  { k: 'cscarf', at: 'cat', name: '빨강 스카프', price: 50 }, { k: 'cmuff', at: 'cat', name: '꿀벌 목도리', price: 80 }, { k: 'cpearl', at: 'cat', name: '진주 목걸이', price: 120 }, { k: 'cfish', at: 'cat', name: '생선 목걸이', price: 70, open: 0 },
  { k: 'csprout', at: 'cathat', name: '새싹 핀', price: 30 }, { k: 'cribbon', at: 'cathat', name: '분홍 리본', price: 40 }, { k: 'cparty', at: 'cathat', name: '고깔모자', price: 60 }, { k: 'cflower', at: 'cathat', name: '꽃 화관', price: 70 },
  { k: 'cstraw', at: 'cathat', name: '밀짚모자', price: 80 }, { k: 'csanta', at: 'cathat', name: '산타 모자', price: 100 }, { k: 'ccrown', at: 'cathat', name: '왕관', price: 200 },
  { k: 'calba', at: 'cathat', name: '알바 모자', price: 90, open: 1 }, { k: 'cberet', at: 'cathat', name: '화가 베레모', price: 100, open: 2 }, { k: 'cbread', at: 'cathat', name: '식빵 모자', price: 110, open: 3 }, { k: 'cjjim', at: 'cathat', name: '양머리 수건', price: 120, open: 4 }, { k: 'chead', at: 'cathat', name: '게임 헤드셋', price: 130, open: 5 },
  { k: 'cnight', at: 'cathat', name: '별빛 잠모자', star: 0 }, { k: 'conigiri', at: 'cathat', name: '삼각김밥 모자', star: 1 }, { k: 'cparfait', at: 'cathat', name: '파르페 모자', star: 2 }, { k: 'ccake', at: 'cathat', name: '케이크 모자', star: 3 }, { k: 'cduck', at: 'cathat', name: '오리 모자', star: 4 }, { k: 'chero', at: 'cathat', name: '용사 투구', star: 5 }, { k: 'ctulip', at: 'cathat', name: '튤립 모자', star: 6 }, { k: 'cbubble', at: 'cathat', name: '거품 모자', star: 7 }, { k: 'cpencil', at: 'cathat', name: '연필 모자', star: 8 }, { k: 'ccone', at: 'cathat', name: '넥카라', star: 9 }, { k: 'cking', at: 'cathat', name: '왕별 모자', star: 99, sum: 480 }, { k: 'ccomet', at: 'cathat', name: '별똥별 모자', star: 99, sum: 600 },
  { k: 'cglass', at: 'catface', name: '빨강 안경', price: 60 }, { k: 'cshade', at: 'catface', name: '선글라스', price: 80 }, { k: 'cheart', at: 'catface', name: '하트 안경', price: 100 }];
export const isCat = (at) => at.startsWith('cat');
/** 아직 잠긴 물건이면 어느 장소를 끝내야 하는지(번호), 아니면 -1 */
/** 판을 더 닦아야 들어오는 물건이면 몇 판째인지, 아니면 0 */
export const waitOf = (o) => (o.need > save.cleared && !save.own.includes(o.k) ? o.need : 0);
export const lockOf = (o) => { if (o.star >= 0) return save.own.includes(o.k) ? -1 : o.star; const n = o.gift ?? o.open ?? -1; return n >= 0 && !save.own.includes(o.k) && save.cleared < (n + 1) * 20 ? n : -1; };
/** 지금 옷에서 보이는 자리인가. 모자까지 한 벌인 옷은 머리를, 우주 헬멧은 얼굴과 목도 가린다 */
export const seen = (at, wear) => isCat(at) || at === 'body' || at === 'mop' || (at === 'head' ? !suit(wear) : wear !== 'astro');
export const suit = (k) => !!WEAR.find(w => w.k === k)?.set;
export const TOOL = [
  { k: 'undo', n: 3, name: '한 칸 뒤로', price: 15, desc: '한 번 사면 3번! 별도 안 깎인다냥.' }, { k: 'hint', n: 1, name: '길 힌트', price: 15, desc: '다음 네 걸음을 알려준다냥.' },
  { k: 'skip', n: 1, name: '건너뛰기', price: 60, desc: '막힌 판을 그냥 넘어간다냥.' }];
export const ITEMS = [
  ['구겨진 잠옷', '며칠째 입고 자던 잠옷이다냥.\n이제 자주 빨아 입는다냥!'], ['머그컵', '싱크대에 쌓여 있던 컵이다냥.\n씻어 두니 커피가 당긴다냥.'], ['티슈 상자', '손 닿는 자리에 두었다냥.\n이제 바로 닦을 수 있다냥.'],
  ['노란 고무장갑', '찌든 얼룩과 맞설 첫 장비다냥.\n뭐든 덤벼 보라냥!'], ['분무기', '칙 한 번이면 굳은 얼룩도\n말랑해진다냥.'], ['쿠션', '앉을 자리가 생겼다냥.\n여기는 내 자리다냥.'],
  ['탁상 램프', '밤에도 방이 환해졌다냥.\n책을 읽기 딱 좋다냥.'], ['작은 화분', '창가에 두었다냥. 나 말고\n살아 있는 게 또 생겼다냥.'], ['물뿌리개', '아침마다 물을 준다냥.\n일어날 이유가 생겼다냥.'],
  ['장바구니', '현관에 걸어 두었다냥.\n장 보러 나갈 일만 남았다냥.'], ['새 운동화', '드디어 신발을 꺼냈다냥.\n문밖까지 딱 한 걸음이다냥!'],
  ['삼각김밥', '참치마요 맛이다냥.\n참치는 내 거다냥!', 2], ['바나나우유', '일 끝나고 마시는 한 병,\n이 맛에 일한다냥.', 2], ['컵라면', '3분을 못 기다려서\n늘 꼬들꼬들하다냥.', 3], ['캔커피', '따뜻한 캔을 쥐면\n손이 녹는다냥.', 3],
  ['아이스크림', '여름 밤에는 이거다냥.\n한 입만 달라냥!', 4], ['초콜릿', '힘들 때 한 조각씩\n꺼내 먹는다냥.', 4], ['접이식 우산', '누가 두고 갔다냥. 비 오는 날\n찾으러 올 거다냥.', 5], ['바코드 스캐너', '삑! 소리가 재밌다냥.\n나도 찍어보라냥.', 5],
  ['라떼 한 잔', '거품 위에 고양이를\n그려 달라냥.', 2], ['원두', '고소한 냄새가 난다냥.\n먹는 건 아니다냥.', 2], ['와플', '바삭한 네모 칸마다\n꿀이 고여 있다냥.', 3], ['조각 케이크', '딸기는 맨 나중에\n먹는 거다냥.', 3],
  ['읽다 만 책', '책갈피가 끼워져 있다냥.\n뒷이야기가 궁금하다냥.', 4], ['헤드폰', '좋아하는 노래를 들으면\n걸레질이 춤이 된다냥.', 4], ['레코드판', '지직거리는 소리가\n따뜻하게 들린다냥.', 5], ['단골 쿠폰', '도장을 다 모았다냥!\n이제 여기 단골이다냥.', 5],
  ['식빵', '나도 이 자세 잘한다냥.\n식빵 굽는 중이다냥.', 2], ['크루아상', '겹겹이 바삭하다냥.\n부스러기는 네가 닦으라냥.', 2], ['도넛', '가운데 구멍으로\n세상을 봐라냥.', 3], ['바게트', '길어서 칼싸움하기\n딱 좋다냥.', 3],
  ['생일 케이크', '누구 생일이냐냥?\n오늘부터 네 새 생일이다냥.', 4], ['밀대', '반죽을 미는 거다냥.\n바닥 미는 거 아니다냥!', 4], ['오븐 장갑', '뜨거운 것도 척척이다냥.\n고무장갑의 친구다냥.', 5], ['거품기', '휘휘 저으면 구름이 된다냥.\n네 하루도 폭신하길 바란다냥.', 5],
  ['때수건', '까끌까끌한 초록 장갑이다냥.\n내 등은 살살 밀라냥!', 2], ['고무 오리', '물에 둥둥 뜬다냥.\n오리는 물이 안 무섭나냥?', 2], ['바가지', '물을 퍼서 촤악!\n나한테는 뿌리지 말라냥.', 3], ['삶은 달걀', '이마로 톡 깨서 먹는다냥.\n네 이마로 깨라냥.', 3],
  ['식혜', '살얼음이 동동 떠 있다냥.\n땀 뺀 뒤에 최고다냥.', 4], ['양머리 수건', '돌돌 말면 양이 된다냥.\n나도 하나 만들어 달라냥.', 4], ['목욕 의자', '앉으면 딱 맞는 높이다냥.\n나한테는 침대다냥.', 5], ['샴푸', '꽃향기가 폴폴 난다냥.\n고양이는 혼자 씻는다냥!', 5],
  ['게임 패드', '버튼이 말랑말랑하다냥.\n2인용이면 나도 시켜 달라냥.', 2], ['콜라', '톡톡 쏘는 맛이다냥.\n코가 간질간질하다냥.', 2], ['핫도그', '설탕은 꼭 묻혀야\n한다냥.', 3], ['감자튀김', '하나만 먹으려 했는데\n벌써 다 없어졌다냥.', 3],
  ['무선 마우스', '쥐라고 해서 왔는데\n먹는 게 아니다냥.', 4], ['키보드', '따뜻해서 올라앉기\n딱 좋다냥. ㅁㄴㅇㄹ', 4], ['회원 카드', '첫 단골 카드다냥.\n이름이 멋지게 적혀 있다냥.', 5], ['우승 컵', '동네 대회에서 1등이다냥!\n방에만 있던 네가 말이다냥.', 5],
  ['튤립', '봄이 왔다는 증거다냥.\n먹으면 안 된다냥!', 2], ['씨앗 봉투', '심으면 뭐가 나올까냥?\n기다리는 것도 재밌다냥.', 2], ['해바라기', '해만 따라다닌다냥.\n나는 햇볕만 따라다닌다냥.', 3], ['꼬마 선인장', '뾰족하지만 꽃도 핀다냥.\n발로 만지면 안 된다냥!', 3],
  ['모종삽', '땅 파기는 나도 잘한다냥.\n화장실에서 매일 한다냥.', 4], ['분홍 리본', '묶으면 다 선물이 된다냥.\n나한테도 묶어 달라냥.', 4], ['꽃다발', '누구 줄 거냥?\n너한테 주는 거면 좋겠다냥.', 5], ['꿀단지', '벌들이 맡기고 갔다냥.\n한 숟갈만 먹자냥!', 5],
  ['짝 잃은 양말', '한 짝은 늘 사라진다냥.\n…나는 모르는 일이다냥.', 2], ['빨래집게', '꼬리는 집지 말라냥!\n빨래만 집는 거다냥.', 2], ['세제', '한 컵만 넣는 거다냥.\n많이 넣으면 거품 바다다냥.', 3], ['옷걸이', '새 옷이 자꾸 생기니\n이게 모자란다냥.', 3],
  ['다리미', '구겨진 하루도 쫙 펴진다냥.\n뜨거우니 조심하라냥.', 4], ['빨래 바구니', '갓 말린 빨래 위가\n세상에서 제일 따뜻하다냥.', 4], ['실과 바늘', '터진 곳은 꿰매면 된다냥.\n마음도 그렇다냥.', 5], ['동전 지갑', '주머니마다 나온 동전이다냥.\n주인을 찾아 주자냥!', 5],
  ['연필', '사각사각 소리가 좋다냥.\n뒤쪽은 깨물지 말라냥.', 2], ['지우개', '틀려도 괜찮다냥.\n지우고 다시 쓰면 된다냥.', 2], ['색종이', '접으면 학도 되고\n고양이도 된다냥.', 3], ['스티커', '아끼다가 못 붙인다냥.\n오늘 바로 붙이라냥!', 3],
  ['딱풀', '붙여 두면 안 떨어진다냥.\n우리 사이 같다냥.', 4], ['안전 가위', '끝이 둥글어서 안전하다냥.\n내 수염은 자르지 말라냥!', 4], ['크레파스', '하늘은 무슨 색이냐냥?\n마음대로 칠하라냥.', 5], ['일기장', '오늘은 뭐라고 쓸 거냥?\n내 얘기도 꼭 쓰라냥.', 5],
  ['뼈다귀', '강아지들 보물이다냥.\n나는 관심 없다냥. …정말이다냥.', 2], ['털 뭉치', '빗질 한 번에 이만큼이다냥.\n고양이 한 마리 더 나온다냥.', 2], ['밥그릇', '비어 있으면 큰일이다냥!\n바닥이 보여도 큰일이다냥.', 3], ['털빗', '턱 밑을 빗어 주면\n골골 소리가 난다냥.', 3],
  ['청진기', '콩닥콩닥 들리냥?\n네가 와서 그렇다냥.', 4], ['반창고', '아픈 데는 붙이고\n호 불어 주면 낫는다냥.', 4], ['참치 캔', '따는 소리는 옆 동네에서도\n들을 수 있다냥.', 5], ['넥카라', '쓰면 벽에 자꾸 부딪힌다냥.\n그래도 잘 참았다냥!', 5]
].map(([name, desc, need = 1], i) => ({ name, desc, i, need, area: i < 11 ? 0 : 1 + Math.floor((i - 11) / 8) }));
export const GOAL = [
  ['첫걸음', '1판 깨기', 1, 'c'], ['반짝 청소', '5판 깨기', 5, 'c'], ['깔끔한 하루', '10판 깨기', 10, 'c'], ['청소 달인', '자취방 20판 모두 깨기', 20, 'c'],
  ['완벽한 방', '별 3개로 10판 깨기', 10, 's'], ['멋쟁이', '헤어·옷 5개 모으기', 5, 'o'], ['수집가', '물건 11개 완성', 11, 'i'],
  ['번개 청소', '10초 안에 한 판 깨기', 1, 'f'], ['거침없이', '막히지 않고 5판 연속 깨기', 5, 'r'], ['우수 알바생', '편의점 20판 모두 깨기', 40, 'c'], ['커피 향기', '카페 20판 모두 깨기', 60, 'c'],
  ['아침형 인간', '빵집 20판 모두 깨기', 80, 'c'], ['변신의 귀재', '인형옷·직업옷 5벌 모으기', 5, 'd'], ['별 부자', '별 3개로 40판 깨기', 40, 's'], ['물건 박사', '물건 35개 완성', 35, 'i'],
  ['뽀득뽀득', '목욕탕 20판 모두 깨기', 100, 'c'], ['만렙 청소부', 'PC방 20판 모두 깨기', 120, 'c'], ['우리 동네 박물관', '물건 51개 완성', 51, 'i'],
  ['꽃길만 걷자', '꽃집 20판 모두 깨기', 140, 'c'], ['보송보송', '세탁소 20판 모두 깨기', 160, 'c'], ['온 동네 보물창고', '물건 67개 완성', 67, 'i'],
  ['참 잘했어요', '문구점 20판 모두 깨기', 180, 'c'], ['다정한 손길', '동물병원 20판 모두 깨기', 200, 'c'], ['수집의 신', '물건 83개 모두 완성', 83, 'i']].map(([name, how, goal, t], i) => ({ name, how, goal, t, i, prize: 20 }));

export const have = (it) => Math.min(it.need, save.pieces[it.name] || 0);
export const full = (it) => have(it) >= it.need;
/** 놓친 조각은 고양이가 그 판에 숨겨 둔다(save.miss: 판 → 이름들). 다른 판에 또 나오지 않게 남은 수에서 뺀다 */
export const hidden = (it) => Object.keys(save.miss).filter(id => save.miss[id].includes(it.name)).map(Number);
export const lack = (it) => Math.max(0, it.need - have(it) - hidden(it).length);
export const short = (area) => ITEMS.reduce((s, it) => s + (it.area === area ? lack(it) : 0), 0);
/** 판을 깼을 때: 주운 것은 갖고, 놓친 것은 그 판에 남긴다 */
export function settle(id, got, lost) { got.forEach(give); if (lost.length) save.miss[id] = lost; else delete save.miss[id]; }
export const progress = (g) => Math.min(g.goal, { c: () => save.cleared, s: () => Object.values(save.stars).filter(v => v === 3).length, o: () => save.own.filter(k => ![...ACC, ...ROOM].some(a => a.k === k)).length - 2, i: () => ITEMS.filter(full).length, f: () => save.fast, r: () => save.best, d: () => save.own.filter(suit).length }[g.t]());
/** 조각을 받는다. news 는 수집함에서 아직 안 본 물건 — 빨간 점을 단다 */
export function give(name) { save.pieces[name] = (save.pieces[name] || 0) + 1; if (!save.news.includes(name)) save.news.push(name); }
/** 그 장소에서 완성에 가장 가까운 물건부터 n개 */
export const nextPieces = (n, area) => ITEMS.filter(it => it.area === area && lack(it)).sort((a, b) => lack(a) - lack(b)).slice(0, n);
/** 출석: 하루 한 번(폰의 날짜로). 7일마다 새 도장판이고, 빠진 날이 있어도 이어서 찍는다 */
export const DAILY = [30, 40, 50, 60, 70, 80, 150];
const dayOf = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
/** 오늘 아직 안 찍었나. 폰 날짜를 되돌려 또 받을 수는 없지만, 날짜가 잘못돼 먼 앞날로 적힌 기록은 풀어 준다 */
export const dueDay = () => { const d = new Date(), t = dayOf(d); return t > save.day || save.day > dayOf(new Date(d.getFullYear(), d.getMonth(), d.getDate() + 2)); };
export function checkIn() { if (!dueDay()) return 0; const n = DAILY[save.days % 7]; save.day = dayOf(new Date()); save.days++; save.coins += n; store(); return n; }
/** 완성 선물: 물건 하나마다 힌트와 한 칸 뒤로 3번을 번갈아, 한 장소를 다 모으면 건너뛰기와 100코인. paid 는 이미 선물을 준 물건과 장소. 받은 것이 없으면 null */
export function itemGifts() {
  const got = { hint: 0, undo: 0, skip: 0, coin: 0 }, due = (k) => !save.paid.includes(k) && save.paid.push(k);
  ITEMS.filter(full).forEach(i => { if (due(i.name)) save.paid.filter(k => ITEMS.some(q => q.name === k)).length % 2 ? got.hint++ : got.undo += 3; });
  PLACE.forEach((p, a) => { if (ITEMS.filter(i => i.area === a).every(full) && due(p.name)) { got.skip++; got.coin += 100; } });
  for (const k of ['hint', 'undo', 'skip']) save.bag[k] += got[k]; save.coins += got.coin; return got.hint + got.undo + got.skip ? got : null;
}
/** 방금 달성한 과제에 상금을 준다 */
export function newTrophies() {
  const got = GOAL.filter(g => !save.trophies.includes(g.i) && progress(g) >= g.goal);
  got.forEach(g => { save.trophies.push(g.i); save.coins += g.prize; }); return got;
}
/** 끝낸 장소의 선물 옷. 새로 받은 것만 돌려준다 */
export function gifts() { const got = WEAR.filter(w => w.gift >= 0 && save.cleared >= (w.gift + 1) * 20 && !save.own.includes(w.k)); got.forEach(w => save.own.push(w.k)); return got; }
/** 그 장소에서 모은 별(모두 60개). 40개면 한정 가구, 60개면 한정 옷과 고양이 모자 */
export const starsIn = (area) => { let n = 0; const all = area === ALL; for (let i = all ? 1 : area * 20 + 1; i <= (all ? PLACE.length : area + 1) * 20; i++) n += save.stars[i] || 0; return n; };
export const starNeed = (o) => o.sum || (o.star === ALL ? 240 : o.r ? 40 : 60);
/** 처음 깰 때와 별이 늘 때 받는 코인 */
export const coinsFor = (s) => 20 + s * 10, STARCOIN = 10;
/** 코인을 두 배로 올리기 전에 깬 판의 차액. 한 번만 준다(save.twice). 건너뛴 판은 받은 적이 없으니 뺀다 */
export function backPay() { if (save.twice) return 0; const n = Object.values(save.stars).reduce((a, s) => a + (s ? 10 + s * 5 : 0), 0); save.twice = 1; save.coins += n; return n; }
/** 별을 채운 선물. 새로 받은 것만 돌려준다. shine 은 아직 안 본 것(빨간 점) */
export function starGifts() { const got = [...ROOM, ...WEAR, ...ACC].filter(o => o.star >= 0 && !save.own.includes(o.k) && starsIn(o.star) >= starNeed(o)); got.forEach(o => { save.own.push(o.k); save.shine.push(o.k); }); return got; }

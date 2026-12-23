// 게임 데이터와 저장 — 본편과 섞이지 않게 따로 저장한다.
const KEY = 'ssak_pixel_v1';
export const save = Object.assign({ cleared: 0, stars: {}, pieces: {}, coins: 0, own: ['bun', 'check'], hair: 'bun', wear: 'check', bag: { time: 1, hint: 2, skip: 0 }, trophies: [], seen: 0, mute: false, music: true, bonus: {} },
  (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })());
export const store = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* 저장이 막힌 환경에서도 플레이는 된다 */ } };

export const HAIR = [
  { k: 'bun', name: '똥머리', price: 0 }, { k: 'bob', name: '단발', price: 40 }, { k: 'twin', name: '양갈래', price: 60 },
  { k: 'long', name: '긴 생머리', price: 70 }, { k: 'cap', name: '알바 모자', price: 90 }];
export const WEAR = [
  { k: 'check', name: '초록 체크 잠옷', price: 0 }, { k: 'stripe', name: '하늘 줄무늬', price: 50 }, { k: 'dot', name: '살구 물방울', price: 50 },
  { k: 'star', name: '보라 별 잠옷', price: 70 }, { k: 'overall', name: '멜빵바지', price: 100 }, { k: 'uniform', name: '편의점 유니폼', price: 120 }];
export const TOOL = [
  { k: 'time', name: '시간 +30초', price: 15, desc: '제한 시간이 30초 늘어난다냥.' }, { k: 'hint', name: '길 힌트', price: 15, desc: '다음 네 걸음을 알려준다냥.' },
  { k: 'skip', name: '건너뛰기', price: 60, desc: '막힌 판을 그냥 넘어간다냥.' }];
export const ITEMS = [
  ['구겨진 잠옷', '며칠째 입고 자던 잠옷이다냥.\n이제 자주 빨아 입는다냥!'], ['머그컵', '싱크대에 쌓여 있던 컵이다냥.\n씻어 두니 커피가 당긴다냥.'], ['티슈 상자', '손 닿는 자리에 두었다냥.\n이제 바로 닦을 수 있다냥.'],
  ['노란 고무장갑', '찌든 얼룩과 맞설 첫 장비다냥.\n뭐든 덤벼 보라냥!'], ['분무기', '칙 한 번이면 굳은 얼룩도\n말랑해진다냥.'], ['쿠션', '앉을 자리가 생겼다냥.\n여기는 내 자리다냥.'],
  ['탁상 램프', '밤에도 방이 환해졌다냥.\n책을 읽기 딱 좋다냥.'], ['작은 화분', '창가에 두었다냥. 나 말고\n살아 있는 게 또 생겼다냥.'], ['물뿌리개', '아침마다 물을 준다냥.\n일어날 이유가 생겼다냥.'],
  ['장바구니', '현관에 걸어 두었다냥.\n장 보러 나갈 일만 남았다냥.'], ['새 운동화', '드디어 신발을 꺼냈다냥.\n문밖까지 딱 한 걸음이다냥!']].map(([name, desc], i) => ({ name, desc, i, need: 1 }));
export const GOAL = [
  ['첫걸음', '1판 깨기', 1, 'c'], ['반짝 청소', '5판 깨기', 5, 'c'], ['깔끔한 하루', '10판 깨기', 10, 'c'], ['청소 달인', '20판 모두 깨기', 20, 'c'],
  ['완벽한 방', '별 3개로 10판 깨기', 10, 's'], ['멋쟁이', '헤어·옷 5개 모으기', 5, 'o'], ['수집가', '물건 11개 완성', 11, 'i']].map(([name, how, goal, t], i) => ({ name, how, goal, t, i, prize: 20 }));

export const have = (it) => Math.min(it.need, save.pieces[it.name] || 0);
export const full = (it) => have(it) >= it.need;
export const short = () => ITEMS.reduce((s, it) => s + it.need - have(it), 0);
export const progress = (g) => Math.min(g.goal, { c: () => save.cleared, s: () => Object.values(save.stars).filter(v => v === 3).length, o: () => save.own.length - 2, i: () => ITEMS.filter(full).length }[g.t]());
export function give(name) { save.pieces[name] = (save.pieces[name] || 0) + 1; }
/** 가장 완성에 가까운 물건부터 n개 */
export const nextPieces = (n) => ITEMS.filter(it => !full(it)).sort((a, b) => (a.need - have(a)) - (b.need - have(b))).slice(0, n);
/** 방금 달성한 과제에 상금을 준다 */
export function newTrophies() {
  const got = GOAL.filter(g => !save.trophies.includes(g.i) && progress(g) >= g.goal);
  got.forEach(g => { save.trophies.push(g.i); save.coins += g.prize; }); return got;
}

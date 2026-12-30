// 8비트 효과음 — 펄스파·삼각파·노이즈만으로 즉석에서 만든다(음원 파일 없음).
// 닦을 때마다 5음 음계로 멜로디가 이어져서, 멈추지 않고 닦으면 노래처럼 들린다.
let ac, out, bus, amp, muted = false, waves = {};
const STEP = [0, .35, .65, 1, 1.35, 1.75], level = { music: 3, sound: 3 };   // 볼륨 다섯 칸. 가운데가 기본
const N = (n) => 440 * 2 ** ((n - 69) / 12);
const TUNE = [72, 74, 76, 79, 76, 79, 81, 84, 81, 79, 76, 79, 74, 76, 72, 67];   // C 펜타토닉

/** 소리 길을 만든다(시험할 때는 OfflineAudioContext 를 넘긴다) */
export function init(ctx) {
  ac = ctx; out = ac.createGain(); out.gain.value = loud(); bus = ac.createGain(); bus.gain.value = 0; amp = ac.createGain(); amp.gain.value = STEP[level.music];
  const lp = ac.createBiquadFilter(), soft = ac.createBiquadFilter(); lp.type = soft.type = 'lowpass'; lp.frequency.value = 5200; soft.frequency.value = 2600;   // 휴대폰 스피커에서 날카롭지 않게
  out.connect(lp); lp.connect(ac.destination); bus.connect(amp); amp.connect(soft); soft.connect(ac.destination);
  for (const d of [.125, .25, .5]) {
    const r = new Float32Array(24), i = new Float32Array(24);
    for (let k = 1; k < 24; k++) i[k] = 2 / (k * Math.PI) * Math.sin(Math.PI * k * d);
    waves[d] = ac.createPeriodicWave(r, i);
  }
}
export function unlock() {
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  if (!ac) { init(new C()); setInterval(() => { if (ac.state === 'running') plan(ac.currentTime + .6); }, 150); }
  if (ac.state !== 'running') ac.resume();             // 전화·잠금 뒤의 iOS 'interrupted' 도 여기서 풀린다
}
export function sleep(hide) { if (ac) hide ? ac.suspend() : ac.resume(); }
const loud = () => muted ? 0 : .5 * STEP[level.sound];
export function mute(m) { muted = m; if (out) out.gain.value = loud(); }
/** 볼륨 1~5 (배경음악, 효과음) */
export function volume(music, sound) { level.music = music; level.sound = sound; if (ac) { amp.gain.setTargetAtTime(STEP[music], ac.currentTime, .03); out.gain.value = loud(); } }

function note(n, at = 0, len = .09, { duty = .25, vol = .16, to, tri } = {}) {
  if (!ac || muted) return;
  const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain();
  if (tri) o.type = 'triangle'; else o.setPeriodicWave(waves[duty]);
  o.frequency.setValueAtTime(N(n), t); if (to) o.frequency.exponentialRampToValueAtTime(N(to), t + len);
  g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + .006); g.gain.setValueAtTime(vol * .7, t + len * .4); g.gain.exponentialRampToValueAtTime(.0001, t + len);
  o.connect(g); g.connect(out); o.start(t); o.stop(t + len + .02);
}
/** 게임기식 거친 잡음 — hold 가 클수록 낮고 거칠다 */
function noise(at, len, { hold = 4, vol = .12, f0 = 2600, f1 = 900 } = {}) {
  if (!ac || muted) return;
  const n = Math.floor(ac.sampleRate * len), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let v = 0;
  for (let i = 0; i < n; i++) { if (i % hold === 0) v = Math.random() < .5 ? -1 : 1; d[i] = v * Math.sin(Math.PI * Math.min(1, i / n * 1.15)) ** .7; }
  const s = ac.createBufferSource(), p = ac.createBiquadFilter(), g = ac.createGain(), t = ac.currentTime + at; s.buffer = b; p.type = 'bandpass'; p.Q.value = .9;
  p.frequency.setValueAtTime(f0, t); p.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.value = vol; s.connect(p); p.connect(g); g.connect(out); s.start(t);
}
const seq = (ns, step, o) => ns.forEach((n, i) => n && note(n, i * step, step * 1.5, o));

/** 부드러운 걸레질 — 낮은 바람 소리가 스르륵 왔다 간다 */
function swish(len, vol, f0, f1) {
  if (!ac || muted) return;
  const n = Math.floor(ac.sampleRate * len), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let v = 0;
  for (let i = 0; i < n; i++) { v += (Math.random() * 2 - 1 - v) * .22; d[i] = v * Math.sin(Math.PI * i / n) ** 1.4 * 2.2; }
  const s = ac.createBufferSource(), p = ac.createBiquadFilter(), g = ac.createGain(), t = ac.currentTime; s.buffer = b; p.type = 'bandpass'; p.Q.value = .6;
  p.frequency.setValueAtTime(f0, t); p.frequency.linearRampToValueAtTime(f1, t + len); g.gain.value = vol; s.connect(p); p.connect(g); g.connect(out); s.start(t);
}
/** 닦기: 스르륵 + 실로폰 같은 한 음. 다 닦인 칸이면 한 음 더 얹어 반짝 */
export function wipe(step, done) {
  const n = TUNE[step % TUNE.length] - 12;
  swish(.17, .42, 420, 950); note(n, .02, .16, { tri: 1, vol: .15 });
  if (done) { note(n + 7, .10, .18, { tri: 1, vol: .11 }); note(n + 12, .17, .26, { tri: 1, vol: .10 }); }
}
export const bump = () => { note(43, 0, .09, { tri: 1, vol: .34, to: 36 }); noise(0, .05, { hold: 14, vol: .10, f0: 420, f1: 260 }); };
export const item = () => seq([83, 88, 91, 95], .055, { duty: .25, vol: .13 });
/** 거품이 톡톡 터진다 */
export const pop = (i) => { note(76 + [0, 3, 5, 7, 10, 12][i % 6], 0, .07, { tri: 1, vol: .20, to: 88 + [0, 3, 5, 7, 10, 12][i % 6] }); noise(0, .03, { hold: 5, vol: .05, f0: 2400, f1: 1500 }); };
export const slide = (n) => swish(.12 + n * .07, .5, 380, 1500);
/** 지우개로 쓱싹 */
export const rub = (i) => { swish(.10, .55, 700, 1300); setTimeout(() => swish(.10, .5, 1200, 650), 80); note(TUNE[i % TUNE.length] - 12, .03, .14, { tri: 1, vol: .13 }); };
/** 고양이가 잠든다 */
export const doze = () => { note(79, 0, .16, { tri: 1, vol: .16, to: 74 }); note(74, .18, .18, { tri: 1, vol: .14, to: 69 }); note(67, .38, .34, { tri: 1, vol: .13, to: 62 }); };
export const paw = () => note(88, .05, .05, { tri: 1, vol: .10, to: 84 });
export const undo = () => seq([76, 72, 69], .045, { duty: .5, vol: .09 });
/** 별이 하나 떨어질 때 */
/** 고양이가 물건을 물어간다: 냐옹 */
export const steal = () => { note(74, 0, .10, { duty: .25, vol: .12, to: 82 }); note(82, .10, .24, { duty: .25, vol: .12, to: 71 }); };
export const drop = () => { note(81, 0, .10, { duty: .25, vol: .13 }); note(76, .10, .10, { duty: .25, vol: .12 }); note(69, .20, .26, { tri: 1, vol: .20, to: 62 }); };
export const tap = () => { note(76, 0, .035, { duty: .5, vol: .09 }); note(83, .035, .05, { duty: .5, vol: .08 }); };
export const star = (i) => { note([79, 83, 88][i], 0, .10, { duty: .25, vol: .15 }); note([86, 91, 96][i], .06, .24, { duty: .125, vol: .10 }); };
export const coin = () => { note(83, 0, .06, { duty: .5, vol: .11 }); note(88, .06, .26, { duty: .5, vol: .11 }); };
export const buy = () => { noise(0, .05, { hold: 3, vol: .12, f0: 4000, f1: 6000 }); seq([72, 76, 79, 84, 88], .06, { duty: .25, vol: .13 }); };
export const wear = () => seq([79, 84, 91], .05, { duty: .125, vol: .11 });
export const nope = () => { note(58, 0, .09, { duty: .5, vol: .11 }); note(53, .1, .15, { duty: .5, vol: .11 }); };
export const tick = () => note(84, 0, .03, { duty: .5, vol: .06 });
export function clear() {
  seq([72, 76, 79, 84, 0, 79, 84], .095, { duty: .25, vol: .14 }); note(88, .67, .55, { duty: .25, vol: .14 });
  seq([64, 67, 72, 76, 0, 72, 76], .095, { duty: .5, vol: .055 }); note(79, .67, .55, { duty: .5, vol: .06 });
  [48, 55, 48, 55].forEach((n, i) => note(n, i * .19, .17, { tri: 1, vol: .28 })); note(48, .76, .5, { tri: 1, vol: .3 });
}
export const fail = () => { [67, 66, 65].forEach((n, i) => note(n, i * .17, .16, { duty: .5, vol: .11 })); note(64, .51, .5, { duty: .5, vol: .11, to: 59 }); note(40, .51, .5, { tri: 1, vol: .28 }); };

// ═════════════════════════════ 배경음악 ═════════════════════════════
// 한 줄 = 한 마디. ch: [베이스, 화음…](8분음표로 풀어 친다), me: 가락(0 = 쉼). 숫자는 미디 음.
// 닦는 소리와 부딪치지 않게 전부 다장조·가단조 음으로 썼다. 새 장소는 여기에 한 묶음만 더하면 된다.
const C7 = [48, 60, 64, 67, 71], AM = [45, 57, 60, 64, 67], F7 = [41, 57, 60, 64, 69], G6 = [43, 59, 62, 64, 67], EM = [40, 59, 62, 64, 67], DM = [38, 57, 60, 62, 65];
const SONG = {
  // 메인 — 느린 자장가
  title: { bpm: 66, beat: 8, vol: .30, ch: [F7, C7, DM, AM, F7, C7, DM, G6], me: [[72, 0, 0, 0, 76, 0, 0, 0], [79, 0, 0, 76, 0, 0, 72, 0], [74, 0, 0, 0, 77, 0, 76, 0], [72, 0, 0, 0, 0, 0, 0, 0], [72, 0, 0, 0, 76, 0, 0, 0], [79, 0, 0, 84, 0, 0, 79, 0], [77, 0, 76, 0, 74, 0, 0, 0], [74, 0, 0, 0, 0, 0, 67, 0]] },
  // 자취방 — 햇살 드는 오후의 노동요
  room: { bpm: 78, beat: 8, vol: .24, ch: [C7, AM, F7, G6, C7, AM, DM, G6, EM, AM, F7, C7, DM, EM, F7, G6], me: [[0, 0, 76, 0, 79, 0, 0, 0], [0, 0, 76, 0, 72, 0, 0, 0], [0, 0, 69, 0, 72, 0, 76, 0], [74, 0, 0, 0, 0, 0, 0, 0], [0, 0, 76, 0, 79, 0, 81, 0], [79, 0, 0, 76, 0, 0, 0, 0], [0, 0, 74, 0, 77, 0, 76, 0], [74, 0, 0, 0, 0, 0, 0, 0],
    [79, 0, 0, 0, 76, 0, 0, 0], [72, 0, 0, 74, 76, 0, 0, 0], [0, 0, 72, 0, 69, 0, 0, 0], [67, 0, 0, 0, 0, 0, 0, 0], [0, 0, 65, 0, 69, 0, 72, 0], [71, 0, 0, 0, 67, 0, 0, 0], [0, 0, 69, 0, 72, 0, 74, 0], [74, 0, 0, 0, 71, 0, 0, 0]] },
  // 편의점 — 손님 없는 오후의 느긋한 라디오
  store: { bpm: 84, beat: 8, vol: .24, ch: [C7, EM, F7, G6, AM, EM, F7, G6], me: [[79, 0, 0, 76, 0, 0, 72, 0], [71, 0, 0, 0, 74, 0, 0, 0], [72, 0, 0, 69, 0, 0, 72, 0], [74, 0, 0, 0, 0, 0, 0, 0], [76, 0, 0, 72, 0, 0, 69, 0], [71, 0, 0, 0, 67, 0, 0, 0], [69, 0, 72, 0, 76, 0, 74, 0], [71, 0, 0, 0, 0, 0, 0, 0]] },
  // 카페 — 비 오는 날의 재즈 피아노
  cafe: { bpm: 68, beat: 8, vol: .27, ch: [[38, 60, 65, 69, 72], [43, 59, 65, 69, 71], [48, 59, 64, 67, 71], [45, 60, 64, 67, 71], [38, 60, 65, 69, 72], [43, 59, 65, 69, 71], [48, 59, 64, 67, 74], [45, 60, 64, 67, 72]], me: [[0, 0, 0, 77, 76, 0, 72, 0], [74, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 76, 74, 0, 71, 0], [72, 0, 0, 0, 0, 0, 0, 0], [0, 0, 69, 0, 72, 0, 77, 0], [76, 0, 74, 0, 0, 0, 0, 0], [0, 0, 79, 0, 76, 0, 74, 0], [72, 0, 0, 0, 0, 0, 0, 0]] },
  // 빵집 — 빵이 부푸는 아침 왈츠
  bakery: { bpm: 92, beat: 6, vol: .26, ch: [[48, 60, 64, 67], [41, 60, 65, 69], [48, 60, 64, 67], [43, 59, 62, 67], [45, 60, 64, 69], [41, 60, 65, 69], [43, 59, 62, 67], [48, 60, 64, 67]], me: [[76, 0, 0, 79, 0, 0], [77, 0, 76, 0, 72, 0], [76, 0, 0, 72, 0, 0], [74, 0, 0, 0, 0, 0], [72, 0, 0, 76, 0, 0], [77, 0, 81, 0, 77, 0], [79, 0, 77, 0, 74, 0], [72, 0, 0, 0, 0, 0]] },
  // 목욕탕 — 김 서린 창가의 나른한 물소리
  bath: { bpm: 64, beat: 8, vol: .27, ch: [F7, EM, DM, C7, F7, EM, DM, G6], me: [[0, 0, 81, 0, 0, 79, 0, 76], [79, 0, 0, 0, 0, 0, 0, 0], [0, 0, 77, 0, 0, 76, 0, 72], [76, 0, 0, 0, 0, 0, 0, 0], [0, 0, 72, 0, 76, 0, 81, 0], [79, 0, 0, 76, 0, 0, 74, 0], [77, 0, 0, 76, 0, 0, 74, 0], [71, 0, 0, 0, 74, 0, 0, 0]] },
  // PC방 — 새벽의 작은 오락실
  pc: { bpm: 96, beat: 8, vol: .22, wave: .25, ch: [AM, F7, C7, G6, AM, F7, DM, EM], me: [[76, 0, 72, 0, 69, 0, 72, 0], [77, 0, 76, 0, 72, 0, 0, 0], [79, 0, 76, 0, 72, 0, 76, 0], [74, 0, 0, 71, 0, 0, 0, 0], [81, 0, 79, 0, 76, 0, 72, 0], [77, 0, 76, 0, 77, 0, 81, 0], [77, 0, 74, 0, 69, 0, 74, 0], [76, 0, 0, 0, 71, 0, 0, 0]] },
  // 꽃집 — 나비가 드나드는 봄날 왈츠
  flower: { bpm: 84, beat: 6, vol: .26, ch: [[48, 60, 64, 67], [45, 60, 64, 69], [41, 60, 65, 69], [43, 59, 62, 67], [40, 59, 64, 67], [45, 60, 64, 69], [38, 60, 65, 69], [43, 59, 62, 67]], me: [[79, 0, 76, 0, 79, 0], [81, 0, 0, 79, 0, 76], [77, 0, 0, 81, 0, 84], [83, 0, 0, 79, 0, 0], [79, 0, 76, 0, 71, 0], [72, 0, 0, 76, 0, 0], [74, 0, 77, 0, 76, 0], [74, 0, 0, 0, 0, 0]] },
  // 세탁소 — 통이 빙글빙글 도는 통통 튀는 오후
  laundry: { bpm: 90, beat: 8, vol: .24, ch: [C7, F7, C7, G6, AM, F7, DM, G6], me: [[76, 0, 79, 0, 0, 76, 0, 72], [77, 0, 81, 0, 0, 77, 0, 0], [79, 0, 76, 0, 0, 72, 0, 76], [74, 0, 0, 0, 71, 0, 0, 0], [72, 0, 76, 0, 0, 81, 0, 79], [77, 0, 0, 76, 0, 72, 0, 0], [74, 0, 77, 0, 0, 76, 0, 74], [71, 0, 74, 0, 67, 0, 0, 0]] },
  // 문구점 — 학교 끝나고 뛰어가는 발걸음
  stationery: { bpm: 98, beat: 8, vol: .23, ch: [C7, G6, AM, F7, C7, EM, DM, G6], me: [[79, 0, 79, 76, 0, 72, 0, 76], [74, 0, 71, 0, 74, 0, 0, 0], [72, 0, 76, 0, 81, 0, 79, 76], [77, 0, 0, 76, 0, 74, 0, 0], [76, 0, 76, 79, 0, 84, 0, 79], [83, 0, 79, 0, 76, 0, 0, 0], [77, 0, 76, 0, 74, 0, 77, 0], [74, 0, 71, 0, 67, 0, 0, 0]] },
  // 동물병원 — 무릎 위에서 골골대는 느린 왈츠
  vet: { bpm: 74, beat: 6, vol: .27, ch: [[41, 57, 60, 65], [43, 59, 62, 67], [40, 59, 64, 67], [45, 60, 64, 69], [41, 57, 60, 65], [40, 55, 60, 64], [38, 57, 60, 65], [43, 59, 62, 67]], me: [[72, 0, 0, 77, 0, 76], [74, 0, 0, 0, 0, 71], [76, 0, 0, 79, 0, 76], [72, 0, 0, 0, 0, 0], [81, 0, 79, 77, 0, 76], [79, 0, 0, 76, 0, 72], [74, 0, 77, 0, 76, 74], [71, 0, 0, 67, 0, 0]] },
  // 고양이 상점 — 살금살금 왈츠
  shop: { bpm: 104, beat: 6, vol: .26, wave: .25, ch: [[45, 57, 60, 64], [40, 56, 59, 64], [45, 57, 60, 64], [43, 55, 59, 62], [41, 57, 60, 65], [48, 55, 60, 64], [38, 57, 62, 65], [40, 56, 59, 64]], me: [[69, 0, 0, 72, 0, 0], [71, 0, 68, 0, 64, 0], [69, 0, 72, 0, 76, 0], [74, 0, 0, 0, 71, 0], [72, 0, 0, 69, 0, 0], [67, 0, 72, 0, 76, 0], [74, 0, 72, 0, 69, 0], [68, 0, 0, 0, 0, 0]] },
};
const LOUD = 1.65;                                    // 배경음악 전체 크기. 곡마다의 균형은 SONG 의 vol
let fade = 0, song = null, step = 0, at = 0, on = true, ready = false;

function tone(n, t, len, vol, wave) {
  const o = ac.createOscillator(), g = ac.createGain(); if (wave) o.setPeriodicWave(waves[wave]); else o.type = 'triangle'; o.frequency.value = N(n);
  g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + .03); g.gain.exponentialRampToValueAtTime(vol * .35, t + len * .5); g.gain.exponentialRampToValueAtTime(.0001, t + len);
  o.connect(g); g.connect(bus); o.start(t); o.stop(t + len + .05);
}
/** until(초)까지의 음을 미리 예약한다 */
export function plan(until) {
  const s = SONG[song]; if (!ac || !s || !on) { ready = false; return; }
  if (ac.currentTime < fade) return;                   // 앞 곡이 다 사라진 뒤에 시작한다
  if (!ready || at < ac.currentTime) { at = ac.currentTime + .1; ready = true; bus.gain.cancelScheduledValues(ac.currentTime); bus.gain.setValueAtTime(0, ac.currentTime); bus.gain.linearRampToValueAtTime(s.vol * LOUD, ac.currentTime + 1.2); }
  const d = 30 / s.bpm;                                // 8분음표 길이
  while (at < until) {
    const bar = Math.floor(step / s.beat) % s.ch.length, k = step % s.beat, c = s.ch[bar], arp = c.slice(1), m = s.me[bar][k];
    if (k === 0) tone(c[0], at, d * s.beat * .95, .42);
    const q = k % (arp.length * 2 - 2), n = arp[q < arp.length ? q : arp.length * 2 - 2 - q], v = k % 2 ? .11 : .15;
    tone(n, at, d * 1.9, v); tone(n + 12, at, d * 1.5, v * .4);      // 한 옥타브 위를 살짝 얹어 낮은 음이 안 나는 작은 스피커에서도 반주가 들린다
    if (m) tone(m, at, d * 3.2, .20, s.wave || .5);
    at += d; step++;
  }
}
/** 장소가 바뀌면 부드럽게 줄였다가 새 곡으로 */
export function music(name) {
  if (name === song) return; song = name; step = 0; if (!ac) return;
  const t = ac.currentTime; bus.gain.cancelScheduledValues(t); bus.gain.setValueAtTime(bus.gain.value, t); bus.gain.linearRampToValueAtTime(0, t + .3); fade = t + .7; ready = false;
}
export function musicOn(v) { on = v; if (ac && !v) { const t = ac.currentTime; bus.gain.cancelScheduledValues(t); bus.gain.setValueAtTime(bus.gain.value, t); bus.gain.linearRampToValueAtTime(0, t + .3); } ready = false; }

// 8비트 효과음 — 펄스파·삼각파·노이즈만으로 즉석에서 만든다(음원 파일 없음).
// 닦을 때마다 5음 음계로 멜로디가 이어져서, 멈추지 않고 닦으면 노래처럼 들린다.
let ac, out, muted = false, waves = {};
const N = (n) => 440 * 2 ** ((n - 69) / 12);
const TUNE = [72, 74, 76, 79, 76, 79, 81, 84, 81, 79, 76, 79, 74, 76, 72, 67];   // C 펜타토닉

export function unlock() {
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  if (!ac) {
    ac = new C(); out = ac.createGain(); out.gain.value = muted ? 0 : .5;
    const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 7200;   // 휴대폰 스피커에서 날카롭지 않게
    out.connect(lp); lp.connect(ac.destination);
    for (const d of [.125, .25, .5]) {
      const r = new Float32Array(24), i = new Float32Array(24);
      for (let k = 1; k < 24; k++) i[k] = 2 / (k * Math.PI) * Math.sin(Math.PI * k * d);
      waves[d] = ac.createPeriodicWave(r, i);
    }
  }
  if (ac.state === 'suspended') ac.resume();
}
export function mute(m) { muted = m; if (out) out.gain.value = m ? 0 : .5; }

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

/** 닦기: '쓱'(잡음) + 멜로디 한 음. 다 닦인 칸이면 '싹!' 하고 반짝 */
export function wipe(step, done) {
  const n = TUNE[step % TUNE.length];
  noise(0, .11, { hold: 5, vol: .20, f0: 1300, f1: 3200 });
  note(n, .015, .08, { duty: .25, vol: .10 });
  if (done) { noise(.09, .07, { hold: 2, vol: .11, f0: 5200, f1: 6800 }); note(n + 12, .09, .13, { duty: .125, vol: .085 }); }
}
export const bump = () => { note(43, 0, .09, { tri: 1, vol: .34, to: 36 }); noise(0, .05, { hold: 14, vol: .10, f0: 420, f1: 260 }); };
export const item = () => seq([83, 88, 91, 95], .055, { duty: .25, vol: .13 });
export const undo = () => seq([76, 72, 69], .045, { duty: .5, vol: .09 });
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

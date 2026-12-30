// Kitchen sounds, all made on the spot: sizzle, bubbles, chopping, clinks, and the music.
let ax, out, noise, loops = {}, tune, on = true; const R = Math.random;
function boot() {
  if (ax) return; const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ax = new C(); out = ax.createGain(); const c = ax.createDynamicsCompressor(); out.connect(c).connect(ax.destination); out.gain.value = on ? .9 : 0;
  noise = ax.createBuffer(1, ax.sampleRate * 2, ax.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = R() * 2 - 1;
}
export function wake() { boot(); if (ax?.state === 'suspended') ax.resume(); if (ax && !tune) { tune = setTimeout(play, 600); } }
export function mute(v) { on = !v; if (out) out.gain.setTargetAtTime(on ? .9 : 0, ax.currentTime, .05); }
function hiss(t, len, freq, q, vol, type = 'bandpass', dest = out) { const s = ax.createBufferSource(), f = ax.createBiquadFilter(), g = ax.createGain(); s.buffer = noise; f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + len); s.connect(f).connect(g).connect(dest); s.start(t, R() * 1.5); s.stop(t + len + .02); }
function tone(t, f0, f1, len, vol, type = 'sine') { const o = ax.createOscillator(), g = ax.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + .006); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(g).connect(out); o.start(t); o.stop(t + len + .02); }
export const hit = {
  chop() { const t = ax.currentTime; hiss(t, .05, 2600, 1, .5); tone(t, 210, 90, .09, .5); hiss(t + .012, .09, 700, .8, .3); },
  soft() { const t = ax.currentTime; tone(t, 150 + R() * 50, 70, .1, .4); hiss(t, .06, 900, .7, .16); },
  plop() { const t = ax.currentTime; tone(t, 300 + R() * 120, 900 + R() * 300, .09, .3); hiss(t, .14, 1500, .6, .12); },
  sear() { const t = ax.currentTime; hiss(t, .7, 5200, .5, .32); tone(t, 160, 80, .08, .3); },
  clink() { const t = ax.currentTime, f = 2100 + R() * 700; for (const [m, v] of [[1, .07], [2.32, .04], [3.9, .02]]) tone(t, f * m, f * m, .22, v); },
  pour() { const t = ax.currentTime; for (let i = 0; i < 12; i++) tone(t + i * .045 + R() * .02, 380 + i * 25 + R() * 200, 620 + i * 30, .06, .12); hiss(t, .6, 1800, .5, .08); },
  no() { const t = ax.currentTime; tone(t, 190, 150, .12, .25, 'triangle'); },
  good() { const t = ax.currentTime; [523, 659, 784].forEach((f, i) => tone(t + i * .07, f, f, .4, .13, 'triangle')); },
  done() { const t = ax.currentTime; [392, 523, 587, 784, 1047].forEach((f, i) => tone(t + i * .11, f, f, .9, .15, 'triangle')); },
};
for (const k in hit) { const f = hit[k]; hit[k] = () => { if (ax && on) f(); }; }
const RATE = { sizzle: 34, grill: 13, bubble: 9, boil: 20, water: 5, drip: 3, ice: 4, squish: 6, motor: 0 };
export function loop(name, vol = 1) {  // call every frame while something cooks; fades by itself
  if (!ax || !RATE[name] && name !== 'motor') return; let l = loops[name];
  if (!l) { const s = ax.createBufferSource(), f = ax.createBiquadFilter(), g = ax.createGain(); s.buffer = noise; s.loop = true; const [ty, fr] = { sizzle: ['highpass', 4200], grill: ['highpass', 5200], bubble: ['lowpass', 260], boil: ['lowpass', 480], water: ['lowpass', 380], drip: ['lowpass', 180], ice: ['lowpass', 180], squish: ['bandpass', 700], motor: ['lowpass', 900] }[name]; f.type = ty; f.frequency.value = fr; g.gain.value = 0; s.connect(f).connect(g).connect(out); s.start(); l = loops[name] = { g, f, last: 0 }; if (name === 'motor') { const o = ax.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 118; o.connect(f); o.start(); } }
  const t = ax.currentTime, base = { sizzle: .1, grill: .035, bubble: .25, boil: .3, water: .1, drip: .02, ice: .01, squish: .05, motor: .12 }[name]; l.g.gain.cancelScheduledValues(t); l.g.gain.setTargetAtTime(base * vol, t, .06); l.g.gain.setTargetAtTime(0, t + .12, .18);
  if (R() < RATE[name] / 60 * vol && on) { if (name === 'sizzle' || name === 'grill') hiss(t, .012 + R() * .03, 3000 + R() * 5000, 3, .25 * R()); else if (name === 'ice') hit.clink(); else if (name === 'squish') hiss(t, .09, 500 + R() * 700, 2, .2); else tone(t, 180 + R() * 330, 420 + R() * 500, .05 + R() * .04, .09); }
}
// Music: a light, bouncy kitchen tune. Marimba on top, strums off the beat, soft bass, shaker and snaps.
const BEAT = 60 / 112, HALF = BEAT / 2, hz = (m) => 440 * 2 ** ((m - 69) / 12);
const CHORDS = { C: [48, 64, 67, 69, 72], Am: [45, 64, 67, 69, 72], Dm: [50, 62, 65, 69, 72], G: [43, 62, 65, 67, 71], F: [53, 65, 69, 72, 76], Fm: [53, 65, 68, 72, 74], Em: [52, 64, 67, 71, 74], A: [45, 61, 64, 67, 69] };
const A1 = [['C', 76, 0, 79, 0, 81, 79, 76, 0], ['Am', 72, 0, 76, 0, 74, 72, 69, 0], ['Dm', 74, 0, 77, 0, 76, 74, 72, 0], ['G', 71, 0, 74, 0, 79, 0, 0, 0]], A2 = [A1[0], A1[1], ['Dm', 74, 0, 77, 0, 81, 0, 79, 77], ['G', 76, 0, 74, 0, 72, 0, 0, 0]], B = [['F', 81, 0, 81, 0, 84, 81, 79, 0], ['Fm', 80, 0, 80, 0, 84, 80, 77, 0], ['Em', 79, 0, 76, 0, 79, 0, 76, 73], ['Dm', 74, 0, 77, 0, 79, 0, 0, 0]], REST = [['C'], ['Am'], ['Dm'], ['G']];
const SONG = [...A1, ...A2, ...B, ...A2, ...REST, ...A1, ...B, ...A2, ...REST]; let bar = 0, next = 0, band;
function note(t, f, len, vol, type = 'sine') { const o = ax.createOscillator(), g = ax.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(g).connect(band); o.start(t); o.stop(t + len + .03); }
function marimba(t, m, vol) { note(t, hz(m), .5, vol); note(t, hz(m) * 4, .12, vol * .3); note(t, hz(m) * 9.2, .04, vol * .1); }
function playBar(t0, [chord, ...tune], k) {
  const [bass, ...tones] = CHORDS[chord], at = (i) => t0 + i * HALF + (i % 2 ? HALF * .22 : 0);  // the second half of each beat comes a little late: that is the bounce
  note(at(0), hz(bass - 12 < 36 ? bass : bass - 12), .42, .3, 'triangle'); note(at(4), hz(bass + (k % 2 ? 7 : 0) - (bass > 47 ? 12 : 0)), .32, .24, 'triangle');
  for (const i of [1, 3, 5, 7]) tones.forEach((m, j) => note(at(i) + j * .009, hz(m), i === 7 ? .1 : .17, .034, 'triangle'));
  for (let i = 0; i < 8; i++) hiss(at(i), .035, 7500, .8, i % 2 ? .05 : .025, 'highpass', band); for (const i of [2, 6]) { hiss(at(i), .05, 2300, 2.2, .16, 'bandpass', band); }
  tune.forEach((m, i) => { if (m) marimba(at(i), m, .15); }); if (!tune.length && k % 4 > 1) [0, 3, 6].forEach((i) => marimba(at(i), tones[(i / 3 + k) % 4] + 12, .07));
}
function play() {
  if (!band) { band = ax.createGain(); band.gain.value = .55; band.connect(out); }
  if (on && !document.hidden && ax.state === 'running') { if (next < ax.currentTime) next = ax.currentTime + .08; while (next < ax.currentTime + .7) { playBar(next, SONG[bar % SONG.length], bar); bar++; next += BEAT * 4; } } tune = setTimeout(play, 200);
}
export const listen = () => { if (!ax) return null; const a = ax.createAnalyser(); a.fftSize = 8192; out.connect(a); return a; };  // for tests

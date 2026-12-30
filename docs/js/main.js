import { DISHES } from './dishes.js';
import { ACTS, DO, LIQUIDS, DROPS, LOOKS, SIZE, VI, EN, parse, plan, nameOf as called } from './data.js';
import { wake, mute, hit, loop, listen } from './sound.js';
const $ = (s) => document.querySelector(s), T = Math.PI * 2, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = (t) => t * t * (3 - 2 * t);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let saved = {}; try { saved = JSON.parse(localStorage.vaobep || '{}'); } catch {}
const save = () => { try { localStorage.vaobep = JSON.stringify(saved); } catch {} };
let lang = saved.lang || (navigator.language?.startsWith('vi') ? 'vi' : 'en'), quiet = !!saved.quiet; mute(quiet);
const L = (en, vi) => (lang === 'vi' ? vi : en), nameOf = (a) => called(typeof a === 'string' ? { key: a } : a, lang === 'vi');

// ---------- pictures ----------
const atlas = await (await fetch('art/atlas.json')).json(), pics = {}, made = {};
const file = (n) => 'art/' + n.replaceAll(' ', '_') + '.webp';
const pic = (n) => pics[n] ||= (async () => { for (let i = 0; ; i++) try { const im = new Image(); im.src = file(n) + (i ? '?' + i : ''); await im.decode(); pics[n].im = im; return im; } catch (e) { if (i > 1) throw e; await new Promise((r) => setTimeout(r, 400 * i + 200)); } })();
const canvas = (w, h = w) => Object.assign(document.createElement('canvas'), { width: w, height: h });
function rnd(seed) { let s = seed * 9301 + 49297; return () => ((s = (s * 16807 + 11) % 2147483647) & 0xffffff) / 0x1000000; }
const CELL = 220, PAD = 20;
function sprite(key, v, look = '') {  // one piece, coloured by how it was cooked, with its own soft shadow
  const id = key + v + look; if (made[id]) return made[id]; const im = pics[key]?.im; if (!im) return null; const a = canvas(CELL), c = a.getContext('2d'); c.drawImage(im, v * CELL, 0, CELL, CELL, 0, 0, CELL, CELL);
  const l = LOOKS[look];
  if (l) {
    const [mul, spots, lines, tint, deep, pale] = l, r = rnd(v + key.length * 7 + look.length); if (tint) { c.globalCompositeOperation = 'color'; c.globalAlpha = deep; c.fillStyle = tint; c.fillRect(0, 0, CELL, CELL); c.globalAlpha = 1; } if (pale) { c.globalCompositeOperation = 'source-atop'; c.globalAlpha = pale; c.fillStyle = '#cbb09c'; c.fillRect(0, 0, CELL, CELL); c.globalAlpha = 1; } c.globalCompositeOperation = 'multiply'; c.fillStyle = mul; c.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < spots * 46; i++) { const x = r() * CELL, y = r() * CELL, q = 8 + r() * 34, g = c.createRadialGradient(x, y, 0, x, y, q); g.addColorStop(0, `rgba(38,16,6,${.55 * spots + .15})`); g.addColorStop(1, 'rgba(38,16,6,0)'); c.fillStyle = g; c.fillRect(x - q, y - q, q * 2, q * 2); }
    if (lines) { c.save(); c.translate(CELL / 2, CELL / 2); c.rotate(.5 + v); c.shadowColor = 'rgba(30,10,2,.7)'; c.shadowBlur = 7; for (let y = -120; y < 130; y += 34) { c.fillStyle = 'rgba(40,16,6,.62)'; c.fillRect(-150, y, 300, 8); } c.restore(); }
    c.globalCompositeOperation = 'destination-in'; c.drawImage(im, v * CELL, 0, CELL, CELL, 0, 0, CELL, CELL);
  }
  const o = canvas(CELL + PAD * 2), d = o.getContext('2d'); d.save(); d.shadowColor = 'rgba(30,14,4,.5)'; d.shadowBlur = 11; d.drawImage(a, PAD, PAD); d.restore(); return made[id] = o;
}
const ware = (n) => pics['w-' + n]?.im;
function drawWare(c, n, x, y, U, rot = 0) { const im = ware(n); if (!im) return; const s = atlas.ware[n] * U; c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(im, -s / 2, -s / 2, s, s); c.restore(); }

// ---------- what is in the vessel ----------
const INNER = { mortar: .62, pot: .92, wok: .9, pan: .93, 'clay pot': .88, bowl: .88, 'soup bowl': .84, plate: .92, board: .95, grill: .95, steamer: .86, glass: .86, blender: .84 };
const LEVEL = { 'soup bowl': .86, pot: .955, wok: .7, pan: .94, 'clay pot': .92, bowl: .84, plate: .62, glass: .86, blender: .86 };
const THICK = new Set(['foam', 'avo', 'custard', 'batter', 'condensed', 'hoisin', 'milk', 'milkcoffee']); let uid = 0;
function place(spec, vessel, r, base = 0) {  // where each piece goes
  const { key, n, at, look, size } = spec, R = INNER[vessel], out = [], q = SIZE[key] * size, room = Math.max(.02, R - q * .4), kind = at[0], ang = kind === 'a' || kind === 'b' ? (+at.slice(1) || 0) * T / 360 : 0, off = r() * T;
  for (let i = 0; i < n; i++) {
    let x, y; if (kind === 'c') { const d = n > 1 ? Math.min(.15 * Math.sqrt(n), room) * Math.sqrt((i + .3) / n) : 0, a = i * 2.4 + off; x = Math.cos(a) * d; y = Math.sin(a) * d; }
    else if (kind === 'r') { const a = off + i / n * T; x = Math.cos(a) * room * .88; y = Math.sin(a) * room * .88; }
    else if (kind === 'a' || kind === 'b') { const d = kind === 'b' ? .26 : Math.min(room, .5), s = (i - (n - 1) / 2) * .4; x = Math.cos(ang) * d - Math.sin(ang) * s * Math.min(1, 3 / n) + (r() - .5) * .08; y = Math.sin(ang) * d + Math.cos(ang) * s * Math.min(1, 3 / n) + (r() - .5) * .08; }
    else { const d = room * Math.sqrt((i + .45) / n) * .94, a = i * 2.39996 + off + base; x = Math.cos(a) * d + (r() - .5) * .1; y = Math.sin(a) * d + (r() - .5) * .1; }
    const h = Math.hypot(x, y); if (h > room) { x *= room / h; y *= room / h; }
    const near = kind === 'a' && n > 2 ? ang + 1.57 + (r() - .5) * .5 : r() * T;
    out.push({ id: uid++, key, v: Math.floor(r() * atlas.pieces[key]), look, x, y, rot: ['banana leaf', 'crepe', 'crepe flat', 'baguette', 'open baguette', 'banh mi', 'whole chicken'].includes(key) ? -.25 : near, size: q, mult: size, pop: 0, spin: (r() - .5) * 2, deep: /noodles|vermicelli/.test(key) ? .1 : key === 'flan' ? 1 : .3 + .7 * r(), a: 1 });
  }
  return out;
}
function disc(c, x, y, R, name, a, level, seed, t) {
  if (!name || name === 'none' || a <= 0 || level <= 0) return; const [m, e, , drops] = LIQUIDS[name], r = R * (.5 + .5 * Math.sqrt(level)); c.save(); c.globalAlpha *= a * Math.min(1, level * 2.2); const g = c.createRadialGradient(x - r * .25, y - r * .3, r * .05, x, y, r); g.addColorStop(0, m); g.addColorStop(.72, m); g.addColorStop(1, e); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, T); c.fill(); c.clip();
  if (THICK.has(name)) { c.lineCap = 'round'; for (let k = 0; k < 3; k++) { c.beginPath(); for (let i = 0; i < 40; i++) { const b = i * .13 + k * 2.1 + t * .15 + seed, d = r * (.12 + i * .02); c.lineTo(x + Math.cos(b) * d, y + Math.sin(b) * d); } c.lineWidth = r * .05; c.strokeStyle = k ? 'rgba(255,255,255,.2)' : 'rgba(90,50,10,.09)'; c.stroke(); } }
  if (drops) { const q = rnd(seed); for (let i = 0; i < drops * 2; i++) { const b = q() * T + t * .02, d = r * Math.sqrt(q()) * .95, s = r * (.012 + .035 * q() * q()); c.beginPath(); c.arc(x + Math.cos(b) * d, y + Math.sin(b) * d, s, 0, T); c.fillStyle = 'rgba(255,214,120,.2)'; c.fill(); c.strokeStyle = 'rgba(255,240,190,.5)'; c.lineWidth = Math.max(.6, r * .004); c.stroke(); } }
  c.restore();
}
function sheen(c, x, y, r, a) { c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(x, y, r, 0, T); c.clip(); c.lineCap = 'round'; c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = r * .035; c.beginPath(); c.arc(x, y, r * .86, 3.6, 4.35); c.stroke(); c.lineWidth = r * .022; c.beginPath(); c.arc(x, y, r * .86, 4.5, 4.66); c.stroke(); c.restore(); }
const turnOf = (() => { const m = {}; return (s) => m[s] ||= parse(s); })();  // "spring onion*4": one whole thing becomes a row of cut pieces
function item(c, i, X, Y, U, p, step, t, jump = 0) {
  const to = step?.turn && i.key in step.turn ? step.turn[i.key] : null, into = to && turnOf(to), turned = to !== null ? ease(clamp((p - .45) / .4)) : 0, look2 = step?.look && !i.fix ? step.look : '', fade = step?.fade && to === null ? 1 - ease(clamp(p * 1.25)) : 1, pop = i.pop < 1 ? 1 + .28 * Math.sin(i.pop * Math.PI) : 1;
  const x = X + i.x * U, y = Y + (i.y - jump) * U; const draw = (key, look, a, size, ox = 0, oy = 0, k = 0, rot = i.rot) => { if (a <= .01) return; const s = sprite(key, (i.v + k) % atlas.pieces[key], look); if (!s) return; const w = size * U * pop * (CELL + PAD * 2) / CELL * (1 + jump * .5); c.globalAlpha = a * i.a; c.save(); c.translate(x + ox * U, y + oy * U); c.rotate(rot); c.drawImage(s, -w / 2, -w / 2, w, w); c.restore(); };
  const g = c.globalAlpha; if (turned < 1) { draw(i.key, i.look, fade * (1 - turned), i.size); if (look2 && look2 !== i.look) draw(i.key, look2, fade * ease(p) * (1 - turned), i.size); } if (turned > 0 && into) { const { key, look, n, size } = into, z = SIZE[key] * (size !== 1 || n > 1 ? size : i.mult === 1 ? 1 : Math.min(i.mult, 1.35)); for (let k = 0; k < n; k++) { const d = n > 1 ? (k - (n - 1) / 2) * i.size * 1.05 / n * (.5 + .5 * turned) : 0, side = n > 1 ? Math.sin(k * 2.7 + i.v) * .07 : 0; draw(key, look, turned, z, Math.cos(i.rot) * d - Math.sin(i.rot) * side, Math.sin(i.rot) * d + Math.cos(i.rot) * side, k, n > 1 ? i.rot + 1.57 + Math.sin(k * 5.1 + i.v) * .3 : i.rot); } } c.globalAlpha = g;
}
function contents(c, S, X, Y, U, t) {  // S: { vessel, items, liq, p, level, step }
  const [from, to] = (S.step.liq || '').split('>'), R = U * (LEVEL[S.vessel] || .85), grow = from === 'none' ? S.p : S.level, a2 = to ? ease(S.p) : 0, cover = Math.max(from && from !== 'none' ? LIQUIDS[from][2] * grow * (1 - a2) : 0, to && to !== 'none' ? LIQUIDS[to][2] * a2 : 0);
  c.save(); disc(c, X, Y, R, from, 1 - (to ? a2 * a2 : 0), S.level, 5, t); if (to) disc(c, X, Y, R, to, from === 'none' ? 1 : a2, from === 'none' ? S.p : Math.max(S.level, .01), 5, t);
  const deep = cover > .02 ? S.items.filter((i) => i.deep < .45) : [], top = cover > .02 ? S.items.filter((i) => i.deep >= .45) : S.items; for (const i of deep) item(c, i, X, Y, U, S.p, S.step, t, i.jump || 0);
  if (cover > .02) { c.globalAlpha = .9 * cover; if (from && from !== 'none') disc(c, X, Y, R, from, 1 - a2, S.level, 5, t); if (to && to !== 'none') disc(c, X, Y, R, to, a2, 1, 5, t); c.globalAlpha = 1; }
  for (const i of top) item(c, i, X, Y, U, S.p, S.step, t, i.jump || 0);
  if (cover > .02) sheen(c, X, Y, R * (.5 + .5 * Math.sqrt(from === 'none' ? S.p : to === 'none' ? S.level * (1 - S.p) : S.level)), .8);
  if (S.step.dust && S.p > .5) { const s = sprite(S.step.dust, 0); if (s) { c.globalAlpha = (S.p - .5) * 1.1; c.drawImage(s, X - U * .32, Y - U * .32, U * .64, U * .64); } }
  c.restore();
}
const last = (d) => d.steps[d.steps.length - 1], keysOf = (d) => new Set(d.steps.flatMap((s) => [...s.add, ...s.has].map((x) => parse(x).key).concat(Object.values(s.turn || {}).filter(Boolean).map((x) => parse(x).key), s.dust || [])).filter((k) => k && !DROPS[k]));
export async function finished(id, px) {  // the served dish on its own, used for the menu pictures
  const d = DISHES.find((x) => x.id === id), s = last(d); await Promise.all([...keysOf(d)].map(pic).concat(pic('w-' + s.vessel))); const c = canvas(px), g = c.getContext('2d'), U = px / 2.35, r = rnd(id.length * 13 + 5), items = [...s.has, ...s.add].map(parse).filter((p) => !DROPS[p.key]).flatMap((p) => place(p, s.vessel, r)).map((i) => ({ ...i, pop: 1 })).sort((a, b) => (b.key === 'banana leaf') - (a.key === 'banana leaf'));
  g.save(); g.shadowColor = 'rgba(30,18,8,.55)'; g.shadowBlur = px * .035; g.shadowOffsetY = g.shadowOffsetX = px * .012; drawWare(g, s.vessel, px / 2, px / 2, U); g.restore(); contents(g, { vessel: s.vessel, items, p: 1, level: 1, step: s }, px / 2, px / 2, U, 0); return c;
}

// ---------- the menu ----------
const REGION = { all: ['All', 'Tất cả'], north: ['North', 'Bắc'], central: ['Central', 'Trung'], south: ['South', 'Nam'] }; let region = 'all';
const KIND = { any: ['Any dish', 'Mọi món'], soup: ['Soups', 'Món nước'], noodle: ['Noodles', 'Mì'], rice: ['Rice', 'Cơm, xôi'], roll: ['Rolls', 'Cuốn, nem'], grill: ['Grilled', 'Nướng'], fry: ['Fried', 'Xào, rán'], braise: ['Braised', 'Kho'], pancake: ['Pancake', 'Bánh xèo'], bread: ['Bread', 'Bánh mì'], salad: ['Salad', 'Gỏi'], sweet: ['Sweets', 'Món ngọt'], drink: ['Drinks', 'Đồ uống'] }; let kind = 'any';
function menu() {
  document.documentElement.lang = lang; $('#tag').textContent = L('Cook 24 Vietnamese dishes with your hands. Drop it in, stir it, flip it, serve it.', 'Tự tay nấu 24 món Việt. Thả vào, đảo, trở, rồi bày ra.');
  $('#regions').innerHTML = Object.entries(REGION).map(([k, v]) => `<button data-r="${k}" aria-pressed="${k === region}">${L(...v)}</button>`).join('');
  $('#kind').innerHTML = Object.entries(KIND).map(([k, v]) => `<option value="${k}"${k === kind ? ' selected' : ''}>${L(...v)}</option>`).join(''); $('#kind').setAttribute('aria-label', L('Kind of dish', 'Loại món')); $('#any').textContent = L('Surprise me', 'Chọn giúp tôi');
  const list = DISHES.filter((d) => (region === 'all' || d.region === region) && (kind === 'any' || d.kind === kind)), n = DISHES.filter((d) => saved[d.id]).length;
  $('#dishes').innerHTML = list.map((d) => `<li><a href="#${d.id}"><img src="art/t-${d.id}.webp" alt="" loading="lazy" width="360" height="360">${saved[d.id] ? `<i>${L('Cooked', 'Đã nấu')}</i>` : ''}<b lang="vi">${d.vi}</b><span>${L(d.en + ', ', '')}${L(d.time.replaceAll(' ', '\u00a0'), d.time.replace('min', 'phút').replace(' h', ' giờ'))}</span></a></li>`).join('') || `<li class="none">${L('No dish like that yet. Try another mix.', 'Chưa có món này. Thử lựa chọn khác nhé.')}</li>`;
  $('#score').textContent = n ? L(`${n} of ${DISHES.length} cooked`, `Đã nấu ${n}/${DISHES.length} món`) : '';
  document.querySelectorAll('.lang').forEach((b) => { b.textContent = L('Tiếng Việt', 'English'); }); document.querySelectorAll('.sound').forEach((b) => { b.textContent = quiet ? L('Sound off', 'Đã tắt tiếng') : L('Sound on', 'Đang bật tiếng'); b.setAttribute('aria-pressed', !quiet); });
}
$('#regions').onclick = (e) => { const b = e.target.closest('button'); if (b) { region = b.dataset.r; menu(); } }; $('#kind').onchange = (e) => { kind = e.target.value; menu(); };
$('#any').onclick = () => { const l = DISHES.filter((d) => !saved[d.id]), p = l.length ? l : DISHES; location.hash = p[Math.random() * p.length | 0].id; };
document.querySelectorAll('.lang').forEach((b) => { b.onclick = () => { lang = lang === 'vi' ? 'en' : 'vi'; saved.lang = lang; save(); menu(); if (G?.S) words(); }; });
document.querySelectorAll('.sound').forEach((b) => { b.onclick = () => { quiet = !quiet; saved.quiet = quiet; save(); wake(); mute(quiet); menu(); }; });

// ---------- cooking ----------
const under = $('#under'), over = $('#over'), uc = under.getContext('2d'), oc = over.getContext('2d'), pot = $('#pot'); let G = null, W = 0, H = 0, dpr = 1, bits = [], flies = [], ptr = { x: 0, y: 0, down: false, a: null }, V = { x: 0, y: 0, U: 100 };
const TAPS = (n) => Math.min(3, Math.max(1, n));
function size() { dpr = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; for (const c of [under, over]) { c.width = W * dpr; c.height = H * dpr; } if (G?.S) { shelves(); where(); } }
function where() { const b = pot.getBoundingClientRect(); V = { x: b.x + b.width / 2, y: b.y + b.height / 2, U: Math.min(b.width, b.height) / 2.28 }; }
async function open(id) {
  const d = DISHES.find((x) => x.id === id); if (!d) return home(); $('#menu').hidden = true; $('#kitchen').hidden = false; $('#wait').hidden = false; $('#end').close?.(); scrollTo(0, 0); document.title = d.vi + ' · Vào Bếp';
  const need = [...keysOf(d)].concat([...new Set(d.steps.map((s) => 'w-' + s.vessel))], ['w-tile', 'w-small bowl', 'w-dish', 'w-tray', 'w-chopsticks', 'w-ladle', 'w-knife', 'w-tongs', 'w-whisk', 'w-phin', 'w-strainer', 'w-pestle']); let n = 0; $('#bar').style.width = '0';
  G = { d, i: -1 }; const me = G; try { await Promise.all(need.map((k) => pic(k).then(() => { $('#bar').style.width = ++n / need.length * 100 + '%'; }))); } catch { $('#waitword').textContent = L('Some pictures did not load. Check your connection and reload.', 'Một số hình chưa tải được. Kiểm tra mạng rồi tải lại trang.'); return; }
  if (G !== me) return; $('#wait').hidden = true; size(); go(0);
}
function home() { G = null; $('#kitchen').hidden = true; $('#menu').hidden = false; $('#end').close?.(); $('#recipe').close?.(); document.title = 'Vào Bếp'; menu(); }
const route = () => { const h = location.hash.slice(1); h && DISHES.some((d) => d.id === h) ? open(h) : home(); };
function go(i) {
  const s = G.d.steps[i], r = rnd(i * 31 + G.d.id.length * 7 + 3), act = ACTS[s.act], prev = G.S; G.i = i;
  const { keep, adds: list } = plan(G.d, i), adds = []; let ord = keep.length; for (const p of list) { const id = p.key + ':' + p.look, was = adds.find((a) => a.id === id), drop = p.last ? [LIQUIDS[p.key][0], p.key] : DROPS[p.key], n = drop || p.prep ? 1 : TAPS(p.n); if (was) was.parts.push(p); else adds.push({ ...p, id, drop, left: n, taps: n, parts: [p], ord: ord++ }); } const first = (s.liq || '').split('>')[0], pours = adds.filter((a) => a.drop), poured = pours.length && first && !['water', 'broth', 'goldbroth', 'vinegar', 'dip', 'sour', 'none', 'coffee', 'caramel'].includes(first) || pours.length === 1 && pours[0].drop[1] === first || (s.vessel === 'bowl' || s.vessel === 'pot') && pours.length && ['dip', 'vinegar', 'goldbroth'].includes(first) && s.act !== 'season';
  const has = keep.flatMap((p, k) => place(p, s.vessel, r, k).map((x) => ({ ...x, ord: k }))); for (const a of adds) if (!a.drop) a.spots = a.parts.flatMap((p) => place(p, s.vessel, r, a.ord)).map((x) => ({ ...x, ord: a.ord }));
  const plating = s.act === 'assemble', S = { step: s, vessel: s.vessel, items: has.map((x) => ({ ...x, pop: 1 })), p: 0, level: poured || adds.some((a) => a.last) ? 0 : 1, want: poured || adds.some((a) => a.last) ? 0 : 1, adds, pours: pours.length, act, g: act[2], t: 0, phase: 'add', wob: 0, slide: prev && prev.vessel === s.vessel ? 1 : 0, old: prev && prev.vessel !== s.vessel ? prev : null, taps: 0 };
  if (plating) S.g = s.turn ? 'tap' : 'plate'; S.count = has.length;
  if (S.old) S.old.old = null; G.S = S; bits = []; flies = []; ptr.a = null; ptr.down = false; if (!adds.length) S.phase = 'do'; words(); shelves(); where();
}
function words() {
  const { d, S } = G, s = S.step; document.documentElement.lang = lang; $('#dish').textContent = d.vi; $('#dish2').textContent = L(d.en, `${d.serves} người ăn`); $('#act').textContent = L(S.act[1], S.act[0]); $('#act2').textContent = L(S.act[0], S.act[1]); $('#act2').lang = L('vi', 'en'); $('#no').textContent = L(`Step ${G.i + 1} of ${d.steps.length}`, `Bước ${G.i + 1}/${d.steps.length}`);
  $('#tip').textContent = L(s.tip, s.meo); $('#steps').innerHTML = d.steps.map((_, i) => `<i class="${i < G.i ? 'past' : i === G.i ? 'now' : ''}"></i>`).join(''); $('#back').textContent = L('All dishes', 'Các món'); $('#full').textContent = L('Full recipe', 'Công thức'); $('#prev').textContent = L('Back a step', 'Lùi một bước'); $('#prev').disabled = !G.i; $('#skip').textContent = L('Skip step', 'Bỏ qua bước'); chips(); status();
}
const mins = (m) => (m < 1 ? L(`${Math.round(m * 60)} sec`, `${Math.round(m * 60)} giây`) : m >= 120 ? L(`${+(m / 60).toFixed(1)} hours`, `${+(m / 60).toFixed(1)} tiếng`) : L(`${m} min`, `${m} phút`));
function status() {
  const S = G.S, k = $('#todo'); if (S.phase === 'add') { const n = S.adds.filter((a) => a.left).map((a) => nameOf(a)); k.textContent = n.length > 3 ? L(`Add the ${n.length} yellow ones`, `Cho ${n.length} món màu vàng vào`) : L('Add: ', 'Cho vào: ') + n.join(', ').toLowerCase(); } else if (S.phase === 'do') k.textContent = L(...DO[S.g]) ; else k.textContent = L('Done', 'Xong');
  pot.setAttribute('aria-label', `${L(S.act[1], S.act[0])}. ${k.textContent}`); k.className = S.phase;
}
function shelves() {  // ingredients around the pot: both sides on a wide screen, below on a tall one
  const { d, S } = G, wide = W > H * 1.05 && W > 680, now = S.adds.map((a) => a.id), base = Object.keys(d.ing).map((k) => S.adds.find((a) => a.key === k && !a.last)?.id || k + ':'), all = [...S.adds.filter((a) => !base.includes(a.id)).map((a) => a.id), ...base], later = new Set(d.steps.slice(G.i).flatMap((s) => s.add.map((a) => parse(a).key))), left = all.filter((k) => now.includes(k) || later.has(k.split(':')[0])), keys = wide ? left : [...now, ...left.filter((k) => !now.includes(k))].slice(0, Math.max(now.length, H < 720 ? 5 : 10)), half = Math.ceil(keys.length / 2); $('#kitchen').classList.toggle('wide', wide); $('#left').innerHTML = ''; $('#right').innerHTML = ''; G.btn = {};
  keys.forEach((k, i) => { const b = document.createElement('button'); b.className = 'ing'; b.dataset.k = k; const c = canvas(200); b.append(c); const n = document.createElement('span'); b.append(n); const e = document.createElement('em'); b.append(e); station(c, k, S.adds.find((a) => a.id === k)); b.onclick = () => add(k); G.btn[k] = b; (wide && i >= half ? $('#right') : $('#left')).append(b); }); $('#left').style.setProperty('--n', wide ? half : keys.length); $('#right').style.setProperty('--n', keys.length - half); chips();
}
function station(c, id, a) {
  const [k, look] = id.split(':'), drop = a?.drop || DROPS[k];
  const g = c.getContext('2d'), r = rnd(k.length * 17 + 3), big = ['whole carrot', 'whole daikon', 'whole cucumber', 'whole spring onion', 'whole pineapple', 'whole avocado', 'whole tomato', 'whole okra', 'pork slab', 'beef block', 'pork block', 'open baguette', 'peeled papaya', 'mould', 'caramel mould', 'custard mould', 'whole chicken', 'green papaya', 'baguette', 'lettuce', 'banana leaf', 'morning glory', 'rice paper', 'sesame cracker', 'herbs', 'Thai basil', 'dill', 'coriander', 'Vietnamese coriander', 'watercress', 'pork chop', 'lemongrass', 'brisket', 'beef bones', 'pineapple', 'cucumber', 'pork hock', 'catfish', 'egg', 'avocado', 'onion', 'cinnamon'].includes(k), w = drop ? 'dish' : big ? 'tray' : 'small bowl', U = 84; g.shadowColor = 'rgba(30,18,8,.5)'; g.shadowBlur = 9; g.shadowOffsetY = 4; g.shadowOffsetX = 3; drawWare(g, w, 100, 100, U); g.shadowColor = 'transparent';
  if (drop) { const col = drop[0], q = g.createRadialGradient(80, 76, 4, 100, 100, 70); q.addColorStop(0, col); q.addColorStop(1, col); g.globalAlpha = .93; g.fillStyle = q; g.beginPath(); g.arc(100, 100, 66, 0, T); g.fill(); g.globalAlpha = 1; sheen(g, 100, 100, 66, .9); return; }
  const one = SIZE[k] > .95 && !['flat noodles', 'morning glory', 'lettuce', 'rice paper'].includes(k), n = one ? 1 : big ? 4 : SIZE[k] < .6 ? 9 : 6, s = one ? 150 : big ? 104 : SIZE[k] < .6 ? 62 : 84, R = big ? 38 : 42;
  for (let i = 0; i < n; i++) { const o = sprite(k, Math.floor(r() * atlas.pieces[k]), look), a = i * 2.4 + r(), q = one ? 0 : R * Math.sqrt((n - i - .5) / n), z = s * 1.18; if (!o) return; g.save(); g.translate(100 + Math.cos(a) * q, 100 + Math.sin(a) * q); g.rotate(one ? -.5 : r() * T); g.drawImage(o, -z / 2, -z / 2, z, z); g.restore(); }
}
function chips() { const S = G.S; if (!G.btn || !S) return; for (const [id, b] of Object.entries(G.btn)) { const a = S.adds.find((x) => x.id === id), k = id.split(':')[0], on = a && a.left && S.phase === 'add'; b.classList.toggle('on', !!on); b.children[1].textContent = nameOf(a || k); b.children[2].textContent = on && a.taps > 1 ? '×' + a.left : ''; b.setAttribute('aria-label', `${nameOf(a || k)}${G.d.ing[k] && !a?.prep ? ', ' + G.d.ing[k] : ''}${on ? L(', add now', ', cho vào ngay') : ''}`); } }
function add(id) {
  wake(); const S = G.S, k = id.split(':')[0], a = S.adds.find((x) => x.id === id), b = G.btn[id], q = b.getBoundingClientRect(), from = { x: q.x + q.width / 2, y: q.y + q.height * .42 }; if (S.phase !== 'add' || !a || !a.left) { hit.no(); b.classList.remove('no'); void b.offsetWidth; b.classList.add('no'); say(L(`${nameOf(k)}: not in this step`, `${nameOf(k)}: chưa đến lúc`), from.x, from.y - 30); return; }
  if (a.last && S.adds.some((x) => x.left && x !== a)) { hit.no(); say(L(`${nameOf(a)} goes in last`, `${nameOf(a)} cho vào sau cùng`), V.x, V.y - V.U * .3); return; }
  a.left--; const lastTap = !a.left; say(a.prep ? nameOf(a) : `${nameOf(a)}, ${G.d.ing[k]}`, V.x, V.y - V.U * .55);
  if (a.drop) { hit.pour(); const n = 34; for (let i = 0; i < n; i++) flies.push({ pour: a.drop[0], from, to: { x: V.x + (Math.random() - .5) * V.U * .16, y: V.y + (Math.random() - .5) * V.U * .16 }, t: -i * .018, d: .42, s: V.U * (.035 + .02 * Math.random()) }); setTimeout(() => { if (G?.S === S) S.want = a.last ? 1 : Math.min(1, S.want + 1 / S.pours); }, 420); }
  else { const n = a.spots.length, cut = Math.ceil(n * (a.taps - a.left) / a.taps), was = Math.ceil(n * (a.taps - a.left - 1) / a.taps); a.spots.slice(was, cut).forEach((it, i) => flies.push({ it, from, to: null, t: -i * .07, d: .46, S })); }
  if (lastTap && S.adds.every((x) => !x.left)) setTimeout(() => { if (G?.S === S && S.phase === 'add') begin(S); }, 900); chips(); status();
}
function begin(S) { S.phase = 'do'; if (S.step.act === 'assemble' && S.g === 'plate') { S.p = 1; return finish(S); } status(); chips(); }
function finish(S) { if (S.phase === 'done') return; S.phase = 'done'; S.p = 1; hit.good(); status(); chips(); const me = G; setTimeout(() => { if (G !== me || G.S !== S) return; if (G.i + 1 < G.d.steps.length) go(G.i + 1); else theEnd(); }, S.step.act === 'assemble' ? 1300 : 1150); }
function say(text, x, y) { bits.push({ text, x: clamp(x, 80, W - 80), y: Math.max(y, 40), t: 0, d: 1.1 }); }
const LANDS = { grill: 'sear', wok: 'sear', pan: 'sear' };
function land(f) { const S = f.S; if (G?.S !== S) return; S.items.push({ ...f.it, pop: 0 }); S.items.sort((a, b) => (b.key === 'banana leaf') - (a.key === 'banana leaf') || a.ord - b.ord); S.wob = 1; const wet = S.step.liq && S.level > .3; hit[f.it.key.includes('ice') ? 'clink' : wet ? 'plop' : LANDS[S.vessel] || 'soft'](); if (wet) for (let i = 0; i < 7; i++) { const a = Math.random() * T; bits.push({ drop: LIQUIDS[S.step.liq.split('>')[0]]?.[0] || '#fff', x: V.x + f.it.x * V.U, y: V.y + f.it.y * V.U, vx: Math.cos(a) * 90, vy: Math.sin(a) * 90 - 40, s: V.U * .018, t: 0, d: .4 }); } }

// what the hands do
function press(x, y) { wake(); const S = G?.S; if (!S) return; ptr = { x, y, down: true, a: Math.atan2(y - V.y, x - V.x) }; if (S.phase === 'add') { const n = S.adds.find((a) => a.left); hit.no(); if (n) { const b = G.btn[n.id]; b.classList.remove('no'); void b.offsetWidth; b.classList.add('no'); say(L('Add everything first', 'Cho đủ nguyên liệu đã'), V.x, V.y - V.U * .3); } return; } if (S.phase !== 'do') return; if (S.g === 'flip' || S.g === 'tap' || S.g === 'lift') tapped(S); }
function tapped(S) {
  S.taps++; S.swing = 1; S.wob = 1;
  if (S.g === 'lift') { const out = S.items.splice(-Math.ceil(S.count / 5)); hit.plop(); out.forEach((it, i) => flies.push({ it, gone: 1, from: { x: V.x + it.x * V.U, y: V.y + it.y * V.U }, to: { x: V.x + V.U * 1.2 + i * 12, y: -V.U * .7 }, t: -i * .05, d: .7 })); S.goal = 1 - S.items.length / S.count; if (!S.items.length) { S.phase = 'wait'; setTimeout(() => { if (G?.S === S) finish(S); }, 800); } return; }
  const n = S.g === 'flip' ? 6 : 7; S.goal = S.taps / n;
  if (S.g === 'flip') { hit.sear(); S.items.forEach((i, k) => { if ((k + S.taps) % 2) i.flip = 1; }); puff(6); } else { hit[S.act[4] === 'chop' ? 'chop' : 'soft'](); S.items.forEach((i) => { i.x += (Math.random() - .5) * .04; i.y += (Math.random() - .5) * .04; }); }
  if (S.taps >= n) setTimeout(() => { if (G?.S === S) finish(S); }, 420);
}
function puff(n) { if (!calm) for (let i = 0; i < n; i++) { const a = Math.random() * T, q = Math.random() * V.U * .7; bits.push({ steam: 1, x: V.x + Math.cos(a) * q, y: V.y + Math.sin(a) * q, vx: (Math.random() - .5) * 14, vy: -26 - Math.random() * 26, s: V.U * (.16 + Math.random() * .2), t: 0, d: 1.5 + Math.random() }); } }
pot.addEventListener('pointerdown', (e) => { try { pot.setPointerCapture(e.pointerId); } catch {} press(e.clientX, e.clientY); e.preventDefault(); }); pot.addEventListener('contextmenu', (e) => e.preventDefault());
pot.addEventListener('pointermove', (e) => { ptr.x = e.clientX; ptr.y = e.clientY; const S = G?.S; if (!ptr.down || S?.phase !== 'do' || S.g !== 'stir') return; const a = Math.atan2(e.clientY - V.y, e.clientX - V.x); let da = a - ptr.a; if (da > Math.PI) da -= T; if (da < -Math.PI) da += T; ptr.a = a; if (Math.hypot(e.clientX - V.x, e.clientY - V.y) > V.U * .08) turn(S, clamp(da, -.6, .6)); });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) pot.addEventListener(n, () => { ptr.down = false; });
function turn(S, da) { S.spin = (S.spin || 0) * .6 + da * .4; S.p = Math.min(1, S.p + Math.abs(da) / (T * 4)); S.stirring = .25; for (const i of S.items) { const q = da * (.35 + .5 * i.deep), c = Math.cos(q), s = Math.sin(q), x = i.x * c - i.y * s; i.y = i.x * s + i.y * c; i.x = x; i.rot += q + da * .3 * i.spin; } if (S.p >= 1) finish(S); }
let key = false; pot.addEventListener('keydown', (e) => { if (e.key !== ' ' && e.key !== 'Enter') return; e.preventDefault(); if (!e.repeat) press(V.x + V.U * .5, V.y); key = true; }); pot.addEventListener('keyup', () => { key = false; ptr.down = false; }); pot.addEventListener('blur', () => { key = false; ptr.down = false; });

// ---------- every frame ----------
let then = 0;
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (now - then) / 1000), t = now / 1000; then = now; const S = G?.S; if (!S || $('#kitchen').hidden) return; const { x, y, U } = V;
  S.t += dt; S.slide = Math.min(1, S.slide + dt * (calm ? 9 : 2.2)); S.level = lerp(S.level, S.want, 1 - Math.exp(-dt * 3)); S.wob *= Math.exp(-dt * 7); S.stirring = Math.max(0, (S.stirring || 0) - dt); if (S.goal) S.p = Math.min(S.goal, S.p + dt * 1.4);
  const holding = S.phase === 'do' && (ptr.down || key); if (holding && S.g === 'hold') { S.p = Math.min(1, S.p + dt / (S.step.min > 100 ? 4.6 : S.step.min > 15 ? 3.8 : 2.8)); if (S.p >= 1) finish(S); } if (key && S.phase === 'do' && S.g === 'stir') turn(S, dt * 6);
  const hot = ['grill', 'wok', 'pan'].includes(S.vessel), busy = holding && S.g === 'hold' || S.stirring > 0; if (busy) loop(S.act[4]); else if (hot && S.items.length && S.phase !== 'add' && S.step.liq !== 'none>caramel') loop(S.vessel === 'grill' ? 'grill' : 'sizzle', .5); if (S.step.sizzle && busy) loop('sizzle', 1.4);
  // table
  uc.setTransform(dpr, 0, 0, dpr, 0, 0); const im = ware('tile'), ts = Math.max(190, Math.min(W, H) * .36), ox = (x % ts) - ts, oy = (y % ts) - ts; for (let a = ox; a < W; a += ts) for (let b = oy; b < H; b += ts) uc.drawImage(im, a, b, ts + 1, ts + 1); const sh = uc.createRadialGradient(x, y, U * .5, x, y, Math.max(W, H) * .8); sh.addColorStop(0, 'rgba(70,45,20,.12)'); sh.addColorStop(1, 'rgba(50,28,12,.52)'); uc.fillStyle = sh; uc.fillRect(0, 0, W, H);
  // vessel, sliding in while the last one slides out
  const e = ease(S.slide), dir = W * .9; if (S.old && e < 1) vessel(S.old, x - e * dir, y, U, t, 0); vessel(S, x + (1 - e) * dir, y, U, t, busy ? 1 : 0); 
  // progress ring
  oc.setTransform(dpr, 0, 0, dpr, 0, 0); oc.clearRect(0, 0, W, H); if (S.phase !== 'add' && e >= 1) { const r = U * 1.1; oc.lineCap = 'round'; oc.lineWidth = Math.max(6, U * .045); oc.strokeStyle = 'rgba(40,20,8,.4)'; oc.beginPath(); oc.arc(x, y, r, 0, T); oc.stroke(); const q = S.p; if (q > 0) { oc.strokeStyle = S.phase === 'done' ? '#3f9a4a' : '#ffc53a'; oc.beginPath(); oc.arc(x, y, r, -T / 4, -T / 4 + T * q); oc.stroke(); } }
  clock(S); hint(S, x, y, U, t, busy, holding);
  // things in the air
  flies = flies.filter((f) => { f.t += dt; if (f.t < 0) return true; const k = clamp(f.t / f.d), to = f.to || { x: x + f.it.x * U, y: y + f.it.y * U }, X = lerp(f.from.x, to.x, k), arc = Math.sin(k * Math.PI), Y = lerp(f.from.y, to.y, k) - arc * U * .55; if (f.pour) { oc.fillStyle = f.pour; oc.beginPath(); oc.arc(X, Y, f.s, 0, T); oc.fill(); } else { const s = sprite(f.it.key, f.it.v, f.it.look), w = f.it.size * U * 1.18 * (1 + arc * .35); if (s) { oc.save(); oc.translate(X, Y); oc.rotate(f.it.rot + (1 - k) * 2.5 * f.it.spin); oc.drawImage(s, -w / 2, -w / 2, w, w); oc.restore(); } } if (k >= 1 && f.it && !f.gone) land(f); return k < 1; });
  if (!calm && Math.random() < dt * (busy && ['boil', 'bubble'].includes(S.act[4]) ? 14 : hot && S.items.length ? 6 : S.vessel === 'soup bowl' && S.step.liq ? 4 : 0)) puff(1);
  bits = bits.filter((b) => { b.t += dt; const k = b.t / b.d; if (k >= 1) return false; if (b.vx !== undefined) { b.x += b.vx * dt; b.y += b.vy * dt; } if (b.steam) { const s = b.s * (1 + k * 1.6), g = oc.createRadialGradient(b.x, b.y, 0, b.x, b.y, s), a = .2 * Math.sin(k * Math.PI); g.addColorStop(0, `rgba(255,250,240,${a})`); g.addColorStop(1, 'rgba(255,250,240,0)'); oc.fillStyle = g; oc.fillRect(b.x - s, b.y - s, s * 2, s * 2); } else if (b.drop) { oc.globalAlpha = 1 - k; oc.fillStyle = b.drop; oc.beginPath(); oc.arc(b.x, b.y, b.s, 0, T); oc.fill(); oc.globalAlpha = 1; } else { oc.globalAlpha = Math.min(1, (1 - k) * 2.5); oc.font = '700 17px "Be Vietnam Pro", system-ui, sans-serif'; oc.textAlign = 'center'; oc.lineWidth = 5; oc.lineJoin = 'round'; oc.strokeStyle = 'rgba(50,22,8,.9)'; oc.strokeText(b.text, b.x, b.y - k * 34); oc.fillStyle = '#fff8e6'; oc.fillText(b.text, b.x, b.y - k * 34); oc.globalAlpha = 1; } return true; });
}
function vessel(S, x, y, U, t, busy) {
  const c = uc, k = 1 + S.wob * .012; c.save(); const g = c.createRadialGradient(x + U * .05, y + U * .09, U * .85, x + U * .05, y + U * .09, U * 1.24); g.addColorStop(0, 'rgba(30,14,4,.6)'); g.addColorStop(1, 'rgba(30,14,4,0)'); c.fillStyle = g; c.fillRect(x - U * 1.4, y - U * 1.4, U * 2.8, U * 2.8);
  if (S.act[4] === 'motor' && busy) { x += (Math.random() - .5) * 3; y += (Math.random() - .5) * 3; S.items.forEach((i) => { const a = .35, q = i.x * Math.cos(a) - i.y * Math.sin(a); i.y = i.x * Math.sin(a) + i.y * Math.cos(a); i.x = q; i.rot += .3; }); } drawWare(c, S.vessel, x, y, U * k);
  if (S.vessel === 'grill') { const a = .16 + .08 * Math.sin(t * 5) + .05 * Math.sin(t * 11.3), h = c.createRadialGradient(x, y, 0, x, y, U * .95); h.addColorStop(0, `rgba(255,110,20,${a})`); h.addColorStop(1, 'rgba(255,80,0,0)'); c.fillStyle = h; c.fillRect(x - U, y - U, U * 2, U * 2); }
  const boil = busy && ['boil', 'bubble'].includes(S.act[4]); for (const i of S.items) { i.pop = Math.min(1, i.pop + .06); if (i.flip) { i.flip = Math.max(0, i.flip - .055); i.jump = Math.sin(i.flip * Math.PI) * .16; i.rot += .09 * i.spin; } else i.jump = boil && !calm ? .012 * Math.sin(t * 9 + i.id * 2) : 0; } contents(c, S, x, y, U, t);
  if (S.step.liq && !calm && S.level > .3 && (boil || ['wok', 'pan'].includes(S.vessel) && S.items.length && S.phase !== 'add')) { const n = S.act[4] === 'boil' ? 34 : 16, R = U * (LEVEL[S.vessel] || .8) * .92; for (let i = 0; i < n; i++) { const q = rnd(i * 7 + Math.floor(t * 2.6 + i * .37)), a = q() * T, d = Math.sqrt(q()) * R, f = (t * 2.6 + i * .37) % 1, s = U * (.012 + .03 * q()) * f; c.beginPath(); c.arc(x + Math.cos(a) * d, y + Math.sin(a) * d, s, 0, T); c.fillStyle = `rgba(255,255,255,${.22 * (1 - f)})`; c.fill(); c.lineWidth = 1.2; c.strokeStyle = `rgba(255,255,255,${.75 * (1 - f)})`; c.stroke(); } }
  if (S.step.phin && S.phase !== 'add') { const q = S.phase === 'done' ? Math.max(0, 1 - (S.gone = (S.gone || 0) + .05)) : 1; c.globalAlpha = q; drawWare(c, 'phin', x, y, U * .74); const s = sprite('ground coffee', 0); if (s) c.drawImage(s, x - U * .55, y - U * .55, U * 1.1, U * 1.1); disc(c, x, y, U * .6, 'coffee', .55 * q, 1, 2, t); sheen(c, x, y, U * .6, .6 * q); }
  c.restore();
}
function clock(S) { const m = Math.round(S.step.min * (S.step.min < 1 ? 60 : 1) * S.p), c = $('#clock'); c.hidden = S.phase === 'add' || S.step.act === 'assemble'; const w = S.phase === 'done' ? mins(S.step.min) : `${S.step.min >= 120 ? (S.step.min * S.p / 60).toFixed(1) : m} / ${mins(S.step.min)}`; if (c.textContent !== w) c.textContent = w; }
const TOOL = { pestle: [-.85, .85, .8], strainer: [-.85, .85, .85], knife: [-.45, -.2, .55], ladle: [-.95, .95, .75], chopsticks: [-1.3, 1.3, .8], tongs: [-1.2, 1.2, .8], whisk: [-1.05, 1.05, .72] };
function hint(S, x, y, U, t, busy, holding) {
  if (S.phase !== 'do' || S.slide < 1) return; const tool = S.act[3], swing = S.swing = Math.max(0, (S.swing || 0) - .07); let px = ptr.x, py = ptr.y; const idle = !ptr.down && !key && !swing;
  if (S.g === 'stir' && idle || key) { const a = t * 2.4; px = x + Math.cos(a) * U * .45; py = y + Math.sin(a) * U * .45; if (key) { px = x + Math.cos(t * 6) * U * .45; py = y + Math.sin(t * 6) * U * .45; } } else if (idle) { px = x + U * .12; py = y + U * .1 - Math.abs(Math.sin(t * 2.6)) * U * .16; }
  if (tool) { const [ax, ay, s] = TOOL[tool], im = ware(tool), k = U * s; oc.save(); oc.globalAlpha = idle ? .82 : 1; oc.shadowColor = 'rgba(30,14,4,.45)'; oc.shadowBlur = 14; oc.shadowOffsetX = 8; oc.shadowOffsetY = 12; oc.translate(px, py - (S.g === 'stir' ? 0 : swing * 0) - (idle ? 0 : (1 - swing) * U * .12 * (S.g !== 'stir'))); oc.drawImage(im, -k * 1.5 - ax * k, -k * 1.5 - ay * k, k * 3, k * 3); oc.restore(); }
  else if (idle || S.g === 'hold' || S.g === 'stir') { const r = 25 + (idle ? 7 * Math.abs(Math.sin(t * 3)) : 0), mid = idle && S.g !== 'stir', hx = mid ? x : px, hy = mid ? y : py; oc.fillStyle = 'rgba(255,248,230,.35)'; oc.beginPath(); oc.arc(hx, hy, r + 9, 0, T); oc.fill(); oc.fillStyle = 'rgba(255,248,230,.92)'; oc.beginPath(); oc.arc(hx, hy, r * .62, 0, T); oc.fill(); }
}

// ---------- full recipe and the end ----------
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
function recipe() { const d = G.d, was = $('#recipe').open; $('#recipe article').innerHTML = `<h2 lang="vi">${d.vi}</h2><p>${esc(L(...d.about))}</p><p class="facts">${L(`Serves ${d.serves}, about ${d.time}`, `${d.serves} người ăn, khoảng ${d.time.replace('min', 'phút').replace(' h', ' giờ')}`)}</p><ul>${Object.entries(d.ing).map(([k, v]) => `<li><b>${nameOf(k)}</b> ${L(v, v.replace('tbsp', 'thìa canh').replace('tsp', 'thìa nhỏ').replace('cup', 'cốc').replace('bowl', 'bát'))}</li>`).join('')}</ul><ol>${d.steps.map((s) => `<li><b>${L(ACTS[s.act][1], ACTS[s.act][0])}</b> <small>${mins(s.min)}</small><br>${esc(L(s.tip, s.meo))}</li>`).join('')}</ol>`; $('#recipe button').textContent = L('Close', 'Đóng'); if (!was) $('#recipe').showModal(); }
function theEnd() { const d = G.d, first = !saved[d.id]; saved[d.id] = 1; save(); hit.done(); const n = DISHES.filter((x) => saved[x.id]).length; $('#end img').src = `art/t-${d.id}.webp`; $('#end h2').textContent = d.vi; $('#endword').textContent = L(...d.about); $('#endcount').textContent = first ? L(`New dish. ${n} of ${DISHES.length} cooked.`, `Món mới. Đã nấu ${n}/${DISHES.length} món.`) : L('Cooked again.', 'Lại nấu thêm lần nữa.'); $('#again').textContent = L('Cook it again', 'Nấu lại'); $('#next').textContent = L('Pick another dish', 'Chọn món khác'); $('#read').textContent = L('Read the recipe', 'Xem công thức'); $('#end').showModal(); }
$('#full').onclick = recipe; $('#read').onclick = recipe; $('#recipe button').onclick = () => $('#recipe').close(); $('#recipe').onclick = (e) => { if (e.target === $('#recipe')) $('#recipe').close(); };
$('#again').onclick = () => { $('#end').close(); G.S = null; go(0); }; $('#next').onclick = () => { location.hash = ''; home(); }; $('#back').onclick = () => { location.hash = ''; home(); }; $('#prev').onclick = () => { if (G.i > 0) go(G.i - 1); }; $('#skip').onclick = () => { if (G.S?.phase !== 'done' && G.S) { if (G.i + 1 < G.d.steps.length) go(G.i + 1); else theEnd(); } }; $('#end').addEventListener('cancel', (e) => e.preventDefault());
addEventListener('hashchange', route); addEventListener('resize', size); document.fonts?.ready.then(() => G?.S && where());
window.vaobep = { listen, finished, DISHES, state: () => G }; menu(); route(); requestAnimationFrame(frame);

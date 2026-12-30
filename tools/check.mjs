// Does every recipe hold together?   node tools/check.mjs
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { DISHES } from '../docs/js/dishes.js'; import { ACTS, LIQUIDS, LOOKS, DROPS, SIZE, VI, parse, plan, nameOf, fate, LIQ_NAME } from '../docs/js/data.js'; import { WAYS, wayOf, HANDS } from '../docs/js/ways.js';
const art = JSON.parse(readFileSync(new URL('../docs/art/atlas.json', import.meta.url))), sprites = new Set(), acts = new Set(), vessels = new Set(), wayUsed = new Set(); let steps = 0, moves = 0; const bad = [], ok = (v, m) => { if (!v) bad.push(m); };
for (const d of DISHES) {
  assert.deepEqual([...new Set(d.steps.flatMap((s) => s.add.map((a) => parse(a).key)))].sort(), Object.keys(d.ing).sort(), `${d.id}: listed and used ingredients differ`); for (const k of Object.keys(d.ing)) ok(VI[k], `no Vietnamese name for ${k}`);
  const ready = new Set(['mould:', 'crepe flat:']), used = new Set(), sunk = {};  // sunk: food lying in a pot of liquid that nobody has taken out yet
  // everything you have prepared so far, and how it was prepared
  d.steps.forEach((s, i) => { const at = `${d.id} step ${i + 1} (${s.act})`, { keep, adds } = plan(d, i), all = [...s.add, ...s.has].map(parse); steps++; acts.add(s.act); vessels.add(s.vessel);
    ok(ACTS[s.act], `${at}: no such action`); ok(s.tip && s.meo && s.min > 0, `${at}: words or time missing`); ok(adds.length || keep.length || s.liq, `${at}: nothing to do it to`);
    for (const h of s.has.map(parse)) { const id = h.key + ':' + h.look; ok(ready.has(id), `${at}: ${id} was never made`); used.add(id); }
    for (const a of adds) ok(nameOf(a, 0) && nameOf(a, 1) && (a.last || DROPS[a.key] || SIZE[a.key]), `${at}: ${a.key} has no name or size`);
    if (ACTS[s.act]?.[2] === 'lift') ok(keep.length || adds.length, `${at}: nothing to lift`); if (s.act === 'assemble') ok(adds.length, `${at}: nothing to plate`);
    const end = (s.liq || '').split('>').pop(), wet = end && end !== 'none', f = fate(d, i), next = d.steps[i + 1];
    for (const a of adds) if (!DROPS[a.key]) ok(!sunk[a.key] || adds.some((x) => x.last && sunk[a.key].startsWith(x.key)), `${at}: ${a.key} is used here but was never taken out of the ${sunk[a.key]}`);
    ok(!f.loose, `${at}: nobody says what happens to the ${f.liq}`); if (f.do) ok(LIQ_NAME[f.liq], `${at}: no words for ${f.liq}`); if (f.do === 'pour') ok(!/broth|sour|braise|dip|oil/.test(f.liq), `${at}: pours good ${f.liq} away`);
    const start = (s.liq || '').split('>')[0]; for (const h of keep) ok(!DROPS[h.key], `${at}: ${h.key} pours itself in`); if (start && s.act !== 'rinse' && !['none', 'water', 'cloudy'].includes(start) && !adds.some((a) => DROPS[a.key] || a.last)) ok(i && d.steps.slice(0, i).some((x) => (x.liq || '').split('>').pop() === start && x.vessel === s.vessel || start === 'milk'), `${at}: where does the ${start} come from?`);
    if (ACTS[s.act]?.[2] === 'lift') for (const h of keep) { if (!s.out || s.out.includes(h.key)) delete sunk[h.key]; } else for (const h of [...keep, ...adds]) { delete sunk[h.key]; const t = s.turn?.[h.key], k = t ? parse(t).key : h.key; if (wet && !DROPS[h.key] && t !== '' && !['pan', 'wok', 'glass'].includes(s.vessel) && f.do !== 'pour' && !['stay'].includes(f.do) && s.act !== 'toss' && next && next.act !== 'assemble') sunk[k] = `${end} in the ${s.vessel}`; }
    if (s.out) for (const o of s.out) ok(keep.some((h) => h.key === o), `${at}: ${o} is not in there`);
    if (HANDS.has(s.act)) { const ws = [...keep, ...adds].map((a) => { const w = wayOf(s, a); if (w) { wayUsed.add(w); moves += w.length; for (const m of w) { ok(m[2] && m[3] && m[1] > 0, `${at}: words missing in the moves for ${a.key}`); for (const k of [m[4]?.into?.split(':')[0], ...(m[4]?.side || [])]) if (k) { sprites.add(k); ok(SIZE[k], `no size for ${k}`); } if (m[4]?.side) ok(s.side, `${at}: no plate for ${m[4].side}`); } } return w; }); ok(ws.some(Boolean), `${at}: nobody explains how`); for (const a of [...keep, ...adds]) if (s.turn?.[a.key] && !s.turn['rice paper']) ok(wayOf(s, a), `${at}: ${a.key} becomes ${s.turn[a.key]} without explaining how`); }
    if (s.look) ok(LOOKS[s.look], `${at}: look ${s.look}`); for (const l of (s.liq || '').split('>')) ok(!l || l === 'none' || LIQUIDS[l], `${at}: liquid ${l}`);
    for (const a of all) { if (!DROPS[a.key]) sprites.add(a.key); if (a.look) ok(LOOKS[a.look], `${at}: look ${a.look}`); }
    for (const [a, b] of Object.entries(s.turn || {})) { ok(all.some((x) => x.key === a), `${at}: no ${a} to turn`); if (b) { const q = parse(b); sprites.add(q.key); ready.add(q.key + ':' + q.look); } }
    for (const a of all) { ready.add(a.key + ':' + a.look); if (s.look && !(s.turn && a.key in s.turn)) ready.add(a.key + ':' + s.look); } for (const g of s.gives || []) { ok(DROPS[g] || SIZE[g], `${at}: ${g} is unknown`); if (!DROPS[g]) sprites.add(g); ready.add(g + ':'); } });
  for (const s of d.steps) for (const g of [...(s.gives || []), ...Object.values(s.turn || {}).filter(Boolean).map((x) => parse(x).key)]) ok(s === d.steps.at(-1) || [...used].some((u) => u.startsWith(g + ':')), `${d.id}: ${g} is made but never used`);
}
for (const k of sprites) ok(art.pieces[k], `no picture of ${k}`); for (const v of vessels) ok(art.ware[v], `no picture of ${v}`);
for (const [k, w] of Object.entries(WAYS)) ok(wayUsed.has(w), `the moves for ${k} are never used`);
if (bad.length) { console.log(bad.join('\n')); process.exit(1); } console.log(`ok: ${DISHES.length} dishes, ${steps} steps, ${moves} hand moves, ${acts.size} actions, ${vessels.size} vessels, ${sprites.size} things to see`);

// Does every recipe hold together?   node tools/check.mjs
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { DISHES } from '../docs/js/dishes.js'; import { ACTS, LIQUIDS, LOOKS, DROPS, SIZE, VI, parse, plan, nameOf } from '../docs/js/data.js';
const art = JSON.parse(readFileSync(new URL('../docs/art/atlas.json', import.meta.url))), sprites = new Set(), acts = new Set(), vessels = new Set(); let steps = 0; const bad = [], ok = (v, m) => { if (!v) bad.push(m); };
for (const d of DISHES) {
  assert.deepEqual([...new Set(d.steps.flatMap((s) => s.add.map((a) => parse(a).key)))].sort(), Object.keys(d.ing).sort(), `${d.id}: listed and used ingredients differ`); for (const k of Object.keys(d.ing)) ok(VI[k], `no Vietnamese name for ${k}`);
  const ready = new Set(['mould:', 'crepe flat:']), used = new Set();  // everything you have prepared so far, and how it was prepared
  d.steps.forEach((s, i) => { const at = `${d.id} step ${i + 1} (${s.act})`, { keep, adds } = plan(d, i), all = [...s.add, ...s.has].map(parse); steps++; acts.add(s.act); vessels.add(s.vessel);
    ok(ACTS[s.act], `${at}: no such action`); ok(s.tip && s.meo && s.min > 0, `${at}: words or time missing`); ok(adds.length || keep.length || s.liq, `${at}: nothing to do it to`);
    for (const h of s.has.map(parse)) { const id = h.key + ':' + h.look; ok(ready.has(id), `${at}: ${id} was never made`); used.add(id); }
    for (const a of adds) ok(nameOf(a, 0) && nameOf(a, 1) && (a.last || DROPS[a.key] || SIZE[a.key]), `${at}: ${a.key} has no name or size`);
    if (ACTS[s.act]?.[2] === 'lift') ok(keep.length || adds.length, `${at}: nothing to lift`); if (s.act === 'assemble') ok(adds.length, `${at}: nothing to plate`);
    if (s.look) ok(LOOKS[s.look], `${at}: look ${s.look}`); for (const l of (s.liq || '').split('>')) ok(!l || l === 'none' || LIQUIDS[l], `${at}: liquid ${l}`);
    for (const a of all) { if (!DROPS[a.key]) sprites.add(a.key); if (a.look) ok(LOOKS[a.look], `${at}: look ${a.look}`); }
    for (const [a, b] of Object.entries(s.turn || {})) { ok(all.some((x) => x.key === a), `${at}: no ${a} to turn`); if (b) { const q = parse(b); sprites.add(q.key); ready.add(q.key + ':' + q.look); } }
    for (const a of all) { ready.add(a.key + ':' + a.look); if (s.look && !(s.turn && a.key in s.turn)) ready.add(a.key + ':' + s.look); } for (const g of s.gives || []) { ok(DROPS[g], `${at}: ${g} cannot be poured`); ready.add(g + ':'); } });
  for (const s of d.steps) for (const g of [...(s.gives || []), ...Object.values(s.turn || {}).filter(Boolean).map((x) => parse(x).key)]) ok(s === d.steps.at(-1) || [...used].some((u) => u.startsWith(g + ':')), `${d.id}: ${g} is made but never used`);
}
for (const k of sprites) ok(art.pieces[k], `no picture of ${k}`); for (const v of vessels) ok(art.ware[v], `no picture of ${v}`);
if (bad.length) { console.log(bad.join('\n')); process.exit(1); } console.log(`ok: ${DISHES.length} dishes, ${steps} steps, ${acts.size} actions, ${vessels.size} vessels, ${sprites.size} things to see`);

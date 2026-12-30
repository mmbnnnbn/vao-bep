// Plays dishes from first step to last with a real mouse, the way a person would.   node tools/play.cjs url id[,id] [width height] [folder for pictures]
const { chromium } = require('playwright');
(async () => { const [, , url, ids, w = 1280, h = 760, dir] = process.argv, b = await chromium.launch(); let bad = 0;
  await Promise.all(ids.split(',').map(async (id) => { const p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('pageerror', (e) => { bad++; console.log(id, 'ERR', e.message); }); p.on('requestfailed', (r) => { if (!/fonts\./.test(r.url())) { bad++; console.log(id, 'missing', r.url()); } });
    await p.goto(url + '#' + id); await p.waitForFunction(() => window.vaobep?.state()?.S, null, { timeout: 12000 }); let step = -1, t0 = Date.now(), seen = {};
    const st = () => p.evaluate(() => { const g = vaobep.state(), S = g.S, r = document.querySelector('#pot').getBoundingClientRect(); return { end: document.querySelector('#end').open, i: g.i, n: g.d.steps.length, phase: S.phase, g: S.g, slide: S.slide, need: S.adds.filter((a) => a.left).sort((a, b) => !!a.last - !!b.last).map((a) => a.id), x: r.x + r.width / 2, y: r.y + r.height / 2, u: Math.min(r.width, r.height) / 2.28, act: S.step.act }; });
    for (;;) { const s = await st(); if (s.end) break; if (Date.now() - t0 > 150000) { bad++; console.log(id, 'STUCK', JSON.stringify(s)); break; }
      if (s.phase === 'add' && s.need[0]) { await p.evaluate((k) => document.querySelector(`.ing[data-k="${k}"]`).click(), s.need[0]); await p.waitForTimeout(60); }
      else if (s.phase === 'do' && s.slide >= 1) { if (dir && !seen[s.i]) { seen[s.i] = 1; await p.screenshot({ path: `${dir}/${id}-${s.i}a.png` }); } await p.mouse.move(s.x + s.u * .4, s.y);
        if (s.g === 'hold') { await p.mouse.down(); await p.waitForTimeout(1500); if (dir) await p.screenshot({ path: `${dir}/${id}-${s.i}b.png` }); await p.waitForFunction((i) => vaobep.state().i !== i || vaobep.state().S.phase !== 'do', s.i, { timeout: 20000 }); await p.mouse.up(); }
        else if (s.g === 'stir') { await p.mouse.down(); for (let k = 0; k < 100; k++) { await p.mouse.move(s.x + Math.cos(k / 2.5) * s.u * .45, s.y + Math.sin(k / 2.5) * s.u * .45); if (dir && k === 45) await p.screenshot({ path: `${dir}/${id}-${s.i}b.png` }); } await p.mouse.up(); }
        else { await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(110); } }
      else await p.waitForTimeout(80); }
    if (dir) { await p.waitForTimeout(500); await p.screenshot({ path: `${dir}/${id}-end.png` }); } console.log(id, 'played', ((Date.now() - t0) / 1000).toFixed(0) + 's'); await p.close(); }));
  await b.close(); process.exit(bad ? 1 : 0); })();

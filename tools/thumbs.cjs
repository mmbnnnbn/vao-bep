// Pictures of the finished dishes for the menu, drawn by the game itself.   node tools/thumbs.cjs http://localhost:8140
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message)); await p.goto(process.argv[2]); await p.waitForFunction(() => window.vaobep);
  const ids = await p.evaluate(() => vaobep.DISHES.map((d) => d.id)); for (const id of ids) { const u = await p.evaluate(async (id) => (await vaobep.finished(id, 480)).toDataURL('image/webp', .86), id); fs.writeFileSync(path.join(__dirname, '../docs/art/t-' + id + '.webp'), Buffer.from(u.split(',')[1], 'base64')); } console.log('thumbs', ids.length); await b.close(); })();

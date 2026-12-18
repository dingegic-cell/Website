const { chromium } = require('playwright');
(async () => { const [file, ...ts] = process.argv.slice(2); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/' + file);
  await p.evaluate(async () => { await document.fonts.load('700 50px Amiri', 'سبحان'); await document.fonts.load('600 50px "Cormorant Garamond"'); await document.fonts.load('italic 600 50px "Cormorant Garamond"'); await document.fonts.ready; });
  for (let i = 0; i < ts.length; i++) { const u = await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .9); }, +ts[i]); require('fs').writeFileSync(`pw${i}.jpg`, Buffer.from(u.split(',')[1], 'base64')); }
  await b.close(); })();

const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/' + (process.argv[2] || 'anim.html'));
  await p.evaluate(async () => { await document.fonts.load('700 112px Amiri', 'سبحان أستغفر'); await document.fonts.load('600 64px "Cormorant Garamond"'); await document.fonts.load('italic 500 40px "Cormorant Garamond"'); await document.fonts.ready; });
  const info = await p.evaluate(() => ({ D: DURATION, hits: HITS, forms: FORMS, keys: KEYT, eqs: EQT }));
  fs.writeFileSync('timing.json', JSON.stringify(info));
  const N = Math.round(info.D * 30);
  for (let i = 0; i < N; i++) {
    const url = await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, i / 30);
    fs.writeFileSync(`frames/f${String(i).padStart(4, '0')}.jpg`, Buffer.from(url.split(',')[1], 'base64'));
  }
  console.log('frames', N);
  await b.close();
})();

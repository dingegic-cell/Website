// Screenshots every .slide of slides.html as a 1080x1920 PNG
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });  // 2160x3840 for sharp text
  await p.goto("file://" + path.join(__dirname, "slides.html"));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete || new Promise(r => i.onload = r))); });
  for (const id of await p.$$eval(".slide", s => s.map(e => e.id))) {
    const [set, n] = id.split("-");
    await p.locator("#" + id).screenshot({ path: path.join(__dirname, { fehler: "1-fehler", hooks: "2-einstiege", vereine: "3-vereine", handy: "4-handy" }[set], `${set}-${n.padStart(2, "0")}.png`) });
  }
  await b.close();
})();

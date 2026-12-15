// Renders the SVG logo files to PNG (transparent where the SVG has no background)
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
const jobs = [["smartclip-icon.svg", 1024], ["smartclip-icon-weiss.svg", 1024], ["smartclip-profilbild.svg", 1080],
              ["smartclip-logo-hell.svg", 2400], ["smartclip-logo-dunkel.svg", 2400]];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [f, w] of jobs) {
    const svg = fs.readFileSync(path.join(__dirname, f), "utf8");
    const [, vw, vh] = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/).map(Number);
    const h = Math.round(w * vh / vw);
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace(/width="[\d.]+" height="[\d.]+"/, `width="${w}" height="${h}"`)}</body></html>`);
    await p.screenshot({ path: path.join(__dirname, f.replace(".svg", ".png")), omitBackground: true });
  }
  await b.close();
})();

// Renders the SVG logo files to PNG (transparent where the SVG has no background)
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
const jobs = [["24hcut-icon.svg", 1024], ["24hcut-icon-weiss.svg", 1024], ["24hcut-profilbild.svg", 1080],
              ["24hcut-logo-hell.svg", 2400], ["24hcut-logo-dunkel.svg", 2400], ["24hcut-logo-gestapelt.svg", 1600], ["24hcut-profilbild-name.svg", 1080], ["24hcut-profilbild-name-b.svg", 1080]];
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

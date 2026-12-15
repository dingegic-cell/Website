// Usage: node render.js out.mp4            -> full video frames piped into ffmpeg
//        node render.js --stills 1,5,10    -> PNG stills for checking
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
(async () => {
  const args = process.argv.slice(2);
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const page = await browser.newPage({ viewport: { width: 400, height: 700 } });
  page.on("console", m => console.log("[page]", m.text()));
  page.on("pageerror", e => console.log("[err]", e.message));
  await page.goto("file://" + path.join(__dirname, "video.html"));
  await page.evaluate(() => window.ready);
  const grab = async t => Buffer.from(await page.evaluate(t => { render(t); return document.getElementById("c").toDataURL("image/png").split(",")[1]; }, t), "base64");
  if (args[0] === "--stills") {
    fs.mkdirSync("stills", { recursive: true });
    for (const t of args[1].split(",").map(Number)) fs.writeFileSync(`stills/t${t}.png`, await grab(t));
  } else {
    const out = args[0] || "frames.mp4";
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-i", "-",
      "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", out], { stdio: ["pipe", "inherit", "inherit"] });
    const total = await page.evaluate(() => window.REAL_DURATION);
    for (let f = 0; f < Math.round(total * 30); f++) {
      const buf = await grab(f / 30);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
      if (f % 150 === 0) console.log("frame", f);
    }
    ff.stdin.end();
    await new Promise(r => ff.on("close", r));
  }
  await browser.close();
})();

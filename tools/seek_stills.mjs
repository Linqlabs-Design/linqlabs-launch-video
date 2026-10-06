// seek_stills.mjs <page.html> <outdir> <frame> [frame ...] [--fps 30]
// Single frames from a seek(t) page (no sub-frame blur), for stills-before-renders and storyboard sheets.
// Prints any page error or console error, so a broken frame is loud rather than a blank PNG.
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import path from "node:path";
import { existsSync } from "node:fs";

const require = createRequire(import.meta.url);
// playwright-core: this repo's own (npm install) on a cloud machine; on Alex's Mac, Proc360's copy as before.
let chromium;
try { ({ chromium } = require("playwright-core")); }
catch { ({ chromium } = require("/Users/user/Desktop/Projects/Proc360/node_modules/playwright-core")); }
// Browser: $CHROME if set, else Google Chrome on a Mac, else Playwright's own Chromium (npx playwright-core install chromium).
const MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const executablePath = process.env.CHROME || (existsSync(MAC_CHROME) ? MAC_CHROME : undefined);
const args = process.argv.slice(2);
const fi = args.indexOf("--fps"); const fps = fi >= 0 ? +args.splice(fi, 2)[1] : 30;
const [page_, outdir, ...frames] = args;
mkdirSync(outdir, { recursive: true });
const browser = await chromium.launch({ executablePath, headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
let errs = 0;
page.on("pageerror", e => { errs++; console.log("pageerror:", e.message); });
page.on("console", m => { if (m.type() === "error") { errs++; console.log("console error:", m.text()); } });
await page.goto("file://" + path.resolve(page_));
await page.evaluate(() => window.ready);
for (const fr of frames) {
  await page.evaluate(async (t) => { await window.seek(t); }, +fr / fps);
  const out = path.join(outdir, `f${String(fr).padStart(3, "0")}.png`);
  await page.screenshot({ path: out, type: "png" });
  console.log(out);
}
await browser.close();
if (errs) { console.log(`${errs} error(s)`); process.exit(1); }

// cap_healthrite.mjs <outdir>: card H (9 Oct, Alex: "remove rdas completely ... newly captured healthrite.linqlabs.design media").
// The live site's app section (#ten, "The app."), 1440x900 at 2x: one viewport capture per step (the page's own scroll positions),
// plus the visible phone screen alone and its rect, so AE can play the site's own screen push between steps.
import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright-core")); } catch { ({ chromium } = require("/Users/user/Desktop/Projects/Proc360/node_modules/playwright-core")); }
const out = process.argv[2];
const browser = await chromium.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
await page.goto("https://healthrite.linqlabs.design/", { waitUntil: "networkidle" });
await page.waitForTimeout(2500);
// find each step's scroll range on THIS layout (headless differs from a desktop window), then capture at its middle
const ranges = {};
for (let y = 11000; y <= 21000; y += 50) {
  await page.evaluate(v => window.scrollTo(0, v), y); await page.waitForTimeout(40);
  const on = await page.evaluate(() => [...document.querySelectorAll(".appx__step")].findIndex(e => e.classList.contains("is-on")));
  if (on >= 0) (ranges[on] ||= []).push(y);
}
await page.evaluate(() => window.scrollTo(0, 11000)); await page.waitForTimeout(800);
const NAMES = ["s1-pick", "s2-shelves", "s3-rx", "s4-checkout", "s5-track"];
// step 5 stays on to the end of the page: take it 300 px after it turns on
// step 1 is on from the top of the section, before the phone pins: take it 150 px before step 2 (phone pinned, like the rest)
const STEPS = NAMES.map((n, i) => [n, i === 0 ? ranges[1][0] - 150 : i < 4 ? Math.round((ranges[i][0] + ranges[i][ranges[i].length - 1]) / 2) : ranges[i][0] + 300]);
console.log("ranges", JSON.stringify(Object.fromEntries(Object.entries(ranges).map(([k, v]) => [k, [v[0], v[v.length - 1]]]))));
const meta = [];
for (const [name, y] of STEPS) {
  // walk there in small steps so scroll-driven code sees a real scroll, then let the transitions settle
  const cur = await page.evaluate(() => scrollY);
  for (let k = 1; k <= 12; k++) { await page.evaluate(v => window.scrollTo(0, v), Math.round(cur + (y - cur) * k / 12)); await page.waitForTimeout(60); }
  await page.waitForTimeout(1800);
  await page.screenshot({ path: `${out}/${name}.png` });
  const info = await page.evaluate(() => {
    const on = [...document.querySelectorAll(".appx__step")].findIndex(e => e.classList.contains("is-on"));
    const scr = [...document.querySelectorAll(".scr")].filter(s => getComputedStyle(s).visibility === "visible" && +getComputedStyle(s).opacity > 0.99)
      .map(s => { const r = s.getBoundingClientRect(); return { cls: s.className, x: r.x, y: r.y, w: r.width, h: r.height }; })
      .filter(r => r.y > -400 && r.y < 900);
    return { scrollY, on, scr };
  });
  if (info.scr.length) await page.screenshot({ path: `${out}/${name}-screen.png`, clip: { x: info.scr[0].x, y: Math.max(0, info.scr[0].y), width: info.scr[0].w, height: Math.min(info.scr[0].h, 900 - Math.max(0, info.scr[0].y)) } });
  meta.push({ name, ...info });
  console.log(name, JSON.stringify(info));
}
writeFileSync(`${out}/capture.json`, JSON.stringify({ url: "https://healthrite.linqlabs.design/", viewport: [1440, 900], scale: 2, date: new Date().toISOString(), steps: meta }, null, 1));
await browser.close();

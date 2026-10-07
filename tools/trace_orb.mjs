// trace_orb.mjs <page.html> <from> <to> [step] : the orb's screen centre and the line's start point per frame, read
// from the page itself (motion lesson 2026-09-30: trace the object's screen path before any render or review).
import { createRequire } from "node:module";
import path from "node:path";
import { existsSync } from "node:fs";
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright-core")); }
catch { ({ chromium } = require("/Users/user/Desktop/Projects/Proc360/node_modules/playwright-core")); }
const MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const executablePath = process.env.CHROME || (existsSync(MAC_CHROME) ? MAC_CHROME : undefined);
const [page_, a, b, st = "3"] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath, headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto("file://" + path.resolve(page_));
await page.evaluate(() => window.ready);
let prev = null;
for (let fr = +a; fr <= +b; fr += +st) {
  const r = await page.evaluate(async (t) => { await window.seek(t);
    const o = document.getElementById("orb").getBoundingClientRect(), l = document.getElementById("line");
    const p0 = l.getPointAtLength(0), s2 = document.getElementById("s2").getBoundingClientRect();
    return { x: o.x + o.width / 2, y: o.y + o.height / 2, op: +getComputedStyle(document.getElementById("orb")).opacity,
             lx: p0.x + s2.x, ly: p0.y + s2.y }; }, fr / 30);
  const v = prev ? Math.hypot(r.x - prev.x, r.y - prev.y) / +st : 0;
  console.log(`f${fr}  orb (${r.x.toFixed(0)}, ${r.y.toFixed(0)}) op ${r.op.toFixed(2)}  px/f ${v.toFixed(1)}  line start (${r.lx.toFixed(0)}, ${r.ly.toFixed(0)})`);
  prev = r;
}
await browser.close();

// seek_render.mjs <page.html> <out.mp4> <seconds> [fps=30] [sub=8] [shutter=0.5]
// Code-method renderer (A046): one headless Chrome page, window.seek(t) per sub-frame, screenshot, then ffmpeg
// averages each group of `sub` sub-frames into one frame (motion blur) and encodes H.264.
// Sub-frames sit inside [t, t + shutter/fps], i.e. AE's 180-degree shutter at phase 0 by default, so a side by side
// with the AE comp compares like with like. playwright-core is borrowed read-only from an existing install
// (no new package on this Mac); Chrome is the installed Google Chrome.
import { createRequire } from "node:module";
import { mkdirSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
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

const [page_, out, secs, fpsA = "30", subA = "8", shutA = "0.5"] = process.argv.slice(2);
const fps = +fpsA, sub = +subA, shutter = +shutA, frames = Math.round(+secs * fps);
const dir = path.join(path.dirname(path.resolve(out)), "seek-sub");
rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });

const browser = await chromium.launch({ executablePath, headless: true });
// SCALE=2 renders the same 1920x1080 page at 2x pixel density: a true 3840x2160 (4K) frame, text and SVG drawn sharp
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +(process.env.SCALE || 1) });
await page.goto("file://" + path.resolve(page_));
await page.evaluate(() => window.ready);
const t0 = Date.now();
let k = 0;
for (let n = 0; n < frames; n++) {
  for (let s = 0; s < sub; s++) {
    const t = n / fps + (sub > 1 ? (s / (sub - 1)) * (shutter / fps) : 0);
    await page.evaluate(async (tt) => { await window.seek(tt); }, t);
    await page.screenshot({ path: path.join(dir, `s_${String(k++).padStart(6, "0")}.png`), type: "png" });
  }
}
await browser.close();
console.log(`captured ${k} sub-frames for ${frames} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s`);

const vf = sub > 1 ? `tmix=frames=${sub},select='eq(mod(n\\,${sub})\\,${sub - 1})',setpts=N/${fps}/TB` : "null";
execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(fps * sub), "-i", path.join(dir, "s_%06d.png"),
  "-vf", vf, "-r", String(fps),
  // out.mkv = lossless intermediate (FFV1, RGB) for a master; anything else = the H.264 review encode as before
  ...(out.endsWith(".mkv") ? ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgr0"] : ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]),
  out], { stdio: "inherit" });
rmSync(dir, { recursive: true, force: true });
console.log(out);

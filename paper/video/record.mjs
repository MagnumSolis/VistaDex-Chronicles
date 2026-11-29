// Records the VistaDex demo: real interface, key-free mock path, live Worker blocked (nothing is sent anywhere).
import { chromium } from "/home/user/VistaDex-Chronicles/web/node_modules/playwright-core/index.mjs";
import fs from "node:fs";
const D = process.argv[2]; const BASE = "http://localhost:5173/";
const timing = JSON.parse(fs.readFileSync(`${D}/vo/timing.json`, "utf8"));
const W = 1600, H = 900, PAD = 0.9, Z = 1.5;
const browser = await chromium.launch({ channel: "chrome", headless: true });
const ctx = await browser.newContext({ viewport: { width: W * Z, height: H * Z } });
await ctx.addInitScript(z => { const f = () => { if (document.body) document.body.style.zoom = String(z); else requestAnimationFrame(f); }; f(); }, Z);
await ctx.route(/^https:\/\/[^/]*workers\.dev\//, r => r.abort("blockedbyclient"));
await ctx.addInitScript(() => {
  const mk = () => {
    if (document.getElementById("__cur")) return;
    const c = document.createElement("div"); c.id = "__cur";
    c.innerHTML = '<svg width="40" height="40" viewBox="0 0 24 24"><path d="M4 2l15 10.5-6.6 1.2 3.9 7.3-2.9 1.5-3.9-7.4L4 20z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, { position: "fixed", left: "-50px", top: "-50px", zIndex: 2147483647, pointerEvents: "none", transform: "translate(-3px,-2px)" });
    document.documentElement.appendChild(c);
    addEventListener("mousemove", e => { c.style.left = e.clientX + "px"; c.style.top = e.clientY + "px"; }, true);
    addEventListener("mousedown", e => {
      const r = document.createElement("div");
      Object.assign(r.style, { position: "fixed", left: e.clientX - 36 + "px", top: e.clientY - 36 + "px", width: "72px", height: "72px", borderRadius: "50%", border: "6px solid rgba(203,239,106,.95)", zIndex: 2147483646, pointerEvents: "none", transition: "transform .45s ease-out, opacity .45s ease-out" });
      document.documentElement.appendChild(r); requestAnimationFrame(() => { r.style.transform = "scale(1.8)"; r.style.opacity = "0"; }); setTimeout(() => r.remove(), 600);
    }, true);
  };
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", mk); else mk();
});
const page = await ctx.newPage();
fs.mkdirSync(`${D}/frames`, { recursive: true }); const frames = []; let fi = 0;
const cdp = await ctx.newCDPSession(page);
cdp.on("Page.screencastFrame", async f => { const name = `f${String(fi++).padStart(6, "0")}.jpg`; fs.writeFileSync(`${D}/frames/${name}`, Buffer.from(f.data, "base64")); frames.push({ name, ts: f.metadata.timestamp }); cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }).catch(() => {}); });
await cdp.send("Page.startScreencast", { format: "jpeg", quality: 86, maxWidth: W * Z, maxHeight: H * Z, everyNthFrame: 1 });
const T0 = Date.now(); const marks = {}; const focus = [];
const now = () => (Date.now() - T0) / 1000;
const sleep = ms => page.waitForTimeout(ms);
let mx = W / 2, my = H / 2;
async function moveTo(x, y, ms = 650) { const steps = Math.max(8, Math.round(ms / 16)); await page.mouse.move(x * Z, y * Z, { steps }); mx = x; my = y; }
async function moveToRaw(x, y, ms = 650) { const steps = Math.max(8, Math.round(ms / 16)); await page.mouse.move(x, y, { steps }); }
function cam(b, z) { focus.push({ t: now(), x: b ? b.x + b.width / 2 : W * Z / 2, y: b ? b.y + b.height / 2 : H * Z / 2, z: b ? (z || Math.max(1, Math.min(1.75, Math.min(W * Z * 0.62 / Math.max(b.width, 1), H * Z * 0.55 / Math.max(b.height, 1))))) : 1 }); }
const wide = () => cam(null);
async function point(loc, ms = 650, z, nocam) { await loc.scrollIntoViewIfNeeded(); const b = await loc.boundingBox(); if (!nocam) cam(b, z); await moveToRaw(b.x + Math.min(b.width / 2, 60 * Z), b.y + b.height / 2, ms); return b; }
async function click(loc, ms = 650, z, nocam) { await point(loc, ms, z, nocam); await sleep(180); await page.mouse.down(); await sleep(70); await page.mouse.up(); await sleep(250); }
async function scrollBy(dy, ms = 1200) { await page.evaluate(([dy, ms]) => new Promise(res => { const y0 = scrollY, t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, y0 + dy * e); k < 1 ? requestAnimationFrame(f) : res(); }; requestAnimationFrame(f); }), [dy * Z, ms]); }
async function scrollToEl(loc, offset = 110, ms = 1100) { await loc.scrollIntoViewIfNeeded(); const b = await loc.boundingBox(); await scrollBy((b.y - offset * Z) / Z, ms); }
async function type(loc, text, delay = 28) { await click(loc, 450); await loc.pressSequentially(text, { delay }); }
async function scene(id, fn) { const start = now(); marks[id] = start; console.log("scene", id, start.toFixed(2)); await fn(); const end = start + timing[id].dur + PAD; const left = end - now(); if (left > 0) await sleep(left * 1000); else console.log("  scene", id, "overran by", (-left).toFixed(2), "s"); }

// intro card
await page.goto(BASE + "#/"); await page.evaluate(async () => { (await import("/@fs/home/user/VistaDex-Chronicles/prototype/config.js")).CONFIG.PROXY_URL = ""; });
await page.getByRole("heading", { name: /already died once/ }).waitFor(); await sleep(400);

const BOX = (x, y, w, h) => ({ x: x * Z, y: y * Z, width: w * Z, height: h * Z });
const up = (loc, n) => loc.locator("xpath=" + Array(n).fill("..").join("/"));
const clip = async (loc, maxH) => { const b = await loc.boundingBox(); return maxH ? { ...b, height: Math.min(b.height, maxH * Z) } : b; };
await scene("home", async () => {
  wide(); await moveTo(560, 360, 900); await sleep(1200);
  cam(BOX(150, 200, 620, 260), 1.45); await sleep(3300);
  cam(BOX(800, 150, 500, 500), 1.35); await moveTo(1030, 330, 1200); await sleep(3400);
  wide(); await scrollBy(560, 1600); await sleep(2600); await scrollBy(-560, 1200); await sleep(400);
  await point(page.locator("[data-control=home_try_demo]"), 800, 1.6);
});
await scene("form", async () => {
  await click(page.locator("[data-control=home_try_demo]"), 300, 1.6);
  wide(); await page.getByRole("button", { name: "Use without recording" }).waitFor(); await sleep(900);
  const nr = page.getByRole("button", { name: "Use without recording" }); cam(await nr.boundingBox(), 1.5); await sleep(1300);
  await click(nr, 900, 1.5);
  await page.locator("#field-title").waitFor(); wide(); await sleep(500);
  await type(page.locator("#field-title"), "MinuteMate", 70);
  await type(page.locator("#field-pitch"), "An AI notetaker that joins video calls and writes the minutes.", 12);
  await click(page.locator("#field-problem"), 450); await page.locator("#field-problem").fill("No existing tool transcribes video meetings automatically, and none of the big video-call platforms offers built-in transcription."); await sleep(500);
  await click(page.locator("#field-solution"), 450); await page.locator("#field-solution").fill("A bot that joins Zoom, Meet and Teams calls and writes minutes. Sales teams will pay $20 per seat per month."); await sleep(500);
});
await scene("run", async () => {
  await click(page.locator("[data-control=industry_toggle][data-control-value='AI/ML']"), 650, 1.4);
  await click(page.locator("[data-control=industry_toggle][data-control-value='SaaS/B2B']"), 400, 1.4);
  await click(page.locator("[data-control=role_select][data-control-value=founder]"), 650, 1.4);
  await click(page.locator("[data-control=market_toggle][data-control-value=USA]"), 650, 1.4);
  await sleep(400);
  await click(page.locator("[data-control=run_screening]"), 700, 1.6);
  await page.getByRole("heading", { name: "Screening your idea" }).waitFor().catch(() => {});
  wide(); await moveTo(1300, 760, 900);
});
await scene("mock", async () => {
  await page.getByRole("heading", { name: "Your report" }).waitFor({ timeout: 30000 }); await sleep(600);
  const note = page.getByText("Before you rely on this").first();
  await scrollToEl(note, 140, 1200); cam(await clip(up(note, 2)), 1.5); await sleep(3200);
  wide(); await scrollToEl(page.getByText("Claims & evidence").first(), 120, 1300); await sleep(1800);
  await click(page.locator("[data-control=nav_reports]").first(), 900, 1.5);
  wide(); await page.locator("[data-control=reports_samples]").waitFor(); await sleep(400);
  await point(page.locator("[data-control=reports_samples]"), 700, 1.6);
  await page.locator("[data-control=reports_samples]").selectOption("15"); await sleep(800);
  const card = page.locator("article, li").filter({ hasText: "MinuteMate" }).filter({ hasText: "Open report" }).last();
  wide(); await scrollToEl(card, 200, 1300); await sleep(300);
  cam(await card.boundingBox(), 1.5); await click(card.locator("[data-control=reports_open]"), 700, 0, true);
});
await scene("score", async () => {
  await page.getByText("Before you rely on this").first().waitFor(); wide(); await sleep(300);
  await scrollToEl(page.getByText("Before you rely on this").first(), 150, 1000); await sleep(600);
  const sc = page.getByText("VISTADEX SCORE", { exact: false }).first();
  cam(await clip(up(sc, 1)), 1.6); await sleep(2200);
  const how = page.getByRole("button", { name: /How this was calculated/ }).first();
  await scrollToEl(how, 380, 900); await sleep(900);
  await click(how, 700, 1.7); await sleep(900);
  cam(BOX(500, 250, 700, 520), 1.35);
  await scrollBy(330, 1500); await sleep(2200); await scrollBy(330, 1500); await sleep(2100); await scrollBy(330, 1500);
});
await scene("claims", async () => {
  wide(); await click(page.locator("[data-control=report_section_jump]").filter({ hasText: "Claims" }).first(), 800, 1.4);
  wide(); await sleep(1400);
  const c1 = page.getByText("No existing tool transcribes video meetings automatically.").first();
  await scrollToEl(c1, 200, 900);
  const card1 = await clip(up(c1, 4), 420);
  cam(card1, 1.45); await point(c1, 900, 0, true); await sleep(2400);
  await click(page.getByRole("button", { name: /Show sources/ }).first(), 800, 1.6); await sleep(700);
  const q = page.getByText(/Otter transcribes every meeting/).first(); await point(q, 900, 1.7); await sleep(2400);
  wide(); await scrollBy(200, 900);
});
await scene("leads", async () => {
  await click(page.locator("[data-control=report_section_jump]").filter({ hasText: "Leads" }).first(), 800, 1.4);
  const lt = page.getByText("Products already doing something similar").first(); await sleep(500);
  cam(await clip(up(lt, 1), 380), 1.4); await sleep(2400);
  wide(); await scrollBy(250, 1000); await sleep(500);
  await click(page.locator("[data-control=report_section_jump]").filter({ hasText: "Objections" }).first(), 800, 1.4);
  wide(); await sleep(900); cam(BOX(560, 120, 1000, 600), 1.25); await scrollBy(300, 1300);
});
await scene("bigtech", async () => {
  await click(page.locator("[data-control=report_section_jump]").filter({ hasText: "Big Tech" }).first(), 800, 1.4);
  wide(); await sleep(600); cam(BOX(560, 100, 1000, 560), 1.3); await sleep(2300);
  await click(page.locator("[data-control=report_section_jump]").filter({ hasText: "Legal" }).first(), 800, 1.4);
  await sleep(700); await point(page.getByText("Not available in this version yet").first(), 900, 1.6);
});
await scene("close", async () => {
  wide(); await click(page.locator("[data-control=nav_reports]").first(), 900, 1.5); wide(); await sleep(1300);
  await scrollBy(420, 1500); await sleep(1300); await scrollBy(-420, 1200);
  await click(page.locator("[data-control=nav_home]").first(), 900, 1.5); wide(); await sleep(400); await moveTo(1300, 200, 800);
});
marks.end = now();
await cdp.send("Page.stopScreencast"); await sleep(300); await ctx.close(); await browser.close();
fs.writeFileSync(`${D}/marks.json`, JSON.stringify({ T0: T0 / 1000, marks, frames, focus, W: W * Z, H: H * Z }, null, 1)); console.log(frames.length, "frames", marks);

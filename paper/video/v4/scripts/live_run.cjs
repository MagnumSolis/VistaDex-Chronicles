// Live run on vistadex-app.pages.dev, screencast in real time. Asserts zero POST /events.
const { chromium } = require("playwright"); const fs = require("fs");
const OUT = process.argv[2] || "rec/run1"; const IDEA = JSON.parse(fs.readFileSync(process.argv[3] || "idea-minutemate.json", "utf8"));
const W = 1600, H = 900, Z = 1.25;
(async () => {
  fs.mkdirSync(OUT + "/frames", { recursive: true });
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: W, height: H } });
  await ctx.addInitScript(z => { const f = () => { if (document.body) document.body.style.zoom = String(z); else requestAnimationFrame(f); }; f(); }, Z);
  await ctx.addInitScript(() => {
    const mk = () => { if (document.getElementById("__cur")) return; const c = document.createElement("div"); c.id = "__cur";
      c.innerHTML = '<svg width="34" height="34" viewBox="0 0 24 24"><path d="M4 2l15 10.5-6.6 1.2 3.9 7.3-2.9 1.5-3.9-7.4L4 20z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
      Object.assign(c.style, { position: "fixed", left: "-60px", top: "-60px", zIndex: 2147483647, pointerEvents: "none", transform: "translate(-3px,-2px)", zoom: "1" });
      document.documentElement.appendChild(c);
      addEventListener("mousemove", e => { c.style.left = e.clientX + "px"; c.style.top = e.clientY + "px"; }, true); };
    if (document.readyState === "loading") addEventListener("DOMContentLoaded", mk); else mk(); });
  const page = await ctx.newPage(); const net = []; const T0 = Date.now(); const now = () => (Date.now() - T0) / 1000;
  page.on("request", r => { if (!/\/assets\/|fonts/.test(r.url())) net.push({ t: now(), m: r.method(), u: r.url() }); });
  const marks = []; const mark = (k, extra) => { marks.push({ k, t: now(), ...extra }); console.log(k, now().toFixed(1)); };
  const cdp = await ctx.newCDPSession(page); const frames = []; let fi = 0;
  cdp.on("Page.screencastFrame", f => { const n = `f${String(fi++).padStart(6, "0")}.jpg`; fs.writeFileSync(`${OUT}/frames/${n}`, Buffer.from(f.data, "base64")); frames.push({ n, ts: f.metadata.timestamp }); cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }).catch(() => {}); });
  const sleep = ms => page.waitForTimeout(ms);
  async function moveTo(loc, steps = 40) { await loc.scrollIntoViewIfNeeded(); const bb = await loc.boundingBox(); const x = bb.x + Math.min(bb.width / 2, 70), y = bb.y + bb.height / 2; await page.mouse.move(x, y, { steps }); return { x, y }; }
  async function click(loc, name) { const p = await moveTo(loc); await sleep(250); mark("click", { name, x: p.x, y: p.y }); await page.mouse.down(); await sleep(70); await page.mouse.up(); await sleep(250); }
  await page.goto("https://vistadex-app.pages.dev/#/screen"); await page.getByRole("button", { name: "Use without recording" }).waitFor(); await sleep(800);
  await page.mouse.move(800, 450);
  await cdp.send("Page.startScreencast", { format: "jpeg", quality: 92, maxWidth: W, maxHeight: H, everyNthFrame: 1 });
  mark("welcome"); await sleep(1500);
  await click(page.getByRole("button", { name: "Use without recording" }), "no_record");
  await page.locator("#field-title").waitFor(); mark("form"); await sleep(900);
  for (const f of ["title", "pitch"]) { await click(page.locator("#field-" + f), f); mark("type_" + f); await page.locator("#field-" + f).pressSequentially(IDEA[f], { delay: f === "title" ? 90 : 35 }); await sleep(500); }
  for (const f of ["problem", "solution", "moat"]) { if (!IDEA[f]) continue; await click(page.locator("#field-" + f), f); await page.locator("#field-" + f).fill(IDEA[f]); mark("filled_" + f); await sleep(600); }
  for (const v of IDEA.industry) await click(page.locator(`[data-control=industry_toggle][data-control-value='${v}']`), "ind_" + v);
  await click(page.locator(`[data-control=role_select][data-control-value=${IDEA.role}]`), "role");
  for (const v of IDEA.markets) await click(page.locator(`[data-control=market_toggle][data-control-value='${v}']`), "mkt_" + v);
  await sleep(600); await click(page.locator("[data-control=run_screening]"), "run"); mark("run");
  await page.getByRole("heading", { name: "Your report" }).waitFor({ timeout: 300000 }); mark("report");
  await sleep(4000); await page.mouse.move(1500, 120, { steps: 30 }); await sleep(1500);
  await cdp.send("Page.stopScreencast"); mark("end");
  await ctx.storageState({ path: OUT + "/state.json" });
  fs.writeFileSync(OUT + "/report-url.txt", page.url());
  const ev = net.filter(r => r.m === "POST" && /\/events/.test(r.u));
  fs.writeFileSync(OUT + "/log.json", JSON.stringify({ T0, marks, frames, net }, null, 1));
  console.log("POST /events:", ev.length, "| requests:", net.map(r => r.m + " " + r.u.replace(/\?.*/, "")).filter((v, i, a) => a.indexOf(v) === i).join(", "));
  await b.close(); if (ev.length) process.exit(3);
})();

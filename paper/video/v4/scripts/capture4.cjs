// Deterministic shots from the live report: y-grid scroll frames and stills, 1280x720 CSS px at dsf 2.
const { chromium } = require("playwright"); const fs = require("fs");
const R = "rec/run1", OUT = "shots4", DSF = 2, STEP = 4;
const URL = fs.readFileSync(R + "/report-url.txt", "utf8").trim();
const meta = {};
(async () => {
  const b = await chromium.launch(); const posts = [];
  const mk = async (state = true) => { const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: DSF, ...(state ? { storageState: R + "/state.json" } : {}) });
    await ctx.addInitScript(() => { const s = document.createElement("style"); s.textContent = "*{caret-color:transparent!important;scroll-behavior:auto!important}"; (document.head||document.documentElement).appendChild(s); });
    const p = await ctx.newPage(); p.on("request", r => { if (r.method() === "POST") posts.push(r.url()); }); return p; };
  const box = async (p, loc) => { let bb = null; try { bb = await loc.locator("visible=true").last().boundingBox({ timeout: 3000 }); } catch { console.log("  no box"); } return bb && { x: +bb.x.toFixed(1), y: +bb.y.toFixed(1), w: +bb.width.toFixed(1), h: +bb.height.toFixed(1) }; };
  const docY = async (p, loc) => (await loc.locator("visible=true").first().boundingBox()).y + await p.evaluate(() => scrollY);
  const shotDir = n => { fs.mkdirSync(`${OUT}/${n}`, { recursive: true }); return `${OUT}/${n}`; };
  async function still(p, name, boxes = {}) { const d = shotDir(name); await p.waitForTimeout(400); await p.screenshot({ path: `${d}/still.jpg`, type: "jpeg", quality: 92 });
    const bx = {}; for (const [k, loc] of Object.entries(boxes)) bx[k] = await box(p, loc); meta[name] = { type: "still", scrollY: await p.evaluate(() => scrollY), boxes: bx }; console.log("still", name); }
  async function seg(p, name, y0, y1, boxesAtEnd = {}) { const d = shotDir(name); const n = Math.max(1, Math.round(Math.abs(y1 - y0) / STEP)); 
    for (let i = 0; i <= n; i++) { const y = Math.round(y0 + (y1 - y0) * i / n); await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(i === 0 ? 400 : 60);
      await p.screenshot({ path: `${d}/s${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 90 }); }
    const realEnd = await p.evaluate(() => scrollY); const bx = {}; for (const [k, loc] of Object.entries(boxesAtEnd)) bx[k] = await box(p, loc);
    meta[name] = { type: "scroll", y0, y1, realEnd, frames: n + 1, step: STEP, boxesAtEnd: bx }; console.log("seg", name, n + 1); }
  const to = async (p, loc, off) => { const y = await docY(p, loc); await p.evaluate(y => scrollTo(0, y), Math.max(0, y - off)); await p.waitForTimeout(300); return Math.max(0, Math.round(y - off)); };

  // Home
  let p = await mk(); await p.goto("https://vistadex-app.pages.dev/#/"); await p.waitForLoadState("networkidle"); await p.waitForTimeout(1200);
  await still(p, "02-home"); await seg(p, "02-home-scroll", 0, 560);
  // Welcome (no state)
  const pw = await mk(false); await pw.goto("https://vistadex-app.pages.dev/#/screen"); await pw.getByRole("button", { name: "Use without recording" }).waitFor(); await pw.waitForTimeout(800);
  await still(pw, "03-welcome", { norec: pw.getByRole("button", { name: "Use without recording" }) });
  const yNo = await to(pw, pw.getByRole("button", { name: "Use without recording" }), 420); await still(pw, "03-welcome-btn", { norec: pw.getByRole("button", { name: "Use without recording" }), what: pw.getByText("What we record").first() });
  await pw.context().close();
  // Report
  await p.goto(URL); await p.reload(); await p.getByRole("heading", { name: "Your report" }).waitFor(); await p.waitForTimeout(1500);
  await still(p, "01-report-top", { title: p.getByRole("heading", { name: "Your report" }) });
  const summaryTab = p.getByText("Before you rely on this").first();
  const ySum = Math.round(await docY(p, p.getByRole("heading", { name: "Summary" }).first()) - 92);
  await seg(p, "06-summary-in", 0, ySum, { rely: summaryTab.locator(".."), score: p.getByText("VISTADEX SCORE").first().locator(".."), tiles: p.getByText("Contradicted").first().locator("../..") });
  await still(p, "06-summary", { rely: summaryTab.locator(".."), relyText: p.getByText(/We checked 4 claims against 9/).first(), score: p.getByText("VISTADEX SCORE").first().locator(".."), how: p.getByRole("button", { name: /How this was calculated/ }).first(), tiles: p.locator("text=Contradicted").first() });
  // Breakdown
  const how = p.getByRole("button", { name: /How this was calculated/ }).first(); await how.click(); await p.waitForTimeout(900);
  await still(p, "07-breakdown-open", { how });
  const yHow = Math.round(await docY(p, how) - 90);
  const yHowEnd = yHow + 1500;
  await seg(p, "07-breakdown-scroll", await p.evaluate(() => scrollY), yHow + 0);
  await still(p, "07-breakdown-a", {});
  await seg(p, "07-breakdown-scroll2", yHow, yHow + 1100);
  await still(p, "07-breakdown-b", {});
  fs.writeFileSync(OUT + "/breakdown-text.txt", await p.locator("main").innerText());
  // Claims (fresh)
  await p.goto(URL); await p.reload(); await p.getByRole("heading", { name: "Your report" }).waitFor(); await p.waitForTimeout(1200);
  const yClaims = Math.round(await docY(p, p.getByRole("heading", { name: /Claims & evidence/ }).first()) - 92);
  await p.evaluate(y => scrollTo(0, y), ySum); await p.waitForTimeout(300);
  const c1 = p.getByText("No existing tool transcribes video meetings automatically").first();
  await seg(p, "08-claims-in", ySum, yClaims);
  const card = n => p.locator("div,article,li").filter({ hasText: n }).filter({ hasText: "WHY THIS STATUS" }).filter({ hasNotText: "Claims & evidence" }).last();
  await still(p, "08-claims", { c1: card("No existing tool transcribes video meetings automatically"), c2: card("None of the big video-call platforms"), tag1: p.getByText("Contradicted", { exact: true }).nth(2), why1: p.getByText("WHY THIS STATUS").first().locator(".."), src1: p.getByText("3 independent sources").first(), show1: p.getByRole("button", { name: /Show sources \(4\)/ }) });
  const yC4 = Math.round(await docY(p, p.getByText("Sales teams will pay $20")) - 330);
  await seg(p, "08-claims-scroll", yClaims, yC4, { c3: card("Teams lose decisions"), c4: card("Sales teams will pay $20"), tag3: p.getByText("Unverified", { exact: true }).last(), tag4: p.getByText("Confirmed", { exact: true }).last() });
  await still(p, "08-claims-34", { c3: card("Teams lose decisions"), c4: card("Sales teams will pay $20") });
  // Sources on claim 1
  await p.evaluate(y => scrollTo(0, y), yClaims); await p.waitForTimeout(300);
  const show = p.getByRole("button", { name: /Show sources \(4\)/ });
  await still(p, "09-sources-before", { show, c1: card("No existing tool transcribes video meetings automatically") });
  await show.click(); await p.waitForTimeout(900);
  await still(p, "09-sources-after", { show: p.getByRole("button", { name: /Hide sources/ }).first() });
  const ySrc = Math.round(await docY(p, p.getByRole("button", { name: /Hide sources/ }).first()) - 160);
  await seg(p, "09-sources-scroll", yClaims, ySrc);
  await still(p, "09-sources", {});
  fs.writeFileSync(OUT + "/sources-text.txt", await p.locator("main").innerText());
  // Leads, objections, Big Tech, legal, market (fresh)
  await p.goto(URL); await p.reload(); await p.getByRole("heading", { name: "Your report" }).waitFor(); await p.waitForTimeout(1200);
  const yOf = async re => Math.round(await docY(p, p.getByRole("heading", { name: re }).first()) - 92);
  const yLeads = await yOf(/^Leads to check/), yObj = await yOf(/^Objections/), yBT = await yOf(/^Big Tech risk/), yLegal = await yOf(/^Legal/), yMkt = await yOf(/^Market/);
  await p.evaluate(y => scrollTo(0, y), yLeads); await still(p, "10-leads", { similar: p.getByText("Products already doing something similar").nth(1) });
  const yGy = Math.round(await docY(p, p.getByRole("heading", { name: "Startups that shut down" })) - 90);
  await seg(p, "10-leads-scroll", yLeads, yGy); await still(p, "10-graveyard", { lead1: p.locator("div,article,li").filter({ hasText: "Conductor Cloud" }).filter({ hasText: "LEAD TO CHECK" }).filter({ hasNotText: "Sora" }).last(), cause1: p.getByText("CAUSE OF DEATH").first().locator(".."), overlap1: p.getByText(/Weak word overlap/).first(), words1: p.getByText("HOW IT OVERLAPS").first().locator("..") });
  await p.evaluate(y => scrollTo(0, y), yObj); await still(p, "11-objections", {});
  await seg(p, "11-objections-scroll", yObj, yObj + 520); await still(p, "11-objections-b", {});
  await p.evaluate(y => scrollTo(0, y), yBT); await still(p, "12-bigtech", { badge: p.getByText("Medium risk").first() });
  await seg(p, "12-bigtech-legal", yBT, yLegal); await still(p, "12-legal", {});
  const yRule = Math.round(await docY(p, p.getByText("Rules that may apply")) - 120);
  await seg(p, "12-legal-rule", yLegal, yRule); await still(p, "12-legal-rule", { one: p.getByText("Named by one source only: check it").first() });
  await p.evaluate(y => scrollTo(0, y), yMkt); await still(p, "12-market", { one: p.getByText("ONE SOURCE").first(), sam: p.getByText(/Needs your own assumptions/).first() });
  // Reports page
  await p.goto("https://vistadex-app.pages.dev/#/reports"); await p.waitForTimeout(2000); await still(p, "13-reports", { card: p.getByText("MinuteMate").first() });
  fs.writeFileSync(OUT + "/meta.json", JSON.stringify(meta, null, 1));
  console.log("POSTs:", posts.filter(u => /events/.test(u)).length, posts); await b.close();
})();

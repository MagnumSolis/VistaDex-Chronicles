// Capture the live-site report used for Figure 1.
//
//   node paper/scripts/capture_fig1.cjs <shots dir outside the repo> [viewport width, default 1024]
//
// Opens https://vistadex-app.pages.dev/, answers the Welcome notice with "Use without recording" (so nothing is
// logged), shows the hand-checked sample reports, opens MinuteMate, expands the first claim's sources and saves a
// full-page screenshot at deviceScaleFactor 2 as full-<width>.png. Fails if the page sent any POST request
// (e.g. /events), so the capture never enters the study data. Then run paper/scripts/make_fig1.py <shots dir>.
const { chromium } = require('playwright');
(async () => {
  const [dir, width = '1024'] = process.argv.slice(2);
  if (!dir) { console.error('usage: capture_fig1.cjs <shots dir> [width]'); process.exit(2); }
  const W = Number(width);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: 900 }, deviceScaleFactor: 2 });
  const posts = [];
  p.on('request', r => { if (r.method() === 'POST') posts.push(r.url()); });
  await p.goto('https://vistadex-app.pages.dev/#/reports', { waitUntil: 'networkidle' });
  await p.click('[data-control=welcome_no_recording]'); await p.waitForTimeout(800);
  await p.selectOption('[data-control=reports_samples]', '15'); await p.waitForTimeout(1000);
  // open the MinuteMate card: the smallest element that names it and holds an "Open report" button
  const opens = p.locator('[data-control=reports_open]');
  let idx = -1;
  for (let i = 0; i < await opens.count(); i++) {
    const t = await opens.nth(i).evaluate(e => { let n = e; while (n && !(n.innerText || '').includes('Sample report')) n = n.parentElement; return n ? n.innerText : ''; });
    if (/MinuteMate/.test(t)) { idx = i; break; }
  }
  if (idx < 0) throw new Error('MinuteMate sample not found');
  await opens.nth(idx).click();
  await p.waitForTimeout(2500);
  await p.locator('[data-control=sources_toggle]').first().click(); await p.waitForTimeout(600);
  const boxes = await p.$$eval('section[id^=section-]', els => els.map(e => {
    const r = e.getBoundingClientRect();
    return `${e.id} ${Math.round(r.x)},${Math.round(r.y + scrollY)} ${Math.round(r.width)}x${Math.round(r.height)}`;
  }));
  console.log(boxes.join('\n'));
  await p.screenshot({ path: `${dir}/full-${W}.png`, fullPage: true });
  await b.close();
  if (posts.length) { console.error('POST requests were sent:', posts); process.exit(1); }
  console.log('no POST requests; saved', `${dir}/full-${W}.png`);
})();

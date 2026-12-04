/* popout_probe.js - a slot front end in Engine's window sizes, headless, with numbers for what is cut off.

   Engine's Popout S (400x225) and Popout L (800x450) are a small iframe on a DESKTOP page. So this uses plain desktop
   viewports (isMobile false, no touch). A phone emulation - including the Claude browser pane's resize_window below
   768 px wide - makes the game take its phone tier, and the shots no longer show what the reviewer sees.

   For every size it shoots and measures:
     _intro      the loading screen (only sizes with intro: true), and the text on it (should be empty: wordmark + bar)
     _features   the intro / "click to play" cards: a picture, title or words cut off at a card's top or bottom, a card
                 off the window or over the title or the button, the px the words are read at (zoom included)
     _bonus      the bonus-buy panel: off the window, a button or price outside its card, a card running into the
                 balance/bet bar, a card's foot overflowing; then at the TOP bet (_bonus_top) and with a card armed
                 (_bonus_armed)

   usage:   node popout_probe.js <outDir> [http://localhost:8866] [popS,popL,...]  > report.json
   env:     PLAYWRIGHT   path to a playwright package (default: require("playwright"))
            PROBE_CUR    the currency suffix for the mock's session (default CNY: long figures, e.g. CN¥400,000.00)

   The selectors (SEL) are the Shark Drift skeleton's (2026-12, built on the Screamware front end). Sister games name
   their bonus cards differently - check SEL against the game before trusting a clean report. A transformed child
   (a breathing CONFIRM key) shows as 2-4 px of "foot overflow": scrollWidth counts transformed overflow. */
const path = require("path"), fs = require("fs");
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
const OUT = process.argv[2], BASE = process.argv[3] || "http://localhost:8866", ONLY = process.argv[4];
if (!OUT) { console.error("usage: node popout_probe.js <outDir> [base] [popS,popL,...]"); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });

const SEL = {
  intro: "#intro",
  features: ".features", featuresUp: ".features.up", featuresGo: ".features .fhit",
  fTitle: ".features .ftitle", fButton: ".features .fcont .ftxt",
  fCard: ".features .fbox", fCardInner: ".fin", fCardParts: ".ficon, h3, p", fCardTitle: "h3",
  bonusOpen: "#bonusBtn", bonusPop: "#bonusWrap .bonuspop", bonusPanel: "#bonusWrap .sdshop", bonusBar: "#bonusWrap .sdshopbar",
  bonusRow: "#bshopRow", bonusKey: ".sdcbtn", bonusPriceSmall: ".sdcprice small", bonusPrice: ".sdcprice b", bonusFoot: ".sdcfoot",
  bonusDesc: "#bonusWrap .sdcdesc", betVal: "#bonusBetVal", betUp: "#bonusBetUp", betDown: "#bonusBetDown",
  armCard: '#bonusWrap .sdc[data-mode="premium"] .sdcbtn',
};
const SIZES = [
  { name: "popS", w: 400, h: 225, dpr: 3, intro: true },
  { name: "popL", w: 800, h: 450, dpr: 2 },
  { name: "laptop", w: 1366, h: 650, dpr: 1 },
  { name: "desk1600", w: 1600, h: 900, dpr: 1, intro: true },
  { name: "desk1024", w: 1024, h: 768, dpr: 1 },
  { name: "phoneL", w: 844, h: 390, dpr: 3, mobile: true },
  { name: "phoneP", w: 390, h: 844, dpr: 3, mobile: true },
  { name: "popS_social", w: 400, h: 225, dpr: 3, cur: "XSC", social: true },
];
const IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1";

function measureBonus(S) {
  const R = el => el.getBoundingClientRect(), d = document, q = s => d.querySelector(s);
  const pop = q(S.bonusPop), shop = q(S.bonusPanel), bar = q(S.bonusBar), problems = [];
  const s = R(shop), b = R(bar);
  if (s.left < -0.5 || s.top < -0.5 || s.right > innerWidth + 0.5 || s.bottom > innerHeight + 0.5) problems.push(`panel off the window ${[s.left, s.top, s.right, s.bottom].map(v => v.toFixed(1))}`);
  const kids = [...q(S.bonusRow).children];
  const cards = kids.map(c => {
    const r = R(c), k = R(c.querySelector(S.bonusKey)), m = R(c.querySelector(S.bonusPriceSmall)), p = R(c.querySelector(S.bonusPrice)), foot = c.querySelector(S.bonusFoot);
    const name = c.dataset.mode || c.className;
    if (k.right > r.right + .5 || k.left < r.left - .5 || k.bottom > r.bottom + .5) problems.push(`${name}: key outside its card`);
    if (m.bottom > r.bottom + .5 || p.right > r.right + .5) problems.push(`${name}: price outside its card`);
    if (r.bottom > b.top + .5) problems.push(`${name}: card runs into the bar (${(r.bottom - b.top).toFixed(1)} px)`);
    if (foot.scrollWidth > foot.clientWidth + 1) problems.push(`${name}: foot overflows ${foot.scrollWidth - foot.clientWidth}px`);
    return { mode: name, key: c.querySelector(S.bonusKey).textContent, price: c.querySelector(S.bonusPrice).textContent, w: +r.width.toFixed(1), h: +r.height.toFixed(1) };
  });
  const desc = q(S.bonusDesc);
  return { scale: pop.style.scale || "1", layoutW: shop.offsetWidth, shown: [s.width, s.height].map(v => +v.toFixed(1)),
           gapToBar: +(b.top - Math.max(...kids.map(c => R(c).bottom))).toFixed(1),
           descPx: desc ? +(parseFloat(getComputedStyle(desc).fontSize) * (+pop.style.scale || 1)).toFixed(1) : null,
           bet: q(S.betVal) ? q(S.betVal).textContent : null, cards, problems };
}

function measureFeatures(S) {
  const d = document, R = el => el.getBoundingClientRect(), q = s => d.querySelector(s), problems = [];
  const wrap = q(S.features), zoom = parseFloat(getComputedStyle(wrap.firstElementChild || wrap).zoom) || 1;
  const title = q(S.fTitle) ? R(q(S.fTitle)) : null, go = R(q(S.fButton));
  const cards = [...d.querySelectorAll(S.fCard)].map(b => {
    const r = R(b), inner = R(b.querySelector(S.fCardInner) || b), name = (b.querySelector(S.fCardTitle) || b).textContent.trim().slice(0, 24);
    for (const e of b.querySelectorAll(S.fCardParts)) {
      if (getComputedStyle(e).display === "none") continue;
      const p = R(e);
      if (p.top < inner.top - .5 || p.bottom > inner.bottom + .5) problems.push(`${name}: ${e.className || e.tagName} cut off (${(inner.top - p.top).toFixed(1)} top / ${(p.bottom - inner.bottom).toFixed(1)} bottom)`);
    }
    if (r.left < 0 || r.right > innerWidth || r.top < 0 || r.bottom > innerHeight) problems.push(`${name}: card off the window`);
    if (title && r.top < title.bottom - 1) problems.push(`${name}: card over the title (${(title.bottom - r.top).toFixed(1)} px)`);
    if (r.bottom > go.top + 1) problems.push(`${name}: card over the play button (${(r.bottom - go.top).toFixed(1)} px)`);
    const p = [...b.querySelectorAll("p")].find(e => getComputedStyle(e).display !== "none");
    return { name, w: +r.width.toFixed(1), h: +r.height.toFixed(1), words: p ? p.className || "p" : "(none)",
             wordsPx: p ? +(parseFloat(getComputedStyle(p).fontSize) * zoom).toFixed(1) : 0 };
  });
  if (go.bottom > innerHeight + .5) problems.push("play button off the window");
  if (title && title.top < -.5) problems.push("title off the window");
  return { zoom, cards, problems };
}

(async () => {
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"] });
  const report = {};
  for (const Z of SIZES) {
    if (ONLY && !ONLY.split(",").includes(Z.name)) continue;
    const ctx = await browser.newContext({ viewport: { width: Z.w, height: Z.h }, deviceScaleFactor: Z.dpr, isMobile: !!Z.mobile, hasTouch: !!Z.mobile, ...(Z.mobile ? { userAgent: IPHONE } : {}) });
    const p = await ctx.newPage(), errs = [], R = report[Z.name] = { errs };
    p.on("pageerror", e => errs.push("pageerror " + e.message));
    p.on("console", m => { if (["error", "warning"].includes(m.type()) && !/swiftshader|GPU stall|WebGL|GroupMarker|AudioContext/i.test(m.text())) errs.push(m.type() + " " + m.text()); });
    p.on("requestfailed", r => errs.push("failed " + r.url()));
    p.on("response", r => { if (r.status() >= 400) errs.push(r.status() + " " + r.url()); });
    const cur = Z.cur || process.env.PROBE_CUR || "CNY";
    await p.goto(`${BASE}/index.html?sessionID=probe${Z.name}${Date.now()}@${cur}&rgs_url=${encodeURIComponent(BASE)}&lang=en&device=${Z.mobile ? "mobile" : "desktop"}${Z.social ? "&social=true" : ""}`);
    if (Z.intro) {
      await p.waitForTimeout(2600);
      await p.screenshot({ path: path.join(OUT, `${Z.name}_intro.png`) });
      R.introText = await p.evaluate(sel => { const i = document.querySelector(sel); return i ? i.innerText.replace(/\s+/g, " ").trim() : "(gone)"; }, SEL.intro);
    }
    await p.waitForSelector(SEL.featuresUp, { timeout: 45000 });
    await p.waitForTimeout(1800);   // the cards' drop-in has landed
    await p.screenshot({ path: path.join(OUT, `${Z.name}_features.png`) });
    R.features = await p.evaluate(measureFeatures, SEL);
    await p.evaluate(sel => (document.querySelector(sel) || document.querySelector(".features")).click(), SEL.featuresGo);
    await p.waitForTimeout(1600);
    if (!(await p.$(SEL.bonusOpen))) { await ctx.close(); continue; }
    await p.evaluate(sel => document.querySelector(sel).click(), SEL.bonusOpen);
    await p.waitForTimeout(2600);
    R.open = await p.evaluate(measureBonus, SEL);
    await p.screenshot({ path: path.join(OUT, `${Z.name}_bonus.png`) });
    const step = async sel => { for (let i = 0; i < 60; i++) { if (await p.evaluate(s => { const u = document.querySelector(s); if (!u || u.disabled) return true; u.click(); return false; }, sel)) break; await p.waitForTimeout(60); } };
    await step(SEL.betUp); await p.waitForTimeout(1200);
    R.top = await p.evaluate(measureBonus, SEL);
    await p.screenshot({ path: path.join(OUT, `${Z.name}_bonus_top.png`) });
    await step(SEL.betDown); await p.waitForTimeout(1000);
    if (await p.$(SEL.armCard)) {
      await p.evaluate(sel => document.querySelector(sel).click(), SEL.armCard);
      await p.waitForTimeout(700);
      R.armed = await p.evaluate(measureBonus, SEL);
      await p.screenshot({ path: path.join(OUT, `${Z.name}_bonus_armed.png`) });
    }
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify(report, null, 1));
})().catch(e => { console.error(e); process.exit(1); });

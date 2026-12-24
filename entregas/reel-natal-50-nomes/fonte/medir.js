// Mede cada texto visivel em todos os quadros (30 fps) contra a area segura.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + process.argv[2]);
  await pg.evaluate(() => document.fonts.ready);
  await pg.waitForTimeout(300);
  const res = await pg.evaluate(() => {
    const tl = window.__timelines.main;
    const clips = [...document.querySelectorAll('[data-start]')].filter(e => e.id !== 'root' && e.tagName !== 'AUDIO');
    const view = document.getElementById('wheelView');
    const SAFE = { l: 54, r: 950, t: 150, b: 1536 };
    const worst = {}; let fora = 0, n = 0; const ex = [];
    const leaves = [];
    for (const c of clips) {
      if (c.id === 'fundo' || c.id === 'fim') continue;
      const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
      const seen = new Set();
      while (w.nextNode()) { const t = w.currentNode; if (t.nodeValue.trim() && !seen.has(t.parentElement)) { seen.add(t.parentElement); leaves.push([c, t.parentElement]); } }
    }
    function op(el) { let o = 1; for (let e = el; e && e.id !== 'root'; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; }
    for (let f = 0; f <= Math.round(35.2 * 30); f++) {
      const t = f / 30; tl.seek(t, false);
      for (const [c, el] of leaves) {
        const s = parseFloat(c.dataset.start), d = parseFloat(c.dataset.duration);
        if (t < s || t >= s + d) continue;
        if (op(el) < 0.04) continue;
        let r;
        if (el.classList.contains('strip') || el.classList.contains('glau')) r = el.getBoundingClientRect();
        else { const rg = document.createRange(); rg.selectNodeContents(el); r = rg.getBoundingClientRect(); }
        let L = r.left, R = r.right, T = r.top, B = r.bottom;
        if (view.contains(el)) { const v = view.getBoundingClientRect(); T = Math.max(T, v.top); B = Math.min(B, v.bottom); if (B <= T) continue; }
        const od = document.getElementById('odo'); if (od.contains(el)) { const v = od.getBoundingClientRect(); T = Math.max(T, v.top); B = Math.min(B, v.bottom); if (B <= T) continue; }
        n++;
        const key = el.id || el.className + ':' + el.textContent.trim().slice(0, 18);
        const w = worst[key] || (worst[key] = { l: 9999, r: 0, t: 9999, b: 0 });
        w.l = Math.min(w.l, L); w.r = Math.max(w.r, R); w.t = Math.min(w.t, T); w.b = Math.max(w.b, B);
        if (L < SAFE.l || R > SAFE.r || T < SAFE.t || B > SAFE.b) { fora++; if (ex.length < 12) ex.push([t.toFixed(2), key, Math.round(L), Math.round(R), Math.round(T), Math.round(B)]); }
      }
    }
    let g = { l: 9999, r: 0, t: 9999, b: 0 };
    for (const k in worst) { const w = worst[k]; g.l = Math.min(g.l, w.l); g.r = Math.max(g.r, w.r); g.t = Math.min(g.t, w.t); g.b = Math.max(g.b, w.b); }
    const top = Object.entries(worst).sort((a, b) => b[1].r - a[1].r).slice(0, 6).map(([k, w]) => [k, Math.round(w.l), Math.round(w.r)]);
    return { medidas: n, fora, ex, geral: g, maisLargos: top };
  });
  console.log(JSON.stringify(res, null, 1));
  await b.close();
})();

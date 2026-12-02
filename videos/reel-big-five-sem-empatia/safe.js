const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'comp.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(async () => { await Promise.all(['600 20px Mont', '800 20px Mont', '900 20px Mont', '400 20px Bowlby'].map((f) => document.fonts.load(f, 'ÁÇÃÊ abc'))); });
  const n = await p.evaluate(() => window.COMP.frames); const seen = new Map(); let L = 1e9, R = -1e9, B = -1e9, T = 1e9;
  for (let f = 0; f < n; f++) {
    await p.evaluate((f) => window.seek(f), f); const s = await p.evaluate(() => window.safe());
    L = Math.min(L, s.L); R = Math.max(R, s.R); B = Math.max(B, s.B); T = Math.min(T, s.T);
    for (const x of s.bad) { const k = x[0]; const o = seen.get(k) || { n: 0, f, L: 1e9, R: 0, B: 0 }; o.n++; o.L = Math.min(o.L, x[1]); o.R = Math.max(o.R, x[2]); o.B = Math.max(o.B, x[3]); seen.set(k, o); }
  }
  console.log('quadros', n, 'texto: esquerda', Math.round(L), 'direita', Math.round(R), 'base', Math.round(B), 'topo', Math.round(T));
  for (const [k, o] of seen) console.log('FORA', JSON.stringify(k), 'quadros', o.n, 'desde', o.f, 'L', o.L, 'R', o.R, 'B', o.B);
  await b.close();
})();

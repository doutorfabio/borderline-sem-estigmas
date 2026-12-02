// Renderiza comp.html quadro a quadro com o Chromium do Playwright.
// uso: node render.js stills 0,30,120      -> grava quadros avulsos em stills/
//      node render.js all [workers]        -> grava todos em out/ e escreve plan.json
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const here = __dirname;
const url = 'file://' + path.join(here, 'comp.html');

async function open(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('PAGEERROR', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(async () => { await Promise.all(['600 20px Mont', '800 20px Mont', '900 20px Mont', '400 20px Bowlby'].map((f) => document.fonts.load(f, 'ÁÇÃÊ abc'))); });
  return page;
}

(async () => {
  const mode = process.argv[2] || 'stills';
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const page = await open(browser);
  const comp = await page.evaluate(() => window.COMP);
  fs.writeFileSync(path.join(here, 'plan.json'), JSON.stringify(comp, null, 1));
  console.log('END', comp.END.toFixed(2), 'frames', comp.frames);
  if (mode === 'stills') {
    const list = (process.argv[3] || '0').split(',').map(Number);
    fs.mkdirSync(path.join(here, 'stills'), { recursive: true });
    for (const f of list) {
      await page.evaluate((f) => window.seek(f), f);
      await page.screenshot({ path: path.join(here, 'stills', String(f).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 88 });
    }
    await browser.close(); return;
  }
  const workers = Number(process.argv[3] || 4);
  const from = Number(process.argv[4] || 0), to = Number(process.argv[5] || comp.frames);
  fs.mkdirSync(path.join(here, 'out'), { recursive: true });
  await page.close();
  let next = from; let done = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: workers }, async () => {
    const p = await open(browser);
    for (;;) {
      const f = next++; if (f >= to) break;
      await p.evaluate((f) => window.seek(f), f);
      await p.screenshot({ path: path.join(here, 'out', String(f).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 96 });
      if (++done % 200 === 0) console.log(done, 'quadros', ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
    await p.close();
  }));
  console.log('pronto', done, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  await browser.close();
})();

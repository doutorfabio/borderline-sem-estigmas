// Renderiza a camada de texto quadro a quadro (PNG com transparência).
// uso: node render.js A|B [boxes|frames|test t1,t2,...]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const V = process.argv[2] || 'A', mode = process.argv[3] || 'frames';
  const dur = V === 'A' ? 23.7 : 23.0, FPS = 30;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'overlay.html') + '?v=' + V);
  await page.evaluate(() => window.ready);
  if (mode === 'boxes') {
    console.log(JSON.stringify(await page.evaluate(() => window.boxes())));
  } else if (mode === 'test') {
    for (const t of process.argv[4].split(',').map(Number)) {
      await page.evaluate(t => window.setT(t), t);
      await page.screenshot({ path: path.join(__dirname, `test_${V}_${t}.png`), omitBackground: true });
    }
  } else {
    const dir = path.join(__dirname, 'ov' + V); fs.mkdirSync(dir, { recursive: true });
    const n = Math.round(dur * FPS);
    for (let f = 0; f < n; f++) {
      await page.evaluate(t => window.setT(t), f / FPS);
      await page.screenshot({ path: path.join(dir, String(f).padStart(5, '0') + '.png'), omitBackground: true });
    }
    console.log('frames', n);
  }
  await browser.close();
})();

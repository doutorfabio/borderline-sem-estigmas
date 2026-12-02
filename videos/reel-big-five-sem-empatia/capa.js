const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'comp.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(async () => { await Promise.all(['600 20px Mont', '800 20px Mont', '900 20px Mont', '400 20px Bowlby'].map((f) => document.fonts.load(f, 'ÁÇÃÊ abc'))); });
  await p.evaluate(() => window.seek(34)); await p.evaluate(() => { document.getElementById('cap').innerHTML = ''; });
  await p.screenshot({ path: path.join(__dirname, '..', 'final', 'capa.png'), type: 'png' });
  await b.close();
})();

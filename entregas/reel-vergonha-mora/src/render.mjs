// Renderiza os quadros finais (vídeo + legenda cinética + telas de motion) em PNG.
// uso: node render.mjs <pasta dos quadros JPG> <pasta de saída> [quadros: "a-b" ou lista "0,57,300"] [páginas em paralelo]
import { createRequire } from 'module';
import { pathToFileURL } from 'url';
import path from 'path';
import fs from 'fs';
const require = createRequire('/opt/node-tools/node_modules/');
const { chromium } = require('playwright');

const [framesDir, outDir, sel = '0-1772', par = '4'] = process.argv.slice(2);
const here = path.dirname(new URL(import.meta.url).pathname);
let list = [];
if (sel.includes('-')) { const [a, b] = sel.split('-').map(Number); for (let i = a; i <= b; i++) list.push(i); }
else list = sel.split(',').map(Number);
fs.mkdirSync(outDir, { recursive: true });
const url = pathToFileURL(path.join(here, 'index.html')).href + '?frames=' + encodeURIComponent(pathToFileURL(path.resolve(framesDir)).href + '/');
const SAFE = { x0: 54, x1: 950, y0: 205, y1: 1536 };
const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
const P = Math.min(+par, list.length);
const audits = new Array(list.length);
let next = 0;
await Promise.all(Array.from({ length: P }, async () => {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('ERRO NA PÁGINA', e.message));
  await page.goto(url);
  await page.evaluate(() => window.ready);
  for (;;) {
    const i = next++; if (i >= list.length) break;
    const n = list[i];
    audits[i] = await page.evaluate(k => window.setFrame(k), n);
    await page.screenshot({ path: path.join(outDir, 'o' + String(n).padStart(5, '0') + '.png'), clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  }
  await page.close();
}));
await browser.close();
let ext = [1e9, -1e9, 1e9, -1e9], bad = [];
audits.forEach((a, i) => {
  if (!a) return;
  ext = [Math.min(ext[0], a[0]), Math.max(ext[1], a[1]), Math.min(ext[2], a[2]), Math.max(ext[3], a[3])];
  if (a[0] < SAFE.x0 || a[1] > SAFE.x1 || a[2] < SAFE.y0 || a[3] > SAFE.y1) bad.push([list[i], ...a]);
});
console.log('quadros', list.length, '| extremos do texto x', ext[0], 'a', ext[1], '| y', ext[2], 'a', ext[3]);
console.log('fora da área segura:', bad.length, bad.slice(0, 40).map(b => b.join(' ')).join(' | '));

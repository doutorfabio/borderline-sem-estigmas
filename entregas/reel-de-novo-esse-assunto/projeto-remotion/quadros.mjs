// node quadros.mjs 0 35 170 ... : exporta quadros soltos para conferência em out/q
import {bundle} from "@remotion/bundler";
import {renderStill, selectComposition, openBrowser} from "@remotion/renderer";
import fs from "fs";
const exe = process.env.CHROME || undefined;
const serveUrl = await bundle({entryPoint: "src/index.ts"});
const b = await openBrowser("chrome", {logLevel: "error", browserExecutable: exe});
const comp = await selectComposition({serveUrl, id: "Reel", puppeteerInstance: b});
fs.mkdirSync("out/q", {recursive: true});
const fila = process.argv.slice(2).map(Number);
await Promise.all([0, 1, 2].map(async () => {
  while (fila.length) {
    const n = fila.shift();
    await renderStill({composition: comp, serveUrl, frame: n, output: `out/q/${String(n).padStart(4, "0")}.jpg`, imageFormat: "jpeg", jpegQuality: 92, puppeteerInstance: b, onBrowserLog: (l) => l.type === "error" && console.log(n, l.text)});
  }
}));
await b.close({silent: true}).catch(() => {});
process.exit(0);

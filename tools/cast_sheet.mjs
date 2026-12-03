// Cast design sheet: node tools/cast_sheet.mjs projects/<slug> [out.png]
// Draws every entry of `export const CAST` in projects/<slug>/<slug>_cast.js with the locked renderer
// (toonbase + rick.js + rick_ext.js + the cast file), on a 600x1000 card each (soles at y=975), plus an
// expression row for the first two characters. Needs: npm i in tools/, PLAYWRIGHT_BROWSERS_PATH (source env.sh).
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';

const root = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const proj = path.resolve(process.argv[2]);
const slug = path.basename(proj);
const out = process.argv[3] ?? path.join(proj, 'Claude', 'cast_sheet.png');
const castSrc = fs.readFileSync(path.join(proj, `${slug}_cast.js`), 'utf8');
const lib = [path.join(root, 'engine/web/toonbase.js'), path.join(root, 'characters/rick.js'), path.join(root, 'characters/rick_ext.js')]
  .map((f) => fs.readFileSync(f, 'utf8')).join('\n');
const font = fs.readFileSync(path.join(root, 'tools/fonts/LilitaOne.ttf')).toString('base64');

const page_js = `${lib}\n${castSrc}\n
const ids = Object.keys(CAST), cw = 300, ch = 520, cols = 5, rows = Math.ceil(ids.length / cols);
const EX = ['neutral','grin','shock','angry','laugh','sly','nervous','think'];
const cv = document.createElement('canvas'); cv.width = cols * cw; cv.height = rows * ch + 330 + 60; document.body.appendChild(cv);
const g = cv.getContext('2d'); g.fillStyle = '#efc15e'; g.fillRect(0, 0, cv.width, cv.height);
g.fillStyle = '#2b1f1c'; g.font = '40px Lilita'; g.textAlign = 'left'; g.fillText('${slug.toUpperCase()}: CAST (new, locked rick.js style)', 24, 48);
const card = (o, opts, x, y, s) => { const c = document.createElement('canvas'); c.width = 600; c.height = 1000; const k = c.getContext('2d'); k.translate(300, 975); rick(k, o, opts); g.drawImage(c, x, y, 600 * s, 1000 * s); };
ids.forEach((id, i) => { const { o, opts, name } = CAST[id], x = (i % cols) * cw, y = 60 + Math.floor(i / cols) * ch;
  card(o, opts, x, y, 0.5); g.fillStyle = '#2b1f1c'; g.font = '24px Lilita'; g.textAlign = 'center'; g.fillText(name, x + cw / 2, y + 510); });
const y0 = 60 + rows * ch + 10; g.textAlign = 'left'; g.font = '28px Lilita'; g.fillText('EXPRESSIONS', 24, y0 + 24);
EX.forEach((e, i) => { const who = CAST[ids[i % 2]], c = document.createElement('canvas'); c.width = 600; c.height = 1000; const k = c.getContext('2d'); k.translate(300, 975); rick(k, who.o, { expr: e });
  g.drawImage(c, 150, 250, 300, 340, 20 + i * 185, y0 + 40, 172, 195); g.fillStyle = '#2b1f1c'; g.font = '22px Lilita'; g.textAlign = 'center'; g.fillText(e, 106 + i * 185, y0 + 250); });
window.__png = cv.toDataURL('image/png');`.replace(/^export /gm, '');

const html = `<!doctype html><html><head><style>@font-face{font-family:Lilita;src:url(data:font/ttf;base64,${font})}body{margin:0}</style></head>
<body><script type="module">await document.fonts.load('40px Lilita');\n${page_js}</script></body></html>`;

const browser = await chromium.launch();
const page = await browser.newPage();
page.on('pageerror', (e) => console.error('page error:', e.message));
await page.setContent(html);
await page.waitForFunction(() => window.__png, null, { timeout: 30000 });
const data = await page.evaluate(() => window.__png);
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
await browser.close();
console.log('wrote', out);

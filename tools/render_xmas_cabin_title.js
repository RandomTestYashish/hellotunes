#!/usr/bin/env node
/* "Christmas · Snowy Cabin" title, drawn in the same style as the Figma "Happy Diwali" lockup:
   high-contrast serif words with a gold gradient face, a darker gold extrusion and a dark outline,
   a gold Christmas tree in the middle (in place of the diya) whose star twinkles (in place of the flame),
   and a soft blurred shadow underneath. Everything sits on a TRANSPARENT 375x70 slot (no background).
   Output: assets/figma/christmas-cabin/title-<piece>@3x.png  pieces: shadow, merry, christmas, tree, star
   Usage (repo root): node tools/render_xmas_cabin_title.js      (needs playwright + chromium) */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.dirname(__dirname);
const OUT = path.join(ROOT, 'assets', 'figma', 'christmas-cabin');
const FONT = fs.readFileSync(path.join(ROOT, 'tools', 'fonts', 'DMSerifDisplay-Regular.ttf')).toString('base64');
const W = 375, H = 70, S = 3;
// the snowy cabin scene (title-scene@3x.png, tools/make_xmas_cabin.py) fills the bottom of the slot, so the lockup
// is drawn at K of its full size, centred, near the top of the slot
const K = 0.66, DX = 187.5 * (1 - K), DY = 2.3;

const page = `<!doctype html><html><head><style>
@font-face{font-family:T;src:url(data:font/ttf;base64,${FONT})}
html,body{margin:0;background:transparent}svg{display:block}
</style></head><body>
<svg id="s" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
<defs>
  <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".425" stop-color="#FFDFA0"/><stop offset="1" stop-color="#FFBC3A"/></linearGradient>
  <linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".5" stop-color="#FFDFA0"/><stop offset="1" stop-color="#C1994A"/></linearGradient>
  <linearGradient id="treeFace" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE3A8"/><stop offset=".55" stop-color="#FFCA63"/><stop offset="1" stop-color="#E0A23A"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="#FFF4C8" stop-opacity="1"/><stop offset=".35" stop-color="#FFD36B" stop-opacity=".75"/><stop offset="1" stop-color="#FFB933" stop-opacity="0"/></radialGradient>
  <filter id="b5" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="b3" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="3.5"/></filter>
</defs>
<g transform="translate(${DX} ${DY}) scale(${K})"><g id="shadow"></g><g id="merry"></g><g id="christmas"></g><g id="tree"></g><g id="star"></g></g>
</svg>
<script>
const NS = 'http://www.w3.org/2000/svg', s = document.getElementById('s');
const mk = (tag, a, parent) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, a[k]); parent && parent.append(n); return n; };
const FS = 37, BASE = 51, GAP = 48, TY = 4;    // font size, baseline (slot px), room for the tree, tree drop
function word(g, text, x) {                     // Figma recipe: dark-outlined gold extrusion + gold face, 1.7px apart
  const back = mk('text', { x, y: BASE + 1.7, 'font-family': 'T', 'font-size': FS, fill: 'url(#side)', stroke: '#1F3A12', 'stroke-width': 2.2, 'paint-order': 'stroke', 'stroke-linejoin': 'round' }, g);
  const face = mk('text', { x, y: BASE, 'font-family': 'T', 'font-size': FS, fill: 'url(#face)' }, g);
  back.textContent = face.textContent = text;
  return face;
}
document.fonts.load('38px T').then(() => {
  const g = id => document.getElementById(id);
  const m = word(g('merry'), 'Merry', 0), c = word(g('christmas'), 'Christmas', 0);
  const wm = m.getComputedTextLength(), wc = c.getComputedTextLength(), total = wm + GAP + wc;
  const x0 = (${W} - total) / 2, xm = x0, xc = x0 + wm + GAP, tx = x0 + wm + GAP / 2;
  for (const n of g('merry').children) n.setAttribute('x', xm);
  for (const n of g('christmas').children) n.setAttribute('x', xc);
  // gold tree: three stacked tiers with the same outline + extrusion recipe, trunk, a few gold baubles
  const T = g('tree'), tiers = [[14, 8, 22], [24, 20, 32], [34, 30, 44]].map(([w, a, b]) => [w, a + TY, b + TY]);   // [half-width, top y, bottom y]
  const tierPath = ([hw, top, bot], dy) => 'M' + tx + ',' + (top + dy) + ' L' + (tx + hw / 2 * 1.0) + ',' + (bot + dy - 2) + ' Q' + (tx + hw / 2) + ',' + (bot + dy) + ' ' + (tx + hw / 2 - 3) + ',' + (bot + dy) +
    ' L' + (tx - hw / 2 + 3) + ',' + (bot + dy) + ' Q' + (tx - hw / 2) + ',' + (bot + dy) + ' ' + (tx - hw / 2) + ',' + (bot + dy - 2) + ' Z';
  mk('rect', { x: tx - 2.6, y: 43 + TY, width: 5.2, height: 6.5, rx: 1, fill: 'url(#side)', stroke: '#1F3A12', 'stroke-width': 1.4, 'paint-order': 'stroke' }, T);
  for (const t of tiers.slice().reverse()) {
    mk('path', { d: tierPath(t, 1.4), fill: 'url(#side)', stroke: '#1F3A12', 'stroke-width': 2, 'stroke-linejoin': 'round', 'paint-order': 'stroke' }, T);
    mk('path', { d: tierPath(t, 0), fill: 'url(#treeFace)' }, T);
  }
  for (const [dx, y, r, col] of [[-3, 17, 1.5, '#C8203A'], [4, 25, 1.6, '#FFF4D6'], [-6, 30, 1.6, '#C8203A'], [7, 38, 1.7, '#C8203A'], [-2, 39, 1.5, '#FFF4D6'], [2, 14, 1.2, '#FFF4D6']])
    mk('circle', { cx: tx + dx, cy: y + TY, r, fill: col, stroke: '#7A5A1E', 'stroke-width': .5 }, T);
  // star on top + its glow (separate piece so it can twinkle)
  const St = g('star'), pts = [];
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 2.6 : 6; pts.push((tx + r * Math.cos(a)).toFixed(2) + ',' + (6.5 + TY + r * Math.sin(a)).toFixed(2)); }
  mk('circle', { cx: tx, cy: 6.5 + TY, r: 11, fill: 'url(#glow)' }, St);
  mk('polygon', { points: pts.join(' '), fill: '#FFE7A6', stroke: '#B07A1E', 'stroke-width': .7, 'stroke-linejoin': 'round' }, St);
  // Figma-style soft shadow: wide warm ellipse + darker core under the tree
  const Sh = g('shadow');
  mk('ellipse', { cx: ${W} / 2, cy: 56, rx: total / 2, ry: 4.2, fill: '#0B2A14', filter: 'url(#b5)' }, Sh);
  mk('ellipse', { cx: tx, cy: 53, rx: 22, ry: 4.2, fill: '#04150A', filter: 'url(#b3)' }, Sh);
  const T2 = ([x, y]) => [${DX} + ${K} * x, ${DY} + ${K} * y];
  document.title = 'ready:' + JSON.stringify({ merry: T2([xm + wm / 2, 40]), christmas: T2([xc + wc / 2, 40]), tree: T2([tx, 30 + TY]), star: T2([tx, 6.5 + TY]), shadow: T2([${W} / 2, 55]), total: total * ${K} });
});
</script></body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: S });
  await p.setContent(page);
  await p.waitForFunction(() => document.title.startsWith('ready:'));
  const info = JSON.parse((await p.title()).slice(6));
  const pieces = ['shadow', 'merry', 'christmas', 'tree', 'star'];
  for (const name of pieces) {
    await p.evaluate(n => { for (const g of document.querySelectorAll('#s > g > g')) g.style.display = g.id === n ? '' : 'none'; }, name);
    await p.screenshot({ path: path.join(OUT, `title-${name}@3x.png`), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  }
  await p.evaluate(() => { for (const g of document.querySelectorAll('#s > g > g')) g.style.display = ''; });
  await p.screenshot({ path: path.join(OUT, 'title-preview@3x.png'), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  fs.writeFileSync(path.join(OUT, 'title-centres.json'), JSON.stringify(info, null, 1));
  console.log('title pieces ->', path.relative(ROOT, OUT), info);
  await b.close();
})();

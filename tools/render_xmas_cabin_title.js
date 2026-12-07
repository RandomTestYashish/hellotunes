#!/usr/bin/env node
/* "Christmas · Snowy Cabin" title, drawn in the same style as the Figma "Happy Diwali" lockup:
   high-contrast serif with a gold gradient face, a darker gold extrusion, a dark outline and a soft shadow.
     line 1  "Happy Holidays"        one piece
     line 2  "with top Hellotunes"   one piece      -> animated line by line (tools/make_xmas_cabin.py)
     a small gold star twinkles after line 1
   The snowy cabin scene (title-scene@3x.png, tools/make_xmas_cabin.py) fills the bottom of the slot from y 50,
   so both lines sit above it between the tree (left) and the cabin (right). TRANSPARENT 375x70, no background.
   Output: assets/figma/christmas-cabin/title-<piece>@3x.png  pieces: shadow, line1, line2, star
   Usage (repo root): node tools/render_xmas_cabin_title.js      (needs playwright + chromium) */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.dirname(__dirname);
const OUT = path.join(ROOT, 'assets', 'figma', 'christmas-cabin');
const FONT = fs.readFileSync(path.join(ROOT, 'tools', 'fonts', 'DMSerifDisplay-Regular.ttf')).toString('base64');
const W = 375, H = 70, S = 3;
const L1 = { size: 27, base: 27, gap: 8 };      // "Happy Holidays": font size, baseline, space between the words
const L2 = { size: 13.5, base: 44, track: 0.4 }; // "with top Hellotunes"

const page = `<!doctype html><html><head><style>
@font-face{font-family:T;src:url(data:font/ttf;base64,${FONT})}
html,body{margin:0;background:transparent}svg{display:block}
</style></head><body>
<svg id="s" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
<defs>
  <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".425" stop-color="#FFDFA0"/><stop offset="1" stop-color="#FFBC3A"/></linearGradient>
  <linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".5" stop-color="#FFDFA0"/><stop offset="1" stop-color="#C1994A"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="#FFF4C8" stop-opacity="1"/><stop offset=".35" stop-color="#FFD36B" stop-opacity=".75"/><stop offset="1" stop-color="#FFB933" stop-opacity="0"/></radialGradient>
  <filter id="b5" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<g><g id="shadow"></g><g id="line1"></g><g id="line2"></g><g id="star"></g></g>
</svg>
<script>
const NS = 'http://www.w3.org/2000/svg';
const mk = (tag, a, parent) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, a[k]); parent && parent.append(n); return n; };
// Figma recipe: dark-outlined gold extrusion + gold face, offset down by ~4.5% of the font size
function text(g, str, x, base, size, extra = {}) {
  const d = size * 0.045, sw = Math.max(1.1, size * 0.058);
  const back = mk('text', { x, y: base + d, 'font-family': 'T', 'font-size': size, fill: 'url(#side)', stroke: '#1F3A12', 'stroke-width': sw, 'paint-order': 'stroke', 'stroke-linejoin': 'round', ...extra }, g);
  const face = mk('text', { x, y: base, 'font-family': 'T', 'font-size': size, fill: 'url(#face)', ...extra }, g);
  back.textContent = face.textContent = str;
  return face;
}
document.fonts.load('27px T').then(() => {
  const g = id => document.getElementById(id);
  const a = text(g('line1'), 'Happy', 0, ${L1.base}, ${L1.size}), b = text(g('line1'), 'Holidays', 0, ${L1.base}, ${L1.size});
  const wa = a.getComputedTextLength(), wb = b.getComputedTextLength(), w1 = wa + ${L1.gap} + wb, x1 = (${W} - w1) / 2;
  const [ab, af, bb, bf] = g('line1').children;
  ab.setAttribute('x', x1); af.setAttribute('x', x1); bb.setAttribute('x', x1 + wa + ${L1.gap}); bf.setAttribute('x', x1 + wa + ${L1.gap});
  g('line1').append(ab, bb, af, bf);                  // both extrusions under both faces
  const t = text(g('line2'), 'with top Hellotunes', 0, ${L2.base}, ${L2.size}, { 'letter-spacing': ${L2.track} });
  const w2 = t.getComputedTextLength(), x2 = (${W} - w2) / 2;
  for (const n of g('line2').children) n.setAttribute('x', x2);
  // little gold star with glow, tucked after "Holidays" (twinkles like the diya flame)
  const sx = x1 + w1 + 6, sy = ${L1.base} - ${L1.size} * 0.62, St = g('star'), pts = [];
  for (let i = 0; i < 10; i++) { const an = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 1.6 : 4.2; pts.push((sx + r * Math.cos(an)).toFixed(2) + ',' + (sy + r * Math.sin(an)).toFixed(2)); }
  mk('circle', { cx: sx, cy: sy, r: 8, fill: 'url(#glow)' }, St);
  mk('polygon', { points: pts.join(' '), fill: '#FFE7A6', stroke: '#B07A1E', 'stroke-width': .6, 'stroke-linejoin': 'round' }, St);
  // Figma-style soft shadow under both lines
  mk('ellipse', { cx: ${W} / 2, cy: ${L1.base} + 4, rx: w1 / 2, ry: 3.2, fill: '#0B2A14', 'fill-opacity': .9, filter: 'url(#b5)' }, g('shadow'));
  mk('ellipse', { cx: ${W} / 2, cy: ${L2.base} + 2, rx: w2 / 2, ry: 2.4, fill: '#0B2A14', 'fill-opacity': .8, filter: 'url(#b5)' }, g('shadow'));
  document.title = 'ready:' + JSON.stringify({ line1: [${W} / 2, ${L1.base} - 9], line1_x: [x1, x1 + w1],
    line2: [${W} / 2, ${L2.base} - 4], line2_x: [x2, x2 + w2], star: [sx, sy], shadow: [${W} / 2, ${L1.base} + 8], width1: w1, width2: w2 });
});
</script></body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const old of ['merry', 'christmas', 'tree', 'happy', 'holidays', 'tagline']) fs.rmSync(path.join(OUT, `title-${old}@3x.png`), { force: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: S });
  await p.setContent(page);
  await p.waitForFunction(() => document.title.startsWith('ready:'));
  const info = JSON.parse((await p.title()).slice(6));
  for (const name of ['shadow', 'line1', 'line2', 'star']) {
    await p.evaluate(n => { for (const g of document.querySelectorAll('#s > g > g')) g.style.display = g.id === n ? '' : 'none'; }, name);
    await p.screenshot({ path: path.join(OUT, `title-${name}@3x.png`), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  }
  await p.evaluate(() => { for (const g of document.querySelectorAll('#s > g > g')) g.style.display = ''; });
  await p.screenshot({ path: path.join(OUT, 'title-preview@3x.png'), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  fs.writeFileSync(path.join(OUT, 'title-centres.json'), JSON.stringify(info, null, 1));
  console.log('title pieces ->', path.relative(ROOT, OUT), info);
  await b.close();
})();

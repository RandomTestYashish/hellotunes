#!/usr/bin/env node
/* "Christmas · Snowy Cabin" text for the 375x70 slot, in the festive script Lobster (OFL,
   tools/fonts/) with the gold Figma finish: gold gradient face, darker gold extrusion, dark green outline, soft shadow.
     line 1 "Happy Holidays"  and  line 2 "with top Hellotunes"  are shown ONE AT A TIME (tools/make_xmas_cabin.py),
   so each line gets the whole space above the snow (the snowy cabin scene fills the slot from y 50).
   Every letter is its own transparent full-slot @3x image so the Lottie can animate letter by letter.
   Output: assets/figma/christmas-cabin/title-l1-NN@3x.png, title-l2-NN@3x.png, title-shadow1@3x.png, title-shadow2@3x.png,
           title-preview1@3x.png, title-preview2@3x.png, title-centres.json (letter centres per line)
   Usage (repo root): node tools/render_xmas_cabin_title.js      (needs playwright + chromium)
   Other themes reuse it:  node tools/render_xmas_cabin_title.js <out folder> <font file in tools/fonts> '<line 1>' '<line 2>'
   (e.g. Diwali · Festive Lights, see tools/make_diwali_lights.py); env MAXW = line width, OUTLINE = outline colour */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.dirname(__dirname);
const [, , OUT_ARG, FONT_ARG, ...LINE_ARGS] = process.argv;
const OUT = OUT_ARG ? path.resolve(ROOT, OUT_ARG) : path.join(ROOT, 'assets', 'figma', 'christmas-cabin');
const FONT = fs.readFileSync(path.join(ROOT, 'tools', 'fonts', FONT_ARG || 'Lobster-Regular.woff2')).toString('base64');
const W = 375, H = 70, S = 3;
const LINES = LINE_ARGS.length ? LINE_ARGS : ['Happy Holidays', 'with top Hellotunes'];
const MAXW = +(process.env.MAXW || 238), MAXSIZE = 40, MID = 27;   // fit between the tree (left) and the cabin (right); letters centred on y MID

const page = `<!doctype html><html><head><style>
@font-face{font-family:T;src:url(data:font/woff2;base64,${FONT})}
html,body{margin:0;background:transparent}svg{display:block}
</style></head><body>
<svg id="s" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
<defs>
  <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".425" stop-color="#FFE3A8"/><stop offset="1" stop-color="#FFBC3A"/></linearGradient>
  <linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCA63"/><stop offset=".5" stop-color="#FFDFA0"/><stop offset="1" stop-color="#B38536"/></linearGradient>
  <filter id="b5" x="-50%" y="-300%" width="200%" height="700%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<g id="root"></g><g id="measure"></g>
</svg>
<script>
const NS = 'http://www.w3.org/2000/svg';
const mk = (tag, a, parent) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, a[k]); parent && parent.append(n); return n; };
document.fonts.load('40px T').then(() => {
  const root = document.getElementById('root'), meas = document.getElementById('measure'), info = { pieces: [], lines: [] };
  ${JSON.stringify(LINES)}.forEach((str, li) => {
    // fit the line, then measure each letter's position on the shaped line (keeps the font's spacing)
    let size = ${MAXSIZE}, t;
    for (;;) { meas.replaceChildren(); t = mk('text', { x: 0, y: 0, 'font-family': 'T', 'font-size': size }, meas); t.textContent = str;
      if (t.getComputedTextLength() <= ${MAXW} || size < 14) break; size -= 0.5; }
    const w = t.getComputedTextLength(), x0 = (${W} - w) / 2;
    const bb = t.getBBox(), base = ${MID} - (bb.y + bb.height / 2);       // centre the line's ink box on MID
    const line = { id: 'l' + (li + 1), text: str, size, base, x: [x0, x0 + w], letters: [] };
    const d = size * 0.045, sw = Math.max(1.2, size * 0.06);
    [...str].forEach((ch, i) => {
      if (ch === ' ') return;
      const sx = t.getStartPositionOfChar(i).x, ex = t.getExtentOfChar(i);
      const id = line.id + '-' + String(line.letters.length).padStart(2, '0');
      const g = mk('g', { id }, root);
      const back = mk('text', { x: x0 + sx, y: base + d, 'font-family': 'T', 'font-size': size, fill: 'url(#side)', stroke: '${process.env.OUTLINE || '#173512'}', 'stroke-width': sw, 'paint-order': 'stroke', 'stroke-linejoin': 'round' }, g);
      const face = mk('text', { x: x0 + sx, y: base, 'font-family': 'T', 'font-size': size, fill: 'url(#face)' }, g);
      back.textContent = face.textContent = ch;
      line.letters.push({ id, ch, c: [x0 + ex.x + ex.width / 2, base + ex.y + ex.height / 2] });
    });
    const sg = mk('g', { id: 'shadow' + (li + 1) }, root);
    mk('ellipse', { cx: ${W} / 2, cy: ${MID} + size * 0.3, rx: w / 2, ry: 3.4, fill: '#0B2A14', 'fill-opacity': .85, filter: 'url(#b5)' }, sg);
    line.shadow = [${W} / 2, ${MID} + size * 0.3];
    info.lines.push(line);
  });
  meas.replaceChildren();
  document.title = 'ready:' + JSON.stringify(info);
});
</script></body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const f of fs.readdirSync(OUT)) if (/^title-(l\d|shadow|preview|centres|merry|christmas|tree@|star|happy|holidays|tagline|line)/.test(f)) fs.rmSync(path.join(OUT, f));   // drop older text pieces only
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: S });
  await p.setContent(page);
  await p.waitForFunction(() => document.title.startsWith('ready:'));
  const info = JSON.parse((await p.title()).slice(6));
  const show = async ids => p.evaluate(ids => { for (const g of document.querySelectorAll('#root > g')) g.style.display = ids.includes(g.id) ? '' : 'none'; }, ids);
  const shot = async name => p.screenshot({ path: path.join(OUT, `title-${name}@3x.png`), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  for (const [n, line] of info.lines.entries()) {
    for (const l of line.letters) { await show([l.id]); await shot(l.id); }
    await show(['shadow' + (n + 1)]); await shot('shadow' + (n + 1));
    await show(['shadow' + (n + 1), ...line.letters.map(l => l.id)]); await shot('preview' + (n + 1));
  }
  fs.writeFileSync(path.join(OUT, 'title-centres.json'), JSON.stringify(info, null, 1));
  for (const l of info.lines) console.log(`${l.id} "${l.text}": ${l.size}px, ${l.letters.length} letters, x ${l.x.map(v => v.toFixed(1)).join('..')}`);
  await b.close();
})();

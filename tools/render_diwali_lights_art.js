#!/usr/bin/env node
/* "Diwali · Festive Lights" artwork, drawn as vector SVG and rendered @3x with headless Chromium (no paid generator).
     sky   : assets/figma/diwali-lights/sky.png        375x353 header background: plum night sky with a warm glow,
             marigold toran + mango leaves along the top, hanging kandil lanterns in the corners, faint fireworks,
             a distant lit town on the horizon, fading to white (like the Snowy Cabin green sky)
     scene : assets/figma/diwali-lights/title-scene@3x.png   375x70 text-slot strip (TRANSPARENT above the ledge):
             a decorated rangoli ledge across the bottom, a row of clay diyas (bodies only: the flames are animated
             in the Lottie), a brass samai lamp + marigold pot (left), a festive house with a toran (right)
     positions of every flame / window / bulb -> assets/figma/diwali-lights/scene.json (used by make_diwali_lights.py)
   Usage (repo root): node tools/render_diwali_lights_art.js */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.dirname(__dirname), OUT = path.join(ROOT, 'assets', 'figma', 'diwali-lights');
const S = 3;
const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
const f = n => +n.toFixed(2);

// ---------- shared bits ----------
const DEFS = `
<linearGradient id="clay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E0793A"/><stop offset="1" stop-color="#8E3A17"/></linearGradient>
<linearGradient id="clayRim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFC46B"/><stop offset="1" stop-color="#D9822F"/></linearGradient>
<linearGradient id="brass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9A6A16"/><stop offset=".45" stop-color="#FFE08A"/><stop offset="1" stop-color="#A8741C"/></linearGradient>
<radialGradient id="warm"><stop offset="0" stop-color="#FFD27A" stop-opacity=".9"/><stop offset="1" stop-color="#FF8A2B" stop-opacity="0"/></radialGradient>
<radialGradient id="marigold" cx=".4" cy=".35"><stop offset="0" stop-color="#FFE27A"/><stop offset=".6" stop-color="#FFA31A"/><stop offset="1" stop-color="#D9620B"/></radialGradient>
<radialGradient id="marigoldR" cx=".4" cy=".35"><stop offset="0" stop-color="#FFB15C"/><stop offset=".6" stop-color="#F0561D"/><stop offset="1" stop-color="#B2300C"/></radialGradient>
<linearGradient id="leaf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5FAE3A"/><stop offset="1" stop-color="#1F6B2A"/></linearGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter>
<filter id="blur4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>`;
const flower = (x, y, r, red) => {                 // marigold: a ball of ruffled petals
  let s = `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="url(#${red ? 'marigoldR' : 'marigold'})"/>`;
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; s += `<circle cx="${f(x + Math.cos(a) * r * .55)}" cy="${f(y + Math.sin(a) * r * .55)}" r="${f(r * .38)}" fill="${red ? '#F26A2A' : '#FFB12A'}" opacity=".55"/>`; }
  return s;
};
const leaf = (x, y, len, ang) => `<path transform="translate(${f(x)} ${f(y)}) rotate(${f(ang)})" d="M0,0 Q${f(len * .5)},${f(-len * .28)} ${f(len)},0 Q${f(len * .5)},${f(len * .28)} 0,0Z" fill="url(#leaf)"/><path transform="translate(${f(x)} ${f(y)}) rotate(${f(ang)})" d="M0,0 L${f(len)},0" stroke="#174F1F" stroke-width=".35"/>`;
const diya = (x, y, w) => {                         // clay diya body sitting with its base at (x, y)
  const h = w * .42;
  return `<ellipse cx="${f(x)}" cy="${f(y + 1)}" rx="${f(w * .55)}" ry="${f(w * .12)}" fill="#3A0D08" opacity=".35"/>
  <path d="M${f(x - w / 2)},${f(y - h)} Q${f(x - w * .45)},${f(y)} ${f(x)},${f(y)} Q${f(x + w * .45)},${f(y)} ${f(x + w / 2 + w * .12)},${f(y - h - w * .06)} L${f(x + w * .2)},${f(y - h)} Z" fill="url(#clay)"/>
  <ellipse cx="${f(x - w * .02)}" cy="${f(y - h)}" rx="${f(w * .5)}" ry="${f(w * .13)}" fill="url(#clayRim)"/>
  <ellipse cx="${f(x - w * .02)}" cy="${f(y - h)}" rx="${f(w * .34)}" ry="${f(w * .07)}" fill="#5A1E06"/>
  <path d="M${f(x - w * .3)},${f(y - h * .45)} q${f(w * .15)},${f(-h * .2)} ${f(w * .3)},0 q${f(w * .15)},${f(h * .2)} ${f(w * .3)},0" stroke="#FFD37A" stroke-width=".45" fill="none" opacity=".8"/>`;
};

// ---------- SKY (375 x 353) ----------
function sky() {
  const W = 375, H = 353; let s = '';
  s += `<defs>${DEFS}
  <linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A0630"/><stop offset=".28" stop-color="#3D0B45"/><stop offset=".46" stop-color="#6E1548"/><stop offset=".56" stop-color="#A63A33"/><stop offset=".63" stop-color="#F0A35C"/><stop offset=".72" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
  <radialGradient id="glow" cx=".5" cy="1"><stop offset="0" stop-color="#FFB347" stop-opacity=".55"/><stop offset="1" stop-color="#FF7A2B" stop-opacity="0"/></radialGradient>
  <linearGradient id="town" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A0A33"/><stop offset=".6" stop-color="#6E1A3C" stop-opacity=".7"/><stop offset="1" stop-color="#F0A35C" stop-opacity="0"/></linearGradient></defs>`;
  s += `<rect width="${W}" height="${H}" fill="url(#night)"/><ellipse cx="187" cy="190" rx="240" ry="48" fill="url(#glow)"/>`;
  for (let i = 0; i < 70; i++) { const x = rnd() * W, y = 30 + rnd() * 140; s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(.3 + rnd() * .7)}" fill="#FFF3D6" opacity="${f(.35 + rnd() * .6)}"/>`; }
  // faint fireworks
  for (const [cx, cy, r, col] of [[92, 78, 26, '#FFC94D'], [292, 64, 22, '#FF6FA8'], [196, 46, 14, '#9BE7FF'], [40, 132, 12, '#FFDF7A'], [338, 124, 13, '#FFA05A']]) {
    let g = ''; const n = 18;
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, r1 = r * .35, r2 = r * (0.85 + rnd() * .2);
      g += `<path d="M${f(cx + Math.cos(a) * r1)},${f(cy + Math.sin(a) * r1)} L${f(cx + Math.cos(a) * r2)},${f(cy + Math.sin(a) * r2)}" stroke="${col}" stroke-width=".9" stroke-linecap="round"/><circle cx="${f(cx + Math.cos(a) * r2)}" cy="${f(cy + Math.sin(a) * r2)}" r=".9" fill="#FFF6DA"/>`; }
    s += `<g opacity=".55">${g}</g><circle cx="${cx}" cy="${cy}" r="${f(r * .5)}" fill="${col}" opacity=".18" filter="url(#blur4)"/>`;
  }
  // distant town with lit windows (sits behind the cards like the Snowy Cabin treeline)
  let town = `M0,236`; let x = 0; const wins = [];
  while (x < W) { const w = 12 + rnd() * 22, h = 14 + rnd() * 26, top = 196 - h; const dome = rnd() < .25;
    town += ` L${f(x)},${f(top)} ${dome ? `Q${f(x + w / 2)},${f(top - w * .7)} ${f(x + w)},${f(top)}` : `L${f(x + w)},${f(top)}`}`;
    for (let k = 0; k < 3; k++) if (rnd() < .7) wins.push([x + 3 + rnd() * (w - 6), top + 4 + rnd() * (h - 8)]);
    x += w; }
  town += ` L${W},196 L${W},236 L0,236 Z`;
  s += `<path d="${town}" fill="url(#town)"/>` + wins.map(([a, b]) => `<rect x="${f(a)}" y="${f(b)}" width="1.6" height="2" fill="#FFD27A" opacity=".8"/>`).join('');
  // hanging kandil lanterns in the corners
  const kandil = (cx, top, len, col) => `<path d="M${cx},0 L${cx},${top}" stroke="#E9C46A" stroke-width=".7"/>
    <path d="M${cx},${top} l-11,11 l11,12 l11,-12 z" fill="${col}"/><path d="M${cx},${top} l-11,11 l11,12 l11,-12 z" fill="none" stroke="#FFE08A" stroke-width=".6"/>
    <rect x="${cx - 7}" y="${top + 21}" width="14" height="5" rx="1.5" fill="${col}" stroke="#FFE08A" stroke-width=".5"/>
    ${[...Array(7)].map((_, i) => `<path d="M${cx - 6 + i * 2},${top + 26} l0,${f(8 + (i % 3) * 2)}" stroke="#FFC94D" stroke-width=".55"/>`).join('')}
    <circle cx="${cx}" cy="${top + 12}" r="13" fill="url(#warm)"/>`;
  s += kandil(26, 46, 0, '#D7263D') + kandil(350, 40, 0, '#7B2CBF');
  // marigold toran across the top: swags of flowers with mango leaves and dangling strings
  let toran = '';
  const pts = []; for (let i = 0; i <= 5; i++) pts.push(i * W / 5);
  for (let i = 0; i < 5; i++) { const x0 = pts[i], x1 = pts[i + 1];
    for (let t = 0; t <= 1.0001; t += 1 / 11) { const xx = x0 + (x1 - x0) * t, yy = 6 + Math.sin(t * Math.PI) * 13; toran += flower(xx, yy, 3.4, (Math.round(t * 11) % 3) === 0); } }
  for (let i = 0; i <= 5; i++) { const xx = pts[i];
    for (let k = 0; k < 4; k++) toran += flower(xx, 8 + k * 6.5, 2.9, k % 2 === 1);
    toran += leaf(xx, 32, 11, 80) + leaf(xx, 32, 10, 100); }
  for (let i = 0; i < 10; i++) toran += leaf(i * W / 10 + 18, 2, 12, 70 + (i % 2) * 40);
  s += toran;
  return { W, H, svg: s };
}

// ---------- SCENE strip (375 x 70) ----------
function scene() {
  const W = 375, H = 70, LEDGE = 54; let s = `<defs>${DEFS}
  <linearGradient id="ledge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C2410C"/><stop offset=".25" stop-color="#9A2E10"/><stop offset="1" stop-color="#5C1408"/></linearGradient>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE3C2"/><stop offset="1" stop-color="#F2B98A"/></linearGradient>
  <linearGradient id="roof" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B5203B"/><stop offset="1" stop-color="#6E0F23"/></linearGradient>
  <linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF1B0"/><stop offset="1" stop-color="#FFB13B"/></linearGradient></defs>`;
  const info = { flames: [], windows: [], bulbs: [], ledge: LEDGE };
  // ledge: terracotta parapet with a rangoli border painted on its face
  s += `<rect x="0" y="${LEDGE}" width="${W}" height="${H - LEDGE}" fill="url(#ledge)"/><rect x="0" y="${LEDGE}" width="${W}" height="2.2" fill="#F08A3C"/>`;
  for (let x = 4; x < W; x += 12) {
    s += `<path d="M${x},${LEDGE + 9} l3,-4 l3,4 l-3,4 z" fill="#FFD166"/><circle cx="${x + 3}" cy="${LEDGE + 9}" r="1" fill="#E63946"/>`;
    s += `<circle cx="${x + 9}" cy="${LEDGE + 6}" r=".8" fill="#FFF3D6"/><circle cx="${x + 9}" cy="${LEDGE + 12}" r=".8" fill="#2EC4B6"/>`;
  }
  s += `<rect x="0" y="${LEDGE + 15.5}" width="${W}" height=".8" fill="#FFD166" opacity=".7"/>`;
  // row of diyas along the ledge (bodies; the flames are Lottie layers)
  for (let i = 0; i < 9; i++) { const x = 84 + i * 26.5, w = 9; s += diya(x, LEDGE + .5, w); info.flames.push([f(x - .2), f(LEDGE + .5 - w * .42 - 1.2), 1]); }
  // LEFT: brass samai lamp, marigold pot, diya plate
  const sx = 16; s += `<ellipse cx="${sx}" cy="${LEDGE + .8}" rx="9" ry="1.6" fill="#3A0D08" opacity=".4"/>
    <path d="M${sx - 8},${LEDGE} q8,-6 16,0 z" fill="url(#brass)"/><rect x="${sx - 1.4}" y="${LEDGE - 30}" width="2.8" height="27" fill="url(#brass)"/>
    ${[0, 9, 18].map(dy => `<ellipse cx="${sx}" cy="${LEDGE - 6 - dy}" rx="3" ry="1.4" fill="url(#brass)"/>`).join('')}
    <path d="M${sx - 10},${LEDGE - 31} q10,6 20,0 q-2,3 -10,3.5 q-8,-.5 -10,-3.5z" fill="url(#brass)"/>
    <path d="M${sx - 2},${LEDGE - 31} l2,-6 l2,6z" fill="url(#brass)"/>`;
  for (const dx of [-8, 0, 8]) info.flames.push([sx + dx, LEDGE - 33.5, .85]);
  s += `<path d="M38,${LEDGE} l2,-12 h14 l2,12z" fill="url(#clay)"/><rect x="38.5" y="${LEDGE - 13.5}" width="17" height="2.5" rx="1" fill="url(#clayRim)"/>`;
  for (const [x, y, r, red] of [[42, LEDGE - 17, 3.6], [47.5, LEDGE - 19.5, 3.8, 1], [53, LEDGE - 17, 3.6], [45, LEDGE - 23, 3.2], [50.5, LEDGE - 23.5, 3.1, 1]]) s += flower(x, y, r, red);
  s += leaf(39, LEDGE - 15, 8, 200) + leaf(56, LEDGE - 15, 8, -20);
  s += diya(66, LEDGE + .5, 8); info.flames.push([65.8, f(LEDGE + .5 - 8 * .42 - 1.2), .9]);
  // RIGHT: festive house with toran, lit windows and a string of bulbs along the roof
  const hx = 306, hw = 64, top = 22;
  s += `<rect x="${hx}" y="${top}" width="${hw}" height="${LEDGE - top}" fill="url(#wall)"/>
    <path d="M${hx - 5},${top + 1} L${hx + hw / 2},${top - 15} L${hx + hw + 5},${top + 1} z" fill="url(#roof)"/>
    <rect x="${hx - 3}" y="${top}" width="${hw + 6}" height="2.4" fill="#7A1328"/>
    <path d="M${hx + hw / 2 - 7},${LEDGE} v-15 a7,7 0 0 1 14,0 v15z" fill="#7A3B10"/><path d="M${hx + hw / 2 - 5.5},${LEDGE} v-14 a5.5,5.5 0 0 1 11,0 v14z" fill="url(#lit)"/>
    <rect x="${hx + hw / 2 - .4}" y="${LEDGE - 19}" width=".8" height="19" fill="#7A3B10"/>`;
  for (const wx of [hx + 7, hx + hw - 19]) { s += `<rect x="${wx}" y="${top + 9}" width="12" height="11" rx="5.5" ry="5" fill="#7A3B10"/><rect x="${wx + 1.4}" y="${top + 10.4}" width="9.2" height="9" rx="4.4" fill="url(#lit)"/><rect x="${wx + 5.6}" y="${top + 10.4}" width=".8" height="9" fill="#7A3B10"/>`; info.windows.push([wx + 6, top + 15]); }
  info.windows.push([hx + hw / 2, LEDGE - 8]);
  // toran over the door
  for (let i = 0; i <= 8; i++) { const t = i / 8, x = hx + hw / 2 - 11 + t * 22, y = LEDGE - 23 + Math.sin(t * Math.PI) * 3; s += flower(x, y, 1.6, i % 2 === 0); }
  for (let i = 0; i < 4; i++) s += leaf(hx + hw / 2 - 8 + i * 5.5, LEDGE - 21, 4.5, 80 + (i % 2) * 20);
  // bulb string along the roof edges (bulbs drawn dim; the Lottie lights them in a chase)
  const roof = [[hx - 4, top + 2], [hx + hw / 2, top - 14], [hx + hw + 4, top + 2]];
  s += `<path d="M${roof[0][0]},${roof[0][1]} L${roof[1][0]},${roof[1][1]} L${roof[2][0]},${roof[2][1]}" stroke="#3B1A0A" stroke-width=".5" fill="none"/>`;
  for (let k = 0; k < 2; k++) for (let i = 0; i <= 7; i++) { const t = i / 7, [a, b] = [roof[k], roof[k + 1]]; const x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t + 1.4;
    if (k === 1 && i === 0) continue; s += `<circle cx="${f(x)}" cy="${f(y)}" r="1.1" fill="#8A5A20"/>`; info.bulbs.push([f(x), f(y)]); }
  // potted marigolds by the house
  s += `<path d="M${hx - 12},${LEDGE} l1.5,-8 h9 l1.5,8z" fill="url(#clay)"/>` + flower(hx - 9, LEDGE - 10.5, 2.8) + flower(hx - 5, LEDGE - 11.5, 2.9, 1);
  return { W, H, svg: s, info };
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  for (const [name, fn, file] of [['sky', sky, 'sky.png'], ['scene', scene, 'title-scene@3x.png']]) {
    const { W, H, svg, info } = fn();
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: S });
    await p.setContent(`<html><body style="margin:0;background:transparent"><svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">${svg}</svg></body></html>`);
    await p.screenshot({ path: path.join(OUT, file), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
    if (info) fs.writeFileSync(path.join(OUT, 'scene.json'), JSON.stringify(info, null, 1));
    console.log(name, '->', path.relative(ROOT, path.join(OUT, file)));
    await p.close();
  }
  await b.close();
})();

/* Hellotunes – 8-bit Diwali header
   heroBg : 125 x 114 logical pixels, shown at 3x (375 x 342)
   banner : 375 x 70, drawn in 4px blocks                        */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FPS = 12;

  /* ---------------- palette ---------------- */
  const RED = ['#2B0507', '#4E0B10', '#6E1216', '#8B1A17', '#A2271B'];
  const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const REDRGB = RED.map(hex);

  /* ================= HERO BACKGROUND ================= */
  const bg = document.getElementById('heroBg');
  const g = bg.getContext('2d');
  const W = 125, H = 114, EDGE = 101;

  const edgeAt = x => {
    const dx = ((x + 5) % 10) - 5;
    return EDGE + Math.round(Math.sqrt(Math.max(0, 25 - dx * dx)) * 0.9);
  };

  // static layer: dithered gradient + rangoli lattice + scalloped edge + drops
  const base = g.createImageData(W, H);
  const put = (x, y, rgb) => { const i = (y * W + x) * 4; base.data[i] = rgb[0]; base.data[i + 1] = rgb[1]; base.data[i + 2] = rgb[2]; base.data[i + 3] = 255; };
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const e = edgeAt(x);
      if (y >= e) { put(x, y, [255, 255, 255]); continue; }
      const v = (y / EDGE) * 4;
      let k = Math.floor(v);
      if ((v - k) * 16 > BAYER[y & 3][x & 3]) k++;
      k = Math.min(k, 4);
      // faint diamond lattice like the Figma pattern
      const tx = (x + 6) % 12 - 6, ty = (y + 6) % 12 - 6;
      const d = Math.abs(tx) + Math.abs(ty);
      if (y > 24 && (d === 5 || d === 0) && ((x + y) & 1)) k = Math.min(k + 1, 4);
      if (y === e - 1) { put(x, y, hex('#E39B2F')); continue; }
      if (y === e - 2) { put(x, y, hex('#5A0A0E')); continue; }
      put(x, y, REDRGB[k]);
    }
  }
  const DROP = ['.X.', 'XXX', 'XXX', '.X.'];
  const drops = [];
  for (let cx = 0; cx < W + 2; cx += 10) {
    const top = edgeAt(cx) + 2;
    drops.push({ x: cx, y: top });
    DROP.forEach((row, r) => [...row].forEach((c, ci) => {
      const x = cx - 1 + ci, y = top + r;
      if (c === 'X' && x >= 0 && x < W && y < H) put(x, y, hex('#7A0F14'));
    }));
    const dot = cx + 5;
    if (dot < W) put(dot, edgeAt(dot) + 4, hex('#7A0F14'));
  }
  const baseCanvas = document.createElement('canvas');
  baseCanvas.width = W; baseCanvas.height = H;
  baseCanvas.getContext('2d').putImageData(base, 0, 0);

  // stars
  const rnd = (a, b) => a + Math.random() * (b - a);
  const stars = Array.from({ length: 22 }, () => ({ x: Math.floor(rnd(2, W - 2)), y: Math.floor(rnd(14, 60)), p: Math.floor(rnd(0, 24)) }));

  // two strings of festival lights (catenary-ish curves)
  const strings = [
    { y0: 1, y1: 5, sag: 11, ph: 0 },
    { y0: 9, y1: 0, sag: 9, ph: 2 },
  ];
  const BULB = ['#7A4A1E', '#F2B544', '#FFF3C4'];
  const bulbs = [];
  strings.forEach((s, si) => {
    for (let x = -2; x <= W + 2; x++) {
      const t = (x + 2) / (W + 4);
      const y = Math.round(s.y0 + (s.y1 - s.y0) * t + s.sag * 4 * t * (1 - t));
      s.pts = s.pts || [];
      s.pts.push([x, y]);
      if ((x + si * 3) % 7 === 0) bulbs.push({ x, y: y + 1, i: bulbs.length, si });
    }
  });

  // fireworks
  const COLORS = [['#FFFFFF', '#FFD166', '#E07A1F'], ['#FFFFFF', '#FF8FB1', '#C2185B'], ['#FFFFFF', '#8EF0FF', '#2D8CB0'], ['#FFFFFF', '#C8FF8A', '#4C9A2A']];
  let rockets = [], sparks = [], frame = 0;
  const launch = () => {
    const x = Math.floor(rnd(10, W - 10));
    rockets.push({ x, y: 100, ty: Math.floor(rnd(18, 34)), c: COLORS[Math.floor(rnd(0, COLORS.length))] });
  };
  const burst = r => {
    const n = 16;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, sp = rnd(0.7, 1.1);
      sparks.push({ x: r.x, y: r.ty, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 0, max: Math.floor(rnd(10, 14)), c: r.c });
    }
  };

  const px = (x, y, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), 1, 1); };

  function drawHero() {
    g.drawImage(baseCanvas, 0, 0);

    stars.forEach(s => {
      const on = (frame + s.p) % 24;
      if (on < 2) { px(s.x, s.y, '#FFF3C4'); px(s.x - 1, s.y, '#F2B544'); px(s.x + 1, s.y, '#F2B544'); px(s.x, s.y - 1, '#F2B544'); px(s.x, s.y + 1, '#F2B544'); }
      else if (on < 10) px(s.x, s.y, '#C27A3A');
    });

    // rockets + sparks (behind the lights)
    if (frame % 22 === 0 || (frame % 22 === 11 && Math.random() < 0.5)) launch();
    rockets = rockets.filter(r => {
      r.y -= 3;
      px(r.x, r.y, '#FFF3C4'); px(r.x, r.y + 1, '#F2B544'); px(r.x, r.y + 2, '#8B1A17');
      if (r.y <= r.ty) { burst(r); return false; }
      return true;
    });
    sparks = sparks.filter(s => {
      s.life++; s.x += s.vx; s.y += s.vy; s.vy += 0.06; s.vx *= 0.96;
      const k = s.life / s.max;
      const col = k < 0.3 ? s.c[0] : k < 0.7 ? s.c[1] : s.c[2];
      if (k > 0.85 && (s.life & 1)) return s.life < s.max;  // dithered fade
      if (s.y < EDGE - 4) px(s.x, s.y, col);
      return s.life < s.max;
    });

    // light strings
    strings.forEach(s => s.pts.forEach(([x, y]) => { if (x >= 0 && x < W) px(x, y, '#6B3414'); }));
    bulbs.forEach(b => {
      const lvl = (Math.floor(frame / 2) + b.i) % 4;
      const c = lvl === 0 ? BULB[2] : lvl === 1 ? BULB[1] : BULB[lvl === 2 ? 1 : 0];
      px(b.x, b.y, c);
      if (lvl === 0) { g.globalAlpha = 0.45; px(b.x - 1, b.y, '#F2B544'); px(b.x + 1, b.y, '#F2B544'); px(b.x, b.y + 1, '#F2B544'); g.globalAlpha = 1; }
    });

    // glint travels along the drops
    const d = drops[Math.floor(frame / 3) % drops.length];
    if (d) px(d.x - 1 + 0, d.y + 1, '#FF6B6B');
  }

  /* ================= 375 x 70 BANNER ================= */
  const bn = document.getElementById('banner');
  const b = bn.getContext('2d');
  const dpr = Math.max(1, Math.round(window.devicePixelRatio || 1));
  bn.width = 375 * dpr; bn.height = 70 * dpr; b.scale(dpr, dpr);
  const U = 4;

  const FONT = {
    H: ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    A: ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    P: ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    Y: ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
    D: ['11110', '10001', '10001', '10001', '10001', '10001', '11110'],
    I: ['11111', '00100', '00100', '00100', '00100', '00100', '11111'],
    W: ['10001', '10001', '10001', '10101', '10101', '10101', '01010'],
    L: ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
  };
  const GOLD = ['#FFF1BF', '#FFE08A', '#FFD166', '#F7B32B', '#F7B32B', '#E0891A', '#C46A12'];
  const DIYA_W = 11;
  // layout (in 4px columns): HAPPY · diya · DIWALI
  const words = [['H', 'A', 'P', 'P', 'Y'], ['D', 'I', 'W', 'A', 'L', 'I']];
  const totalCols = 5 * 6 - 1 + 2 + DIYA_W + 2 + 6 * 6 - 1;   // 79
  const X0 = Math.floor((375 - totalCols * U) / 2);
  const TEXT_Y = 20;
  const letters = [];
  let col = 0;
  words[0].forEach(ch => { letters.push({ ch, col }); col += 6; });
  const diyaCol = col - 1 + 2; col = diyaCol + DIYA_W + 2;
  words[1].forEach(ch => { letters.push({ ch, col }); col += 6; });

  const DIYA = [
    'RRRRRRRRRRR',
    '.OOOOOOOOOR',
    '..OOOOOOOR.',
    '...DDDDDD..',
    '....DDDD...',
  ];
  const DIYA_C = { R: '#FFD166', O: '#E07A1F', D: '#9A3B0C' };
  const FLAMES = [
    ['.Y.', '.Y.', 'YWY', 'YWY', 'OYO'],
    ['Y..', '.Y.', 'YWY', 'YWY', 'OYO'],
    ['.Y.', 'YY.', 'YWY', 'YWY', 'OYO'],
    ['..Y', '.Y.', 'YWY', 'YWY', 'OYO'],
  ];
  const FLAME_C = { Y: '#FFD23F', W: '#FFFFFF', O: '#FF7A1A' };

  const block = (cx, cy, c) => { b.fillStyle = c; b.fillRect(X0 + cx * U, cy, U, U); };
  let sparkles = [];

  function drawBanner() {
    b.clearRect(0, 0, 375, 70);
    const shine = (frame * 2) % 140 - 30;

    letters.forEach((L, i) => {
      const hopY = Math.sin(frame * 0.45 - i * 0.6) > 0.7 ? -U : 0;
      const rows = FONT[L.ch];
      // shadow
      rows.forEach((row, r) => [...row].forEach((bit, c) => {
        if (bit === '1') block(L.col + c + 1, TEXT_Y + hopY + (r + 1) * U, '#2B0507');
      }));
      rows.forEach((row, r) => [...row].forEach((bit, c) => {
        if (bit !== '1') return;
        const gc = L.col + c;
        const lit = gc - r * 0.6 >= shine && gc - r * 0.6 < shine + 3;
        block(gc, TEXT_Y + hopY + r * U, lit ? '#FFFFFF' : GOLD[r]);
      }));
    });

    // diya: bowl bottom aligned with text baseline
    const bowlTop = TEXT_Y + 7 * U - DIYA.length * U + U * 2;
    const glow = frame % 6 < 3;
    b.globalAlpha = glow ? 0.28 : 0.18;
    for (let r = -1; r < 6; r++) for (let c = -2; c < 5; c++) {
      if (Math.abs(c - 1) + Math.abs(r - 2.5) < 4.5) block(diyaCol + 3 + c, bowlTop - 6 * U + r * U, '#FFB347');
    }
    b.globalAlpha = 1;
    const flame = FLAMES[Math.floor(frame / 2) % FLAMES.length];
    flame.forEach((row, r) => [...row].forEach((ch, c) => {
      if (ch !== '.') block(diyaCol + 4 + c, bowlTop - (flame.length - r) * U, FLAME_C[ch]);
    }));
    DIYA.forEach((row, r) => [...row].forEach((ch, c) => {
      if (ch !== '.') block(diyaCol + c, bowlTop + r * U, DIYA_C[ch]);
    }));

    // sparkles
    if (frame % 3 === 0) sparkles.push({ x: Math.floor(rnd(-6, totalCols + 6)), y: Math.floor(rnd(1, 16)) * U, life: 0 });
    sparkles = sparkles.filter(s => {
      s.life++;
      const c = s.life < 3 ? '#FFF3C4' : '#F2B544';
      block(s.x, s.y, c);
      if (s.life > 1 && s.life < 5) { block(s.x - 1, s.y, c); block(s.x + 1, s.y, c); block(s.x, s.y - U, c); block(s.x, s.y + U, c); }
      return s.life < 6;
    });
  }

  /* ================= loop ================= */
  function tick() { drawHero(); drawBanner(); frame++; }
  if (reduce) { frame = 6; tick(); return; }
  let last = 0;
  (function loop(t) {
    if (t - last >= 1000 / FPS) { last = t; tick(); }
    requestAnimationFrame(loop);
  })(0);
})();

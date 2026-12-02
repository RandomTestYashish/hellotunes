/* Hellotunes – hi-bit HD Diwali header
   Two animated layers, each = low-res pixel art (2 CSS px per pixel)
   + full-resolution light layer (glow / bloom / sparkles):
     BG   375 x 353   (#heroBg + #heroGlow)
     TEXT 375 x 70    (#banner + #bannerGlow)
   Everything is a pure function of t on a seamless 4 s loop, so the
   live page and the exported Lottie files play the exact same frames. */
(() => {
  const L = 4000;                                   // loop length (ms)
  const TAU = Math.PI * 2;
  const cyc = (t, n, ph = 0) => Math.sin(TAU * n * t / L + ph);   // n whole cycles per loop
  const EXPORT = !!window.HT_EXPORT;
  const reduce = !EXPORT && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const DPR = window.HT_DPR || Math.min(3, window.devicePixelRatio || 1);
  const P = 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // seeded random so every loop (and the Lottie export) is identical
  let seed = 20261102;
  const rand = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed);
    x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  const rnd = (a, b) => a + rand() * (b - a);
  const ri = (a, b) => Math.floor(rnd(a, b + 1));

  const setupGlow = (cv, w, h) => {
    cv.width = Math.round(w * DPR); cv.height = Math.round(h * DPR);
    const c = cv.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0); return c;
  };
  const glowDot = (c, x, y, r, rgb, a) => {
    if (a <= 0.01 || r <= 0) return;
    const gr = c.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, `rgba(${rgb},${a})`);
    gr.addColorStop(0.35, `rgba(${rgb},${a * 0.35})`);
    gr.addColorStop(1, `rgba(${rgb},0)`);
    c.fillStyle = gr; c.fillRect(x - r, y - r, r * 2, r * 2);
  };
  const sparkle = (c, x, y, s, a) => {
    if (s <= 0.2 || a <= 0.01) return;
    c.save(); c.globalAlpha = a; c.translate(x, y);
    const gr = c.createRadialGradient(0, 0, 0, 0, 0, s);
    gr.addColorStop(0, '#fff'); gr.addColorStop(0.4, 'rgba(255,226,150,.9)'); gr.addColorStop(1, 'rgba(255,190,80,0)');
    c.fillStyle = gr; c.beginPath();
    c.moveTo(0, -s); c.quadraticCurveTo(0, 0, s, 0); c.quadraticCurveTo(0, 0, 0, s);
    c.quadraticCurveTo(0, 0, -s, 0); c.quadraticCurveTo(0, 0, 0, -s); c.fill();
    c.restore();
  };

  /* ===================== BG 375 x 353 ===================== */
  const HW = 375, HH = 353, LW = Math.ceil(HW / P), LH = Math.ceil(HH / P);   // 188 x 177
  const bgCv = document.getElementById('heroBg');
  bgCv.width = LW; bgCv.height = LH;
  const g = bgCv.getContext('2d');
  const hg = setupGlow(document.getElementById('heroGlow'), HW, HH);

  const EDGE = 152, SC = 16;
  // 375x70 text slot (CSS y 92..162): BG stays still here, only text elements animate
  const BAND_Y = 92, BAND_H = 70, BLY = BAND_Y / P, BLH_ = BAND_H / P;
  const scallopY = x => { const dx = ((x % SC) + SC) % SC - SC / 2; return EDGE + Math.sqrt(Math.max(0, (SC / 2) ** 2 - dx * dx)) * 0.85; };

  const base = document.createElement('canvas'); base.width = LW; base.height = LH;
  (() => {
    const b0 = base.getContext('2d');
    const gr = b0.createLinearGradient(0, 0, 0, EDGE + 8);
    gr.addColorStop(0, '#22030A'); gr.addColorStop(0.35, '#55090F'); gr.addColorStop(0.75, '#871612'); gr.addColorStop(1, '#A8261A');
    b0.fillStyle = gr; b0.fillRect(0, 0, LW, LH);
    const v = b0.createRadialGradient(LW / 2, 70, 10, LW / 2, 70, 120);
    v.addColorStop(0, 'rgba(255,140,60,.18)'); v.addColorStop(1, 'rgba(255,140,60,0)');
    b0.fillStyle = v; b0.fillRect(0, 0, LW, LH);
    b0.strokeStyle = 'rgba(255,190,110,.07)'; b0.lineWidth = 1;
    for (let y = 30; y < EDGE; y += 22) for (let x = (y / 22 % 2) * 11; x < LW + 22; x += 22) {
      b0.beginPath(); b0.moveTo(x, y - 9); b0.lineTo(x + 9, y); b0.lineTo(x, y + 9); b0.lineTo(x - 9, y); b0.closePath(); b0.stroke();
      b0.beginPath(); b0.arc(x, y, 3.5, 0, TAU); b0.stroke();
      b0.fillStyle = 'rgba(255,200,120,.10)'; b0.fillRect(x, y, 1, 1);
    }
    const curve = off => { b0.beginPath(); b0.moveTo(0, scallopY(0) + off); for (let x = 0; x <= LW; x += 0.5) b0.lineTo(x, scallopY(x) + off); };
    curve(0); b0.lineTo(LW, LH); b0.lineTo(0, LH); b0.closePath(); b0.fillStyle = '#fff'; b0.fill();
    const gold = b0.createLinearGradient(0, 0, LW, 0);
    gold.addColorStop(0, '#C97A1E'); gold.addColorStop(0.5, '#FFD27A'); gold.addColorStop(1, '#C97A1E');
    b0.strokeStyle = gold; b0.lineWidth = 1.2; curve(-0.6); b0.stroke();
    b0.strokeStyle = 'rgba(255,210,122,.45)'; b0.lineWidth = 0.8; curve(-3.5); b0.stroke();
    for (let x = 0; x <= LW + SC; x += SC) {
      const y = scallopY(x) + 4;
      const dg = b0.createLinearGradient(0, y, 0, y + 7);
      dg.addColorStop(0, '#9B1A1F'); dg.addColorStop(1, '#5E0A0F');
      b0.fillStyle = dg; b0.beginPath();
      b0.moveTo(x, y); b0.bezierCurveTo(x + 3.2, y + 3, x + 3.2, y + 7, x, y + 7); b0.bezierCurveTo(x - 3.2, y + 7, x - 3.2, y + 3, x, y); b0.fill();
      b0.fillStyle = 'rgba(255,255,255,.55)'; b0.fillRect(x - 1, y + 3, 1, 1);
      const mx = x + SC / 2; b0.fillStyle = '#8A1419'; b0.beginPath(); b0.arc(mx, scallopY(mx) + 5, 1.2, 0, TAU); b0.fill();
    }
  })();

  const strings = [{ y0: 1, y1: 9, sag: 16 }, { y0: 14, y1: 0, sag: 13 }, { y0: -2, y1: 18, sag: 10 }];
  const bulbs = [];
  strings.forEach((s, si) => {
    s.pts = [];
    for (let x = -4; x <= LW + 4; x++) {
      const k = (x + 4) / (LW + 8);
      const y = s.y0 + (s.y1 - s.y0) * k + s.sag * 4 * k * (1 - k);
      s.pts.push([x, Math.round(y)]);
      if ((x + 4 + si * 5) % 11 === 0) bulbs.push({ x, y: Math.round(y + 2), ph: rnd(0, TAU), n: ri(5, 9), warm: rand() < 0.8 });
    }
  });
  const stars = Array.from({ length: 34 }, () => ({ x: Math.round(rnd(2, LW - 2)), y: Math.round(rand() < 0.5 ? rnd(24, BLY - 2) : rnd(BLY + BLH_ + 2, 140)), ph: rnd(0, TAU), n: ri(1, 3) }));
  const EMB_TOP = 30, EMB_RANGE = EDGE - EMB_TOP;
  const embers = Array.from({ length: 26 }, () => ({ x0: rnd(0, LW), y0: rnd(0, EMB_RANGE), k: ri(1, 2), ph: rnd(0, TAU) }));

  const PALETTES = [
    ['255,250,230', '255,209,102', '224,122,31'], ['255,240,250', '255,143,177', '194,24,91'],
    ['235,255,255', '142,240,255', '45,140,176'], ['250,255,235', '200,255,138', '76,154,42'],
    ['255,245,255', '200,160,255', '110,60,190'],
  ];
  const RISE = 650, FR = 16.7, D = 0.985, GR = 0.018;
  const bursts = [0, 1350, 2650].map((t0, i) => {
    const ring = i === 1, n = 46;
    return {
      t0, x: [52, 132, 88][i], ty: [24, 20, 30][i], pal: PALETTES[[0, 1, 2][i]],
      parts: Array.from({ length: n }, (_, j) => {
        const a = (j / n) * TAU + rnd(-0.05, 0.05), sp = ring ? 1.25 : rnd(0.3, 1.35);
        return { vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, max: rnd(55, 80), tw: rand() < 0.4 };
      }),
    };
  });
  const sumD = n => (1 - D ** n) / (1 - D);
  const partPos = (b, p, n) => [b.x + p.vx * sumD(n), b.ty + p.vy * sumD(n) + GR / (1 - D) * (n - sumD(n))];
  const col = (pal, k) => (k < 0.15 ? pal[0] : k < 0.6 ? pal[1] : pal[2]);
  const nDrops = Math.ceil(LW / SC) + 1;

  function drawBg(t) {
    g.drawImage(base, 0, 0);
    hg.clearRect(0, 0, HW, HH);
    hg.globalCompositeOperation = 'lighter';

    stars.forEach(s => {
      const a = 0.25 + 0.75 * Math.max(0, cyc(t, s.n, s.ph)) ** 3;
      g.fillStyle = `rgba(255,236,190,${a})`; g.fillRect(s.x, s.y, 1, 1);
      if (a > 0.8) sparkle(hg, s.x * P + 1, s.y * P + 1, 6 * a, a * 0.8);
    });
    embers.forEach(e => {
      const y = EDGE - ((e.y0 + EMB_RANGE * e.k * t / L) % EMB_RANGE);
      const x = e.x0 + cyc(t, 1, e.ph) * 3;
      const a = clamp((y - EMB_TOP) / 60, 0, 1) * 0.7;
      g.fillStyle = `rgba(255,170,80,${a})`; g.fillRect(Math.round(x), Math.round(y), 1, 1);
      glowDot(hg, x * P + 1, y * P + 1, 5, '255,150,60', a * 0.35);
    });

    bursts.forEach(b => {
      const age = ((t - b.t0) % L + L) % L;
      if (age < RISE) {                                   // rocket
        const k = age / RISE, e = 1 - (1 - k) ** 2;
        const ry = 120 + (b.ty - 120) * e, rx = b.x + cyc(t, 33) * 0.6;
        for (let i = 1; i <= 7; i++) {
          const kk = Math.max(0, (age - i * 22) / RISE), ee = 1 - (1 - kk) ** 2;
          g.fillStyle = `rgba(255,210,140,${(1 - i / 8) * 0.7})`; g.fillRect(Math.round(b.x), Math.round(120 + (b.ty - 120) * ee), 1, 1);
        }
        g.fillStyle = '#FFF6DA'; g.fillRect(Math.round(rx), Math.round(ry), 1, 1);
        glowDot(hg, rx * P + 1, ry * P + 1, 7, '255,220,160', 0.6);
        return;
      }
      const n = (age - RISE) / FR;
      if (n < 18) glowDot(hg, b.x * P, b.ty * P, 70, b.pal[1], (1 - n / 18) * 0.45);
      b.parts.forEach(p => {
        if (n >= p.max) return;
        const k = n / p.max;
        let a = 1 - k * k;
        if (p.tw && k > 0.45) a *= Math.sin(n * 1.3) > 0 ? 1 : 0.15;
        const c = col(b.pal, k);
        const [x, y] = partPos(b, p, n);
        if (y >= EDGE - 2) return;
        for (let i = 5; i >= 1; i--) {
          if (n - i < 0) continue;
          const [tx, ty] = partPos(b, p, n - i);
          g.fillStyle = `rgba(${c},${a * (1 - i / 6) * 0.5})`; g.fillRect(Math.round(tx), Math.round(ty), 1, 1);
        }
        g.fillStyle = `rgba(${c},${a})`; g.fillRect(Math.round(x), Math.round(y), 1, 1);
        glowDot(hg, x * P + 1, y * P + 1, 6, b.pal[1], a * 0.55);
      });
    });

    g.fillStyle = 'rgba(120,64,24,.85)';
    strings.forEach(s => s.pts.forEach(([x, y]) => g.fillRect(x, y, 1, 1)));
    bulbs.forEach(bl => {
      const a = 0.35 + 0.65 * (0.5 + 0.5 * cyc(t, bl.n, bl.ph));
      const rgb = bl.warm ? '255,214,130' : '255,246,220';
      g.fillStyle = `rgba(${rgb},${0.4 + a * 0.6})`; g.fillRect(bl.x, bl.y, 2, 2);
      g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(bl.x, bl.y, 1, 1);
      glowDot(hg, bl.x * P + 2, bl.y * P + 2, 9 + a * 8, '255,190,90', a * 0.65);
    });

    const gx = (Math.floor(t / L * nDrops * 2) % nDrops) * SC;
    glowDot(hg, gx * P, (scallopY(gx) + 7) * P, 9, '255,120,120', 0.55);
    hg.globalCompositeOperation = 'source-over';

    // freeze the BG inside the 375x70 text slot: restore static art, fade the light layer out
    g.drawImage(base, 0, BLY, LW, BLH_, 0, BLY, LW, BLH_);
    const F = 10, fm = hg.createLinearGradient(0, BAND_Y - F, 0, BAND_Y + BAND_H + F);
    fm.addColorStop(0, 'rgba(0,0,0,0)'); fm.addColorStop(F / (BAND_H + 2 * F), 'rgba(0,0,0,1)');
    fm.addColorStop(1 - F / (BAND_H + 2 * F), 'rgba(0,0,0,1)'); fm.addColorStop(1, 'rgba(0,0,0,0)');
    hg.globalCompositeOperation = 'destination-out';
    hg.fillStyle = fm; hg.fillRect(0, BAND_Y - F, HW, BAND_H + 2 * F);
    hg.globalCompositeOperation = 'source-over';
  }

  /* ===================== TEXT 375 x 70 ===================== */
  const BW = 375, BH = 70, BLW = Math.ceil(BW / P), BLH = BH / P;
  const bnCv = document.getElementById('banner');
  bnCv.width = BLW; bnCv.height = BLH;
  const bc = bnCv.getContext('2d');
  const bgl = setupGlow(document.getElementById('bannerGlow'), BW, BH);
  let textLayer = null, maskPx = [], diyaX = 0;
  const BASELINE = 25, DIYA_W = 24;

  function buildText() {
    const m = document.createElement('canvas'); m.width = BLW; m.height = BLH;
    const mc = m.getContext('2d');
    let fs = 21, w1, w2, total; const gap = 5, MAXW = BLW - 16;
    do {
      mc.font = `700 ${fs}px "Cinzel Decorative", Georgia, serif`;
      w1 = mc.measureText('Happy').width; w2 = mc.measureText('Diwali').width;
      total = w1 + gap + DIYA_W + gap + w2;
    } while (total > MAXW && --fs > 10);
    const x0 = Math.round((BLW - total) / 2);
    diyaX = Math.round(x0 + w1 + gap);
    mc.fillStyle = '#000';
    mc.fillText('Happy', x0, BASELINE);
    mc.fillText('Diwali', Math.round(diyaX + DIYA_W + gap), BASELINE);
    const d = mc.getImageData(0, 0, BLW, BLH).data;
    const on = (x, y) => x >= 0 && y >= 0 && x < BLW && y < BLH && d[(y * BLW + x) * 4 + 3] > 105;
    let top = BLH, bot = 0;
    for (let y = 0; y < BLH; y++) for (let x = 0; x < BLW; x++) if (on(x, y)) { top = Math.min(top, y); bot = Math.max(bot, y); }
    const tl = document.createElement('canvas'); tl.width = BLW; tl.height = BLH;
    const tc = tl.getContext('2d');
    const STOPS = [[255, 248, 214], [255, 220, 130], [245, 172, 60], [204, 116, 26], [140, 70, 14]];
    const gold = k => { const p = k * (STOPS.length - 1), i = Math.min(STOPS.length - 2, Math.floor(p)), f = p - i;
      return STOPS[i].map((v, j) => Math.round(v + (STOPS[i + 1][j] - v) * f)); };
    maskPx = [];
    for (let y = 0; y < BLH; y++) for (let x = 0; x < BLW; x++) {
      if (on(x, y)) continue;
      if (on(x - 1, y - 1) || on(x - 1, y) || on(x, y - 1)) { tc.fillStyle = 'rgba(43,5,7,.85)'; tc.fillRect(x, y, 1, 1); }
      else if (on(x + 1, y) || on(x, y + 1)) { tc.fillStyle = 'rgba(58,8,10,.75)'; tc.fillRect(x, y, 1, 1); }
    }
    for (let y = 0; y < BLH; y++) for (let x = 0; x < BLW; x++) {
      if (!on(x, y)) continue;
      let c = gold(clamp((y - top) / Math.max(1, bot - top), 0, 1));
      if (!on(x, y - 1)) c = [255, 252, 236];
      else if (!on(x, y + 1)) c = c.map(v => Math.round(v * 0.62));
      else if (!on(x - 1, y)) c = c.map(v => Math.min(255, v + 18));
      tc.fillStyle = `rgb(${c})`; tc.fillRect(x, y, 1, 1);
      maskPx.push([x, y]);
    }
    textLayer = tl;
  }

  const sparkles = Array.from({ length: 16 }, () => ({ x: rnd(16, BW - 16), y: rnd(8, 60), t0: rnd(0, L), life: rnd(500, 900), s: rnd(4, 7) }));

  function drawDiya(t) {
    const x = diyaX, by = 18;
    const bg = bc.createLinearGradient(0, by, 0, by + 9);
    bg.addColorStop(0, '#F7A23A'); bg.addColorStop(0.5, '#C9601A'); bg.addColorStop(1, '#6E2A08');
    bc.fillStyle = bg; bc.beginPath();
    bc.moveTo(x, by + 1); bc.lineTo(x + DIYA_W, by - 1); bc.quadraticCurveTo(x + DIYA_W - 3, by + 9, x + DIYA_W / 2, by + 9);
    bc.quadraticCurveTo(x + 3, by + 9, x, by + 1); bc.fill();
    bc.fillStyle = '#FFE08A'; bc.fillRect(x + 1, by, DIYA_W - 3, 1);
    bc.fillStyle = '#FFF4CC'; bc.fillRect(x + 4, by + 2, 3, 1);
    bc.fillStyle = 'rgba(255,220,140,.6)';
    for (let i = 0; i < 4; i++) bc.fillRect(x + 7 + i * 3, by + 4, 1, 1);
    bc.fillStyle = '#5A2006'; bc.fillRect(x + DIYA_W / 2 - 3, by + 9, 6, 2);
    const fl = 1 + 0.12 * cyc(t, 44) + 0.08 * cyc(t, 107);
    const sway = cyc(t, 15) * 1.2;
    const fx = x + DIYA_W - 6, fy = by - 1, fh = 11 * fl;
    const fg = bc.createLinearGradient(0, fy - fh, 0, fy);
    fg.addColorStop(0, 'rgba(255,240,180,.9)'); fg.addColorStop(0.4, '#FFC93C'); fg.addColorStop(1, '#FF6A13');
    bc.fillStyle = fg; bc.beginPath();
    bc.moveTo(fx, fy); bc.quadraticCurveTo(fx - 4, fy - fh * 0.45, fx + sway, fy - fh); bc.quadraticCurveTo(fx + 4, fy - fh * 0.45, fx, fy); bc.fill();
    bc.fillStyle = '#FFFFFF'; bc.fillRect(Math.round(fx - 0.5), Math.round(fy - 4), 1, 3);
    glowDot(bgl, fx * P, (fy - fh * 0.45) * P, 24 * fl, '255,170,60', 0.55);
    glowDot(bgl, fx * P, (fy - fh * 0.5) * P, 9, '255,245,210', 0.7);
  }

  function drawText(t) {
    bc.clearRect(0, 0, BLW, BLH);
    bgl.clearRect(0, 0, BW, BH);
    bgl.globalCompositeOperation = 'lighter';
    if (textLayer) {
      const bob = Math.round(cyc(t, 1) * 0.6);
      bc.drawImage(textLayer, 0, bob);
      const sx = (t / L) * (BLW + 80) - 40;
      bc.fillStyle = 'rgba(255,255,255,.75)';
      maskPx.forEach(([x, y]) => { const d = x + y * 0.5 - sx; if (d > 0 && d < 4) bc.fillRect(x, y + bob, 1, 1); });
      glowDot(bgl, (sx + 2) * P, 34, 20, '255,240,200', 0.22);
    }
    drawDiya(t);
    sparkles.forEach(s => {
      const k = (((t - s.t0) % L + L) % L) / s.life;
      if (k < 1) sparkle(bgl, s.x, s.y, s.s * Math.sin(k * Math.PI), Math.sin(k * Math.PI));
    });
    bgl.globalCompositeOperation = 'source-over';
  }

  /* ===================== public + loop ===================== */
  const renderAt = t => { t = ((t % L) + L) % L; drawBg(t); drawText(t); };
  const ready = (document.fonts ? document.fonts.load('700 21px "Cinzel Decorative"').catch(() => {}) : Promise.resolve()).then(buildText);
  window.HT = { L, renderAt, ready, size: { bg: [HW, HH], text: [BW, BH] } };

  if (EXPORT) return;
  let playing = true;
  window.HT.setPlaying = p => { playing = p; if (p) requestAnimationFrame(loop); };
  function loop(t) { if (!playing) return; renderAt(t); if (!reduce) requestAnimationFrame(loop); }
  ready.then(() => reduce ? renderAt(2600) : requestAnimationFrame(loop));
})();

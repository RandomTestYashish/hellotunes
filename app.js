/* Hellotunes festive header preview.
   Static HD background + vector Lottie text (375x70) chosen by festival x version x animation style.
   URL state: ?fest=christmas&text=v2&style=reveal&lines=1 */
(() => {
  const V = '202612051330';
  const $ = id => document.getElementById(id);
  const body = document.body, params = new URLSearchParams(location.search);
  const lines = $('linesToggle'), pause = $('pauseToggle'), note = $('lottieNote');
  const holder = $('lottieText'), festSel = $('festival'), styleSel = $('styleSel'), verSel = $('versionSel');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const BG = {
    diwali: { img: 'assets/bg-diwali-beats.jpg', lottie: 'lottie/diwali/bg-375x353.json' },
    'diwali-figma': { img: 'assets/bg-diwali-figma.jpg', lottie: 'lottie/diwali-figma/bg-375x353.json' },
    'diwali-lights': { img: 'assets/bg-diwali-lights.jpg', lottie: 'lottie/diwali-lights/bg-375x353.json' },
    christmas: { img: 'assets/bg-christmas-mixtape.jpg', lottie: 'lottie/christmas/bg-375x353.json' },
    'christmas-cabin': { img: 'assets/bg-christmas-cabin.jpg', lottie: 'lottie/christmas-cabin/bg-375x353.json' },
    'christmas-grid': { img: 'assets/bg-christmas-twinkle-grid.jpg', lottie: 'lottie/christmas-grid/bg-375x353.json' },
    'holiday-grid': { img: 'assets/bg-holiday-midnight-gala-hd.jpg', lottie: 'lottie/holiday-grid/bg-375x353.json', size: '1500×1412 (@4x HD)', scale: '@4x' },
    newyear: { img: 'assets/bg-newyear-figma-ai.jpg', lottie: 'lottie/newyear/bg-375x353.json' },
  };
  let bgAnim = null;
  const setBg = id => {           // animated BG (Twinkle Grid) plays its Lottie; others use the still HD image
    const b = BG[id], holder = $('lottieBg');
    $('bgImg').src = `${b.img}?v=${V}`;
    if (bgAnim) { bgAnim.destroy(); bgAnim = null; }
    holder.replaceChildren(); holder.hidden = !b.animated;
    if (b.animated && window.lottie) {
      bgAnim = lottie.loadAnimation({ container: holder, renderer: 'canvas', loop: true, autoplay: !reduce && !pause.checked,
        path: `${b.lottie}?v=${V}`, rendererSettings: { preserveAspectRatio: 'xMidYMid slice', clearCanvas: true } });
      bgAnim.addEventListener('DOMLoaded', () => { if (reduce) bgAnim.goToAndStop(8, true); });
    }
  };
  let anim = null, manifest = null, content = null;
  const state = { fest: params.get('fest') || 'diwali', text: params.get('text') || 'v1', style: params.get('style') || 'story' };

  // keep the 375x812 phone fully visible: scale down on short windows (desktop fixed layout)
  const fit = () => {
    const sc = Math.min(1, (window.innerHeight - 40) / 836);
    document.documentElement.style.setProperty('--phone-scale', sc.toFixed(3));
  };
  fit(); addEventListener('resize', fit);
  const toggle = $('panelToggle'), panel = $('panel');
  toggle.addEventListener('click', () => {
    const open = panel.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
    toggle.querySelector('span').textContent = open ? 'Close' : 'Preview & downloads';
  });

  const syncUrl = () => {
    params.set('fest', state.fest); params.set('text', state.text); params.set('style', state.style);
    history.replaceState(null, '', `${location.pathname}?${params}`);
  };
  const radio = (box, name, items, current, onPick, cls) => {
    box.querySelectorAll('label').forEach(n => n.remove());
    items.forEach(it => {
      const lab = document.createElement('label'); lab.className = cls;
      const input = document.createElement('input'); input.type = 'radio'; input.name = name; input.value = it.id;
      input.checked = it.id === current; input.addEventListener('change', () => onPick(it.id));
      lab.append(input);
      if (cls === 'ver') { const sp = document.createElement('span'); const b = document.createElement('b'); b.textContent = it.id.toUpperCase(); sp.append(b, it.label); lab.append(sp); }
      else lab.append(it.label);
      box.append(lab);
    });
  };

  const play = () => {
    const fest = manifest.festivals.find(f => f.id === state.fest) || manifest.festivals[0];
    state.fest = fest.id;
    if (!fest.versions.some(v => v.id === state.text)) state.text = fest.versions[0].id;
    if (!manifest.styles.some(s => s.id === state.style)) state.style = manifest.styles[0].id;
    const ver = fest.versions.find(v => v.id === state.text);
    const file = `lottie/${fest.id}/${ver.id}-${state.style}.json`;

    [...body.classList].filter(c => c.startsWith('theme-')).forEach(c => body.classList.remove(c));
    body.classList.add(`theme-${fest.id}`);
    setBg(fest.id);
    renderContent(fest.id);
    document.querySelector('.layer-text').setAttribute('aria-label', ver.label.replace('→', '').replace(/\s+/g, ' '));

    if (window.lottie) {
      if (anim) anim.destroy();
      holder.innerHTML = '';
      anim = lottie.loadAnimation({ container: holder, renderer: 'svg', loop: true, autoplay: !reduce && !pause.checked,
        path: `${file}?v=${V}`, rendererSettings: { preserveAspectRatio: 'xMidYMid meet' } });
      anim.addEventListener('DOMLoaded', () => { if (reduce) anim.goToAndStop(60, true); });
      anim.addEventListener('data_failed', () => { note.textContent = 'Could not load the text Lottie.'; });
    } else note.textContent = 'Lottie player failed to load.';

    const base = `hellotunes-${fest.id}`;
    const t = $('textDownload'); t.href = file; t.setAttribute('download', `${base}-text-375x70-${ver.id}-${state.style}.json`);
    $('textDownloadMeta').textContent = `Lottie JSON · 375×70 · ${fest.label} ${ver.id} · ${manifest.styles.find(s => s.id === state.style).label}`;
    const bl = $('bgLottieDownload'); bl.href = BG[fest.id].lottie; bl.setAttribute('download', `${base}-bg-375x353.json`);
    $('bgLottieMeta').textContent = `Lottie JSON · 375×353 · ${fest.label} · static`;
    const bi = $('bgImgDownload'); bi.href = BG[fest.id].img; bi.setAttribute('download', `${base}-bg-375x353${BG[fest.id].scale || '@3x'}.jpg`);
    $('bgImgMeta').textContent = `JPG · ${BG[fest.id].size || '1125×1059 (@3x)'} · ${fest.label}`;
    $('bgLottieMeta').textContent = `Lottie JSON · 375×353 · ${fest.label} · ${BG[fest.id].animated ? 'animated' : 'static'}`;
    syncUrl();
  };

  // thumbnails, manage card and rails follow the festival (data/themes.json)
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const img = (src, size, cls) => { const i = new Image(size, size); i.src = src; i.alt = ''; i.loading = 'lazy'; if (cls) i.className = cls; return i; };
  const renderContent = id => {
    if (!content || !content[id] || body.dataset.content === id) return;
    const t = content[id], cov = s => `${s.art || `assets/covers/${id}/${s.id}.jpg`}?v=${V}`;
    $('picks').replaceChildren(...t.picks.map(s => {
      const li = el('li'), art = el('span', 'pick-art'); art.append(img(cov(s), 105)); li.title = `${s.title} · ${s.sub}`;
      li.append(art, el('span', 'pick-title', s.title)); return li;
    }));
    const rail = list => list.map(s => { const li = el('li'); li.append(img(cov(s), 149), el('strong', null, s.title), el('span', null, s.sub)); return li; });
    $('trending').replaceChildren(...rail(t.trending));
    $('special').replaceChildren(...rail(t.special));
    const m = $('manage');
    m.querySelector('.manage-art').src = cov(t.manage);
    m.querySelector('strong').textContent = t.manage.title;
    m.querySelector('.sub').textContent = t.manage.sub;
    $('picks').scrollLeft = 0;
    body.dataset.content = id;
  };

  const fillSelect = (sel, items, current, label = it => it.label) => {
    sel.replaceChildren(...items.map(it => { const o = document.createElement('option'); o.value = it.id; o.textContent = label(it); return o; }));
    sel.value = items.some(it => it.id === current) ? current : items[0].id;
  };
  const renderLists = () => {
    const fest = manifest.festivals.find(f => f.id === state.fest) || manifest.festivals[0];
    fillSelect(verSel, fest.versions, state.text, v => `${v.id.toUpperCase()} · ${v.label}`);
    state.text = verSel.value;
  };

  Promise.all([fetch(`lottie/manifest.json?v=${V}`).then(r => r.json()), fetch(`data/themes.json?v=${V}`).then(r => r.json())]).then(([m, c]) => {
    manifest = m; content = c;
    m.festivals.forEach(f => { const o = document.createElement('option'); o.value = f.id; o.textContent = f.label; festSel.append(o); });
    festSel.value = m.festivals.some(f => f.id === state.fest) ? state.fest : m.festivals[0].id;
    state.fest = festSel.value;
    festSel.addEventListener('change', () => { state.fest = festSel.value; state.text = 'v1'; renderLists(); play(); });
    fillSelect(styleSel, m.styles, state.style); state.style = styleSel.value;
    styleSel.addEventListener('change', () => { state.style = styleSel.value; play(); });
    verSel.addEventListener('change', () => { state.text = verSel.value; play(); });
    renderLists(); play();
  }).catch(() => { note.textContent = 'Could not load the festival list.'; });

  $('replay').addEventListener('click', () => { if (!anim) return; pause.checked = false; anim.goToAndPlay(0, true); if (bgAnim) bgAnim.goToAndPlay(0, true); });
  pause.addEventListener('change', () => [anim, bgAnim].forEach(a => a && (pause.checked ? a.pause() : a.play())));
  const setLines = on => { body.classList.toggle('lines', on); on ? params.set('lines', '1') : params.delete('lines'); history.replaceState(null, '', `${location.pathname}?${params}`); };
  lines.addEventListener('change', () => setLines(lines.checked));
  lines.checked = params.get('lines') === '1'; body.classList.toggle('lines', lines.checked);
})();

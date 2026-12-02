/* Header: vector Lottie text over a static HD background.
   Panel: text version picker (?text=v2), replay, preview lines (?lines=1), pause. */
(() => {
  const V = '202612021509';
  const body = document.body;
  const params = new URLSearchParams(location.search);
  const lines = document.getElementById('linesToggle');
  const pause = document.getElementById('pauseToggle');
  const note = document.getElementById('lottieNote');
  const box = document.getElementById('versions');
  const dl = document.getElementById('textDownload');
  const holder = document.getElementById('lottieText');
  const toggle = document.getElementById('panelToggle'), panel = document.getElementById('panel');
  toggle.addEventListener('click', () => { const open = panel.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(open)); toggle.textContent = open ? '✕ Close' : '⚙ Preview & downloads'; });
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let anim = null, versions = [];

  const syncUrl = () => {
    const q = params.toString();
    history.replaceState(null, '', location.pathname + (q ? `?${q}` : ''));
  };

  const load = v => {
    if (!window.lottie) { note.textContent = 'Lottie player failed to load.'; return; }
    if (anim) anim.destroy();
    holder.innerHTML = '';
    anim = lottie.loadAnimation({
      container: holder, renderer: 'svg', loop: true, autoplay: !reduce && !pause.checked,
      path: `lottie/${v.file}?v=${V}`, rendererSettings: { preserveAspectRatio: 'xMidYMid meet' },
    });
    anim.addEventListener('DOMLoaded', () => { if (reduce) anim.goToAndStop(60, true); });
    anim.addEventListener('data_failed', () => { note.textContent = 'Could not load the text Lottie.'; });
    dl.href = `lottie/${v.file}`;
    dl.setAttribute('download', v.file);
    document.getElementById('textDownloadMeta').textContent = `Lottie JSON · 375×70 · ${v.id}`;
    document.querySelector('.layer-text').setAttribute('aria-label', v.label.replace(/[→(].*?$/, '').trim());
    params.set('text', v.id); syncUrl();
  };

  fetch(`lottie/versions.json?v=${V}`).then(r => r.json()).then(list => {
    versions = list;
    const pick = versions.find(v => v.id === params.get('text')) || versions[0];
    versions.forEach(v => {
      const lab = document.createElement('label');
      lab.className = 'ver';
      lab.innerHTML = `<input type="radio" name="textver" value="${v.id}"><span><b>${v.id.toUpperCase()}</b></span>`;
      lab.querySelector('span').append(v.label);
      const input = lab.querySelector('input');
      input.checked = v === pick;
      input.addEventListener('change', () => load(v));
      box.append(lab);
    });
    load(pick);
  }).catch(() => { note.textContent = 'Could not load the version list.'; });

  document.getElementById('replay').addEventListener('click', () => {
    if (!anim) return; pause.checked = false; anim.goToAndPlay(0, true);
  });
  pause.addEventListener('change', () => anim && (pause.checked ? anim.pause() : anim.play()));
  const setLines = on => { body.classList.toggle('lines', on); on ? params.set('lines', '1') : params.delete('lines'); syncUrl(); };
  lines.addEventListener('change', () => setLines(lines.checked));
  lines.checked = params.get('lines') === '1'; body.classList.toggle('lines', lines.checked);
})();

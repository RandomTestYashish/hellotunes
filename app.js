/* Preview controls: Live vs Lottie, preview lines, pause. State is kept in the URL (?mode=lottie&lines=1). */
(() => {
  const body = document.body;
  const params = new URLSearchParams(location.search);
  const note = document.getElementById('lottieNote');
  const lines = document.getElementById('linesToggle');
  const pause = document.getElementById('pauseToggle');
  const segBtns = [...document.querySelectorAll('.seg button')];
  const anims = {};
  let mode = 'live';

  const sync = () => {
    params.set('mode', mode);
    lines.checked ? params.set('lines', '1') : params.delete('lines');
    history.replaceState(null, '', `${location.pathname}?${params}`);
  };

  const loadLottie = () => {
    if (anims.bg || !window.lottie) {
      if (!window.lottie) note.textContent = 'Lottie player failed to load.';
      return;
    }
    note.textContent = 'Loading Lottie files…';
    const mk = (id, file) => lottie.loadAnimation({
      container: document.getElementById(id), renderer: 'canvas', loop: true, autoplay: !pause.checked,
      path: `lottie/${file}?v=202612021407`, rendererSettings: { preserveAspectRatio: 'xMidYMid slice', clearCanvas: true },
    });
    anims.bg = mk('lottieBg', 'hellotunes-bg-375x353.json');
    anims.text = mk('lottieText', 'hellotunes-text-375x70.json');
    let n = 0;
    const done = () => { if (++n === 2) { note.textContent = 'Playing the exported Lottie files.'; anims.bg.goToAndPlay(0, true); anims.text.goToAndPlay(0, true); if (pause.checked) setPaused(true); } };
    anims.bg.addEventListener('DOMLoaded', done); anims.text.addEventListener('DOMLoaded', done);
    const fail = () => { note.textContent = 'Could not load the Lottie files.'; };
    anims.bg.addEventListener('data_failed', fail); anims.text.addEventListener('data_failed', fail);
  };

  const setMode = m => {
    mode = m;
    body.classList.toggle('mode-lottie', m === 'lottie');
    segBtns.forEach(b => b.setAttribute('aria-checked', String(b.dataset.mode === m)));
    if (m === 'lottie') loadLottie(); else note.textContent = '';
    window.HT && HT.setPlaying && HT.setPlaying(m === 'live' && !pause.checked);
    if (anims.bg) [anims.bg, anims.text].forEach(a => (m === 'lottie' && !pause.checked ? a.play() : a.pause()));
    sync();
  };
  const setPaused = p => {
    if (mode === 'live') HT.setPlaying && HT.setPlaying(!p);
    if (anims.bg) [anims.bg, anims.text].forEach(a => (p ? a.pause() : mode === 'lottie' && a.play()));
  };

  segBtns.forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
  lines.addEventListener('change', () => { body.classList.toggle('lines', lines.checked); sync(); });
  pause.addEventListener('change', () => setPaused(pause.checked));

  lines.checked = params.get('lines') === '1';
  body.classList.toggle('lines', lines.checked);
  setMode(params.get('mode') === 'lottie' ? 'lottie' : 'live');
})();

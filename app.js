/* Header: vector Lottie text over a static HD background.
   Panel: replay, preview lines (?lines=1), pause. */
(() => {
  const body = document.body;
  const params = new URLSearchParams(location.search);
  const lines = document.getElementById('linesToggle');
  const pause = document.getElementById('pauseToggle');
  const note = document.getElementById('lottieNote');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  let anim = null;
  if (window.lottie) {
    anim = lottie.loadAnimation({
      container: document.getElementById('lottieText'), renderer: 'svg', loop: true, autoplay: !reduce,
      path: 'lottie/hellotunes-text-375x70.json?v=202612021419',
      rendererSettings: { preserveAspectRatio: 'xMidYMid meet', progressiveLoad: false },
    });
    anim.addEventListener('DOMLoaded', () => { if (reduce) anim.goToAndStop(110, true); });
    anim.addEventListener('data_failed', () => { note.textContent = 'Could not load the text Lottie.'; });
  } else note.textContent = 'Lottie player failed to load.';

  document.getElementById('replay').addEventListener('click', () => {
    if (!anim) return; pause.checked = false; anim.goToAndPlay(0, true);
  });
  pause.addEventListener('change', () => anim && (pause.checked ? anim.pause() : anim.play()));
  const setLines = on => {
    body.classList.toggle('lines', on);
    on ? params.set('lines', '1') : params.delete('lines');
    const q = params.toString(); history.replaceState(null, '', location.pathname + (q ? `?${q}` : ''));
  };
  lines.addEventListener('change', () => setLines(lines.checked));
  lines.checked = params.get('lines') === '1'; setLines(lines.checked);
})();

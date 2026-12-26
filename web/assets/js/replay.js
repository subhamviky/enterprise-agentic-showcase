// Turns a recorded list of steps into a player: a row per step across the participants, and one step in focus.
// ?step=7c opens that step. Without JavaScript the page shows every step in order.
for (const root of document.querySelectorAll('.sc-replay')) {
  const steps = [...root.querySelectorAll('.sc-step')];
  const make = (text, css) => Object.assign(document.createElement('button'), {type: 'button', textContent: text, className: css});
  const player = Object.assign(document.createElement('div'), {className: 'sc-player'});
  const count = Object.assign(document.createElement('span'), {className: 'sc-count'});
  count.setAttribute('role', 'status');
  const back = make('Previous', 'sc-prev'), next = make('Next step', 'sc-next'), all = make('Show all steps', 'sc-toggle');
  all.setAttribute('aria-pressed', 'false');
  player.append(back, next, count, all);
  root.querySelector('.sc-steps').before(player);

  const rows = steps.map((step, i) => {
    const {from, to, kind, step: id} = step.dataset, a = Math.min(from, to), n = Math.abs(from - to) + 1;
    const row = make('', `sc-k-${kind}`), line = document.createElement('i');
    row.append(Object.assign(document.createElement('span'), {textContent: id}), line);
    row.title = `Step ${id}: ${step.querySelector('h3').textContent}`;
    row.setAttribute('aria-label', row.title);
    line.className = `sc-line${n === 1 ? ' sc-self' : +from > +to ? ' sc-back' : ''}`;
    line.style.cssText = `grid-column:${a + 2}/span ${n};--n:${n}`;
    row.addEventListener('click', () => show(i, true));
    return row;
  });
  root.querySelector('.sc-lane-rows').append(...rows);
  root.querySelector('.sc-lanes').removeAttribute('aria-hidden');

  let now = 0;
  function show(i, remember) {
    now = Math.max(0, Math.min(i, steps.length - 1));
    steps.forEach((s, k) => s.classList.toggle('sc-now', k === now));
    rows.forEach((r, k) => k === now ? r.setAttribute('aria-current', 'step') : r.removeAttribute('aria-current'));
    back.disabled = now === 0;
    next.disabled = now === steps.length - 1;
    count.textContent = `${now + 1} of ${steps.length}`;
    if (remember) {
      const url = new URL(location);
      url.searchParams.set('step', steps[now].dataset.step);
      history.replaceState(null, '', url);
    }
  }
  back.addEventListener('click', () => show(now - 1, true));
  next.addEventListener('click', () => show(now + 1, true));
  all.addEventListener('click', () => {
    const on = root.classList.toggle('sc-all');
    all.setAttribute('aria-pressed', on);
    all.textContent = on ? 'Show one step' : 'Show all steps';
  });
  root.classList.add('sc-ready');
  const wanted = new URLSearchParams(location.search).get('step');
  const found = steps.findIndex(s => s.dataset.step === wanted);
  show(found < 0 ? 0 : found);
  if (found >= 0) root.scrollIntoView();
}

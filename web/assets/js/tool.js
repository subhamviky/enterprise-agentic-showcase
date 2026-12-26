// The interactive tools (showcase/tools/): Python draws the form and its result, this file shows them.
// A ready-made example is a file drawn when the website was built, so it opens without Python. The first edit
// downloads the Python runtime (python.js) and runs the same tool in the reader's browser.
import {python} from './python.js';

// Changes `now` into `next` in place, so the box being typed in keeps its focus, its cursor and its text.
function patch(now, next, typing) {
  if (now.nodeType === Node.TEXT_NODE) { if (now.data !== next.data) now.data = next.data; return; }
  for (const {name} of [...now.attributes]) if (!next.hasAttribute(name) && name !== 'open') now.removeAttribute(name);
  for (const {name, value} of next.attributes) if (now.getAttribute(name) !== value && name !== 'open') now.setAttribute(name, value);
  let at = now.firstChild;
  const same = (a, b) => a.nodeName === b.nodeName && a.dataset?.id === b.dataset?.id;
  for (const child of [...next.childNodes]) {
    let match = at;
    while (match && !same(match, child)) match = match.nextSibling;
    if (match) { while (at !== match) { const gone = at; at = at.nextSibling; gone.remove(); } at = at.nextSibling; patch(match, child, typing); }
    else now.insertBefore(child, at);
  }
  while (at) { const gone = at; at = at.nextSibling; gone.remove(); }
  if (now.type === 'checkbox') now.checked = next.checked;
  else if ('value' in now && /^(INPUT|TEXTAREA|SELECT)$/.test(now.nodeName) && now !== typing && now.value !== next.value) now.value = next.value;
}

function setUp(root) {
  const {tool} = root.dataset, links = JSON.parse(root.dataset.links), params = root.dataset.params.split(' ');
  const form = root.querySelector('.sc-form'), result = root.querySelector('.sc-result'), status = root.querySelector('.sc-state');
  const asks = [...document.querySelectorAll(`[data-for="${tool}"] button`)];
  let state = root.dataset.state, turn = 0, drawing = false, queue = Promise.resolve(), timer, sent = '';

  // A short message at the foot of the tool. A result's own line is only for phones, where the result is off screen.
  let hide;
  const say = (text, kind = 'note') => {
    clearTimeout(hide);
    status.textContent = text;
    status.dataset.kind = kind;
    if (kind !== 'wait') hide = setTimeout(() => { status.textContent = ''; }, kind === 'problem' ? 15_000 : 4000);
  };
  const draw = (shown, typing) => {
    drawing = true;                                                  // a box that is taken away still reports a change
    for (const [where, html] of [[form, shown.form], [result, shown.out]]) {
      const next = where.cloneNode();
      next.innerHTML = html;
      patch(where, next, typing);
    }
    drawing = false;
    state = shown.state;
    say(shown.summary, 'result');
  };
  async function open(id, inAddress = true) {
    const mine = ++turn;
    clearTimeout(timer);
    try {
      const file = await fetch(new URL(`../tools/${tool}/${encodeURIComponent(id)}.json`, import.meta.url));
      if (!file.ok) throw new Error(`HTTP ${file.status}`);
      const shown = await file.json();
      if (mine !== turn) return;
      sent = '';
      draw(shown);
      if (!inAddress) say('');
      for (const ask of asks) ask.setAttribute('aria-pressed', ask.dataset.start === id.split('.')[0]);
      if (!inAddress) return;
      const url = new URL(location);
      for (const p of params) shown.link[p] ? url.searchParams.set(p, shown.link[p]) : url.searchParams.delete(p);
      history.replaceState(null, '', url);
    } catch (error) {
      if (mine === turn) say(`Could not open that example (${error.message}). Check your connection and try again.`, 'problem');
    }
  }
  function edit(name, value) {
    const now = JSON.stringify([name, value]);
    clearTimeout(timer);
    if (now === sent) return;                                        // leaving a box that was already read
    sent = now;
    const mine = ++turn;
    queue = queue.then(async () => {
      try {
        const shown = await python('tool', {name: tool, state, field: name, value}, text => say(text, 'wait'));
        if (mine === turn) draw(shown, document.activeElement);
        else if (!turnOpened(mine)) state = shown.state;             // a newer edit builds on this one
      } catch (error) {
        sent = '';
        say(`The Python runtime could not start (${error.message}). Check your connection, then change a value to try again.`, 'problem');
      }
    });
  }
  let openedAt = 0;
  const turnOpened = mine => openedAt > mine;                        // an example was opened after that edit
  const openStart = (id, inAddress) => { openedAt = turn + 1; return open(id, inAddress); };

  const read = control => {
    const list = control.closest('[data-list]');
    if (list) {
      const add = list.querySelector('input[type=text]'), typed = add?.value.trim();
      if (add) add.value = '';
      return [list.dataset.list, [...[...list.querySelectorAll('input:checked')].map(i => i.value), ...(typed ? [typed] : [])]];
    }
    return [control.dataset.key, control.type === 'checkbox' ? control.checked : control.value];
  };
  form.addEventListener('change', event => {
    if (drawing) return;
    const control = event.target;
    if (control.matches('select[data-start]')) { if (control.value) openStart(control.value); return; }
    edit(...read(control));
  });
  form.addEventListener('input', event => {
    const control = event.target;
    if (!control.dataset.key || !control.matches('input[type=text], textarea')) return;
    clearTimeout(timer);
    timer = setTimeout(() => edit(...read(control)), 400);
  });
  root.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button) return;
    const text = button.closest('figure')?.querySelector('pre').textContent;
    if (button.dataset.start) openStart(button.dataset.start);
    else if (button.dataset.act) { sent = ''; edit(button.dataset.act, null); sent = ''; }
    else if ('copy' in button.dataset) {
      try { await navigator.clipboard.writeText(text); say('Copied.'); }
      catch { getSelection().selectAllChildren(button.closest('figure').querySelector('pre')); say('Selected: copy it with your keyboard.'); }
    } else if ('save' in button.dataset) {
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([text], {type: 'text/plain'}));
      link.download = button.dataset.save;
      link.click();
      URL.revokeObjectURL(link.href);
    }
  });
  for (const ask of asks) ask.addEventListener('click', () => openStart(ask.dataset.start));

  // A link such as ?service=settlement&example=... opens that example.
  const query = new URLSearchParams(location.search);
  let ids = Object.keys(links), asked = false;
  for (const p of params) {
    const found = query.has(p) ? ids.filter(id => links[id][p] === query.get(p).trim()) : [];
    if (found.length) { ids = found; asked = true; }
  }
  if (asked && ids[0] !== Object.keys(links)[0]) openStart(ids[0], false);
}
document.querySelectorAll('.sc-builder').forEach(setUp);

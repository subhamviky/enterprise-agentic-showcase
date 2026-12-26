// Shows one panel at a time (parts.py: choices, and {{ tabs }} in a page) and keeps the choice in the address, so
// ?tab=approval&step=approve opens that step and Back works. Without JavaScript every panel shows.
const roots = [...document.querySelectorAll('.sc-choices')].map(build);

function build(root) {
  const panels = [...root.querySelectorAll(':scope > .sc-panel')], {param, style, label, first} = root.dataset;
  const nav = Object.assign(document.createElement('div'), {className: 'sc-pick'});
  nav.setAttribute('role', 'tablist');
  nav.setAttribute('aria-label', label);
  if (style !== 'tabs') nav.setAttribute('aria-orientation', 'vertical');
  const buttons = panels.map((panel, i) => {
    const button = Object.assign(document.createElement('button'), {type: 'button', textContent: panel.dataset.label, id: `pick-${panel.id}`});
    button.setAttribute('role', 'tab');
    button.setAttribute('aria-controls', panel.id);
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', button.id);
    button.addEventListener('click', () => choose(i));
    button.addEventListener('keydown', event => {
      const to = {ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: panels.length - 1}[event.key];
      if (to === undefined) return;
      event.preventDefault();
      choose((to + panels.length) % panels.length);
      buttons[(to + panels.length) % panels.length].focus();
    });
    return button;
  });
  nav.append(...buttons);
  const select = document.createElement('select');                    // on phones, instead of a long list
  select.className = 'sc-select';
  select.setAttribute('aria-label', label);
  select.append(...panels.map((p, i) => new Option(p.dataset.label, i)));
  select.addEventListener('change', () => choose(+select.value));
  root.prepend(nav, ...(style === 'tabs' ? [] : [select]));

  let now = 0, back, next;
  if (style === 'steps') {
    const row = Object.assign(document.createElement('div'), {className: 'sc-player'});
    const make = (text, css, by) => {
      const b = Object.assign(document.createElement('button'), {type: 'button', textContent: text, className: css});
      b.addEventListener('click', () => choose(now + by));
      return b;
    };
    row.append(back = make('Previous', 'sc-prev', -1), next = make('Next step', 'sc-next', 1));
    root.append(row);
  }
  function show(i) {
    now = i;
    panels.forEach((p, k) => { p.hidden = k !== i; });
    buttons.forEach((b, k) => { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; });
    select.value = i;
    if (back) { back.disabled = i === 0; next.disabled = i === panels.length - 1; }
  }
  function choose(i) {
    show(i);
    const url = new URL(location);
    url.hash = '';
    url.searchParams.set(param, panels[i].dataset.id);
    for (const other of document.querySelectorAll('[data-param]'))     // forget choices on panels now closed
      if (other.closest('.sc-panel[hidden]')) url.searchParams.delete(other.dataset.param);
    history.pushState(null, '', url);
  }
  root.classList.add('sc-ready', `sc-as-${style}`);
  return {root, panels, param, first, show};
}

function read() {
  const query = new URLSearchParams(location.search), target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  const asked = ({panels, param}) => panels.findIndex(p => p.dataset.id === (query.get(param) ?? '').trim().toLowerCase());
  for (const it of roots) {
    let i = target ? it.panels.findIndex(p => p.contains(target)) : -1;
    if (i < 0) i = asked(it);
    if (i < 0) i = it.panels.findIndex(p => roots.some(r => p.contains(r.root) && asked(r) >= 0)
      || [...p.querySelectorAll('input[data-param], [data-opens]')].some(f => query.get(f.dataset.param ?? f.dataset.opens)));
    if (i < 0) i = it.panels.findIndex(p => p.dataset.id === it.first);
    it.show(Math.max(i, 0));
  }
  target?.scrollIntoView();
}
addEventListener('popstate', read);
addEventListener('hashchange', read);
read();

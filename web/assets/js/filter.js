// Search and filters for a list of entries (studio.py: studio_catalog). ?q=Dispatcher starts with that search.
for (const root of document.querySelectorAll('.sc-filter')) {
  const search = root.querySelector('input'), selects = [...root.querySelectorAll('select')];
  const entries = [...root.querySelectorAll('.sc-entry')];
  const update = () => {
    const words = search.value.trim().toLowerCase();
    const shown = entries.filter(e => e.dataset.text.includes(words) && selects.every(s => !s.value || e.dataset[s.dataset.field] === s.value));
    for (const e of entries) e.hidden = !shown.includes(e);
    for (const g of root.querySelectorAll('.sc-group')) g.hidden = !g.querySelector('.sc-entry:not([hidden])');
    root.querySelector('.sc-shown').textContent = `Showing ${shown.length} of ${entries.length}`;
    root.querySelector('.sc-none').hidden = shown.length > 0;
    return shown;
  };
  const read = () => {
    search.value = new URLSearchParams(location.search).get('q') ?? '';
    const shown = update();
    const exact = shown.find(e => e.querySelector('summary strong').textContent.toLowerCase() === search.value.trim().toLowerCase());
    if (exact) exact.open = true;
  };
  search.addEventListener('input', () => {
    update();
    const url = new URL(location);
    search.value.trim() ? url.searchParams.set('q', search.value.trim()) : url.searchParams.delete('q');
    history.replaceState(null, '', url);
  });
  for (const s of selects) s.addEventListener('change', update);
  addEventListener('popstate', read);
  read();
}

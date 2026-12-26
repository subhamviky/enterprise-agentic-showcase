// The editable statement. The rules are showcase/matching.py, run by python.js; this file only draws the table.
import {python} from './python.js';

const root = document.getElementById('reconcile');
const $ = id => document.getElementById(id);
const body = root.querySelector('tbody'), status = $('rc-status'), limit = $('rc-limit'), file = $('rc-file');
const template = body.rows[0].cloneNode(true), original = body.innerHTML, firstLimit = limit.value;
const firstCounts = $('rc-counts').textContent, firstStatus = status.textContent;
let turn = 0, timer;

const say = (text, problem = false) => { status.textContent = text; status.classList.toggle('sc-problem', problem); };
const values = () => [...body.rows].map(row =>
  Object.fromEntries([...row.querySelectorAll('input')].map(i => [i.dataset.col, i.value])));

function fill(row, difference, outcome) {
  row.querySelector('.sc-diff').textContent = difference;
  row.querySelector('.sc-outcome').textContent = outcome;
}

function addRow(data = {}) {
  const row = template.cloneNode(true);
  for (const input of row.querySelectorAll('input')) {
    input.value = data[input.dataset.col] ?? '';
    input.setAttribute('aria-label', input.getAttribute('aria-label').replace(/\d+$/, body.rows.length + 1));
  }
  fill(row, '', '');
  body.append(row);
  return row;
}

async function update() {
  const mine = ++turn, rows = values();
  const filled = rows.map((r, i) => i).filter(i => rows[i].bank_line.trim() || rows[i].bank_amount.trim());
  root.classList.add('sc-busy');
  try {
    const result = await python('reconcile', {rows, limit: limit.value}, say);
    if (mine !== turn) return;                       // a newer edit is on its way
    if (result.error) { say(result.error, true); return; }
    [...body.rows].forEach(row => fill(row, '', ''));
    result.rows.forEach((r, k) => fill(body.rows[filled[k]], r.difference ?? '', r.outcome));
    $('rc-counts').firstChild.textContent = Object.entries(result.counts).map(([k, v]) => `${k}: ${v}`).join(' · ');
    say('Worked out in your browser by the same Python the showcase tests.');
  } catch (error) {
    if (mine === turn) say(`The Python runtime could not start (${error.message}). Check your connection, then change a value to try again.`, true);
  } finally {
    if (mine === turn) root.classList.remove('sc-busy');
  }
}
const soon = () => { clearTimeout(timer); timer = setTimeout(update, 250); };

body.addEventListener('input', soon);
limit.addEventListener('input', soon);
$('rc-add').addEventListener('click', () => {
  if (body.rows.length >= +root.dataset.max) return say(`At most ${root.dataset.max} rows.`, true);
  addRow().querySelector('input').focus();
});
$('rc-reset').addEventListener('click', () => {
  clearTimeout(timer); turn++;
  body.innerHTML = original; limit.value = firstLimit; file.value = '';
  $('rc-counts').firstChild.textContent = firstCounts; root.classList.remove('sc-busy'); say(firstStatus);
});
$('rc-sample').addEventListener('click', () => {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([JSON.parse(root.dataset.sample)], {type: 'text/csv'}));
  link.download = 'sample_statement.csv';
  link.click();
  URL.revokeObjectURL(link.href);
});
file.addEventListener('change', async () => {
  if (!file.files[0]) return;
  try {
    const text = new TextDecoder('utf-8', {fatal: true}).decode(await file.files[0].arrayBuffer());
    const result = await python('read_csv', {text}, say);
    if (result.error) return say(`${result.error} The table is unchanged.`, true);
    body.replaceChildren();
    result.rows.forEach(addRow);
    if (!body.rows.length) addRow();
    await update();
  } catch (error) {
    say(`Could not use that file (${error.message}). The table is unchanged.`, true);
  }
});

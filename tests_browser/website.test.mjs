// Opens the built website (build/site) in Chromium under the address path GitHub Pages uses.
//   python -m tools.website.build && node --test "tests_browser/*.test.mjs"
import {test, before, after} from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import {readFile} from 'node:fs/promises';
import {createRequire} from 'node:module';

const require = createRequire(import.meta.url);
const BROWSER = process.env.BROWSER ?? 'chromium';                       // or firefox, or webkit (Safari's engine)
const PHONE = {viewport: {width: 360, height: 780}, hasTouch: true, ...(BROWSER === 'firefox' ? {} : {isMobile: true})};
const SITE = new URL('../build/site/', import.meta.url), BASE = '/enterprise-agentic-showcase/';
const TYPES = {html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', wasm: 'application/wasm', json: 'application/json'};
const PAGES = ['', 'docs/', 'run-locally/', 'payments-reconciliation/', 'finance-assistant/', 'agent-patterns/', 'guardrails/',
  'framework-studio/', 'managed-providers/', 'capability-algorithms/', 'request-builder/', 'config-builder/', 'api-builder/',
  'reading-guide/', 'evidence/', 'ai-assisted-sdlc/'];
// The choices that change what a page shows.
const VIEWS = ['finance-assistant/?step=approve', 'finance-assistant/?turn=4', 'finance-assistant/?task=9', 'agent-patterns/?step=13',
  'framework-studio/?view=capabilities', 'framework-studio/?pattern=adaptive', 'framework-studio/?view=build',
  'managed-providers/?profile=google_vertex', 'managed-providers/?profile=grok_azure', 'managed-providers/?view=coverage', 'managed-providers/?view=matrix', 'managed-providers/?view=decide',
  'capability-algorithms/?view=structures', 'capability-algorithms/?question=route', 'request-builder/?command=change-pr',
  'config-builder/?preset=config-scoped', 'api-builder/?service=settlement', 'reading-guide/?role=platform-architect'];
let server, browser, root;

before(async () => {
  server = http.createServer(async (request, response) => {
    let path = decodeURIComponent(new URL(request.url, 'http://x').pathname);
    if (path.endsWith('/')) path += 'index.html';
    try {
      if (!path.startsWith(BASE)) throw new Error('outside the site');
      const body = await readFile(new URL(path.slice(BASE.length), SITE));
      response.writeHead(200, {'content-type': TYPES[path.split('.').pop()] ?? 'application/octet-stream'}).end(body);
    } catch { response.writeHead(404, {'content-type': 'text/html'}).end(await readFile(new URL('404.html', SITE))); }
  }).listen(0);
  root = `http://localhost:${server.address().port}${BASE}`;
  browser = await require('playwright')[BROWSER].launch();
});
after(async () => { await browser.close(); server.closeAllConnections(); server.close(); });

async function open(path, options = {}) {
  const context = await browser.newContext({viewport: {width: 1360, height: 850}, ...options});
  context.setDefaultTimeout(20_000);
  const page = await context.newPage(), problems = [], requests = [];
  page.on('pageerror', e => problems.push(e.message));
  page.on('console', m => m.type() === 'error' && problems.push(m.text()));
  page.on('request', r => requests.push(r.url()));
  page.on('response', r => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));
  await page.goto(root + path);
  return {page, problems, requests, close: () => context.close()};
}

for (const [name, options] of Object.entries({
  desktop: {}, dark: {colorScheme: 'dark'}, phone: PHONE,
})) {
  test(`pages load cleanly: ${name}`, async () => {
    for (const path of PAGES) {
      const {page, problems, requests, close} = await open(path, options);
      await page.waitForLoadState('networkidle');
      assert.deepEqual(problems, []);
      assert.deepEqual(requests.filter(u => !u.startsWith(root) && !/^(data|blob):/.test(u)), [], 'only this website is contacted');
      assert.ok(!requests.some(u => u.includes('pyodide')), 'the Python runtime waits until it is needed');
      const wide = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(wide <= 0, `${path || 'overview'} scrolls sideways by ${wide}px`);
      const cut = await page.evaluate(() => [...document.querySelectorAll(':is(.sc-hero, .sc-player, .sc-tool) :is(input, button)')]
        .filter(e => e.offsetWidth && e.offsetWidth < 40).map(e => e.outerHTML.slice(0, 80)));
      assert.deepEqual(cut, [], 'every control is wide enough to use');
      assert.equal(await page.locator('h1').count(), 1);
      await close();
    }
  });
}

test('text is readable against its background', async () => {
  for (const colorScheme of ['light', 'dark']) for (const path of [...PAGES, ...VIEWS]) {
    const {page, close} = await open(path, {colorScheme});
    const low = await page.evaluate(() => {
      const canvas = Object.assign(document.createElement('canvas'), {width: 1, height: 1}).getContext('2d', {willReadFrequently: true});
      const parse = c => { canvas.clearRect(0, 0, 1, 1); canvas.fillStyle = c; canvas.fillRect(0, 0, 1, 1); const [r, g, b, a] = canvas.getImageData(0, 0, 1, 1).data; return [r, g, b, a / 255]; };
      const over = (a, b) => a.slice(0, 3).map((v, i) => v * a[3] + b[i] * (1 - a[3])).concat(1);
      const lum = c => c.slice(0, 3).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
      const bg = e => { const c = parse(getComputedStyle(e).backgroundColor); return c[3] === 1 || !e.parentElement ? (c[3] ? c : [255, 255, 255, 1]) : over(c, bg(e.parentElement)); };
      const out = [];
      for (const e of document.querySelectorAll('.md-content [class*=sc-], .md-content [class*=sc-] *')) {
        if (![...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || !e.getClientRects().length || e.closest('svg, :disabled, .headerlink')) continue;
        const back = bg(e), a = lum(over(parse(getComputedStyle(e).color), back)), b = lum(back);
        const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        if (ratio < 4.5) out.push(`${e.tagName}.${e.className} "${e.textContent.slice(0, 30)}" ${ratio.toFixed(1)}`);
      }
      return out;
    });
    assert.deepEqual(low, [], `${path || 'overview'} ${colorScheme}`);
    await close();
  }
});

test('every link inside the website opens', async () => {
  for (const path of PAGES) {
    const {page, close} = await open(path);
    const links = await page.evaluate(() => [...document.links].map(a => a.href.split('#')[0]));
    for (const url of new Set(links.filter(u => u.startsWith(new URL(root).origin))))
      assert.equal((await page.request.get(url)).status(), 200, `${path || 'overview'} links to ${url}`);
    await close();
  }
});

test('the menu keeps every page and group, and search opens from the header', async () => {
  const {page, close} = await open('');
  const menu = await page.locator('.md-sidebar--primary').innerText();
  for (const text of ['Start', 'Applications', 'Platforms', 'Builders', 'Architecture and Evidence', 'Guardrails and controls', 'API request builder']) assert.ok(menu.includes(text), text);
  assert.equal(await page.locator('.md-sidebar--primary a.md-nav__link[href]').filter({hasText: /\S/}).count() >= 16, true);
  await page.click('.md-search__button');
  await page.keyboard.type('write-off');
  await page.getByText('Payments and reconciliation').last().waitFor();
  await close();
});

test('a link opens one recorded step, and the player works from the keyboard', async () => {
  const {page, close} = await open('payments-reconciliation/?step=7c');
  assert.match(await page.locator('.sc-now').innerText(), /Step 7c[\s\S]*A second person approves/);
  assert.equal(await page.locator('.sc-step:visible').count(), 1);
  await page.focus('.sc-next');
  await page.keyboard.press('Enter');
  assert.equal(new URL(page.url()).searchParams.get('step'), '8');
  await page.locator('.sc-lane-rows button').first().click();
  assert.match(await page.locator('.sc-count').innerText(), /^1 of 14$/);
  assert.ok(await page.locator('.sc-prev').isDisabled());
  await page.click('.sc-toggle');
  assert.equal(await page.locator('.sc-step:visible').count(), 14);
  await close();
});

test('older addresses forward and keep the rest of the link', async () => {
  for (const [before, now] of [
    ['frameworks/', 'docs/'], ['live/', 'run-locally/'], ['agentic-ai-scenarios/?tab=adaptive', 'finance-assistant/?tab=adaptive'],
    ['concrete-agents/', 'agent-patterns/'], ['governance/', 'guardrails/'], ['developer-studio/?view=build', 'framework-studio/?view=build'],
  ]) {
    const {page, close} = await open(before);
    await page.waitForURL(root + now);
    await close();
  }
  const {page, close} = await open('workflows/?step=9b');
  await page.waitForURL('**/payments-reconciliation/?step=9b');
  assert.match(await page.locator('.sc-now').innerText(), /Step 9b/);
  await close();
});

test('everything can be read without JavaScript', async () => {
  const {page, close} = await open('payments-reconciliation/', {javaScriptEnabled: false});
  assert.equal(await page.locator('.sc-step:visible').count(), 14);
  assert.match(await page.locator('#rc-counts').innerText(), /MATCHED/);
  await close();
});

test('the statement table runs the showcase Python in the browser', async () => {
  const {page, problems, requests, close} = await open('payments-reconciliation/');
  const outcomes = () => page.locator('.sc-outcome').allInnerTexts(), first = await outcomes();
  const settle = () => page.waitForFunction(() => /same Python/.test(document.getElementById('rc-status').textContent) && !document.querySelector('.sc-busy'));
  await page.fill('#rc-limit', '5');
  await settle();
  assert.ok((await outcomes()).some(t => t.includes('above the limit')) && String(await outcomes()) !== String(first));
  await page.fill('#rc-limit', 'abc');
  await page.getByText('The write-off limit is not a number.').waitFor();
  await page.click('#rc-reset');
  assert.deepEqual(await outcomes(), first);
  await page.setInputFiles('#rc-file', {name: 'bad.csv', mimeType: 'text/csv', buffer: Buffer.from('a,b\n1,2\n')});
  await page.getByText('The table is unchanged.').waitFor();
  assert.deepEqual(await outcomes(), first);
  const [download] = await Promise.all([page.waitForEvent('download'), page.click('#rc-sample')]);
  await page.setInputFiles('#rc-file', await download.path());
  await settle();
  assert.deepEqual(await outcomes(), first);
  await page.click('#rc-add');
  assert.equal(await page.locator('#reconcile tbody tr').count(), first.length + 1);
  assert.deepEqual(problems, []);
  assert.deepEqual(requests.filter(u => !u.startsWith(root) && !/^(data|blob):/.test(u)), []);
  await close();
});

test('a failed runtime download says so and leaves the results in place', async () => {
  const {page, close} = await open('payments-reconciliation/');
  await page.route('**/pyodide/**', r => r.abort());
  await page.fill('#rc-limit', '5');
  await page.getByText('could not start').waitFor();
  assert.ok((await page.locator('.sc-outcome').first().innerText()).length > 0);
  await close();
});

const visible = page => page.locator('.sc-panel:visible').evaluateAll(all => all.map(p => p.id));

test('links open the right tab and choice, and Back returns to the one before', async () => {
  for (const [path, expected] of [
    ['finance-assistant/', ['tab-ask', 'case-investigate']],
    ['finance-assistant/?tab=approval', ['tab-approval', 'step-propose']],
    ['finance-assistant/?tab=adaptive', ['tab-adaptive', 'turn-1']],
    ['finance-assistant/?case=injection', ['tab-ask', 'case-injection']],
    ['finance-assistant/?tab=nonsense', ['tab-ask', 'case-investigate']],
    ['finance-assistant/#step-approve', ['tab-approval', 'step-approve']],
    ['framework-studio/?pattern=adaptive', ['tab-patterns', 'pattern-adaptive']],
    ['framework-studio/?q=Dispatcher', ['tab-capabilities']],
    ['managed-providers/', ['tab-capability', 'tier-rag']],
    ['managed-providers/?tier=mcp', ['tab-capability', 'tier-mcp']],
    ['managed-providers/?profile=google_vertex', ['tab-provider', 'profile-google_vertex']],
  ]) {
    const {page, problems, close} = await open(path);
    assert.deepEqual(await visible(page), expected, path);
    assert.deepEqual(problems, []);
    await close();
  }
  const {page, close} = await open('finance-assistant/?tab=approval&step=approve');
  await page.getByRole('button', {name: 'Next step'}).locator('visible=true').click();
  assert.match(page.url(), /tab=approval&step=approve-again$/);
  await page.getByRole('tab', {name: 'Adaptive conversation'}).click();
  assert.match(page.url(), /\?tab=adaptive$/);
  await page.goBack();
  assert.deepEqual(await visible(page), ['tab-approval', 'step-approve-again']);
  await page.goBack();
  assert.deepEqual(await visible(page), ['tab-approval', 'step-approve']);
  await page.getByRole('tab', {name: '3 Second person approves'}).press('ArrowUp');
  assert.deepEqual(await visible(page), ['tab-approval', 'step-self-approve']);
  await close();
});

test('every choice fits a phone, and a long list becomes a menu', async () => {
  const {page, close} = await open('', PHONE);
  for (const path of VIEWS) {
    await page.goto(root + path);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= 360), path);
  }
  await page.goto(root + 'agent-patterns/');
  await page.getByLabel('Implementation step').locator('visible=true').selectOption({index: 7});
  assert.deepEqual(await visible(page), ['step-8']);
  await close();
});

test('the capability catalogue searches and filters', async () => {
  const {page, close} = await open('framework-studio/?view=capabilities&q=Dispatcher');
  const shown = () => page.locator('.sc-shown').textContent(), all = page.locator('.sc-entry:visible');
  assert.equal(await shown(), 'Showing 1 of 24');
  assert.equal(await all.first().getAttribute('open'), '');
  await page.getByLabel('Search capabilities').fill('');
  assert.equal(await shown(), 'Showing 24 of 24');
  assert.doesNotMatch(page.url(), /q=/);
  await page.locator('select[data-field=family]').selectOption('A2C');
  assert.ok(await all.count() > 0 && await all.count() < 24);
  await page.getByLabel('Search capabilities').fill('no such thing');
  await page.getByText('No symbols match that search.').waitFor();
  await close();
});

test('every tab and entry shows without JavaScript', async () => {
  const {page, close} = await open('', {javaScriptEnabled: false, viewport: {width: 360, height: 780}});
  for (const path of ['finance-assistant/', 'agent-patterns/', 'framework-studio/', 'managed-providers/', 'capability-algorithms/', 'request-builder/']) {
    await page.goto(root + path);
    assert.equal(await page.locator('.sc-panel:visible').count(), await page.locator('.sc-panel').count(), path);
    assert.ok(await page.locator('.sc-panel').count() > 1);
    const box = await page.locator('main').boundingBox();
    assert.ok(box.width <= 360, path);
  }
  await close();
});

const result = page => page.locator('.sc-result:visible .sc-msg').first();
const taken = (page, title) => page.locator(`[data-id="take-${title}"]:visible pre`).textContent();
const outside = requests => requests.filter(u => !u.startsWith(root) && !/^(data|blob):/.test(u));

test('links open an example in every tool without Python', async () => {
  for (const [path, title, expected] of [
    ['request-builder/?command=change-pr', 'Command line', /^aidlc-change .*--pr/],
    ['config-builder/?preset=config-scoped', 'Config dict', /"tenant:acme"/],
    ['api-builder/?service=settlement', 'Request', /^POST \/api\/v1\/settlements/],
  ]) {
    const {page, problems, requests, close} = await open(path);
    await page.locator(`[data-id="take-${title}"]:visible pre`).filter({hasText: expected}).waitFor();
    assert.equal(page.url(), root + path);
    assert.ok(!requests.some(u => u.includes('pyodide')), path);
    assert.deepEqual(problems, []);
    await close();
  }
  const {page, close} = await open('capability-algorithms/?question=route');
  await page.locator('.sc-asks [data-start=route][aria-pressed=true]').waitFor();
  await page.goto(root + 'request-builder/?scenario=nonsense');
  assert.match(await taken(page, 'Request'), /orders-service/);
  await close();
});

test('choosing examples updates the address, and a broken rule shows its refusal', async () => {
  const {page, requests, close} = await open('config-builder/');
  await page.getByLabel('Start from').selectOption({index: 1});
  await page.waitForURL(/preset=/);
  const build = page.locator('select[data-start]').first();
  await build.focus();
  await build.selectOption({index: 1});
  await page.locator('[data-id="take-Config dict"]').waitFor();
  assert.ok(await build.evaluate(e => e === document.activeElement), 'the choice keeps the keyboard');
  await page.goto(root + 'capability-algorithms/');
  await page.getByRole('button', {name: 'See it refused'}).click();
  await page.locator('.sc-result .sc-bad').waitFor();
  assert.match(await result(page).textContent(), /^Refused/);
  assert.ok(!requests.some(u => u.includes('pyodide')));
  await close();
});

test('an edit runs the tool in the browser, keeps the cursor, and sends nothing', async () => {
  const {page, problems, requests, close} = await open('capability-algorithms/');
  const quantity = page.getByLabel('Quantity');
  await quantity.fill('1500');
  await page.getByText('Band 3 (up to 2000)').first().waitFor({timeout: 90_000});
  await quantity.press('End');
  await quantity.press('Backspace');
  await page.getByText('Band 2 (up to 500)').first().waitFor();
  assert.ok(await quantity.evaluate(e => e === document.activeElement && e.selectionStart === 3));
  await page.goto(root + 'api-builder/?service=settlement');
  await page.locator('[data-key="body|amount"]').fill('a lot');
  await page.locator('.sc-result .sc-bad').waitFor({timeout: 90_000});
  await page.locator('[data-key="body|amount"]').fill('12.5');
  await page.locator('.sc-result .sc-good').waitFor();
  assert.match(await taken(page, 'Request'), /"amount": 12\.5/);
  assert.deepEqual(outside(requests), []);
  assert.deepEqual(problems, []);
  await close();
});

test('quick edits all count, and opening an example drops the ones before it', async () => {
  const {page, close} = await open('request-builder/');
  const field = key => page.locator(`[data-key="${key}"]:visible`);
  await field('context.project_name').fill('first-name');
  await field('context.package_name').fill('second_name');
  await page.locator('[data-id="take-Request"]:visible').filter({hasText: 'second_name'}).filter({hasText: 'first-name'}).waitFor({timeout: 90_000});
  await field('context.project_name').fill('lost');
  await page.locator('select[data-start]:visible').last().selectOption({index: 1});
  await page.waitForURL(/scenario=/);
  await page.waitForTimeout(1200);
  assert.doesNotMatch(await taken(page, 'Request'), /lost|second_name/);
  await close();
});

test('settings can be added and removed, and results copied and downloaded', async () => {
  const {page, close} = await open('config-builder/?preset=config-scoped', BROWSER === 'chromium' ? {permissions: ['clipboard-read', 'clipboard-write']} : {});
  await page.getByRole('button', {name: 'Remove max_output_tokens'}).first().click();
  await page.locator('[data-id="take-Config dict"]').filter({hasNotText: '"max_output_tokens": 2048'}).waitFor({timeout: 90_000});
  const box = page.locator('[data-id="take-Config dict"]');
  await box.getByRole('button', {name: 'Copy'}).click();
  await page.getByText(/Copied\.|Selected: copy it/).waitFor();
  if (BROWSER === 'chromium') assert.equal(await page.evaluate(() => navigator.clipboard.readText()), await taken(page, 'Config dict'));
  const [file] = await Promise.all([page.waitForEvent('download'), box.getByRole('button', {name: 'Download'}).click()]);
  assert.match(file.suggestedFilename(), /\.json$/);
  await close();
});

test('a tool that cannot load Python says so and keeps its result', async () => {
  const {page, close} = await open('capability-algorithms/');
  await page.route('**/pyodide/**', route => route.abort());
  await page.getByLabel('Quantity').fill('1500');
  await page.getByText('The Python runtime could not start').waitFor();
  assert.match(await result(page).textContent(), /Band 2/);
  await close();
});

test('no page breaks the accessibility rules a program can check', async () => {
  const axe = await readFile(require.resolve('axe-core/axe.min.js'), 'utf8');
  const all = [];
  for (const options of [{}, PHONE]) for (const path of [...PAGES, 'framework-studio/?view=build', 'config-builder/?preset=config-scoped', 'request-builder/?command=change-pr', 'no-such-page/']) {
    const {page, close} = await open(path, options);
    await page.waitForLoadState('networkidle');
    await page.evaluate(axe);
    const found = await page.evaluate(async () => (await window.axe.run(document)).violations.map(v => `${v.id}: ${v.nodes[0].html.slice(0, 120)}`));
    all.push(...found.map(f => `${path || 'overview'}${options === PHONE ? ' on a phone' : ''}: ${f}`));
    await close();
  }
  assert.deepEqual(all, []);
});

test('the keyboard reaches every control, and shows where it is', {skip: BROWSER === 'webkit' && 'Safari skips links unless the reader turns that on'}, async () => {
  for (const path of ['', 'payments-reconciliation/', 'finance-assistant/', 'framework-studio/', 'managed-providers/', 'capability-algorithms/', 'api-builder/', 'reading-guide/']) {
    const {page, close} = await open(path);
    await page.waitForLoadState('networkidle');
    const unmarked = new Set();
    for (let i = 0; i < 200; i++) {
      await page.keyboard.press('Tab');
      const now = await page.evaluate(() => {
        const e = document.activeElement;
        if (!e || e === document.body || e.dataset.seen) return null;
        e.dataset.seen = '1';
        const shown = e.offsetWidth ? e : e.nextElementSibling;               // the light and dark switch is drawn by its label
        const {outlineStyle, outlineWidth} = getComputedStyle(shown);
        return {marked: outlineStyle !== 'none' && parseFloat(outlineWidth) > 0, html: e.outerHTML.slice(0, 120)};
      });
      if (!now) break;
      if (!now.marked) unmarked.add(now.html);
    }
    assert.deepEqual([...unmarked], [], path || 'overview');
    const missed = await page.evaluate(() => [...document.querySelectorAll('main .md-content :is(a[href], button, input, select, textarea, summary)')]
      .filter(e => e.checkVisibility({visibilityProperty: true, contentVisibilityAuto: true, opacityProperty: true}) && !e.closest('details:not([open]) > :not(summary)')
        && !e.disabled && e.tabIndex >= 0 && !e.dataset.seen && !e.matches('.headerlink, .md-code__button'))
      .map(e => e.outerHTML.slice(0, 120)));
    assert.deepEqual(missed, [], path || 'overview');
    await close();
  }
});

test('an unknown address explains itself and leads back', async () => {
  const {page, close} = await open('no-such-page/');
  await page.getByRole('heading', {name: 'This page is not here'}).waitFor();
  const target = await page.getByRole('link', {name: 'the list of all pages'}).getAttribute('href');
  assert.equal(target, '/enterprise-agentic-showcase/#all-pages');
  await close();
});

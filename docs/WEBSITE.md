# Working on the website

The website is built from this repository and published with GitHub Pages at
<https://subhamviky.github.io/enterprise-agentic-showcase/>.

```bash
pip install -r tools/website/requirements.txt      # Python 3.12
python -m tools.website.build                       # writes build/site
python -m http.server -d build/site                 # http://localhost:8000
```

| To change | Edit |
|---|---|
| The text of a page | `web/<page>.md` |
| A fact used on several pages (services, role paths, glossary) | `showcase/content.py` |
| The menu, a page's address, a forwarding address | `tools/website/pages.py` |
| Colours, spacing, fonts | the first lines of `web/assets/css/showcase.css` |
| One page's cards, tables or replay | its module in `tools/website/`: `docs_page`, `assistant`, `patterns`, `providers_page`, `studio`; `components.py` for the rest |
| A building block: table, card, diagram, choice list | `tools/website/parts.py` |
| Reading paths and the table of design documents | `docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md`; the Reading guide page reads it |
| A result, its limits and its source | `data/website/evidence.json`; the quotes must stand in the source at its commit |
| An interactive tool: its fields, checks and results | its module in `showcase/tools/`; the controls it draws are in `html.py` there |
| What the statement table works out | `showcase/matching.py`, called through `showcase/browser_api.py` |

**Add a page:** write `web/<slug>.md`, start it with a `{{ badge: explore }}` line under the title, and add one line to
`pages.py`. The menu, search, footer and glossary follow. In the text, link to another page with
`[label](page:<slug>)`.

**Tabs.** In a page's text, write `{{ tabs: view Label }}`, then `{{ tab: id Name }}` … `{{ endtab }}` for each, and
`{{ endtabs }}`, each on its own line. `?view=id` opens that tab. Add `scripts=("choices.js",)` to the page's line in
`pages.py`.

**Interactive tools.** A tool in `showcase/tools/` draws its own form and result from a state (`__init__.py` there says
how). The build draws every ready-made example into a file, so opening one is instant. The first edit downloads Python and
runs the same module in the reader's browser. To add an example, add it to the pinned data the tool reads; to add a tool,
write its module, name it in `NAMES` and put `{{ tool: <name> }}` on a page with `scripts=("tool.js",)`.

**Design figures** of the provider page are copied from their pinned commit while building, so a reader's browser contacts
only this website.

**Labels.** Explore is static content. Replay is recorded output, shown unchanged. Runs in your browser is the
showcase's own Python, run on the reader's device by [Pyodide](https://pyodide.org). It is downloaded only when a reader
first changes something, from this website, and it calls no service. Nothing on the website is a live system.

**Add a demo to the walkthroughs:** a recording is a file in `data/recordings/`, made by a real run and never edited by
hand. Save the file, add it to `RECORDINGS` in `tools/website/evidence.py` with where it came from, and draw it in the page's
module; `patterns.py` is the shortest example. Give the page the badge `replay`.

**Rename or remove a page:** keep its old address in the page's `old` list in `pages.py`, so that links to it still work.

**Update a version**

| Version of | Where | Afterwards |
|---|---|---|
| The site generator (Zensical) | `tools/website/requirements.txt` | Build; it stops if a page it completes, such as "not found", has changed shape |
| Python in the browser (Pyodide) | `PYODIDE` and its hash in `tools/website/build.py` | Run the browser tests |
| Playwright | `site.yml` and `website-checks.yml`: the npm version, and the container image in the second | Keep the three equal |
| A pinned commit of another repository | the data file that names it | `tools/verify_request_schema.py` compares the quotes and facts with the new commit |

**If something breaks after a merge,** revert the pull request on GitHub: merging the revert publishes the earlier website.

**The earlier address and the local app.** `app.py` is what the earlier Streamlit address shows: a notice that links each
old page to its new one. It reads the addresses from `pages.py`. `local_app.py` asks the real assistant code on a
reader's own machine. Neither is part of the website.

**How far each thing is proven.** `tools/website/levels.py` holds the four levels (design intent, tested, recorded run,
production) and the level of each page. Results on the evidence page carry theirs in `data/website/evidence.json`. Use the
lowest level that is true, and say for a recorded run whether the model was live or simulated.

**The overview's paths.** The three choices by time are the first rows of the table "By time and depth" in
`PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md`, which the reading guide shows too.

**Links between pages.** The line under each title and "Continue from here" at its end come from one list,
`tools/website/related.py`. A new page needs an entry there. The showcase shows the engineering, E2A Docs explains how the
framework works, and the GitHub repositories hold the code; the labels keep that order on every page.

**Checks.** `python -m pytest -q tests` covers content, rules and
recordings. `node --test "tests_browser/*.test.mjs"` opens the built website in Chromium:
desktop and phone width, light and dark, keyboard, accessibility rules, and with JavaScript switched off. It needs
`npm install --no-save playwright@1.63.0 axe-core@4.14.1`. A pull request runs both. Merging to `main` publishes.

**Weekly checks.** `website-checks.yml` opens every link to another website and repeats the browser tests in Firefox and in
WebKit, the engine of Safari. A red run means a link is gone or a browser behaves differently; it does not stop publishing.
Start it by hand under Actions, or check the links yourself with `python tools/check_links.py` after a build.

**Feedback** arrives as [GitHub issues](https://github.com/subhamviky/enterprise-agentic-showcase/issues), linked from
every page. What moved from the earlier app is in
[STATIC_SITE_INVENTORY.md](STATIC_SITE_INVENTORY.md).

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

**Checks.** `python -m pytest -q tests` covers content, and fails if a sentence in the
app is missing from its page on the website. `node --test "tests_browser/*.test.mjs"` opens the built website in Chromium:
desktop and phone width, light and dark, keyboard, and with JavaScript switched off. A pull request runs both. Merging to
`main` publishes.

**Feedback** arrives as [GitHub issues](https://github.com/subhamviky/enterprise-agentic-showcase/issues), linked from
every page. What has moved from the app is in [STATIC_SITE_INVENTORY.md](STATIC_SITE_INVENTORY.md).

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
| A diagram, card list or other shared part | `tools/website/components.py` |
| What an interactive page works out | the module in `showcase/`, called through `showcase/browser_api.py` |

**Add a page:** write `web/<slug>.md`, start it with a `{{ badge: explore }}` line under the title, and add one line to
`pages.py`. The menu, search, footer and glossary follow. In the text, link to another page with
`[label](page:<slug>)`, so the link keeps working when a page moves here from the app.

**Labels.** Explore is static content. Replay is recorded output, shown unchanged. Runs in your browser is the
showcase's own Python, run on the reader's device by [Pyodide](https://pyodide.org). It is downloaded only when a reader
first changes something, from this website, and it calls no service. Nothing on the website is a live system.

**Checks.** `python -m pytest -q tests` covers content. `node --test "tests_browser/*.test.mjs"` opens the built website in Chromium:
desktop and phone width, light and dark, keyboard, and with JavaScript switched off. A pull request runs both. Merging to
`main` publishes.

**Feedback** arrives as [GitHub issues](https://github.com/subhamviky/enterprise-agentic-showcase/issues), linked from
every page. What has moved from the app is in [STATIC_SITE_INVENTORY.md](STATIC_SITE_INVENTORY.md).

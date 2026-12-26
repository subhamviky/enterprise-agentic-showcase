"""Build the static website into build/site.

    pip install -r tools/website/requirements.txt
    python -m tools.website.build            # then: python -m http.server -d build/site
    python -m tools.website.build --pages    # only write the pages (no Zensical, no download); used by the tests

1. Fills the {{ components }} in web/*.md from showcase/content.py and data/.
2. Packs the Python modules the interactive pages run, and the pinned Pyodide runtime that runs them.
3. Writes the menu from tools/website/pages.py and runs Zensical.
4. Adds a forwarding page for every older address.
"""
from __future__ import annotations

import base64
import hashlib
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
from pathlib import Path

from showcase.tools import NAMES, opened, tool
from tools.website.components import COMPONENTS, LAYOUT
from tools.website.levels import PAGE_LEVELS
from tools.website.pages import GROUPS, PAGES, link
from tools.website.providers_page import figures
from tools.website.related import RELATED

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
BUILD = ROOT / "build"
OUT = BUILD / "web"
SITE = BUILD / "site"

# The Python runtime for browsers, served from this site: no third party sees a visitor.
PYODIDE = "314.0.8"
PYODIDE_INTEGRITY = "sha512-74Wq1kXOC+CCEzAfxuRAO701nAcCMLjf8NrwvWpu8S41dVMXwXmLQ05dYB+F4e46AdnGo0oq7YHSVUpHsoarLQ=="
PYODIDE_FILES = ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json")
MODULES = ("showcase/__init__.py", "showcase/browser_api.py", "showcase/matching.py", "showcase/algorithm_inputs.py",
           "showcase/algorithms.py", "showcase/api_schema.py", "showcase/config_schema.py", "showcase/request_schema.py",
           "showcase/tools/*.py", "data/algorithms/*.*", "data/api_builder/*.json", "data/api_builder/*/*.json",
           "data/config_builder/*.json", "data/request_builder/*.json")          # what runs in the browser

PLACEHOLDER = re.compile(r"^\{\{ *(\w+)(?:: *(.*?))? *\}\}$", re.M)


def fill(match, whole: bool) -> str:
    """One component. Its HTML is wrapped in one element, which is what Markdown keeps whole inside a tab."""
    if match[1] == "tool" and not whole:
        return f'<div class="sc-slot" data-slot="{match[2]}"></div>'
    html = COMPONENTS[match[1]](match[2] or "")
    return html if match[1] in LAYOUT else f"<div>{html}</div>"


def render(page, whole: bool = True) -> str:
    """One page's Markdown with its components filled in. With whole=False a tool stays an empty slot: forms need no
    Markdown and would only clutter the search, so fill_slots() puts them into the finished page."""
    source = (WEB / f"{page.slug or 'index'}.md").read_text(encoding="utf-8")
    text = source.rstrip() + f"\n\n{{{{ page_end: {page.slug} }}}}\n"
    under_title = [f"{{{{ {name}: {page.slug} }}}}" for name, has in (("page_level", PAGE_LEVELS), ("trail", RELATED)) if page.slug in has]
    text = re.sub(r"^\{\{ badge: .*\}\}$", lambda m: "\n\n".join((m[0], *under_title)), text, count=1, flags=re.M)
    text = PLACEHOLDER.sub(lambda m: fill(m, whole), text)
    text = re.sub(r"\]\(page:([\w-]*)(?:\?([^)]*))?\)", lambda m: f"]({link(m[1], (m[2] or '').replace('&', '&amp;'))})", text)
    scripts = "".join(f'\n<script type="module" src="./assets/js/{s}"></script>' for s in page.scripts)
    return text + scripts + "\n"


def write_pages() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(WEB / "assets", OUT / "assets")
    for page in PAGES:
        (OUT / f"{page.slug or 'index'}.md").write_text(render(page, whole=False), encoding="utf-8")
    nav = ["nav:"]
    for group in GROUPS:
        nav.append(f"  - {group}:")
        for page in (p for p in PAGES if p.group == group):
            target = f"{page.slug or 'index'}.md"
            nav.append(f'      - "{page.title}": {target}')
    config = (WEB / "mkdocs.yml").read_text(encoding="utf-8")
    (BUILD / "mkdocs.yml").write_text(config + "\n".join(nav) + "\n", encoding="utf-8")


def write_modules() -> None:
    """The showcase modules as one zip, the same bytes for the same sources."""
    target = OUT / "assets" / "py" / "showcase.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(f for pattern in MODULES for f in ROOT.glob(pattern) if f.is_file()):
            info = zipfile.ZipInfo(file.relative_to(ROOT).as_posix(), (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, file.read_bytes())


def write_starts() -> None:
    """Every ready-made example of every tool, already drawn, so opening one needs no Python in the browser."""
    for name in NAMES:
        folder = OUT / "assets" / "tools" / name
        folder.mkdir(parents=True)
        for start in tool(name).STARTS:
            (folder / f"{start}.json").write_text(json.dumps(opened(name, start), ensure_ascii=False), encoding="utf-8")


def download(url: str, waits=(2, 5, 15, 30)) -> bytes:
    """A file from the internet, asking again after each wait when the server is busy or the connection drops."""
    for wait in (*waits, None):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except OSError as error:                      # includes HTTPError and timeouts
            if wait is None or getattr(error, "code", 500) in (401, 403, 404):
                raise
            print(f"{error}: {url}; trying again in {wait} s")
            time.sleep(wait)


def fetch_runtime() -> None:
    cached = BUILD / f"pyodide-{PYODIDE}.tgz"
    if not cached.exists():
        url = f"https://registry.npmjs.org/pyodide/-/pyodide-{PYODIDE}.tgz"
        cached.write_bytes(download(url))
    data = cached.read_bytes()
    if "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode() != PYODIDE_INTEGRITY:
        cached.unlink()
        raise SystemExit("The Pyodide download does not match its pinned hash.")
    target = OUT / "assets" / "pyodide"
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for name in PYODIDE_FILES:
            (target / name).write_bytes(archive.extractfile(f"package/{name}").read())


def fetch_figures() -> None:
    """The provider design figures, copied from their pinned commit so that readers contact only this website."""
    cached = BUILD / "figures"
    cached.mkdir(exist_ok=True)
    for name, url in figures().items():
        file = cached / f"{url.split('/')[5][:12]}-{name}"
        if not file.exists():
            file.write_bytes(download(url))
        target = OUT / "assets" / "figures" / name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(file, target)


def fill_slots() -> None:
    for page in PAGES:
        file = SITE / page.slug / "index.html"
        text = file.read_text(encoding="utf-8")
        filled = re.sub(r'<div class="?sc-slot"? data-slot="?(\w+)"?></div>', lambda m: COMPONENTS["tool"](m[1]), text)
        if "sc-slot" in filled:
            raise SystemExit(f"{file}: a tool was not filled in")
        file.write_text(filled, encoding="utf-8")


def finish_pages() -> None:
    """A preview for shared links on every page, and a "not found" page that helps."""
    for page in PAGES:
        file = SITE / page.slug / "index.html"
        text = file.read_text(encoding="utf-8")
        about = re.search(r'<meta name="description" content="([^"]*)">', text)[1]
        address = re.search(r'<link rel="canonical" href="([^"]*)">', text)[1]
        tags = {"og:type": "website", "og:site_name": "Enterprise Agentic Showcase", "og:title": html.escape(page.title),
                "og:description": about, "og:url": address}
        preview = "".join(f'<meta property="{k}" content="{v}">' for k, v in tags.items())
        file.write_text(text.replace("</head>", preview + "</head>", 1), encoding="utf-8")
    missing = SITE / "404.html"
    text = missing.read_text(encoding="utf-8")
    home = re.search(r'<a href="([^"]+)" title="Enterprise Agentic Showcase"', text)[1]
    if "<h1>404 - Not found</h1>" not in text:
        raise SystemExit("The theme's not-found page has changed; see finish_pages().")
    missing.write_text(text.replace("<h1>404 - Not found</h1>", (
        "<h1>This page is not here</h1><p>The address may be mistyped, or the page may have been renamed. Try the search "
        f'above, the menu, or <a href="{home}#all-pages">the list of all pages</a>.</p><p><a href="{home}">Go to the '
        "overview</a></p>")), encoding="utf-8")


def write_redirects() -> None:
    for page in PAGES:
        for old in page.old:
            target = link(page.slug, base="../")
            folder = SITE / old
            folder.mkdir(exist_ok=True)
            (folder / "index.html").write_text(
                f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{page.title}</title>'
                f'<meta name="robots" content="noindex"><link rel="canonical" href="{target}">'
                f"<script>location.replace({target!r}+location.search+location.hash)</script>"
                f'<p>This page is now <a href="{target}">{page.title}</a>.</p></html>\n', encoding="utf-8")


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    write_pages()
    if "--pages" in sys.argv:
        return
    write_modules()
    write_starts()
    fetch_runtime()
    fetch_figures()
    shutil.rmtree(SITE, ignore_errors=True)
    subprocess.check_call([shutil.which("zensical") or str(Path(sys.executable).with_name("zensical")),
                           "build", "-f", str(BUILD / "mkdocs.yml")])
    fill_slots()
    finish_pages()
    write_redirects()
    print(f"Built {SITE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

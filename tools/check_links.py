"""Open every address the built website points to outside itself, and list the ones that are gone.

    python -m tools.website.build && python tools/check_links.py [--site build/site]

Run weekly by .github/workflows/website-checks.yml, not on every change: another website's outage must not block a
release here. "Gone" is 404, 410 or a name that does not exist. A site that refuses robots or is busy is listed as
not checked, and does not fail the run.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

OWN = "https://subhamviky.github.io/enterprise-agentic-showcase/"
BROWSER = {"User-Agent": "Mozilla/5.0 (compatible; link check)"}


def addresses(site: Path) -> dict[str, set[str]]:
    """Each outside address and the pages that link to it."""
    found = defaultdict(set)
    for file in site.rglob("*.html"):
        for link in re.findall(r'<a\b[^>]*?\shref="?(https?://[^"\s>]+)', file.read_text(encoding="utf-8")):
            address = unescape(link).partition("#")[0]
            if not address.startswith(OWN):
                found[address].add(file.parent.relative_to(site).as_posix())
    return found


def check(address: str, waits=(5, 20, 60)) -> tuple[str, str]:
    """("ok" | "gone" | "not checked", why)"""
    why = ""
    for wait in (0, *waits):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(address, headers=BROWSER), timeout=30) as response:
                return "ok", str(response.status)
        except urllib.error.HTTPError as error:
            why = str(error.code)
            if error.code in (404, 410):
                return "gone", why
            if error.code != 429 and error.code < 500:
                break
        except urllib.error.URLError as error:
            why = str(error.reason)
            if "Name or service not known" in why:
                return "gone", why
        except OSError as error:
            why = str(error) or type(error).__name__
    return "not checked", why


def main(args=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, default=Path(__file__).resolve().parents[1] / "build" / "site")
    links = addresses(parser.parse_args(args).site)
    if not links:
        print("No links found: build the website first.")
        return 2
    with ThreadPoolExecutor(6) as pool:
        results = dict(zip(links, pool.map(check, links)))
    for state in ("not checked", "gone"):
        for address in sorted(a for a, r in results.items() if r[0] == state):
            print(f"{state} ({results[address][1]}): {address}\n    linked from: {', '.join(sorted(links[address]))}")
    count = {s: sum(r[0] == s for r in results.values()) for s in ("ok", "gone", "not checked")}
    print(f"{len(links)} addresses: {count['ok']} open, {count['gone']} gone, {count['not checked']} not checked")
    return 1 if count["gone"] else 0


if __name__ == "__main__":
    sys.exit(main())

"""Allowed evidence labels for the Agent Framework Studio. Data files use these atoms only."""

EVIDENCE = {
    "source-inspected": "The symbol or file was read at the pinned commit.",
    "offline-test": "A test or generator run completed offline, with no live model.",
    "emulator": "Checked against a local emulator, not a live cloud.",
    "recorded-cloud": "A recorded run against deployed cloud services.",
    "recording": "A recorded offline simulation replayed on this website.",
    "illustrative": "A shape or example, not a verified run.",
}

ALLOWED = frozenset(EVIDENCE)


def github_url(repo: str, path: str = "", ref: str | None = None, *, directory: bool = False) -> str:
    """Build a repository homepage or an immutable file or directory URL."""
    from re import fullmatch
    from urllib.parse import quote

    base = f"https://github.com/subhamviky/{repo}"
    if not path and ref is None and not directory:
        return base
    if not path or not ref or not fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("A pinned file or directory requires a path and full commit SHA")
    kind = "tree" if directory else "blob"
    return f"{base}/{kind}/{ref}/{quote(path)}"


def evidence_url(ref: dict) -> str:
    """Showcase-local artifacts use the explicitly labeled default branch."""
    if ref["repo"] == "enterprise-agentic-showcase" and "ref" not in ref:
        return f'{github_url(ref["repo"])}/blob/main/{ref["path"]}'
    return github_url(ref["repo"], ref["path"], ref["ref"], directory=ref.get("directory", False))

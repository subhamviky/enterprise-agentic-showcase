"""Verify Studio references from immutable Git objects without importing frameworks."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LOCAL = "enterprise-agentic-showcase"
CHECKOUTS = {
    "e2a-framework": "e2a",
    "e2a-orchestration": "orchestration",
    "a2c-framework": "a2c",
    "e2a-managed-providers": "providers",
}


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(f"{root}: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def declaration(tree: ast.Module, symbol: str) -> bool:
    """A symbol is a module declaration or an explicitly qualified class method."""
    name, separator, method = symbol.partition(".")
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == name:
            return not separator or any(
                isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method
                for child in node.body
            )
        if not separator and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return True
    return False


def verify_declaration(tree: ast.Module, symbol: str, *, imported_from: str | None = None) -> None:
    if imported_from is None:
        found = declaration(tree, symbol)
    else:
        found = any(
            isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == imported_from
            and any(alias.name == symbol and (alias.asname is None or alias.asname == symbol)
                    for alias in node.names)
            for node in tree.body
        )
    if not found:
        raise ValueError(f"missing declaration or explicit import for {symbol}")


def verify(roots: dict[str, Path], root: Path = ROOT) -> int:
    data = root / "data" / "studio"

    def load(name):
        return json.loads((data / f"{name}.json").read_text(encoding="utf-8"))

    manifest = load("studio_pins")
    pins = {
        entry["repo"].removeprefix("subhamviky/"): entry["commit"]
        for entry in manifest.values() if isinstance(entry, dict) and "repo" in entry
    }
    if pins.keys() != roots.keys():
        raise ValueError("provide one checkout for each repository in studio_pins.json")
    for repo, sha in pins.items():
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ValueError(f"{repo}: pin must be a full commit SHA")
        actual = git(roots[repo], "rev-parse", "HEAD").decode().strip()
        if actual != sha:
            raise ValueError(f"{repo}: checkout is {actual}, expected {sha}")

    def read(ref: dict) -> bytes:
        repo, path = ref["repo"], ref["path"]
        relative = PurePosixPath(path)
        if not path or relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"invalid reference path: {path}")
        if repo == LOCAL:
            if "ref" in ref:
                raise ValueError("local evidence is checked against the current Showcase checkout")
            return (root / relative).read_bytes()
        if repo not in pins or ref.get("ref") != pins[repo]:
            raise ValueError(f"{repo}/{path}: ref does not match the manifest pin")
        obj = f"{pins[repo]}:{path}"
        expected = b"tree" if ref.get("directory") else b"blob"
        if git(roots[repo], "cat-file", "-t", obj).strip() != expected:
            raise ValueError(f"{repo}/{path}: unexpected Git object type")
        return b"" if expected == b"tree" else git(roots[repo], "cat-file", "blob", obj)

    def verify_docs(url: str) -> None:
        parsed = urlsplit(url)
        parts = parsed.path.strip("/").split("/", 4)
        if (parsed.scheme, parsed.netloc) != ("https", "github.com") or len(parts) != 5:
            raise ValueError(f"expected a pinned GitHub documentation link: {url}")
        owner, repo, kind, sha, path = parts
        if owner != "subhamviky" or kind not in ("blob", "tree"):
            raise ValueError(f"invalid pinned document: {url}")
        read(dict(repo=repo, path=unquote(path), ref=sha, directory=kind == "tree"))

    for repo, sha in pins.items():
        read(dict(repo=repo, path="pyproject.toml", ref=sha))

    checked = 0
    for group in load("catalog")["groups"]:
        for entry in group["entries"]:
            source = entry["source"]
            tree = ast.parse(read(source), filename=source["path"])
            for item in entry.get("declarations", [{"symbol": entry["symbol"]}]):
                symbol = item["symbol"]
                if "source" in item:
                    verify_declaration(ast.parse(read(item["source"])), symbol)
                else:
                    verify_declaration(tree, symbol, imported_from=item.get("imported_from"))
                if "imported_from" in item:
                    target = item["target"]
                    if PurePosixPath(target["path"]).stem != item["imported_from"]:
                        raise ValueError(f"{symbol}: import target does not match its module")
                    verify_declaration(ast.parse(read(target)), symbol)
            verify_docs(entry["docs_url"])
            for ref in entry["evidence_refs"]:
                read(ref)
            checked += 1

    for name, collection, key in (
        ("patterns", "patterns", "source_refs"), ("demonstrates", "items", "evidence_refs")
    ):
        for item in load(name)[collection]:
            for ref in item[key]:
                read(ref)

    build = load("build_fixture")
    provenance = build["provenance"]
    if provenance["a2c_commit"] != pins["a2c-framework"]:
        raise ValueError("build fixture does not match the A2C pin")
    request = read(dict(repo="a2c-framework", ref=provenance["a2c_commit"],
                        path="examples/requests/python-gcp-service.json"))
    if hashlib.sha256(request).hexdigest() != provenance["request_sha256"] or json.loads(request) != build["request"]:
        raise ValueError("pinned build request differs from the verified fixture")
    read(dict(repo="a2c-framework", ref=pins["a2c-framework"], path="examples/requests", directory=True))
    read(dict(repo="a2c-framework", ref=pins["a2c-framework"], path="README.md"))
    read(dict(repo=LOCAL, path="data/studio/build_verification.txt"))
    recording = manifest["engineering_recording_a2c"]
    if json.loads(read(dict(repo=LOCAL, path=recording["source"])))["a2c_commit"] != recording["commit"]:
        raise ValueError("engineering recording commit does not match its manifest")
    return checked


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in CHECKOUTS.values():
        parser.add_argument(f"--{flag}", type=Path, required=True)
    args = parser.parse_args()
    try:
        checked = verify({repo: getattr(args, flag) for repo, flag in CHECKOUTS.items()})
    except (ValueError, OSError, KeyError, SyntaxError) as error:
        print(f"Verification failed: {error}")
        return 1
    print(f"Verified {checked} catalog entries, pinned docs, evidence paths and the build fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

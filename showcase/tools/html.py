"""The controls and boxes the tools draw. web/assets/js/tool.js knows these attributes:

  data-key    what the reader edits; the edit comes back to the tool's show() under this name
  data-list   a group of boxes to tick, sent as one list (with whatever is typed under "Add another")
  data-act    a button; its name comes back as an edit
  data-start  a list or button that opens a ready-made starting point
"""
from __future__ import annotations

import json
import re
from html import escape


def rich(text: str) -> str:
    """Escaped text with `code`, **bold** and [links](https://...)."""
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(re.sub(r"\s*\n\s*", " ", str(text))))
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', text)


def shown(value) -> str:
    return value if isinstance(value, str) else json.dumps(value)


def wrap(key: str, title: str, control: str, hint: str = "", path: str = "", error: str = "", note: str = "",
         group: bool = False) -> str:
    """One field: its name, its control, what it is for and what is wrong with it."""
    where = f" <code>{escape(path)}</code>" if path else ""
    name = f'<span class="sc-name">{rich(title)}{where}</span>'
    body = (f'<fieldset aria-label="{escape(title)}">{name}{control}</fieldset>' if group
            else f"<label>{name}{control}</label>")
    return (f'<div class="sc-field" data-id="{escape(key)}">{body}'
            + (f'<p class="sc-wrong">{rich(error)}</p>' if error else "")
            + (f'<p class="sc-hint">{rich(hint)}</p>' if hint else "")
            + (f'<p class="sc-hint">{rich(note)}</p>' if note else "") + "</div>")


def text(key: str, value: str = "", placeholder: str = "", locked: bool = False, mode: str = "") -> str:
    off = " disabled" if locked else ""
    mode = f' inputmode="{mode}"' if mode else ""
    return (f'<input type="text" autocomplete="off" spellcheck="false" data-key="{escape(key)}" value="{escape(value)}" '
            f'placeholder="{escape(placeholder)}"{mode}{off}>')


def area(key: str, value: str = "", rows: int = 4, placeholder: str = "") -> str:
    # A line break straight after <textarea> is dropped by browsers, and a blank line would end the page's HTML block.
    body = escape(value).replace("\n", "&#10;")
    return (f'<textarea spellcheck="false" data-key="{escape(key)}" rows="{rows}" placeholder="{escape(placeholder)}">'
            f"{body}</textarea>")


def options(pairs, current) -> str:
    return "".join(f'<option value="{escape(str(v))}"{" selected" if v == current else ""}>{escape(str(label))}</option>'
                   for v, label in pairs)


def select(key: str, pairs, current) -> str:
    """pairs: (value, label). "" is the value for nothing chosen."""
    return f'<select data-key="{escape(key)}">{options(pairs, current)}</select>'


def starts(label: str, pairs, current) -> str:
    """A list whose choice opens a ready-made starting point."""
    return (f'<div class="sc-field"><label><span class="sc-name">{escape(label)}</span>'
            f"<select data-start>{options(pairs, current)}</select></label></div>")


def start(label: str, target: str, pressed: bool | None = None) -> str:
    state = "" if pressed is None else f' aria-pressed="{"true" if pressed else "false"}"'
    return f'<button type="button" data-start="{escape(target)}"{state}>{escape(label)}</button>'


def switch(key: str, title: str, on: bool, hint: str = "", path: str = "") -> str:
    where = f" <code>{escape(path)}</code>" if path else ""
    return (f'<div class="sc-field sc-switch" data-id="{escape(key)}"><label><input type="checkbox" data-key="{escape(key)}"'
            f'{" checked" if on else ""}> <span class="sc-name">{rich(title)}{where}</span></label>'
            + (f'<p class="sc-hint">{rich(hint)}</p>' if hint else "") + "</div>")


def ticks(key: str, choices, chosen, allowed=None, add: bool = False) -> str:
    """Boxes to tick. A chosen value that is not allowed stays, marked."""
    boxes = "".join(
        f'<label class="sc-tick" data-id="{escape(key)}={escape(str(c))}"><input type="checkbox" value="{escape(str(c))}"'
        f'{" checked" if c in chosen else ""}> {escape(str(c))}'
        f'{"" if allowed is None or c in allowed else " (not allowed here)"}</label>' for c in choices)
    more = ('<input type="text" autocomplete="off" placeholder="Add another, then press Enter" '
            f'aria-label="Add another" data-id="{escape(key)}+">' if add else "")
    return f'<div class="sc-ticks" data-list="{escape(key)}">{boxes}{more}</div>'


def button(label: str, act: str, main: bool = False, off: bool = False, about: str = "") -> str:
    return (f'<button type="button" data-act="{escape(act)}"{" class=sc-main" if main else ""}{" disabled" if off else ""}'
            + (f' aria-label="{escape(about)}"' if about else "") + f">{escape(label)}</button>")


def bar(*buttons: str) -> str:
    return f'<div class="sc-bar">{"".join(buttons)}</div>'


def fold(key: str, title: str, body: str, opened: bool = False) -> str:
    return (f'<details class="sc-fold" data-id="{escape(key)}"{" open" if opened else ""}><summary>{rich(title)}</summary>'
            f"<div>{body}</div></details>")


def box(title: str, body: str) -> str:
    return f'<section class="sc-part"><h3>{escape(title)}</h3>{body}</section>'


def code(title: str, value: str, file: str = "", about: str = "") -> str:
    """Text to take away, with Copy and, given a file name, Download."""
    save = f'<button type="button" data-save="{escape(file)}"{f' title="{escape(about)}"' if about else ""}>Download</button>' if file else ""
    body = escape(value).replace("\n", "&#10;")
    return (f'<figure class="sc-take" data-id="take-{escape(title)}"><figcaption><strong>{escape(title)}</strong>'
            f'<button type="button" data-copy>Copy</button>{save}</figcaption><pre tabindex="0">{body}</pre></figure>')


def message(kind: str, body: str) -> str:
    """kind: good, bad, warn or info. The body is HTML."""
    return f'<p class="sc-msg sc-{kind}">{body}</p>'


def problems(items) -> str:
    return f'<ul class="sc-problems">{"".join(f"<li>{i}</li>" for i in items)}</ul>'


def count(n: int) -> str:
    return f"{n} problem{'' if n == 1 else 's'}"


def rows(key: str, headers, lines, pick=None) -> str:
    """A table to edit. headers: (name, label). pick: {column: choices}. Cell keys are key|row|column."""
    pick = pick or {}

    def cell(i, name, label, value):
        k = f"{key}|{i}|{name}"
        if name in pick:
            control = select(k, [("", "(choose)"), *((c, c) for c in pick[name])], value)
        else:
            control = text(k, value)
        return f'<label><span class="sc-name">{escape(label)}</span>{control}</label>'
    body = "".join(
        f'<div class="sc-row" role="group" aria-label="Row {i + 1}" data-id="{key}-{i}">' + "".join(cell(i, name, label, line.get(name, "")) for name, label in headers)
        + button("Remove", f"{key}-remove|{i}", about=f"Remove row {i + 1}") + "</div>" for i, line in enumerate(lines))
    return f'<div data-id="{key}">{body}{bar(button("Add a row", f"{key}-add"))}</div>'

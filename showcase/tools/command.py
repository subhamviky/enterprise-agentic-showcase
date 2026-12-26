"""Continue a project: compose a continuing A2C command line from its own options and checks. Nothing runs."""
from __future__ import annotations

import copy
import json

from showcase import request_schema as rs
from showcase.tools import html as h

TALL = {"prompt", "reason"}                      # free text that reads better in a larger box
CORRECTED = (" The form locks or hides that value, so it is already corrected here. Written by hand, it would be refused: "
             "{}.")
BREAKABLE = [r for r in rs.command_rules() if r["kind"] == "error"]
STARTS = {**{s["id"]: {"command": s["id"]} for s in rs.command_scenarios()},
          **{f"rule.{r['id']}": {"command": r["example"]["scenario"]} for r in BREAKABLE}}


def start(start_id: str) -> dict:
    if start_id.startswith("rule."):
        rule = next(r for r in BREAKABLE if r["id"] == start_id[5:])
        base = rs.command_scenario(rule["example"]["scenario"])
        state = {"scenario": base["id"], "options": rs.apply_command_example(base["options"], rule["example"]), "bad": {},
                 "note": f"Loaded scenario **{base['title']}**, changed to break rule `{rule['id']}`."}
        trial = copy.deepcopy(state)
        show(trial)
        if not rs.validate_command(base["command"], trial["options"]):
            state["note"] += CORRECTED.format(rs.validate_command(base["command"], state["options"])[0]["message"])
        return state
    return {"scenario": start_id, "options": copy.deepcopy(rs.command_scenario(start_id)["options"]), "bad": {}, "note": None}


def _hidden(name: str, options: dict) -> dict[str, str]:
    return {e["effect"]["hide"]: e["rule"]["message"] for e in rs.command_effects(name, options) if "hide" in e["effect"]}


def _field(o: dict, value, edit: dict, bad: dict) -> tuple[str, object]:
    key = o["dest"]
    title = (o["flag"] or key) + (" *" if o["required"] else "")
    hint = " ".join(b for b in (o["help"], f"Default: `{o['default']}`." if "default" in o else "") if b)
    if o["kind"] == "flag":
        value = bool(edit.get(key, value))
        return h.switch(key, title, value, hint), value
    if o["kind"] == "list":
        text = edit.get(key, "\n".join(map(str, value or [])))
        return (h.wrap(key, title, h.area(key, text, 3, o.get("metavar", "")), f"{hint} One per line."),
                [line.strip() for line in text.splitlines() if line.strip()])
    if o.get("choices"):
        value = next((c for c in o["choices"] if str(c) == str(edit.get(key, value))), "")
        return h.wrap(key, title, h.select(key, [("", "(not set)"), *((c, c) for c in o["choices"])], value), hint), value
    if o["type"] == "integer":
        if key in edit:
            bad.pop(key, None)
            text = edit[key].strip()
            if text and not text.lstrip("-").isdigit():
                bad[key] = text
            else:
                value = int(text) if text else None
        value = value if isinstance(value, int) else None
        control = h.text(key, bad.get(key, "" if value is None else str(value)), f"(not set; default {o.get('default', '')})",
                         mode="numeric")
        return h.wrap(key, title, control, hint, error="Not a whole number; the last valid value is kept." if key in bad
                      else ""), value
    hold, text = str(o.get("default", o.get("metavar", ""))), str(edit.get(key, value or ""))
    control = h.area(key, text, 3, hold) if key in TALL else h.text(key, text, hold)
    return h.wrap(key, title, control, hint), text.strip()


def _form(name: str, scenario: dict, state: dict, edit: dict) -> tuple[str, dict]:
    options, hidden = state["options"], _hidden(name, state["options"])
    spec, new, parts = rs.commands()[name], {}, {True: [], False: []}
    for main in (True, False):
        for o in spec["options"]:
            if (o["required"] or o["dest"] in scenario["options"]) != main or o["dest"] in hidden:
                continue
            control, value = _field(o, options.get(o["dest"]), edit, state["bad"])
            parts[main].append(control)
            if value not in (None, False, "", []):
                new[o["dest"]] = value
    html = f'<p><strong><code>{name}</code></strong>: {h.rich(spec["summary"])}</p>' + h.box("Options", "".join(parts[True]))
    if parts[False]:
        html += h.fold("more", f"More options ({len(parts[False])})", "".join(parts[False]))
    if hidden:
        reasons: dict[str, list[str]] = {}
        for dest, why in hidden.items():
            reasons.setdefault(why, []).append(f"`{dest}`")
        html += '<p class="sc-small">' + h.rich("Not offered now: " + "; ".join(
            f"{', '.join(d)} ({why})" for why, d in reasons.items())) + "</p>"
    return html, new


def show(state: dict, name: str | None = None, value=None) -> dict:
    scenario = rs.command_scenario(state["scenario"])
    command = scenario["command"]
    edit = {name: value} if name else {}
    for _ in range(4):                                  # an edit can change what is offered, so lay it out again
        before = _hidden(command, state["options"])
        fields, state["options"] = _form(command, scenario, state, edit)
        edit = {}
        if _hidden(command, state["options"]) == before:
            break
    options = state["options"]

    first = {}
    for s in rs.command_scenarios():
        first.setdefault(s["command"], s["id"])
    form = [h.starts("Command", [(scenario["id"] if c == command else i, c) for c, i in first.items()], scenario["id"]),
            h.starts("Scenario", [(s["id"], s["title"]) for s in rs.command_scenarios() if s["command"] == command],
                     scenario["id"]),
            f'<p class="sc-small">{h.rich(scenario["summary"])}</p>']
    if state["note"]:
        form.append(h.message("info", h.rich(state["note"])))
    form += [fields, h.bar(h.start("Reset to the scenario", scenario["id"]))]
    breakable = [r for r in BREAKABLE if rs.command_scenario(r["example"]["scenario"])["command"] == command]
    if breakable:
        form.append(h.fold("break", "Break a rule", '<p class="sc-small">Load options that break one rule, to see how the '
                           "builder and the command respond.</p>" + h.starts("Rule", [("", "Choose a rule"), *(
                               (f"rule.{r['id']}", f"{r['id']}: {r['message']}") for r in breakable)], "")))

    errors = rs.validate_command(command, options)
    if errors:
        summary = f"{h.count(len(errors))}: the command would refuse these options."
        out = [h.message("bad", summary), h.problems(_problem(e) for e in errors)]
    else:
        summary = "Valid: the options and the checks between them are met."
        out = [h.message("good", summary)]
    out += [f'<p class="sc-small">Note: {h.rich(e["rule"]["message"])}.</p>' for e in rs.command_effects(command, options)
            if "note" in e["effect"]]
    out.append(h.code("Command line", rs.command_line(command, options) + "\n", f'{scenario["id"]}.sh'))
    if command == "aidlc-build" and options.get("request"):
        out.append('<p class="sc-small">Compose the request file itself in <strong>A new request</strong> mode above.</p>')
    if command == "aidlc-session":
        out.append('<p class="sc-small">' + h.rich("The session then reads requests on stdin: `/read PATH`, `/refresh`, "
                                                   "`/quit`, or a question.") + "</p>")
    out.append(h.fold("json", "The options as JSON", h.code("Options", json.dumps(options, indent=2))))
    return {"form": "".join(form), "out": "".join(out), "summary": summary}


def _problem(e: dict) -> str:
    by = f" · enforced by <code>{h.escape(e['enforced_by'])}</code>" if e.get("enforced_by") else ""
    return f'<code>{h.escape(e["path"])}</code>: {h.rich(e["message"])} (<code>{h.escape(e["rule"])}</code>{by})'

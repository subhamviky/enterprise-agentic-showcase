"""The website's interactive tools (showcase/tools/): what each edit does to the form, the result and the state."""
import json
import re
from html import unescape

import pytest

from showcase import api_schema as api
from showcase import config_schema as cs
from showcase import request_schema as rs
from showcase.tools import NAMES, opened, run, tool


def taken(shown: dict, title: str) -> str:
    """The text of one "copy this" box."""
    return unescape(re.search(rf'data-id="take-{re.escape(title)}">.*?<pre tabindex="0">(.*?)</pre>', shown["out"])[1])


class Reader:
    """Uses a tool as the page does: open a starting point, then edit."""

    def __init__(self, name: str, start: str):
        self.name, self.now = name, opened(name, start)

    def edit(self, field: str, value=None) -> "Reader":
        self.now = run(self.name, self.now["state"], field, value)
        return self

    def json(self, title: str):
        return json.loads(taken(self.now, title))


@pytest.mark.parametrize("name", NAMES)
def test_every_starting_point_opens_and_is_stable(name):
    for start in tool(name).STARTS:
        first = opened(name, start)
        again = run(name, first["state"])
        assert (again["state"], again["form"], again["out"]) == (first["state"], first["form"], first["out"]), start
        assert "\n" not in first["form"] + first["out"], start          # a blank line would end the page's HTML block
        assert first["summary"] and re.fullmatch(r"[\w.:-]+", start), start      # start ids are file names


@pytest.mark.parametrize("name", ["request", "command", "config"])
def test_an_example_of_a_broken_rule_is_refused_or_says_why_not(name):
    for start in (s for s in tool(name).STARTS if s.startswith("rule.")):
        shown = opened(name, start)
        assert "would refuse" in shown["summary"] or "it would be refused" in shown["form"], start


def test_scenarios_give_the_request_and_command_the_schema_expects():
    for s in rs.scenarios():
        got = Reader("request", s["id"]).json("Request")
        assert not rs.validate(got, s["entry"]) and rs.derive(got, s["entry"])[0] == got, s["id"]
    for s in rs.command_scenarios():
        assert taken(opened("command", s["id"]), "Command line").strip() == rs.command_line(s["command"], s["options"])
    for s in api.services():
        for e in api.examples(s["id"]):
            assert taken(opened("api", f'{s["id"]}.{e["id"]}'), "curl").strip() == api.curl(
                s["id"], e["operation"], api.request_of(e)).strip(), e["id"]
    for p in cs.presets():
        assert Reader("config", p["id"]).json("Profile" if p["applies_to"] == "profile" else "Config dict") == p["data"]


def test_algorithms_answer_edited_data():
    r = Reader("algorithms", "band").edit("qty", "9999")
    assert r.now["summary"].startswith("Above the last band")
    assert r.edit("text", "100").now["summary"] == "Line 1: expected upper limit, rate"
    assert r.edit("text", "100, 5\n10000, 2").now["summary"] == "Band 2 (up to 10000): rate 2"
    assert Reader("algorithms", "band.refused").now["summary"].startswith("Refused")
    r = Reader("algorithms", "scope").edit("text", "-, GROUP\nGROUP, EMEA\nGROUP, APJ")       # the chosen unit is gone
    assert r.now["summary"] == "GROUP covers both GROUP and APJ"
    assert "&lt;b&gt;" in Reader("algorithms", "prefix").edit("text", "CAR<b>").now["out"]


def test_api_fields_keep_json_types_and_show_what_is_refused():
    start = next(f'settlement.{e["id"]}' for e in api.examples("settlement") if "amount" in (e.get("body") or {}))
    r = Reader("api", start).edit("body|amount", "12.5")
    assert r.now["summary"].startswith("Valid") and '"amount": 12.5' in taken(r.now, "Request")
    assert "1 problem:" in r.edit("body|amount", "a lot").now["summary"]
    assert "body.amount" in r.edit("body|amount", "").now["out"]


def test_api_rows_can_be_added_filled_and_removed():
    start = next(s for s in tool("api").STARTS if "rows-add" in opened("api", s)["form"] and ".empty." not in s)
    r = Reader("api", start)
    before = json.loads(r.now["state"])
    count, column = len(before["rows"]), before["columns"][0]
    r.edit("rows-add")
    assert len(json.loads(r.now["state"])["request"]["body"]) == count                 # a blank row is not sent
    r.edit(f"rows|{count}|{column}", "NEW-1")
    assert json.loads(r.now["state"])["request"]["body"][-1][column] == "NEW-1"
    r.edit(f"rows-remove|{count}")
    assert json.loads(r.now["state"])["request"] == before["request"]


def test_invalid_json_keeps_the_last_valid_value():
    start = next((s for s in tool("api").STARTS if 'data-key="json"' in opened("api", s)["form"]), None)
    if start:
        r = Reader("api", start).edit("json", '{"a": 1}')
        assert "last valid value is kept" in r.edit("json", '{"a": ').now["form"] and '"a": 1' in taken(r.now, "Request")


def test_config_settings_scopes_and_bindings():
    r = Reader("config", "empty-config").edit("top|key", "max_output_tokens").edit("top|text", "many")
    assert "Not a whole number" in r.now["form"] and r.edit("top|set").json("Config dict") == {}
    r.edit("top|text", "512").edit("top|set")
    assert r.json("Config dict") == {"max_output_tokens": 512} and "LLM_MAX_OUTPUT_TOKENS=512" in r.now["out"]
    r.edit("scope-name", "acme").edit("scope-add")
    assert r.json("Config dict")["scopes"] == {"tenant:acme": {}}
    r.edit("scope tenant:acme|key", "max_output_tokens").edit("scope tenant:acme|text", "64").edit("scope tenant:acme|set")
    assert r.json("Config dict")["scopes"]["tenant:acme"] == {"max_output_tokens": 64}
    r.edit("scope-remove|tenant:acme").edit("top|remove|max_output_tokens")
    assert r.json("Config dict") == {}

    r = Reader("config", "empty-profile").edit("rows-add").edit("rows|0|seam", "llm_service").edit("rows|0|class", "nope")
    assert "would refuse" in r.now["summary"]
    assert r.edit("rows|0|class", "pkg.mod:Cls").json("Profile")["bindings"] == {"llm_service": "pkg.mod:Cls"}
    secret = next(k for k, s in cs.keys().items() if s.get("secret") and s.get("env"))
    r.edit("config|key", secret).edit("config|set")                       # a secret starts as a placeholder
    assert r.json("Profile")["config"][secret] == f"${{{cs.keys()[secret]['env']}}}"


def test_request_fields_follow_the_rules():
    r = Reader("request", "aidlc-python").edit("context.runtime", "java")
    request = r.json("Request")
    assert request["context"]["runtime"] == "java"
    assert "would refuse" in r.now["summary"]                             # a Java project needs its own fields
    assert "context.build_tool" in r.now["out"] and 'data-key="context.group_id"' in r.now["form"]
    r = Reader("request", "aidlc-python").edit("context.project_name", " ")
    assert "context.project_name" in r.now["out"] and "would refuse" in r.now["summary"]
    assert "orders" in r.edit("context.project_name", " orders ").json("Request")["context"]["project_name"]


def test_command_options_show_and_hide():
    r = Reader("command", "change-pr").edit("prompt_file", "changes/new.md")
    assert "changes/new.md" in taken(r.now, "Command line")
    assert "--pr" not in taken(r.edit("pr", False).now, "Command line").split()


def test_unknown_tools_are_refused():
    with pytest.raises(ValueError):
        run("os", "{}")

"""The algorithms page: the kernel is the pinned file, every business question is answered by it, refusals show."""
import hashlib

import pytest
from streamlit.testing.v1 import AppTest

from showcase import algorithms as al

PAGE = str(al.ROOT / "showcase" / "views" / "algorithms.py")


def page(question=None):
    at = AppTest.from_file(PAGE, default_timeout=30)
    if question:
        at.query_params["question"] = question
    return at.run()


def shown(at):
    return [m.value for m in at.success] + [m.value for m in at.info] + [m.value for m in at.error]


def test_the_kernel_is_the_pinned_file():
    src = al.source()
    assert src["repo"] == "subhamviky/capability-oriented-dsa" and len(src["commit"]) == 40
    f = src["files"]["dsa_framework.py"]
    assert hashlib.sha256((al.DATA / "dsa_framework.py").read_bytes()).hexdigest() == f["sha256"]
    assert al.kernel().__file__ == str(al.DATA / "dsa_framework.py")


def test_every_question_names_a_registered_operation():
    registry = al.kernel().build_default_registry()
    for q in al.QUESTIONS.values():
        assert registry.supports(*q["op"]), q["op"]
    assert len(al.catalogue()) == len(registry.list_capabilities()) >= 90


def test_answers_and_refusals_come_from_the_kernel():
    scale = [(100, 5.0), (500, 4.2), (2000, 3.5)]
    assert al.band_lookup(scale, 350)["answer"] == "Band 2 (up to 500): rate 4.2"
    assert al.band_lookup(scale, 500)["status"] == "SUCCESS"
    assert al.band_lookup(scale, 350)["status"] == "NOT_FOUND"            # a miss that still carries the band
    above = al.band_lookup(scale, 2500)
    assert above["data"] == 3 and above["answer"].startswith("Above the last band")
    unsorted = al.band_lookup([scale[1], scale[0], scale[2]], 350)
    assert unsorted["status"] == "FAILURE" and unsorted["errors"][0]["code"] == "PRECONDITION_FAILED"

    deps = [("A", "B"), ("B", "C")]
    assert al.calculation_order(deps)["data"] == ["A", "B", "C"]
    cyclic = al.calculation_order([*deps, ("C", "A")])
    assert cyclic["status"] == "FAILURE" and cyclic["has_cycle"] is True

    lanes = [("X", "Y", 1), ("Y", "Z", 1), ("X", "Z", 5)]
    assert al.cheapest_route(lanes, "X", "Z")["data"] == (2, ["X", "Y", "Z"])
    assert al.cheapest_route([*lanes, ("Z", "W", -1)], "X", "Z")["errors"][0]["code"] == "PRECONDITION_FAILED"
    assert al.cheapest_route(lanes, "Z", "X")["status"] == "NOT_FOUND"

    assert al.shared_scope([(None, "G"), ("G", "A"), ("G", "B"), ("A", "A1")], "A1", "B")["data"] == "G"
    assert al.most_urgent([("2027-02", "p"), ("2027-01", "q"), ("2027-03", "r")], 2)["data"] == [
        ("2027-01", "q"), ("2027-02", "p")]
    assert al.duplicate_groups([("1", "a", "x"), ("2", "b", "x"), ("3", "c", "")])["groups"] == [["1", "2"], ["3"]]
    assert al.overlapping_periods([(1, 5), (4, 9)])["data"] == [(1, 9)]
    assert al.overlapping_periods([(9, 1)])["errors"][0]["code"] == "INVALID_INPUT"
    assert al.value_help(["AB", "AC", "B"], "A")["data"] == ["AB", "AC"]


@pytest.mark.parametrize("question", list(al.QUESTIONS))
def test_every_question_renders_an_answer(question):
    at = page(question)
    assert not at.exception, at.exception
    assert shown(at), "an answer is shown"
    assert f"#### {al.QUESTIONS[question]['title']}" in [m.value for m in at.markdown]


@pytest.mark.parametrize("question", ["band", "order", "route", "periods"])
def test_the_failure_toggle_shows_a_refusal(question):
    at = page(question)
    at.toggle(key=f"alg_break_{question}").set_value(True).run()
    assert not at.exception, at.exception
    assert at.error and ("Refused" in at.error[0].value or "No valid order" in at.error[0].value)


def test_bad_input_is_a_warning_not_a_crash():
    at = page("band")
    at.text_area(key="alg_in_band_0").set_value("100, five").run()
    assert not at.exception, at.exception
    assert at.warning and "not a number" in at.warning[0].value


def test_catalogue_tab_and_badge():
    at = page()
    md = " ".join(m.value for m in at.markdown)
    assert "Live · local" in md
    assert f"**{len(al.catalogue())} governed operations**" in md

"""The algorithms page: the kernel is the pinned file, every business question is answered by it, refusals show."""
import hashlib


from showcase import algorithms as al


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

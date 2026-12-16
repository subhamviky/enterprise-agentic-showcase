"""Record a synthetic, offline AI-DLC journey in a disposable repository."""

import argparse
from contextlib import redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

SOURCE_COMMIT = "ec3a36dee06586f70a7adfdcb12d9986db77bb13"


def capture(a2c_root):
    commit = subprocess.check_output(["git", "-C", str(a2c_root), "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(["git", "-C", str(a2c_root), "status", "--porcelain"], text=True).strip()
    if commit != SOURCE_COMMIT or dirty:
        raise ValueError("Use the reviewed A2C checkout pinned by this recorder")
    sys.path.insert(0, str(a2c_root))
    sys.path.insert(0, str(a2c_root / "tools"))
    import a2c_change as change
    from a2c_interactive import EngineeringSession, RepositorySnapshot
    from e2a import Identity
    from e2a_managed.offline import offline_llm_service
    from e2a_orchestration.adaptive.middleware import Prices
    from evaluate_conversational_aidlc import EDIT, PLAN, SOURCE, SPEC, fixture, git, service

    owner = Identity("synthetic", "evaluation")
    metrics = dict(model_calls=0, input_tokens=0, output_tokens=0)
    steps = []

    def add(label, mode, **evidence):
        steps.append(dict(label=label, mode=mode, **evidence))

    local = {key: value for key, value in os.environ.items() if not key.startswith("GITHUB_")}
    local["PYTHONDONTWRITEBYTECODE"] = "1"
    with patch.dict(os.environ, local, clear=True), TemporaryDirectory() as folder, redirect_stderr(StringIO()):
        root = Path(folder).resolve() / "repo"
        project = fixture(root)
        source = f"sample/{SOURCE}"
        spec = f"sample/{SPEC}"

        def session(grants=()):
            return EngineeringSession(RepositorySnapshot(root, {source, spec}), owner,
                                      redact=str, authorize=lambda *_: True, allowed_changes=grants,
                                      specialist_reads=True)

        def apply(approved_session, prompt, plan, edits):
            envelope = dict(repository=str(root), project="sample", base_commit=approved_session.snapshot.commit,
                            reviewer="evaluation@example.invalid", prompt_sha256=change.sha256(prompt),
                            spec_path=spec, spec_sha256=change.file_hash(root / spec), plan=plan)
            content = json.dumps(envelope)
            review = root.parent / "review.json"
            review.write_text(content, encoding="utf-8")
            args = change.parser().parse_args([
                "--project", str(project), "--prompt", prompt,
                "--reviewed-plan", str(review), "--reviewed-digest", change.sha256(content),
            ])
            native = service([json.dumps(edit) for edit in edits], metrics)
            before = metrics["model_calls"]
            with patch.object(change, "bind_llm", return_value=(native, "offline-gemini")):
                report = change.change(args, out=lambda _: None)
            assert report["success"] and all(value == "passed" for value in report["checks"].values())
            return report, metrics["model_calls"] - before

        capability = {"capability_id": "engineering.read_source", "capability_version": 1}

        def verified(expected):
            return lambda text, evidence: (
                text == expected and len(evidence) == 1
                and all(evidence[0].get(key) == value for key, value in capability.items())
            )

        active = session()
        active.create("synthetic-engineering")
        assert "return 2" in active.read(owner, source)
        add("Inspect the committed fee rule", "deterministic", model_calls=0, current_fee=2)

        answer = "The fixture fee currently returns two units."
        for version, question in enumerate(("Explain the current fee.", "What value does that rule return?")):
            native = service([{"text": "", "tool_calls": [{"id": "source", "name": "read_source",
                              "arguments": {"query": source}}]}, answer, answer], metrics)
            before = metrics["model_calls"]
            result = active.investigate(owner, "synthetic-engineering", version, f"turn-{version}", question,
                                        config={"llm_service": native, "adaptive_tokens": 20000},
                                        prices=Prices(0),
                                        evaluate=verified(answer))
            assert result.verified and result.version == version + 1
            add("Investigate the fee" if version == 0 else "Ask a contextual follow-up",
                "adaptive", model_calls=metrics["model_calls"] - before, verified=True, **capability)

        prompt = "Use a fixed fee of 3 units and verify it with an acceptance test."
        draft = active.refine_specification(owner, spec, 0, "R1", prompt)
        assert draft["affected"] == ["R1"] and draft["version"] == 1
        assert prompt not in (root / spec).read_text()
        add("Refine the fee requirement", "deterministic", model_calls=0, draft_version=1)
        # The synthetic operator explicitly accepts and commits the draft outside the session.
        (root / spec).write_text(json.dumps(draft["specification"], indent=2) + "\n")
        git(root, "add", spec)
        git(root, "commit", "-qm", "Approve the refined synthetic requirement")
        try:
            active.read(owner, source)
        except ValueError:
            refreshed = active.refresh(owner)
            assert not refreshed["retained_context"] and refreshed["changed_evidence_count"] == 1
            add("Commit the reviewed specification and refresh the snapshot", "operator", stale_context_rejected=True)
        else:
            raise AssertionError("The previous repository snapshot was still accepted")

        wrong = {"edits": [{**EDIT["edits"][0], "code": "def fee():\n    return 4"}, EDIT["edits"][1]]}
        first, calls = apply(active, prompt, PLAN, [wrong, EDIT])
        assert first["attempts"] == 2 and "return 3" in (root / source).read_text()
        add("Execute the reviewed plan and correct a failed test", "governed workflow",
            model_calls=calls, corrections=first["attempts"] - 1, checks=len(first["checks"]))
        recovered = session({first["change_record"]}).change_status(owner, "sample", first["change_id"])
        assert recovered["status"] == "committed" and recovered["commit"] == first["commit"]
        add("Recover verification from a fresh session", "deterministic",
            model_calls=0, committed=True, checks=recovered["checks_passed"])

        refreshed = active.refresh(owner)
        assert not refreshed["retained_context"]
        updated_answer = "The committed fee now returns three units."
        replies = iter([{"text": "", "tool_calls": [{"id": "current", "name": "read_source",
                         "arguments": {"query": source}}]}, updated_answer, updated_answer])
        native, replay = offline_llm_service("gemini_api", lambda _: next(replies))
        continued = active.investigate(
            owner, "synthetic-engineering", 2, "turn-2", "Inspect the updated fixed fee.",
            config={"llm_service": native, "adaptive_tokens": 20000}, prices=Prices(0),
            evaluate=verified(updated_answer),
        )
        requests = str(replay.requests)
        assert continued.verified and continued.version == 3
        assert "return 3" in requests and "Explain the current fee." not in requests
        add("Continue the same conversation with current evidence", "adaptive",
            model_calls=len(replay.requests), verified=True, conversation_version=continued.version, **capability)

        next_prompt = "Use a fixed fee of 5 units and update its acceptance test."
        draft = active.refine_specification(owner, spec, active.specification(owner, spec)["version"], "R1", next_prompt)
        (root / spec).write_text(json.dumps(draft["specification"], indent=2) + "\n")
        git(root, "add", spec)
        git(root, "commit", "-qm", "Approve the subsequent synthetic requirement")
        test_path = "tests/test_acceptance.py"
        plan = {**PLAN, "subject": "fix: revise the fixed fee", "summary": next_prompt, "new_files": [],
                "targets": [*PLAN["targets"], {"file": test_path, "region": "test_approved_amount",
                                             "why": "Verify the subsequent approved amount"}]}
        edits = {"edits": [
            {**EDIT["edits"][0], "code": "def fee():\n    return 5"},
            {"op": "replace", "file": test_path, "region": "test_approved_amount",
             "code": "def test_approved_amount():\n    assert fee() == 5"},
        ]}
        active.refresh(owner)
        second, calls = apply(active, next_prompt, plan, [edits])
        assert second["commit"] != first["commit"] and "return 5" in (root / source).read_text()
        add("Review and verify a subsequent fee change", "governed workflow",
            model_calls=calls, checks=len(second["checks"]), current_fee=5)

    return {"mode": "recorded offline simulation", "a2c_commit": SOURCE_COMMIT, "steps": steps}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a2c_checkout", type=Path)
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "data/recordings/engineering_aidlc.json"
    output.write_text(json.dumps(capture(args.a2c_checkout.resolve()), indent=2) + "\n", encoding="utf-8")

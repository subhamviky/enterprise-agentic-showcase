"""Turn the saved output of the cloud scenario run into data/recordings/cloud_scenario.json.

Only the PASS lines, their detail lines and the run's correlation id are kept; every other line of the log
(environment, authentication warnings) is dropped, so no account or project identifier reaches the recording.

    python tools/record_scenario_log.py <scenario_log.txt> <run-date YYYY-MM-DD>
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "recordings" / "cloud_scenario.json"
LINE = re.compile(r"^(?:\S+\s+)?\d{4}-\d\d-\d\dT[\d:.]+Z (.*)$")


def main(log: str, run_date: str) -> None:
    lines = []
    for raw in Path(log).read_text(encoding="utf-8").splitlines():
        m = LINE.match(raw.split("\t")[-1] if "\t" in raw else raw)
        if m:
            lines.append(m.group(1))
    steps, corr = [], None
    for i, text in enumerate(lines):
        m = re.match(r"PASS\s+(\S+) (.*)$", text)
        if m:
            detail = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].startswith("      ") else ""
            steps.append({"step": m.group(1), "title": m.group(2), "detail": detail})
        c = re.search(r"correlation id of this run: (\S+)", text)
        if c:
            corr = c.group(1)
    assert steps and corr, "no scenario steps found"
    doc = {"kind": "cloud-scenario", "recorded_at": run_date,
           "source": "landscape/scenario.py, run by CI against the deployed landscape on Google Cloud",
           "correlation_id": corr, "steps": steps}
    OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}: {len(steps)} steps, correlation {corr}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

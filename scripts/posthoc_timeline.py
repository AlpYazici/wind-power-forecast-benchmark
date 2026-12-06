#!/usr/bin/env python3
"""Post hoc, added after the one scoring: the dated steps of the study, read
from the git history, for the paper's timeline table.

For each listed commit: its short hash, its author date as git stores it
(the committing machine's clock and time zone; git does not check either),
its subject and the step it marks. For the records whose run spans several
commits, the commit the record stores (HEAD when the record was written)
and the run's wall time. What the history can and cannot show is stated in
the paper, not here.

Writes outputs/study/posthoc/timeline.json.

Usage (from the repository root, in a clone with the full history):
    python scripts/posthoc_timeline.py
"""

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402

OUT = study.OUTPUT_DIR / "posthoc" / "timeline.json"
STEPS = [
    ("be8ee88", "Part 1 scores published WindFM and the naive baselines on Kelmarsh and Penmanshiel 2024"),
    ("0d28449", "Part 1 scores the issued forecast through a power curve on the same windows"),
    ("e33f2d3", "First commit of the study's data pipeline (download script)"),
    ("01e9bce", "Reports of the data build: hourly tables, window index, data checks"),
    ("dfefcc6", "Protocol committed"),
    ("799590f", "Amendment 1 (four amendments)"),
    ("ebe7fcf", "Prediction store and its score-once guard"),
    ("d047025", "Baselines and scorer; the scorer check scores the baselines on the 74 Kelmarsh and "
                "Penmanshiel 2024 windows"),
    ("501e71f", "First model code: design A with its three configurations"),
    ("2de8646", "A trained and validated (record committed)"),
    ("afc8b17", "Amendment 2"),
    ("30ba0bd", "A frozen"),
    ("a8241f5", "Design B with its three configurations"),
    ("40f7714", "Amendment 3"),
    ("f3a4b27", "Design C with its three configurations"),
    ("53420e6", "C trained and validated (record committed)"),
    ("f866d33", "C frozen"),
    ("8942554", "B trained and validated (record committed)"),
    ("b7eede5", "B frozen"),
    ("de31c03", "Amendment 4"),
    ("c37b93e", "Amendment 5"),
    ("5fda01d", "Scorer edited: recalibration and lead-day breakdown"),
    ("62caaa4", "Script of the one scoring"),
    ("229a025", "Scorer edited: stored predictions matched by window"),
    ("1a8075e", "Amendment 6, the plan of the one scoring; the commit the score files record"),
    ("4f33dcc", "The twelve score files committed"),
    ("76675bc", "Results written up in docs/study.md and the README"),
    ("e734303", "Amendment 7 (files renamed)"),
    ("fe42cf8", "First draft of this paper"),
]
RECORDS = {"design_a.json": "A's training and validation run", "published_windfm.json": "published WindFM's run"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True, check=True).stdout.strip()


def commit(ref: str) -> dict:
    full, date, subject = git("show", "-s", "--format=%H%n%aI%n%s", ref).split("\n")
    return {"commit": full[:7], "full": full, "author_date": date, "subject": subject}


def main() -> None:
    steps = [{**commit(ref), "step": step} for ref, step in STEPS]
    dates = [s["author_date"] for s in steps]
    if dates != sorted(dates):
        raise ValueError("the steps are not in the order of their dates")
    records = {}
    for name, what in RECORDS.items():
        record = json.loads((study.OUTPUT_DIR / name).read_text())
        records[name] = {"what": what, "recorded_commit": commit(record["git_commit"]),
                         "wall_time_seconds": record["wall_time_seconds"]}
    study.write_json(OUT, {**study.provenance("scripts/posthoc_timeline.py", [], []), "post_hoc": True,
                           "steps": steps, "records": records})
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}: {len(steps)} steps, {dates[0]} to {dates[-1]}")


if __name__ == "__main__":
    main()

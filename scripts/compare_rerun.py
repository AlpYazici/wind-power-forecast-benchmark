#!/usr/bin/env python3
"""Compare the records of a rerun of the study with the committed ones.

Every report under outputs/study/ records the MD5 of the files its step read
and wrote. This script collects those MD5s from the JSON records of two
folders, the committed outputs/study/ and a rerun's, and compares them file
by file, in three groups:

  - files whose MD5 must match: the wind-farm files, the hourly tables, the
    window index, the published WindFM weights, the baselines' predictions;
  - files that match only if the same model files are used: the predictions
    of trained models and of published WindFM (whose samples depend on the
    device);
  - files that cannot match by MD5 and are not compared: weather answers
    (each holds the time Open-Meteo took to compute it), trained model files
    (their bytes differ even when the model is the same) and records.

A file the committed records give with two MD5s (the window index, rebuilt
once) matches if the rerun's MD5 is one of them. For every score file of the
same name in both folders, it prints the largest change of each method's
errors (in points of rated power) and every changed verdict or other
non-numeric outcome. It scores nothing and reads no data file.

Exits with status 1 if a file whose MD5 must match differs or an outcome of
a score file changed.

Usage (from the repository root):
    python scripts/compare_rerun.py RERUN_OUTPUTS_STUDY [--committed outputs/study]
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MD5_KEYS = {"inputs_md5", "outputs_md5", "model_files_md5", "training_inputs_md5"}
BASELINES = {"persistence", "climatology", "climatological_distribution", "blend", "nwp_library", "nwp_fitted"}
# Parts of a score file that describe how it was made, not what it found.
PROVENANCE = {"command", "git_commit", "git_dirty", "inputs_md5", "outputs_md5", "methods", "run", "post_hoc"}
MUST, MODEL, NOT_COMPARED = "must match", "model", "not compared"
LABELS = {MUST: "Files whose MD5 must match", MODEL: "Files that match only with the same model files",
          NOT_COMPARED: "Files not compared by MD5 (weather answers, trained model files, records)"}


def kind(path: str) -> str:
    """Which of the three groups a recorded file belongs to."""
    if path.startswith(("data/open_meteo/raw/", "models/study/", "outputs/")):
        return NOT_COMPARED
    m = re.match(r"data/study/processed/predictions/([^/]+)/", path)
    if m and m.group(1) not in BASELINES:
        return MODEL
    return MUST


def records(folder: Path) -> dict[str, dict]:
    """Every JSON record under *folder*, keyed by its path from *folder*."""
    return {str(f.relative_to(folder)): json.loads(f.read_text()) for f in sorted(folder.rglob("*.json"))}


def md5s(recs: dict[str, dict]) -> dict[str, set[str]]:
    """Every MD5 the records give for each file (path from the repository root)."""
    out = defaultdict(set)

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in MD5_KEYS and isinstance(v, dict):
                    for path, h in v.items():
                        out[path].add(h)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    for rec in recs.values():
        walk(rec)
    return out


def leaves(o, path=()):
    """(path, value) of every leaf of a JSON object."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, path + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, path + (str(i),))
    else:
        yield path, o


def compare_scores(old: dict, new: dict) -> tuple[dict[str, float], list[str]]:
    """The largest change of each method's errors, and the changed outcomes:
    every leaf outside the errors and the provenance that is not a float
    (verdicts, met, chosen, counts) and differs or exists in one file only."""
    change = {}
    o_err, n_err = dict(leaves(old.get("errors_pct_rated", {}))), dict(leaves(new.get("errors_pct_rated", {})))
    for path in o_err.keys() & n_err.keys():  # metric, horizon, method, farm
        if isinstance(o_err[path], (int, float)) and isinstance(n_err[path], (int, float)):
            method = path[2] if len(path) > 2 else "/".join(path)
            change[method] = max(change.get(method, 0.0), abs(n_err[path] - o_err[path]))

    def outcomes(rec):
        return {p: v for k, part in rec.items() if k not in PROVENANCE | {"errors_pct_rated"}
                for p, v in leaves(part, (k,)) if not isinstance(v, float)}

    o_out, n_out = outcomes(old), outcomes(new)
    changed = [f"{'/'.join(p)}: {o_out.get(p, '(absent)')} -> {n_out.get(p, '(absent)')}"
               for p in sorted(o_out.keys() | n_out.keys()) if o_out.get(p, "(absent)") != n_out.get(p, "(absent)")]
    return change, changed


def compare(committed: Path, rerun: Path) -> tuple[list[str], bool]:
    """The report's lines, and whether a must-match file differs or an outcome changed."""
    old_recs, new_recs = records(committed), records(rerun)
    old, new = md5s(old_recs), md5s(new_recs)
    lines = [f"Committed records: {committed} ({len(old_recs)} files); rerun: {rerun} ({len(new_recs)} files)", ""]
    failed = False
    for group in (MUST, MODEL, NOT_COMPARED):
        paths = sorted(p for p in old.keys() | new.keys() if kind(p) == group)
        both = [p for p in paths if p in old and p in new]
        differ = [p for p in both if not new[p] <= old[p]]
        lines.append(f"{LABELS[group]}: {len(both)} in both records, {len(paths) - len(both)} in one only"
                     + ("" if group == NOT_COMPARED else f", {len(differ)} different"))
        if group != NOT_COMPARED:
            for p in differ:
                lines.append(f"  different: {p} (committed {', '.join(sorted(old[p]))}; rerun {', '.join(sorted(new[p]))})")
        failed |= group == MUST and bool(differ)
    lines.append("")
    scores = sorted(n for n in old_recs.keys() & new_recs.keys() if "errors_pct_rated" in old_recs[n])
    lines.append(f"Score files in both folders: {len(scores)}")
    for name in scores:
        change, changed = compare_scores(old_recs[name], new_recs[name])
        moved = {m: d for m, d in sorted(change.items(), key=lambda x: -x[1]) if d > 0}
        lines.append(f"  {name}: " + ("no error changed" if not moved else "largest change of an error, points of "
                     "rated power: " + ", ".join(f"{m} {d:.3f}" for m, d in moved.items())))
        lines.extend(f"    outcome changed: {c}" for c in changed)
        failed |= bool(changed)
    lines += ["", "A file whose MD5 must match differs, or an outcome changed." if failed
              else "Every file whose MD5 must match matches, and no outcome changed."]
    return lines, failed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("rerun", type=Path, help="the rerun's outputs/study folder")
    ap.add_argument("--committed", type=Path, default=PROJECT_ROOT / "outputs" / "study",
                    help="the committed records (default: outputs/study of this repository)")
    args = ap.parse_args(argv)
    lines, failed = compare(args.committed, args.rerun)
    print("\n".join(lines))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

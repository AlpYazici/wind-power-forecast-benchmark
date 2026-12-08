#!/usr/bin/env python3
"""Check round 2's files after they were copied from the server, and score
round 2 again on this machine (docs/supplementary.md, Round 2, "Copied and
checked").

- Every file of outputs/study/supplementary/server2_sha256.txt (the server's
  SHA-256 of the files copied: records, score files, tables, logs, models and
  predictions) is compared with that list.
- Every input of every score file and of shortcut.json is compared with the
  MD5 the file gives.
- Every score file and shortcut.json are computed again with
  scripts/supplementary_r2_score.py's own functions from the copied
  predictions and compared number by number with the stored ones (the
  provenance fields aside).
- The tables are rendered again and compared with tables.md.

Writes outputs/study/supplementary/server2_recheck.json and changes no other
file.

Usage (from the repository root):
    python scripts/supplementary_r2_recheck.py
"""

import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import supplementary_r2_score as r2  # noqa: E402
import supplementary_r2_tables as r2t  # noqa: E402
from src.data import study  # noqa: E402

SET = "server2"
SHA256_LIST = PROJECT_ROOT / "outputs/study/supplementary/server2_sha256.txt"
OUT = PROJECT_ROOT / "outputs/study/supplementary/server2_recheck.json"
PROVENANCE_FIELDS = {"command", "git_commit", "git_dirty", "inputs_md5", "outputs_md5", "run", "set", "post_hoc",
                     "plan"}


def compare(stored, again) -> dict:
    """Numbers compared, how many are identical, the largest absolute
    difference, and the paths where anything else (keys, lengths, text)
    differs."""
    out = {"numbers": 0, "identical": 0, "largest_difference": 0.0, "other_differences": []}

    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a) != set(b):
                out["other_differences"].append(f"{path}: keys differ")
            for k in sorted(set(a) & set(b)):
                walk(a[k], b[k], f"{path}/{k}")
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                out["other_differences"].append(f"{path}: lengths differ")
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{path}[{i}]")
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b)):
            out["numbers"] += 1
            if a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b)):
                out["identical"] += 1
            else:
                out["largest_difference"] = max(out["largest_difference"], abs(a - b))
        elif a != b:
            out["other_differences"].append(f"{path}: differs")

    walk(stored, again, "")
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    s = r2.sp.SETS[SET]
    listed = {path: h for h, path in (line.split("  ", 1) for line in SHA256_LIST.read_text().splitlines() if line)}
    copy = {"files": len(listed), "equal": sorted(p for p, h in listed.items()
                                                  if (PROJECT_ROOT / p).exists() and sha256(PROJECT_ROOT / p) == h)}
    copy["not_equal_or_missing"] = sorted(set(listed) - set(copy["equal"]))
    copy["equal"] = len(copy["equal"])
    print(f"copied files equal to the server's SHA-256: {copy['equal']} of {copy['files']}", flush=True)

    runs = r2.runs_of(s)
    stored_files = {name: r2.out_path(s, name) for name in runs} | {"shortcut": r2.shortcut_path(s)}
    md5_differs = sorted({p for f in stored_files.values()
                          for p, h in json.loads(f.read_text())["inputs_md5"].items()
                          if study.md5(PROJECT_ROOT / p) != h})
    totals = {"numbers": 0, "identical": 0, "largest_difference": 0.0, "other_differences": []}
    per_file = {}
    for name, path in stored_files.items():
        started = time.time()
        stored = {k: v for k, v in json.loads(path.read_text()).items() if k not in PROVENANCE_FIELDS}
        body = r2.shortcut(s) if name == "shortcut" else r2.score_run(runs[name])
        c = compare(stored, json.loads(json.dumps(body)))
        per_file[path.name] = {k: c[k] for k in ("numbers", "identical", "largest_difference")}
        totals["numbers"] += c["numbers"]
        totals["identical"] += c["identical"]
        totals["largest_difference"] = max(totals["largest_difference"], c["largest_difference"])
        totals["other_differences"] += [f"{path.name}{d}" for d in c["other_differences"]]
        print(f"{path.name}: {c['identical']} of {c['numbers']} identical ({time.time() - started:.0f} s)", flush=True)

    tables_equal = r2t.Tables(s).tables() == (s.output_dir / "tables.md").read_text()
    inputs = [SHA256_LIST, *stored_files.values(), s.output_dir / "tables.md"]
    study.write_json(OUT, {
        **study.provenance("scripts/supplementary_r2_recheck.py", inputs, []),
        "what": ("round 2's files checked after copying from the server, and round 2 scored again on this machine "
                 "from the copied predictions with the scorer's own functions"),
        "machine": {"platform": platform.platform(), "machine": platform.machine(),
                    "python": platform.python_version()},
        "copy_sha256": copy,
        "score_inputs_md5_differ": md5_differs,
        "scores_again": {**totals, "files": per_file},
        "tables_md_rendered_again_equal": tables_equal,
    })
    print(f"inputs with another MD5: {len(md5_differs)}; numbers: {totals['identical']} of {totals['numbers']} "
          f"identical, largest difference {totals['largest_difference']:.3g}; other differences: "
          f"{len(totals['other_differences'])}; tables equal: {tables_equal}")
    print(f"saved {OUT.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()

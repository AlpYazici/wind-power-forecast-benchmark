#!/usr/bin/env python3
"""Post hoc, added after the one scoring: a checksum of the weather values of every cached
Open-Meteo answer the study read, so that a new download can be compared with them.

Not part of the protocol's plan of the one scoring. Reads the weather cache
(data/open_meteo/raw/) and outputs/study/weather.json; writes nothing but its own record, and
with --compare nothing at all.

Open-Meteo stamps every answer with the time it took to generate it (generationtime_ms), so a
file downloaded again never has the MD5 that outputs/study/weather.json records for it, even when
its weather is the same. values_md5() hashes only the answer's "hourly" block: the time axis and
the hourly values of every variable, as JSON with sorted keys and no spaces (numbers as Python
writes the floats JSON gives; missing values as null). For every file outputs/study/weather.json
lists (the answers scripts/fetch_weather.py cached for the study), the record holds that file
MD5, whether the local file still has it, the values checksum, the number of hours and the first
and last hour; an error answer (a run Open-Meteo does not hold) is recorded with its reason
instead.

--compare DIR computes the values checksum of every file of the record found in DIR (with the
same name, e.g. a fresh download into another directory) and lists those that differ or are
missing.

Writes outputs/study/posthoc/weather_values.json.

Usage (from the repository root):
    python scripts/posthoc_weather_values.py
    python scripts/posthoc_weather_values.py --compare path/to/new/downloads
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402
from src.study import posthoc  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "weather_values.json"
WEATHER_RECORD = study.OUTPUT_DIR / "weather.json"


def values_md5(answer: dict) -> str | None:
    """MD5 of the "hourly" block of an Open-Meteo answer (time axis and values), or None if the
    answer has none (an error answer)."""
    if "hourly" not in answer:
        return None
    text = json.dumps(answer["hourly"], sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.md5(text.encode()).hexdigest()


def describe(path: Path) -> dict:
    """The record's entry of one cached answer."""
    answer = json.loads(path.read_text())
    if "hourly" not in answer:
        return {"error": True, "reason": answer.get("reason")}
    times = answer["hourly"]["time"]
    return {"values_md5": values_md5(answer), "hours": len(times), "first": times[0], "last": times[-1]}


def compare(record: dict, directory: Path) -> dict:
    """Per file of *record*: "same", "different" or "missing" in *directory*."""
    out = {}
    for name, entry in record["files"].items():
        path = Path(directory) / Path(name).name
        if not path.exists():
            out[name] = "missing"
            continue
        new = values_md5(json.loads(path.read_text()))
        out[name] = "same" if new == entry.get("values_md5") else "different"
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--compare", type=Path, help="a directory of newly downloaded answers to compare; writes nothing")
    args = p.parse_args()
    if args.compare:
        result = compare(json.loads(OUT.read_text()), args.compare)
        counts = {k: sum(v == k for v in result.values()) for k in ("same", "different", "missing")}
        for name, state in result.items():
            if state != "same":
                print(f"{state}: {name}")
        print(counts)
        sys.exit(1 if counts["different"] else 0)
    recorded = json.loads(WEATHER_RECORD.read_text())["outputs_md5"]
    files = {}
    for name, file_md5 in sorted(recorded.items()):
        path = PROJECT_ROOT / name
        files[name] = {"file_md5_recorded": file_md5, "file_md5_matches": study.md5(path) == file_md5, **describe(path)}
    result = {
        **study.provenance("scripts/posthoc_weather_values.py", [WEATHER_RECORD], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "checksum": ('MD5 of json.dumps(answer["hourly"], sort_keys=True, separators=(",", ":")) of the parsed answer '
                     "(scripts/posthoc_weather_values.py values_md5)"),
        "counts": {"files": len(files), "error_answers": sum("error" in e for e in files.values()),
                   "file_md5_matches": sum(e["file_md5_matches"] for e in files.values())},
        "files": files,
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}: {result['counts']}")


if __name__ == "__main__":
    main()

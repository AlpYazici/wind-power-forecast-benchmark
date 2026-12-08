#!/usr/bin/env python3
"""Build the archive of the study's git-ignored files: the stored predictions,
the window index, the hourly tables, the cached weather answers, the frozen
model files and the published WindFM weights. With them every number of the
study can be recomputed without retraining or downloading anything else.

Which file goes into which part is read from the committed records under
outputs/study/ (the files each step read or wrote); see docs/archive.md. Each
part is one uncompressed tar file whose members are the files under their
paths from the repository root, plus archive/MD5SUMS-<part>.txt; unpacked at
the root of a clone, they are where the scripts read them. Before a file is
packed its MD5 is checked against every MD5 the records give for it. The
prediction store's metadata files (<split>.json beside each <split>.parquet)
have no recorded MD5 and are packed as found.

The tar files are deterministic: sorted members, time 0, owner 0, mode 644.
Next to them the script writes SHA256SUMS and README.txt. It uploads nothing.

Usage (from the repository root):
    python scripts/build_archive.py OUT_DIR [--root DIR] [--parts core,weather] [--dry-run]
    python scripts/build_archive.py --manifest [--root DIR]   # the file tables of docs/archive.md

--root is the folder that holds data/ and models/ (default: this repository).
--dry-run lists the files of each part and their sizes and packs nothing.
--manifest computes the MD5 of every file and writes the tables of
docs/archive.md between its markers.
"""

import argparse
import fnmatch
import hashlib
import io
import subprocess
import sys
import tarfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import compare_rerun  # noqa: E402

# The archive's identifier (a DOI, for example) does not exist yet. This is
# the one place to set it once the archive is deposited.
ARCHIVE_ID = "ARCHIVE-IDENTIFIER-NOT-YET-ASSIGNED"
REPOSITORY_URL = "https://github.com/AlpYazici/wind-power-forecast-benchmark"
NAME = "wind-power-forecast-benchmark"
RECORDS = PROJECT_ROOT / "outputs" / "study"
DOC = PROJECT_ROOT / "docs" / "archive.md"
BEGIN = "<!-- build_archive: begin (written by scripts/build_archive.py --manifest) -->"
END = "<!-- build_archive: end -->"

# Part, what it holds, and the records (pattern under outputs/study/, key) whose
# files under data/ or models/ it takes. A file goes to the first part that
# lists it.
PARTS = [
    ("core", "the window index, the hourly tables and the predictions of the primary and second-year test "
     "sets (and of the unseen-farm variants on the primary windows) that the one scoring read",
     [("windows.json", "outputs_md5"), ("hourly_tables.json", "outputs_md5"),
      ("scores_test.json", "inputs_md5"), ("scores_confirmation.json", "inputs_md5"),
      ("scores_app_test.json", "inputs_md5")]),
    ("weather", "every Open-Meteo answer the study read: ECMWF IFS analysis and issued runs",
     [("weather.json", "outputs_md5")]),
    ("models", "the frozen designs' model files and the published WindFM weights",
     [("frozen/*.json", "model_files_md5"), ("published_windfm.json", "inputs_md5", "models/")]),
    ("dense", "the predictions of the daily test sets", [("scores_*_dense.json", "inputs_md5")]),
    ("validation", "the predictions of the 2023 validation windows, which the validation scores and the "
     "recalibrated scores read", [("scores_validation.json", "inputs_md5"),
                                  ("scores_*_recalibrated.json", "inputs_md5")]),
    ("posthoc", "the predictions of the post hoc models retrained on the server",
     [("supplementary/server/scores_*.json", "inputs_md5")]),
    ("posthoc2", "the predictions of the second round of post hoc models, retrained or sampled on the server",
     [("supplementary/server2/scores_*.json", "inputs_md5"), ("supplementary/server2/shortcut.json", "inputs_md5")]),
]


def plan() -> dict[str, list[str]]:
    """The files of each part, paths from the repository root, from the records alone."""
    recs = compare_rerun.records(RECORDS)
    taken, out = set(), {}
    for part, _, sources in PARTS:
        files = set()
        for pattern, key, *prefix in sources:
            for name in sorted(n for n in recs if fnmatch.fnmatch(n, pattern)):
                files |= {p for p in recs[name].get(key, {}) if p.startswith(tuple(prefix) or ("data/", "models/"))}
        files -= taken
        files |= {str(Path(p).with_suffix(".json")) for p in files
                  if p.startswith("data/study/processed/predictions/") and p.endswith(".parquet")}
        taken |= files
        out[part] = sorted(files)
    return out


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def checked(files: list[str], root: Path, recorded: dict[str, set[str]]) -> list[tuple[str, int, str, bool]]:
    """(path, bytes, MD5, recorded) of each file; stops if a file is missing or its
    MD5 is none of those the records give for it."""
    out = []
    for p in files:
        f = root / p
        if not f.is_file():
            sys.exit(f"missing: {f}")
        h = md5(f)
        if p in recorded and h not in recorded[p]:
            sys.exit(f"{p}: MD5 {h} is not one the records give ({', '.join(sorted(recorded[p]))})")
        out.append((p, f.stat().st_size, h, p in recorded))
    return out


def _info(name: str, size: int) -> tarfile.TarInfo:
    info = tarfile.TarInfo(name)
    info.size, info.mtime, info.mode, info.uid, info.gid, info.uname, info.gname = size, 0, 0o644, 0, 0, "", ""
    return info


def build(out_dir: Path, root: Path, parts: list[str]) -> None:
    files = plan()
    recorded = compare_rerun.md5s(compare_rerun.records(RECORDS))
    out_dir.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, capture_output=True,
                            text=True).stdout.strip()
    sha = []
    for part in parts:
        rows = checked(files[part], root, recorded)
        sums = "".join(f"{h}  {p}\n" for p, _, h, _ in rows).encode()
        (out_dir / f"MD5SUMS-{part}.txt").write_bytes(sums)
        tar_path = out_dir / f"{NAME}-{part}.tar"
        with tarfile.open(tar_path, "w", format=tarfile.GNU_FORMAT) as tar:
            for p, size, _, _ in rows:
                with open(root / p, "rb") as f:
                    tar.addfile(_info(p, size), f)
            tar.addfile(_info(f"archive/MD5SUMS-{part}.txt", len(sums)), io.BytesIO(sums))
        h = hashlib.sha256()
        with open(tar_path, "rb") as f:
            for block in iter(lambda: f.read(1 << 24), b""):
                h.update(block)
        sha.append(f"{h.hexdigest()}  {tar_path.name}\n")
        print(f"{tar_path}: {len(rows)} files, {sum(r[1] for r in rows):,} bytes")
    (out_dir / "SHA256SUMS").write_text("".join(sha))
    (out_dir / "README.txt").write_text(
        f"Archive of {NAME}: the stored predictions, inputs and models of its study.\n"
        f"Archive identifier: {ARCHIVE_ID}\nRepository: {REPOSITORY_URL}\nBuilt at commit: {commit}\n\n"
        "Unpack each part at the root of a clone of the repository (tar -xf <file>), then check it with\n"
        "md5sum -c archive/MD5SUMS-<part>.txt. docs/archive.md in the repository lists every file.\n"
        "Licences: docs/archive.md; the WindFM weights and the models derived from them keep WindFM's MIT notice.\n")


def manifest(root: Path) -> str:
    """The file tables of docs/archive.md: per part, every file's path, size and MD5."""
    files = plan()
    recorded = compare_rerun.md5s(compare_rerun.records(RECORDS))
    out = ["| Part | Holds | Files | Bytes |", "|---|---|---|---|"]
    tables = []
    for part, what, _ in PARTS:
        rows = checked(files[part], root, recorded)
        total = sum(r[1] for r in rows)
        out.append(f"| `{part}` | {what} | {len(rows):,} | {total:,} |")
        table = [f"### Part `{part}`: {len(rows):,} files, {total:,} bytes", "",
                 "| File | Bytes | MD5 |", "|---|---|---|"]
        table += [f"| `{p}` | {size:,} | `{h}`{'' if rec else ' (not recorded)'} |" for p, size, h, rec in rows]
        if part == "weather":
            table = [*table[:2], "<details><summary>Every file</summary>", "", *table[2:], "", "</details>"]
        tables += ["", *table]
    return "\n".join(out + tables)


def write_manifest(root: Path) -> None:
    text = DOC.read_text()
    head, rest = text.split(BEGIN, 1)
    DOC.write_text(head + BEGIN + "\n\n" + manifest(root) + "\n\n" + END + rest.split(END, 1)[1])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out_dir", type=Path, nargs="?", help="where to write the tar files")
    ap.add_argument("--root", type=Path, default=PROJECT_ROOT, help="the folder that holds data/ and models/")
    ap.add_argument("--parts", default=",".join(p for p, _, _ in PARTS), help="comma-separated parts")
    ap.add_argument("--dry-run", action="store_true", help="list the files and pack nothing")
    ap.add_argument("--manifest", action="store_true", help="write the file tables of docs/archive.md")
    args = ap.parse_args(argv)
    if args.manifest:
        write_manifest(args.root)
        return 0
    parts = args.parts.split(",")
    if unknown := set(parts) - {p for p, _, _ in PARTS}:
        ap.error(f"unknown parts: {', '.join(sorted(unknown))}")
    if args.dry_run:
        files = plan()
        for part in parts:
            sizes = [(p, (args.root / p).stat().st_size if (args.root / p).is_file() else None) for p in files[part]]
            print(f"{part}: {len(sizes)} files, {sum(s or 0 for _, s in sizes):,} bytes")
            for p, s in sizes:
                print(f"  {p}  {'MISSING' if s is None else f'{s:,}'}")
        return 0
    if args.out_dir is None:
        ap.error("OUT_DIR is needed unless --dry-run or --manifest is given")
    build(args.out_dir, args.root, parts)
    return 0


if __name__ == "__main__":
    sys.exit(main())

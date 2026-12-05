#!/usr/bin/env python3
"""Download the wind-farm files the forecasting study reads, from Zenodo.

Every file in src/data/study.py FILES (35 files, 23.1 GB, from Zenodo records
22662930, 16807551 and 16807304, all CC BY 4.0) goes to
<data_dir>/<farm>/raw/<name as published>. Nothing else is downloaded.

- A file already there with the published size and MD5 is kept and never
  downloaded again.
- A missing file is downloaded to <name>.part, resumed from there if an
  earlier attempt stopped, checked against the published size and MD5, and
  only then renamed. A download that fails the check is deleted.
- A file that is there with another size or MD5 is reported and left alone.
The script exits with status 1 if any file is not present and correct at the
end; running it again resumes or retries only those files.

Usage (from the repository root):
    python scripts/download_data.py                  # into data/
    python scripts/download_data.py --data_dir DIR
"""

import argparse
import sys
from pathlib import Path
from urllib.parse import quote

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402

URL = "https://zenodo.org/records/{record}/files/{name}?download=1"
CHUNK_BYTES = 1 << 20


def download(url: str, part: Path) -> None:
    """Append the bytes of *url* after those already in *part* (HTTP Range),
    or write it from the start if *part* is empty or the server ignores the range."""
    have = part.stat().st_size if part.exists() else 0
    headers = {"Range": f"bytes={have}-"} if have else {}
    with requests.get(url, headers=headers, stream=True, timeout=60) as r:
        r.raise_for_status()
        resume = have > 0 and r.status_code == 206
        with open(part, "ab" if resume else "wb") as f:
            for chunk in r.iter_content(CHUNK_BYTES):
                f.write(chunk)


def fetch(record: int, path: Path, size: int, md5: str) -> str:
    """Make sure *path* holds the published file; returns what was done:
    "present", "downloaded", "differs" (present but wrong, left alone) or
    "failed" (downloaded but wrong, deleted)."""
    if path.exists():
        return "present" if path.stat().st_size == size and study.md5(path) == md5 else "differs"
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    download(URL.format(record=record, name=quote(path.name)), part)
    if part.stat().st_size != size or study.md5(part) != md5:
        part.unlink()
        return "failed"
    part.rename(path)
    return "downloaded"


def main() -> None:
    parser = argparse.ArgumentParser(description="Download the study's wind-farm files from Zenodo.")
    parser.add_argument("--data_dir", type=Path, default=study.DATA_DIR,
                        help="files go to <data_dir>/<farm>/raw/")
    args = parser.parse_args()

    total = sum(f[3] for f in study.FILES)
    print(f"{len(study.FILES)} files, {total / 1e9:.1f} GB, into {args.data_dir}/<farm>/raw/")
    bad = []
    for farm, _, name, size, md5 in study.FILES:
        path = study.raw_path(farm, name, args.data_dir)
        status = fetch(study.ZENODO_RECORDS[farm], path, size, md5)
        print(f"{status:>10}  {farm}/raw/{name}")
        if status in ("differs", "failed"):
            bad.append(name)
    if bad:
        print(f"{len(bad)} file(s) not as published: {', '.join(bad)}")
        sys.exit(1)
    print("All files present with the published size and MD5.")


if __name__ == "__main__":
    main()

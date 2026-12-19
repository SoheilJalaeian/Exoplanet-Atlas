"""Recover missing files if the source still serves the pinned version."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "data"


def recover(source, directory, download=False):
    path = directory / source["filename"]
    if not path.exists():
        if not download:
            return "missing"
        with urlopen(source["url_or_doi"], timeout=120) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != source["sha256"]:
            return "live version changed, skipped"
        with path.open("xb") as file:
            file.write(content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        return "local mismatch, untouched"
    return "verified"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true", help="Request missing snapshots over HTTPS"
    )
    args = parser.parse_args()
    sources = json.loads((DATA / "reference/sources.json").read_text(encoding="utf-8"))
    directory = DATA / "raw"
    directory.mkdir(exist_ok=True)
    ok = True
    for source in sources:
        try:
            status = recover(source, directory, args.download)
        except OSError as error:
            status = str(error)
        print(source["filename"], status)
        ok &= status == "verified"
    if not ok:
        raise SystemExit("Use the offline reference or restore missing originals.")


if __name__ == "__main__":
    main()

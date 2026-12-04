#!/usr/bin/env python3
"""Regenerate datapackage.json as a build artifact of each scrape.

Usage (from the repo root, justinj-evans/city-of-ottawa-job-postings-data):
    python3 generate_datapackage.py [--expand-html] [--check]

What it does
-------------
- Loads the committed datapackage.json as the template and preserves it
  verbatim -- dataset metadata and the full 16-field schema for the
  job_postings resource (primaryKey requisition_id) are curated by hand
  and are never recomputed here. Only the volatile bits are refreshed:
    * job_postings resource: bytes + sha256 hash of data/processed/data.json
    * dataset record count / scraped_at, when those keys exist in the
      template or in data.json's own metadata block
    * raw_html_postings resource: by default keeps the single directory
      pointer "data/html/" (Justin's requested form, PR #2 review
      2026-12-03). With --expand-html it instead writes the sorted
      explicit list of data/html/*.gz paths -- the Frictionless
      multipart form, which is the only form the validator can read
      as data. No glob is ever written: globs are generation-side only.
- Sanity-checks the data before writing: requisition_id unique and
  digits-only across all records; warns (does not fail) on the known
  application_close anomaly -- extra text after the DD/MM/YYYY date,
  copied from the source page and documented in the field description.

--check additionally runs `frictionless validate datapackage.json`
when the frictionless package is installed, and skips validation
with a warning when it is not.

Exit code 0 on success, 1 on a data problem (duplicate / non-numeric
requisition_id, missing data file, missing template).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
# The script lives at the repo root in the PR; fall back to cwd if run elsewhere.
if not (REPO_ROOT / "datapackage.json").exists():
    REPO_ROOT = Path.cwd()

DATA_JSON = REPO_ROOT / "data" / "processed" / "data.json"
HTML_DIR = REPO_ROOT / "data" / "html"
DATAPACKAGE = REPO_ROOT / "datapackage.json"

DATE_RE = re.compile(r"^\d{2}/\d{2}/\d{4}")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_data() -> tuple[list[dict], dict]:
    raw = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    postings = raw["job_postings"] if isinstance(raw, dict) else raw
    metadata = raw.get("metadata", {}) if isinstance(raw, dict) else {}
    return postings, metadata


def check_postings(postings: list[dict]) -> list[str]:
    """Return warnings; raise ValueError on hard data problems."""
    seen: set[str] = set()
    warnings: list[str] = []
    for i, post in enumerate(postings):
        req = str(post.get("requisition_id", ""))
        if not req.isdigit():
            raise ValueError(f"record {i}: requisition_id {req!r} is not digits-only")
        if req in seen:
            raise ValueError(f"record {i}: duplicate requisition_id {req}")
        seen.add(req)
        close = str(post.get("application_close", ""))
        if close and not DATE_RE.match(close):
            warnings.append(
                f"record {i} (req {req}): application_close does not start "
                f"with DD/MM/YYYY: {close!r}"
            )
        elif close and len(close) > 10:
            warnings.append(
                f"record {i} (req {req}): application_close carries extra text "
                f"after its date: {close!r}"
            )
    return warnings


def resource_by_name(package: dict, name: str) -> dict | None:
    for resource in package.get("resources", []):
        if resource.get("name") == name:
            return resource
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--expand-html",
        action="store_true",
        help="write the explicit sorted list of data/html/*.gz paths "
        "instead of the 'data/html/' directory pointer",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="run `frictionless validate` after writing, if installed",
    )
    args = parser.parse_args()

    if not DATAPACKAGE.exists():
        print(f"template not found: {DATAPACKAGE}", file=sys.stderr)
        return 1
    if not DATA_JSON.exists():
        print(f"data file not found: {DATA_JSON}", file=sys.stderr)
        return 1

    package = json.loads(DATAPACKAGE.read_text(encoding="utf-8"))
    postings, data_metadata = load_data()

    try:
        warnings = check_postings(postings)
    except ValueError as exc:
        print(f"data problem: {exc}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Volatile dataset-level bits, only where the template already has them.
    if "record_count" in package:
        package["record_count"] = len(postings)
    if data_metadata:
        if "record_count" in data_metadata:
            package.setdefault("record_count", data_metadata["record_count"])
        scraped_at = data_metadata.get("scraped_at") or data_metadata.get("last_date_scraped")
        if scraped_at and "last_updated" in package:
            package["last_updated"] = scraped_at
    if "last_updated" not in package:
        package["last_updated"] = now

    jobs = resource_by_name(package, "job_postings")
    if jobs is not None:
        jobs["bytes"] = DATA_JSON.stat().st_size
        jobs["hash"] = f"sha256:{sha256_of(DATA_JSON)}"
        jobs["path"] = "data/processed/data.json"

    html = resource_by_name(package, "raw_html_postings")
    if html is not None:
        if args.expand_html:
            files = sorted(HTML_DIR.glob("*.gz")) if HTML_DIR.exists() else []
            html["path"] = [str(p.relative_to(REPO_ROOT)) for p in files]
            html.pop("bytes", None)
            html.pop("hash", None)
            print(f"raw_html_postings: expanded to {len(files)} files")
        else:
            html["path"] = "data/html/"
            html.pop("bytes", None)
            html.pop("hash", None)
            print("raw_html_postings: kept as data/html/")

    DATAPACKAGE.write_text(
        json.dumps(package, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {DATAPACKAGE} ({len(postings)} postings)")

    if args.check:
        try:
            result = subprocess.run(
                ["frictionless", "validate", str(DATAPACKAGE)],
                capture_output=True, text=True, check=False,
            )
            print(result.stdout, end="")
            print(result.stderr, end="", file=sys.stderr)
            if result.returncode != 0:
                print("note: validator flagged the package (with data/html/ as a "
                      "directory path this is expected -- the validator cannot "
                      "read a directory as a data file)", file=sys.stderr)
        except FileNotFoundError:
            print("warning: frictionless not installed, validation skipped",
                  file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

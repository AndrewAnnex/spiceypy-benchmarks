"""Decide which SpiceyPy commits this run should benchmark.

Reads EVENT_NAME, SCHEDULE, DAILY_CRON and INPUT_REF from the environment and
prints a GitHub Actions matrix, a JSON list of {"name", "sha"}. Each target's
results are saved as results/<name>.json.
"""

import json
import os
import re
import subprocess
from pathlib import Path

SPICEYPY = "https://github.com/AndrewAnnex/SpiceyPy"
RESULTS = Path(__file__).resolve().parent.parent / "results"
# the first release worth comparing with; older tags are never picked up
OLDEST_TAG = (8, 4, 0)


def ls_remote() -> dict[str, str]:
    """Map every SpiceyPy branch and tag ref to its commit."""
    out = subprocess.run(
        ["git", "ls-remote", "--heads", "--tags", SPICEYPY],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    refs = {}
    for line in out.splitlines():
        sha, ref = line.split("\t")
        # an annotated tag is listed twice; the later "^{}" line is its commit
        refs[ref.removesuffix("^{}")] = sha
    return refs


def missing_tags(refs: dict[str, str]) -> list[dict[str, str]]:
    """Final release tags, from OLDEST_TAG on, that have no results yet."""
    targets = []
    for ref, sha in refs.items():
        match = re.fullmatch(r"refs/tags/(v(\d+)\.(\d+)\.(\d+))", ref)
        if match is None or tuple(map(int, match.groups()[1:])) < OLDEST_TAG:
            continue
        if not (RESULTS / f"{match[1]}.json").exists():
            targets.append({"name": match[1], "sha": sha})
    return targets


def resolve(ref: str, refs: dict[str, str]) -> dict[str, str]:
    """A tag, branch or full commit hash typed into the "Run workflow" form."""
    if f"refs/tags/{ref}" in refs:
        # the name becomes a file name
        if not re.fullmatch(r"[\w.-]+", ref):
            raise SystemExit(f"unsupported tag name: {ref!r}")
        return {"name": ref, "sha": refs[f"refs/tags/{ref}"]}
    sha = refs.get(f"refs/heads/{ref}", ref)
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise SystemExit(f"not a SpiceyPy tag, branch or full commit hash: {ref!r}")
    return {"name": "main" if ref == "main" else sha[:12], "sha": sha}


def main() -> None:
    refs = ls_remote()
    ref = os.environ.get("INPUT_REF", "").strip()
    if ref:
        targets = [resolve(ref, refs)]
    else:
        targets = missing_tags(refs)
        daily = (
            os.environ.get("EVENT_NAME") == "schedule"
            and os.environ.get("SCHEDULE") == os.environ["DAILY_CRON"]
        )
        if not daily:
            targets.insert(0, {"name": "main", "sha": refs["refs/heads/main"]})
    print(json.dumps(targets))


if __name__ == "__main__":
    main()

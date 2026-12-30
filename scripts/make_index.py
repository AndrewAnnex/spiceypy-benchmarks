"""Write index.json, the list of available results, into a results directory."""

import json
import re
import sys
from pathlib import Path


def order(entry: dict) -> tuple:
    """main first, then releases from newest to oldest, then single commits."""
    if entry["name"] == "main":
        return (0,)
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", entry["name"])
    if match:
        return (1, *(-int(part) for part in match.groups()))
    return (2, entry["name"])


def main() -> None:
    directory = Path(sys.argv[1])
    entries = []
    for path in directory.glob("*.json"):
        if path.name == "index.json":
            continue
        result = json.loads(path.read_text())
        keys = ("name", "version", "commit", "commit_date", "run_date")
        entries.append({"file": path.name, **{key: result[key] for key in keys}})
    entries.sort(key=order)
    (directory / "index.json").write_text(json.dumps(entries, indent=1) + "\n")


if __name__ == "__main__":
    main()

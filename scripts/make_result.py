"""Reduce a pytest-benchmark run to the small JSON file the docs load.

Run it with the Python that ran the benchmarks, so that the recorded package
versions are the ones that were measured:

    python make_result.py RAW.json OUT.json --name v8.5.0 --commit SHA --commit-date DATE
"""

import argparse
import json
from importlib.metadata import version
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--commit-date", required=True)
    args = parser.parse_args()

    raw = json.loads(args.raw.read_text())
    groups: dict[str, dict] = {}
    for bench in raw["benchmarks"]:
        group = bench["group"]
        # params are "<group>-<variant>", e.g. "bodn2c_v-cyice_v"
        variant = bench["param"].removeprefix(f"{group}-")
        variants = groups.setdefault(group, {})
        if variant in variants:
            raise SystemExit(f"duplicate benchmark: {group} {variant}")
        stats = bench["stats"]
        # seconds per call, to 4 significant digits
        variants[variant] = {
            "median": float(f"{stats['median']:.4g}"),
            "iqr": float(f"{stats['iqr']:.4g}"),
            "calls": stats["rounds"] * stats["iterations"],
        }
    if not groups:
        raise SystemExit("no benchmarks in the raw results")

    machine = raw["machine_info"]
    # "-" or missing where the CPU doesn't report a name, as on some ARM machines
    cpu = machine["cpu"].get("brand_raw", "-")
    result = {
        "schema": 1,
        "name": args.name,
        "version": version("spiceypy"),
        "commit": args.commit,
        "commit_date": args.commit_date,
        "run_date": raw["datetime"],
        "cpu": "unknown CPU" if cpu == "-" else cpu,
        "system": f"{machine['system']} {machine['machine']}",
        "python": machine["python_version"],
        "numpy": version("numpy"),
        "groups": dict(sorted(groups.items())),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    # one group per line, so that git diffs stay readable
    lines = [
        f" {json.dumps(k)}: {json.dumps(v)}" for k, v in result.items() if k != "groups"
    ]
    body = ",\n".join(
        f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in result["groups"].items()
    )
    args.out.write_text(
        "{\n" + ",\n".join(lines) + ',\n "groups": {\n' + body + "\n }\n}\n"
    )


if __name__ == "__main__":
    main()

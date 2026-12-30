"""Build preview.html, one self-contained page showing a results directory.

python scripts/make_preview.py [RESULTS_DIR]    # default: results
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SpiceyPy benchmarks preview</title>
<style>
body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; }}
{css}
:root {{ color-scheme: light dark; }}
@media (prefers-color-scheme: dark) {{
  body {{ background: #16181c; color: #e4e6ea; }}
  .spiceypy-benchmarks {{
    --bm-muted: #a0a8b2; --bm-line: #363b43; --bm-head: #22262c; --bm-faster: #6fd08f; --bm-slower: #ff9a85;
    --bm-active: #8ab4ff;
  }}
}}
</style>
</head>
<body>
<h1>SpiceyPy benchmarks</h1>
<div class="spiceypy-benchmarks"></div>
<script>window.SPICEYPY_BENCHMARKS = {data};</script>
<script>
{js}
</script>
</body>
</html>
"""


def main() -> None:
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"
    files = {
        path.name: json.loads(path.read_text()) for path in directory.glob("*.json")
    }
    if not files.get("index.json"):
        raise SystemExit(
            f"no results in {directory}; run scripts/make_index.py on it first"
        )
    page = PAGE.format(
        css=(ROOT / "web" / "benchmarks.css").read_text(),
        js=(ROOT / "web" / "benchmarks.js").read_text(),
        # "</" would end the script element early
        data=json.dumps(files).replace("</", "<\\/"),
    )
    out = ROOT / "preview.html"
    out.write_text(page)
    print(out)


if __name__ == "__main__":
    main()

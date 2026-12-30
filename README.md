# spiceypy-benchmarks

Benchmark results for [SpiceyPy](https://github.com/AndrewAnnex/SpiceyPy), comparing its ctypes functions with
their compiled `cyice` counterparts. The benchmarks themselves are in SpiceyPy, in `spiceypy.benchmarks`; this repo
runs them, stores the results, and has the script that shows them as a table.

It runs separately from SpiceyPy's own CI and releases, and needs no secrets: the workflow only writes to this repo.

## When it runs

| Trigger | What it benchmarks |
| --- | --- |
| Weekly, on Mondays | SpiceyPy's `main`, and any release tag without results |
| Other days | only release tags without results |
| *Run workflow* button | the tag, branch or full commit hash you enter; if left blank, the same as weekly |
| A push to `main` here | the same as weekly |

Release tags are final versions from v8.4.0 on. An empty commit is enough to start a run:

    git commit --allow-empty -m "run benchmarks" && git push

Add `[skip ci]` to the message of a commit that shouldn't start one.

Each version is built from source with cibuildwheel, using SpiceyPy's own wheel settings, then benchmarked on the
runner. The Python version is set by `PYTHON_VERSION` and `CIBW_BUILD` at the top of
[benchmark.yml](.github/workflows/benchmark.yml).

## Results

- `results/v8.5.0.json`: one file per release
- `results/main.json`: replaced on each weekly run; older ones are in the git history
- `results/<commit>.json`: any other commit that was run by hand
- `results/index.json`: the list of the files above

Times are the median seconds per call. GitHub's runners differ from one run to the next, so compare the ctypes and
cyice times within a file rather than the times in two files.

To run a release again, enter its tag in the *Run workflow* form, or delete its file.

## Showing the table

[web/benchmarks.js](web/benchmarks.js) and [web/benchmarks.css](web/benchmarks.css) draw the table in any page that
has this element, fetching the results when the page is viewed:

    <div class="spiceypy-benchmarks" data-version="v8.5.0"></div>

To see it locally, build `preview.html`, a single page with the results included, and open it in a browser:

    python scripts/make_preview.py            # the results in results/
    python scripts/make_preview.py sample     # the sample results

`sample/` has results from a local run of the published v8.4.0 and v8.5.0 wheels, for working on the table. They
aren't comparable with the ones in `results/`.

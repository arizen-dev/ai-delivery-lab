# Contributing a decision case

A useful contribution shows where a reviewer could make the wrong call. Start with a fictional input, the approved rule and the evidence available at review time. Include one ordinary case and a small change that reverses the decision. Keep the answer separate from the example.

From the root on Linux with CPython 3.12, run `python3 -ESB -m unittest -v` and the affected [example](README.md). Leave company, client and personal records out of the diff.

## Check installed artifacts

Run `bash smoke.sh` from the repository root with Git, Bash, tar, diff, Python 3.12 and uv 0.13.5. Cache the build backend first. To keep the installations, pass a fresh absolute directory.

The script builds offline, compares the source archive with the checkout and installs the wheel and source distribution separately. It removes the extracted package from the import path and compares the installed modules byte for byte. It exercises both installed commands and runs the archived suite once against the wheel in isolated mode.

For the [Git and pytest trace](TRACE.md), run `python3 -B -m pytest -q benchmarks/test_review.py` in a development environment with pytest. Two tests share one capture. They cover Git paths, seven suites, bindings, rollback and whether a rehearsal altered the original inputs.

Report routine defects in issues. [Report sensitive defects privately](SECURITY.md). Contributions use the [MIT license](LICENSE).

## Refresh the diagrams

The [overview](README.md#choose-an-exercise) shows three independent cases. Compare it with `replay.py`, `journey.py --summary` and `feature.py`.

For the [release sequence](FIELD_GUIDE.md#from-approval-to-recovery), check `python3 -ESB journey.py` and `python3 -ESB recovery.py`. Recovery starts over with the default history. A receipt from a run where both teams stop belongs to that run alone.

Run these commands from the source root with D2 0.7.1.

```sh
d2 validate docs/figures/overview.d2
d2 --layout=elk --scale=1 docs/figures/overview.d2 docs/figures/overview.png
d2 validate docs/figures/release.d2
d2 --layout=elk --elk-nodeNodeBetweenLayers=35 --scale=1 docs/figures/release.d2 docs/figures/release.png
```

Submit source and PNG together. Check the arrows at phone width on light and dark backgrounds. With images off, the text should still tell a reader when to withhold a retry.

For [team permissions](docs/map.md#d08) and [the pilot decision](docs/map.md#d10), use D2 0.7.1 with bundled ELK from the repository root.

```sh
d2 --version
for src in docs/figures/skills.d2 docs/figures/improvement.d2; do
  d2 validate "$src" &&
    d2 --layout=elk --elk-nodeNodeBetweenLayers=35 --scale=1 "$src" "${src%.d2}.png" || exit 1
done
```

Compare the first drawing with `python3 -ESB -m unittest -v test_skills`. Check the second against the retry evidence in [test_review_pr.py](test_review_pr.py) and the two allocations in [test_dispatch.py](test_dispatch.py). Keep the 392-byte eligibility check separate from team rollout and permission to act.

The [map](docs/map.md#ten-decisions) supplies the [offline atlas](docs/atlas.html). Keep the stage IDs stable when updating questions, commands, results, file paths, limits and figures. A search for `refund` should reach D07 before revealing the answer. After Reset, a copied link should reopen the same decision. Check narrow screens, print and access with scripts disabled.

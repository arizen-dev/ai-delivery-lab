# Contributing a decision case

Use a fictional example that changes a review decision. Explain the approved rule, the evidence available to the reviewer and a counterexample that reverses your answer. Include one ordinary control. Keep the exercise separate from its answer.

Run `python3 -ESB -m unittest -v` from the repository root on Linux with CPython 3.12. Run the affected example as documented in the [README](README.md). Check that no client, company or personal records appear in the diff. The exercises use only the standard library.

Use issues for ordinary reproducible problems. Follow [security guidance](SECURITY.md) for sensitive reports. Contributions use the [MIT license](LICENSE).

## Refresh the diagrams

Read the [overview](README.md#choose-an-exercise) as three independent cases. Compare its decisions with `replay.py`, `journey.py --summary` and `feature.py` before updating the drawing.

Check the [default sequence](FIELD_GUIDE.md#from-approval-to-recovery) against `python3 -ESB journey.py` and `python3 -ESB recovery.py`. The latter rebuilds the default history. Compare it with a run where both teams stop. Never carry a receipt from one case into the other.

With D2 0.7.1, run from the source root

```sh
d2 validate docs/figures/overview.d2
d2 --layout=elk --scale=1 docs/figures/overview.d2 docs/figures/overview.png
d2 validate docs/figures/release.d2
d2 --layout=elk --elk-nodeNodeBetweenLayers=35 --scale=1 docs/figures/release.d2 docs/figures/release.png
```

Submit source and PNG together. Read the arrows at phone width on light and dark backgrounds. With images off, check that the text still tells the reader when to withhold a retry.

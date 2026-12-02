# Lab 3 — Personal technical checks

No name or submission is required. Use your generated output or the prepared baseline.

1. Complete exercise.py. Record reference/current URL percentages and their difference in percentage points. Check the `yes` bar counts and denominators in the baseline report.
2. Before running `--experiment`, predict the current URL share and whether lengths change. Then compare the experiment with the baseline. If using the fallback, record your prediction instead.
3. Is changing a monitoring feature the same as testing a spam classifier? Which quality evidence is absent?
4. Could longer messages and extra links leave model quality unchanged? How would a new labelled sample with matching predictions answer the quality question?

Self-check: baseline 20% → 80%, +60 percentage points; counts 2/10 → 8/10. Experiment: current URL share 0%; current lengths unchanged (mean 109.0). A drift flag measures input change, not precision/recall or the percentage of wrong predictions.

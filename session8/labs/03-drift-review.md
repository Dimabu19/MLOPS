# Lab 3 · Review input drift

Compare an earlier and a later batch of synthetic SMS messages and describe what to check before retraining.

1. Compare the two groups by sample size, average message length and the share of messages containing a URL-like substring.

   ```bash
   python3 session8/scripts/evidence.py drift
   ```

2. Generate an Evidently report. Open `session8/.work/drift/monitoring_report.html` in a browser and identify the feature flagged for drift. For offline review, open the [saved report](../references/drift/monitoring_report.html) and [aggregate results](../evidence/drift-summary.json).

   ```bash
   python3 session8/scripts/drift.py
   ```

3. Write down which window you would sample, how you would match verified labels to predictions, and which metrics you would compare before promoting a new model. The supplied windows contain inputs only, so model performance is unknown.

Continue to [Lab 4](04-aws-release.md).

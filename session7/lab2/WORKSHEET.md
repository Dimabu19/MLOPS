# Lab 2 — Personal comparison

No name or submission is required. Use your completed script or the prepared fallback.

| Measurement | Reference | Current | Current minus reference |
| --- | --- | --- | --- |
| Mean length, characters | | | characters |
| URL-like messages, % | | | percentage points |
| Messages at least 100 characters, % | | | percentage points |

1. Predict, then run the four URL probes in the guide. Explain the bare-domain result and check why cur-06 matches uppercase `WWW.`.
2. Describe the measured input changes. Do they establish concept drift or lower model quality? Could quality remain unchanged?
3. Name one concrete data collection or preprocessing check.
4. How could you evaluate the active model using a new labelled sample? What prevents the unlabelled CSVs here from providing precision/recall?

Self-check: mean length 25.4 → 109.0 (+83.6 characters); URL-like 20% → 80% (+60 percentage points); long messages 0% → 80%. Probe outputs: False, True, True, False. Input drift alone does not establish a change in classification quality.

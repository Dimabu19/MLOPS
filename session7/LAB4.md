# Lab 4 — Investigate an Alert with Code

**45 minutes, individual practice.** Read [INCIDENT.md](lab4/INCIDENT.md), complete three checks, test an alert threshold, and justify a next action. Keep all work locally; no name, upload or submission is required. Optional peer discussion follows your own conclusion.

All SMS and operational facts are synthetic. There are no true labels, model predictions or held-out test data. Use Lab 3's Python environment and reporting API. No training, live API, AWS or Docker is needed.

## Prepare before class

Windows PowerShell, from the `lab4/` folder:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe investigate.py --threshold-pp 60
.\.venv\Scripts\python.exe run_report.py
```

macOS/Linux, from the `lab4/` folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python investigate.py --threshold-pp 60
.venv/bin/python run_report.py
```

You can use [monitoring_incident.ipynb](lab4/monitoring_incident.ipynb) with the lab kernel instead. Edit [investigate.py](lab4/investigate.py) for either route; its incomplete version prints `null` for the three unfinished checks.

| Stage | Time | Task |
| --- | ---: | --- |
| Understand | 5 min | Read the incident. Separate known service facts, input evidence and unknown quality. |
| Calculate | 10 min | Complete the three checks below; run investigate.py. |
| Generate | 10 min | Run run_report.py or the notebook; open output/monitoring_report.html and inspect both feature rows. |
| Test | 10 min | Change the alert threshold from 60 to 70 percentage points. Compare the two results and the report. |
| Decide | 10 min | Use DECISION_NOTES.md for a short personal decision and a concrete next check. |

## Complete three checks

In `investigate()`:

1. Calculate current minus reference URL share in **percentage points**.
2. Compare the full length frequency tables. Both have already been counted and sorted. Use `reference_lengths.equals(current_lengths)`. The batches here are equally sized; comparing counts would not directly compare proportions if sizes differed. Equal means alone would not establish equal distributions.
3. Set `alert` when the URL-share increase is **at least** `threshold_pp`. Use `>=`. This rule is for an increase; it does not test a decrease.

Run with `--threshold-pp 60`, then `--threshold-pp 70`. Save or note each result before the second run replaces output/investigation.json. Predict the inclusive boundary result before running. Did the data change when only the threshold changed? Did you learn anything new about precision/recall? This simple threshold is a classroom policy, separate from Evidently's default drift detection.

The two features retain the earlier definitions: stored character count and lowercased substring detection for `http://`, `https://` or `www.`. Only these derived features enter Evidently, current first and reference second. A link flag is not a spam label.

This incident uses two deterministic, 200-message batches. Equal-length link/printed-handout phrases isolate the URL change. Do not copy Lab 3's conclusion without measuring both features. See [HINTS.md](lab4/HINTS.md) one hint at a time.

Choose keep monitoring, investigate further or consider retraining using the available evidence. Data drift may coexist with unchanged model quality. A new labelled sample can evaluate the active model separately, with matching predictions and a suitable sampling method; these unlabelled files cannot.

If setup fails, use the prepared [HTML](lab4/output/monitoring_report.html) and [summary](lab4/output/FEATURE_SUMMARY.md), calculate the change manually and evaluate both thresholds on paper. The summary alone cannot prove full distribution equality: compare length counts from the CSVs or keep that check unverified. Keep [DECISION_NOTES.md](lab4/DECISION_NOTES.md) for yourself. See [TROUBLESHOOTING.md](lab4/TROUBLESHOOTING.md).

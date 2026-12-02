# Lab 4 — Investigate an Alert with Code

**45 minutes, individual practice.** Read [INCIDENT.md](INCIDENT.md), complete three checks, test an alert threshold, and justify a next action. This is for your own practice. Nothing needs to be submitted; notes and peer discussion are optional.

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

You can use [monitoring_incident.ipynb](monitoring_incident.ipynb) with the lab kernel instead. Edit [investigate.py](investigate.py) for either route; its incomplete version prints `null` for the three unfinished checks.

| Stage | Time | Task |
| --- | ---: | --- |
| Understand | 5 min | Read the incident. Separate known service facts, input evidence and unknown quality. |
| Calculate | 10 min | Complete the three checks below; run investigate.py. |
| Generate | 10 min | Run run_report.py or the notebook; open output/monitoring_report.html and inspect both feature rows. |
| Test | 10 min | Change the alert threshold from 60 to 70 percentage points. Compare the two results and the report. |
| Decide | 10 min | Think through the self-check questions below and choose a concrete next check. |

## Complete three checks

In `investigate()`:

1. Calculate current minus reference URL share in **percentage points**.
2. Compare the full length frequency tables. Both have already been counted and sorted. Use `reference_lengths.equals(current_lengths)`. The batches here are equally sized; comparing counts would not directly compare proportions if sizes differed. Equal means alone would not establish equal distributions.
3. Set `alert` when the URL-share increase is **at least** `threshold_pp`. Use `>=`. This rule is for an increase; it does not test a decrease.

Run with `--threshold-pp 60`, then `--threshold-pp 70`. Save or note each result before the second run replaces output/investigation.json. Predict the inclusive boundary result before running. Did the data change when only the threshold changed? Did you learn anything new about precision/recall? This simple threshold is a classroom policy, separate from Evidently's default drift detection.

The two features retain the earlier definitions: stored character count and lowercased substring detection for `http://`, `https://` or `www.`. Only these derived features enter Evidently, current first and reference second. A link flag is not a spam label.

This incident uses two deterministic, 200-message batches. Equal-length link/printed-handout phrases isolate the URL change. Do not copy Lab 3's conclusion without measuring both features. See [HINTS.md](HINTS.md) one hint at a time.

Choose keep monitoring, investigate further or consider retraining using the available evidence. Data drift may coexist with unchanged model quality. A new labelled sample can evaluate the active model separately, with matching predictions and a suitable sampling method; these unlabelled files cannot.

## Self-check

Consider these questions on your own or discuss with a peer. A written report is not required.

1. What changed? Identify a chart or count, the reference/current batches and the units.
2. Are the full length distributions equal? Did you actually compare them, or only their means?
3. What alerts do you get at thresholds 60 pp and 70 pp? Why does changing the threshold leave the data unchanged?
4. What remains unknown about prediction quality? Choose keep monitoring, investigate further or consider retraining, and explain your reasoning.
5. What concrete collection/processing check or quality evidence would you seek next? If considering retraining, how would you evaluate a candidate before release?

<details>
<summary>Check your results after trying</summary>

Reference/current URL shares are 10% and 70%, so the increase is 60 percentage points. The complete length distributions are equal in these equally sized batches; mean length is 75.7 in both. The inclusive rule alerts at 60 pp and does not alert at 70 pp. Neither changing that threshold nor observing data drift establishes the model's quality. Investigating collection/processing and gathering matching predictions and reliable labels is a reasonable next step.

</details>

If setup fails, use the prepared [HTML](output/monitoring_report.html) and [summary](output/FEATURE_SUMMARY.md), calculate the change manually and evaluate both thresholds on paper. The summary alone cannot prove full distribution equality: compare length counts from the CSVs or keep that check unverified. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

# Lab 3 — Calculate, Generate and Test a Monitoring Report

**25 minutes.** Complete a numerical comparison, generate an Evidently report, and change one feature in a controlled experiment. Keep your work locally; no name or submission is required.

The synthetic CSVs are exact copies of Lab 2. They have no labels or model predictions. Only `message_length` and `has_url` enter the report. No classifier, training, live API, Docker or AWS is needed.

## Prepare before class

Use Python 3.10–3.11 with this lab's requirements in a separate environment from the saved classifier. The retained reports were built with Evidently 0.7.23, pandas 2.2.3 and NumPy 2.2.6.

Windows PowerShell, from the `lab3/` folder:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe exercise.py
.\.venv\Scripts\python.exe run_report.py
```

macOS/Linux, from the `lab3/` folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python exercise.py
.venv/bin/python run_report.py
```

Alternatively, open [monitoring_report.ipynb](lab3/monitoring_report.ipynb), select the lab environment's kernel and work from this directory. Both routes use [exercise.py](lab3/exercise.py) for the two lines you complete.

## Your technical investigation

1. **Inspect and calculate — 5 minutes.** Inspect the feature columns. In `compare_url_share()` in exercise.py, complete the current URL-like percentage and current minus reference in percentage points. Hint: use `current["has_url"].eq("yes").mean()` and multiply by 100. Run exercise.py. Check the result against Lab 2.
2. **Generate and read — 10 minutes.** Run run_report.py or the notebook report cell. Open [output/monitoring_report.html](lab3/output/monitoring_report.html), expand `has_url`, and check its `yes` counts against your calculation. Current is the first dataset passed to Evidently; reference is second. Both feature columns have explicit numerical/categorical types.
3. **Run one controlled experiment — 7 minutes.** Predict what happens if only the current `has_url` feature is set to `no` for every row. Run `python exercise.py --experiment` using the lab Python. Inspect `output/experiment/monitoring_report.html` and `output/experiment/FEATURE_SUMMARY.md`. The code copies the current feature frame, changes only this column, and saves separately. Compare the URL chart and length summary with the baseline. The CSVs and baseline report are preserved. This is a feature-only experiment; we did not edit real messages or evaluate the classifier.
4. **Explain — 3 minutes.** Use [WORKSHEET.md](lab3/WORKSHEET.md) for a short self-check. Explain why neither the original report nor the experiment establishes model quality.

`message_length` counts stored characters, including spaces. `has_url` is `yes`/`no`, based on a case-insensitive substring check for `http://`, `https://` or `www.`. It is approximate and is not a spam label.

If installation fails, inspect the prepared [HTML](lab3/output/monitoring_report.html) and [feature summary](lab3/output/FEATURE_SUMMARY.md), calculate the same percentages manually and predict the experiment: current URL share becomes 0%, while current lengths remain unchanged. An experiment report is available only after running that command. See [TROUBLESHOOTING.md](lab3/TROUBLESHOOTING.md).

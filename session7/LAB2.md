# Lab 2 — Measure and Test Input Changes

**15 minutes.** Complete three calculations, test a feature rule, and compare reference/current batches. Keep personal notes; no name or submission is required.

Both CSVs are synthetic teaching scenarios: ten messages each, with no labels or model predictions. No saved classifier is run. Changed input patterns can accompany unchanged, better or worse model quality; these files alone cannot determine which happened.

## Prepare before class

Use a separate Python 3.10 environment. Keep starter.py and both CSVs in this folder. If your environment is already ready, use its Python.

Windows PowerShell:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe starter.py
```

macOS/Linux:

```bash
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python starter.py
```

## Technical work — 10 minutes

1. **Run and inspect — 2 minutes.** The starter prints per-message features and intentional `TODO` summaries. The length counts stored characters including spaces and punctuation. `has_url_like` checks the lowercased message for `http://`, `https://` or `www.`. It neither validates links nor assigns spam labels; it never opens a link.
2. **Complete three lines — 5 minutes.** In `summarize()`, replace each `None` with (a) mean message length, (b) percentage with a URL-like flag, (c) percentage at least 100 characters long. Boolean `True` averages as 1 and `False` as 0. Use `>= 100` for the last condition. Run again.
3. **Probe the rule — 3 minutes.** In a Python console from this folder, run:

```python
from starter import has_url_like
for text in ["Meeting at five", "Open HTTPS://example.com", "Open WWW.example.com", "Open example.com"]:
    print(text, has_url_like(text))
```

Predict the four results before running. Why is a bare domain missed? Is a legitimate notification containing a link necessarily spam?

Hints: select `features["message_length"]` or `features["has_url_like"]`, call `.mean()`, and multiply a Boolean mean by 100 for a percentage. For the third line, build the comparison before averaging: `(column >= 100).mean()`.

## Compare and explain — 5 minutes

Use [WORKSHEET.md](lab2/WORKSHEET.md). Record all three summaries and compute current minus reference for length (characters) and URL share (**percentage points**). A rise from 20% to 80% is +60 percentage points, not +60 percent relative growth.

Explain why these changes do not prove lower accuracy or concept drift. The model might cope with longer messages and extra links. Identify a collection/processing check and describe how a fresh labelled sample with matching current-model predictions could measure quality separately.

If packages or Python are unavailable, use [EXPECTED_RESULTS.md](lab2/EXPECTED_RESULTS.md), manually check one record from each CSV, and predict the four probe outputs. The same numerical and reasoning checks apply. For a missing CSV, restore both files beside starter.py. If you still see `TODO`, save all three replacements and rerun.

No API, Evidently, training, Docker or AWS setup is required. The extra long-message summary is a descriptive exercise; Labs 3–4 retain the two original reporting features.

References: [pandas string lengths](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.Series.str.len.html), [pandas mean](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.Series.mean.html).

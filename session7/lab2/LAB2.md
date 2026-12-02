# Lab 2 — Measure and Test Input Changes

**15 minutes.** Complete three calculations, test a feature rule, and compare reference/current batches. This is for your own practice. Nothing needs to be submitted; notes and discussion are optional.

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

Compare all three printed summaries. Calculate current minus reference for mean length (characters) and URL share (**percentage points**). A rise from 20% to 80% is +60 percentage points, not +60 percent relative growth.

Use these questions to check your understanding:

1. Did your four URL probe predictions match the results? Why is a bare domain missed, while uppercase `WWW.` in cur-06 matches?
2. What changed in the input features? Do those changes establish concept drift or lower quality? Could model quality stay unchanged?
3. What collection or preprocessing check would you try next?
4. How could a fresh labelled sample with matching current-model predictions measure quality? Why are these unlabelled CSVs insufficient for precision/recall?

<details>
<summary>Check your results after trying</summary>

Mean length: 25.4 → 109.0, an increase of 83.6 characters. URL-like share: 20% → 80%, an increase of 60 percentage points. Messages at least 100 characters: 0% → 80%. The probe results are False, True, True, False. Input drift alone does not establish a change in classification quality.

</details>

If packages or Python are unavailable, use [EXPECTED_RESULTS.md](EXPECTED_RESULTS.md), manually check one record from each CSV, and predict the four probe outputs. The same numerical and reasoning checks apply. For a missing CSV, restore both files beside starter.py. If you still see `TODO`, save all three replacements and rerun.

No API, Evidently, training, Docker or AWS setup is required. The extra long-message summary is a descriptive exercise; Labs 3–4 retain the two original reporting features.

References: [pandas string lengths](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.Series.str.len.html), [pandas mean](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.Series.mean.html).

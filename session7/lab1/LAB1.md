# Lab 1 — Build a Monitor Without Reading Messages

**10 minutes, guided.** Choose monitoring signals, complete two calculations, and identify what the log cannot tell you. This is for your own practice. Nothing needs to be submitted; notes and discussion are optional.

All records, labels and response times are synthetic. No live service or saved classifier is run. Start with [metadata.csv](metadata.csv): it contains **no message bodies and no true labels**. Length was computed at the input boundary; status, latency, prediction and model version are simulated log fields. Computing length or URL presence requires access to the input in the processing pipeline. Inspecting the resulting aggregates does not require a person to read the messages.

## 1. Choose signals — 2 minutes

Before opening labels, suggest three measurements from these fields:

| Field | Meaning |
| --- | --- |
| `record_id` | Identifier for matching records later. |
| `http_status` | Request outcome; all six examples return 200. |
| `latency_ms` | Response time in milliseconds. |
| `message_length` | Character count, including spaces and punctuation. |
| `predicted_label` | Simulated `spam` or `ham` answer. |
| `model_version` | Version producing that answer. |

Which signals describe the service, inputs or predictions? Can any tell you whether a prediction is correct?

## 2. Complete and run — 4 minutes

Open [starter.py](starter.py). Complete two `None` values in `summarize()`:

```python
error_rate = None  # 100 * failed requests / all requests
spam_rate = None   # 100 * spam predictions / all predictions
```

The counts are supplied. HTTP status 400 or above counts as an error here. Use the denominator supplied for each rate. This toy log has one prediction per request; failed requests in real logs may have no prediction.

Run from this lab folder with Python 3.10+; no packages are needed:

```bash
python starter.py
```

On Windows, `py -3.10 starter.py` also works. The incomplete starter prints `TODO`. After completion, inspect both rates, mean latency and mean length. **Predicted spam rate is not spam precision.**

## 3. Reveal quality evidence — 3 minutes

Now run:

```bash
python starter.py --with-labels
```

The supplied evaluation code joins [labels.csv](labels.csv) to the same record IDs and prints TP, FP, FN, TN and spam precision/recall. The positive class is `spam`.

- Precision = TP / (TP + FP): of the spam predictions, how many were spam?
- Recall = TP / (TP + FN): of all actual spam in the sample, how much was found?

The label file is **extra evidence**, absent from an unlabelled stream. Reliable labels and matching predictions allow quality measurement, including a fresh labelled evaluation sample passed through the current model. A small prepared sample measures that sample; it does not establish today's production quality. Do not train on the evaluation sample.

## 4. Self-check — 1 minute

Think through these questions; jot down answers only if helpful:

1. How can 0% HTTP errors coexist with classification mistakes?
2. Is the predicted spam percentage the same as spam precision? What extra evidence did `--with-labels` add?
3. Could a fresh labelled sample be passed through the active model and evaluated? Which records would those quality results describe?

<details>
<summary>Check your results after trying</summary>

The log has 6 successful requests, 0% HTTP errors, 50% predicted spam and mean latency 55 ms. Those signals do not establish whether predictions are correct.

The separate synthetic label file reveals:

| Record | Predicted | True label |
| --- | --- | --- |
| sms-01 | ham | spam |
| sms-02 | ham | ham |
| sms-03 | spam | spam |
| sms-04 | spam | ham |
| sms-05 | ham | ham |
| sms-06 | spam | spam |

With spam as the positive class: TP=2, FP=1, FN=1, TN=2. Precision and recall are both 2/3, or 66.7%. The predictions stayed the same; the second step added matching true labels. A fresh labelled sample can evaluate the active model, with results describing that sample.

</details>

If Python is unavailable, calculate the rates from the six metadata rows, then compare the predictions and labels above. No raw SMS text is needed. [records.csv](records.csv) contains optional synthetic message examples.

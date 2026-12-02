# Lab 1 — Personal checks

Keep these notes for yourself. No name, upload or submission is required.

1. Before seeing labels, choose three measurements from `metadata.csv`. Which describe service health, inputs or predictions?
2. Complete both rates in `starter.py` and run it. Record HTTP error %, predicted spam %, and mean latency in ms.
3. Can 50% predicted spam tell you whether any prediction is correct? What is missing?

## Label reveal — open after your first run

| Record | Predicted | True label from the separate synthetic label file |
| --- | --- | --- |
| sms-01 | ham | spam |
| sms-02 | ham | ham |
| sms-03 | spam | spam |
| sms-04 | spam | ham |
| sms-05 | ham | ham |
| sms-06 | spam | spam |

4. Run `python starter.py --with-labels`, or use this table. For positive class spam, count TP, FP, FN, TN. Check precision and recall against their denominators.
5. Could a fresh labelled sample be passed through the current model and evaluated? Which records would the result describe? Why is an unlabelled live stream alone insufficient?

Self-check: 6 successful requests; HTTP errors 0%; predicted spam 50%; mean latency 55 ms. After label reveal: TP=2, FP=1, FN=1, TN=2; precision and recall both 66.7%. Predictions did not change; only the second step adds truth for comparison.

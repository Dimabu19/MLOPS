# Lab 1 — Student worksheet

**Synthetic messages and simulated responses only.** The known labels were assigned for these teaching scenarios. These records are not measured production results or predictions computed from the saved model.

Use this table or [records.csv](records.csv). Both contain the same records.

| Record | HTTP status | Synthetic SMS | Predicted label | Known true label |
| --- | ---: | --- | --- | --- |
| sms-01 | 200 | URGENT! Claim your free prize now! | ham | spam |
| sms-02 | 200 | Can we meet at five today? | ham | ham |
| sms-03 | 200 | WIN a free gift! Claim your reward today! | spam | spam |
| sms-04 | 200 | Your appointment is confirmed for Monday. | spam | ham |
| sms-05 | 200 | Please bring the notebook to class. | ham | ham |
| sms-06 | 200 | Exclusive offer! Reply now to claim a free prize. | spam | spam |

## Count outcomes

Count each record once. Find its row using the known label and its column using the predicted label. `sms-01` goes in the top-right cell. The diagonal cells hold correct predictions.

| Known label ↓ / Predicted label → | Spam | Ham |
| --- | --- | --- |
| **Spam** | ___ (spam caught) | ___ (spam missed) |
| **Ham** | ___ (legitimate SMS flagged) | ___ (legitimate SMS recognized) |

1. **HTTP success rate** = HTTP 200 responses ÷ total requests = ___ / 6 = ___%
2. **Prediction accuracy** = matching labels ÷ predictions with known labels = ___ / 6 ≈ ___%
3. If the spam label controls filtering, what might the recipient experience in each case?

   Spam missed, record ID and impact ________________________

   Legitimate SMS flagged, record ID and impact ________________________

## Imagine the known labels arrive tomorrow

Cover the known-label column. Use only the status and prediction columns for the first two questions.

1. **Predicted spam share** = spam predictions ÷ all predictions = ___ / 6 = ___%
2. Imagine all six messages had been classified correctly and still returned HTTP 200. How would the HTTP success rate and predicted spam share change?

   Answer ________________________________________________

3. Tomorrow a reviewer labels some messages. Name one quality measure you can calculate on that sample and the fields you need to pair each prediction with its reviewed label.

   Measure and fields ________________________________________________

<details>
<summary>Check your answers</summary>

Each block represents one of the six records.

| Metric | Six records | Rate |
| --- | --- | ---: |
| HTTP success | `■■■■■■` | 6/6 = 100% |
| Prediction accuracy | `■■■■□□` | 4/6 ≈ 67% |

The grid reads **2 caught, 1 missed** in the spam row and **1 flagged, 2 recognized** in the ham row. `sms-01` could let spam reach the inbox. `sms-04` could hide a legitimate appointment confirmation.

The predicted spam share is **3/6 = 50%**. The two batches would both show 100% HTTP success and 50% predicted spam. In the supplied batch, one mistake in each direction keeps the overall spam count the same as in the hypothetical batch.

For example, calculate accuracy on the reviewed sample. Use `record_id` to pair each `predicted_label` with its reviewed `true_label`, then divide the number of matches by the number of reviewed predictions.

</details>

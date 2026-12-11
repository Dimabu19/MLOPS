"""Score a labeled SMS batch against the live API and report its input drift."""
import argparse
import hashlib
import io
import json
import sys
from pathlib import Path
from tempfile import mkdtemp

import pandas as pd
from sklearn.metrics import confusion_matrix, precision_score, recall_score

SESSION = Path(__file__).resolve().parents[1]
DRIFT = SESSION / "references" / "drift"
sys.path[:0] = [str(SESSION / "scripts"), str(DRIFT)]
from monitoring import load_features, make_report, summarize
from smoke import request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("api_url", help="Base URL of the deployed classifier")
    parser.add_argument("batch", type=Path, help="CSV with record_id,message,label columns")
    parser.add_argument("--version", help="Require this live model version before sending messages")
    args = parser.parse_args()

    batch = args.batch.read_bytes()
    records = pd.read_csv(io.BytesIO(batch), dtype=str, keep_default_na=False)
    labels = ["ham", "spam"]
    if list(records.columns) != ["record_id", "message", "label"] or records.empty:
        parser.error("Expected a nonempty CSV with record_id,message,label columns.")
    present_labels = set(records.label)
    if not present_labels.issubset(labels):
        parser.error("Each label must be ham or spam.")
    record_ids = records.record_id.str.strip()
    if record_ids.eq("").any() or record_ids.duplicated().any():
        parser.error("Every message needs a unique nonempty ID.")
    if not records.message.str.strip().str.len().between(1, 2048).all():
        parser.error("Every message must contain 1 to 2048 characters.")

    status, release = request(args.api_url, "/version")
    if status != 200:
        raise SystemExit(f"Could not read the live model version: HTTP {status}")
    if args.version and release.get("model_version") != args.version:
        live = release.get("model_version", "unknown")
        raise SystemExit(f"Expected live {args.version}, found {live}.")
    predictions = []
    for row in records.itertuples(index=False):
        status, response = request(args.api_url, "/predict", {"message": row.message})
        if status != 200 or response.get("label") not in labels:
            raise SystemExit(f"Prediction failed for {row.record_id}: HTTP {status}")
        predictions.append(response["label"])
    if request(args.api_url, "/version") != (200, release):
        raise SystemExit("The serving model changed during scoring. Run the batch again after rollout.")

    work = SESSION / ".work"
    work.mkdir(exist_ok=True)
    out = Path(mkdtemp(prefix="batch-review-", dir=work))
    records.assign(prediction=predictions).to_csv(out / "predictions.csv", index=False)
    inputs = out / "inputs.csv"
    records[["record_id", "message"]].to_csv(inputs, index=False)
    metrics = {
        "release": release,
        "batch_sha256": hashlib.sha256(batch).hexdigest(),
        "messages": len(records),
        "matrix_label_order": labels,
        "confusion_matrix": confusion_matrix(records.label, predictions, labels=labels).tolist(),
        "spam_precision": (
            precision_score(records.label, predictions, pos_label="spam", zero_division=0)
            if present_labels == {"ham", "spam"} else None
        ),
        "spam_recall": (
            recall_score(records.label, predictions, pos_label="spam", zero_division=0)
            if "spam" in present_labels else None
        ),
    }
    result = json.dumps(metrics, indent=2)
    (out / "quality.json").write_text(result + "\n", encoding="utf-8")
    print(result)
    print("Batch results:", out, flush=True)

    reference = load_features(DRIFT / "data" / "reference_sms.csv")
    current = load_features(inputs)
    report = out / "monitoring_report.html"
    make_report(reference, current).save_html(str(report))
    print("Reference:", summarize(reference))
    print("Current:", summarize(current))
    print("Open", report)


if __name__ == "__main__":
    main()

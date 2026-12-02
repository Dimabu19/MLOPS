"""Complete two rates. Run python starter.py [--with-labels]."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_rows(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def summarize(rows):
    request_count = len(rows)
    error_count = sum(int(row["http_status"]) >= 400 for row in rows)
    predictions = [row["predicted_label"] for row in rows if row["predicted_label"]]
    prediction_count = len(predictions)
    spam_count = predictions.count("spam")
    # TODO 1: use error_count and request_count.
    error_rate = None
    # TODO 2: use spam_count and prediction_count.
    spam_rate = None
    return {
        "Requests": request_count,
        "HTTP errors (%)": error_rate,
        "Predicted spam (%)": spam_rate,
        "Mean latency (ms)": sum(float(row["latency_ms"]) for row in rows) / request_count,
        "Mean message length (characters)": sum(int(row["message_length"]) for row in rows) / request_count,
    }


def evaluate(rows, labels):
    """Evaluate labelled predictions only; never infer truth from an input feature."""
    truth = {row["record_id"]: row["true_label"] for row in labels}
    labelled = [row for row in rows if row["record_id"] in truth and row["predicted_label"]]
    tp = sum(row["predicted_label"] == "spam" and truth[row["record_id"]] == "spam" for row in labelled)
    fp = sum(row["predicted_label"] == "spam" and truth[row["record_id"]] == "ham" for row in labelled)
    fn = sum(row["predicted_label"] == "ham" and truth[row["record_id"]] == "spam" for row in labelled)
    tn = sum(row["predicted_label"] == "ham" and truth[row["record_id"]] == "ham" for row in labelled)
    return {
        "Labelled predictions": len(labelled), "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "Spam precision (%)": 100 * tp / (tp + fp) if tp + fp else None,
        "Spam recall (%)": 100 * tp / (tp + fn) if tp + fn else None,
    }


def show(values, missing="TODO"):
    for key, value in values.items():
        print(f"{key}: {missing if value is None else f'{value:.1f}'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-labels", action="store_true")
    args = parser.parse_args()
    rows = read_rows("metadata.csv")
    print("SYNTHETIC LOG — no message bodies; no model is run.")
    show(summarize(rows))
    if args.with_labels:
        print("\nSEPARATE LABELLED SAMPLE — quality on these records only.")
        show(evaluate(rows, read_rows("labels.csv")), missing="undefined (zero denominator)")
    else:
        print("Quality: unknown. Precision and recall require matching true labels.")


if __name__ == "__main__":
    main()

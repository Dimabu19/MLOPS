"""Rebuild Session 8 candidate models locally. No release is promoted by this script."""
import argparse
import hashlib
import importlib.util
import json
import sys
from importlib.metadata import version
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import clone

SESSION = Path(__file__).resolve().parents[1]
WORK = SESSION / ".work"
DATA = SESSION / "references/sms/SMSSpamCollection"
TRAINING_REFERENCE = SESSION / "references/training/session4_train.py"
DATA_SHA = "7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d"

# Load the original training helpers bundled with this lab for reproducibility.
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("session4_training", TRAINING_REFERENCE)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_corpus():
    if sha(DATA) != DATA_SHA:
        raise ValueError("Session 2 corpus differs from the reviewed dataset")
    rows = {}
    counts = {"ham": 0, "spam": 0}
    # Split physical lines only. Some historical messages contain non-ASCII spaces.
    for line in DATA.read_text(encoding="utf-8").split("\n"):
        if not line:
            continue
        label, text = line.split("\t", 1)
        label, text = label.strip().lower(), text.strip()
        if label not in counts or not text:
            raise ValueError("Unknown label or empty message")
        counts[label] += 1
        key = " ".join(text.casefold().split())
        if key in rows and rows[key][1] != label:
            raise ValueError("Duplicate text has conflicting labels")
        rows.setdefault(key, (text, label))
    frame = pd.DataFrame(rows.values(), columns=["text", "label"])
    return frame, counts


def log_run(tracker, name, model, metrics):
    if tracker:
        with tracker.start_run(run_name=name):
            tracker.log_params({"alpha": model.named_steps["classifier"].alpha,
                                "split_seed": previous.RANDOM_SEED, "dataset_sha256": DATA_SHA})
            tracker.log_metrics({key: metrics[key] for key in ("spam_precision", "spam_recall")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mlflow", action="store_true", help="Log candidates to a local SQLite experiment")
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    tracker = None
    if args.mlflow:
        import mlflow as tracker
        tracker.set_tracking_uri("sqlite:///" + str(WORK / "mlflow.db"))
        tracker.set_experiment("session8_sms")

    frame, counts = load_corpus()
    train, valid = previous.split_data(frame)
    baseline = previous.fit_model(train)
    candidates = []
    for alpha in (1.0, 0.5, 0.1):
        model = baseline
        if alpha != 1.0:
            model = clone(baseline).set_params(classifier__alpha=alpha)
            model.fit(train.text, train.label)
        metrics = previous.evaluate(model, valid)
        candidates.append((model, metrics))
        log_run(tracker, f"alpha-{alpha}", model, metrics)
    # Preserve baseline v1. Select v2 among challengers meeting the precision floor.
    challengers = [c for c in candidates[1:] if c[1]["spam_precision"] >= previous.MIN_SPAM_PRECISION]
    if not challengers:
        raise ValueError("No challenger passed the classroom precision floor")
    winner = max(challengers, key=lambda c: (c[1]["spam_recall"], c[1]["spam_precision"]))
    releases = []
    for name, (model, metrics) in zip(("v1", "v2"), (candidates[0], winner)):
        previous.quality_gate(metrics)
        folder = WORK / name
        folder.mkdir(exist_ok=True)
        path = folder / "model.joblib"
        joblib.dump(model, path, compress=3, protocol=4)
        manifest = {
            "model_version": name, "model_sha256": sha(path), "dataset_sha256": DATA_SHA,
            "dataset_source": DATA.relative_to(SESSION.parent).as_posix(),
            "training_source_sha256": sha(Path(__file__)),
            "session4_training_sha256": sha(TRAINING_REFERENCE),
            "alpha": model.named_steps["classifier"].alpha, "validation": metrics,
            "raw_label_counts": counts, "unique_rows": len(frame),
            "split": {"train": len(train), "validation": len(valid),
                      "held_out_untouched": len(frame) - len(train) - len(valid)},
            "libraries": {p: version(p) for p in ("scikit-learn", "scipy", "numpy", "pandas", "joblib")},
        }
        write_json(folder / "manifest.json", manifest)
        releases.append({"model_version": name, "alpha": manifest["alpha"], "model_sha256": sha(path)})
    summary = {"raw_rows": sum(counts.values()), "unique_rows": len(frame),
               "candidates": [{"alpha": m.named_steps["classifier"].alpha,
                               "precision": s["spam_precision"], "recall": s["spam_recall"]}
                              for m, s in candidates],
               "selection": "Baseline v1; v2 maximizes validation spam recall among challengers with spam precision >= 0.90. Ties use precision, then training order.",
               "releases": releases}
    write_json(WORK / "comparison.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

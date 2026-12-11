"""Rehearse continuous training on dated English SMS phishing reports."""
import argparse
import json
import re
import sys
from pathlib import Path
from tempfile import mkdtemp

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

SESSION = Path(__file__).resolve().parents[1]
WORK = SESSION / ".work" / "ct"
IMC_REVISION = "a6175560b57387199871e51fbef6bc523d2516b4"
IMC_SHA256 = "1bbd1e9e82c3ea023112207b80da268a5c4a07d2353c2b0898360ab037fa9a64"
IMC_SOURCE = (
    "https://github.com/reportsmishing/Smishing-Dataset-IMC25/"
    f"blob/{IMC_REVISION}/dataset/final_dataset_output.csv"
)
CATEGORIES = ("banking", "delivery", "government", "telecom")
MIN_RECALL = 0.80
MIN_PRECISION = 0.90
LABELS = ["ham", "spam"]

sys.path.insert(0, str(SESSION / "scripts"))
from train import DATA_SHA, load_corpus, previous, sha, write_json


def clean_text(text):
    text = re.sub(r"(?i)(?:https?://|www\.)\S+|\S+@\S+", " ", text)
    text = re.sub(r"(?i)\b(?:[\w-]+\.)+(?:com|net|org|co|gov|info|top|xyz)\b\S*", " ", text)
    text = re.sub(r"(?i)[<\[](?:url|number|phone_number|email_address|redacted)[>\]]", " ", text)
    return " ".join(re.sub(r"\d+", " ", text).split())


def template_key(text):
    return " ".join(re.findall(r"[a-z]+", text.casefold()))


def modern_messages(path, legacy):
    if sha(path) != IMC_SHA256:
        raise ValueError("The IMC dataset checksum differs from the pinned release.")
    data = pd.read_csv(path, dtype=str, keep_default_na=False, usecols=["time", "language", "text", "scam_type"])
    years = data["time"].str.extract(r"(?<!\d)(202[0-4])(?!\d)", expand=False)
    selected = data.loc[
        years.notna() & data["language"].eq("English") & data["scam_type"].isin(CATEGORIES),
        ["text", "scam_type"],
    ].assign(year=years)
    selected["text"] = selected["text"].map(clean_text)
    selected["template"] = selected["text"].map(template_key)
    legacy_templates = set(legacy["text"].map(template_key))
    selected = selected.loc[
        selected["template"].str.split().str.len().ge(3)
        & ~selected["template"].isin(legacy_templates)
    ]
    # Keep a template in its latest observed year so older copies cannot enter training.
    selected = selected.sort_values(["year", "template", "text", "scam_type"])
    return selected.drop_duplicates("template", keep="last").assign(label="spam")


def score(model, data):
    predictions = model.predict(data["text"])
    return {
        "messages": len(data),
        "confusion_matrix": confusion_matrix(data["label"], predictions, labels=LABELS).tolist(),
        "spam_precision": float(precision_score(data["label"], predictions, pos_label="spam", zero_division=0)),
        "spam_recall": float(recall_score(data["label"], predictions, pos_label="spam", zero_division=0)),
    }


def recall_by_category(model, data, predictions=None):
    if predictions is None:
        predictions = model.predict(data["text"])
    frame = data.assign(caught=predictions == "spam")
    return {
        category: {"messages": len(rows), "caught": int(rows["caught"].sum())}
        for category, rows in frame.groupby("scam_type")
    }


def approved_model(release):
    bundle = SESSION / "app" / "approved" / release
    manifest = json.loads((bundle / "manifest.json").read_text())
    model = bundle / "model.joblib"
    if sha(model) != manifest["model_sha256"]:
        raise ValueError(f"{release} failed the approved model checksum.")
    return joblib.load(model)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=WORK / "imc25.csv")
    parser.add_argument("--export-delivery", type=Path, help="Export the fixed delivery holdout for API scoring")
    args = parser.parse_args()

    legacy, _ = load_corpus()
    legacy_train, _ = previous.split_data(legacy)
    _, legacy_test = train_test_split(
        legacy, test_size=0.15, random_state=previous.RANDOM_SEED, stratify=legacy["label"]
    )
    # Refit on the original training rows only. Keep the old test rows untouched.
    legacy_train = legacy_train.assign(text=legacy_train["text"].map(clean_text))
    legacy_train = legacy_train.loc[legacy_train["text"].ne("")]
    legacy_test = legacy_test.assign(text=legacy_test["text"].map(clean_text))
    training_templates = set(legacy_train["text"].map(template_key))
    legacy_test = legacy_test.loc[
        legacy_test["text"].ne("") & ~legacy_test["text"].map(template_key).isin(training_templates)
    ]
    legacy = legacy.assign(text=legacy["text"].map(clean_text))
    recent = modern_messages(args.data, legacy)
    update = recent.loc[recent["year"] <= "2022"]
    later = recent.loc[recent["year"] >= "2023"]
    trigger, holdout = train_test_split(
        later, test_size=0.50, random_state=previous.RANDOM_SEED, stratify=later["scam_type"]
    )
    if args.export_delivery:
        delivery = holdout.loc[holdout["scam_type"].eq("delivery")].sort_values("template")
        batch = delivery.rename(columns={"text": "message"})[["message", "label"]].copy()
        batch["message"] = batch["message"].str.replace(r"@[\w.-]*", " ", regex=True).str.split().str.join(" ")
        batch.insert(0, "record_id", [f"delivery-{i:02d}" for i in range(1, len(batch) + 1)])
        args.export_delivery.parent.mkdir(parents=True, exist_ok=True)
        batch.to_csv(args.export_delivery, index=False)
        print(f"Exported {len(batch)} held-out delivery messages to {args.export_delivery}")
        return
    combined_test = pd.concat([legacy_test, holdout], ignore_index=True)
    models = {name: approved_model(name) for name in ("v1", "v2")}

    WORK.mkdir(parents=True, exist_ok=True)
    out = Path(mkdtemp(prefix="run-", dir=WORK))
    report = {
        "source": {"dataset": IMC_SOURCE, "sha256": IMC_SHA256, "license": "CC BY 4.0"},
        "classes": LABELS,
        "minimum_recent_recall": MIN_RECALL,
        "minimum_combined_precision": MIN_PRECISION,
        "counts": {
            "legacy_train": len(legacy_train),
            "legacy_holdout": len(legacy_test),
            "recent_train": len(update),
            "recent_gate": len(trigger),
            "recent_holdout": len(holdout),
        },
        "trigger": {
            name: recall_by_category(model, trigger)
            for name, model in models.items()
        },
    }
    for name in models:
        caught = sum(group["caught"] for group in report["trigger"][name].values())
        print(f"{name} recent gate: caught {caught}/{len(trigger)} ({caught / len(trigger):.1%})")
    report["retraining_triggered"] = (
        sum(group["caught"] for group in report["trigger"]["v2"].values()) / len(trigger) < MIN_RECALL
    )
    if not report["retraining_triggered"]:
        write_json(out / "comparison.json", report)
        print(f"v2 passed the recent recall gate. Results: {out}")
        return

    training = pd.concat([legacy_train, update[["text", "label"]]], ignore_index=True)
    training.to_csv(out / "training.csv", index=False)
    candidate = clone(models["v2"]).fit(training["text"], training["label"])
    models["v3"] = candidate
    report["promotion_holdout"] = {}
    for name, model in models.items():
        recent_predictions = model.predict(holdout["text"])
        report["promotion_holdout"][name] = {
            "recent_spam_recall": float((recent_predictions == "spam").mean()),
            "recent_by_category": recall_by_category(model, holdout, recent_predictions),
            "legacy": score(model, legacy_test),
            "combined": score(model, combined_test),
        }
    result = report["promotion_holdout"]["v3"]
    report["promotion_passed"] = (
        result["recent_spam_recall"] >= MIN_RECALL
        and result["combined"]["spam_precision"] >= MIN_PRECISION
    )
    dataset_sha256 = sha(out / "training.csv")
    report["training_dataset_sha256"] = dataset_sha256
    write_json(out / "comparison.json", report)
    if report["promotion_passed"]:
        bundle = out / "v3"
        bundle.mkdir()
        model_path = bundle / "model.joblib"
        joblib.dump(candidate, model_path, compress=3, protocol=4)
        write_json(bundle / "manifest.json", {
            "model_version": "v3",
            "model_sha256": sha(model_path),
            "dataset_sha256": dataset_sha256,
            "dataset_source": report["source"],
            "legacy_dataset_sha256": DATA_SHA,
            "promotion_holdout": result,
            "promotion_passed": True,
        })
    print(f"Promotion gate {'passed' if report['promotion_passed'] else 'failed'}. Results: {out}")


if __name__ == "__main__":
    main()

"""Replay real course records offline with the Python standard library."""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path

SESSION = Path(__file__).resolve().parents[1]
COURSE = SESSION.parent


def dataset():
    path = COURSE / "session2/dataset/SMSSpamCollection"
    rows = path.read_text(encoding="utf-8").splitlines()
    labels = collections.Counter(row.split("\t", 1)[0] for row in rows)
    print("Session 2 · stored UTF-8 corpus, before training preparation")
    print(f"rows={len(rows)}, ham={labels['ham']}, spam={labels['spam']}")
    print("source SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())


def ci():
    history = json.loads((SESSION / "evidence/prior-ci.json").read_text())
    print(f"Hosted history · {history['repository']} · {history['workflow']}")
    for run in history["runs"]:
        print(f"#{run['run_number']} {run['head_sha'][:12]} {run['conclusion']}")
        for job in run.get("job_steps", []):
            for step in job["steps"]:
                if step["name"] in {"Run API tests", "Build Docker image"}:
                    print(f"  {step['name']}: {step['conclusion']}")
    print("Each result belongs to the revision shown above.")


def drift():
    base = COURSE / "session7/lab4"
    print("Session 7 · synthetic monitoring windows")
    for name in ["reference", "current"]:
        with (base / "data" / f"{name}_sms.csv").open(encoding="utf-8", newline="") as handle:
            texts = [row["message"] for row in csv.DictReader(handle)]
        flagged = sum(any(mark in msg.lower() for mark in ("http://", "https://", "www."))
                      for msg in texts)
        mean_chars = sum(map(len, texts)) / len(texts)
        print(f"{name}: n={len(texts)}, mean chars={mean_chars:.1f}, "
              f"URL-like={flagged}/{len(texts)} ({flagged / len(texts):.0%})")
    print("The windows supply no true labels. Prediction quality is unknown.")
    print("Saved Evidently report: session7/lab4/output/monitoring_report.html")


def main():
    sections = {"dataset": dataset, "ci": ci, "drift": drift}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=[*sections, "all"], nargs="?", default="all")
    section = parser.parse_args().section
    for name, display in sections.items():
        if section in (name, "all"):
            display()


if __name__ == "__main__":
    main()

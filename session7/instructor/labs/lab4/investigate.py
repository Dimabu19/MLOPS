"""Complete three checks and test an alert threshold.

Run: python investigate.py --threshold-pp 60
"""
import argparse
import json
from pathlib import Path
from monitoring import load_features

ROOT = Path(__file__).resolve().parent


def investigate(reference, current, threshold_pp=60):
    reference_share = float(100 * reference["has_url"].eq("yes").mean())
    current_share = float(100 * current["has_url"].eq("yes").mean())
    # TODO 1: current minus reference, in percentage points.
    change_pp = None
    # TODO 2: compare complete length distributions, not just their means.
    # Hint: value_counts().sort_index().equals(other_counts)
    reference_lengths = reference["message_length"].value_counts().sort_index()
    current_lengths = current["message_length"].value_counts().sort_index()
    same_length_distribution = None
    # TODO 3: alert on an increase AT LEAST threshold_pp (inclusive >=).
    alert = None
    return {
        "reference_messages": len(reference), "current_messages": len(current),
        "reference_url_pct": reference_share, "current_url_pct": current_share,
        "change_pp": change_pp, "same_length_distribution": same_length_distribution,
        "threshold_pp": threshold_pp, "alert": alert,
        "quality": "Unknown: no matching predictions and reliable labels.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold-pp", type=float, default=60)
    args = parser.parse_args()
    if not 0 <= args.threshold_pp <= 100:
        parser.error("--threshold-pp must be between 0 and 100.")
    reference = load_features(ROOT / "data/reference_sms.csv")
    current = load_features(ROOT / "data/current_sms.csv")
    result = investigate(reference, current, args.threshold_pp)
    print(json.dumps(result, indent=2))
    if any(result[key] is None for key in ("change_pp", "same_length_distribution", "alert")):
        print("TODO: complete the three checks. null is not False. No result file was written.")
    else:
        output = ROOT / "output/investigation.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print("Saved:", output)
        print("This classroom threshold is an investigation rule, not a quality score.")


if __name__ == "__main__":
    main()

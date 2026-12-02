"""Complete two rates; optionally run a feature-only experiment.

Run: python exercise.py [--experiment]
"""
import argparse
from pathlib import Path
from monitoring import load_features, make_report, export_report

ROOT = Path(__file__).resolve().parent


def compare_url_share(reference, current):
    reference_share = 100 * reference["has_url"].eq("yes").mean()
    # TODO 1: current URL-like percentage, using the same rule as reference.
    current_share = None
    # TODO 2: current minus reference, in percentage points.
    change_pp = None
    return {"reference_url_pct": reference_share, "current_url_pct": current_share,
            "change_pp": change_pp}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", action="store_true")
    args = parser.parse_args()
    reference = load_features(ROOT / "data/reference_sms.csv")
    current = load_features(ROOT / "data/current_sms.csv")
    for key, value in compare_url_share(reference, current).items():
        print(f"{key}: {value if value is not None else 'TODO'}")
    if args.experiment:
        # A deliberate feature edit, not a new sample or classifier evaluation.
        experiment = current.copy()
        experiment["has_url"] = "no"
        result = make_report(reference, experiment)
        path = export_report(
            result, reference, experiment, ROOT / "output/experiment",
            context_note="FEATURE-ONLY EXPERIMENT: current has_url forced to no; lengths unchanged. This is not the original CSV feature summary.",
        )
        print("FEATURE-ONLY EXPERIMENT: all current has_url values set to no.")
        print("Messages and baseline report were not edited. Lengths stay the same.")
        print("Open:", path)
        print("This experiment provides no evidence about model quality.")


if __name__ == "__main__":
    main()

"""Generate an Evidently report from the bundled synthetic SMS windows."""
import sys
from pathlib import Path

SESSION = Path(__file__).resolve().parents[1]
LAB = SESSION / "references/drift"
sys.dont_write_bytecode = True
sys.path.insert(0, str(LAB))
from monitoring import export_report, load_features, make_report, summarize


def main():
    reference, current = [load_features(LAB / "data" / f"{name}_sms.csv")
                          for name in ("reference", "current")]
    report = make_report(reference, current)
    output = export_report(report, reference, current, SESSION / ".work/drift")
    print("Reference features:", summarize(reference))
    print("Current features:", summarize(current))
    print("Open", output)
    print("These synthetic batches have no labels or predictions. Quality requires a labeled review.")


if __name__ == "__main__":
    main()

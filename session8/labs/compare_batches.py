"""Render a visual table from two runs of the same labeled SMS batch."""
import argparse
import csv
import json
from html import escape
from pathlib import Path


def read_run(folder):
    metadata = json.loads((folder / "quality.json").read_text(encoding="utf-8"))
    with (folder / "predictions.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    messages = {row["record_id"]: row for row in rows}
    if not rows or len(messages) != len(rows):
        raise SystemExit(f"{folder}: expected unique message IDs and at least one prediction.")
    return metadata, messages


def prediction_cell(prediction, label):
    if prediction == label:
        return f'<td class="correct">{escape(prediction)}</td>'
    outcome = "missed" if label == "spam" else "false alarm"
    return f'<td class="error">{escape(prediction)} <span>· {outcome}</span></td>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="Results directory for the first release")
    parser.add_argument("after", type=Path, help="Results directory for the second release")
    args = parser.parse_args()

    before, baseline = read_run(args.before)
    after, candidate = read_run(args.after)
    batch_before, batch_after = before.get("batch_sha256"), after.get("batch_sha256")
    if batch_before and batch_after and batch_before != batch_after:
        raise SystemExit("The batch checksums differ. Compare runs of the same CSV.")
    if baseline.keys() != candidate.keys():
        raise SystemExit("The runs contain different message IDs.")

    rows = []
    spam_count = caught_before = caught_after = 0
    for record_id, prior in baseline.items():
        current = candidate[record_id]
        label = prior["label"]
        if (prior["message"], label) != (current["message"], current["label"]):
            raise SystemExit(f"The message or known label changed for {record_id}.")
        if label == "spam":
            spam_count += 1
            caught_before += prior["prediction"] == label
            caught_after += current["prediction"] == label
        rows.append(
            f'<tr><th scope="row">{escape(record_id)}</th><td>{escape(label)}</td>'
            f'{prediction_cell(prior["prediction"], label)}'
            f'{prediction_cell(current["prediction"], label)}</tr>'
        )

    first = escape(before["release"]["model_version"])
    second = escape(after["release"]["model_version"])
    table_rows = "\n".join(rows)
    report = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Live SMS batch comparison</title>
  <style>
    body {{ font: 17px/1.5 system-ui, sans-serif; color: #20272b; background: #fafbf9; margin: 0; }}
    main {{ max-width: 850px; margin: 32px auto; padding: 0 20px 32px; }}
    h1 {{ margin: 0; font-size: 32px; }}
    p {{ margin: 8px 0 16px; }}
    .summary {{ background: #eaf4ec; border-left: 4px solid #196b24; padding: 12px; }}
    table {{ border-collapse: collapse; width: 100%; background: white; }}
    th, td {{ text-align: left; padding: 7px 12px; border-bottom: 1px solid #dbe1dd; }}
    thead {{ background: #eff3f0; }}
    .correct {{ color: #196329; font-weight: 600; }}
    .error {{ color: #9c2e1e; font-weight: 600; }}
    td span {{ font-weight: 400; }}
  </style>
</head>
<body>
  <main>
    <h1>Live SMS batch comparison</h1>
    <p>The same {len(rows)} labeled messages were sent to both releases.</p>
    <p class="summary"><strong>Spam caught</strong>
      {first} {caught_before}/{spam_count} · {second} {caught_after}/{spam_count}
    </p>
    <table aria-label="Known labels and live predictions">
      <thead><tr>
        <th scope="col">Message</th><th scope="col">Known label</th>
        <th scope="col">{first} prediction</th><th scope="col">{second} prediction</th>
      </tr></thead>
      <tbody>
        {table_rows}
      </tbody>
    </table>
  </main>
</body>
</html>
"""
    output = args.after / "comparison.html"
    output.write_text(report, encoding="utf-8")
    print(f"Spam caught: {first} {caught_before}/{spam_count}, {second} {caught_after}/{spam_count}")
    print("Open", output.resolve())


if __name__ == "__main__":
    main()

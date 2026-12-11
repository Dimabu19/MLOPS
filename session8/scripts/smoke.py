"""Check the exact classroom release using only synthetic SMS over HTTP."""
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SESSION = Path(__file__).resolve().parents[1]
HAM = "Can we meet in the classroom at five today?"
SPAM = "Congratulations! Claim your FREE cash prize now! Text WIN to collect your cash reward now."


def request(base, route, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(base.rstrip("/") + route, data=data, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=10) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def check(ok, message):
    if not ok:
        raise SystemExit("Smoke check failed: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--version", choices=("v1", "v2", "v3"), required=True)
    parser.add_argument("--source-revision", help="Verify the image build revision as well")
    args = parser.parse_args()
    trusted = json.loads((SESSION / "app/approved" / args.version / "manifest.json").read_text())
    check(request(args.url, "/health") == (200, {"status": "ok"}), "health")
    status, running = request(args.url, "/version")
    check(status == 200 and all(running.get(k) == trusted[k] for k in
          ("model_version", "model_sha256", "dataset_sha256")), "release identity")
    if args.source_revision:
        check(running.get("source_revision") == args.source_revision, "image source revision")
    print(f"health=200 version={running['model_version']} model_sha256={running['model_sha256']} source={running['source_revision']}")
    for message, expected in [(HAM, "ham"), (SPAM, "spam")]:
        check(request(args.url, "/predict", {"message": message}) == (200, {"label": expected}),
              "synthetic " + expected)
        print(f"synthetic {expected}=200 label={expected}")
    status, _ = request(args.url, "/predict", {"message": " "})
    check(status == 422, "empty message rejection")
    print("blank message=422")


if __name__ == "__main__":
    main()

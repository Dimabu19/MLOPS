"""Stage a previously reviewed classroom release for test and image build."""
import argparse
import fcntl
import hashlib
import json
import os
import tempfile
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("v1", "v2", "v3"))
    args = parser.parse_args()
    source = APP / "approved" / args.version
    manifest_bytes = (source / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    data = (source / "model.joblib").read_bytes()
    if (manifest["model_version"] != args.version or
            hashlib.sha256(data).hexdigest() != manifest["model_sha256"]):
        raise SystemExit("Release receipt and trusted model do not match")
    if args.version == "v3" and manifest.get("promotion_passed") is not True:
        raise SystemExit("The v3 receipt must record a passed promotion gate")
    bundle = APP / "bundle"
    bundle.mkdir(exist_ok=True)
    with (bundle / ".stage.lock").open("a") as lock, tempfile.TemporaryDirectory(dir=bundle) as temp:
        fcntl.flock(lock, fcntl.LOCK_EX)
        # Replace each complete file; readers also verify the pair before loading.
        tmp = Path(temp)
        (tmp / "model.joblib").write_bytes(data)
        (tmp / "manifest.json").write_bytes(manifest_bytes)
        for name in ("model.joblib", "manifest.json"):
            os.replace(tmp / name, bundle / name)
    print(f"Staged {args.version}: {manifest['model_sha256']}")


if __name__ == "__main__":
    main()

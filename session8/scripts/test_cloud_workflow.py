"""Offline command-contract regressions. Fake AWS/Terraform executables never contact a service."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SESSION = Path(__file__).resolve().parents[1]
DIGEST = "sha256:" + "b" * 64


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.session = self.root / "session8"
        self.service = self.session / "terraform/service"
        self.service.mkdir(parents=True)
        scripts = self.session / "scripts"
        scripts.mkdir()
        for name in ("archive-artifacts.sh", "cloud-common.sh", "approve.py", "rollout.sh", "cleanup.sh"):
            shutil.copy(SESSION / "scripts" / name, scripts / name)
        shutil.copytree(SESSION / "app/approved/v1", self.session / "app/approved/v1")
        corpus = Path("session2/dataset/SMSSpamCollection")
        (self.root / corpus.parent).mkdir(parents=True)
        shutil.copy(SESSION.parent / corpus, self.root / corpus)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Classroom", "-c", "user.email=class@example.invalid",
                        "commit", "-qm", "local fixture"], cwd=self.root, check=True)
        binaries = self.root / "bin"
        binaries.mkdir()
        (binaries / "python").symlink_to(sys.executable)
        self.env = dict(os.environ, PATH=f"{binaries}:{os.environ['PATH']}", CALLS=str(self.root / "calls"))
        self.stub("terraform", """
printf 'terraform %s\\n' "$*" >> "$CALLS"
case "${!#}" in
  aws_account_id) echo 123456789012;;
  aws_region) echo us-east-1;;
  project) echo mlops-s8;;
  repository_name) echo mlops-s8/sms;;
  bucket_name) echo fixture-bucket;;
  api_url) echo http://fixture.invalid;;
esac
""")
        self.stub("aws", """
printf 'aws %s\\n' "$*" >> "$CALLS"
case "$1 $2" in
  'sts get-caller-identity') echo 123456789012;;
  's3api get-bucket-versioning') echo Enabled;;
  's3api put-object')
    if [[ "$*" == *receipt.json* ]]; then
      while [[ "$1" != '--body' ]]; do shift; done
      cp "$2" receipt-copy.json
    fi
    echo "fixture-version-$(wc -l < "$CALLS")";;
  'ecs describe-clusters') echo;;
  'resourcegroupstaggingapi get-resources') echo 'class-vpc';;
  *) exit 9;;
esac
""")

    def stub(self, name, source):
        exe = self.root / "bin" / name
        exe.write_text("#!/usr/bin/env bash\nset -eu\n" + source)
        exe.chmod(0o755)

    def run_script(self, script, *args, answer=""):
        return subprocess.run(["bash", str(self.session / "scripts" / script), *args], cwd=self.root,
                              env=self.env, input=answer, text=True, capture_output=True)

    def test_archive_commits_version_receipt_last(self):
        result = self.run_script("archive-artifacts.sh", "v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads((self.root / "receipt-copy.json").read_text())
        self.assertEqual(receipt["image_tag"], "v1-" + receipt["source_revision"])
        versions = {receipt[name]["version_id"] for name in ("dataset", "model", "manifest")}
        self.assertEqual(len(versions), 3)
        calls = (self.root / "calls").read_text().splitlines()
        uploads = [line for line in calls if "s3api put-object" in line]
        self.assertEqual(len(uploads), 4)
        self.assertIn("receipt.json", uploads[-1])

    def test_rollout_changes_intent_only_after_confirmation(self):
        intent = self.service / "release.auto.tfvars.json"
        intent.write_text('{"image_digest":"old"}')
        stopped = self.run_script("rollout.sh", DIGEST, answer="decline\n")
        self.assertNotEqual(stopped.returncode, 0)
        self.assertEqual(json.loads(intent.read_text())["image_digest"], "old")
        self.assertNotIn(" apply ", (self.root / "calls").read_text())
        approved = self.run_script("rollout.sh", DIGEST, answer="deploy\n")
        self.assertEqual(approved.returncode, 0, approved.stderr)
        self.assertEqual(json.loads(intent.read_text())["image_digest"], DIGEST)
        self.assertIn("-var=image_digest=" + DIGEST, (self.root / "calls").read_text())

    def test_cleanup_stops_on_partial_service_without_state(self):
        result = self.run_script("cleanup.sh", answer="mlops-s8\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("class-vpc", result.stderr)
        self.assertNotIn(" destroy", (self.root / "calls").read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)

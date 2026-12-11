# Lab 2 · Verify a release and rollback

Track two approved SMS models through an upgrade and a rollback. Use the `/version` response to identify the release behind each prediction.

1. Stage the v1 bundle and run the FastAPI tests. Read one test for each of these behaviors: release identity, prediction, and invalid input.

   ```bash
   python3 session8/scripts/approve.py v1
   python3 -m pytest -q session8/app
   ```

2. Start the local HTTP exercise. It serves v1, replaces it with v2, and restores v1. At each step it checks `/health` and `/version`, sends two synthetic predictions, and sends a blank message.

   ```bash
   python3 session8/scripts/rehearse.py
   ```

   Record the release and model checksum at each step, the two predicted labels, and the blank request’s HTTP status. Verify that the restored model checksum matches the first response. For offline review, use the [HTTP transcript](../evidence/local-http.txt).

3. If Docker is available, test the image build and its HTTP behavior for each released bundle. Compare the local image IDs in the [saved build results](../evidence/docker.json) with the model checksums. Identify which object each identifier refers to.

   ```bash
   bash session8/scripts/check-image.sh v1
   bash session8/scripts/check-image.sh v2
   ```

Continue to [Lab 3](03-drift-review.md).

# Lab 1 · Select a model

Use validation metrics and a release manifest to explain how an SMS model was selected.

1. Count the examples and record the data checksum. Before splitting, training groups duplicate messages by normalized text and checks that they agree on the label.

   ```bash
   python3 session8/scripts/evidence.py dataset
   ```

2. Train three candidates and compare their validation spam precision and recall. The training code fits TF-IDF and the classifier on the training split. The test split is held out for future evaluation.

   ```bash
   mkdir -p session8/.work
   (cd session8/.work && python3 ../scripts/train.py --mlflow)
   python3 -m json.tool session8/.work/comparison.json
   ```

   Rank the challengers that reach the lab’s 0.90 precision floor by recall. Record the selected alpha and how its recall compares with the baseline. For offline review, use the [candidate comparison](../evidence/model-comparison.json) and the [MLflow runs](../evidence/mlflow-runs.json).

3. Inspect the [v1](../app/approved/v1/manifest.json) and [v2](../app/approved/v2/manifest.json) release manifests. Identify the dataset and model checksums for each release. The approved bundles are the inputs for Lab 2. Newly fitted candidates are written to `session8/.work/` for review.

Continue to [Lab 2](02-release-rollback.md).

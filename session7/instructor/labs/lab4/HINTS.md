# Optional hints

Try one hint at a time. No submission is required.

<details><summary>Hint 1 — Calculate before interpreting</summary>

In investigate.py, subtract reference_share from current_share. Both are percentages, so the difference is in percentage points. Check the denominator against the batch size.

</details>

<details><summary>Hint 2 — Compare distributions and a boundary</summary>

Use reference_lengths.equals(current_lengths), not just equality of means. The alert rule is change_pp >= threshold_pp. An increase exactly equal to the threshold should trigger it. Try 60, then 70.

</details>

<details><summary>Hint 3 — Separate evidence from policy</summary>

Open each feature row in the report. A changed threshold can change your alert while the data and Evidently report remain identical. Neither result measures quality without matching predictions and true labels.

</details>

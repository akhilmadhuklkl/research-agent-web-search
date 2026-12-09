# Evaluation dataset

`questions.json` contains the first representative question set for local evaluation. Each record has a stable ID, a broad category, a research question, and topics that a reviewer should look for in the resulting report.

The dataset is intentionally small and diverse. It is a starting point for measuring citation coverage, source quality, unsupported claims, conflicts, completion rate, duration, and cost. It is not an answer key: reviewers must judge claims against the cited sources.

Run-level baseline metrics can be computed with `evaluation.metrics.evaluate_artifact`. These automated checks cover source duplication, evidence-to-source coverage, conflicts, failures, and duration. Citation correctness and unsupported-claim judgments require human review against the cited pages.

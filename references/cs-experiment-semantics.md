# CS Experiment Semantics

Use this reference to convert result files into scientific evidence. Prefer explicit RQ folders and final/summary/topjournal outputs over raw logs when both exist.

## File Signals

- `RQ1`, `baseline`, `comparison`, `all_baselines`: main method comparison.
- `runtime`, `time`, `throughput`, `memory`, `speedup`, `scale`, `scalability`: efficiency and resource evidence.
- `ablation`, `component`, `without`, `w/o`, `variant`: mechanism or contribution evidence.
- `window`, `minsup`, `threshold`, `topk`, `parameter`, `sensitivity`: parameter robustness.
- `failure`, `atlas`, `ood`, `corruption`, `noise`, `missing`, `robustness`: failure or stress-test evidence.
- `ci`, `confidence`, `seed`, `bootstrap`, `significance`, `test`: uncertainty/statistical evidence.
- `case`, `example`, `trace`, `timeline`: qualitative or running-example evidence.

## Column Semantics

Identity columns:

- method: `method`, `algorithm`, `model`, `baseline`, `variant`, `approach`.
- dataset: `dataset`, `data`, `benchmark`, `domain`, `series`.
- condition: `group`, `protocol`, `scenario`, `condition`, `workstream`, `condition_type`.
- parameter: `k`, `n`, `t`, `window_size`, `minsup`, `minsup_pct`, `threshold`, `topk`, `support`, `event_count`, `true_lag`.

Higher-is-better metrics:

- `accuracy`, `precision`, `recall`, `f1`, `macro_f1`, `auc`, `auroc`, `auprc`, `success`, `coverage`, `recovery`, `validated_recovery_count`, `patterns`, `speedup`, `throughput`, `gain`, `hit_rate`.

Lower-is-better metrics:

- `runtime`, `time`, `avg_ms`, `sec`, `memory`, `mae`, `rmse`, `mse`, `shd`, `error`, `failure_rate`, `latency`, `overhead`.

Ambiguous metrics:

- Raw pattern counts, candidate counts, and retrieval counts can mean recall, search breadth, or false positives. Inspect column notes such as `count_interpretation`, `mapping_rule`, and `target_definition` before plotting.

## Evidence Priority

For a top-journal CS experiment figure, prioritize evidence in this order:

1. Main claim: method quality or objective metric versus strongest baselines.
2. Cost: runtime, memory, throughput, or scalability.
3. Mechanism: ablation/component contribution.
4. Robustness: sensitivity, failure atlas, OOD/noise/missing regimes.
5. Uncertainty: seeds, CI, bootstrap, or statistical tests.
6. Case study: one compact example only when it clarifies the algorithm.

## Missing Values

Do not silently drop missing values. Encode missing/timeout/unavailable baselines as light grey, open markers, or an explicit `N/A` annotation when the missingness affects interpretation.

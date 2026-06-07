# Panel Archetypes

Use these archetypes to turn many result files into a dense but coherent figure.

## Algorithm Evidence Suite

Use for papers where the core claim is a better algorithm.

- `a`: dataset/problem overview or compact experimental design schematic.
- `b`: main quality metric across methods and datasets, usually heatmap, grouped dot/bar, or lollipop ranking.
- `c`: runtime or speedup, usually log-scale bars/boxplots.
- `d`: memory or throughput, usually log-scale bars or scatter.
- `e`: ablation/component gains, usually paired bars, delta lollipops, or waterfall.
- `f`: robustness/sensitivity, usually small-multiple lines or heat-bubble matrix.

## Scalability And Resource Suite

Use when the claim centers on asymptotic behavior or practical efficiency.

- `a`: scale dimension and experimental setup.
- `b`: runtime versus scale on log y-axis.
- `c`: memory versus scale on log y-axis.
- `d`: speedup over baseline, often horizontal lollipop ranking.
- `e`: throughput under event/window/batch size.
- `f`: failure/timeout boundary or feasible region.

## Robustness And Failure Atlas

Use when experiments contain failure regions, OOD, noise, missingness, or instability.

- `a`: summary quality across conditions.
- `b`: failure-region heatmap.
- `c`: mitigation or recovery comparison.
- `d`: metric tradeoff scatter, such as F1 versus runtime.
- `e`: representative case or condition timeline.

## Time-Series/Model Evaluation Suite

Use for forecasting, classification, or temporal mining experiments.

- `a`: representative time-series or segmentation case.
- `b`: main error/quality metric across datasets.
- `c`: baseline/model comparison with uncertainty.
- `d`: ablation of modules.
- `e`: robustness to shift, missingness, or horizon.
- `f`: computational cost.

## Panel Selection Rules

- Keep 4-7 panels for the first draft.
- Use one dominant summary panel; do not make every panel equal size.
- If two panels use the same metric and same grouping, merge or drop one.
- Avoid more than one legend-heavy panel; prefer direct labels or a shared legend strip.
- Use panel letters only in the final composed figure, not inside standalone exports unless requested.

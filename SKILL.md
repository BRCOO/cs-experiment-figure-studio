---
name: cs-experiment-figure-studio
description: Create dense publication-style multi-panel figures from computer-science experiment result folders. Use when Codex needs to scan CS/AI/data-mining/time-series/pattern-mining experiment outputs such as CSV/TSV/XLSX/JSON/log files, infer research-question structure, identify metrics, baselines, datasets, ablations, robustness or parameter-sensitivity experiments, and generate or revise top-journal-style algorithm evaluation figures with source-data maps, editable SVG/PDF exports, and QA notes. Trigger on requests like CS experiment figures, algorithm comparison plots, RQ figures, ablation figures, runtime/memory/speedup plots, robustness/failure atlas, parameter sensitivity, dense multi-panel paper figures, and Chinese phrasings such as 计算机实验绘图, 算法实验组图, 多panel实验图, 顶刊实验图.
---

# CS Experiment Figure Studio

## Overview

Turn a computer-science experiment directory into a figure plan and a reproducible dense multi-panel paper figure. The default backend is Python/Matplotlib unless the user explicitly asks for R.

## Workflow

Follow this order for every request.

1. **Inventory the data**. Run `scripts/inventory_experiments.py` on the user-provided project or experiment folder unless the user already supplied a clean inventory. Prefer result-like folders (`results`, `experiments`, `experiments_out`, `artifacts/results`, `RQ*_Results`, `benchmark`, `reproducibility`) and skip generated dependency/cache folders.
2. **Infer experiment semantics**. Read `references/cs-experiment-semantics.md`, then classify files into baseline comparison, efficiency, ablation, parameter sensitivity, robustness/failure atlas, statistical confidence, case study, or data/model inventory.
3. **Plan the figure before plotting**. Run `scripts/plan_panels.py` on the inventory output. Then refine the generated panel plan against the requested paper claim. Drop panels that do not support a distinct claim.
4. **Choose a figure archetype**. Use `references/panel-archetypes.md`. Most CS experimental pages should be one of:
   - `algorithm evidence suite`: accuracy/quality + efficiency + ablation + robustness.
   - `scalability and resource suite`: scale/runtime/memory/speedup + sensitivity.
   - `robustness and failure atlas`: performance summary + failure matrix + mitigation/case panels.
   - `time-series/model evaluation suite`: forecast/error + ablation + model/baseline comparison.
5. **Apply publication style deliberately**. Read `references/style-system.md` before drawing. When the user asks for "Nature", "top journal", "advanced", or comments that a draft is not high-end enough, also read `references/nature-style-transfer.md` and revise the page-level hierarchy, not just colors.
6. **Render reproducibly**. Use `scripts/render_cs_figure.py` for the first draft when its supported recipes fit. Otherwise create a project-local script that follows the same panel-plan JSON schema and style rules.
7. **QA before delivery**. Read `references/qa-checklist.md`; verify labels, metric directions, log scales, missing values, source-data traceability, and SVG/PDF editability.

## Required Figure Contract

Before plotting, write a compact contract in the working notes:

- **Claim**: the one-sentence experimental conclusion the figure should defend.
- **Evidence chain**: each planned panel and the distinct evidence it contributes.
- **Data map**: source file for each panel and the columns used.
- **Metric direction**: which metrics are higher-is-better and lower-is-better.
- **Baselines**: primary method, comparator families, and any failed/missing baselines.
- **Export target**: single-column, double-column, or full-page figure; formats needed.

Do not treat all CSVs as equally important. Prefer files with explicit RQ names, summary/final/topjournal labels, or columns that combine methods, datasets, and metrics.

## Figure Style

- Use a dense but quiet journal style: white background, small bold lowercase panel labels, restrained color families, direct labels where possible, and no dashboard-like decorative cards.
- Use log scales for runtime, memory, or speedup when values span more than one order of magnitude.
- Use color consistently for methods across panels; reserve red/orange for warnings, failures, or degradation.
- Show missing/timeout/failure baselines explicitly instead of silently dropping them.
- Prefer one main summary panel plus smaller evidence panels over equal-sized subplots.
- For high-impact journal polish, use asymmetric page hierarchy: one dominant claim panel, one or two dense matrix/evidence panels, and compact mechanism or robustness panels. Avoid six equal dashboard tiles unless the evidence is genuinely parallel.
- Prefer direct labels or one shared legend strip. Do not repeat legends in multiple small panels.

## Script Quick Start

Create an inventory:

```bash
py scripts/inventory_experiments.py /path/to/experiment/root --output inventory.json
```

Plan candidate panels:

```bash
py scripts/plan_panels.py inventory.json --output panel_plan.json
```

Render a first draft when the plan contains supported panel recipes:

```bash
py scripts/render_cs_figure.py panel_plan.json --output figure_cs_experiment --formats svg,pdf,png
```

For ORN-Miner-style resource/scalability experiments with `RQ1_Results`, `RQ2_Results`, `RQ5_Results`, or `RQ7_Results`, use the dedicated recipe:

```bash
py scripts/plot_orn_resource_suite.py "path/to/experiment/root" --output orn_resource_suite --formats svg,pdf,png
```

## When To Ask The User

Ask one concise question only when the figure claim is ambiguous after inventory. Prefer asking which story to emphasize:

- accuracy/quality,
- efficiency/scalability,
- robustness/failure analysis,
- ablation/mechanism,
- or a balanced top-journal overview.

## References

- `references/cs-experiment-semantics.md`: column-name and file-name semantics for CS experiments.
- `references/panel-archetypes.md`: reusable multi-panel layouts and panel-type choices.
- `references/style-system.md`: Matplotlib publication styling, colors, dimensions, and export policy.
- `references/nature-style-transfer.md`: reusable high-end style transfer rules adapted from the local Nature/scientific figure skills.
- `references/qa-checklist.md`: final checks before delivery.
- `references/orn-resource-suite.md`: dedicated ORN/pattern-mining resource and scalability multi-panel recipe.

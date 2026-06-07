#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

METRIC_HINTS = {
    "quality": ["f1", "accuracy", "precision", "recall", "auc", "auroc", "recovery", "success"],
    "error": ["mae", "rmse", "mse", "shd", "error"],
    "runtime": ["runtime", "time_ms", "total_time", "elapsed_sec", "avg_ms", "avg_latency", "latency"],
    "memory": ["memory", "mem", "mb"],
    "speedup": ["speedup", "throughput"],
    "scale": ["event_count", "window_size", "batch_size", "n", "k", "minsup", "threshold", "topk"],
    "failure": ["failure", "gate_pass", "instability", "ood", "corruption"],
}

BAD_METRIC_NAMES = {"timestamp", "date", "datetime", "run_id", "status"}


def lower_columns(item):
    return {col.lower(): col for col in item.get("columns", []) if col}


def find_columns(item, hints):
    lower = lower_columns(item)
    found = []
    for key, original in lower.items():
        if key in BAD_METRIC_NAMES or key.endswith("_id"):
            continue
        if any(hint in key for hint in hints):
            found.append(original)
    return found


def has_identity(item, names):
    lower = lower_columns(item)
    return [lower[name] for name in names if name in lower]


def score_item(item, semantic, metric_group):
    labels = item.get("semantic_labels", [])
    columns = lower_columns(item)
    score = 0
    if semantic in labels:
        score += 4
    metric_cols = find_columns(item, METRIC_HINTS[metric_group])
    if metric_cols:
        score += 3
    else:
        return -999
    if has_identity(item, ["algorithm", "method", "model"]):
        score += 2
    if has_identity(item, ["dataset", "group", "protocol"]):
        score += 1
    name = item.get("relative_path", "").lower()
    if any(token in name for token in ["plot_data", "plot_", "summary", "topjournal", "recommended"]):
        score += 4
    if any(token in name for token in ["final", "all_results"]):
        score += 2
    if any(token in name for token in ["raw", "backup", "log"]):
        score -= 2
    if len(columns) >= 4:
        score += 1
    return score


def best_file(files, semantic, metric_group, used):
    candidates = []
    for item in files:
        if item.get("suffix") not in [".csv", ".tsv"]:
            continue
        score = score_item(item, semantic, metric_group)
        if item["path"] in used:
            score -= 2
        if score > 0:
            candidates.append((score, item))
    candidates.sort(key=lambda pair: (pair[0], -len(pair[1].get("relative_path", ""))), reverse=True)
    return candidates[0][1] if candidates else None


def panel_for(item, panel_id, title, recipe, metric_group):
    cols = lower_columns(item)
    method_col = None
    for key in ["algorithm", "method", "model", "variant"]:
        method_col = method_col or cols.get(key)
    dataset_col = None
    for key in ["dataset", "group", "protocol", "condition", "workstream"]:
        dataset_col = dataset_col or cols.get(key)
    metric_cols = find_columns(item, METRIC_HINTS[metric_group])
    scale_cols = find_columns(item, METRIC_HINTS["scale"])
    return {
        "id": panel_id,
        "title": title,
        "recipe": recipe,
        "source": item["path"],
        "relative_source": item["relative_path"],
        "method_col": method_col,
        "dataset_col": dataset_col,
        "metric_cols": metric_cols[:6],
        "x_col": (scale_cols[0] if scale_cols else dataset_col),
        "notes": item.get("semantic_labels", []),
    }


def build_plan(inventory):
    files = inventory.get("files", [])
    used = set()
    panels = []

    quality_item = best_file(files, "baseline_comparison", "quality", used)
    if quality_item:
        specs = [
            ("a", "Main quality comparison", "baseline_comparison", "quality", "metric_heatmap_or_lollipop"),
            ("b", "Runtime / speedup", "efficiency", "speedup", "log_efficiency_panel"),
            ("c", "Memory / throughput", "efficiency", "memory", "log_efficiency_panel"),
            ("d", "Ablation or component gain", "ablation", "quality", "ablation_delta_panel"),
            ("e", "Parameter sensitivity", "parameter_sensitivity", "runtime", "sensitivity_lines"),
            ("f", "Robustness / failure atlas", "robustness_failure", "failure", "failure_matrix"),
        ]
    else:
        specs = [
            ("a", "Speedup across datasets", "efficiency", "speedup", "metric_heatmap_or_lollipop"),
            ("b", "Runtime across baselines", "efficiency", "runtime", "metric_heatmap_or_lollipop"),
            ("c", "Memory across baselines", "efficiency", "memory", "metric_heatmap_or_lollipop"),
            ("d", "Index ablation", "ablation", "speedup", "ablation_delta_panel"),
            ("e", "Throughput scaling", "parameter_sensitivity", "runtime", "sensitivity_lines"),
            ("f", "Window / parameter sensitivity", "parameter_sensitivity", "runtime", "sensitivity_lines"),
        ]

    for panel_id, title, semantic, metric_group, recipe in specs:
        item = best_file(files, semantic, metric_group, used)
        if not item:
            continue
        used.add(item["path"])
        panels.append(panel_for(item, panel_id, title, recipe, metric_group))

    if not quality_item and panels:
        archetype = "scalability and resource suite"
    elif any(panel["recipe"] == "failure_matrix" for panel in panels):
        archetype = "robustness and failure atlas"
    elif any(panel["recipe"] == "log_efficiency_panel" for panel in panels):
        archetype = "algorithm evidence suite"
    else:
        archetype = "algorithm evidence suite"

    return {
        "root": inventory.get("root"),
        "claim": "Draft claim: the proposed method improves quality and/or efficiency across the discovered experiment outputs.",
        "archetype": archetype,
        "panels": panels[:6],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory")
    parser.add_argument("--output", default="panel_plan.json")
    args = parser.parse_args()

    inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    plan = build_plan(inventory)
    Path(args.output).write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.output} with {len(plan['panels'])} panels")


if __name__ == "__main__":
    main()

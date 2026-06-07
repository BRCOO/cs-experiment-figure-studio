#!/usr/bin/env python3
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

PALETTE = {
    "primary": "#2CB1A1",
    "baseline": "#4C78A8",
    "secondary": "#8172D5",
    "classical": "#6E6E6E",
    "failure": "#C44E52",
    "warning": "#E6A23C",
    "neutral": "#D9D9D9",
}


def setup_style():
    mpl.rcParams["font.family"] = "Arial"
    mpl.rcParams["svg.fonttype"] = "none"
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["axes.spines.top"] = False
    mpl.rcParams["axes.spines.right"] = False
    mpl.rcParams["axes.linewidth"] = 0.8
    mpl.rcParams["xtick.major.width"] = 0.8
    mpl.rcParams["ytick.major.width"] = 0.8
    mpl.rcParams["font.size"] = 7


def read_rows(path):
    delimiter = "\t" if Path(path).suffix.lower() == ".tsv" else ","
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f, delimiter=delimiter))
    except UnicodeDecodeError:
        with open(path, "r", encoding="gbk", errors="replace", newline="") as f:
            return list(csv.DictReader(f, delimiter=delimiter))


def to_float(value):
    if value is None:
        return None
    text = str(value).strip().replace("%", "")
    if text == "" or text.upper() in {"N/A", "NA", "NONE", "NULL"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def choose_metric(panel):
    cols = panel.get("metric_cols") or []
    preferred = [
        "F1", "Mean_F1", "Precision", "Recall", "speedup",
        "withindex_avg_ms", "avg_total_time_sec", "total_time_ms",
        "runtime", "time_ms", "memory_mb", "peak_memory_mb", "failure_rate",
    ]
    lower = {col.lower(): col for col in cols}
    for name in preferred:
        if name.lower() in lower:
            return lower[name.lower()]
    return cols[0] if cols else None


def method_name_from_metric(col):
    lower = col.lower()
    for suffix in [
        "_speedup", "_time_ms", "_runtime_ms", "_memory_mb", "_mem_reduction_pct",
        "_avg_ms", "_avg", "_sec",
    ]:
        if lower.endswith(suffix):
            return col[: -len(suffix)]
    return col


def is_wide_panel(panel):
    return not panel.get("method_col") and len(panel.get("metric_cols") or []) >= 2


def aggregate(rows, x_col, method_col, metric_col):
    data = defaultdict(list)
    for row in rows:
        x = row.get(x_col, "") if x_col else ""
        method = row.get(method_col, "value") if method_col else "value"
        value = to_float(row.get(metric_col))
        if value is None:
            continue
        data[(str(x), str(method))].append(value)
    out = []
    for (x, method), values in data.items():
        out.append((x, method, float(np.nanmean(values))))
    return out


def draw_heatmap(ax, panel):
    rows = read_rows(panel["source"])
    if is_wide_panel(panel):
        draw_wide_heatmap(ax, panel, rows)
        return
    metric = choose_metric(panel)
    if not metric:
        draw_text_fallback(ax, panel, "No numeric metric detected")
        return
    x_col = panel.get("dataset_col") or panel.get("x_col")
    y_col = panel.get("method_col")
    if not x_col or not y_col:
        draw_bar(ax, panel)
        return
    agg = aggregate(rows, x_col, y_col, metric)
    xs = sorted({x for x, _, _ in agg})[:12]
    ys = sorted({m for _, m, _ in agg})[:10]
    matrix = np.full((len(ys), len(xs)), np.nan)
    lookup = {(x, m): v for x, m, v in agg}
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            matrix[i, j] = lookup.get((x, y), np.nan)
    im = ax.imshow(matrix, aspect="auto", cmap="YlGnBu")
    ax.set_xticks(range(len(xs)), xs, rotation=35, ha="right", fontsize=6)
    ax.set_yticks(range(len(ys)), ys, fontsize=6)
    ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cbar.ax.tick_params(labelsize=6)
    cbar.set_label(metric, fontsize=6)


def draw_wide_heatmap(ax, panel, rows):
    metric_cols = panel.get("metric_cols") or []
    x_col = panel.get("dataset_col") or panel.get("x_col")
    if not metric_cols or not x_col:
        draw_text_fallback(ax, panel, "No wide metrics detected")
        return
    xs = []
    for row in rows:
        x = row.get(x_col, "")
        if x and x not in xs:
            xs.append(x)
    xs = xs[:12]
    methods = [method_name_from_metric(col) for col in metric_cols[:10]]
    matrix = np.full((len(methods), len(xs)), np.nan)
    grouped = defaultdict(list)
    for row in rows:
        x = row.get(x_col, "")
        if x not in xs:
            continue
        for i, col in enumerate(metric_cols[:10]):
            value = to_float(row.get(col))
            if value is not None:
                grouped[(i, x)].append(value)
    for i in range(len(methods)):
        for j, x in enumerate(xs):
            values = grouped.get((i, x), [])
            if values:
                matrix[i, j] = float(np.nanmean(values))
    plot_matrix = matrix.copy()
    label = "value"
    valid = plot_matrix[np.isfinite(plot_matrix) & (plot_matrix > 0)]
    if valid.size and np.nanmax(valid) / max(np.nanmin(valid), 1e-9) > 10:
        plot_matrix = np.where(plot_matrix > 0, np.log10(plot_matrix), np.nan)
        label = "log10(value)"
    im = ax.imshow(plot_matrix, aspect="auto", cmap="YlGnBu")
    ax.set_xticks(range(len(xs)), [short_label(x) for x in xs], rotation=35, ha="right", fontsize=6)
    ax.set_yticks(range(len(methods)), methods, fontsize=6)
    ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
    ax.set_xlabel(x_col)
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cbar.ax.tick_params(labelsize=6)
    cbar.set_label(label, fontsize=6)


def short_label(text, max_len=14):
    text = str(text)
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "..."


def draw_bar(ax, panel):
    rows = read_rows(panel["source"])
    if is_wide_panel(panel):
        metric_cols = panel.get("metric_cols") or []
        labels = [method_name_from_metric(col) for col in metric_cols[:12]]
        values = []
        for col in metric_cols[:12]:
            col_values = [to_float(row.get(col)) for row in rows]
            col_values = [v for v in col_values if v is not None]
            values.append(float(np.nanmean(col_values)) if col_values else np.nan)
        colors = [PALETTE["primary"] if i == 0 else PALETTE["baseline"] for i in range(len(labels))]
        ax.bar(range(len(labels)), values, color=colors, edgecolor="#333333", linewidth=0.5)
        ax.set_xticks(range(len(labels)), labels, rotation=35, ha="right", fontsize=6)
        ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
        return
    metric = choose_metric(panel)
    if not metric:
        draw_text_fallback(ax, panel, "No numeric metric detected")
        return
    method_col = panel.get("method_col")
    x_col = panel.get("x_col") or panel.get("dataset_col") or method_col
    if method_col and method_col != x_col:
        agg = aggregate(rows, x_col, method_col, metric)
        method_values = defaultdict(list)
        for _, method, value in agg:
            method_values[method].append(value)
        labels = list(method_values.keys())[:12]
        values = [float(np.nanmean(method_values[label])) for label in labels]
    else:
        values_by_x = defaultdict(list)
        for row in rows:
            x = row.get(x_col, "") if x_col else ""
            value = to_float(row.get(metric))
            if value is not None:
                values_by_x[str(x)].append(value)
        labels = list(values_by_x.keys())[:12]
        values = [float(np.nanmean(values_by_x[label])) for label in labels]
    colors = [PALETTE["primary"] if i == 0 else PALETTE["baseline"] for i in range(len(labels))]
    ax.bar(range(len(labels)), values, color=colors, edgecolor="#333333", linewidth=0.5)
    ax.set_xticks(range(len(labels)), labels, rotation=35, ha="right", fontsize=6)
    ax.set_ylabel(metric)
    ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
    if values and min([v for v in values if v > 0], default=0) > 0:
        ratio = max(values) / max(min([v for v in values if v > 0]), 1e-9)
        if ratio > 10 and any(token in metric.lower() for token in ["time", "runtime", "memory", "speedup"]):
            ax.set_yscale("log")


def draw_line(ax, panel):
    rows = read_rows(panel["source"])
    metric = choose_metric(panel)
    x_col = panel.get("x_col")
    method_col = panel.get("method_col")
    if x_col and is_wide_panel(panel):
        for i, col in enumerate((panel.get("metric_cols") or [])[:6]):
            pts = []
            for row in rows:
                x = to_float(row.get(x_col))
                y = to_float(row.get(col))
                if x is not None and y is not None:
                    pts.append((x, y))
            if not pts:
                continue
            pts = sorted(pts)
            color = list(PALETTE.values())[i % len(PALETTE)]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", ms=3, lw=1.2, label=method_name_from_metric(col), color=color)
        ax.set_xlabel(x_col)
        ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
        ax.legend(frameon=False, fontsize=6)
        return
    if not metric or not x_col:
        draw_bar(ax, panel)
        return
    grouped = defaultdict(list)
    for row in rows:
        x = to_float(row.get(x_col))
        y = to_float(row.get(metric))
        if x is None or y is None:
            continue
        method = row.get(method_col, "value") if method_col else "value"
        grouped[method].append((x, y))
    for i, (method, pts) in enumerate(list(grouped.items())[:6]):
        pts = sorted(pts)
        color = list(PALETTE.values())[i % len(PALETTE)]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", ms=3, lw=1.2, label=method, color=color)
    ax.set_xlabel(x_col)
    ax.set_ylabel(metric)
    ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
    if len(grouped) > 1:
        ax.legend(frameon=False, fontsize=6)


def draw_text_fallback(ax, panel, message):
    ax.axis("off")
    ax.set_title(panel["title"], loc="left", fontsize=8, pad=4)
    text = f"{message}\n{Path(panel.get('source', '')).name}"
    ax.text(0.02, 0.82, text, transform=ax.transAxes, va="top", fontsize=7)


def draw_panel(ax, panel):
    recipe = panel.get("recipe", "")
    if recipe in {"metric_heatmap_or_lollipop", "failure_matrix"}:
        draw_heatmap(ax, panel)
    elif recipe in {"sensitivity_lines"}:
        draw_line(ax, panel)
    else:
        draw_bar(ax, panel)


def panel_grid(n):
    if n <= 3:
        return 1, n
    if n <= 4:
        return 2, 2
    return 2, 3


def render(plan, output, formats):
    setup_style()
    panels = plan.get("panels", [])
    if not panels:
        raise SystemExit("No panels in plan")
    rows, cols = panel_grid(len(panels))
    fig_w = 7.2
    fig_h = 3.2 if rows == 1 else 5.4
    fig, axes = plt.subplots(rows, cols, figsize=(fig_w, fig_h), constrained_layout=True)
    axes = np.array(axes).reshape(-1)
    for ax, panel in zip(axes, panels):
        draw_panel(ax, panel)
        ax.text(-0.12, 1.05, panel["id"], transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")
    for ax in axes[len(panels):]:
        ax.axis("off")
    fig.suptitle(plan.get("claim", "CS experiment evidence suite"), x=0.01, ha="left", fontsize=9, fontweight="bold")
    for fmt in formats:
        path = f"{output}.{fmt}"
        if fmt == "png":
            fig.savefig(path, dpi=300, bbox_inches="tight")
        else:
            fig.savefig(path, bbox_inches="tight")
        print(f"Wrote {path}")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("panel_plan")
    parser.add_argument("--output", default="figure_cs_experiment")
    parser.add_argument("--formats", default="svg,pdf,png")
    args = parser.parse_args()
    plan = json.loads(Path(args.panel_plan).read_text(encoding="utf-8"))
    formats = [fmt.strip().lower() for fmt in args.formats.split(",") if fmt.strip()]
    render(plan, args.output, formats)


if __name__ == "__main__":
    main()

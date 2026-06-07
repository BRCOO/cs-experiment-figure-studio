#!/usr/bin/env python3
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator

METHOD_ORDER = ["ORN", "RNP", "NTP", "CMSPADE", "CMSPAM", "FAST", "PrefixSpan"]
BASELINES = ["RNP", "NTP", "CMSPADE", "CMSPAM", "FAST", "PrefixSpan"]
COLORS = {
    "ORN": "#33B5A5",
    "WithIndex": "#33B5A5",
    "Naive": "#7884B4",
    "RNP": "#7884B4",
    "NTP": "#B4C0E4",
    "CMSPADE": "#7C6CCF",
    "CMSPAM": "#A8A8A8",
    "FAST": "#606060",
    "PrefixSpan": "#C49A3A",
    "soft_teal": "#E0F0F0",
    "soft_lilac": "#E0E0F0",
    "soft_peach": "#F0E0D0",
    "neutral_dark": "#4D4D4D",
    "neutral_mid": "#8F8F8F",
    "neutral_light": "#D8D8D8",
}
RUNTIME_CMAP = LinearSegmentedColormap.from_list(
    "orn_runtime",
    ["#F8FAF4", "#DDEEDB", "#8CCFC8", "#3775BA", "#484878"],
)
MEMORY_CMAP = LinearSegmentedColormap.from_list(
    "orn_memory",
    ["#FAFAFA", "#E4E4F0", "#B4C0E4", "#7884B4", "#484878"],
)


def setup_style():
    mpl.rcParams["font.family"] = "sans-serif"
    mpl.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"]
    mpl.rcParams["svg.fonttype"] = "none"
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["axes.spines.top"] = False
    mpl.rcParams["axes.spines.right"] = False
    mpl.rcParams["axes.linewidth"] = 0.72
    mpl.rcParams["font.size"] = 6.8
    mpl.rcParams["axes.labelcolor"] = "#272727"
    mpl.rcParams["xtick.color"] = "#272727"
    mpl.rcParams["ytick.color"] = "#272727"
    mpl.rcParams["xtick.major.width"] = 0.72
    mpl.rcParams["ytick.major.width"] = 0.72
    mpl.rcParams["legend.frameon"] = False


def soften_axes(ax):
    ax.tick_params(length=2.8, width=0.72, color="#333333")
    ax.grid(False)
    for side in ["left", "bottom"]:
        ax.spines[side].set_color("#333333")
    return ax


def add_panel_label(ax, label, x=-0.11, y=1.055):
    ax.text(
        x,
        y,
        label,
        transform=ax.transAxes,
        fontsize=8.4,
        fontweight="bold",
        va="bottom",
        ha="left",
    )


def set_panel_title(ax, title):
    ax.set_title(title, loc="left", fontsize=7.6, pad=4.5)


def read_csv(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(value):
    if value is None:
        return np.nan
    text = str(value).strip().replace("%", "")
    if text == "" or text.upper() in {"N/A", "NA", "NULL"}:
        return np.nan
    try:
        return float(text)
    except ValueError:
        return np.nan


def short_dataset(name):
    text = str(name).replace(".txt", "")
    return text if len(text) <= 12 else text[:11] + "..."


def ordered_datasets(rows, limit=12):
    seen = []
    for row in rows:
        dataset = row.get("dataset")
        if dataset and dataset not in seen:
            seen.append(dataset)
    return seen[:limit]


def metric_column(method, suffix):
    if method == "ORN":
        return f"orn_{suffix}"
    return f"{method}_{suffix}"


def mean_by_dataset(rows, method, suffix):
    grouped = defaultdict(list)
    col = metric_column(method, suffix)
    for row in rows:
        value = fnum(row.get(col))
        if np.isfinite(value) and value > 0:
            grouped[row["dataset"]].append(value)
    return {dataset: float(np.mean(values)) for dataset, values in grouped.items() if values}


def draw_speedup_lollipop(ax, rq1_rows):
    values = []
    for method in BASELINES:
        vals = [fnum(row.get(f"{method}_speedup")) for row in rq1_rows]
        vals = [v for v in vals if np.isfinite(v) and v > 0]
        if vals:
            values.append((method, float(np.median(vals)), float(np.percentile(vals, 25)), float(np.percentile(vals, 75))))
    values.sort(key=lambda item: item[1])
    ypos = np.arange(len(values))
    top_methods = {item[0] for item in sorted(values, key=lambda item: item[1], reverse=True)[:2]}
    max_median = max((item[1] for item in values), default=10)
    ax.axvspan(1, 10, color=COLORS["soft_lilac"], alpha=0.18, zorder=0)
    ax.axvspan(100, max(120, max_median * 1.55), color=COLORS["soft_teal"], alpha=0.22, zorder=0)
    for y, (method, median, q1, q3) in zip(ypos, values):
        color = COLORS.get(method, "#7884B4")
        ax.plot([1, median], [y, y], color="#D4D4D4", lw=1.0, zorder=1)
        ax.plot([q1, q3], [y, y], color=color, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter(median, y, s=32, color=color, edgecolor="#272727", linewidth=0.42, zorder=3)
        if method in top_methods:
            ax.text(
                median * 1.17,
                y + 0.06,
                f"{median:.0f}x",
                va="center",
                fontsize=5.9,
                color=COLORS["neutral_dark"],
            )
    ax.axvline(1, color="#555555", lw=0.8, ls="--")
    ax.set_xscale("log")
    ax.set_yticks(ypos, [item[0] for item in values])
    ax.set_xlabel("Speedup over baseline (x)")
    set_panel_title(ax, "Median speedup")
    ax.grid(axis="x", color="#E8E8E8", lw=0.48)
    ax.grid(axis="y", color="#F1F1F1", lw=0.45)
    ax.set_xlim(0.72, max(20, max_median * 1.82))
    ax.margins(x=0.08)
    soften_axes(ax)


def style_heatmap(ax, im, cbar_label):
    cbar = plt.colorbar(im, ax=ax, fraction=0.033, pad=0.012)
    cbar.set_label(cbar_label, fontsize=5.9)
    cbar.ax.tick_params(labelsize=5.7, length=2.5, width=0.6)
    cbar.outline.set_visible(False)
    ax.set_xticks(np.arange(ax.images[0].get_array().shape[1] + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(ax.images[0].get_array().shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=0.55)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(False)


def emphasize_primary_tick(ax):
    for tick in ax.get_yticklabels():
        if tick.get_text() == "ORN":
            tick.set_color(COLORS["ORN"])
            tick.set_fontweight("bold")


def draw_runtime_heatmap(ax, rq1_rows):
    datasets = ordered_datasets(rq1_rows, limit=12)
    methods = [
        m
        for m in METHOD_ORDER
        if any(fnum(row.get(metric_column(m, "time_ms"))) > 0 for row in rq1_rows)
    ]
    matrix = np.full((len(methods), len(datasets)), np.nan)
    for i, method in enumerate(methods):
        means = mean_by_dataset(rq1_rows, method, "time_ms")
        for j, dataset in enumerate(datasets):
            if dataset in means:
                matrix[i, j] = means[dataset]
    plot = np.where(matrix > 0, np.log10(matrix), np.nan)
    masked = np.ma.masked_invalid(plot)
    cmap = RUNTIME_CMAP.copy()
    cmap.set_bad("#F0F0F0")
    im = ax.imshow(masked, cmap=cmap, aspect="auto", interpolation="nearest")
    ax.set_yticks(np.arange(len(methods)), methods)
    emphasize_primary_tick(ax)
    ax.set_xticks(np.arange(len(datasets)), [short_dataset(d) for d in datasets], rotation=42, ha="right", fontsize=5.9)
    set_panel_title(ax, "Runtime landscape")
    style_heatmap(ax, im, "log10(ms)")


def draw_memory_heatmap(ax, rq1_rows):
    datasets = ordered_datasets(rq1_rows, limit=12)
    methods = [
        m
        for m in METHOD_ORDER
        if any(fnum(row.get(metric_column(m, "memory_mb"))) > 0 for row in rq1_rows)
    ]
    matrix = np.full((len(methods), len(datasets)), np.nan)
    for i, method in enumerate(methods):
        means = mean_by_dataset(rq1_rows, method, "memory_mb")
        for j, dataset in enumerate(datasets):
            if dataset in means:
                matrix[i, j] = means[dataset]
    plot = np.where(matrix > 0, np.log10(matrix), np.nan)
    masked = np.ma.masked_invalid(plot)
    cmap = MEMORY_CMAP.copy()
    cmap.set_bad("#F0F0F0")
    im = ax.imshow(masked, cmap=cmap, aspect="auto", interpolation="nearest")
    ax.set_yticks(np.arange(len(methods)), methods)
    emphasize_primary_tick(ax)
    ax.set_xticks(np.arange(len(datasets)), [short_dataset(d) for d in datasets], rotation=42, ha="right", fontsize=5.9)
    set_panel_title(ax, "Baseline memory footprint")
    style_heatmap(ax, im, "log10(MB)")


def draw_ablation(ax, rows):
    rows = sorted(rows, key=lambda r: fnum(r.get("window_size")))
    x = np.arange(len(rows))
    with_idx = [fnum(r.get("withindex_avg_ms")) for r in rows]
    naive = [fnum(r.get("naive_avg_ms")) for r in rows]
    labels = [str(int(fnum(r.get("window_size")))) for r in rows]
    for xi, wi, nv in zip(x, with_idx, naive):
        ax.plot([xi, xi], [wi, nv], color="#CFCFCF", lw=1.1, zorder=1)
    ax.plot(x, with_idx, marker="o", color=COLORS["WithIndex"], lw=1.2, ms=3.6, zorder=3)
    ax.plot(x, naive, marker="o", color=COLORS["Naive"], lw=1.2, ms=3.6, zorder=3)
    ax.annotate("With index", xy=(x[-1], with_idx[-1]), xytext=(5, 4), textcoords="offset points", color=COLORS["WithIndex"], fontsize=5.9, va="center")
    ax.annotate("Naive", xy=(x[-1], naive[-1]), xytext=(5, -4), textcoords="offset points", color=COLORS["Naive"], fontsize=5.9, va="center")
    ax.set_xticks(x, labels, fontsize=6)
    ax.set_ylabel("Average time (ms)")
    ax.set_xlabel("Window size")
    set_panel_title(ax, "Index ablation")
    for xi, row in zip(x, rows):
        speedup = fnum(row.get("speedup"))
        if np.isfinite(speedup):
            ax.text(xi, max(fnum(row.get("withindex_avg_ms")), fnum(row.get("naive_avg_ms"))) + 5, f"{speedup:.2g}x", ha="center", va="bottom", fontsize=5.5, color=COLORS["neutral_dark"])
    vals = np.array([v for v in with_idx + naive if np.isfinite(v)])
    if len(vals):
        span = max(vals.max() - vals.min(), 1.0)
        ax.set_ylim(vals.min() - span * 0.45, vals.max() + span * 0.75)
    ax.set_xlim(-0.35, len(rows) - 0.35)
    ax.grid(axis="y", color="#ECECEC", lw=0.48)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    soften_axes(ax)


def draw_throughput(ax, rows):
    rows = sorted(rows, key=lambda r: fnum(r.get("event_count")))
    x = [fnum(r.get("event_count")) for r in rows]
    with_idx = [fnum(r.get("withindex_avg")) for r in rows]
    naive = [fnum(r.get("naive_avg")) for r in rows]
    ax.plot(x, with_idx, marker="o", color=COLORS["WithIndex"], lw=1.25, ms=3.4)
    ax.plot(x, naive, marker="o", color=COLORS["Naive"], lw=1.25, ms=3.4)
    ax.annotate("With index", xy=(x[-1], with_idx[-1]), xytext=(5, 0), textcoords="offset points", color=COLORS["WithIndex"], fontsize=5.9, va="center")
    ax.annotate("Naive", xy=(x[-1], naive[-1]), xytext=(5, -7), textcoords="offset points", color=COLORS["Naive"], fontsize=5.9, va="center")
    ax.set_xscale("log")
    ax.set_xlabel("Event count")
    ax.set_ylabel("Average time (ms)")
    set_panel_title(ax, "Throughput scaling")
    ax.grid(axis="y", color="#ECECEC", lw=0.48)
    ax.margins(x=0.18, y=0.18)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    soften_axes(ax)


def draw_expiration(ax, rows):
    if not rows:
        ax.axis("off")
        ax.text(0.02, 0.8, "RQ5 expiration data not found", transform=ax.transAxes, fontsize=7)
        return
    if "slide_increment" not in rows[0] or "slide_time_ms" not in rows[0]:
        ax.axis("off")
        ax.text(0.02, 0.8, "No slide-latency metric", transform=ax.transAxes, fontsize=7)
        return
    grouped = defaultdict(lambda: defaultdict(list))
    for row in rows:
        x = fnum(row.get("slide_increment"))
        y = fnum(row.get("slide_time_ms"))
        variant = row.get("variant", "value")
        if np.isfinite(x) and np.isfinite(y):
            grouped[variant][x].append(y)
    for variant in ["WithIndex", "Naive"]:
        if variant not in grouped:
            continue
        xs = sorted(grouped[variant])
        ys = [float(np.mean(grouped[variant][x])) for x in xs]
        ax.plot(xs, ys, marker="o", color=COLORS.get(variant, "#4C78A8"), lw=1.25, ms=3.4)
        ax.annotate(variant.replace("WithIndex", "With index"), xy=(xs[-1], ys[-1]), xytext=(5, 0), textcoords="offset points", color=COLORS.get(variant, "#4C78A8"), fontsize=5.9, va="center")
    if "WithIndex" in grouped and "Naive" in grouped:
        xs = sorted(set(grouped["WithIndex"]) & set(grouped["Naive"]))
        if xs:
            wi = [float(np.mean(grouped["WithIndex"][x])) for x in xs]
            nv = [float(np.mean(grouped["Naive"][x])) for x in xs]
            ax.fill_between(xs, wi, nv, color=COLORS["soft_lilac"], alpha=0.35, zorder=0)
    ax.set_xscale("log")
    ax.set_xlabel("Slide increment")
    ax.set_ylabel("Slide latency (ms)")
    set_panel_title(ax, "Streaming expiration latency")
    ax.grid(axis="y", color="#ECECEC", lw=0.48)
    ax.margins(x=0.18, y=0.18)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    soften_axes(ax)


def draw_parameter_sensitivity(ax, rows):
    if not rows:
        ax.axis("off")
        ax.text(0.02, 0.8, "RQ7 sensitivity data not found", transform=ax.transAxes, fontsize=7)
        return
    param_col = next((col for col in ["window_size", "minsup_pct", "threshold", "support", "k"] if col in rows[0]), None)
    metric_col = next((col for col in ["runtime_ms", "time_ms", "avg_time_ms", "patterns_found", "speedup"] if col in rows[0]), None)
    if not param_col:
        param_col = rows[0].keys().__iter__().__next__()
    if not metric_col:
        metric_col = next((col for col in rows[0] if col != param_col and np.isfinite(fnum(rows[0].get(col)))), None)
    grouped = defaultdict(list)
    for row in rows:
        x = fnum(row.get(param_col))
        y = fnum(row.get(metric_col))
        if np.isfinite(x) and np.isfinite(y):
            grouped[x].append(y)
    xs = sorted(grouped)
    ys = [float(np.mean(grouped[x])) for x in xs]
    ax.plot(xs, ys, marker="o", color=COLORS["ORN"], lw=1.4, ms=3.5)
    ax.set_xlabel(param_col.replace("_", " "))
    ax.set_ylabel(metric_col.replace("_", " "))
    ax.set_title("Parameter sensitivity", loc="left", fontsize=8)
    ax.grid(axis="x", color="#EAEAEA", lw=0.5)


def find_existing(root, candidates):
    for rel in candidates:
        path = root / rel
        if path.exists():
            return path
    return None


def render(root, output, formats):
    setup_style()
    root = Path(root)
    rq1 = read_csv(find_existing(root, [
        "RQ1_Results/ORN_vs_AllBaselines.csv",
        "RQ1_Results/RQ1_core12_comparison.csv",
        "RQ1_Results/baseline_data.csv",
    ]))
    ablation = read_csv(root / "RQ2_Results/RQ2_Plot_Data/plot_ablation.csv")
    throughput = read_csv(root / "RQ2_Results/RQ2_Plot_Data/plot_throughput.csv")
    rq5_path = find_existing(root, ["RQ5_Results/RQ5_Expiration_Efficiency.csv"])
    rq5 = read_csv(rq5_path) if rq5_path else []
    rq7_path = find_existing(root, [
        "RQ7_Results/RQ7_Parameter_Sensitivity.csv",
        "RQ7_Results/RQ7_Parameter_Sensitivity_Ext_BMSWebView1.csv",
    ])
    rq7 = read_csv(rq7_path) if rq7_path else []

    fig = plt.figure(figsize=(7.25, 5.45), constrained_layout=False)
    gs = fig.add_gridspec(
        3,
        4,
        width_ratios=[1.22, 1.0, 1.0, 1.0],
        height_ratios=[1.08, 1.02, 0.88],
        hspace=0.62,
        wspace=0.56,
    )
    axes = {
        "a": fig.add_subplot(gs[0:2, 0]),
        "b": fig.add_subplot(gs[0, 1:4]),
        "c": fig.add_subplot(gs[1, 1:4]),
        "d": fig.add_subplot(gs[2, 0]),
        "e": fig.add_subplot(gs[2, 1]),
        "f": fig.add_subplot(gs[2, 2:4]),
    }
    draw_speedup_lollipop(axes["a"], rq1)
    draw_runtime_heatmap(axes["b"], rq1)
    draw_memory_heatmap(axes["c"], rq1)
    draw_ablation(axes["d"], ablation)
    draw_throughput(axes["e"], throughput)
    draw_expiration(axes["f"], rq5)

    label_positions = {
        "a": (-0.11, 1.055),
        "b": (-0.095, 1.055),
        "c": (-0.095, 1.055),
        "d": (-0.11, 1.055),
        "e": (-0.11, 1.055),
        "f": (-0.11, 1.055),
    }
    for label, ax in axes.items():
        add_panel_label(ax, label, *label_positions[label])
    fig.subplots_adjust(left=0.075, right=0.985, top=0.965, bottom=0.105)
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
    parser.add_argument("root", help="ORN-Miner result/code root containing RQ*_Results directories")
    parser.add_argument("--output", default="orn_resource_suite")
    parser.add_argument("--formats", default="svg,pdf,png")
    args = parser.parse_args()
    formats = [fmt.strip().lower() for fmt in args.formats.split(",") if fmt.strip()]
    render(args.root, args.output, formats)


if __name__ == "__main__":
    main()

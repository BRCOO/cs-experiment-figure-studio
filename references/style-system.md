# Style System

Use a restrained publication style suitable for dense CS experiment figures.

## Dimensions

- Single-column: 89 mm wide.
- Double-column: 183 mm wide.
- Dense multi-panel default: 183 mm x 130-170 mm.
- Use 6-7 pt tick/legend text at final size; 8 pt bold panel labels.
- Use asymmetric grids for high-impact journal pages: one dominant claim panel, one or two dense evidence matrices, and smaller mechanism panels.
- Avoid dashboard-like equal cards unless the panels are semantically parallel.

## Palette

Default method palette:

- primary method: `#2CB1A1`
- strong baseline: `#4C78A8`
- secondary baseline: `#8172D5`
- classical baseline: `#6E6E6E`
- failure/degradation: `#C44E52`
- warning/accent: `#E6A23C`
- neutral fill/grid: `#D9D9D9`

Use the same method color across all panels. Use grey for unavailable or timed-out results.

For Nature/NMI-like CS figures, prefer a unified low-saturation family:

- proposed method / indexed variant: `#33B5A5`
- strong baseline: `#7884B4`
- soft baseline: `#B4C0E4`
- secondary family: `#7C6CCF`
- classical baseline or unavailable method: `#606060` or `#D8D8D8`
- directional gain: `#2E9E44`
- degradation/failure: `#E53935`

Use red/orange only for thresholds, warnings, failures, or degradation.

## Scales

- Runtime, memory, latency, and speedup: use log scale when max/min ratio is greater than 10.
- Accuracy/F1/precision/recall: use bounded 0-1 or 0-100 axes unless zooming is explicitly needed.
- Error metrics: lower is better; mark that direction in axis labels or annotations when comparing with higher-is-better panels.

## Matplotlib Defaults

Set:

```python
mpl.rcParams["font.family"] = "Arial"
mpl.rcParams["svg.fonttype"] = "none"
mpl.rcParams["pdf.fonttype"] = 42
mpl.rcParams["axes.spines.top"] = False
mpl.rcParams["axes.spines.right"] = False
mpl.rcParams["legend.frameon"] = False
```

If Arial is unavailable, use DejaVu Sans and keep output editable.

## Layout Polish

- Panel labels are lowercase, bold, and small; place them just outside the upper-left of each axes.
- Panel titles should be short noun phrases, not full conclusions.
- Prefer direct labels at line endpoints over repeated legends.
- If a legend is necessary and large, use one shared legend strip or a legend-only axis.
- Remove redundant x-axis labels from stacked heatmaps when tick labels already identify the axis.
- Use pale cell separators in heatmaps and hide heatmap spines.
- Tighten y-limits for local mechanism panels; do not default to zero when all values live in a narrow range.

## Export

Export SVG and PDF as editable vector outputs. Export PNG at 300 dpi for preview. Use TIFF only when the user asks for journal upload files.

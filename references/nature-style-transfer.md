# Nature-Style Transfer For CS Experiment Figures

Use this note when a draft needs to look more like a high-impact journal figure rather than a dashboard or conference slide.

## Page Hierarchy

- Start from the claim. Give the strongest direct evidence a dominant panel that spans more rows or columns than the supporting panels.
- Use dense matrix panels for broad baseline-by-dataset evidence. They should be visually quieter than the hero panel but carry more data.
- Put mechanism, ablation, scalability, and latency panels in a compact row. These panels validate the story; they should not compete with the main claim panel.
- Do not force equal subplot sizes. Equal grids are appropriate only when all panels are semantically parallel.

## Color And Encoding

- Use one method-family palette across the full figure. For CS algorithm figures, a reliable default is teal for the proposed method/indexed variant, blue-lilac for baselines, grey for classical or unavailable baselines, and warm accent only for failures or warnings.
- Prefer low-saturation heatmaps. Strong color should indicate an important method, failure boundary, or directional change, not ordinary categories.
- Reserve red/orange for degradation, failure, timeout, or thresholds. Do not use it as a routine baseline color.
- Keep missing values visible with pale grey cells or explicit marks.

## Typography And Axes

- Use small bold lowercase panel letters near the upper-left corner. Keep them outside the data region unless the panel is an image plate.
- Keep panel titles short. Long scientific claims belong in the caption or figure contract, not inside each panel.
- Use 6-7 pt tick/legend text for dense double-column figures and about 8 pt for panel labels.
- Keep chart backgrounds white. Avoid light grey card backgrounds around individual subplots.
- Use thin axes and pale gridlines. Make gridlines support reading values, not frame each panel.

## Legends And Labels

- Prefer direct labels at the final line/bar endpoint when there are only two or three repeated series.
- Use a dedicated legend-only axis or a shared legend strip when a legend is unavoidable.
- Avoid repeated legends in each small panel.
- If the same method appears across panels, use the same label spelling and color every time.

## CS-Specific Panel Recipes

- Main speedup panel: horizontal lollipop or log-scale boxplot; show median and IQR rather than a raw bar when datasets are pooled.
- Runtime/memory panels: method-by-dataset heatmaps on log10 values; show the proposed method as a row when comparable data exist.
- Ablation panels: paired slope/dumbbell or delta plot when the point is a component effect; grouped bars only when exact magnitudes are the main evidence.
- Scalability/latency panels: direct-labeled log-x trend lines; use fill-between only to mark a meaningful gap between variants.
- Robustness/failure panels: heat-bubble or failure-atlas matrix when two metrics or regimes must be shown together.

## Output Discipline

- Always export editable SVG and PDF. PNG is only the preview.
- Set `svg.fonttype = "none"` and `pdf.fonttype = 42` before creating figures.
- Check the PNG preview for title/panel-label collisions, clipped x labels, colorbar crowding, and legends covering data.

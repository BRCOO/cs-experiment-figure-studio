# QA Checklist

Run these checks before delivering a figure.

## Data Integrity

- Every panel has a source file and explicit columns.
- Higher-is-better and lower-is-better metrics are not mixed without labels.
- Missing, timeout, failed, or unavailable baselines are visible or explained.
- Aggregation is stated: mean, median, seed average, best, final, or pooled.
- The selected primary method and baselines are named consistently.

## Visual Integrity

- Panel letters are lowercase bold and do not collide with titles.
- Text remains readable at final size.
- Legends are shared or direct-labeled where possible.
- Colors for the same method are consistent across panels.
- Log scales are used where large runtime/memory/speedup ranges would otherwise hide structure.
- Axis labels include units such as `ms`, `s`, `MB`, `%`, or `F1`.
- Dense panels avoid label overlap; rotate x labels only when needed.

## Export Integrity

- SVG/PDF are created.
- Text is editable in SVG/PDF.
- PNG preview is non-empty and not clipped.
- Figure script and panel plan are delivered with the figure when requested.

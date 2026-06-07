# ORN Resource And Scalability Suite

Use this recipe for ORN-Miner or similar pattern-mining / streaming-mining algorithm papers where the main experimental claim is resource efficiency, scalability, and index effectiveness rather than classification accuracy.

## Trigger

Use `scripts/plot_orn_resource_suite.py` when the experiment root contains some of:

- `RQ1_Results/ORN_vs_AllBaselines.csv`
- `RQ1_Results/RQ1_core12_comparison.csv`
- `RQ2_Results/RQ2_Plot_Data/plot_ablation.csv`
- `RQ2_Results/RQ2_Plot_Data/plot_throughput.csv`
- `RQ5_Results/RQ5_Expiration_Efficiency.csv`
- `RQ7_Results/RQ7_Parameter_Sensitivity.csv`

## Figure Claim

Default claim: ORN-Miner improves practical resource efficiency across datasets while preserving streaming/index behavior under scale and parameter changes.

## Panel Logic

- `a` Median speedup over baselines across datasets: main claim panel.
- `b` Runtime landscape: dense method-by-dataset heatmap using log10 runtime.
- `c` Memory footprint: dense method-by-dataset heatmap using log10 memory.
- `d` Index ablation: with-index versus naive cost over window sizes.
- `e` Throughput scaling: with-index versus naive cost over event count.
- `f` Streaming expiration latency: with-index versus naive slide latency over slide increment.

## Style Rules

- Use an asymmetric page layout: panel `a` is the dominant speedup panel and spans the upper-left; panels `b` and `c` are wide method-by-dataset heatmaps; panels `d-f` form a compact mechanism/scalability row.
- Use a lollipop plot for speedup because it ranks baselines without implying equal categorical distance. Show only the most important numeric labels, usually the top one or two speedups.
- Include ORN in runtime heatmaps when raw ORN runtime is available; omit ORN from memory heatmaps when ORN memory is all zero or otherwise not comparable.
- Use log heatmaps for runtime and memory because baselines span orders of magnitude. Keep them low-saturation with pale separators and narrow colorbars.
- Keep ORN/with-index teal and naive/baseline blue across panels.
- Show baseline names directly on the y-axis; use direct endpoint labels in line panels instead of repeated legends.
- Draw ablation as paired/slope points when the comparison is with-index versus naive. Use grouped bars only when absolute bar magnitude is the message.
- Keep the panel count to six for main paper figures. Move extra parameter sweeps to supplementary figures.

## Script Usage

```bash
py scripts/plot_orn_resource_suite.py /path/to/orn-miner/results --output orn_resource_suite --formats svg,pdf,png
```

## QA

- Confirm panel `a` uses speedup columns relative to each baseline, not raw runtime.
- Confirm panels `b` and `c` use the same dataset ordering where possible.
- Confirm panel `d` is not overinterpreted if speedup is close to 1x; it shows index overhead/benefit, not the full algorithm contribution.
- Confirm panel `f` uses slide latency rather than preparation time.

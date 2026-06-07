#!/usr/bin/env python3
import argparse
import csv
import json
import os
from pathlib import Path

RESULT_HINTS = (
    "result", "results", "experiment", "experiments", "experiments_out",
    "artifact", "artifacts", "benchmark", "reproducibility", "rq", "topjournal",
    "plot_data", "output", "outputs",
)
SKIP_DIRS = {
    ".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv", "venv",
    "env", ".pytest_cache", ".mypy_cache", ".codex_tmp", ".claude",
    "tmp", "temp", "cache",
}
TABLE_EXTS = {".csv", ".tsv"}
META_EXTS = {".json", ".log", ".txt"}


def is_result_like(path: Path) -> bool:
    text = str(path).lower()
    return any(hint in text for hint in RESULT_HINTS)


def iter_files(root: Path, max_files: int):
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS]
        current = Path(dirpath)
        if not is_result_like(current) and current != root:
            # Keep walking, but avoid reporting unhinted raw data unless file names are clearly result-like.
            pass
        for name in filenames:
            path = current / name
            suffix = path.suffix.lower()
            if suffix not in TABLE_EXTS | META_EXTS:
                continue
            if not is_result_like(path) and suffix in META_EXTS:
                continue
            yield path
            count += 1
            if count >= max_files:
                return


def sniff_table(path: Path, max_rows: int):
    delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            rows = []
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                rows.append(row)
            return {
                "columns": reader.fieldnames or [],
                "sample_rows": rows,
                "row_sample_count": len(rows),
            }
    except UnicodeDecodeError:
        with path.open("r", encoding="gbk", errors="replace", newline="") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            rows = []
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                rows.append(row)
            return {
                "columns": reader.fieldnames or [],
                "sample_rows": rows,
                "row_sample_count": len(rows),
            }
    except Exception as exc:
        return {"columns": [], "sample_rows": [], "row_sample_count": 0, "error": str(exc)}


def classify_file(path: Path, columns):
    text = " ".join([path.name, str(path.parent), " ".join(columns)]).lower()
    labels = []
    checks = [
        ("baseline_comparison", ("baseline", "comparison", "algorithm", "method", "model")),
        ("efficiency", ("runtime", "time_ms", "total_time", "elapsed", "memory", "speedup", "throughput", "latency", "avg_ms")),
        ("ablation", ("ablation", "component", "variant", "without", "w/o")),
        ("parameter_sensitivity", ("window_size", "minsup", "threshold", "topk", "parameter", "sensitivity", "event_count", "batch_size")),
        ("robustness_failure", ("failure", "atlas", "ood", "noise", "missing", "robustness", "instability")),
        ("statistical_uncertainty", ("ci", "confidence", "seed", "bootstrap", "significance")),
        ("case_study", ("case", "timeline", "trace", "example")),
    ]
    for label, hints in checks:
        if any(hint in text for hint in hints):
            labels.append(label)
    return labels or ["unclassified_result"]


def summarize_id_values(rows, columns):
    wanted = ["algorithm", "method", "model", "dataset", "group", "protocol", "condition", "variant"]
    summary = {}
    lower_to_col = {col.lower(): col for col in columns}
    for key in wanted:
        col = lower_to_col.get(key)
        if not col:
            continue
        values = []
        for row in rows:
            value = row.get(col, "")
            if value and value not in values:
                values.append(value)
        summary[col] = values[:12]
    return summary


def build_inventory(root: Path, max_files: int, max_rows: int):
    files = []
    for path in iter_files(root, max_files):
        item = {
            "path": str(path),
            "relative_path": str(path.relative_to(root)),
            "suffix": path.suffix.lower(),
            "size_bytes": path.stat().st_size,
        }
        if path.suffix.lower() in TABLE_EXTS:
            table = sniff_table(path, max_rows)
            item.update(table)
            item["semantic_labels"] = classify_file(path, table.get("columns", []))
            item["identity_values"] = summarize_id_values(
                table.get("sample_rows", []), table.get("columns", [])
            )
        else:
            item["columns"] = []
            item["sample_rows"] = []
            item["semantic_labels"] = classify_file(path, [])
            item["identity_values"] = {}
        files.append(item)
    return {"root": str(root), "files": files}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    parser.add_argument("--output", default="inventory.json")
    parser.add_argument("--max-files", type=int, default=400)
    parser.add_argument("--max-rows", type=int, default=5)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    inventory = build_inventory(root, args.max_files, args.max_rows)
    out = Path(args.output)
    out.write_text(json.dumps(inventory, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out} with {len(inventory['files'])} files")


if __name__ == "__main__":
    main()

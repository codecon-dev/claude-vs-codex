#!/usr/bin/env python3
"""Batch revive-cc on GoLiSA benchmark (or any directory of Go files).
Usage: python3 batch_revive.py <benchmark_dir> > results.tsv
Output: path<TAB>warning_count<TAB>class1,class2,...
"""

import subprocess
import os
import sys

REVIVE = os.environ.get(
    "REVIVE_CC", os.path.expanduser("~/projeto-glauco/tools/revive-cc/revive")
)
BENCHMARK = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()

go_files = []
for root, dirs, files in os.walk(BENCHMARK):
    for fn in files:
        if fn.endswith(".go"):
            go_files.append(os.path.join(root, fn))

print(f"Found {len(go_files)} Go files", flush=True)

for i, path in enumerate(sorted(go_files)):
    try:
        r = subprocess.run(
            [REVIVE, "-formatter", "stylish", path],
            capture_output=True,
            text=True,
            timeout=15,
        )
        out = r.stdout + r.stderr
        warnings = []
        for line in out.split("\n"):
            if "https://revive.run/r#" in line:
                cls = line.split("#")[1].split()[0] if "#" in line else "?"
                warnings.append(cls)
        classes_str = ",".join(warnings[:20])
        print(f"{path}\t{len(warnings)}\t{classes_str}", flush=True)
    except Exception as e:
        print(f"{path}\t-1\tERROR:{e}", flush=True)

    if (i + 1) % 50 == 0:
        print(f"Progress: {i + 1}/{len(go_files)}", file=sys.stderr, flush=True)

print("DONE", flush=True)

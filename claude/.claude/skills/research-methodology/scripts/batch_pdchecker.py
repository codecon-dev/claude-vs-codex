#!/usr/bin/env python3
"""Batch PDChecker on GoLiSA benchmark (or any directory of Go files).
Usage: python3 batch_pdchecker.py <benchmark_dir> > results.tsv
Output: path<TAB>warning_count<TAB>class1,class2,...

PDChecker = revive fork with chaincode.toml config (15 rules).
Built from: github.com/zm-stack/PDChecker (Apache-2.0)
"""

import subprocess
import os
import sys

PDCHECKER = os.environ.get(
    "PDCHECKER", os.path.expanduser("~/projeto-glauco/tools/PDChecker/pdchecker")
)
CFG = os.environ.get(
    "PDCHECKER_CFG",
    os.path.expanduser("~/projeto-glauco/tools/PDChecker/chaincode.toml"),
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
            [PDCHECKER, "-config", CFG, "-formatter", "stylish", path],
            capture_output=True,
            text=True,
            timeout=20,
        )
        out = r.stdout + r.stderr
        warnings = []
        for line in out.split("\n"):
            if "https://revive.run/r#" in line:
                cls = line.split("#")[1].split()[0] if "#" in line else "?"
                warnings.append(cls)
        classes_str = ",".join(warnings[:30])
        print(f"{path}\t{len(warnings)}\t{classes_str}", flush=True)
    except Exception as e:
        print(f"{path}\t-1\tERROR:{e}", flush=True)

    if (i + 1) % 20 == 0:
        print(f"Progress: {i + 1}/{len(go_files)}", file=sys.stderr, flush=True)

print("DONE", flush=True)

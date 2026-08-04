# GoLiSA Benchmark SAST Evaluation Protocol

## When to Use
When validating SAST tool performance against a labeled ground-truth
benchmark of Go chaincode files (or any benchmark with JSON freeze file).

## Benchmark Source
- Repo: `github.com/sungmoon2/HLF_Chaincode_VulnDetect_LocalLM` (Park & Yang, AANN 2026)
- Freeze file: `06_addon_validation/benchmark/BENCHMARK_FREEZE.json`
- Files: `02_resources/golisa_benchmark/Benchmark/<repo>/<filename>.go`
- 464 frozen files (32 VULNERABLE + 432 SAFE), 657 total .go files
- 6 vulnerability classes (C1-C6), C1=69% (time.Now bias)

## Protocol

### Phase 1: Clone and Index
```bash
git clone --depth 1 https://github.com/sungmoon2/HLF_Chaincode_VulnDetect_LocalLM.git
```
Build file index: walk `02_resources/golisa_benchmark/`, match `(repo, filename)` 
tuples from freeze JSON to filesystem paths.

### Phase 2: Batch SAST Execution
Use Python subprocess.run() in a script (NOT shell xargs — too many files).
Write per-file results as TSV: `path\twarnings\tclass1,class2,...`

Template script pattern:
```python
import subprocess, os
for path in sorted(go_files):
    r = subprocess.run([TOOL, "-formatter", "stylish", path],
                      capture_output=True, text=True, timeout=15)
    # Parse warnings from output, write TSV line
```

### Phase 3: Cross-Reference
Load TSV results + freeze JSON. For each item in freeze:
- Map `(repo, filename)` to filesystem path
- Check if path has warnings in tool output
- Compute TP/FP/TN/FN per vulnerability class

### Phase 4: Metrics
- TPR (Recall) = TP / (TP + FN)
- TNR (Specificity) = TN / (TN + FP)
- Precision = TP / (TP + FP)
- F1 = 2*TP / (2*TP + FP + FN)

## Verified Results (Jun 2026, 464 files)

| Tool | TPR | TNR | Precision | F1 | Warnings |
|------|:---:|:---:|:---:|:---:|:---:|
| revive-cc | 93.8% | 66.0% | 16.9% | 0.287 | 400 |
| PDChecker | 100.0% | 1.2% | 7.0% | 0.130 | 12,148 |
| gosec | 0.0% | 100.0% | — | — | 0 |
| Semgrep P&Y | 77.4%* | 99.3%* | 88.9%* | 0.828* | 0** |

*Semgrep metrics from Park & Yang paper (not re-verified in our session).
**Semgrep found 0 findings on our 5 chaincodes — rules are precision-oriented
(require PutState() inside range, miss DelState()/SetState() variants).

## Pitfalls

1. **Batch output too large for terminal()**: `terminal("cat file.tsv")` may 
   truncate. Use Python `open()` directly via `execute_code`.

2. **JSON structure varies**: Always inspect freeze JSON keys before parsing.
   Park & Yang uses `repo`/`filename` (not `file`); keys are in root dict.

3. **Filenames are NOT always main.go**: The freeze JSON's `filename` field 
   is the actual filename. Do NOT assume `main.go`.

4. **API research dir has different structure**: Files under 
   `golisa_benchmark/api_research/` may have deeper nesting. Check with `find`.

5. **C1 bias awareness**: 69% of GoLiSA vulnerabilities are C1 (time.Now).
   If your chaincodes don't use time.Now() in tx context, your ground truth
   will be sparse — this is expected, not an anomaly.

6. **Independence check before using benchmark**: Before claiming external
   validation, verify that your experimental artifacts do NOT appear in the
   benchmark. Cross-reference your repo/chaincode names against the freeze
   JSON. If there is overlap, the benchmark cannot serve as independent
   validation (data leakage). In the reference session, 0 of 285 GoLiSA
   repos matched our 5 fabric-samples chaincodes — independence confirmed.

7. **Semgrep rules are API-specific**: Park & Yang's Semgrep regexes match
   only exact API calls (e.g., `PutState()`). If your chaincodes use
   equivalent but differently-named APIs (`DelState()`, `SetState()`),
   Semgrep may produce 0 findings even when the same vulnerability class
   exists. revive-cc's broader pattern matching (`range-over-map`) catches
   these variants at the cost of higher FP rate.

## Artifacts from reference session (Jun 2026)
- Clone: `~/projeto-glauco/chaincodes/golisa-park2026/`
- revive-cc results: `/tmp/golisa_revive_results.tsv`
- PDChecker results: `/tmp/golisa_pdchecker_results.tsv`
- Reusable batch scripts: `scripts/batch_revive.py`, `scripts/batch_pdchecker.py` (in this skill)

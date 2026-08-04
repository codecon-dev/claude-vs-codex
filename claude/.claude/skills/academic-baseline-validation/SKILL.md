---
name: academic-baseline-validation
description: Methodology and technique for executing competing research tools as empirical baselines for academic papers.
tags: [research, validation, baseline, comparison, reproducibility, empirical-study]
category: research
created: 2026-06-26
updated: 2026-06-26
---

# Academic Baseline Validation

## When to Use

Apply this workflow when:
- Preparing empirical research papers that require comparison with competing tools
- Reviewer feedback identifies missing baseline comparisons
- You need to reproduce or validate claims from related work
- Empirical study methodology requires running competing approaches on same corpus

## Core Workflow

### 1. Identify Gap and Scope
- Read manuscript to identify what baselines are missing or weak
- Determine which competing tools/research should be compared
- Define evaluation criteria (precision, recall, coverage, metrics alignment)

### 2. Tool Discovery and Assessment
```
For each competing tool:
  → Find repository/paper
  → Check: age, dependencies, API compatibility
  → Check: claimed performance vs. actual performance
  → Assess: whether tool can run on your corpus format
  → Identify: installation requirements (Java version, Python version, credentials, etc.)
```

### 3. Installation with Dependency Resolution
- Clone/copy tool to project-specific subdirectory (e.g., `tools/HFCCT/`)
- Document installation steps with exact versions
- Resolve dependency conflicts systematically
- **Pitfall**: Tools may be old and incompatible with modern versions
- **Pitfall**: Some tools require non-obvious setup (credentials, environment variables, specific frameworks)

### 4. Corpus Preparation
- Map your corpus to tool's expected input format
- Handle API/SDK version mismatches (e.g., `shim` vs `fabric-contract-api-go`)
- Document any transformations applied

### 5. Execution
- Run tool on full corpus
- Capture raw output including errors/warnings
- Record execution time and resource usage

### 6. Line-by-Line Validation
**Critical step** — never trust tool claims without validation:
```
For each finding:
  → Read the actual source code at reported line
  → Understand the context (not just the line)
  → Classify: True Positive / False Positive / Imprecise
  → Document reasoning (comment explains it? idiom pattern? semantic reason?)
  → Check for systematic errors (all findings in category X are FP)
```

### 7. Quantitative Analysis
- Calculate precision: TP / (TP + FP)
- Calculate recall if applicable
- Measure category coverage
- Compare against your approach on same metrics
- Document findings per category

### 8. Qualitative Analysis
- Identify which categories the baseline detects vs misses
- Analyze failure modes (why did tool get FP here?)
- Assess whether tool has semantic understanding or just pattern matching
- Document specific examples of strengths/weaknesses

### 9. Documentation
Generate reports with:
- Tool description and provenance
- Installation details (exact versions)
- Execution configuration
- Validation methodology
- Quantitative comparison table
- Qualitative analysis per category
- Concrete examples (TP cases, FP cases)
- Recommendations for manuscript revision

## Common Pitfalls

### Pitfall 1: Stale Tools
**Problem**: Competing tools are 2-4 years old, incompatible with modern APIs
**Example**: HFCCT (2022) built for `shim` package, not `fabric-contract-api-go`
**Mitigation**: Check API/SDK versions before assuming compatibility

### Pitfall 2: Claims ≠ Reality
**Problem**: Tool may claim 100% precision but actually have systematic FP
**Example**: HFCCT V-05 category was 100% FP despite tool claims
**Mitigation**: Always validate empirically; never trust paper claims without re-running

### Pitfall 3: False Negatives in "Coverage"
**Problem**: Tool reports "no findings" but actually misses the category
**Example**: HFCCT is blind to V-01, V-04, V-14 because it uses pattern matching, not semantic analysis
**Mitigation**: Test tool on known vulnerability cases to verify it CAN detect them

### Pitfall 4: Incompatible Metrics
**Problem**: Tools use different metrics (e.g., tool counts "warnings" vs "vulnerabilities")
**Mitigation**: Align metrics before comparison; document metric definitions clearly

### Pitfall 5: API Deprecation
**Problem**: Tool hardcodes API-specific patterns that changed in newer versions
**Example**: HFCCT's `check_fields` assumes `shim.Start(new(X))` pattern; fails silently without `shim.Start`
**Mitigation**: Check if tool has hardcoded assumptions about code structure; verify with sample chaincodes using new API

## Reference Files

- `references/hfcct-execution-log.md` — Complete execution log of HFCCT (Li et al., 2022) on Projeto Glauco corpus: installation, execution results, validation methodology, per-category analysis (V-16: 94% precision, V-05: 0% precision, V-11: 100% precision), comparison with LLM pipeline, and implications for academic paper revision
---
name: literature-workflow
description: "Complete literature review pipeline: discovery (multi-query search, snowballing, scoring, .bib export) + synthesis (thematic clustering, gap analysis, narrative writing, LaTeX comparative table). Use when doing academic literature review for SBC articles or any research paper."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, literature-review, academic-writing, SBC, discovery, synthesis]
---

# Literature Review Workflow

Two-stage pipeline for academic literature review: **Discovery** (finding papers) → **Synthesis** (organizing and writing).

## Stage 1: Discovery

Find relevant academic papers using Semantic Scholar + arXiv. Full workflow in `references/discovery-pipeline.md`.

Core steps:
1. **Formulate queries** — 3-5 complementary variants from the research question
2. **Parallel search** — execute all queries simultaneously, collect results
3. **Deduplicate and score** — merge results, remove duplicates, score 0-10
4. **Snowballing** — backward (references) and forward (citations) from top papers
5. **Export .bib** — generate BibTeX entries for all papers with score ≥ 5
6. **Report** — structured summary of findings

Two modes: **Full** (clear research question, runs all 6 steps) and **Socratic** (vague topic, 5-layer guided exploration before Full mode).

## Stage 2: Synthesis

Organize discovered papers into a coherent Related Works section. Full workflow in `references/synthesis-pipeline.md`.

Core steps:
1. **Thematic clustering** — 3-5 clusters by method/problem/paradigm
2. **Extract claims** — P/S/R (Problem/Solution/Result) per paper per cluster
3. **Identify gaps** — cross-cluster gap analysis
4. **Narrative structure** — order clusters, write transitions
5. **Comparative table** — LaTeX table consolidating all papers
6. **Gap paragraph** — closing paragraph with citations + bridge to methodology

## Integration

```
literature-workflow (discovery + synthesis)
       │
       ├── feeds into: sbc-article-writer (writing)
       └── validated by: sbc-pre-submission-review (review)
```

## Common Pitfalls

- Don't trust a single query — always use 3+ reformulations
- Snowballing is essential — top papers often don't match keyword queries
- Don't group by superficial similarity — group by the PROBLEM solved
- The comparative table should be done BEFORE writing paragraphs
- Don't skip "inconvenient" papers that contradict your hypothesis
- Venue verification: Semantic Scholar may list "arXiv" for accepted papers
- TLDR ≠ abstract: always read the real abstract before including

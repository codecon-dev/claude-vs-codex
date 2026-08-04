# gustavo-style-core — Verified Capabilities (Jun 2026)

> **USE ESTE REFERENCE ao descrever capacidades do plugin.**
> NUNCA descreva de memória — sempre verifique contra este arquivo ou contra
> o código fonte real em `~/.config/opencode/plugins/gustavo-style-core/`.

## Modelo de Embedding

- **Default**: Qwen3-Embedding-4B (2560d nativo, MRL→1024d, 32K contexto)
- **Alternativas**: Qwen3-Embedding-0.6B (1024d), Qwen3-Embedding-8B (4096d, MTEB 70.58 #1), BGE-M3 (1024d, fallback), JinaCode (768d, código)
- **Servido via**: llama.cpp HTTP API (localhost)
- **Scoring**: Kompress-v2-base (classificador de sentenças keep/discard)
- **Extração estruturada**: NuExtract3 (template-based)

[V] Fonte: `src/model_hub/models.rs`
[V] Fonte: `src/lib.rs:354` — confirmação do default Qwen3Embedding4B

## Linguagens Suportadas (tree-sitter)

Python (.py, .pyi), Rust (.rs), TypeScript (.ts, .tsx), JavaScript (.js, .jsx, .mjs, .cjs),
**Go (.go)**, Java (.java), C (.c, .h), C++ (.cpp, .hpp, .cc, .cxx, .hh, .hxx),
HTML (.html, .htm), CSS (.css), Markdown (.md, .markdown), LaTeX (.tex, .ltx, .cls, .sty),
BibTeX (.bib, .bbl)

[V] Fonte: `src/code_intel/tree_sitter_ops.rs:5,15-61`
[V] Fonte: `src/code_intel/language_registry.rs:155-193`

## Go Support — Verificação Cruzada

| Camada | Arquivo | Evidência |
|---|---|---|
| Tree-sitter grammar | `tree_sitter_ops.rs:40` | `tree_sitter_go::LANGUAGE.into()` |
| Chunk types | `language_registry.rs:65-72` | `function_declaration, method_declaration, type_declaration` |
| Language name | `language_registry.rs:168` | `"go" → "go"` |
| Call graph imports | `extractor.rs:657-660` | Go import extraction via regex |
| Call refs | `extractor.rs:418` | Language-agnostic regex `\b(\w+)\s*\(` |
| Auto-index | `auto-index.ts:16` | `.go` in SOURCE_EXTS |
| Adaptive chunking | `chunker.rs:31` | Go = 70 lines/chunk |

## Módulos e Ferramentas (26 categorias)

1. **ModelHub** (4 tools): `modelhub-health`, `modelhub-stats`, `modelhub-embed`, `modelhub-score`
2. **SelectFilter** (4 tools): `selectivity-report`, `selectivity-dry-run`, `selectivity-configure`, `selectivity-gate`
3. **SemanticCache** (6 tools): `cache-stats`, `cache-lookup`, `cache-invalidate`, `cache-configure`, `cache-shadow-report`, `cache-thresholds`
4. **CodeEmbeddings** (1 tool): `code-embedding-status`
5. **CodeIntel** (10 tools): `codebase-query`, `smart-context`, `repo-map`, `ast-snippet`, `find-similar`, `semantic-diff`, `hybrid-search`, `index-manager-build`, `index-manager-status`, `index-manager-rebuild`
6. **CodePropertyGraph** (6 tools): `cpg-build-cfg`, `cpg-reachable`, `cpg-slice`, `cpg-analyze-project`, `cpg-taint-scan` — **Go NÃO suportado** (Python, Rust, TS apenas)
7. **CodeStructure** (7 tools): `build-call-graph`, `call-graph-status`, `trace-impact`, `rig-build`, `rig-query`, `rig-extract-build`, `codebase-metrics` — **Go suportado**
8. **PlanTools** (4 tools): `plan-validator`, `contract-verifier`, `plan-phase-runner`, `memory-bootstrap`
9. **MemoryTools** (4 tools): `heuristics-store`, `heuristics-search`, `quality-tracker`, `memory-router`
10. **MemoryGraph** (6 tools): `memory-graph-add`, `memory-graph-retrieve`, `memory-graph-get`, `memory-graph-prune`, `memory-graph-stats`, `memory-graph-extract-deterministic`
11. **ContextFirewall** (3 tools): `find-quote`, `tool-output-read`, `compaction-preview`
12. **PromptCache** (4+ tools): `pc-metrics-record`, `pc-stability-score`, `pc-detect-busters`, `pc-health`
13. **DciGrep** (4 tools): `dci-enrich`, `dci-expand`, `grep-results-read`, `grep-results-search`
14. **SarcGovernance** (5+ tools): `sarc-audit-trail`, `sarc-verify-chain`, `sarc-kpi-verify`, `sarc-audit-check`, `sarc-auditability-card` + escalation, invariants, ATM
15. **OutputOptimizer** (6+ tools): `output-analytics`, `output-budget`, `batch-route-check`, `oo-recommend-structured-output`, `oo-validate-structured-output`, `oo-build-retry-feedback`
16. **TextAnalysis** (5 tools): `text-compact`, `text-compact-estimate`, `text-score-lines`, `code-classify-line`, `code-detect-blocks`
17. **SymbolOps** (5 tools): `find-symbol`, `list-file-symbols`, `find-referencing-symbols`, `rename-symbol`, `replace-symbol-body` — **Go NÃO suportado**
18. **BuildGraph** (3 tools): `build-graph-extract`, `build-graph-query`, `build-graph-merge` — **Go NÃO suportado** (5 build systems: Python, Rust, Node, Bun, CMake)
19. **ToolAugment** (3 tools)
20. **FileWatcher** (3 tools)
21. **PreSession** (3 tools): `presession-snapshot`, `presession-diff-stat`, `presession-recent-commits`
22. **SessionStore** (4+ tools): `session-append-turn`, `session-read`, `session-list`, `session-compress`, `session-verify-chain`
23. **WorktreeIsolation** (6 tools): `wt-create`, `wt-create-sandboxed`, `wt-list`, `wt-status`, `wt-merge`, `wt-cleanup`
24. **PredictiveContext** (7 tools): `pc-index`, `pc-status`, `pc-query`, `pc-read-substitute`, `pc-invalidate`, `pc-configure`, `pc-cache-stats`

Total: ~80 ferramentas registradas (conforme `index.ts:348-349`).

## Pipeline Automático de Hooks

Após CADA tool call, o pipeline L0→L3 executa automaticamente:
- **L0**: DCI Grep — enriquece grep/bash >4000 chars com CallGraph
- **L1**: Context Firewall — intercepta outputs grandes (>5000 read, >8000 outras)
- **L2**: Auto-Index — reconstrução incremental do índice vetorial
- **L3**: Select Filter — compressão NLP de outputs >100 chars

chat.params: ajusta maxOutputTokens (1024/4096/8192/16384) + cache lookup
chat.message: cache write + structured output preference

[V] Fonte: `ts/hooks.ts:163-228`

## SARC Security Constraints

spec.json (210 linhas) — constraints hard-coded:
- C1: no rm -rf / or ~
- C2: no sudo
- C3: no chmod 777
- C4: no pip install
- C5: no git push
- Operating point: default_action=block, enforcement_mode=hard_block

## Call Graph — Detalhes Técnicos

- Persistente em SQLite (`call_graph.db`)
- Schema: nodes (file_path, symbol, kind, line, language) + edges (src_id, dst_id, kind, confidence, context)
- FTS5 sobre symbols para busca textual
- Extração em 2 passes: Pass1 symbols por arquivo, Pass2 cross-file edge resolution
- Jaccard coefficient para boost de confiança em edges cross-file
- Confidence: same_file=1.0, same_directory=0.5, cross_file=0.3

[V] Fonte: `src/code_structure/call_graph.rs:1-61`
[V] Fonte: `src/code_structure/extractor.rs:11-13`

## Literatura Referenciada no Código

- arXiv:2603.27277 — Vogel et al., Codebase-Memory
- arXiv:2604.13092 — Harikumar, PlanCompiler
- arXiv:2604.17870 — GraSP h-hop neighborhood principle
- arXiv:2605.08580 — Slipstream, trajectory-grounded compaction
- arXiv:2604.01664 — BACM, budget-conditioned context
- arXiv:2508.07935 — SHIELDA, triadic error handler (EACL 2026)
- arXiv:2601.00821 — CogCanvas, verbatim-grounded artifact extraction
- arXiv:2604.11045 — Sema Code, critical entity preservation
- arXiv:2605.26165 — Sakizli, Tool-Schema Compression (TSCG)
- arXiv:2606.01416 — Self-Healing Agentic Orchestrators
- CORE-Bench 2026 — Qwen3-Embedding benchmark

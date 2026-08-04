# Code Knowledge Graphs for AI Coding Agents — SOTA (May 2026)

> Extracted from multi-source research session 2026-05-10.
> Sources: arXiv:2603.27277, web_search, web_extract (MarkTechPost, OSS Insight, GitHub).

## Paper

**Codebase-Memory (arXiv:2603.27277)** — Vogel, Meyer-Eschenbach, Kohler, Grünewald, Balzer
(Charité Berlin + Humboldt + Freie Universität). MIT licensed.

- 31 repos evaluated: **83% answer quality** vs 92% file-exploration agent
- **10× fewer tokens**, **2.1× fewer tool calls**
- C binary, zero deps, 66 Tree-Sitter grammars, SQLite WAL
- 6-phase pipeline, 6-strategy call resolution, Louvain communities
- 14 MCP tools: index_repository, search_graph, trace_call_path, query_graph (Cypher-like),
  get_architecture, search_code, detect_changes, manage_adr, ingest_traces
- Linux kernel (28M LOC, 75K files): **3 min** indexing

## Competitors

| Tool | Lang | Storage | Langs | Differentiator | Stars (May 2026) |
|---|---|---|---|---|---|
| codebase-memory-mcp | C | SQLite | 66 | Single static binary, sub-ms queries | ~2K |
| GitNexus | TS/Node | LadybugDB (graph+vectors) | 40+ | SKILL.md generation, Leiden clustering, BM25+semantic+RRF, PreToolUse hooks | 28K |
| code-review-graph | Python | GraphRAG | multi | Code review focus, 49× token reduction monorepos | 7.3K |
| CodeRLM | Rust | in-memory index | 10 | RLM pattern (arXiv:2512.24601), Claude Code plugin | small |
| Sourcegraph Cody | SaaS/Go | proprietary RAG | multi | Enterprise, multi-repo (≤10), 1M token windows | commercial |

## Agent Memory Race 2026 (OSS Insight, Apr 2026)

5 repos, 80K+ combined stars in Q1 2026. Four architectural schools:

| School | Project | Thesis |
|---|---|---|
| "Store everything" | MemPalace (43K stars) | Verbatim conversations in ChromaDB, no summarization |
| "Filesystem" | OpenViking/ByteDance (22K stars) | Context as hierarchical filesystem, L0/L1/L2 tiered loading |
| **"Code is graph"** | code-review-graph (7.3K stars) | Tree-sitter + GraphRAG, code memory = structural graph |
| "Single binary" | engram (2.4K stars) | SQLite + FTS5, single Go binary, MCP |

## Key Differentiators (GitNexus vs codebase-memory-mcp)

**GitNexus advantages:**
- Native embeddings (no external binary needed for semantic search)
- Auto-generates SKILL.md per functional area via Leiden communities
- PreToolUse/PostToolUse hooks for Claude Code (enrich every search automatically)
- BM25 + semantic vectors + Reciprocal Rank Fusion hybrid search
- Sigma.js WebGL graph visualization UI
- LadybugDB: embedded graph DB with native vector support

**codebase-memory-mcp advantages:**
- Single static C binary, zero runtime dependencies
- Faster indexing (Linux kernel in 3 min)
- 66 languages vs ~40
- More MCP tools (14 vs 7)
- Cypher-like query language (`query_graph`)
- Call resolution with 6-strategy cascade + LSP-style type resolution for Go/C/C++

## Open Problems (as of May 2026)

- Cross-repo dependency linking (Sourcegraph Cody attempts, no OSS solution)
- Dynamic language precision (Python/Ruby/JS metaprogramming → low call resolution confidence)
- Runtime trace → graph integration (`ingest_traces` exists but rudimentary)
- Universal LSP integration (only Go/C/C++ in codebase-memory-mcp)
- Embedding model quality for code semantics (nomic-embed-code is decent but not SOTA)

## Recommendation for Gustavo's Setup

For 1-2 devs with multiple small/medium projects: **codebase-memory-mcp** is pragmatically correct
(already installed). GitNexus would add value for: auto-generated SKILL.md files, hybrid search,
and PreToolUse hooks — worth evaluating if token budgets become a bottleneck.

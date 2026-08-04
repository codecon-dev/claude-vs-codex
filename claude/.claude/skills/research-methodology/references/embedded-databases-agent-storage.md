# Embedded Databases for LLM Agent Storage — SOTA 2026

> Condensed from research session 2026-05-30. Cross-validated 10+ sources.

## Executive Summary

**SQLite is still the best embedded storage substrate for LLM agents in 2026.**
No production-grade alternative has surpassed it for OLTP workloads (point lookups,
transactional writes, embedded zero-deps deployment). The ecosystem trend is
*consolidation* toward unified stacks, not replacement of SQLite.

## The Landscape (May 2026)

### Tier 1 — Battle-Tested, Dominant

| Engine | Strengths | Weaknesses | Agent Adoption |
|--------|-----------|------------|----------------|
| **SQLite + sqlite-vec + FTS5** | 25yr maturity, 0.5ms point queries, ACID, FTS5 built-in, sqlite-vec for vectors | No native graph, no columnar, context assembly is custom | OpenClaw, engram, CrewAI, Letta, LangGraph checkpointing |
| **PostgreSQL + pgvector + pgvectorscale** | 30yr maturity, all 4 memory types in one engine, ACID cross-table, DiskANN for >100M vectors | NOT embedded (requires server process) | Production standard outside embedded use cases |

### Tier 2 — Credible but Younger

| Engine | Maturity Signal | Benchmark vs SQLite | When to Use |
|--------|----------------|---------------------|-------------|
| **LanceDB** | 10K★, 428 releases, v0.29, 200+ contributors, Apache 2.0, $10M+ funding | 4× slower than SQLite+sqlite-vec, same quality with reranker | Multimodal (images/video), versioned datasets, larger-than-RAM via IVF-PQ |
| **DuckDB + VSS + FTS** | 25K★, MotherDuck-backed, official LanceDB partnership (May 2026) | 40× slower on point queries than SQLite, indexing 44× slower | Analytics/aggregations, direct CSV/Parquet queries, ATTACH SQLite for hybrid OLTP+OLAP |
| **libSQL (Turso)** | Fork of SQLite, VC-backed (Turso), vector search native | Compatible with SQLite | Edge replication, server mode, distributed reads. Team is migrating focus to TursoDB (Rust rewrite, beta) |

### Tier 3 — Experimental / High Risk

| Engine | Risk |
|--------|------|
| **SochDB** | 2026 project, ~700KB, solo dev?, self-reported benchmarks (60% EM, 2× GraphRAG), zero production adoption, no independent audit |
| **TursoDB** (Rust rewrite) | Beta, not production-ready. libSQL maintainers recommend TursoDB for new projects, but it's not stable yet |

## Independent Benchmark (vecdb-bench, Feb 2026)

Bun + TypeScript, hybrid semantic search (vector + FTS + RRF + rerank),
code indexing RAG + fantasy book RAG. 8B embedding model (4096d vectors).

| Engine | P@5 | NDCG@5 | Avg Latency | Indexing | Combined Score |
|--------|-----|--------|-------------|----------|----------------|
| **SQLite + FTS5 + sqlite-vec** | 0.235 | 0.976 | **0.5ms** | **5ms** | **87.6%** |
| LanceDB | 0.235 | 0.972 | 1.9ms | 17ms | 87.2% |
| DuckDB + VSS + FTS | 0.235 | 0.975 | 19.0ms | 221ms | 82.9% |

Source: https://github.com/lemon07r/vecdb-bench

**Key finding:** Quality is virtually identical across all three with reranker.
Performance is the differentiator — SQLite is 40× faster than DuckDB, 4× faster than LanceDB.

With 8B model (4096d vectors): DuckDB degrades to ~50ms/query. SQLite and LanceDB stay at 1–5ms.

## The Academic Counterargument

arXiv:2605.26252v1 (May 2026) — "Is Agent Memory a Database?"

Argues that **no existing database** (SQLite included) satisfies the 6 correctness
conditions for agent memory (GEM — Governed Evolving Memory):

1. Relevance-driven retention (not FIFO/LRU)
2. Dependency-aware propagation (update fact → cascade to related edges)
3. Graded attenuation (not binary delete/keep)
4. State-modifying retrieval (read should update salience)
5. [C5-C6: additional trajectory-level conditions]

**Practical implication:** The storage engine is not the bottleneck. The *correctness
model* is. GEM is a research abstraction — no production system implements it yet.

## The DuckDB + LanceDB Partnership (May 2026)

DuckDB Labs and LanceDB Inc. announced official partnership (2026-05-21).
DuckDB can now read Lance datasets natively via `lance` extension.
These are complementary, not competing:
- DuckDB = analytics engine
- LanceDB = storage format optimized for AI/vector/hybrid search

Source: https://duckdb.org/2026/05/21/test-driving-lance.html

## Recommendation Matrix

| Use Case | Recommendation |
|----------|---------------|
| Embedded, generalist, zero-deps | SQLite + sqlite-vec + FTS5 |
| Need multimodal (images/video) + vectors | LanceDB |
| Heavy analytics (aggregations, scans) | DuckDB (attach SQLite for OLTP) |
| Production server, all 4 memory types | PostgreSQL + pgvector/pgvectorscale |
| Edge replication, distributed reads | libSQL (Turso) |
| Bleeding-edge embedded all-in-one | SochDB (wait for maturity) |

## sqlite-vec Quick Reference

```bash
pip install sqlite-vec        # Python
npm install sqlite-vec         # Node.js
bun install sqlite-vec         # Bun
```

```python
import sqlite3
import sqlite_vec
from sqlite_vec import serialize_float32

db = sqlite3.connect("agent.db")
db.enable_load_extension(True)
sqlite_vec.load(db)
db.enable_load_extension(False)

# Store
db.execute("INSERT INTO items(text, embedding) VALUES (?, ?)",
           ["fact", serialize_float32([0.1, 0.2, 0.3])])

# Query (cosine distance)
for row in db.execute("""
    SELECT text, vec_distance_cosine(embedding, ?) AS d
    FROM items ORDER BY d LIMIT 5
""", [serialize_float32(query_vec)]):
    print(row)
```

Functions: `vec_distance_cosine`, `vec_distance_l2`, `vec_length`, `vec_add`, `vec_sub`, `vec_quantize_binary`.

**Community fork:** `vlasky/sqlite-vec` adds distance constraints, pagination, optimize command.
Original author (Alex Garcia / asg017) temporarily unavailable as of early 2026.
PyPI package `sqlite-vec` v0.1.9 (Mar 2026) is the original release.

Source: https://alexgarcia.xyz/sqlite-vec/ (docs), https://github.com/asg017/sqlite-vec (repo)

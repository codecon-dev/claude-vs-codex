# Knowledge Graph RAG — State of the Art 2026

> Última atualização: Junho 2026 (sessão HG-Memory audit)
> Cobre: GraphRAG, Hybrid Memory, Agent Memory Systems, Entity Extraction

## Landscape Map (June 2026)

```
GRAPH-RAG FRAMEWORKS                  AGENT MEMORY SYSTEMS
─────────────────────                 ────────────────────
LazyGraphRAG (MSR) ← winner           Zep/Graphiti → temporal KG
HippoRAG → cheap & fast               Mem0 → dual-store (vec+KG)
PathRAG → flow-based pruning          Letta → filesystem-first (74% LOCOMO)
LightRAG → lightweight                Cognee → entity extraction pipeline
GraphRAG (MSR) → $33K→$33 cost cliff  Hindsight → session memory

HYBRID RETRIEVAL                      ENTITY EXTRACTION
─────────────────                     ─────────────────
VGR pattern: Vector→Graph→Rerank      GraphFlow (NeurIPS 2025): beats GPT-4o +10%
Optimal depth: 1-2 hops               LEC-KG: LLM+KGE collaborative
Rerank: vector(40%)+graph(20%)+LLM(40%)
```

## Key Papers (verified)

| Paper | Venue | Key Finding |
|---|---|---|
| 2506.05690 "When to use Graphs in RAG" | ICLR 2026 | GraphRAG can UNDERPERFORM vector RAG; preprocessing matters more than graph structure |
| LazyGraphRAG | MSR 2025 | 0.1% indexing cost of full GraphRAG; community detection at query time |
| 2502.14902 PathRAG | 2025 | Graph-RAG redundancy solved via flow-based path pruning |
| 2405.14831 HippoRAG | 2024 | 10-30x cheaper, 6-13x faster than iterative retrieval |
| 2501.13956 Zep/Graphiti | 2025 | Temporal KG beats MemGPT on DMR; Graphiti open-source engine |
| 2507.03608 Hybrid RAG Benchmark | 2025 | Hybrid GraphRAG outperforms both pure Vector and pure Graph RAG on faithfulness |
| GraphRAG-Bench 2506.02404 | 2026 | Multi-dimensional eval: graph construction + retrieval + generation |
| GraphFlow (NeurIPS 2025) | NeurIPS | Reward factorization for KG-RAG; +10% over GPT-4o |
| DCI Retrieval 2605.05242 | 2026 | Beats ColBERT-v2 + BGE-M3 by 12% on BRIGHT; no offline indexing |
| Lu et al. (2026) Nature 651 | Nature | 7 failure modes of AI research; Mode 2=hallucinated citations |

## The Verdict (May 2026 — "What Actually Won")

1. **Agentic search won over static RAG pipelines** (Boris Cherny/Anthropic: "outperformed everything. By a lot.")
2. **LazyGraphRAG** for document-oriented queries with cost constraints
3. **Graphiti/Zep** for temporal agent memory (provenance + time as first-class dimension)
4. **Hybrid vector+graph** for multi-hop reasoning (NOT pure GraphRAG)
5. **Plain markdown + semantic search** for simple agent memory (Letta: 74% LOCOMO)

## Critical Failure Modes

| Mode | Severity | Mitigation |
|---|---|---|
| Entity resolution errors compound exponentially | **Critical** | Exact + alias + substring matching; quality tracking |
| Extraction errors hardest to detect | High | quality_metrics dict; extraction_timestamp audit trail |
| GraphRAG cost cliff ($33K → $33) | Medium | Lazy indexing; extract on-demand |
| Cypher injection via user input | High | Parameterized queries ONLY; validate depth ranges |
| Vector dim mismatch → silent C-level crash | High | Validate dim before every add/search call |
| Silent exception swallowing | Medium | Log all exceptions; never bare `except: pass` |

## Agent Memory Benchmarks (LOCOMO)

| System | Score | Approach |
|---|---|---|
| Letta (gpt-4o-mini) | 74.0% | Plain filesystem |
| Mem0 graph variant | 68.5% | Vector + KG |
| Zep/Graphiti | 71.2% | Temporal KG |

Key insight: memory quality depends more on context management than retrieval mechanism.

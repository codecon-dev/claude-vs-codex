# Hybrid Graph Memory — Architecture Pattern 2026

> Extraído da construção e auditoria do HG-Memory (Junho 2026)
> Stack: Neo4j 5.x + TurboVec (TurboQuant) + Markdown source of truth

## Architecture: VGR Pipeline (Vector → Graph → Rerank)

```
Markdown files (source of truth, git-versioned)
        │
        ├──► Neo4j ──► Knowledge Graph (entities + relationships + provenance)
        │              ├── Temporal validity (valid_from/valid_until)
        │              ├── Provenance tracking (which doc generated each fact)
        │              └── Aliases for entity resolution
        │
        └──► Embedder ──► TurboVec (16x compressed index, bit_width=4)
                          └── IdMapIndex for external uid mapping

QUERY FLOW:
  1. Embed question → TurboVec top-K (semantic entry point)
  2. Graph traversal from hits → Neo4j depth=N (relational expansion)
  3. Adaptive depth: classify query complexity
     - Simple (entity lookup): depth=1, top_k=5
     - Relational (compare/depends): depth=2, top_k=10
     - Analytical (how/why/explain): depth=3, top_k=15
  4. Reranker: vector_score(40%) + graph_connectivity(20%) + LLM_judge(40%)
  5. Merge + deduplicate → final context
```

## Entity Extraction via LLM

```python
# Prompt template (tested with DeepSeek-chat)
system = """You are an entity and relationship extraction engine.
Output ONLY valid JSON:
{
  "entities": [{"name": "...", "type": "technology|project|concept|...", "description": "..."}],
  "relationships": [{"source": "...", "target": "...", "type": "depends_on|implements|...", "evidence": "..."}]
}"""

# Quality tracking (critical — extraction errors compound exponentially)
ExtractionResult.quality_metrics = {
    'total_entities': N,
    'filtered_invalid_types': M,  # entities dropped due to invalid NodeType
    'extraction_timestamp': float,
}
```

## Entity Resolution (prevents exponential error compounding)

```
Match strategy (ordered):
  1. Exact name match (case-insensitive)
  2. Alias match (entity.aliases vs existing titles)
  3. Substring match (bidirectional)

Critical metric: error_rate^n = correct_multi_hop_probability
  - 85% accuracy → (0.85)^2 = 72% for 2-hop queries
  - 95% accuracy → (0.95)^2 = 90% for 2-hop queries
```

## Security Hardening Checklist

| Check | Status |
|---|---|
| All Cypher queries use `$param` (never f-string user input) | ✓ |
| Integer interpolation validated with range check (depth: 1-10) | ✓ |
| Vector dim validated before every add/search call | ✓ |
| No bare `except: pass` — all exceptions logged | ✓ |
| Neo4j driver uses `verify_connectivity()` before operations | ✓ |
| ISO datetime parsing with explicit error handling | ✓ |

## Common Pitfalls

1. **`AsyncSession.run(cypher, **params)` collision**: If `params` contains a key named `query`, it collides with Neo4j's internal `query` parameter. Rename to `search_text` or similar.

2. **`IdMapIndex.remove(id)` takes scalar, NOT array**: Must loop over individual IDs. Rebuilding `_uid_to_int` reverse map manually.

3. **`IdMapIndex.size` doesn't exist in Python bindings**: Track count manually with `_count` attribute.

4. **Graphiti-core requires OpenAI API key** for all 3 components (LLM + embedder + cross_encoder): For self-hosted setups, use custom LLMEntityExtractor instead.

5. **Neo4j `valid_until=None`**: When reading back from Neo4j, None means "no expiration". Return `datetime | None`, not `utcnow()`.

6. **TurboVec save/load doesn't preserve ID mapping**: `_uid_to_int` dict is lost on load. Must rebuild from source data on reload.

## Integration Pattern: Docker Compose

```yaml
neo4j:
  image: neo4j:5-community
  ports: [7474:7474, 7687:7687]
  environment:
    NEO4J_AUTH: neo4j/adminadmin
    NEO4J_PLUGINS: '["apoc"]'
  healthcheck:
    test: wget --spider http://localhost:7474
```

## Production Hardening (Round 5 — Stress Test + Security)

| Metric | Value |
|---|---|
| 500 nodes batch insert | 7.2s (14.5ms/node) |
| Query 500 nodes | 0.038s |
| 10 concurrent queries | 0.050s |
| 20 open/close cycles | 0 resource leaks |

### Security rules (from audit):
- **Never hardcode passwords**: use `os.environ.get('NEO4J_PASSWORD', default)` 
- **Never hardcode API keys**: use `os.environ.get('DEEPSEEK_API_KEY', '')`
- **Validate `depth` param**: clamp 1-10 before interpolating into Cypher `*1..{depth}`
- **Validate vector dims**: before every `add_vectors()` and `search()` call
- **Log all exceptions**: no bare `except: pass`

### Bilingual research sources (Round 4):
- **PT-BR**: noticiasai.com.br (Grafos de Contexto de Decisão), MemoryGraph UFG (tese doutorado 2024)
- **EN**: ICLR 2026 (2506.05690), LazyGraphRAG, Graphiti/Zep (2501.13956), Letta, sowmith.dev
- **ES**: ecosistemastartup.com (60% agentes enterprise fallan), mbitschool.com (Decision Engineer)

### Key concept: Decision Context Graph
Evolução do KG tradicional — armazena não apenas entidades mas o contexto da decisão:
- Qual prompt/modelo/timestamp produziu a extração
- Linhagem de raciocínio por trás de cada fato
- HG-Memory já tem `provenance`; próximo passo é `decision_context`

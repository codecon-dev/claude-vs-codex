# Exhaustive Multi-Source Academic Search Pattern

> Pattern validated in session 2026-06-04 (Gustavo Michels de Camargo).
> Purpose: when the user asks to exhaust all alternatives across all scientific journals,
> this is the protocol to follow. NOT for simple lookups — for systematic literature
> review / gap confirmation campaigns.

## Trigger

User asks for exhaustive, deep, repeated research across all scientific journals
(paid or free) on a specific topic. Keywords: "pesquisas profundas repetidas vezes",
"até acabar todas as alternativas", "todas as revistas científicas existentes",
"exhaustive search", "systematic literature review".

## Multi-Phase Protocol

### Phase 1 — Parallel Multi-Tool Launch

Launch ALL available search tools simultaneously with diverse query angles:

```
Tool matrix:
  Parallel MCP (mcp_parallel_web_search) — 3-4 search_queries per call
  arXiv MCP (mcp_arxiv_search_papers) — categories + date filters
  Semantic Scholar (mcp_semantic_scholar_search_paper) — year range
  Exa (mcp_exa_web_search_exa) — semantic search
  web_search — site: filters for specific journals

Query diversity rules:
  - At least 1 query targeting the EXACT domain (e.g., "Fabric chaincode LLM")
  - At least 1 query broadening scope (e.g., "Go language vulnerability detection")
  - At least 1 query for methodological angle (e.g., "reproducibility benchmark")
  - At least 1 query with site: filter per major publisher (ACM, IEEE, Springer)
```

### Phase 2 — Rapid Triage & Extraction

From Phase 1 results, identify candidate papers not already in the collection.
Extract abstracts immediately via `mcp_parallel_web_fetch` on arxiv.org/abs/ID.

Red flags that a result is a paper (not a blog/tool):
- URL contains arxiv.org/abs/ or arxiv.org/pdf/
- URL contains dl.acm.org/doi/, link.springer.com/article/, sciencedirect.com/science/article/
- URL contains github.com + "paper" or "proceedings" in description

### Phase 3 — Download & Catalog

Download all candidate PDFs:
```bash
cd /path/to/pdfs/arxiv
for id in ID1 ID2 ID3; do
  curl -sL -o "${id}.pdf" "https://arxiv.org/pdf/${id}"
done
```

For non-arxiv papers with paywalls, add to tracking document.

### Phase 4 — Iterative Deepening (Repeat Until Saturation)

After Phase 1-3, re-search with refined queries based on what was found.
Continue until:
- 3+ consecutive queries return only already-known papers
- OR rate limits are hit on all tools
- OR user stops the campaign

### Phase 5 — Gap Confirmation & Documentation

After all searches exhausted:
1. Categorize all new papers by domain relevance
2. Confirm or refute the original gap hypothesis
3. Count how many papers exist in the target niche (should be near zero for a genuine gap)
4. Document in a structured findings file with abstract summaries

## Tool Fallback Chain

| Failure | Fallback |
|---------|----------|
| arXiv MCP HTTP 429 | `web_search` with `site:arxiv.org` + query, then `web_extract` |
| Semantic Scholar HTTP 429 | Same query via `web_search` |
| Parallel MCP timeout | `web_search` with same query |
| Paywall (IEEE, Springer) | Add to tracking doc, note for institutional VPN access |

## Rate Limit Awareness

- arXiv: ~1 req/min. When 429, wait 60s. Fallback: web_search site:arxiv.org
- Semantic Scholar: 429 → wait and retry or use web_search
- Parallel MCP: no hard rate limit observed in practice
- Exa: generous limits

## Key Discovery Resources

- **Awesome-LLMs-for-Vulnerability-Detection** (github.com/huhusmang): 87+ papers curated index
- **LLM-vuln-research-explorer** (github.com/Vulnalign): Interactive visualization of papers
- **Awesome-AI-Security-Benchmarks** (github.com/EvanThomasLuke): All major security benchmarks for LLMs

## Anti-Patterns

1. **Single-tool search**: Never rely on just one search tool. The arXiv MCP alone will miss IEEE/ACM/Springer paywalled papers.
2. **Single query angle**: One query string will miss papers using different terminology (e.g., "transformer model" vs "language model" vs "LLM").
3. **No site filters**: Generic web_search without site:dl.acm.org, site:ieeexplore.ieee.org, etc. returns noise.
4. **Stopping too early**: After the first round, re-search with terms found in new papers. The second round often surfaces papers that the first missed because they use different vocabulary.

## Session Evidence

Session 2026-06-04: Chaincode Fabric + LLM security research.
- Phase 1: 5 parallel tool calls, 15+ queries
- Phase 2: 6 papers extracted immediately
- Phase 3: 13 PDFs downloaded, 4 paywalls documented
- Phase 4: 3 additional rounds of refined searches
- Phase 5: Gap confirmed — only 1 other paper applies transformers to chaincodes, none use frontier LLMs
- Total: ~18 new papers found, collection grew from 37 to 55+

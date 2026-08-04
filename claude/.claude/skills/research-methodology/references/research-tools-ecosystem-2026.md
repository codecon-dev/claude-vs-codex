# Research Tools Ecosystem for Coding Agents (SOTA 2026)

> Reference compilado durante sessões 2026-06-05 a 2026-06-09.
> Documento principal: `~/.config/opencode/docs/pesquisas/research-tools-coding-agents-sota-2026.md`

## Version History

| Versão | Data | Abordagem | Tamanho | Status |
|---|---|---|---|---|
| v1.0-v1.6 | Jun 5-8 | MCP orchestration: 16 ITEMs, 8 anti-patterns, 30 refs | ~75KB | Descartada — foco em orquestração de MCPs externos |
| v2.0-v2.1 | Jun 9 | Rust+napi-rs implementation guide: Cargo.toml, lib.rs, index.ts | ~34KB | **REJEITADA pelo usuário** — "puro código, não exploração de ideias" |
| v3.0-v3.2 | Jun 9 | Conceptual exploration: 6 seções, 12 papers, 21 refs, zero código | ~26KB | ✅ **APROVADA** |

## Lesson: Document Type Distinction

**Documento de pesquisa SOTA (state of the art):**
- Explora técnicas, mecanismos, e ideias da literatura
- Fundamenta-se em papers, benchmarks, e análises de ecossistema
- ZERO código — conceitos, não implementação
- Formato: seções conceituais, tabelas comparativas, anti-padrões

**Documento de implementação:**
- Descreve arquitetura, código, e estruturas de arquivo
- Fundamenta-se em APIs, crates, e padrões de código
- Código real — implementação, não exploração
- Formato: code blocks, diagrams, file trees

**Regra:** Um documento não pode ser os dois. A fusão produz o pior de ambos.

## Key Papers (v3.2.0 Reference List)

1. REVEAL (Tariq & Kementchedjhieva, FEVER 2026) — Weighted multi-query RRF
2. SourceCheckup (Wu et al., Nature Comms 2025) — 50-90% LLM claims unsupported
3. Gaia2 (Froger et al., ICLR 2026) — Temporal reasoning failure (GPT-5 42.1%)
4. Agent Skills (Xu et al., arXiv:2602.12430v3) — Progressive disclosure
5. DeepRAG (ICLR 2026) — MDP-based adaptive retrieval (+25.41% accuracy)
6. Question Decomposition for RAG (arXiv:2507.00355) — Sub-question retrieval
7. Agent Hallucination Survey (Lin et al., 2026) — 18 causas de alucinação
8. FactSelfCheck (EACL 2026) — Fact-level hallucination detection (AUC-PR 93.41)
9. Agentic KGs (arXiv:2604.14220) — 70% melhoria sobre vector RAG
10. GRAPHAGENTS (arXiv:2602.07491) — Graph-based agent collaboration
11. AGENTIC-KG (arXiv:2605.01680) — Dynamic KGs
12. BrowseComp-Plus (ACL 2026 Main) — Disentangled search agent evaluation

## MCP Governance Update (Jun 2026)

- MCP migrated from Anthropic to **Agentic AI Foundation (AAIF)** / Linux Foundation
- MCP Dev Summit North America (Apr 2026): positioned as "enterprise infrastructure"
- MCP Spec RC (2026-07-28): stateless protocol, extensions, MCP Apps, JSON Schema 2020-12

## Anti-Patterns Discovered

1. **Code-Implementation Drift** — conceptual doc becomes implementation guide
2. **Single-Source Fallacy** — relying on one API (arXiv-only bias)
3. **Citation Fabrication** — 50-90% of LLM claims unsupported (SourceCheckup)
4. **Spurious Consensus** — reporting debate as consensus
5. **Context Overload** — extracting full content of 20+ papers
6. **Recency Blindness** — citing 2019 papers as current in fast-moving fields
7. **Auth-Wall Ignorance** — assuming all sources are HTTP GET accessible
8. **No Evidence Persistence** — transient research, no cross-session memory
9. **Over-Engineering Pre-Validation** — configuring 5 APIs before starting simple

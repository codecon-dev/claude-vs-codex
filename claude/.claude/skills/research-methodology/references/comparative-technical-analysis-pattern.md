# Comparative Technical Analysis Pattern

## Overview

When the user asks to analyze a third-party repository, compare it with SOTA
literature, and identify opportunities to contribute their own prior art —
produce a structured technical document with ITEM blocks and convert to PDF
using the `engenharia` style.

This pattern combines: deep repo analysis (clone → read source → map
architecture) + SOTA research (check user's existing research documents) +
comparative analysis (feature matrix) + structured recommendations (ITEM
blocks with dependencies, origin, implementation, impact).

## When to Use

- User asks "explique como funciona o repositorio X" followed by "compare com
  SOTA e minhas ideias"
- User wants to evaluate a third-party project for forking/contribution
- User has prior art (plugins, papers, documents) and wants to identify what
  could be upstreamed
- Output target is a reference document (markdown + PDF)

## Workflow (5 Phases)

### Phase 1 — Deep Repo Analysis

1. Clone the repo shallow (`git clone --depth 1`)
2. Map directory structure: `find ... -type f | head -80`
3. Read build files (`pyproject.toml`, `Cargo.toml`, `package.json`)
4. Read architecture docs (`wiki/ARCHITECTURE.md`, `README.md`)
5. Read key source modules (core pipeline, compression, cache, proxy)
6. Count files: Python vs Rust vs other
7. Identify stack: dependencies, toolchain, build system

### Phase 2 — SOTA Research

1. Check user's existing research documents first
   (`~/.config/opencode/docs/pesquisas/`, `~/.hermes/skills/*/references/`)
2. Search for 2026 papers on the topic (arXiv, Semantic Scholar)
3. Cross-reference: does the repo implement techniques from the literature?
4. Identify gaps: what does the literature mention that the repo doesn't have?

### Phase 3 — User's Prior Art Analysis

1. Read user's plugin/repository source code
2. Map modules to functionality (compression, cache, routing, etc.)
3. Identify unique ideas not present in the third-party repo
4. For each idea, locate the exact source file and function

### Phase 4 — Structured Comparison Document

Use the `engenharia` style's CSS classes for structured blocks:

```markdown
## ITEM N: Title

<div class="item-header">

### ITEM N: Title

</div>

<div class="deps">

**↓ Depende de:** ...
**↑ Habilita:** ...

</div>

<div class="origem">

**Origem:** `path/to/source.rs` — description.

</div>

**Problema:** What the third-party repo currently lacks.

**Solução proposta:** How the user's idea solves it.

<div class="implementacao">

**Como implementar:** Specific integration steps.

</div>

<div class="impacto">

**Impacto:** Quantitative estimate.
**Esforço:** Low/Medium/High — justification.
**Risco:** Low/Medium/High — mitigation.

</div>
```

### Phase 5 — PDF Generation

```bash
python3 ~/.hermes/skills/productivity/markdown-to-pdf/scripts/convert.py \
  -i documento.md -s engenharia \
  -t "Title" -a "Author" \
  --version "v1.0" --toc --number-headings
```

## Document Structure Template

```
# Title
## Subtitle
<div class="capa-meta">Version | Date | Author</div>
---
## Índice
1. Resumo Executivo
2. [Repo]: Arquitetura e Diferenciais
3. Taxonomia SOTA [Year]
4. Onde [Repo] está Além do SOTA
5. Oportunidades de Contribuição (ITEM blocks)
6. Tabela Comparativa Final
7. Sinergias Técnicas
8. Roadmap Proposto (3 fases)
9. Fontes
```

## CSS Classes Reference (engenharia style)

| Class | Purpose | Example use |
|---|---|---|
| `.capa-meta` | Document metadata block | Version, date, author |
| `.metodologia` | Methodology/research approach box | Gray background, blue left border |
| `.item-header` | Section header with visual weight | Blue left border, gray background |
| `.deps` | Dependency graph block | "↓ Depende de / ↑ Habilita" |
| `.origem` | Origin/source block | File path + description |
| `.implementacao` | Implementation guide block | "Como implementar" with blue background |
| `.impacto` | Impact metrics block | Green left border for metrics |
| `.fontes` | Sources/citations block | Small gray text, dotted top border |
| `.framework` | Framework/decision table | Dark header, zebra striping |

## Pitfalls

1. **Don't fabricate claims without source.** Every factual claim must be
   traceable to a read_file or web_extract. The document has 16+ source
   citations — each one was verified.
2. **Don't skip the user's existing research.** The user has ~50 research
   documents in `~/.config/opencode/docs/pesquisas/`. Check there first
   before searching externally.
3. **ITEM blocks need all 5 sections.** Skipping `deps`, `origem`, or
   `implementacao` makes the document less actionable.
4. **Use `engenharia` style, not `tecnico`.** `engenharia` is for internal
   engineering documents (brainstorms, comparative analysis). `tecnico` is
   for external consulting reports.
5. **Roadmap phases should be time-boxed.** Weeks, not vague "Phase 1, 2, 3".
   Each action should have effort, impact, and risk columns.
6. **Check wiki/README after code audits.** The directory structure and source
   code reveal the pipeline architecture, but the documentation (wiki/,
   README.md) often covers features that aren't obvious from file layout.
   Example: HierarchicalMemory, `headroom learn`, latency benchmarks, and
   the TypeScript SDK were all documented in wiki/README but missed in the
   initial code-only analysis (v1.0–v4.0). Added in v5.0 after checking wiki/.
7. **Verify diagrams against prose after corrections.** When correcting a
   factual claim in the prose (e.g., CCR marker format in v4.0), the same
   error may survive in ASCII diagrams embedded in the document. Check both.
   Found in v6.0: diagram still showed `[CCR:hash]` after prose was fixed.
8. **Multi-round auditing discovers errors in layers.** Don't try to find
   everything in one pass. Round 1 finds factual errors (names, versions),
   Round 2 finds architectural errors (retired components), Round 3 finds
   precision errors (API semantics), Round 4 finds coverage gaps (missing
   features). Each round needs a different kind of attention.

## Phase 6 — Source Code Cross-Reference Audit (ANTES da versão final)

**Quando o documento gerado contém claims sobre código fonte de projetos
terceiros, executar auditoria sistemática ANTES de entregar a versão final.**

Este protocolo detectou 3 erros factuais críticos no documento Headroom v1.0
que teriam passado despercebidos sem cross-reference contra código real.

### Procedimento

1. **Identificar claims verificáveis:** percorrer o documento e extrair toda
   afirmação factual sobre nomes de classes, módulos, arquivos, estratégias,
   dependências, caminhos de arquivo.

2. **Para cada claim, verificar com `read_file` ou `search_files` no
   diretório clonado do projeto analisado:**
   - Nomes de classes → `search_files` com `class ClassName`
   - Caminhos de módulo → verificar existência com `find` ou `search_files`
   - Estratégias/enums → ler o arquivo de tipos/constantes
   - Dependências → verificar no `pyproject.toml`/`Cargo.toml`
   - Contagens de arquivos → `find ... -name '*.py' | wc -l`

3. **Para claims sobre papers acadêmicos, verificar via arXiv MCP API:**
   - `mcp_arxiv_search_papers` com query relevante
   - `mcp_arxiv_get_abstract` para confirmar título, autores, data
   - NUNCA assumir venue (\"ICLR 2026\") sem verificar — o arXiv mostra
     a data real de publicação e o venue pode ser diferente

4. **Marcar cada claim no documento com indicador de verificação:**
   - `[V]` = verificado no código fonte este turno (com path e linha)
   - `[I]` = inferido de código verificado (com base explícita)
   - `[?]` = não verificado (adicionar ressalva ou remover)

5. **Corrigir discrepâncias imediatamente.** NÃO acumular correções para
   depois. Se encontrou 1 erro, corrija — depois continue auditando.

### Tipos de Erro Detectados (Sessão 2026-06-15, 5 rodadas)

A auditoria de 5 rodadas revelou uma **taxonomia de 4 fases de erros** que
emergem em ordem de profundidade — cada rodada adicional de CRITIC+Reflexion
descobre uma classe diferente de erro:

| Rodada | Fase | Tipo de erro | Exemplos da sessão |
|---|---|---|---|
| 1 (v1→v2) | **Factual** | Nomes de classes, frameworks, enums, venues de papers | CodeCompressor→CodeAwareCompressor, Actix→axum, LOGS→ClusterSample |
| 2 (v2→v3) | **Arquitetural** | Componentes retirados, pipeline real, stack técnica | ContextManager RETIRED, tree-sitter é Python não Rust |
| 3 (v3→v4) | **Precisão** | Semântica de API, formatos exatos, version-specific changes | TOIN é observation-only, CCR usa marcador descritivo, Kompress v2-base int8 |
| 4 (v4→v5) | **Cobertura** | Features ausentes no documento, sistemas paralelos | Memory, Learn, TypeScript SDK, latency benchmarks |
| 5 (v5→v6) | **Residual** | Diagramas desatualizados, omissões marginais | Diagrama ASCII com formato antigo, ImageCompressor não listado |

**Princípio:** Cada rodada de auditoria foca naturalmente em uma camada mais
profunda. Tentar comprimir as 4 fases em 1-2 rodadas produz documento inferior
(ver pitfall \"Round compression\" no SKILL.md).

### Evidência de Eficácia

Sessão 2026-06-15: auditoria do documento Headroom v1.0 → v2.0 (rodada 1):
- 3 claims verificadas contra `headroom/transforms/__init__.py`, `Cargo.toml`,
  `crates/headroom-core/src/transforms/smart_crusher/types.rs`
- 5 papers verificados via `mcp_arxiv_search_papers` e `mcp_arxiv_get_abstract`
- 3 erros factuais críticos corrigidos (axum, CodeAwareCompressor, ClusterSample)
- 1 paper confirmado real (ContextBudget, arXiv:2604.01664)
- 1 venue corrigido (ACON: arXiv Out 2025, não ICLR 2026)
- 1 paper adicionado (AgentSwing, arXiv:2603.27490)
- Documento final: 1003 linhas, 48KB → PDF 159KB

Sessão 2026-06-15: auditoria v2.0 → v3.0 (rodada 2):
- Achado crítico: ContextManager RETIRED no Phase B PR-B1 — `headroom/proxy/server.py:594-598`
  reporta `_context_manager_status = "passthrough"`. Estratégia atual é live-zone-only
  compression — NUNCA drop de mensagens. Isso invalidou claims nas seções 2, 3, 5 e 6.
- Achado estrutural: Headroom usa `tree-sitter-language-pack` (Python), NÃO crates Rust
  individuais. O workspace `Cargo.toml` não tem tree-sitter crates. Plugin tem 14 crates Rust.
- 2 papers SOTA 2026 adicionados: Parallel Context Compaction (2605.23296), PolyKV (2604.24971)
- Pipeline diagram corrigido: CacheAligner (disabled) → ContentRouter (único motor)
- Tabela comparativa atualizada: "Context pruning | ❌ (retirado no Phase B PR-B1)"
- Documento final: 870 linhas, 39KB → PDF 147KB

**2026-06-15 v7.0:** Sixth round — convergence confirmed. Only 1 marginal correction.
- Found module count off-by-one: plugin `gustavo-style-core` has 28 modules (not 27),
  verified via `lib.rs:24-51` pub mod declarations (agent_memory through worktree_isolation)
- Found SharedContext feature documented in wiki but not mentioned in document
- Found MCP server exposes 3 tools: headroom_compress, headroom_retrieve, headroom_stats
- No architectural, factual, or precision errors found — document is converged
- Key insight: after 5 rounds, remaining errors are count mismatches and missing
  documentation summaries — the structural analysis is complete
- Output: `~/Documentos/headroom-analise-comparativa-sota-2026.md` (945 lines, 43KB) → PDF (159KB)

**2026-06-15 v6.0:** Fifth round — marginal corrections only. Document converges.
- Found 1 residual error: diagrama ASCII ainda usava formato `[CCR:hash]` antigo
  (corrigido na prosa desde v4.0, mas diagrama ficou desatualizado)
- Added ImageCompressor to compressors list (was missing)
- Added TypeScript SDK file count (61 files, verified via `find sdk/typescript -type f | wc -l`)
- Updated version to v6.0 (5 rodadas CRITIC + Reflexion)
- Key insight: quando o documento converge (1 erro/rodada), auditorias adicionais
  encontram apenas resíduos de sincronização entre prosa e diagramas
- Output: `~/Documentos/headroom-analise-comparativa-sota-2026.md` (942 lines, 43KB) → PDF (158KB)

**2026-06-15 v5.0:** Fourth round — coverage gaps filled.
- Found Headroom Memory system completely undocumented: HierarchicalMemory, cross-agent
  sharing, hierarchical scoping, temporal versioning, memory bubbling, LLM-mediated dedup
- Found `headroom learn` feature undocumented: offline failure learning, success correlation
- Found latency benchmarks in wiki undocumented: 93% avg reduction, 11/12 net latency win
- Found TypeScript SDK undocumented (npm package, 61 files, adapters for 4 providers)
- Added section 2.8 (Memory & Learn) with full detail and latency table
- Key insight: verificar `wiki/` e `README.md` depois das auditorias de código —
  documentação cobre features que não são óbvias da estrutura de diretórios

**2026-06-15 v4.0:** Third round — API semantics and precision corrections.
- Found TOIN is observation-only (PR-B5): `get_recommendation()` retired
- Found CCR marker format: descriptive text not bracket shorthand
- Found Kompress switched to v2-base with weight-only int8 ONNX in v0.25.0
- Key insight: even internal APIs can be retired — check status flags in code
  (`_context_manager_status = "passthrough"`, DeprecationWarning on `get_recommendation()`)

## Reference Sessions

**2026-06-15 v4.0:** Third round CRITIC + Reflexion — API semantics and documentation detail audit.
- Found TOIN is observation-only (PR-B5): `get_recommendation()` retired, learning is offline batch
- Found CCR marker format: descriptive text `[N items compressed to M. Retrieve more: hash=abc123]`, not bracket shorthand
- Found Kompress switched to v2-base with weight-only int8 ONNX in v0.25.0 (CHANGELOG #799)
- Corrected TOIN description across sections 2.5, 2.7 (removed), 4.2 (added observation-only detail)
- Corrected CCR format in section 2.5
- Updated Kompress entry in stack table (section 2.2)
- Key insight: even internal APIs can be retired — check status flags (`_context_manager_status = "passthrough"`, `get_recommendation()` returning None with DeprecationWarning)

**2026-06-15 v3.0:** Full two-round CRITIC + Reflexion audit complete.
- Found ContextManager retired in Phase B PR-B1 (critical architecture error in v2.0)
- Found tree-sitter is Python package not Rust crates in Headroom
- Added 2 papers: Parallel Context Compaction (arXiv:2605.23296), PolyKV (arXiv:2604.24971)
- Pipeline simplified to CacheAligner (disabled) + ContentRouter
- Output: `~/Documentos/headroom-analise-comparativa-sota-2026.md` (870 lines, 39KB) → PDF (147KB)

**2026-06-15 v2.0:** Headroom audit after first cross-reference round.
- Cloned `chopratejas/headroom` v0.25.0 (3200 files, 359 Python + 175 Rust)
- Audited all factual claims against source code (read_file/search_files)
- Verified 5 papers via arXiv MCP API (get_abstract/search_papers)
- Found 3 critical errors in v1.0: axum→Actix-web, CodeAwareCompressor→CodeCompressor, ClusterSample→LOGS
- Output: `~/Documentos/headroom-analise-comparativa-sota-2026.md` (1003 lines, 48KB) → PDF (159KB)

**2026-06-15 v1.0:** Initial Headroom vs SOTA analysis.
- Produced 6 ITEM blocks, 14-row comparison table, 3-phase roadmap
- Output: `~/Documentos/headroom-analise-comparativa-sota-2026.md` (690 lines, 28KB) → PDF (121KB)

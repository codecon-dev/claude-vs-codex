---
name: academic-literature-review
description: "Systematic SOTA literature search and paper improvement methodology."
triggers:
  - "literature review"
  - "estado da arte"
  - "SOTA"
  - "state of the art"
  - "find related papers"
  - "improve my paper with literature"
  - "compare against related work"
  - "what papers should I cite"
  - "literatura relacionada"
  - "melhor artigo com literatura"
  - "pesquise a fundo"
  - "pesquisa profunda"
  - "pesquisa multi-camadas"
  - "deep investigation"
  - "discover all mechanisms"
  - "multi-layer research"
  - "estude e valide"
  - "investigue"
  - "descubra online"
---

# Academic Literature Review and Paper Improvement

Systematic workflow for searching state-of-the-art literature and using it
to improve an academic paper.

## When to Use

- User asks to find related work for a paper
- User asks to improve a paper based on SOTA literature
- User asks "what's missing from my related work section"
- User asks to validate claims/gaps against current research

## Workflow (7 Steps)

### Step 1: Read the Target Article

Read the full article first. Extract:
- Title, key claims, contributions (numbered)
- Research questions
- Related work section (which papers are already cited)
- Gap claim (what the paper says is novel)
- Metrics used (what they measure and how)
- Validation methodology

### Step 2: Formulate Multi-Axis Queries

For niche/novel topics, the exact combination won't exist in literature.
Search across MULTIPLE AXES:

- Axis A: The exact topic (e.g., "Hyperledger Fabric chaincode security LLM")
- Axis B: Broader methodology (e.g., "multi-agent LLM vulnerability detection")
- Axis C: Evaluation/comparison papers (e.g., "open-weight LLM SAST comparison")
- Axis D: Domain-specific but without LLM (e.g., "Hyperledger Fabric static analysis")

For each axis, use arXiv MCP tools with date filters to target recent work
(12-18 months is typical for a paper targeting publication).

### Step 3: Batch Search

Use `mcp__arxiv__search_papers` for ALL axes in PARALLEL. Each query should:
- Use quoted phrases for exact matches
- Filter by relevant categories (cs.CR, cs.SE, cs.AI, cs.MA)
- Set date_from to capture recent work
- Use max_results=15 to get good coverage

DO NOT search only the exact topic. The most impactful related work
often comes from adjacent fields using similar methodology on different
targets.

### Step 4: Screen with Abstracts

Use `mcp__arxiv__get_abstract` to screen top candidates. Screen for:
- Relevance to methodology (not just domain)
- Evaluation rigor (metrics, sample size, statistical tests)
- Date (prefer 2026 for current SOTA)
- Venue (conference is better than arXiv-only)

### Step 5: Download and Read

Use `mcp__arxiv__download_paper` to get full text of screened papers.
Read the key sections: abstract, methodology, results, limitations.
Look for:
- Metrics you should adopt
- Validation methods you're missing
- Claims that confirm or contradict your gap
- Pitfalls they encountered that you can cite

### Step 6: Map to Article Sections

For each paper, identify which section of the target article it impacts:
- Related Work: Must-cite papers that fill gaps in the related work table
- Method: Papers that validate your methodological choices
- Results: Papers that establish metric standards (CI, statistical tests)
- Limitations/Future Work: Papers that suggest extensions

### Step 7: Produce Prioritized Report

Output format:
- Section-by-section improvements
- Priority levels (ALTA, MEDIA, BAIXA)
- Estimated effort
- Exact paper references (arXiv ID, title, venue)
- Specific lines/sections in the article to modify

## Key Pitfalls

### PITFALL 1: Searching only the exact topic

For a paper on "LLM + HLF chaincode security", searching only those terms
finds ZERO papers. The most relevant methodology paper (3+1 Heterogeneous
2604.21282) was found via "multi-agent vulnerability detection" on an
entirely different domain but identical methodology. Always search 4+ axes.

### PITFALL 2: Trusting abstracts alone

Abstracts don't reveal metric rigor. A paper can have a great abstract but
lack bootstrap CI, balanced classes, or statistical tests. Download and
read the methodology section before citing.

### PITFALL 3: Missing the evaluation standard

The paper that sets the evaluation standard for your field may not mention
your domain at all. 3+1 Heterogeneous (2604.21282) uses C/C++ NIST Juliet
Test Suite but establishes the standard for bootstrap CI, McNemar's test,
MCC, FPR per-category. All directly applicable to Go chaincode evaluation.

### PITFALL 4: Confirming the gap without quantifying it

"Zero papers found" is useful but insufficient. Report:
- How many papers were screened
- Which adjacent fields have activity
- What the closest papers do differently

## Tool Notes

- `mcp__arxiv__search_papers`: Primary search. Use categories + date_from.
- `mcp__arxiv__get_abstract`: Screen before downloading. Saves tokens.
- `mcp__arxiv__download_paper`: Full text. Large papers will be truncated.
- `web_search_read`: Use for non-arXiv sources (conference proceedings).

## Output Convention

Reports go to `results/relatorio-melhorias-<paper-slug>.md` in the project
root; para PDF, converter via `Bash` com `pandoc` (nao ha skill markdown-to-pdf instalada)
When a `batch_edit` with multiple operations fails, it may report the error as an unhandled exception instead of a clean rollback message. Catch and retry individual patches in sequence, or use Edit() for each edit separately.

Deep Investigation Mode
========================

A `literature-review` is defined as a set of tasks that are NOT paper-improvement.
Use this branch when the user asks you to **investigate a topic from scratch** —
discover all mechanisms, techniques, and architecture — and produce a comprehensive,
referenced, auditable document. This is the *Deep Investigation* mode.

Trigger detection: if the query includes imperative research verbs
("pesquise online", "estude a fundo", "discover all", "investigue",
"find all mechanisms", "pesquisa profunda") → use this mode.

Workflow (6 Phases)

Phase 1 — Parallel Source Discovery (expansão, não filtro)
  Em paralelo, executar 4-6 buscas independentes no WebSearch com
  variações de query para maximizar cobertura. NÃO filtrar cedo —
  primeiro descubra o que existe.
  Para cada fonte promissora, extrair conteúdo com web_smart_read
  (max_tokens=8192) para capturar o máximo de detalhes.

Phase 2 — Multi-Camada Leitura (profundidade progressiva)
  Para cada fonte da Fase 1, aplicar 3 níveis de profundidade:
    Nível 1: Overview — web_smart_read ou WebFetch para entender
      o que a fonte cobre e sua relevância
    Nível 2: Detalhamento — reler seções específicas com
      web_read_section ou web_smart_read com query_context
    Nível 3: Cross-reference — confirmar claims contra outras fontes
      independentes. Se uma claim aparece em 3+ fontes, marcar como
      [V] verificada. Se aparece em 1 fonte, marcar como [?] incerta.
  Para papers acadêmicos: download via mcp__arxiv__download_paper e
  leitura das seções Methodology/Results/Limitations.

Phase 3 — Síntese Estruturada
  Organizar achados em documento markdown com:
    - Seções numeradas (hierarquia clara)
    - Tabelas comparativas para dados multi-dimensionais
    - Referências numeradas (formato: [1], [2]... mapeadas ao final)
    - Claims factuais com marcadores de confiança: [V], [I], [?]
    - Blocos de código para exemplos técnicos
    - Diagramas conceituais em ASCII quando relevante
  Estrutura típica:
    1. Contexto e Motivação
    2. Arquitetura Geral
    3. Subsistemas (um por seção, ordenados por importância)
    4. Comparações (cross-system, gaps)
    5. Lições e Aplicações
    6. Referências (numeradas, com URLs/DOIs)

Phase 4 — Auditoria de Claims
  Para cada claim factual no documento:
    - READ o fonte original confirmando que a claim existe
    - Se NÃO confirmar: remova ou adicione ressalva explícita
    - Se for inferência (não explícita): marque [I] com a base
  Este passo é CRÍTICO — o gate de qualidade pré-output
  (SOUL.md) exige que toda claim factual seja verificável.

Phase 5 — PDF Delivery
  Converter para PDF via `Bash` com `pandoc` (nao ha skill markdown-to-pdf), estilo
  `engenharia`, flags --toc --number-headings. Se o skill não estiver
  disponível, usar weasyprint diretamente:
    markdown.markdown(input, extensions=[fenced_code,codehilite,tables,toc,smarty])
    → weasyprint.HTML(string=html).write_pdf(path)

Phase 6 — Salvar em docs/
  O documento final (.md + .pdf) deve ser salvo em `docs/` do
  projeto relevante. O .md é o formato auditável pelo usuário;
  o .pdf é o formato de leitura.

Pitfalls Específicos

1. PARALELISMO ANTES DE FILTRO: NÃO filtrar resultados cedo demais.
   A primeira rodada de buscas deve ser EXPANSIVA (4-6 buscas, 10
   resultados cada). Filtrar e aprofundar apenas na Fase 2.

2. CONTAMINAÇÃO DE CONTEXTO: Sessões com 25+ fontes consomem muito
   contexto. Usar Agent para subagentes de leitura em paralelo
   quando o número de fontes exceder ~8. Aguardar TODOS os subagentes
   retornarem antes de sintetizar — NUNCA afirmar completude enquanto
   há subagentes em flight.

3. NUNCA INVENTAR REFERÊNCIAS: Toda claim factual no documento final
   deve ter uma fonte verificável no texto. Se uma informação veio
   de múltiplas fontes, cite as principais. Se veio de inferência,
   marque [I].

4. CONSIDERAÇÕES LEGAIS: Se o documento cobre código fonte vazado
   (ex: Claude Code leak), mencionar o contexto do vazamento e que
   as fontes são de domínio público / análises de terceiros. NUNCA
   incluir código proprietário diretamente.

5. PDF CONVERSION: Se `md-to-pdf` ou `weasyprint` falharem, verificar
   dependências (pip install markdown weasyprint). O weasyprint
   requer fontes Liberation (fonts-liberation no Ubuntu). Se tudo
   falhar, entregar apenas o .md e reportar o blocker.

6. PREENCHER LACUNAS: Se a pesquisa revelar que "não há documentação
   sobre X", documentar como achado, não como falha. Ausência de
   evidência é evidência de ausência quando a busca foi exaustiva.
   Reportar quantas fontes foram consultadas e o escopo da busca.

References

- `references/deep-investigation-report-methodology.md`: Metodologia
  completa com template de documento, estratégias de busca paralela,
  e checklist de auditoria de claims. Baseado na sessão de pesquisa
  sobre o Claude Code leak (Jun 2026, 25+ fontes).
- `references/literature-improvement-workflow.md`: Detailed session
  example with the Glauco CNSM 2026 article, including all queries used,
  papers found, and the full improvement mapping.

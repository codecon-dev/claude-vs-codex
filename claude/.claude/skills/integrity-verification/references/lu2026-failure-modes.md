# Lu et al. (2026) — Failure Modes Knowledge Bank

> **Fonte primária:** Lu, C. et al. (2026). Towards end-to-end automation
> of AI research. *Nature* 651, 914-919. doi:10.1038/s41586-026-10265-5
>
> **Seções relevantes:** Limitations section, Figure 2 (examples of failures
> in The AI Scientist's own accepted paper), Supplementary Information
> A.2.9 (debugging traces).

Este documento condensa as descobertas do paper que fundamentam os 7 modos
de falha do `integrity-verification`. Use como referência rápida ao executar
o gate — cada modo inclui a citação exata do paper e o contexto original.

---

## Por que este paper é relevante

The AI Scientist (Lu et al., 2026) foi o primeiro sistema de pesquisa
autônoma com IA a passar por blind peer review (ICLR 2025 workshop, score
6.33/10 vs workshop average 4.87). A seção de Limitations do paper documenta
os modos de falha que o sistema exibiu — e que se aplicam igualmente a
workflows humano-IA.

Citação-chave da seção Limitations:

> "A hallucinated experimental result reads the same as a real one. A
> shortcut-relying result reads the same as a genuine generalization. A
> methodology section describing experiments that were never actually run
> reads the same as a faithful account."

---

## Evidências do Paper por Modo

### Modo 1 — Implementation Bug Passing AI Self-Review

**Fonte:** Supplementary A.2.9

> "Supplementary A.2.9 traces show The AI Scientist repeatedly accepting
> experimental runs that had silent crashes or numerical instabilities
> because the top-level metric 'looked reasonable'."

**Figura 2 do paper:** Mostra um revisor do ICLR capturando um caso em
que a análise principal do paper dependia de um setup que o código não
implementava.

### Modo 2 — Hallucinated Citation

**Fonte:** Limitations section

> "The AI Scientist pipeline includes a Semantic Scholar citation check to
> suppress this mode, acknowledging it as a primary failure class."

**Extensão:** PaperOrchestra (Song et al., 2026) adicionou verificação
two-phase: web search discovery + Semantic Scholar API com Levenshtein
>= 0.70 title matching.

### Modo 3 — Hallucinated Experimental Result

**Fonte:** Limitations section (parágrafo sobre automated reviewing)

> "Lu et al. specifically flag 'hallucinated experimental results' as a
> Limitation, noting that automated reviewing struggles to detect them
> because the reviewer has no access to the underlying runs."

### Modo 4 — Shortcut Reliance

**Fonte:** Figure 2b

> "Figure 2b shows this exact case — The AI Scientist proposed a method,
> tested it on colour-biased MNIST, got high accuracy, and wrote a paper
> claiming the method 'solved' the task. A reviewer caught that the method
> was exploiting the colour shortcut, not learning the digit shape. The
> paper was revised."

### Modo 5 — Implementation Bug Reframed as Novel Insight

**Fonte:** Limitations section (compound failure mode)

> "Lu et al. identify this as a compound failure mode — it requires Mode 1
> (the bug) plus a writing-stage error in which the AI's narrative generator
> accepts the bug's output as real and builds a story around it. The paper
> reads *more* interesting than a bug-free version would have."

### Modo 6 — Methodology Fabrication

**Fonte:** Limitations section (writing stage disconnect)

> "Lu et al. note that the writing stage of The AI Scientist sometimes
> produced Methods text that was disconnected from the actual hyperparameter
> log. They added a cross-check against the experiment run config to
> mitigate this."

### Modo 7 — Frame-Lock at Early Pipeline Stage

**Fonte:** Figure 3a

> "Figure 3a traces The AI Scientist's agentic tree search and shows that
> most failed papers failed at Stage 2 (hyperparameter tuning) — the agent
> committed to a direction early and could not recover."

---

## Taxonomia: 7-Type AI Research Hallucination

O ARS estendeu a taxonomia de 5 tipos de alucinação de citação para uma
taxonomia de 7 tipos de alucinação em pesquisa com IA:

| # | Tipo | Categoria original | Novidade |
|---|------|-------------------|----------|
| M1 | Implementation bug self-review | Nova | Resultado de bug aceito como válido |
| M2 | Hallucinated citation | Existente (5-type taxonomy) | Já coberto |
| M3 | Hallucinated experimental result | Nova | Resultado inventado, sem experimento real |
| M4 | Shortcut reliance | Nova | Resultado real mas espúrio |
| M5 | Bug reframed as insight | Nova | Composto: M1 + narrativa |
| M6 | Methodology fabrication | Parcialmente existente | Methods desconectado do experimento real |
| M7 | Frame-lock | Nova (pipeline-level) | Compromisso inicial errado |

---

## Implicações para o Ecossistema SBC

1. **M2 é o mais coberto:** Nosso `bib-validator` + `sbc-check` cobrem
   M2 quase completamente. O gap é apenas validação de conteúdo (o paper
   REALMENTE afirma o que citamos?), coberto pelo `factual-validation-workflow`.

2. **M1, M3, M5, M6 são os menos cobertos:** Exigem logs de experimento
   do usuário. Para artigos puramente teóricos (maioria dos artigos SBC),
   estes modos são desligados pela tabela de tipos de artigo.

3. **M4 e M7 são qualitativos:** Não há ferramenta automatizada. O gate
   sinaliza; o usuário decide.

4. **Override ladder é essencial:** Como M4 e M7 dependem de julgamento
   humano, o override com justificativa documentada é o mecanismo correto
   (não o bloqueio puro).

---

## Referências Cruzadas no ARS

| Documento ARS | Relevância |
|---------------|------------|
| `ai_research_failure_modes.md` v3.2 | Fonte primária desta adaptação |
| `academic-paper-reviewer/references/` (5-type citation hallucination taxonomy) | Cobre M2 |
| `academic-pipeline/references/claim_verification_protocol.md` | Integridade pré-existente que o checklist estende |
| `academic-pipeline/references/integrity_review_protocol.md` | Protocolo que Stage 2.5 segue |
| `deep-research/references/semantic_scholar_api_protocol.md` | Verificação S2 API para M2 |

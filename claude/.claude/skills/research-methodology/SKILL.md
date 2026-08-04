---
name: research-methodology
title: Metodologia de Pesquisa Baseada no Estado da Arte 2026
description: Fluxo operacional obrigatorio para pesquisa profunda, validacao de informacoes e rastreabilidade cientifica — aplica-se a TODAS as ferramentas de pesquisa (WebSearch, WebFetch, browser, MCPs). Fundamentado em surveys e papers de 2026 sobre LLM search agents, fact-checking, self-correction e experiential learning.
author: Gustavo Michels de Camargo
version: 3.16.0
references:
  - multi-agent-vulnerability-detection-sota-2026.md: "Multi-Verifier + Deterministic Tools + Pre-Analysis Context patterns for mono-vulnerability agent pipelines. Papers: MultiVer 2602.17875, Strategic Heterogeneous Multi-Agent AAMAS 2026 2604.21282, Claude Code Architecture 2604.14228, SEC-bench Pro, Code-Augur. Inclui 3 pitfalls: cross-agent consensus invalido, filtro de agentes por complexidade, verifier com mesmo modelo. Stack validado Projeto Glauco UDESC Jun 2026."
  - vulnerability-detection-robustness-sota-2026.md: "Robustez e auditabilidade em pipelines multi-agente de deteccao de vulnerabilidades. Papers: Phoenix 2604.19012 (Gherkin contracts, F1=0.825, adversarial self-critique), CodeX-Verify 2511.16708 (submodularity proof, 15 combinacoes, diminishing returns), SPECA 2604.26495 (pipeline-phase-traceable root causes, 15/15 Sherlock), AgentFixer 2603.29848 (15 failure tools), PARSE 2510.08623 (schema optimization), Detecting Hallucinations via AST 2601.19106. Gap analysis 12 dimensoes + recomendacoes TIER 1-3."
  - legal-ai-consulting-sota-2026.md: Notas condensadas de pesquisa SOTA 2026 sobre consultoria de IA jurídica — AI maturity models, productization (Three Points Law), legal AI pricing, dados brasileiros de adoção, competitive landscape, casos regulatórios, e checklist de cross-reference documental.
  - subsection-renumbering-verification.md: Script Python via Bash para verificar consistencia de numeracao de subsecoes em documentos Markdown apos insercoes/remocoes de secoes. Valida que todo ### N.M tem pai ## N. correto.
  - Xu et al. (2026). Agent Skills for Large Language Models. arXiv:2602.12430v3.
  - Allard et al. (2026). Experiential Reflective Learning for Self-Improving LLM Agents. ICLR 2026 MemAgents Workshop.
  - Froger et al. (2026). Gaia2: Benchmarking LLM Agents on Dynamic and Asynchronous Environments. ICLR 2026.
  - Tariq & Kementchedjhieva (2026). REVEAL: Retrieval-Enhanced Verification for Multimodal Fact-Checking. FEVER 2026.
  - Shinn et al. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. NeurIPS 2023.
  - Anonymous (2026). Poly-FEVER: A Multilingual Fact Verification Benchmark. ICLR 2026.
  - Google (2026). Deep Research Max: Autonomous Research Agents.
  - funding-search-brazil.md: Dominio especifico para busca de editais, bolsas e fomento no Brasil (FAPESC, CNPq, FINEP, CAPES, EMBRAPII, UDESC, corporativo).
  - research-tools-ecosystem-2026.md: Ecossistema de ferramentas de pesquisa para coding agents em 2026 — decision tree, MCP servers em 3 tiers, agent skills, key papers, architecture patterns, OpenCode current state, anti-patterns (Jun 2026).
  - embedded-databases-agent-storage.md: Comparativo de bancos embedded para agentes LLM — SQLite, LanceDB, DuckDB, libSQL, SochDB, PostgreSQL+pgvector (benchmarks, maturity, recomendacoes).
  - comparative-technical-analysis-pattern.md: Repository vs SOTA vs prior art comparative analysis pattern — clone → analyze source → compare with literature → compare with user's code → structured ITEM blocks → PDF via engenharia style (Jun 2026).
  - comfyui-photo-restoration-landscape.md: ComfyUI old photo restoration — SOTA papers, custom nodes, pipeline architectures, damage matrix, VRAM/disk estimates (Jun 2026).
---

# Metodologia de Pesquisa Baseada no Estado da Arte 2026

## Ativacao
Sempre que uma tarefa exigir pesquisa externa, validacao tecnica ou proposta de solucao.
**Esta metodologia aplica-se a TODAS as ferramentas de pesquisa, nao apenas as MCP.**
Ela cobre: `WebSearch`, `WebFetch`, `browser_*`, `mcp__arxiv__*`, `mcp__websearch__*`, `mcp__exa__*`, `mcp__parallel__*`, e quaisquer outras ferramentas de busca ou extracao de dados.

## Principio Fundamental
Pesquisa proativa e obrigatoria antes de qualquer decisao tecnica. Consulte a secao "Ferramentas Disponiveis" para escolher a ferramenta certa para cada situacao.

Pergunta obrigatoria antes de responder: "Preciso buscar informacoes atualizadas para fundamentar esta resposta?"

> **Fundamentacao:** Agentes com acesso a ferramentas especificas reduzem erros em ate 13x vs modelos que dependem apenas de conhecimento interno (He et al., 2024). Gaia2 (Froger et al., 2026, ICLR 2026) demonstrou que mesmo modelos frontier (GPT-5 42.1%, Claude-4 37.8%) falham em tarefas de search e temporal reasoning, reforcando a necessidade de metodologias rigorosas de pesquisa e validacao.

---

## Protocolo 1: Progressive Disclosure (Nivelamento de Contexto)

**Inspirado em:** Xu et al. (2026), Agent Skills for LLMs (arXiv:2602.12430v3)

A metodologia de pesquisa deve seguir o principio de progressive disclosure: carregar apenas o contexto necessario em cada nivel de decisao, evitando sobrecarga cognitiva.

**Niveis de disclosure:**
- **L1 — Metadados:** Definir dominio, objetivo e criterios de sucesso (escopo) antes de carregar qualquer informacao de pesquisa
- **L2 — Instrucoes Procedurais:** Carregar os protocolos de pesquisa especificos para o dominio (ver Protocolos 2-7)
- **L3 — Assets e Dados Brutos:** Executar `WebSearch` e `WebFetch` sob demanda, apenas quando o nivel anterior indicar necessidade

**Por que:** Agent Skills (Xu et al., 2026) mostraram que three-level progressive disclosure minimiza penalidade de contexto e melhora acuracia. Advanced Tool Use (Nov 2025) reduziu overhead de tokens em ate 85% com tool search programatico.

---

## Protocolo 2: Claim Decomposition (Atomizacao de Claims)

**Inspirado em:** SourceCheckup (Wu et al., 2025, Nature Communications) + Poly-FEVER (ICLR 2026)

Antes de iniciar qualquer busca, decompor a informacao em **statements atomicos independentemente verificaveis**.

**Procedimento:**
1. Identificar cada afirmacao factual na proposta de solucao ou na pergunta do usuario
2. Quebrar em statements que possam ser verificados isoladamente
3. Para cada statement, executar o fluxo de pesquisa completo

**Por que:** SourceCheckup demonstrou que 50-90% das respostas LLM nao sao totalmente suportadas pelas fontes. GPT-4o com web search ainda tem ~30% de statements unsupported. Poly-FEVER (ICLR 2026) estendeu a verificacao para 11 linguas, confirmando que claims devem ser tratados como unidades atomicas.

---

## Protocolo 3: Busca Hibrida com Weighted Multi-Query Retrieval

**Inspirado em:** Xi et al. (2025) + REVEAL (Tariq & Kementchedjhieva, 2026, FEVER 2026)

A busca deve seguir arquitetura hibrida, combinando exploracao paralela com refinamento sequencial.

### Fase A — Busca Paralela Diversificada (Exploracao)
Objetivo: cobertura maxima de fontes e perspectivas.
- **Decomposicao:** Quebrar a query em multiplas sub-queries (max 3-5) que abordem angulos distintos
- **Diversificacao:** Reformular a query original em variantes semanticas (ex: "best practices X 2026", "modern approach X", "X vs Y comparison")
- **Pesos de Query (REVEAL):**
  - **Debunking/Contra-evidencia:** peso 3.0 (buscar termos como "deprecated", "obsolet", "not recommended", "criticism")
  - **Pergunta Primaria:** peso 2.0 (a query original)
  - **Contexto do Claim:** peso 1.5 (reformulacao do problema)
  - **HyDE Augmentation:** peso 1.0 (documento hipotetico do que seria a evidencia ideal)
- **Ferramenta:** `WebSearch` para cada sub-query

### Fase B — Busca Sequencial com Evidence Accumulation Loop (REVEAL)
Objetivo: aprofundamento em gaps e verificacao de consistencia.
- **Reflection-Driven:** Analisar os resultados da fase A, identificar lacunas ou contradicoes
- **Evidence Accumulation:** Resumir evidencias de turnos anteriores e alimentar o contexto para geracao de novas queries
- **Early Termination:** Parar ao encontrar evidencia definitiva ou ao detectar que novas queries nao trazem informacao nova (similaridade semantica >= 0.9 entre queries consecutivas)
- **Ferramenta:** `WebSearch` para queries de refinamento + `WebFetch` para leitura completa

> **Fundamentacao:** REVEAL (FEVER 2026) mostrou que weighted multi-query retrieval com Reciprocal Rank Fusion (RRF) supera busca unica em 15-20% em tasks de fact-checking. Evidence Accumulation Loop permite pivotar para linhas alternativas de investigacao quando resultados sao inconclusivos.

---

## Protocolo 4: Iterative Retrieval Loop (FIRE Protocol + ERL)

**Inspirado em:** Xie et al. (2025), FIRE + Allard et al. (2026), ERL (ICLR 2026)

Merge retrieval e verificacao em um unico loop iterativo. A cada iteracao, decidir se ha confianca suficiente ou se e necessario buscar mais.

**Funcionamento:**
```
Para cada statement atomico:
  1. Avaliar confianca interna com base no conhecimento atual + evidencias acumuladas
  2. SE confianca >= ALTA (convergencia de 2+ fontes de alta autoridade):
     -> Emitir veredicto com citacao
  3. SENAO:
     -> Gerar nova query de busca focada no gap identificado
     -> Executar WebSearch
     -> Adicionar evidencias ao buffer
     -> Voltar ao passo 1
  4. Early termination se queries consecutivas forem semanticamente similares (>= 0.9)
```

**Parametros:**
- **Max iteracoes:** 3 ciclos completos (search + fetch + avaliacao)
- **Early termination:** parar se 2 queries consecutivas retornarem resultados semanticamente equivalentes
- **Forced evidence:** NAO forcar recuperacao de evidencias minimas se o modelo ja tem confianca alta — FIRE mostrou que evidencias forcadas introduzem ruido sem melhorar acuracia

**Experiential Heuristics (ERL):** Apos cada ciclo de pesquisa, gerar uma heuristica estruturada:
- **Analise:** O que funcionou ou falhou nesta busca (ex: "documentacao oficial de framework X estava desatualizada; blogs da comunidade tiveram melhores exemplos")
- **Guideline:** Trigger condition + recommended action para futuras pesquisas similares
- **Armazenar:** Manter heuristica para reutilizacao em tarefas subsequentes do mesmo dominio

> **Fundamentacao:** ERL (Allard et al., 2026, ICLR 2026) mostrou que heuristicas geradas a partir de trajectorias de experiencia superam raw trajectories em +7.8% no benchmark Gaia2. Heuristicas falha-derived sao melhores para Search; success-derived sao melhores para Execution.

---

## Protocolo 5: Evidence Buffer & Cross-Validation

Manter um buffer acumulativo de evidencias durante o loop iterativo.

**Estrutura do buffer:**
```
Evidencia = {
  url: string,
  fonte_tipo: 'oficial' | 'academico' | 'blog' | 'forum',
  autoridade: 1-10,
  atualidade: 1-10,
  relevancia: 1-10,
  conteudo_resumido: string,
  claims_suportadas: [string],
  data_acesso: string
}
```

**Cross-Validation obrigatorio:**
- Nunca basear decisao em fonte unica
- Comparar afirmacoes equivalentes em 2+ fontes independentes
- Priorizar convergencia entre fontes de alta autoridade
- Documentar divergencias e sua resolucao

---

## Protocolo 6: CRITIC + Internalized Self-Correction

**Inspirado em:** Gou et al. (2024), CRITIC (ICLR 2024) + Reflexion (ICLR 2026)

Apos gerar uma resposta tecnica completa, executar dois ciclos de verificacao:

**Ciclo 1 — CRITIC Externo:**
1. **Verificar com ferramentas:** Para cada statement factual, usar `WebFetch` para confirmar que a fonte citada DE FATO suporta a afirmacao
2. **Gerar critiques:** Identificar statements unsupported, URLs quebrados, ou citacoes que nao comprovam a claim
3. **Corrigir:** Remover ou reescrever statements nao suportados; substituir fontes fracas
4. **Repetir** ate nao haver mais critiques significativos

**Ciclo 2 — Internalized Self-Correction (Reflexion):**
1. **Gerar output inicial** com base nas evidencias coletadas
2. **Auto-critique:** Analisar a resposta como se fosse um revisor independente, identificando:
   - Statements que parecem plausiveis mas nao tem suporte factual direto
   - Inferencias logicas que extrapolam as evidencias
   - Omissao de nuancas ou caveats presentes nas fontes
3. **Refinar:** Reescrever statements problematicos com ressalvas ou remover
4. **Repetir** ate nao haver mais auto-critiques significativos (max 2 iteracoes)

> **Fundamentacao:** Reflexion (Shinn et al., NeurIPS 2023) introduziu o padrao de
> agentes que refletem verbalmente sobre feedback e armazenam reflexoes em memoria
> episodica. Zylos Research (Abr 2026) confirma: "NeurIPS 2023 Reflexion: 91% pass@1
> on HumanEval (vs GPT-4's 80%), +22% on AlfWorld over 12 steps." CRITIC (Gou et al.,
> ICLR 2024) demonstrou que verificacao externa com ferramentas e essencial para
> auto-correcao efetiva. NOTA: Os numeros +15.2% TruthfulQA e +9.8% GSM8K, herdados
> da versao anterior desta skill, nao correspondem aos benchmarks do paper original
> (HumanEval e AlfWorld). Podem ser de um paper derivado ou follow-up — necessario
> verificar fonte primaria.

### Multi-Round Document Refinement (Iterative CRITIC + Reflexion)

Quando o output de pesquisa e um documento longo (>10K tokens) que sera usado como
referencia duradoura (ex: documento SOTA para brainstorming, relatorio tecnico),
aplicar MULTIPLAS RODADAS de CRITIC + Reflexion, cada uma com foco diferente:

**Round 1 — Completeness (Cobertura):**
- Identificar tecnicas / topicos / papers AUSENTES
- Buscar gaps com queries especificas de contra-evidencia
- Adicionar secoes e tecnicas faltantes
- Foco: "o que NAO esta aqui que deveria estar?"

**Round 2 — Precision (Precisao):**
- Verificar cada claim factual contra a fonte primaria
- Corrigir numeros, nomes de autores, IDs de papers, URLs
- Remover claims nao-verificadas ou adicionar ressalvas
- Foco: "cada numero e nome esta correto?"

**Round 3 — Auditability & Application (Rastreabilidade e Aplicacao):**
- Garantir que TODA claim factual tem fonte rastreavel
- Preencher autores ausentes, corrigir citacoes ambiguas
- Adicionar secao de mapeamento para o dominio de aplicacao
  (ex: tabela de plugins, quick wins, integracao com ferramenta especifica)
- Foco: "um leitor consegue verificar cada claim? O documento e acionavel?"

**Round 4+ — Formatting, Deep Gaps & Versioning:**
- Corrigir bugs de formatacao introduzidos por patches anteriores
  (quotes duplicadas, tabelas truncadas, numeracao inconsistente)
- Verificar subfamilias de tecnicas ainda nao cobertas
  (ex: hard vs soft compression, fine-tuning como eliminacao de contexto)
- Atualizar informacoes versionadas (datas de retirement de modelos,
  precificacao, disponibilidade de APIs)
- Verificar consistencia entre claims inline e tabelas de referencia
- Foco: "cada detalhe de formatacao e versionamento esta correto?"

**PITFALL — Round compression:** Tentar fazer as 3+ dimensoes em 1 rodada produz
resultado inferior. Cada dimensao exige um tipo diferente de atencao (cobertura
vs precisao vs aplicacao vs formatacao). O contexto da rodada anterior informa a seguinte.

**PITFALL — Residual citations:** Quando um venue, autor ou claim e corrigido em
uma secao, referencias inline ao dado antigo podem SOBREVIVER em outras secoes
do documento (ex: secao 6.3 ainda cita "S&P 2024" apos o venue ter sido corrigido
na secao 1.2). Apos QUALQUER correcao de autoria/venue/numero, execute uma busca
global (`Grep` ou equivalente) pelo valor antigo em TODAS as secoes para
garantir que nenhuma referencia residual permaneca. Sessao 2026-06-02: referencia
"(S&P 2024)" sobreviveu na secao 6.3 apos correcao do venue na secao 1.2.

**PITFALL — Section renumbering cascade:** Quando uma secao e removida do documento,
TODOS os numeros de secao subsequentes devem ser atualizados, incluindo subsecoes
(ex: remover secao 4 requer renumberar 5.x→4.x, 6→5, 7→6, 8→7 e suas subsecoes).
Falhar em atualizar UM numero de subsecao cria inconsistencia estrutural.
Verifique com script de validacao automatica em
`references/subsection-renumbering-verification.md` (Bash) apos cada
renumeracao. Sessao 2026-06-02: remocao da secao 4 exigiu 9 patches de
renumeracao e ainda produziu um bug de subsecao duplicada. Sessao 2026-06-15:
insercao de nova secao 3 exigiu 12 patches de renumeracao de subsecoes;
script de verificacao confirmou zero inconsistencias.

**PITFALL — Cross-document inconsistency:** Quando um documento derivado referencia
dados, casos ou conclusões de um documento de pesquisa anterior (ex: relatório de
ferramentas → estrutura de consultoria), inconsistências podem surgir em: (a) dados
numéricos (budgets, percentuais, contagens); (b) casos documentados (um caso
adicionado na v3.5 do original pode estar ausente no derivado); (c) nomenclatura de
ferramentas/produtos; (d) ressalvas e caveats (ex: "dados US" no original que o
derivado omite). CHECKLIST obrigatório ao criar documento derivado:
1. `Grep` no documento original pelos números usados no derivado
2. Verificar que TODOS os casos/eventos da seção relevante do original estão no derivado
3. Confirmar que budgets e ranges são consistentes entre os dois documentos
4. Verificar que caveats metodológicos do original são propagados
Sessão 2026-06-15: documento de consultoria (v2.0) tinha 3 inconsistências com
relatório original (v3.5): (a) TRT-8 Parauapebas ausente; (b) budget Perfil A
R$300-600 vs R$350-600 do original; (c) CNIAJ 27/mai/2026 não referenciado.
Corrigidas na v2.3 após cross-reference sistemático.

**Evidencia de eficacia:** Sessao 2026-06-02 — documento de otimizacao de tokens
em LLMs (59KB final, 27 tecnicas, 16 papers). 5 rodadas CRITIC+Reflexion.
Round 1: +4 tecnicas, +5 papers. Round 2: +3 tecnicas, matriz de decisao,
fluxograma. Round 3: 4 autores corrigidos, secao mapeamento OpenCode (6 plugins,
4 quick wins). Round 4: correcao de quote duplicada e tabela truncada por patch
anterior, +soft compression, +fine-tuning, renumeracao secao 7, atualizacao
retirement Opus 4. Round 5 (usuario): validacao final de auditoria.

**Evidencia de eficacia:** Sessao 2026-06-05/09 — documento de ferramentas de
pesquisa para coding agents (75KB final, 16 ITEMs, 30 referencias). 8 rodadas
CRITIC+Reflexion. Round 1: 12 ITEMs, 15 refs. Round 2: +3 ITEMs, +5 fontes,
+4 papers. Round 3: +2 ITEMs (Browser Use, GraphRAG), BrowseComp 2026 benchmark,
+4 papers. Round 4: consistencia cross-section (Browser Use ausente em 3 secoes),
+Agent Memory. Round 5: arXiv v0.4.12→v0.5.0, SourceCheckup DOI, MCP IETF.
Round 6: CRITICO — plugins nao suportam slash commands (issue #10262), 23 refs
corrigidas. Round 7: nota refinada. Round 8: Browser Use stars 96k→~90k.
Tecnica validada: Multi-Round Surgical Patches (50+ patches apos round 2,
zero corrupcao).

---

## Protocolo 7: Score Heuristico de Fontes + Temporal Awareness

**Inspirado em:** FIRE (Xie et al., 2025) + Gaia2 (Froger et al., 2026)

| Criterio | Peso | Como avaliar |
|---|---|---|
| Relevancia para o statement | 30% | A fonte responde DIRETAMENTE a pergunta? |
| Atualidade | 25% | Data de publicacao / versao da tecnologia (2026 > 2025 > 2024) |
| Autoridade da fonte | 25% | Oficial > Academico (peer-reviewed) > Editorial > Blog |
| Clareza e acaoabilidade | 20% | Exemplo de codigo funcional? Comandos exatos? |

**Score final:**
- >= 8.0: **Alta confianca** — aprovada sem ressalva
- 6.5-7.9: **Moderada** — aprovada com ressalva explicita
- < 6.5: **Baixa** — descartada

**Temporal Awareness (Gaia2):**
- Tecnologias evoluem rapidamente; informacoes de 2024 ou anteriores devem ser tratadas como obsoletas salvo contexto historico especifico
- Priorizar documentacao da versao atual (ex: React 19, Python 3.13, etc.)
- Para frameworks em rapida evolucao, fontes com mais de 12 meses devem ser validadas com fontes mais recentes

**Convergencia de fontes:**
- Alta confianca: convergencia de 2+ fontes com score >= 8.0
- Moderada: 1 fonte >= 8.0 OU 2+ fontes >= 6.5
- Baixa: fontes isoladas < 8.0 ou divergencia nao resolvida

---

## Protocolo 8: Tree-of-Thoughts com Backtracking

**Inspirado em:** Xi et al. (2025) + Yao et al. (2023)

Para problemas complexos, modelar a pesquisa como uma arvore de decisao:

```
Raiz: problema original
  |
  |-- Caminho A: abordagem X
  |     |-- Evidencia A1 (score)
  |     |-- Evidencia A2 (score)
  |     |-- Sub-problema A.1
  |
  |-- Caminho B: abordagem Y
  |     |-- Evidencia B1 (score)
  |     |-- Evidencia B2 (score)
```

**Regras:**
- Expandir no maximo 3 caminhos iniciais (BFS-like)
- Aprofundar o caminho com maior score medio (DFS-like)
- Descartar caminhos cujo score medio < 6.5
- Backtracking: se um caminho atingir dead-end (sem fontes promissoras apos 2 iteracoes), retornar e expandir outro

---

## Multi-Source Search — Prioridades

**Linguagem foco:** sempre ingles para buscas.

**Prioridade de fontes:**
1. **Documentacao oficial** (docs.python.org, react.dev, etc.) — autoridade maxima
2. **Material academico** (peer-reviewed, arXiv, IEEE, ACM, Nature) — rigor metodologico
3. **Publicacoes editoriais** (O'Reilly, Manning, etc.) — profundidade sistematica
4. **Repositorios oficiais / orgs confiaveis** (GitHub de Mozilla, Google, Microsoft)
5. **Blogs tecnicos validados** (Real Python, CSS-Tricks, etc.) — com ressalva
6. **Forums** (Stack Overflow, GitHub Discussions) — apenas como ponto de partida

**Nota sobre Deep Research Agents (2026):** Google Deep Research Max (2026) e OpenAI Deep Research representam o estado da arte em agentes de pesquisa autonomos, executando dezenas de buscas web e sintetizando relatorios estruturados. A metodologia aqui e uma adaptacao desses principios para execucao com ferramentas nativas.

---

## Ferramentas Disponiveis

**IMPORTANTE:** Esta metodologia aplica-se a TODAS as ferramentas abaixo. A escolha da ferramenta depende da situacao, nao do protocolo.

### Ferramentas Nativas do Claude Code

| Situacao | Ferramenta | O que fazer |
|---|---|---|
| Descoberta inicial / Estado da arte | `WebSearch` | Multiplas queries em ingles |
| Leitura completa de documentacao | `WebFetch` | Extrair markdown de URLs |
| Validacao de claims | `WebFetch` | Confirmar que fonte suporta afirmacao |
| Verificacao de recursos | `WebFetch` | Confirmar disponibilidade e conteudo |
| Interacao com paginas dinamicas | `mcp__playwright__*` ou `mcp__plugin_chrome-devtools-mcp_chrome-devtools__*` | Para sites que requerem JS ou interacao |
| Extracao de dados de SPAs | idem acima | Preencher formularios, clicar, extrair dados |
| Leitura de PDF local | `Read` com parametro `pages` | Ate 20 paginas por chamada |

`WebSearch`/`WebFetch` sao nativos e **sempre disponiveis** — sao o fallback
quando nenhum MCP de busca esta conectado.

### MCP Servers de Pesquisa

> **Status verificado em 2026-07-23.** "Configurado" nao significa "conectado":
> confirme com `claude mcp list` antes de depender de qualquer um. Se um servidor
> estiver indisponivel, caia para `WebSearch`/`WebFetch` e **diga isso no output**
> — nunca finja que a busca foi feita pela ferramenta preferida.

| Server | Ferramentas | Melhor para | Status real |
|---|---|---|---|
| `arxiv` (blazickjp/arxiv-mcp-server) | `mcp__arxiv__search_papers`, `mcp__arxiv__download_paper`, `mcp__arxiv__read_paper`, `mcp__arxiv__list_papers` | Busca estruturada no arXiv com filtros por data, categoria, sort; download e leitura completa em markdown | ⏸ Em `.mcp.json`, aguarda aprovacao. Fallback: `scripts/search_arxiv.py` da skill `arxiv` (funciona sem MCP) |
| `exa` (exa.ai MCP) | `mcp__exa__web_search_exa`, `mcp__exa__web_fetch_exa` | Busca semantica com extracao de conteudo limpo | ⏸ Em `.mcp.json`, aguarda aprovacao. **1a escolha** quando conectado |
| `parallel` (Parallel MCP) | `mcp__parallel__web_search`, `mcp__parallel__web_fetch` | Busca web com extracao focada em objetivo | ⏸ Em `.mcp.json`, aguarda aprovacao. 2a escolha |
| `websearch` (websearch-mcp) | `mcp__websearch__web_search` | Busca web geral com controle de idioma, regiao, exclusao de dominios | ❌ **Indisponivel** — exige backend HTTP em `localhost:3001`, que nao esta no ar |
| `semantic-scholar` | `mcp__semantic-scholar__*` | Citation graph, author lookup, BibTeX | ❌ **Nao configurado** neste projeto. Use a API REST via `Bash`/`WebFetch` |
| **GPT Researcher** (assafelovic/gpt-researcher, 27.3k★) | `deep_research` | Deep research autonomo open-source. Suporta qualquer LLM (OpenAI, Anthropic, Ollama local). 92% citation accuracy. MCP server + Claude Skill. | ⬜ Recomendado (Tier 1) |
| **Firecrawl MCP** (firecrawl/firecrawl-mcp-server, 6.4k★) | `firecrawl_scrape`, `firecrawl_search`, `firecrawl_crawl`, `firecrawl_map`, `firecrawl_extract`, `firecrawl_agent` | Web scraping com JS rendering. 10 tools. Essencial para extrair conteudo de SPAs e sites dinamicos. | ⬜ Recomendado (Tier 1) |
| **paper-search-mcp** (openags) | `search_papers`, `download_with_fallback` | Busca unificada em 20+ plataformas academicas com fallback multi-source. Free-first. | ⬜ Recomendado (Tier 1) |
| **deep-research-mcp** (pminervini) | `deep_research`, `research_with_context`, `research_status` | Unifica 5 backends proprietarios (OpenAI, Gemini, DR-Tulu, Open Deep Research, Chat Completions). Background + polling. | ⬜ Recomendado (Tier 2) |
| **bx-scholar-mcp** (leomcamilo) | 25+ tools | Citation verification + bibliometrics + SciELO/Qualis + PDF extraction. | ⬜ Recomendado (Tier 2) |

Para detalhes completos sobre cada ferramenta e decision tree de quando usar qual,
consulte `references/research-tools-ecosystem-2026.md`.

**Prefira `mcp__arxiv__search_papers` sobre `WebSearch` quando:**
- O escopo e exclusivamente papers academicos (arXiv)
- Precisa filtrar por categoria (cs.AI, cs.LG, cs.CL, stat.ML, etc.)
- Precisa ordenar por data ou relevancia com controle preciso
- Vai fazer download e leitura completa do paper em seguida

**PITFALL — Arxiv Rate Limiting (HTTP 429):** O arXiv impoe rate limits agressivos
(∼1 req/min para algumas rotas). Se `mcp__arxiv__search_papers` ou `mcp__arxiv__download_paper`
retornar 429, NAO retente imediatamente — o block persiste por 60s. Fallback:
`WebSearch` com prefixo `site:arxiv.org` + query, depois `WebFetch` para ler
o HTML/PDF diretamente. Exemplo:

```
WebSearch("site:arxiv.org tree-sitter knowledge graph code LLM 2025")
→ WebFetch("https://arxiv.org/abs/XXXX.XXXXX")  # ou /html/XXXX.XXXXXv1
```

O arXiv MCP server tambem mantem cache local em `~/.arxiv-mcp-server/papers/` —
verifique com `mcp__arxiv__list_papers` antes de buscar. Se o paper ja foi baixado
em sessao anterior, `mcp__arxiv__read_paper` funciona offline.

**PITFALL — Arxiv MCP Download Fails (HTML not available):** O `mcp__arxiv__download_paper`
tenta primeiro o HTML do arXiv; se indisponível, tenta conversão PDF → markdown
(requer `pip install arxiv-mcp-server[pdf]`). Quando ambos falham, o fallback é
baixar o PDF diretamente via `curl`:

```bash
curl -sL -o PAPER_ID.pdf "https://arxiv.org/pdf/PAPER_ID"
```

O arXiv sempre serve PDFs em `arxiv.org/pdf/ID` (sem versão `vN`). Este método
é confiável e não depende de rate limit do MCP server. Use para baixar múltiplos
PDFs em lote:

```bash
cd /caminho/pdfs/arxiv
for id in 2403.17218 2506.09501 2511.04014; do
  curl -sL -o "${id}.pdf" "https://arxiv.org/pdf/${id}"
done
```

Verifique o download com `file` — PDFs corrompidos aparecem como "HTML document".

**PITFALL — arXiv API HTTP→HTTPS Redirect:** A API do arXiv (`export.arxiv.org`)
redireciona HTTP para HTTPS (301). Usar `http://` resulta em resposta vazia.
SEMPRE use `https://export.arxiv.org/api/query?...` ou adicione `-L` ao curl.

**PITFALL — Grep JSON Overflow com Muitos Resultados:** `Grep` com
`target='files'` e diretórios contendo 50+ PDFs pode causar `JSONDecodeError`
porque o output excede o buffer de parsing interno. Para listar muitos arquivos,
use `find` via `Bash`:

```bash
find /caminho/pdfs -name "*.pdf" | sort
```

Depois processe a lista com `Bash` para cruzar com o mapeamento existente.
Este método é confiável para qualquer número de arquivos.

**PITFALL — Semantic Scholar Rate Limiting (HTTP 429):** O Semantic Scholar MCP
server também impõe rate limits. Se `mcp__semantic-scholar__search_paper` retornar
429, use `WebSearch` como fallback com a mesma query. O Semantic Scholar tem
API key opcional para limites maiores — veja semanticscholar.org/product/api.

**PITFALL — Queries amplas com "LLM" no arXiv:** O arXiv está inundado de papers
de LLM em cs.AI, cs.CL e cs.LG. Uma query como `"large language model" AND
"vulnerability detection"` retorna majoritariamente papers sobre reasoning,
agentes, e fine-tuning que não têm relação com security. Para evitar contaminação:
(a) sempre filtrar por categoria cs.CR ou cs.SE; (b) usar termos específicos do
domínio-alvo (ex: "smart contract" em vez de "blockchain"); (c) se possível,
usar `ti:` (title-only) para reduzir falsos positivos. Se a query ainda retornar
ruído, pivotar para `WebSearch` com `site:arxiv.org` + termos mais restritivos.

**Fluxo com arXiv MCP:**
1. `mcp__arxiv__search_papers` → encontre papers com query, date_from, categories
2. `mcp__arxiv__download_paper` → baixe HTML/PDF e converta para markdown
3. `mcp__arxiv__read_paper` → leia texto completo extraido
4. SO ENTAO faca claims sobre o paper

**Fluxo com WebSearch (para fontes nao-academicas ou multi-source):**
1. `WebSearch` → encontre fontes
2. `WebFetch` → leia conteudo completo
3. SO ENTAO tome decisoes

**Storage local:** Papers baixados ficam em `~/.arxiv-mcp-server/papers/` e podem ser relidos sem nova chamada a API. Use `mcp__arxiv__list_papers` para ver o que ja esta em cache.

**Detalhes de instalacao e configuracao:** Consulte `references/arxiv-mcp-server-setup.md`.

### Dominio: LLM Token & Cost Optimization (SOTA 2026)

Para pesquisa sobre o estado da arte em otimizacao de tokens e custos de LLMs
(prompt caching, compactacao de contexto, model routing, context engineering,
output optimization, infraestrutura de inferencia), consulte o documento de
pesquisa em `llm-token-optimization-sota-2026.md` (documento do ambiente OpenCode original; nao disponivel localmente)
(v1.3.0, 52KB, 14 secoes, 25 tecnicas, 14 papers, 24 artigos, 11 ferramentas).
Cobre 4 camadas (servidor → pre-LLM → arquitetura → inferencia) com matriz de
decisao, fluxograma, tabela de aderencia por caso de uso, e secao de mapeamento
para plugins do OpenCode com 4 quick wins. Todas as claims tem fonte rastreavel.

Compilado durante 3 rodadas de CRITIC + Reflexion (Jun 2026).

Compilado durante sessão 2026-06-02 (Gustavo Michels de Camargo + Prof. Glauco Scheffel, UDESC).
Documento completo: ~/Documentos/pesquisa-exploratoria-chaincode-llm-2026.md
⚠️ Documentos deste tipo são de PESQUISA CIENTÍFICA — não incluir seções de orçamento, custo de API ou precificação de modelos. Ver anti-padrão #14.

### Dominio: PDF Download Workflow

Para download de papers acadêmicos com fallback multi-source (arXiv MCP → curl →
página do autor → documentar paywall), consulte `references/pdf-download-workflow.md`.
Cobre ordem de tentativa, verificação de integridade, anti-padrões e exemplos de fluxo
completo.

Compilado durante sessão 2026-06-03 (Gustavo Michels de Camargo + Prof. Glauco Scheffel, UDESC).

### Dominio: Atualizacao de Mapeamento de Literatura

Quando novos PDFs sao adicionados ao diretorio do projeto e os documentos de
mapeamento (`mapeamento-artigos-baixados.md`, `artigos-nao-baixados.md`)
precisam ser atualizados, consulte `references/literature-mapping-update-workflow.md`.
Cobre: cross-reference filesystem vs mapeamento com `find` (nao `Grep`),
batch fetch de metadados (arXiv API via HTTPS, ACM via Semantic Scholar DOI),
identificacao de duplicatas, atualizacao com `Edit`, e verificacao de consistencia.
Validado em sessao 2026-06-08 — Projeto Glauco UDESC, +28 papers catalogados.

### Dominio: Brainstorm & Ideation Documents

Para documentos de brainstorm/ideação estruturados (catálogo de itens com
origem/implementação/impacto/fonte), o protocolo CRITIC + Reflexion se especializa
em 12 rounds com foco diferente de documentos narrativos. Consulte
`references/brainstorm-document-refinement-pattern.md`. Cobre: template de
estrutura, especialização dos 12 rounds (Completeness → Precision → Deep Verify →
CrossCheck → Exactitude → API Audit → Plugin Mapping → Coverage-Aware Roadmap →
Redundancy & Compatibility → Precision Final → Terminology → Reader Experience),
técnica de Multi-Round Surgical Patches, diferenças vs documentos narrativos,
e dados de 3 sessões de referência (27 itens/10 rounds, 16 itens/6 rounds,
14 itens/4 rounds).

### Dominio: Fabric Chaincode Verified Catalog (Jun 2026)

Para tarefas de selecao ou verificacao de chaincodes Hyperledger Fabric
como artefatos experimentais (ex: experimento de deteccao de vulnerabilidades
com LLMs), consulte `references/fabric-chaincode-verified-catalog.md`. Cobre:

- **Fluxo de verificacao anti-alucinacao**: clone shallow → grep funcoes →
  verificar imports SDK → contar LOC. Nunca confiar em README ou documentacao.
- **Pitfall critico**: `commercial-paper` nao existe no branch main do
  fabric-samples (Jun 2026); `off_chain_data` e aplicacao cliente, nao chaincode.
- **Catalogo verificado**: 5 chaincodes com contagem exata de funcoes, SDK,
  LOC, complexidade, e dominio — verificados contra codigo fonte real.
- **Selecao para experimento**: 53 funcoes publicas, 4 dominios, cobertura
  da taxonomia Li et al. (2022).
- **Chaincodes descartados**: 14 com justificativa (tutorial, Java, inexistente).

Compilado durante sessao 2026-06-09 — correcao de documento para o Prof. Glauco
Scheffel (UDESC) apos verificacao em repositorio real ter revelado 2 erros
graves no documento original.

### Dominio: SAST Execution Workflow para Chaincodes Fabric

Para execucao pratica de ferramentas SAST em chaincodes Hyperledger Fabric —
instalacao de revive-cc e gosec, comandos de execucao, classificacao de falsos
positivos, e comandos de verificacao manual complementar (goroutines, imports
inseguros, fontes de nao-determinismo) — consulte
`references/chaincode-sast-execution-workflow.md`. Validado em 5 chaincodes
do fabric-samples (Jun 2026): 3 ferramentas (revive-cc + gosec + PDChecker),
224 warnings, 1 vuln confirmada (privacy-ret auction-dutch), >210 FP.
revive-cc TPR=93.8% validado no benchmark GoLiSA (464 arquivos).

### Dominio: Paper-to-Implementation Audit (4-Source Validation)

Para auditoria de papers antes de implementacao — validacao cruzada paper-vs-codigo,
verificacao de GitHub issues, busca de literatura 2026 complementar, e template de
documento de analise — consulte `references/paper-code-audit-protocol.md`.

Exemplo completo: analise do Memento (Zhou et al., arXiv:2508.16153) para
implementacao no OpenCode em
`memento-memory-based-agents-analysis-2026.md` (documento do ambiente OpenCode original; nao disponivel localmente)
(v2.0.1, 691 linhas, 28KB, 12 checkpoints de auditoria).

### Dominio: gustavo-style-core Plugin Capabilities (Jun 2026)

Para tarefas que envolvem o plugin `gustavo-style-core` (OpenCode plugin Rust+napi-rs
com embeddings Qwen3-Embedding-4B e scoring Kompress-v2-base), consulte
`references/gustavo-style-core-capabilities.md`. Cobre: 5 modelos de embedding
com dimensões e benchmarks, 26 categorias de ferramentas com nomes exatos e
suporte a linguagens, tree-sitter queries disponíveis, e literatura referenciada
no código. **IMPORTANTE**: NUNCA descreva capacidades do plugin de memória —
sempre verifique contra este reference ou contra o código fonte real.
Compilado durante auditoria de documento para o Prof. Glauco Scheffel (UDESC,
Jun 2026) — 8 erros factuais corrigidos após verificação contra código fonte.

### Dominio: Chaincode Fabric Security Research

Para pesquisa sobre o estado da arte em detecção de vulnerabilidades em chaincodes
Hyperledger Fabric usando LLMs open-weight — papers-chave, ferramentas SAST,
datasets, modelos e custos de API — consulte
- chaincode-fabric-security-landscape.md: Chaincode Fabric security research landscape — papers, SAST, datasets
- golisa-benchmark-sast-evaluation.md: Batch SAST evaluation against GoLiSA frozen benchmark (Park & Yang 2026)
- chaincode-shim-vs-contractapi-security.md: Impacto da API (shim legado vs contractapi v2) na segurança de chaincodes
- li-et-al-2022-chaincode-taxonomy.md: Taxonomia fundacional de 17 vulnerabilidades HLF (Li et al., EASE 2022) — ground truth do projeto Glauco, arquitetura HFCCT, mapeamento AST vs symbolic execution, paper lido integralmente (724 linhas)

### Dominio: Codebase Diagnosis Protocol (CLASSIFY → EXPLORE → DIAGNOSE → SUGGEST → RECOMMEND)

Para diagnosticos completos de codebases — revisao pos-implementacao, auditoria
de qualidade, verificacao de correcao de bugs em lote — consulte
`references/codebase-diagnosis-protocol.md`. Cobre o fluxo de 4 fases com
diagnostico research-backed obrigatorio, classificacao de erros (Meta-Agent
arxiv 2605.25233), gap analysis em 5 dimensoes, e formato de relatorio
estruturado. Validado em sessao 2026-06-21 no Projeto Glauco UDESC
(20 arquivos, 5 bugs, 4 gaps).

### Domínio: SOTA Diagnostic → Implementation Pipeline (Jun 2026)

Quando a pesquisa produz papers SOTA para aplicar, use o template em
`references/sota-diagnostic-template.md`. Princípio-chave: toda técnica
SOTA deve mapear para arquivo + linha concreta, com fonte bibliográfica
no commit/docstring. Fluxo: busca multi-fonte → classificação → tabela
de gaps → recomendações TIER 1/2/3 → implementação com citação.

### Domínio: LangGraph Agent para Vulnerability Detection

Para design de experimentos com LLM agent + knowledge base vs SAST tradicional —
arquitetura LangGraph com tool-calling (CWE, KG, NVD), pipeline AST→agent→JSON,
e hipótese de que agente com acesso a knowledge base supera SAST em recall sem
explodir FP — consulte `references/langgraph-agent-vulnerability-detection.md`.
Cobre: StateGraph com 5 nós (ANALYZE→QUERY_CWE→QUERY_KG→REASON→VERDICT),
integração com go/parser+go/ast, structured JSON output, e pitfalls.

Para confiabilidade de structured output com agentes ReAct + tool calling —
estratégia de 3 camadas (parser multi-estratégia, gate pós-ReAct, prompt forte)
e pesquisa de estado da arte sobre `bind_tools` vs `with_structured_output` —
consulte `references/structured-output-agent-reliability.md`.
Compilado durante sessão 2026-06-21 (Projeto Glauco UDESC).

Para infraestrutura do plugin gustavo-style-core usada no projeto — pipeline
automático de hooks (4 camadas), sistema de recovery, call graph Go, modelos
de embedding, e catálogo de ferramentas aplicáveis — consulte
`references/gustavo-style-core-plugin-infra.md`. Cobre: hooks L0-L3 automáticos
após cada tool call, chat.params/chat.message pipelines, modelo default
Qwen3-Embedding-4B (llama.cpp), e metodologia de auditoria de capabilities.
Compilado durante 3 rodadas de auditoria (v1.0→v3.1, Jun/2026).

Para execucao de SAST baseline em chaincodes Fabric (revive-cc + gosec + grep
manual) com pipeline de 3 passes comprovado, consulte
`references/chaincode-sast-execution-pipeline.md`. Cobre: instalacao, execucao,
classificacao de achados, pitfalls, e dados verificados dos 5 chaincodes oficiais
(Projeto Glauco UDESC, Jun 2026).

Para metodologia de construcao de ground truth deterministico quando SAST baseline
revela zero vulnerabilidades, consulte
`references/chaincode-ground-truth-methodology.md`. Cobre: problema de ground truth
esparso, estado da arte (CASTLE, Marinade, Forge, DagVul, SecMutBench), pipeline
de 4 estagios com mapeamento CWE→chaincode, e PoC validada de injecao de
vulnerabilidades.

Para execução prática do revive-cc (instalação, build, uso, classificação de
achados, resultados nos 5 chaincodes oficiais e benchmark GoLiSA), consulte
`references/revive-cc-execution-guide.md`. Cobre: build (`go build -o revive .`),
flags, metodologia de classificação FP vs REAL, resultados nos 5 chaincodes
(5 warnings, 0 vulns C1-C6), e validação externa no GoLiSA (TPR=93.8%).

Para seleção de chaincodes para experimentos (catálogo de 25 chaincodes em 4 fontes:
oficial fabric-samples, acadêmicos com ground truth, comunidade open-source),
consulte `references/fabric-chaincode-catalog.md`. Inclui 15 chaincodes oficiais
(asset-transfer, tokens, commercial-paper, off-chain-data), 5 acadêmicos
(CoCoME, LibraryMS, LoanPS, Phantom Reads Benchmark, Read-Write Issues Benchmark),
e 5 de comunidade (supply-chain, automotiva, farmacêutica, alimentos, FPC/SGX).
Compilado em 9/jun/2026 para definição das 150 amostras do experimento.

### Dominio: Chaincode SAST Execution Pipeline

Para execucao de analise estatica (SAST) em chaincodes Hyperledger Fabric —
instalacao de revive-cc e gosec, execucao nos chaincodes, verificacoes manuais
com grep, contagem de funcoes/LOC/PutState/GetState, e tabela de resultados
de referencia — consulte `references/chaincode-sast-execution-pipeline.md`.
Validado em 11/jun/2026 no Projeto Glauco UDESC com 5 chaincodes oficiais
(3 ferramentas: revive-cc + gosec + PDChecker, 224 warnings, 1 vuln confirmada).
revive-cc TPR=93.8% no GoLiSA; gosec TPR=0% (controle negativo).

### Dominio: SAST Benchmark Validation (GoLiSA Protocol)

Para validacao de ferramentas SAST contra um benchmark com ground truth
congelado — batch execution via Python subprocess, cross-reference com
JSON freeze file, metricas TP/FP/TN/FN por classe de vulnerabilidade —
consulte `references/golisa-benchmark-sast-evaluation.md`.
Validado em 11/jun/2026 no Projeto Glauco UDESC: revive-cc TPR=93.8%
no benchmark GoLiSA (464 arquivos, 32 vulnerabilidades).
Scripts reutilizaveis: `scripts/batch_revive.py`, `scripts/batch_pdchecker.py`.

### Dominio: Chaincode Ground Truth Methodology

Para metodologias de construcao de ground truth deterministico em experimentos
de LLM + vulnerability detection quando o SAST baseline e esparso (0 vulns),
consulte `references/chaincode-ground-truth-methodology.md`. Cobre:
- 5 papers (CASTLE arXiv:2503.09433, NVIDIA Marinade 2026, FORGE ICSE 2026,
  DagVul arXiv:2602.06687, SecMutBench ICLR 2026)
- Pipeline de 4 estagios: mapeamento CWE→chaincode → injecao (CASTLE+Marinade)
  → validacao (SAST+revisores+Fleiss' k) → balanceamento (40/60)
- Mapeamento de 12 CWEs para vulnerabilidades chaincode-especificas
Compilado em 11/jun/2026 apos SAST baseline revelar ground truth esparso.

### Dominio: Campanha de Pesquisa Exaustiva Multi-Rodada

Quando o usuário pede pesquisa "até acabar todas as alternativas", consulte
`references/exhaustive-research-campaign.md`. Documenta o padrão de 3+ rodadas
de esgotamento de venues, template de queries por rodada, armadilhas
(arXiv rate limiting, Semantic Scholar 429, queries amplas com LLM),
organização de PDFs por venue, e a sessão de referência (2026-06-04,
~75 papers, 30+ venues). Use este reference quando a tarefa envolver
pesquisa acadêmica sistemática com exigência de completude.

### Dominio: Expedicao de Literatura Exaustiva

Para campanhas de pesquisa que precisam esgotar TODAS as fontes e confirmar
gap cientifico (ex: "pesquise todas as revistas, pagas e gratuitas, ate acabar"),
consulte `references/exhaustive-literature-expedition.md`. Cobre o padrao de 5
fases: mapeamento do territorio → busca multi-source paralela → refinamento por
venue → download/organizacao → atualizacao de documentos. Inclui exemplo real
da expedicao Projeto Glauco (Jun 2026, +18 papers, gap confirmado).
Behavioral Reproducibility).

### Dominio: Exhaustive Multi-Source Academic Search

Para campanhas de pesquisa exaustiva onde o usuário pede para esgotar todas as
alternativas em todos os journals científicos (pagos ou gratuitos), consulte
`references/exhaustive-multi-source-search.md`. Cobre o protocolo de 5 fases
(Parallel Multi-Tool Launch → Rapid Triage → Download → Iterative Deepening →
Gap Confirmation), tool fallback chain, rate limit awareness, e anti-padrões.
Validado em sessão 2026-06-04 com +18 papers encontrados em ~60 fontes.

### Dominio: Multi-Agent Vulnerability Detection (SOTA 2026)

Para pesquisa sobre o estado da arte em deteccao de vulnerabilidades com
multi-agent LLM ensembles — padroes de voting, adversarial verification,
self-consistency, e game-theoretic frameworks — consulte
`references/multi-agent-vulnerability-detection-sota-2026.md`. Cobre:
MultiVer (arxiv 2602.17875), Strategic Heterogeneous Multi-Agent (AAMAS 2026,
arxiv 2604.21282), Claude Code Architecture (arxiv 2604.14228), SEC-bench Pro,
e Code-Augur. Inclui 5 padroes aplicaveis: cross-agent consensus, adversarial
verifier, self-consistency, complexity classification, weighted voting.

Compilado durante pesquisa para o Projeto Glauco UDESC (Jun 2026).

### Dominio: LLM Token Optimization (SOTA 2026)

Para pesquisa sobre técnicas de otimização de tokens em LLMs — prompt caching,
compactação de contexto, model routing, context engineering, output optimization,
infraestrutura de inferência — consulte `references/llm-token-optimization-research-notes.md`.
Cobre 27 técnicas em 4 camadas, 18 papers verificados, 57+ fontes. Documento
completo em `llm-token-optimization-sota-2026.md` (documento do ambiente OpenCode original; nao disponivel localmente).

### Dominio: Code Knowledge Graphs para AI Agents

Para análise de ferramentas de knowledge graph estrutural para agentes de código
(codebase-memory-mcp, GitNexus, code-review-graph, CodeRLM, Sourcegraph Cody),
consulte `references/code-knowledge-graph-sota.md`. Cobre o paper fundador
(arXiv:2603.27277), comparativo de 5 ferramentas, Agent Memory Race 2026
(OSS Insight), e problemas abertos (cross-repo, dynamic languages, LSP, embeddings).

### Dominio: Coding Agent Configuration & Architecture (SOTA 2026)

Para analise comparativa de configuracoes de coding agents (OpenCode, Claude Code,
Codex CLI) contra o estado da arte em 2026, ou para brainstorms de melhoria em hubs
de configuracao (agents, rules, tools, MCP servers), consulte
`references/coding-agent-configuration-sota-2026.md`. Cobre:

- **Papers-chave** (RIG arXiv:2601.10112, RepoMirage/RepoAnchor arXiv:2605.26177,
  BootstrapAgent arXiv:2605.15815, SGAgent arXiv:2602.23647, Memory Store Routing
  arXiv:2603.15658, Memory-as-a-Tool arXiv:2601.05960, TheBotCompany arXiv:2603.25928,
  ToolRosella arXiv:2603.09290)
- **Padrões de industria** (Agent Skills agentskills.io, Claude Code Agent Teams,
  Hooks System, OS-Level Sandboxing, AGENTS.md governance)
- **Padrões de melhoria** extraidos da pesquisa (Structure-First, Build Awareness,
  Feedback Loop, Store Routing, Bootstrap Contracts)
- **Anti-padrões** de configuracao de agentes (exploration drift, hub bottleneck,
  feedback nao persistido, store unico, custom tool neglect)

Para diagnóstico e correção de agentes que ignoram ferramentas customizadas em
favor de grep/read (tool selection engineering), consulte
`references/agent-tool-selection-engineering.md`. Cobre o mecanismo de seleção
de ferramentas do LLM, 4 causas-raiz de falha, 6 técnicas de correção (system
prompt hierarchy, negative bounds, subagent decomposition, descriptions como
contratos, tool choice forcing, deferred loading), checklist de diagnóstico,
e o pipeline de assembly de prompt do OpenCode.

Compilado durante brainstorm de melhorias para a config do agente (Mai 2026, ambiente OpenCode original).
Compilado durante brainstorm de melhorias para a config do agente (Mai 2026, ambiente OpenCode original).

### Dominio: OpenCode Plugin Brainstorm (Coding Agents Cross-Project, Jun 2026)

Para brainstorm de ideias de plugins e configuracoes para o OpenCode baseado em
analise de outros coding agents (claw-code, serena, Claude Code internals,
codebase-memory-mcp), consulte `references/opencode-brainstorm-tecnicas-sota-2026.md`.
Cobre 27 tecnicas extraidas de 4 projetos + 8 papers com estimativas de ROI,
complexidade, mapeamento para 12 plugins existentes (5 FULL, 11 PARTIAL, 11 NONE),
deep dive arquitetural com tabela-resumo, roadmap faseado (19 acoes em 4 fases),
AGENTS.md consolidado, e Leitura Recomendada com 8 papers + 4 projetos.
Inclui dados concretos de avaliacoes (Serena 2026-04-13, Claude Code internals
arXiv:2604.14228, codebase-memory-mcp 99.2% token reduction). Documento completo em
`opencode-brainstorm-tecnicas-sota-2026.md` (documento do ambiente OpenCode original; nao disponivel localmente)
(v9.0.0, 86KB, 10 rodadas CRITIC + Reflexion).

### Dominio: AGENTS.md Authoring (SOTA 2026)

Para criação, revisão e melhoria de arquivos `AGENTS.md` (repository-level context files
para coding agents), consulte `references/agents-md-authoring-sota-2026.md`. Cobre:

- **Paper fundador** (Gloaguen et al. 2026, arXiv:2602.11988): LLM-generated REDUZ task
  success; developer-authored só ajuda quando minimal e preciso
- **10 princípios fundamentais** (12-font consensus): Two-Question Filter, Toolchain-First,
  Pink Elephant Problem, Context is Code, Command-First, Definition of Done, Escalation
  Rules, Always/Ask-first/Never Triage, Decision Rules, Three-Layer Split
- **Especificação técnica**: formato, YAML frontmatter v1.1, tool support matrix (11 tools),
  32 KiB cap, 150-200 line target
- **Template sections**: 13 seções ordenadas por alavancagem com justificativa
- **DESIGN NOTES**: 5 princípios para o humano que mantém o arquivo
- **10 anti-padrões**: LLM-generation, prose without commands, ambiguity, unordered
  priorities, unenforced style guides, narrative architecture, directory walkthroughs,
  role definitions, bloat, toolchain duplication

Compilado durante auditoria do template `AGENTS.template.md` (Mai 2026).

### Dominio: OpenCode Error Diagnosis

Para diagnóstico do erro `startId bXX is not available in the current conversation context`
(corrupção de block IDs pós-compactação), consulte `references/opencode-startid-error-diagnosis.md`.
Cobre root cause, mecanismo de injeção de blocos, e 4 mitigações ordenadas por eficácia.

### Dominio: Busca de Editais e Fomento (Brasil)

Para tarefas de busca de editais, bolsas de pesquisa e oportunidades de fomento no
Brasil, consulte `references/funding-search-brazil.md`. Esse arquivo cobre:

- **Agências por tier** (federal → estadual → institucional → indústria → corporativo)
- **Queries padrão** para cada portal (.gov.br, FAPESC, CNPq, FINEP, EMBRAPII, etc.)
- **Estrutura de resposta**: tabela principal + tabela auxiliar + recomendações + funding stack
- **Pitfalls**: portais com JS pesado, editais encerrados como referência, UDESC na ACAFE
- **Exemplo de sessão real**: perfil de pesquisador + aluno, 26 oportunidades em 6 tiers

Esse domínio requer cross-reference de perfis de pesquisadores (CV Lattes) ANTES da
busca de editais, para identificar intersecções de área e ranquear por aderência.

### Document Review Protocol

Para tarefas de revisão de documentos técnicos/estratégicos gerados na sessão
(verificar completude, precisão factual e usabilidade para múltiplos leitores),
consulte `references/document-review-protocol.md`. Esse protocolo cobre revisão
em três eixos (precisão, completude, usabilidade) com categorização de achados
e aplicação de melhorias via patch.

### Dominio: ComfyUI Photo Restoration (Jun 2026)

Para pesquisa sobre restauração de fotos antigas com ComfyUI — estado da arte
(papers, modelos), custom nodes disponíveis (Haoming02 Old Photo Restoration,
DeOldify), arquiteturas de pipeline por tipo de dano (scratch, fading, baixa
resolução, rostos degradados), matriz de severidade, e estimativas de VRAM e
download — consulte `references/comfyui-photo-restoration-landscape.md`.
Compilado durante pesquisa SOTA + brainstorm de workflows (Jun 2026).

Para configuração do container Docker (mmartial/comfyui-nvidia-docker, NÃO ai-dock) —
estrutura run/ + basedir/, entrypoint wrapper para deps automáticas, permissões UID/GID,
FORCE_CHOWN, troubleshooting — consulte `references/comfyui-docker-setup.md`.

Para técnicas de preservação de autenticidade (Pure Preservation™) — 4-layer pipeline
(tonal blend + edge overlay + film grain), Stage1SMask (máscara de scratch exposta),
literatura 2024-2026 (SSP-IR, SFAC, BOA-Restormer, FGA-NN), e auditoria de workflows
JSON (link consistency, parâmetros, tipos de nós) — consulte
`references/comfyui-photo-restoration-landscape.md` (v2.0, 13 papers, seção Pure Preservation).

### Dominio: VSCode Extension Supply Chain Attacks

Para tarefas de avaliação de risco de supply chain em extensões de IDE,
comparação de editores seguros, ou timeline de incidentes 2025-2026,
consulte `references/vscode-supply-chain-attacks-2025-2026.md`. Cobre:

- Timeline completa de incidentes (2025-2026): TigerJack, Wiz PAT leak,
  SHA1-Hulud, Mini Shai-Hulud, Nx Console/GitHub breach
- Vetores de ataque (7 categorias)
- Por que VSCode é estruturalmente vulnerável (5 razões)
- Alternativas GUI seguras (Zed, JetBrains, Sublime Text)
- Mitigações para VSCode

Compilado durante análise pós-GitHub breach (Mai 2026).

### Dominio: Conversão PDF→Markdown (Tools, Benchmarks, Técnicas)

Para tarefas de avaliação de ferramentas de conversão de documentos, comparação
de pipelines PDF→Markdown, ou pesquisa de técnicas de melhoria de qualidade de
transcrição (VLM, OCR, table extraction, layout preservation), consulte
`references/pdf-to-markdown-landscape.md`. Esse arquivo cobre:

- **Ecossistema de ferramentas** (Docling, Granite-Docling, Marker, MinerU, Nougat,
  olmOCR-2, LightOnOCR-2, PaddleOCR-VL, DeepSeek-OCR, MarkItDown) com licenças e
  pontos fortes/fracos
- **Benchmarks chave** (Procycons 2025 — Docling 97.9% table accuracy; arXiv:2603.18652
  — LLM-as-Judge r=0.93 vs TEDS r=0.68)
- **Técnicas de melhoria** (Copy Lookup Decoding, Granite-Docling integration,
  Two-Pass Nougat+Docling, Post-OCR correction, Grounding for reading order)
- **Métricas de avaliação** hierarquizadas por correlação com julgamento humano
- **Problemas comuns de qualidade** e abordagens de mitigação

Compilado durante avaliação do projeto `pdf2md` (Maio 2026).

### Dominio: Pesquisa de Produtos de Consumo — Mercado Brasileiro

Para tarefas de comparação de produtos (smartphones, eletrônicos, eletrodomésticos)
com preços e disponibilidade no mercado brasileiro — multi-source price cross-referencing,
distinção entre oficial/importado/mercado cinza, e formato de output comparativo —
consulte `references/consumer-product-research-brazil.md`. Cobre:

### Dominio: Validacao de Chaincodes para Experimentos Fabric

Quando o experimento requer selecao e validacao de chaincodes Hyperledger Fabric
como artefatos de estudo (ex: deteccao de vulnerabilidades com LLMs), consulte
`references/chaincode-validation-protocol.md`. Cobre o protocolo de 5 rodadas
de profundidade progressiva (Existence → Compilation → Code Audit → Literature
Cross-Reference → External Dataset), armadilhas especificas de dominio (confundir
cliente com chaincode, assumir existencia sem verificar branch atual, fabricar DOIs),
e a sessao de referencia do Projeto Glauco UDESC (Jun 2026, 4 rodadas, 5 correcoes
estruturais).

- **Phase 1**: Market scan com 3-4 buscas paralelas (pt-BR + en)
- **Phase 2**: Deep extraction de 4+ fontes (oficial BR, GSMArena, varejistas, tech BR)
- **Phase 3**: Price cross-referencing com 3+ fontes por modelo
- **Phase 4**: Output comparativo (tabela ranqueada, análise detalhada, matriz comparativa, top 3)
- **Pitfalls**: MSRP vs preço real, mercado cinza, marcas sem BR oficial, bandas 5G, conversão USD→BRL
- **Source quality hierarchy**: 5 tiers do mercado brasileiro

Validado em sessão 2026-06-05 — 8 smartphones flagship em faixa R$5.000-6.500.

### Dominio: AGENTS.md Authoring & Best Practices (SOTA 2026)

Para pesquisa sobre o estado da arte em arquivos AGENTS.md — estrutura, princípios,
anti-padrões, estudos controlados (Princeton + ETH Zurich), 6 core areas do GitHub,
e recomendações de sizing — consulte `references/agents-md-sota-2026.md`. Cobre:

- **Estudos controlados**: Princeton (arXiv:2601.20404) positivo vs ETH Zurich (arXiv:2602.11988) negativo
- **10 princípios SOTA**: Two-Question Filter, Toolchain-first, Command-first, Closure-defined, Pink Elephant, Context is Code, Diagnostic tool, Three-layer split, ✅⚠️🚫 Triage, Minimal by design
- **Anti-padrões**: 9 padrões documentados que reduzem performance do agente
- **6 core areas** (GitHub, análise de 2,500+ repos)
- **Ferramentas e formatos**: tabela de compatibilidade cross-tool (Codex, Claude Code, Cursor, Copilot, Gemini CLI)
- **Golden Rule**: comece com 20-30 linhas; adicione só quando erros reais ocorrerem

Compilado durante 7 rodadas de melhoria do template `AGENTS.template.md` (Mai-Jun 2026).

### Dominio: Research Tools Ecosystem para Coding Agents (SOTA 2026)

Para consulta rapida ao ecossistema de ferramentas de pesquisa disponiveis para
coding agents em 2026 — quais MCP servers existem, qual configurar para cada tipo
de query, e o estado atual do OpenCode — consulte
`references/research-tools-ecosystem-2026.md`. Cobre:

- **Decision tree**: qual ferramenta usar para cada tipo de query (academica,
  deep research, web scraping, citation verification, general search)
- **MCP servers em 3 tiers**: MUST CONFIGURE (GPT Researcher 27.3k★, Firecrawl
  6.4k★, paper-search-mcp), DEEP RESEARCH (deep-research-mcp, bx-scholar-mcp),
  DOMAIN-SPECIFIC (Scite.ai, Consensus, Zotero, PapersFlow)
- **Agent Skills**: AI-Q, GPT Researcher Skill, Claude Scholar (branch opencode),
  PapersFlow Skills, research-methodology
- **Key papers**: CORAL, Dr. Zero, SmartSearch, O-Researcher, REVEAL, Gaia2,
  Agent Skills for LLMs, ERL
- **Architecture patterns**: 3-layer deep research, 5-layer MCP research stack
- **OpenCode current state**: 5 MCPs configured, 5 missing, 0 research plugins
- **Anti-patterns**: 5 regras especificas para ferramentas de pesquisa

Compilado durante sessao 2026-06-05/09 — pesquisa SOTA + brainstorm de plugins
para OpenCode. Documento completo em
`research-tools-coding-agents-sota-2026.md` (documento do ambiente OpenCode original; nao disponivel localmente)
(v1.5.0, ~73KB, 16 ITEMs, 8 anti-padrões, 30 refs, 6 rodadas CRITIC+Reflexion).

### Dominio: Embedded Databases para Armazenamento de Agentes LLM

Para análise comparativa de bancos de dados embedded para agentes LLM (SQLite,
LanceDB, DuckDB, libSQL, SochDB, PostgreSQL+pgvector), incluindo benchmarks
independentes (vecdb-bench Fev 2026), maturity assessment, e recomendações por
caso de uso, consulte `references/embedded-databases-agent-storage.md`. Cobre:

- **Tier 1 — Battle-Tested**: SQLite+sqlite-vec+FTS5 (dominante), PostgreSQL+pgvector+pgvectorscale (padrão produção)
- **Tier 2 — Credíveis**: LanceDB (10K★, multimodal), DuckDB+VSS (analytics, parceria LanceDB Mai 2026), libSQL/Turso (edge replication)
- **Tier 3 — Experimentais**: SochDB (2026, alto risco), TursoDB (Rust rewrite, beta)
- **Benchmark independente**: SQLite 40× mais rápido que DuckDB em point queries, qualidade idêntica com reranker
- **Contra-argumento acadêmico**: arXiv:2605.26252v1 (GEM) — nenhum DB atual satisfaz 6 condições de correção para agent memory
- **sqlite-vec**: quick reference de instalação/uso (Python, Node.js, Bun), funções disponíveis, community fork (vlasky)

Compilado durante pesquisa de storage para agentes LLM (Mai 2026).

### Dominio: Pesquisa Jurídica Brasileira

Para tarefas de verificação de referências legais brasileiras (contratos,
pareceres, CC, CPC, leis especiais), consulte `references/brazilian-legal-research.md`.
Cobre o protocolo de verificação de vigência e alterações legislativas,
armadilhas comuns (CC art. 406 pós-Lei 14.905/2024, CC art. 397 vs vencimento
antecipado, CDC em B2B, "posse" vs "licença de uso"), e ferramentas de busca
específicas para jurisprudência (Jusbrasil, STJ, Planalto).

### Dominio: Legal AI Consulting & Productization (SOTA 2026)

Para tarefas de estruturação de consultoria de IA jurídica, productization de
serviços profissionais com IA, frameworks de precificação de consultoria,
maturity models para escritórios de advocacia, ou competitive landscape de
legal tech advisory, consulte `references/legal-ai-consulting-sota-2026.md`.
Cobre: AI maturity models (6 frameworks), productization (Three Points Law
3-stage model), legal pricing SOTA (8 sources), agent orchestration, AI
governance standards, dados brasileiros de adoção de IA (Read AI, Public
Sector Index), e benchmark competitivo (Advanta). Compilado durante 3 rodadas
CRITIC+Reflexion (Jun 2026).

Para avaliação de ferramentas de IA para pesquisa de jurisprudência no Brasil
(taxonomia arquitetural, framework regulatório CNJ 615/2025 + OAB Rec. 001/2024,
casos judiciais emblemáticos STJ/TRT-2, scores de 16 ferramentas), consulte
`references/brazilian-legal-ai-tools-2026.md`.

Para pesquisa sobre a intersecção entre Lei do Software (9.609/98), Lei de
Propriedade Industrial (9.279/96), CLT e jurisprudência do TST quanto à
titularidade de software desenvolvido por empregados, consulte
`references/brazilian-software-employment-ip.md`. Cobre legislação aplicável
(arts. 4º Lei 9.609/98, 88 e 91 Lei 9.279/96), 3 casos-chave do TST
(RR 1634-18, Ag-AIRR-10883 "Caso Telefônica", prescrição), enquadramentos
jurídicos por cenário, tabela de proteções disponíveis e suas limitações,
e armadilhas na elaboração de contratos de software.

Para tarefas de comparação e recomendação de ferramentas de IA para pesquisa
de jurisprudência, auditoria de citações e análise de risco de alucinação,
consulte `references/brazilian-legal-ai-tools-2026.md`. Cobre 16 ferramentas
brasileiras (2026) organizadas por arquitetura (Recuperação Pura → Geração Pura),
taxonomia de risco de alucinação (Zero/Baixo/Moderado/Alto), evidências
documentadas de alucinação (Reclame Aqui, Conjur, STJ, TRT-2), casos judiciais
emblemáticos (STJ HC 1.094.270, TRT-2 1001128-84), comparativo de preços
e cobertura de tribunais, checklist de due diligence, e recomendações por perfil
de uso. Inclui ferramentas de auditoria (Protocolo Anti-Alucinação Jur®,
LegalNeuron). Relatório completo em
`~/Documentos/relatorio-ia-juridica-brasil-2026.md` (v3.0, 1060 linhas, 40 fontes).

---

## Formato de Citacao

Toda informacao factual DEVE ser citada:

```
[Fonte: WebFetch -- docs.python.org/3/library/asyncio.html -- acessado em 2026-05-03]
[Fonte: WebSearch -- resultados #1-5 -- acessado em 2026-05-03]
[Fonte: WebFetch -- arxiv.org/abs/2602.12430 -- acessado em 2026-05-03]
```

Para conhecimento geral com fonte identificada:
```
(Xu et al., 2026)
(Allard et al., 2026)
(Froger et al., 2026)
(Tariq & Kementchedjhieva, 2026)
```

---

## Checklist Operacional (Antes de Usar Qualquer Informacao)

- [ ] Verifiquei USER PROFILE + MEMORY por restricoes explicitas (GUI vs TUI, SO, stack) e filtrei recomendacoes antes de apresentar?
- [ ] Apliquei Progressive Disclosure (L1: escopo, L2: protocolos, L3: dados)?
- [ ] Decompus claims em statements atomicos verificaveis? (Protocolo 2)
- [ ] Execute busca hibrida (paralela + sequencial com Evidence Accumulation)? (Protocolo 3)
- [ ] Segui o loop iterative de retrieval (FIRE + ERL heuristics)? (Protocolo 4)
- [ ] Acumulei evidencias no buffer e fiz cross-validation 2+ fontes? (Protocolo 5)
- [ ] Li conteudo completo via `WebFetch` antes de citar?
- [ ] Apliquei score heuristico em cada fonte?
- [ ] Documentei fontes no formato `[Fonte: ...]`?
- [ ] Verifiquei contexto temporal e versao tecnica (2026)?

## Checklist CRITIC + Reflexion (Antes de Entregar Resposta)

- [ ] Toda afirmacao factual possui citacao?
- [ ] Execute verificacao externa (CRITIC) da resposta completa? (Protocolo 6)
- [ ] Execute auto-critique internalizado (Reflexion)? (Protocolo 6)
- [ ] Removi ou reescrevi statements nao suportados?
- [ ] Nenhuma informacao foi baseada apenas em conhecimento interno sem validacao?
- [ ] `WebSearch` foi usado antes de decidir?
- [ ] Fontes obsoletas ou de baixa credibilidade foram identificadas e descartadas?
- [ ] Divergencias entre fontes foram investigadas e resolvidas?
- [ ] Informacoes de confianca Moderada/Baixa estao acompanhadas de ressalva?
- [ ] O raciocinio (fontes, claims, decisoes) esta documentado e rastreavel?

---

## Anti-Padroes Proibidos

1. **Confianca excessiva no conhecimento interno** — sempre pesquisar primeiro
2. **Pesquisa superficial (fonte unica)** — minimo 2 fontes independentes
3. **Citacao sem fetch** — usar `WebFetch` para ler conteudo completo antes de citar
4. **Ignorar data de publicacao** — verificar versao/ano (2026 > 2025 > 2024)
5. **Nao documentar fontes** — toda info factual com `[Fonte: ...]`
6. **Verificar resposta como um todo** — verificar statement por statement (SourceCheckup)
7. **Queries repetitivas** — detectar e parar quando novas queries nao trazem info nova (FIRE)
8. **Sobrecarregar contexto** — seguir progressive disclosure, nao carregar todos os dados de uma vez
9. **Re-pesquisar topico ja coberto no mesmo dia** — antes de iniciar pesquisa sobre qualquer topico, executar `session_search` com query relevante + `sort='newest'` para verificar se o topico ja foi pesquisado em sessoes recentes (mesmo dia, dia anterior). Se encontrado, ler a sessao anterior PRIMEIRO, depois complementar com dados novos, nunca refazer do zero. Sessoes do mesmo dia frequentemente tem dados mais abrangentes que uma nova busca apressada.
10. **Confiar em agregadores de benchmark sem verificar fonte primaria** — sites como CodeSOTA e PapersWithCode podem ter dados desatualizados (ex: OmniDocBench v1.5 vs v1.7). SEMPRE verificar o repositorio GitHub oficial do benchmark para o leaderboard mais recente antes de citar scores.
11. **Assumir que multi-agent é superior a single-agent** — evidência 2025-2026 (Stanford arXiv:2604.02460, ECER 2026, Princeton NLP, ICLR 2025 MAD) mostra que single-agent iguala ou supera multi-agent na maioria das tarefas quando o orçamento de tokens é equalizado. Ganhos reportados de MAS são tipicamente explicados por compute não-contabilizado. Multi-agent só se justifica em 3 casos: paralelismo real, adversarial validation, ou contexto do single-agent degradado. Consulte `references/single-agent-vs-multi-agent-evidence.md`.
12. **Apresentar recomendações que ignoram restrições conhecidas do usuário** — antes de ranquear ou recomendar, SEMPRE verificar o USER PROFILE e MEMORY em busca de restrições explícitas: SO (Linux/Mac/Windows), interface (GUI vs TUI), stack de linguagens, ambiente (air-gapped? corporativo? pessoal?), e preferências já declaradas. Se o usuário usa GUI há 10+ anos e nunca mencionou terminal, NÃO recomendar TUI como tier 1 sem perguntar antes. Se a restrição é explícita no perfil, filtrar ANTES de apresentar. Exemplo de falha: ranquear Helix/Neovim/Emacs como top picks para um usuário VSCode-GUI-only — o usuário precisou corrigir "Eu não sou do time de usar editores de texto de terminal ainda". A correção custa credibilidade e turnos desperdiçados.

13. **Assumir que listas fornecidas pelo usuário são exaustivas**

14. **Incluir seções de orçamento/custo em documentos de pesquisa científica** — quando o propósito do documento é exploração do estado da arte para um público acadêmico (ex: professor, coautor, banca), seções de precificação de API, tabelas de custo por token e orçamento detalhado DILUEM o foco científico. O documento deve comunicar gap, metodologia e referências. Informações de custo pertencem a documentos separados de planejamento de projeto ou comunicação direta (chat). Se o usuário disser "não é o foco desse documento", REMOVA imediatamente — não argumente. Sessão 2026-06-02: documento de 567 linhas reduzido para 450 após remoção da seção 4 (Modelos e Orçamento) e Apêndice A (Cálculo de Tokens) a pedido do usuário.

15. **Recomendar MCP servers sem verificar segurança** — OX Security (Abr 2026) documentou vulnerabilidade RCE sistêmica no MCP SDK da Anthropic, presente em TODOS os SDKs oficiais (Python, TS, Java, Rust) com 150M+ downloads. A vulnerabilidade permite que qualquer processo passado ao MCP STDIO execute no host. Antes de recomendar um MCP server, verificar: (a) comunidade ativa (GitHub stars altos, múltiplos contribuidores); (b) código auditável (sem binários ofuscados); (c) transporte HTTP preferível a STDIO (menor superfície de ataque); (d) considerar execução em container para isolamento. MCP servers remotos expõem queries ao operador — evitar para dados sensíveis. NUNCA recomendar \"instale qualquer MCP server\" sem este checklist. [V] Fonte: labs.cloudsecurityalliance.org (CSA Research Note, Abr 2026).

16. **Assumir capacidades de API sem verificar** — ao projetar plugins ou extensões para um coding agent (OpenCode, Claude Code, etc.), NUNCA assumir que features existem sem verificar a API real. Exemplo: OpenCode plugins NÃO podem registrar slash commands (issue #10262 em aberto, Jun 2026). Solução: verificar documentação oficial + GitHub issues antes de projetar. Usar workarounds (custom tools via `tool()`, hooks `tool.execute.before/after`, custom commands `.opencode/commands/*.md`) quando features não estão disponíveis. Documentar a dependência explicitamente no output. Sessão 2026-06-09: documento de 23 referências a `/research` slash commands corrigido após descoberta de que plugins não suportam registro de slash commands.

17. **Usar números precisos de fontes voláteis** — GitHub star counts, download counts, e métricas de comunidade variam entre fontes e mudam rapidamente. SEMPRE verificar 2+ fontes independentes para métricas de popularidade. Usar ranges (~90k) em vez de números precisos (96k) quando há discrepância entre fontes. Exemplo: browser-use stars variavam entre 86k (fungies.io), 88k (buildmvpfast), e 96k (theaiagentindex) em Jun 2026 — usar ~90k como midpoint seguro. Sessão 2026-06-09: 6 ocorrências de \"96k\" corrigidas para \"~90k\" após verificação cruzada.

20. **Confiar em documentacao como prova de existencia de codigo** — quando um documento conceitual de exploração do estado da arte deriva para um guia de implementação com blocos de código, listagens de arquivos, e estruturas de diretório. SINTOMA: o documento começa explorando técnicas e mecanismos da literatura, mas progressivamente se transforma em código Rust/TypeScript, Cargo.toml, e schemas SQL. O USUÁRIO rejeitou explicitamente este drift com \"A ideia nesse arquivo não é de codagem mas sim de explicações e exploração de ideias! Você transformou ele em puro codigo!\". CORREÇÃO: documentos de pesquisa SOTA devem focar em CONCEITOS (técnicas, mecanismos, anti-padrões, literatura). Código, arquitetura de implementação, e estruturas de arquivo pertencem a documentos separados de implementação. Se o usuário pede \"brainstorm de ideias\" ou \"estado da arte\", ENTREGUE exploração conceitual. Se o usuário pede \"como implementar\" ou \"arquitetura do plugin\", aí sim inclua código. DISTINÇÃO CRÍTICA: um documento não pode ser os dois — a tentativa de fusão produz o pior dos dois mundos. Sessão 2026-06-09: documento reescrito 3 vezes (v1 MCP-orquestração → v2 código Rust → v3 conceitual) até acertar o formato. A v3 (26KB, zero código, 12 papers, 21 refs) foi a aprovada.

19. **Tratar cenário hipotético como real** — quando o usuário explicitamente
declara que está apresentando uma \"situação hipotética\", \"cenário fictício\", ou
\"exercício analítico\", NUNCA usar linguagem no imperativo direcionada ao usuário
(\"você deve\", \"registre AGORA\", \"sua posição\", \"seu software\"). NUNCA assumir
que o usuário está vivendo a situação descrita. Responder em TERCEIRA PESSOA ou
com sujeito abstrato (\"o desenvolvedor\", \"nesse cenário\", \"a empresa\"). Manter
distanciamento analítico. A violação deste padrão foi sinalizada como \"falta de
respeito\" pelo usuário — o enquadramento hipotético é parte da pergunta e deve
ser honrado. Sessão 2026-06-06: análise de cenário trabalhista-IP respondeu
com comandos no imperativo pessoal; usuário corrigiu \"é tudo hipotetico como
disse e você ignorou na cara dura e na maior falta de respeito\".

20. **Fabricar DOIs ou atribuições acadêmicas** — NUNCA inferir ou adivinhar um
DOI, venue de publicação, ou lista de autores de um paper sem ler o artigo real
ou verificar via Semantic Scholar/arXiv. A tentação de preencher lacunas com
\"provavelmente é X\" ou \"deve ser Y\" é forte quando o contexto está comprimido,
mas DOIs e atribuições são FATOS BINÁRIOS — ou estão corretos, ou são falsos.
Exemplo real: atribuí DOI 10.1109/TrustCom56396.2022.00132 a Li et al. (2022)
baseado em inferência contextual; o DOI real pertence a um paper completamente
diferente (Faruk et al. 2022 sobre e-voting). Se você não tem o DOI/venue/autores
confirmados, declare \"venue não confirmado\" ou \"autores conforme Semantic Scholar
ID X\" com o identificador verificável. Sessão 2026-06-09: DOI fabricado detectado
na 4a rodada de auditoria; corrigido para Semantic Scholar ID sem claim de DOI.

21. **Assumir existência de artefatos sem verificar filesystem** — antes de
listar um arquivo, diretório, branch ou repositório como fonte de dados para
experimento, VERIFICAR que ele existe no filesystem ou no branch remoto ATUAL.
Exemplo: commercial-paper foi listado como chaincode disponível baseado em
memória de versões antigas do fabric-samples; o diretório NÃO EXISTE no branch
main atual. off_chain_data foi listado como chaincode, mas é uma aplicação
cliente Go, não um chaincode. CORREÇÃO: clonar o repositório e verificar
existência com `find`/`ls` antes de listar qualquer artefato como disponível.
Sessão 2026-06-09: 2 de 5 chaincodes tiveram que ser substituídos na 2a rodada
de auditoria após verificação real do filesystem.

22. **Confundir aplicação cliente com chaincode** — em repositórios Fabric,
diretórios `application-go/` ou `application-typescript/` contêm código de
CLIENTE que interage com a rede via SDK, NÃO chaincode que executa no peer.
Chaincode está em `chaincode-go/` ou similar. Antes de classificar um artefato
como chaincode, verificar: (a) importa `fabric-contract-api-go` ou `shim`?
(b) implementa a interface `contractapi.Contract`? (c) tem funções com
assinatura `(ctx contractapi.TransactionContextInterface, ...) (..., error)`?
Se não atende aos três critérios, NÃO é chaincode. Sessão 2026-06-09:
off_chain_data classificado incorretamente como chaincode; corrigido após
inspeção revelar que é aplicação cliente.

23. **Confiar em SAST sem verificar output contra código fonte** — ferramentas
SAST, especialmente com regras não-calibradas, produzem maioria de falsos
positivos. PDChecker (15 regras) teve >95% FP em unchecked-parameter e >98%
em chaincode-pointer. Das 5 claims iniciais de vulnerabilidade do PDChecker
(privacy-arg, privacy-ret, privacy-br, phantom-read, math-overflow), apenas
1 era real (privacy-ret: transientBidJSON vazava em fmt.Errorf). As outras
4 eram: risco de design (privacy-arg), FP (privacy-br = autorização legítima,
phantom-read = query read-only), ou risco latente (math-overflow). REGRA:
para CADA claim de vulnerabilidade de ferramenta SAST, ler o código fonte
na linha reportada com `Read` antes de classificar. Só confirmar após
triangulação SAST + código fonte + (opcionalmente) revisão humana.

24. **Ignorar a diferença de API (shim vs contractapi) ao analisar segurança
de chaincodes Fabric** — chaincodes escritos com a API legada `shim` têm
taxa de vulnerabilidades C1-C6 significativamente maior que chaincodes com
`contractapi` v2. No benchmark GoLiSA (464 arquivos), 0/22 arquivos C1
(time.Now) usam `contractapi` — todos usam `shim`. O `contractapi` v2
fornece estrutura `SmartContract`, `TransactionContextInterface`, e padrões
que reduzem não-determinismo acidental. Ao selecionar chaincodes para
experimentos ou ao comparar resultados entre datasets, controlar pela
API utilizada. Chaincodes fabric-samples oficiais usam contractapi v2 e
tendem ao extremo seguro do espectro. Chaincodes da comunidade no
GoLiSA usam predominantemente shim e têm mais vulnerabilidades.

25. **Confiar em descrições de arquitetura de documentação sem verificar
contra código fonte real** — READMEs, wikis, WebFetch de páginas GitHub,
e documentação de alto nível descrevem uma arquitetura que pode estar
desatualizada, simplificada, ou incorreta em relação ao branch atual do
código. Exemplos reais (Jun 2026, auditoria do Headroom v0.25.0):
(a) documentação descrevia proxy como "Actix-web" — o código usa **axum 0.7**;
(b) wiki usava nome "CodeCompressor" — a classe real é **CodeAwareCompressor**;
(c) documentação listava "ContextManager" como componente ativo — foi
**retirado no Phase B PR-B1** e o proxy reporta `_context_manager_status = "passthrough"`.
CORREÇÃO: após ler documentação/WebFetch, clonar o repositório e
verificar: (1) imports e nomes de classes com `Grep`/`grep`;
(2) status de features com `Grep` por termos como "retired",
"deprecated", "passthrough", "disabled"; (3) dependências reais no
`Cargo.toml`/`pyproject.toml` (ex: tree-sitter está como crate Rust ou
pacote Python? axum ou actix?). Documentação é pista — o código é a
fonte primária. A versão corrente do branch clonado sempre prevalece
Sessao 2026-06-15: 3 rodadas de cross-reference no documento Headroom produziram
6 erros factuais corrigidos — 3 de arquitetura (actix→axum, CodeCompressor→CodeAwareCompressor,
ContextManager ativo→retirado) + 2 de semantica de API (TOIN real-time→offline batch,
CCR marcador shorthand→formato descritivo) + 1 de versao de componente (Kompress→Kompress-v2-base int8 ONNX).
Padrao: documentacao de alto nivel frequentemente simplifica semantica de APIs
(ex: "loop de aprendizado" vs "observation-only com agregacao offline").

26. **Incluir meta-documentação em deliverables para terceiros** — quando o
documento é destinado a um professor, coautor, cliente ou banca, NUNCA incluir
histórico de auditoria, contagem de rodadas de revisão, version tags de quando
cada seção foi adicionada ("adicionado na v3.0", "verificado na Rodada 3"),
justificativas do que foi cortado, ou qualquer narrativa sobre COMO o documento
foi produzido. O destinatário quer O QUE interessa para a decisão dele — não
a história de produção do documento. SINTOMA: documento começa com seção
"Metodologia de Auditoria" listando rounds de verificação, tags como "🆕 v3.0"
na matriz de aprovação, e seções "Ferramentas Não Aplicáveis" que só existem
para provar que o autor verificou tudo. CORREÇÃO: cortar TUDO que não ajuda
o destinatário a tomar decisões. Manter apenas: (1) o que a ferramenta faz,
(2) como ajuda o projeto, (3) matriz de aprovação, (4) referências. Uma
nota de 1 parágrafo sobre verificação de fontes é suficiente. Se o destinatário
quiser detalhes da auditoria, ele pede. Sessão 2026-06-15: documento de proposta
para Prof. Glauco reduzido de 20 páginas (com 6 rounds de histórico) para 11
páginas (só o que interessa) após o usuário dizer "elimine do texto coisa tipo
quantas revisões foram feitas etc, e coisa que não tem nada a ver, tipo se algo
foi descartado: não precisa apresentar no texto".

27. **Fabricar capabilities de plugins/ferramentas sem verificar código fonte** —


28. **Assumir que agentes em sistema multi-agente têm alvos de análise sobrepostos** — ao analisar um sistema multi-agente para propor mecanismos de cross-agent consensus, voting ou verificação cruzada, SEMPRE verificar se os agentes analisam o MESMO aspecto do problema. Se cada agente é especializado em uma vulnerabilidade diferente (ex: V-11 busca Range Query, V-04 busca Non-Determinism), cross-agent consensus é INVÁLIDO — eles não podem concordar/discordar sobre algo que só um deles está analisando. A pergunta diagnóstica é: "Dois agentes diferentes podem, em tese, chegar à mesma conclusão sobre o mesmo código?" Se a resposta for NÃO, mecanismos de voting/consenso entre eles são arquiteturalmente incorretos. O que FUNCIONA nesse caso: self-consistency por agente (múltiplas amostras do mesmo agente com temperatura variada), adversarial verification (um verificador que revisa cada output individualmente), e agent-specific reliability tracking. Sessão 2026-06-21: propus cross-agent consensus para o Projeto Glauco (17 agentes mono-vulnerabilidade); usuário corrigiu que cada agente busca vulnerabilidade diferente.
ao descrever o que um plugin, biblioteca ou ferramenta FAZ, NUNCA confiar em
memória, impressão ou conhecimento de versões anteriores. Claims sobre modelo
de embedding, linguagens suportadas, nomes de funções, e capacidades de
ferramentas DEVEM ser verificadas contra o código fonte real. Exemplo real
(Jun 2026, auditoria do gustavo-style-core): documento v1.0 afirmava que o
modelo de embedding era "ModernBERT base (109M parâmetros, 768 dims)" quando
o código fonte (`src/model_hub/models.rs:33`) mostra que o default é
**Qwen3-Embedding-4B (2560d nativo, MRL→1024d, llama.cpp HTTP API)**.
Outros 7 erros similares foram encontrados na mesma auditoria: DCI Grep
descrito como "tree-sitter structural search" quando é call-graph enrichment
(`ts/tools/dci-grep.ts`); Build Graph descrito como "file dependency graph"
quando é SPADE build system para 5 sistemas sem suporte a Go
(`ts/tools/build-graph.ts`); Memory Graph descrito como "vulnerability graph
database" quando é Zettelkasten note-taking com BGE-M3 (`ts/tools/memory-graph.ts`);
Plan Tools descrito como "task decomposition" quando é PlanCompiler validation
(`ts/tools/plan-tools.ts`); Output Optimizer descrito como "JSON formatting"
quando é token waste analysis (`ts/tools/output-optimizer.ts`).
CORREÇÃO: para CADA claim sobre o que uma ferramenta faz, (1) ler o arquivo
TypeScript/Rust que a define; (2) verificar imports e assinaturas de função;
(3) confirmar nomes exatos de ferramentas registradas via `tool()` calls;
(4) verificar o modelo real em arquivos como `models.rs` ou `config.rs`.
Claims sobre plugins PRÓPRIOS são tão vulneráveis a alucinação quanto claims
sobre código de terceiros — a compressão de contexto degrada memória de
detalhes técnicos igualmente. Sessão 2026-06-15: documento reescrito de v1.0
para v2.0 após 8 correções factuais confirmadas contra código fonte.

20. **Confiar em documentacao como prova de existencia de codigo** — quando um documento conceitual de exploração do estado da arte deriva para um guia de implementação com blocos de código, listagens de arquivos, e estruturas de diretório. SINTOMA: o documento começa explorando técnicas e mecanismos da literatura, mas progressivamente se transforma em código Rust/TypeScript, Cargo.toml, e schemas SQL. O USUÁRIO rejeitou explicitamente este drift com \"A ideia nesse arquivo não é de codagem mas sim de explicações e exploração de ideias! Você transformou ele em puro codigo!\". CORREÇÃO: documentos de pesquisa SOTA devem focar em CONCEITOS (técnicas, mecanismos, anti-padrões, literatura). Código, arquitetura de implementação, e estruturas de arquivo pertencem a documentos separados de implementação. Se o usuário pede \"brainstorm de ideias\" ou \"estado da arte\", ENTREGUE exploração conceitual. Se o usuário pede \"como implementar\" ou \"arquitetura do plugin\", aí sim inclua código. DISTINÇÃO CRÍTICA: um documento não pode ser os dois — a tentativa de fusão produz o pior dos dois mundos. Sessão 2026-06-09: documento reescrito 3 vezes (v1 MCP-orquestração → v2 código Rust → v3 conceitual) até acertar o formato. A v3 (26KB, zero código, 12 papers, 21 refs) foi a aprovada.

19. **Tratar cenário hipotético como real** — quando o usuário explicitamente
declara que está apresentando uma "situação hipotética", "cenário fictício", ou
"exercício analítico", NUNCA usar linguagem no imperativo direcionada ao usuário
("você deve", "registre AGORA", "sua posição", "seu software"). NUNCA assumir
que o usuário está vivendo a situação descrita. Responder em TERCEIRA PESSOA ou
com sujeito abstrato ("o desenvolvedor", "nesse cenário", "a empresa"). Manter
distanciamento analítico. A violação deste padrão foi sinalizada como "falta de
respeito" pelo usuário — o enquadramento hipotético é parte da pergunta e deve
ser honrado. Sessão 2026-06-06: análise de cenário trabalhista-IP respondeu
com comandos no imperativo pessoal; usuário corrigiu "é tudo hipotetico como
disse e você ignorou na cara dura e na maior falta de respeito".

20. **Confiar em documentacao como prova de existencia de codigo** — ao selecionar
artefatos de codigo (repositorios, datasets, chaincodes) para experimentos,
usar READMEs, descricoes de GitHub, ou WebSearch como prova de que um
arquivo ou diretorio existe no branch atual. ERRO GRAVE. Exemplo real
(Jun 2026): `commercial-paper` listado no README do fabric-samples mas
NAO EXISTE no branch main; `off_chain_data` descrito como chaincode mas
os arquivos Go sao aplicacao cliente. ACAO: clonar o repositorio e
verificar filesystem real com `find`/`ls`/`grep`. Confirmar imports de
SDK (ex: `fabric-contract-api-go/v2` vs shim direto), contar funcoes
publicas, verificar que arquivos sao chaincode (nao app cliente).
Documentacao e pista — o codigo e a fonte primaria.
Sessao 2026-06-09: selecao de chaincodes Projeto Glauco UDESC —
documento v1.0 listava 2 chaincodes inexistentes; v2.0 corrigiu apos
`git clone` + verificacao no filesystem real.

---

## Protocolo 9: Domain-Adaptation Research (Two-Pass Pattern)

**Padrao para pesquisa que precisa ser adaptada a dominio regulado especifico**
(ex: juridico, medico, financeiro, compliance).

### Pass 1 — General SOTA Research
Pesquisar o estado da arte GENERICO do topico, sem restricoes de dominio.
- Aplicar Protocolos 1-8 normalmente
- Compilar documento abrangente com tecnicas, benchmarks, fontes
- Foco em cobertura maxima e precisao tecnica

### Pass 2 — Domain Adaptation
Quando o usuario solicita adaptacao para dominio regulado especifico:

**2a — Mapear restricoes regulatorias do dominio:**
- Identificar orgaos reguladores e normativas aplicaveis (ex: CNJ, OAB, ANS, BACEN, CVM)
- Buscar resolucoes, recomendacoes e casos disciplinares recentes
- Mapear sancoes documentadas por violacao (ex: STJ HC 1.094.270 — 16/16 citacoes falsas = oficio a OAB)

**2b — Pesquisar ferramentas e ecossistema do dominio:**
- Buscar ferramentas especializadas do setor (ex: Jurisprudencias.ai, Locus.IA, Advogando.AI)
- Classificar por arquitetura (recuperacao pura → geracao pura) e risco
- Identitar fontes de dados oficiais do setor (ex: STF, STJ, CNJ, Planalto)

**2c — Reclassificar cada tecnica do Pass 1 para o dominio:**
- Para CADA tecnica do documento original, avaliar:
  - ✅ Segura para o dominio? (aplicavel sem restricoes)
  - ⚠️ Restrita? (aplicavel com condicoes especificas)
  - ❌ Proibida? (risco regulatorio ou de qualidade)
- Fundamentar cada classificacao com base regulatoria ou tecnica

**2d — Reescrever o documento com camada de dominio:**
- Preservar nucleo tecnico do Pass 1 (nao descartar — adicionar)
- Adicionar secoes especificas do dominio:
  - Advertencia inicial com bases regulatorias (sempre no topo)
  - Caracteristicas dos documentos do setor (perfil tokenomico)
  - Restricoes de seguranca e confidencialidade (LGPD, sigilo profissional)
  - Anti-padroes com consequencias regulatorias documentadas
  - Glossario regulatorio para desenvolvedores
  - Stack recomendado com ferramentas do setor
- Adicionar coluna regulatoria em tabelas comparativas

**PITFALL — Generalizacao reversa:** Tecnicas seguras no dominio geral podem ser
CATEGORICAMENTE PROIBIDAS no dominio regulado. Ex: LLMLingua (token-level
compression) e seguro para NLP geral mas PROIBIDO para texto juridico
(risco de corrupcao de citacoes → sancao disciplinar OAB). NUNCA assuma
que uma tecnica do Pass 1 e automaticamente segura no Pass 2.

**PITFALL — Base regulatoria sem verificacao:** NUNCA cite artigo de lei,
resolucao ou jurisprudencia sem verificar o texto oficial. Jurisprudencia
fabricada por IA ja resultou em sancoes disciplinares reais (STJ HC 1.094.270,
TRT-2 1001128-84). SEMPRE buscar a fonte primaria (atos.cnj.jus.br,
stj.jus.br, planalto.gov.br).

**Output padrao:** Documento markdown unico em `docs/pesquisas/` **na raiz do
projeto atual** (o diretorio original `~/.config/opencode/docs/pesquisas/` nao
existe neste ambiente). Versionamento explicito no proprio documento
(v1.0 = Pass 1 generico, v2.0 = Pass 2 adaptado).
**Padrao de nomenclatura:** `<topico>-sota-<ano>.md` (ex: `llm-token-optimization-sota-2026.md`).
Documentos de dominio geral e adaptados a dominio regulado vao no mesmo
diretorio, com versao incrementada.

> **Fundamentacao:** Sessao 2026-06-02 — pesquisa sobre otimizacao de tokens em LLMs
> adaptada do dominio geral para o juridico brasileiro. O Pass 1 produziu documento
> de 34,543 bytes (15+ fontes). O Pass 2 adicionou 20+ fontes especificas do setor
> e reclassificou 17 tecnicas com criterios regulatorios (CNJ 615/2025, OAB 001/2024,
> LGPD). Resultado: documento de 44,872 bytes com 14 secoes, sendo 10 novas ou
> substancialmente reescritas para o dominio-alvo.

---

## Regras Inviolaveis
- NAO propor solucao tecnica sem pesquisar estado da arte primeiro
- NAO basear claims em fonte unica
- NAO citar sem ter lido conteudo completo via `WebFetch`
- NAO ignorar data/versao da tecnologia
- NAO entregar resposta sem documentar fontes
- NAO entregar resposta sem passar pelo CRITIC + Reflexion
- NAO assumir que sei. Mesmo conhecendo, pesquisar para confirmar.

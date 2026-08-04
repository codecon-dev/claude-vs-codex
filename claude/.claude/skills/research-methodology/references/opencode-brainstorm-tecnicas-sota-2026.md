# OpenCode Brainstorm: Técnicas de Coding Agents Aplicáveis

> Documento completo: `~/.config/opencode/docs/pesquisas/opencode-brainstorm-tecnicas-sota-2026.md`
> (v9.0.0, Jun 2026, 86KB, ~1,620 linhas, 10 rodadas CRITIC + Reflexion)

## Sumário

Brainstorm de 27 técnicas extraídas de 4 projetos + 8 papers para implementação
como plugins ou configurações no OpenCode (`~/.config/opencode/`).

### Fontes

| Fonte | Tipo | Destaque |
|---|---|---|
| claw-code (ultraworkers) | Rust clean-room do Claude Code | TaskRegistry/TeamRegistry/CronRegistry, OmX+OmO+clawhip, 9-lane checkpoint, JSON structured output |
| serena (oraios) | MCP toolkit LSP + JetBrains | Symbol-level editing, "8-12 steps → 1 call", agent self-evaluation methodology |
| Claude Code internals | TypeScript v2.1.88 (arXiv:2604.14228) | 5-layer compaction, 7 safety layers, 9-step pipeline, 7 permission modes, hooks (27 events) |
| codebase-memory-mcp (DeusData) | KG engine C puro | 155 langs, Hybrid LSP, 14 MCP tools, 99.2% token reduction, PreToolUse hooks |

### 27 Itens (ordenados por #)

| # | Técnica | Origem | ROI | Cobertura Plugin |
|---|---|---|---|---|
| 1 | Hooks System (PreToolUse/PostToolUse) | Claude Code | Máximo | FULL (sarc-governance + context-firewall) |
| 2 | Compaction Pipeline Graduado (5-layer) | Claude Code | Máximo | PARTIAL (context-firewall) |
| 3 | Symbol-Level Code Addressing (Name Path) | Serena | Alto | NONE (depende de Serena MCP) |
| 4 | PreToolUse Graph Augmentation | codebase-memory-mcp | Máximo | PARTIAL (tool_router + dci-grep) |
| 5 | Permissões Graduadas (7 níveis) | Claude Code | Alto | PARTIAL (sarc-governance PAG+PAA) |
| 6 | Task Registry Multi-Agent | claw-code | Alto | NONE |
| 7 | Auto-Index + Background Watcher | codebase-memory-mcp | Máximo | FULL (auto-index) |
| 8 | Feedback-to-Memory Pipeline | arXiv:2601.05960 + ERL | Alto | PARTIAL (semantic-cache) |
| 9 | Deterministic Structured Output | claw-code | Médio | NONE |
| 10 | Architecture Overview 1-Call | codebase-memory-mcp | Máximo | PARTIAL (code-structure + cbm-mcp) |
| 11 | Blast Radius via Git Diff Impact | codebase-memory-mcp | Alto | FULL (trace_impact) |
| 12 | Dead Code Detection | codebase-memory-mcp | Médio | NONE |
| 13 | Build Graph Awareness (RIG) | arXiv:2601.10112 | Alto | FULL (rig_builder) |
| 14 | /.bootstrap Contracts | arXiv:2605.15815 | Médio | NONE |
| 15 | Memory Store Routing | arXiv:2603.15658 | Alto | PARTIAL (tool_router + auto_gate) |
| 16 | LSP Client Plugin | claw-code + Serena | Alto | NONE (depende de Serena MCP) |
| 17 | Structure-First Exploration | arXiv:2605.26177 | Máximo | PARTIAL (code-intelligence) |
| 18 | Context Budget Monitor | Claude Code | Médio | FULL (context-firewall) |
| 19 | Tool Result Clearing | Anthropic (Mai 2026) | Médio | PARTIAL (context-firewall interceptor) |
| 20 | Agent Teams Direct Messaging | Claude Code + arXiv:2603.25928 | Médio | NONE |
| 21 | Append-Only Session JSONL | Claude Code | Médio | FULL (sarc-governance audit trail) |
| 22 | Cross-Repo Intelligence | codebase-memory-mcp | Médio | NONE |
| 23 | ADR Management | codebase-memory-mcp | Médio | NONE |
| 24 | Tool Selection Engineering | agent-tool-selection-engineering.md | Máximo | PARTIAL (select-filter + tool_router) |
| 25 | clawhip Event Router | claw-code | Médio | NONE |
| 26 | Team-Shared Graph Artifact (.zst) | codebase-memory-mcp | Médio | NONE |
| 27 | SGAgent Localize→Suggest→Fix | arXiv:2602.23647 | Alto | NONE |

### Cobertura por Plugins Existentes

| Status | Count | % |
|---|---|---|
| FULL — já implementado | 5 | 18.5% |
| PARTIAL — cobertura parcial | 11 | 40.7% |
| NONE — não implementado | 11 | 40.7% |

**16 de 27 itens (59.3%) têm cobertura parcial ou total.** Os 11 NONE são
greenfield, sendo que 5 dependem de codebase-memory-mcp (já existente, só
integrar como MCP server em `opencode.jsonc`).

### Roadmap Faseado (19 ações em 4 fases)

**Fase 1 (Semanas 1-2, custo zero/baixo):**
1. Configurar codebase-memory-mcp como MCP server — 7 itens desbloqueados
   (ITEM 4 requer plugin nativo adicional via tool.execute.before)
2. Tool selection engineering (negative bounds + hierarchy)
3. Structure-First Protocol no system prompt
4. Tool Result Clearing
5. Feedback-to-Memory (heuristics.jsonl)

**Fase 2 (Semanas 3-6, custo médio):**
6. Compaction pipeline: snip + microcompact
7. Permissões graduadas: expandir sarc-governance
8. Task Registry MCP server
9. Build Graph: estender rig_builder
10. Integrar Serena MCP server (LSP + symbol addressing)

**Fase 3 (Semanas 7-12):**
11-15: Store Router, .bootstrap, clawhip-like, Cross-Repo, SGAgent protocol

**Fase 4 (Ongoing):**
16-19: Shared Artifact, ADR, JSON output, Dead Code Detection

### Dados Concretos da Pesquisa

- **Serena evaluation (2026-04-13):** Claude Opus 4.6, 20 tasks side-by-side.
  Cross-file rename: 8-12 passos → 1 chamada atômica. Single-file edits:
  built-in tools mais eficientes (menos payload).

- **Claude Code compaction:** 5 estratégias sequenciais ANTES de cada model
  call — pipeline, não operação única. Budget Reduction → Snip → Microcompact
  → Context Collapse → Auto-Compact.

- **codebase-memory-mcp:** 99.2% token reduction (3,400 vs 412,000 tokens).
  Linux kernel (28M LOC) em 3 minutos. 6-pass indexing pipeline.

- **RepoMirage (arXiv:2605.26177v1):** 66.80% → 49.78% (Perturb),
  66.8% → 25.3% (Extend). Acessar mais contexto não é suficiente.

- **RIG (arXiv:2601.10112):** +12.2% accuracy, -53.9% completion time.
  +17.7% em projetos multilinguagem.

- **SGAgent (arXiv:2602.23647):** 51.3% → 60.7% SWE-Bench-Lite.
  Localize→Suggest→Fix vs Localize→Fix direto.

- **PreToolUse hooks:** Estruturalmente não-bloqueantes (exit code 0 em
  todos os paths). NUNCA interceptam Read.

### Deep Dive Arquitetural

Documento completo inclui tabela-resumo (4 sistemas, LOC, diferencial, ITEMs) e
análise detalhada de mecanismos internos:
- **Claude Code:** queryLoop (9-step pipeline), 7 camadas de segurança,
  5 pre-model shapers, 4 mecanismos de extensão
- **Claw Code:** sistema tripartite OmX+clawhip+OmO, 9-lane checkpoint
- **Serena:** duplo backend LSP+JetBrains, modelo name path, agent
  self-evaluation methodology
- **codebase-memory-mcp:** 6-pass indexing pipeline, Hybrid LSP clean-room
  type resolution, PreToolUse graph-augmented grep protocol

### Seções Estruturais (10)

TL;DR → Origem → Mecanismos de Extensão → 27 ITEMs → Tabela-Resumo → Roadmap
4 Fases → Dependências (grafo topológico) → O Que NÃO Funciona → AGENTS.md
Consolidado → Mapeamento 12 plugins → Deep Dive 4 sistemas → Leitura
Recomendada (8 papers + 4 projetos) → Notas de Precisão (10 rounds)

# Coding Agent Configuration & Architecture — SOTA 2026

> Compilado durante brainstorm de melhorias para `~/.config/opencode/` (Mai 2026).
> Fontes: arXiv, web_search (Parallel, Exa), OpenCode docs, blogs de engenharia.
> **Brainstorm expandido (Jun 2026):** 27 itens detalhados de implementação com
> 4 fontes adicionais — claw-code (ultraworkers), serena (oraios), Claude Code
> internals (arXiv:2604.14228, VILA Lab), codebase-memory-mcp (DeusData).
> 6 rodadas CRITIC+Reflexion. Inclui mapeamento para 12 plugins existentes
> (5 FULL, 11 PARTIAL, 11 NONE), deep dive arquitetural, e roadmap faseado.
> Consulte: `references/opencode-brainstorm-tecnicas-sota-2026.md`

## Papers-Chave

### Repository Intelligence Graph (RIG)
- **arXiv:2601.10112** — Cherny-Shahar & Yehudai, Jan 2026
- Grafo determinístico de componentes buildáveis, testes, dependências
- +12.2% accuracy, -53.9% completion time para agentes
- +17.7% accuracy em projetos multilinguagem
- SPADE extractor: CMake File API + CTest metadata → JSON consumível por LLM
- Implicação: agentes precisam de grafo de BUILD, não só de código

### RepoMirage / RepoAnchor
- **arXiv:2605.26177** — Li et al., Mai 2026
- Performance cai de 66.8% → 25.3% quando agentes precisam de contexto cross-file amplo
- Causa: "exploration drift" — acessam mais contexto mas não transformam em estrutura
- Solução: RepoAnchor — separar exploração estrutural (fase 1) da resolução (fase 2)
- Structure-first workflow com scaffolding explícito

### BootstrapAgent
- **arXiv:2605.15815** — Fu et al., Mai 2026
- Contratos `.bootstrap`: setup knowledge destilado e verificável
- 92.9% success rate, -25.9% tokens downstream, -22.3% build time
- Warm repair + clean replay para debugging iterativo
- Delta repair + sanity check contra reward hacking

### SGAgent (Localize-Suggest-Fix)
- **arXiv:2602.23647** — Zhang et al., Fev 2026
- Paradigma localize→suggest→fix (vs localize→fix direto)
- Suggester faz incremental context retrieval até entender completamente o bug
- 51.3% SWE-Bench-Lite com Claude-3.5, 60.7% com Claude-4
- KG-based toolkit para global contextual awareness

### Memory Store Routing
- **arXiv:2603.15658** — Gaikwad, Mar 2026
- Memory retrieval como store-routing problem
- Oracle router: maior acurácia com substancialmente menos tokens
- Múltiplos stores especializados > store único

### Memory-as-a-Tool (Feedback Distillation)
- **arXiv:2601.05960** — Gallego, Jan 2026
- Converter critiques transientes em guidelines retrievable
- File-based memory system + agent-controlled tool calls
- Performance iguala test-time refinement com custo drasticamente menor

### TheBotCompany (Self-Organizing Agents)
- **arXiv:2603.25928** — Lyu et al., Mar 2026
- Manager agents que contratam/atribuem/demitem worker agents dinamicamente
- 3-phase state machine: Strategy → Execution → Verification
- Milestone-driven development com asynchronous human oversight

### ToolRosella
- **arXiv:2603.09290** — Di et al., Mar 2026
- Transformação automática de repositórios → ferramentas padronizadas para agentes
- 61.5% conversion rate, 4.4× speedup, 1,580 ferramentas geradas
- 84.0% downstream task success rate

## Indústria (Mai 2026)

### Agent Skills Standard (agentskills.io)
- Adotado por Gemini CLI, Codex CLI, OpenCode
- SKILL.md com frontmatter YAML + progressive disclosure
- Discovery tiers: built-in → user (`~/.agents/skills/`) → workspace (`.agents/skills/`)
- Diretórios padronizados: `references/`, `scripts/`, `templates/`, `assets/`

### Claude Code Agent Teams (Mai 2026)
- Comunicação direta entre agentes (shared task list + direct messaging)
- Sem bottleneck de orquestrador central
- Team lead coordena, teammates colaboram diretamente

### Hooks System
- Claude Code: PreToolUse/PostToolUse hooks
- Execução automática de lint/test após tool calls
- OpenCode: sarc-governance plugin implementa PAG (Pre-Action Gate, tool.execute.before) + PAA (Post-Action Auditor, tool.execute.after) — FULL coverage

### OS-Level Sandboxing
- Codex CLI: Landlock + seccomp
- Claude Code: bubblewrap
- OpenCode: permissões declarativas apenas

### AGENTS.md Governance
- Linux Foundation Agentic AI Foundation (Dez 2025)
- Cross-tool standard: Codex, Copilot, Cursor, Windsurf, Amp, Devin
- Claude Code: CLAUDE.md | Gemini CLI: GEMINI.md | OpenCode: opencode.md
- **SOTA completo em:** `references/agents-md-authoring-sota-2026.md` — 12-font consensus
  com Two-Question Filter, Toolchain-First, Pink Elephant, Command-First, Decision Rules,
  Boundaries Triage, Three-Layer Split, e 10 anti-padrões (Mai 2026).

## Padrões de Melhoria para Config Hubs

### Estrutura First (RepoAnchor-inspired)
1. Structural scaffolding — construir mapa explícito de dependências cross-file
2. Targeted exploration — usar o mapa para navegação focada
3. Evitar exploration drift: nunca misturar descoberta com análise

### Build Awareness (RIG-inspired)
- Agentes precisam de grafo de BUILD, não só de código
- Componentes buildáveis + testes + dependências externas
- JSON consumível como "authoritative description of repository structure"

### Feedback Loop (Memory-as-a-Tool inspired)
- Persistir heurísticas entre sessões
- File-based memory: `trigger_condition → action → success_rate → last_used`
- Carregar heurísticas relevantes no início de cada sessão

### Store Routing (Gaikwad-inspired)
- Não consultar todos os stores para cada query
- Router: estrutura → knowledge graph, semântica → vector index, visão geral → repo-map
- Heurística inicial → evolui para learned router

### Bootstrap Contracts (BootstrapAgent-inspired)
- `.bootstrap` JSON/YAML: setup steps + diagnostic checks + repair strategies
- Verificável deterministicamente (Docker)
- Reduz tokens e tempo para agentes downstream

### PreToolUse Graph Augmentation (codebase-memory-mcp)
- Hook não-bloqueante que intercepta Grep e injeta resultados do knowledge graph
- Exit code 0 em todos os paths de falha (nunca bloqueia)
- NUNCA intercepta Read (quebra invariante read-before-edit)
- Agente recebe contexto semântico sem precisar conhecer o grafo

### Compaction Pipeline Graduado (Claude Code internals)
- 5 estratégias sequenciais antes de cada model call (não operação única)
- Budget Reduction → Snip → Microcompact → Context Collapse → Auto-Compact
- Graduação reduz perda de contexto vs compactação emergencial única

### Symbol-Level Code Addressing (Serena-inspired)
- Name path (`UserService.create_user`) sobrevive a edições em outras partes do arquivo
- Elimina endereçamento por linha/coluna que fica stale após edits
- Cross-file rename: 8-12 passos → 1 chamada atômica

> **27 ideias detalhadas de implementação** (quick wins, complexidade, ROI, cobertura de plugins) compiladas
> em `references/opencode-brainstorm-tecnicas-sota-2026.md` (Jun 2026). Inclui:
> hooks system, compaction pipeline, symbol-level addressing, graph augmentation,
> permission modes, task registry, auto-index, feedback-to-memory, structured output,
> architecture overview, blast radius, dead code detection, build graph (RIG),
> bootstrap contracts, store routing, LSP client, structure-first exploration,
> context budget monitor, tool result clearing, agent teams, append-only transcripts,
> cross-repo intelligence, ADR management, tool selection engineering, clawhip event
> router, team-shared graph artifact, SGAgent localize-suggest-fix.
> Mapeamento para 12 plugins existentes: 5 FULL, 11 PARTIAL, 11 NONE.
> Roadmap faseado: 19 ações em 4 fases priorizadas por cobertura + impacto.

## Anti-Padrões Identificados

1. **Exploration drift**: agente lê muitos arquivos mas não constrói modelo estrutural
2. **Hub bottleneck**: subagentes só reportam ao principal, sem comunicação lateral
3. **Feedback não persistido**: heurísticas de debugging ficam na sessão e se perdem
4. **Store único ou consulta-all**: todos os memory stores consultados para cada query
5. **Localize→fix sem suggest**: pular a fase de raciocínio entre localização e reparo
6. **Custom tool neglect**: agente ignora ferramentas semânticas superiores em favor de grep/read. Causas: (a) system prompt sem hierarquia explícita de ferramentas, (b) descriptions sem negative bounds, (c) agente com >8 ferramentas, (d) prompt do agente contradiz as ferramentas (ex: "leia com read_file" em vez de "use smart_context"). Consulte `references/agent-tool-selection-engineering.md` para diagnóstico e correção.
7. **Compaction prune corruption**: `compaction.prune: true` combinado com `strategy: summarize` pode corromper o registro de block IDs durante compactação automática. Sintoma: erro `startId bXX is not available in the current conversation context`. Causa: blocos de contexto injetados (system prompt, AGENTS.md, rules, memory, skills) são removidos durante prune mas ainda referenciados na montagem do próximo turno. Mitigação: (a) `prune: false`, (b) `reserved: 16384+`, (c) compactar proativamente com `/compact` ou `compress` tool ANTES do threshold automático (35-40% em vez de esperar 50%). Root cause analysis completa em `references/opencode-startid-error-diagnosis.md`.

## OpenCode Configuration Optimization — Field Guide (Mai 2026)

> Derivado de sessão de auditoria completa de `opencode.jsonc` contra SOTA 2026.
> Config de referência: 20 agentes, 3 providers (MiMo 2.5 Pro + DeepSeek V4 Pro via OpenRouter + llamacpp local), 7 MCP servers, 4 plugins.

### Compaction Hardening (Anti-Corrupção)

Base: ACON (ICML 2026, arXiv:2510.00615) + Factory.ai (36K msgs benchmark) + Zylos Research (2026)

```jsonc
"compaction": {
  "auto": true,
  "threshold": 0.5,
  "strategy": "summarize",
  "preserveRecentMessages": 20,   // Chroma Research 2025: primacy/recency
  "preserveSystemPrompt": true,
  "prune": false,                  // CRÍTICO: evita corrupção de block IDs
  "reserved": 16384                // Margem para ~25 blocos injetados
}
```

**Por que prune=false é crítico:** O OpenCode injeta ~25 blocos de contexto (system prompt, AGENTS.md, rules/*.md, memory, user profile, skills). Cada bloco tem um ID interno. Com prune=true, a compactação remove blocos "não essenciais" e quebra referências — o próximo turno referencia um block ID que não existe mais → erro `startId bXX is not available`.

### Agent Temperature Calibration

Base: Temperature and Persona (arXiv:2507.11198, 2026) + Compute Forward Pattern (2026)

| Agente | Temp | Fundamento |
|---|---|---|
| `plan` | **0.4** | Planejamento beneficia de diversidade criativa; temps mais altas geram alternativas sem perda de accuracy |
| `build` | **0.1** | Build é determinístico — menos variabilidade = menos alucinação de API/assinatura |
| `security` | 0.1 | Auditoria exige temperatura mínima |
| `debugger` | 0.2 | Diagnóstico requer precisão moderada |
| `reviewer` | 0.2 | Revisão multi-perspectiva com temperatura controlada |
| `tester` | 0.2 | Geração de testes com criatividade controlada |

### Provider Timeout Configuration

Base: OpenCode docs/config + Stormap.ai multi-provider resilience (2026)

```jsonc
"provider": {
  "mimo": {
    "options": {
      "timeout": 300000,      // 5 min — build gera outputs longos
      "chunkTimeout": 60000   // 1 min entre chunks
    }
  },
  "openrouter": {
    "options": {
      "timeout": 180000       // 3 min — plan é mais rápido
    }
  }
}
```

**Por que:** Sem timeout explícito, o default pode ser insuficiente para modelos com output >100K tokens. MiMo 2.5 Pro tem output limit de 131K tokens — um build complexo pode levar minutos gerando.

### Permission Hardening

Base: OWASP Top 10 LLM 2026 + SLSA Supply Chain Security

```jsonc
"permission": {
  "bash": {
    "rm*": "deny",              // deny, não ask — previne perda acidental
    "npm install*": "ask",      // ask, não allow — barreira humana em supply chain
    "pip install*": "deny",     // Python usa uv — pip é vetor desnecessário
    "git push*": "deny",        // Push deve ser feito fora do OpenCode
    "sudo*": "deny",
    "chmod*": "deny",
    "dd*": "deny"
  }
}
```

### maxTokens por Provider Capacity

Base: MiMo 2.5 Pro specs (131K output)

| Agente | maxTokens | % da capacidade | Justificativa |
|---|---|---|---|
| `build` | **16384** | 12.5% | Outputs mais longos reduzem fragmentação de ferramentas |
| `plan` | 8192 | 6.25% | Planos são concisos por natureza |
| `security` | 12288 | 9.4% | Relatórios SARIF são verbosos |
| Demais | 8192 | 6.25% | Subagentes de escopo fechado |

## Recomendações por Ordem de ROI

| # | Melhoria | Paper/Ano | ROI |
|---|----------|-----------|-----|
| 1 | RIG Build Graph | 2601.10112 (Jan 2026) | Máximo |
| 2 | Structure-First Explore | 2605.26177 (Mai 2026) | Máximo |
| 3 | Agent Skills padrão | agentskills.io spec | Alto |
| 4 | Feedback-to-Memory | 2601.05960 (Jan 2026) | Alto |
| 5 | Memory Store Router | 2603.15658 (Mar 2026) | Alto |
| 6 | Hooks System | Claude Code parity | Médio |
| 7 | BootstrapAgent contract | 2605.15815 (Mai 2026) | Médio |
| 8 | SGAgent suggest phase | 2602.23647 (Fev 2026) | Médio |

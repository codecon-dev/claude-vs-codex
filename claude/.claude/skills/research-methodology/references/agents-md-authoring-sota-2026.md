## AGENTS.md Authoring — State of the Art 2026

> Compilado durante auditoria e melhoria do template `AGENTS.template.md` (Mai 2026).
> 12 fontes: papers, blogs de engenharia, spec oficial, guias de ferramentas.

## Paper Fundador

### Gloaguen et al. (2026) — arXiv:2602.11988
**"Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?"**

138 tarefas, 12 repositórios, SWE-bench Lite + AGENTbench, GPT-4o.

| Context Type | SWE-bench Lite Success | Token Cost |
|---|---|---|
| No context (baseline) | 33.5% | Baseline |
| LLM-generated AGENTS.md | 32.0% | +20-23% |
| Developer-authored AGENTS.md | 29.6% | +19% |

**Insight crítico:** Agents NÃO ignoram os arquivos — eles OS SEGUEM. Compliance se torna
passivo quando o arquivo contém instruções de baixa alavancagem. Quando pesquisadores
REMOVERAM outra documentação do repo, AGENTS.md se tornou MAIS ÚTIL — preencheu o gap
que o codebase não conseguia preencher sozinho.

---

## Princípios Fundamentais (12-font consensus)

### 1. Two-Question Filter (Dortort, 2026)
Cada linha deve passar PELO MENOS UM destes testes:
1. **Ambiguity test:** Resolve caso onde múltiplas implementações válidas existem e o código não indica qual o time escolheu?
2. **Cost test:** O agente precisaria de exploração significativa (múltiplos file reads, git history, cross-module tracing) para inferir isso?

Se NENHUM: delete a linha. Adiciona tokens sem leverage.

**Exemplos que PASSAM:**
- "Use SerializerV2 for all new features. V1 is legacy-only." (código tem ambos — agente não infere decisão)
- "Fast validation: `make test-unit`. Full validation: `make test`." (evita descoberta por tentativa/erro)
- "Auth is mid-migration to AuthV2; V1 remains for `/legacy/*` only." (código mostra ambos — estado de migração é não-inferível)

**Exemplos que FALHAM (DELETE):**
- Directory walkthroughs (agente faz `ls`/`tree`)
- Conteúdo já em README.md ou CONTRIBUTING.md
- Regras de estilo já impostas por linter config
- Explicações narrativas de arquitetura que reafirmam estrutura do código

### 2. Toolchain-First (ASDLC.io, 2026)
> "If a constraint can be enforced deterministically by a tool already in the repo — linter, formatter, type checker, hook, or CI gate — it MUST NOT be restated in AGENTS.md. The tool IS the constraint."

| Tipo | Exemplo | Onde pertence |
|---|---|---|
| Toolchain-enforced | no `var`, import order, formatting | `biome.json` / `eslint` / `tsconfig` |
| Judgment / architectural | prefer composition, ask before adding deps | `AGENTS.md` |
| Session-scoped persona | Critic, Builder | skill ou workflow file |
| Task-specific style | API naming for this module | The Spec / PBI |

### 3. Pink Elephant Problem (ASDLC.io, 2026)
Dizer ao LLM o que NÃO fazer coloca o conceito no centro da atenção. Se AGENTS.md diz
"do not use tRPC", o agente ainda pode usar — o token `tRPC` está altamente ativo.

**Fix:** Preferir positive framing:
- Ruim: "Do NOT use tRPC"
- Bom: "Use REST for all new endpoints"

Quando regras negativas são necessárias (NEVER list), devem ser ações concretas que o
agente deve RECUSAR — não preferências vagas de estilo.

**Meta-princípio:** AGENTS.md como ferramenta de diagnóstico de friction no codebase.
Toda instrução adicionada para evitar um erro é sinal de ambiguidade estrutural.
Corrija a causa raiz (delete código legado, adicione regra de linter) e então remova
a instrução do AGENTS.md.

### 4. Context is Code (ASDLC.io, 2026)
AGENTS.md deve ser tratado com rigor de software de produção:
- **Version controlled** — git + PRs
- **Falsifiable** — cada entry é testável: o agente segue?
- **Optimized** — trimmed implacavelmente para signal/noise

### 5. Command-First, Not Prose (Crosley, 2026)
> "AGENTS.md is operational policy for an AI agent, not a README for humans."

- Comandos exatos com flags, não descrições
- Task-organized: "When Writing Code" / "When Reviewing Code" / "When Releasing"
- Closure-defined: Definition of Done explícito que o agente pode verificar

**Anti-padrões que são IGNORADOS por agentes:**
- Prosa sem comandos: "Write tests for all new code. Make sure the tests cover edge cases."
- Ambigidades: "Be careful when...", "Handle errors gracefully", "Where possible..."
- Prioridades contraditórias sem ordenação explícita
- Style guides sem comando de verificação: "Instructions without verification commands are suggestions, not rules."

### 6. Definition of Done (Crosley, 2026)
O agente DEVE verificar TODOS os itens antes de reportar tarefa completa:
1. Lint passa com zero warnings
2. Type check passa
3. Todos os testes verdes
4. Sem TODOs ou código comentado nos arquivos alterados
5. Commit message segue formato

### 7. Escalation Rules (Crosley, 2026)
Sem regras de escalation, agentes bloqueados deletam lock files, bypassam checks,
e silenciosamente pulam falhas.

- Dependência ausente → adicionar ao config + reinstalar. NUNCA deletar lock files.
- Teste falha 3× → PARAR e pedir ajuda. NÃO pular ou deletar o teste.
- Regra de linter conflita com código existente → perguntar antes de desabilitar.

### 8. Always / Ask First / Never Triage (Sanity agent-toolkit; Kingy.ai, 2026)
Categorizar boundaries por enforcement level:

- **ALWAYS:** Run fast validation antes de commit; Write tests for new behavior
- **ASK FIRST:** Before adding dependency; Before modifying shared/generated code; Before schema changes
- **NEVER:** Edit vendor/generated dirs; Delete lock files; Use `any`/`Any`; Introduce legacy patterns in new code

### 9. Decision Rules (Dortort, 2026)
A seção de MAIOR ALAVANCAGEM. Informação que o código ESTRUTURALMENTE não codifica:
- Choice rules: "Use X for new features. Y is legacy/compat only."
- Migration rules: "Component Z is mid-migration. New code goes to ZV2."
- Canonical patterns: "New API handlers use HandlerV2 pattern."
- Reference impl: "See src/payments/processor_v2.py for full example."
- Code-gen triggers: "Modifying schemas/* requires running make generate."

### 10. Three-Layer Split (Google/Anthropic, 2026)
| Layer | Format | What it carries |
|---|---|---|
| Behavior | `AGENTS.md` / `CLAUDE.md` | Context, roles, boundaries, conventions |
| Individual task | `SKILL.md` (YAML + Markdown) | Reusable procedures, domain knowledge |
| Appearance | `DESIGN.md` (YAML + Markdown) | Design tokens, visual system |

Não colocar conhecimento procedural em AGENTS.md — isso vai em skills/. Não colocar
design tokens em AGENTS.md — isso vai em DESIGN.md.

---

## Especificação Técnica

### Formato
- Plain Markdown, H2 sections, sem schema obrigatório
- YAML frontmatter opcional (v1.1 proposal): `description` (max 200 chars) + `tags`
- Alvo: 150-200 linhas. Codex cap: 32 KiB (ceiling, não target)

### Tool Support (Mai 2026)
| Tool | Native AGENTS.md | Notas |
|---|---|---|
| OpenAI Codex CLI | Yes | Root + nested + `~/.codex/AGENTS.md`; `AGENTS.override.md`; 32 KiB cap |
| Cursor | Yes | Coexists with `.cursor/rules/*.mdc`; `.cursorrules` deprecated |
| GitHub Copilot | Yes | `.github/copilot-instructions.md` also read |
| Gemini CLI | Yes | Also reads `GEMINI.md` |
| Windsurf, Aider, Zed, Warp | Yes | — |
| Claude Code | **No** | Reads `CLAUDE.md`; symlink `ln -s AGENTS.md CLAUDE.md` |
| Factory CLI, Amp, Kilo Code, Augment, Junie | Yes | — |

### Recomendações Cross-Tool
- Commit `AGENTS.md` para máximo suporte cross-tool
- Se team usa Claude Code: symlink `ln -s AGENTS.md CLAUDE.md`
- Codex: `AGENTS.override.md` para overrides locais (não versionar)

---

## Template Sections (consenso 2026)

Ordem de importância (da maior alavancagem para a menor):

1. **Two-Question Filter** — meta-instrução para humanos (NOVO, Dortort 2026)
2. **Commands Quick Reference** — comandos exatos com flags; fast vs full validation
3. **Decision Rules** — informação que código estruturalmente não codifica (NOVO, Dortort 2026)
4. **Definition of Done** — closure criteria verificáveis
5. **Boundaries Triage** — Always / Ask First / Never (NOVO, Sanity/Kingy.ai 2026)
6. **Architecture & Boundaries** — tabela Can modify? (✅/❌/⚠️)
7. **Code Style** — apenas regras NÃO toolchain-enforced
8. **Escalation Rules** — workflow para blockers
9. **Tech Stack** — com Version/Constraint coluna
10. **Testing** — apenas não-inferível do config
11. **Security** — secrets, auth, dependency vetting
12. **Gotchas** — pitfalls não-óbvios (passam Two-Question Filter)
13. **Context Budget** — OpenCode-specific

---

## DESIGN NOTES para o Humano (HTML comment no rodapé)

Estes princípios devem ser incluídos como HTML comment invisível para agentes,
visível para o humano que mantém o arquivo:

1. Two-Question Filter — toda linha deve passar ambiguity OU cost test
2. Pink Elephant Problem — preferir positive framing; proibições = ações concretas
3. Context is Code — version controlled, falsifiable, optimized
4. Diagnostic tool — adicionar linha repetidamente = friction estrutural no codebase
5. Three-layer split — AGENTS.md (ser) ≠ SKILL.md (fazer) ≠ DESIGN.md (aparência)

---

## Anti-Padrões Específicos de AGENTS.md

1. **LLM-generated:** ETH Zurich: -2% task success, +20% tokens. NUNCA auto-gerar.
2. **Prose sem comandos:** Agentes interpretam como preferências vagas, não regras.
3. **Ambigidades:** "Be careful", "Handle gracefully", "Where possible" — ignorado.
4. **Prioridades sem ordem:** Agente pula verificação e corre para código.
5. **Style guide sem enforcement:** Sem comando de verificação = sugestão, não regra.
6. **Arquitetura narrativa:** Duplica README, +20% tokens, sem melhoria de accuracy.
7. **Directory walkthrough:** Agente faz `ls`/`tree` — redundante.
8. **Role definitions:** Agentes ignoram role-play em AGENTS.md — isso é system prompt.
9. **Bloat:** 2,000 linhas de prosa = pior que 200 linhas de comandos.
10. **Toolchain duplication:** Restatar regras que linter já impõe = token waste.

---

## Fontes

1. Gloaguen et al. (2026). Evaluating AGENTS.md. arXiv:2602.11988.
2. Dortort, F. (2026). Don't Ditch AGENTS.md — Fix What's In It. dortort.com.
3. ASDLC.io (2026). AGENTS.md Specification: A Research-Backed Guide. asdlc.io.
4. Crosley, B. (2026). AGENTS.md Patterns: What Actually Changes Agent Behavior. blakecrosley.com.
5. Codersera (2026). AGENTS.md Complete Guide 2026. codersera.com.
6. BuildBetter.ai (2026). AGENTS.md Complete Guide for Engineering Teams. blog.buildbetter.ai.
7. Augment Code (2026). How to Build Your AGENTS.md. augmentcode.com.
8. Kingy.ai / Pyke, C. (2026). The Definitive Guide to AGENTS.md. kingy.ai.
9. Ikeda, K. (2026). AGENTS.md, SKILL.md, DESIGN.md: How AI Instructions Split into Three Layers. dev.to.
10. Morph LLM (2026). AGENTS.md & SKILL.md: The Complete Guide. morphllm.com.
11. agents.md (2025-2026). Official specification. Linux Foundation Agentic AI Foundation.
12. coding-agent-configuration-sota-2026.md — referência-irmã para configuração de agentes.

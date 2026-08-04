# AGENTS.md — State of the Art 2026

> Compilado durante 7 rodadas de melhoria do template `AGENTS.template.md`
> (Mai-Jun 2026). 19 fontes consultadas.

## Estudos Controlados

| Estudo | Resultado | Detalhe |
|--------|-----------|---------|
| Princeton, arXiv:2601.20404 (2026) | **Positivo** | AGENTS.md bem escrito → -28.6% runtime, -16.6% tokens (124 PRs, <100 LOC, ≤5 files) |
| ETH Zurich, arXiv:2602.11988 (2026) | **Negativo** | Auto-generated → -3% success, +23% cost. Dev-authored → +4% marginal (138 tasks, 12 repos) |
| Morph LLM (2026) | **Positivo** | "Start with 20-30 lines. Add more only when real mistakes occur." |

**Conclusão:** A diferença é QUALIDADE. Arquivos mínimos e precisos ajudam. Arquivos inchados ou auto-gerados prejudicam.

## Estrutura Recomendada (convergência de 19 fontes)

### 6 Core Areas (GitHub, análise de 2,500+ repos)
1. Commands (exatos, com flags)
2. Testing (fast suite, full suite, coverage, mocks)
3. Project structure (module ownership, layer discipline)
4. Code style (só o que ferramentas NÃO impõem)
5. Git workflow (branch naming, commit format, PR template)
6. Boundaries (always/ask-first/never)

### Seções adicionais de alto impacto
- **Decision Rules** — informação que código estruturalmente NÃO codifica (Dortort, 2026)
- **Definition of Done** — closure criteria verificável por máquina (Crosley, 2026)
- **Escalation Rules** — workflow para agentes bloqueados (Crosley, 2026)
- **Gotchas** — pitfalls não-óbvios que passam no Two-Question Filter

## Princípios SOTA (10 princípios)

1. **Two-Question Filter** (Dortort, 2026; Gloaguen et al., 2026):
   - Ambiguity test: resolve "qual de múltiplas abordagens válidas?"
   - Cost test: economiza exploração significativa?
   - Se AMBOS são NÃO → deletar a linha.

2. **Toolchain-first** (ASDLC.io, 2026):
   - Se linter/formatter/typechecker já impõe, NÃO duplicar.
   - A ferramenta É a constraint.

3. **Command-first** (Crosley, 2026; BuildBetter.ai, 2026):
   - Comandos exatos com flags, não descrições.
   - "Instructions without verification commands are suggestions, not rules."

4. **Closure-defined** (Crosley, 2026):
   - Definition of Done verificável por máquina.
   - "If any item fails: fix it. Do not report done with failures."

5. **Pink Elephant awareness** (ASDLC.io, 2026):
   - Dizer "NÃO use X" coloca X na atenção do modelo.
   - Preferir positive framing: "Use Y" em vez de "Não use X".

6. **Context is Code** (ASDLC.io, 2026):
   - Version controlled (git + PRs).
   - Falsifiable (cada entry é testável).
   - Optimized (trimmed para signal/noise).

7. **Diagnostic tool** (ASDLC.io, 2026):
   - Se você adiciona linhas repetidamente para corrigir erros do agente,
     a causa raiz é ambiguidade estrutural no codebase.
   - Corrija a ambiguidade, depois remova a entrada do AGENTS.md.

8. **Three-layer split** (Google/Anthropic, 2026):
   - AGENTS.md = o que o agente É (contexto, boundaries, convenções).
   - SKILL.md = o que o agente FAZ (procedimentos reutilizáveis).
   - DESIGN.md = como se parece (design tokens visuais).

9. **✅⚠️🚫 Triage** (GitHub Copilot, 2026; Sanity agent-toolkit):
   - ✅ ALWAYS — regras obrigatórias.
   - ⚠️ ASK FIRST — requer confirmação humana.
   - 🚫 NEVER — ações que o agente deve RECUSAR.

10. **Minimal by design** (Morph, 2026; Packmind, 2026; Redreamality, 2026):
    - Golden Rule: comece com 20-30 linhas. Adicione só quando erros reais ocorrerem.
    - Alvo: ~400 tokens / 150-200 linhas (Packmind).
    - Consenso comunidade: ≤250 linhas; >500 deve ser particionado (Redreamality).
    - Frontier models seguem 150-200 instruções; além disso, compliance decai (Anthropic).
    - Codex cap: 32 KiB (ceiling, não target).
    - "Prune regularly: review when things go wrong" (Anthropic).

## Anti-Padrões

| Anti-padrão | Por que falha | Fonte |
|-------------|---------------|-------|
| Prosa sem comandos | Agentes interpretam como preferências vagas | Crosley, 2026 |
| "Be careful when..." | Não é constraint — ignorado | Crosley, 2026 |
| Style guide sem verification cmd | "Instruções sem comandos de verificação são sugestões, não regras" | Crosley, 2026 |
| Duplicar README | Redundância AUMENTA custo em 23% | ETH Zurich, 2026 |
| Duplicar linter config | Toolchain-first: ferramenta É a constraint | ASDLC.io, 2026 |
| Architecture overview genérico | "Não fornece overviews efetivas" — mesmo comportamento sem ela | Augment Code, 2026 |
| Auto-geração por LLM | -3% success, +23% tokens | ETH Zurich, 2026 |
| Arquivos >500 linhas não particionados | Compliance decai; modelos seguem 150-200 instruções | Redreamality, 2026 |
| Meta-instruções visíveis ao agente | Two-Question Filter, Process vs Codebase — tokens desperdiçados | Auditoria interna, 2026 |

## Ferramentas e Formatos

| Ferramenta | Arquivo primário | Notas |
|-----------|-----------------|-------|
| OpenAI Codex CLI | `AGENTS.md` | Instruction chain: global → repo root → cwd; 32 KiB cap; `AGENTS.override.md` |
| Claude Code | `CLAUDE.md` | Lê `AGENTS.md` se importado via `@`; suporta `@imports` 5 níveis |
| Cursor | `AGENTS.md` + `.cursor/rules/` | `.cursorrules` deprecated |
| GitHub Copilot | `AGENTS.md` | `.github/agents/*.agent.md` para custom agents |
| Gemini CLI | `GEMINI.md` | Também lê `AGENTS.md` |
| Windsurf, Aider, Zed, Warp | `AGENTS.md` | Suporte nativo |

**Recomendação:** Para suporte cross-tool máximo, commit `AGENTS.md`. Se o time usa Claude Code, crie symlink `ln -s AGENTS.md CLAUDE.md`.

## Fontes Completas (19)

1. Gloaguen et al., arXiv:2602.11988 — "Evaluating AGENTS.md" (ETH Zurich)
2. Princeton, arXiv:2601.20404 — Estudo controlado positivo
3. Francis Dortort — "Don't Ditch AGENTS.md — Fix What's In It"
4. ASDLC.io — "AGENTS.md Specification: A Research-Backed Guide"
5. Blake Crosley — "AGENTS.md Patterns: What Actually Changes Agent Behavior"
6. Codersera — "AGENTS.md Complete Guide 2026"
7. BuildBetter.ai — "AGENTS.md Guide for Engineering Teams"
8. Augment Code — "How to Build Your AGENTS.md (2026)"
9. Kingy.ai — "The Definitive Guide to AGENTS.md"
10. Dev.to (Kento IKEDA) — "AGENTS.md, SKILL.md, DESIGN.md: Three Layers"
11. Morph LLM — "AGENTS.md & SKILL.md: The Complete Guide (2026)"
12. agents.md — Spec oficial (Linux Foundation Agentic AI Foundation)
13. coding-agent-configuration-sota-2026.md (skill research-methodology)
14. WotAI — "Compound Engineering for Claude Code + AGENTS.md"
15. Packmind — "Context Engineering Best Practices (2026)"
16. Iwo Szapar — "Context Engineering Papers: What 20+ Studies Say"
17. GitHub Blog (Matt Nigh) — "How to write a great agents.md" (2,500+ repos)
18. Redreamality (Remy) — "CLAUDE.md and AGENTS.md, In Depth"
19. CodeGateway — "AGENTS.md Hierarchy Playbook 2026"

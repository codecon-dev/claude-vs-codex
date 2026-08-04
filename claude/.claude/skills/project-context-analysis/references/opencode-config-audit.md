# OpenCode Configuration Audit Framework

Audit checklist for ~/.config/opencode/ hubs. Use when user asks to evaluate
their OpenCode setup, assess modifications, or audit agent/rules/plugin quality.

## Audit Categories (in order)

### 1. Rules (rules/)
- [ ] HC/CP separation exists? (Hard Constraints vs Convention Parameters)
- [ ] Grounding: every claim backed by paper/arXiv ID from 2025-2026?
- [ ] Hierarchy of authority documented? (constitution > methodology > conditional > skills)
- [ ] Conditional matching correct? (globs/keywords/tools/agent — not unconditional when scoped)
- [ ] Cross-references between rules valid? (paths exist, files not moved)
- [ ] Rules total line count reasonable? (>3000 lines = consider splitting)
- [ ] No duplicate rules after migration? (old python/ vs new root)

### 2. Agents (agents/)
- [ ] ATF levels consistent with agent capabilities? (intern=read-only, junior=approval-required, senior=autonomous)
- [ ] Permissions scoped to agent role? (explore: no edit, tester: no production code)
- [ ] reasoningEffort calibrated? (max for plan, high for build/security, medium for most, low for simple)
- [ ] Prompt size reasonable? (>30K tokens = consider extracting reference sections)
- [ ] All agents defined in opencode.jsonc have corresponding agent/*.md files?
- [ ] Hidden agents (hidden:true) are genuinely internal-only?
- [ ] Primary agents (mode:primary) <= 2? (more = decision paralysis)
- [ ] Agent descriptions match actual prompt content? (e.g., "SLSA L4" vs actual L3 baseline)

### 3. Commands (command/)
- [ ] Each command has clear scope? (read-only vs side-effect, single-purpose vs multi-phase)
- [ ] Command length reasonable? (>500 lines = consider split or template extraction)
- [ ] Delegation targets exist? (agent references resolve to defined agents)
- [ ] Research-backed where applicable? (MCP tools for external validation)

### 4. Plugins (plugins/)
- [ ] Modular: 1 tool = 1 file pattern followed?
- [ ] Tools referenced by agents actually implemented?
- [ ] Plugin consolidation documented? (context footprint reduction measured)
- [ ] No orphaned tools? (referenced but plugin not loaded in opencode.jsonc)

### 5. Tests (tools/scripts/tests/)
- [ ] Test suite passes? (`uv run pytest -x -q`)
- [ ] No empty placeholder files? (0-byte benchmark files)
- [ ] Dual-venv documented? (root .venv vs tools/scripts/.venv)
- [ ] Coverage of critical paths? (index build, semantic search, memory router)

### 6. Configuration (opencode.jsonc)
- [ ] Provider list matches actual usage? (model in use is in config)
- [ ] MCP servers enabled have valid endpoints?
- [ ] LSP servers comprehensive for project languages?
- [ ] Compaction settings reasonable? (threshold 0.4-0.5, reserved 16K-32K, auto=true)
- [ ] Permissions deny-by-default? (*: deny, explicit allows)
- [ ] Destructive operations blocked? (git push, rm, sudo, chmod)

## Output Format

```
## AVALIACAO COMPLETA — [Project Name]

### Nota Geral: X/10 — [one-line summary]

### 1. CATEGORY — score/10
**O que foi feito:** [context]
**Pontos fortes:** [bullets]
**Problemas:** [bullets with severity]

### SUMARIO DE ACOES
| Prioridade | Acao | Impacto |
|---|---|---|
| ALTA | ... | ... |
| MEDIA | ... | ... |
| BAIXA | ... | ... |

### O QUE ESTA EXCEPCIONAL
[3-5 bullets of things done exceptionally well]
```

## Common Issues Found

- DeepSeek provider missing from opencode.jsonc (used but not configured)
- Agent prompts too large (>30K tokens) — extract reference sections
- Empty benchmark placeholder files
- Test suite timeout (investigate: deps, infinite loops, or insufficient timeout)
- Build agent description stale (mentions SLSA L4 which doesn't exist in v1.2)
- Commands exceeding 500 lines without template extraction
- Plugin consolidation too recent — edge case risk

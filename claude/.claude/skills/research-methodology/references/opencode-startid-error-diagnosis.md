# OpenCode `startId` Error — Root Cause & Mitigation

> Diagnóstico: Mai 2026. OpenCode v1.14.x. Config com 20 agentes, 18 rules, 4 plugins, 7 MCP servers.

## Sintoma

```
startId b29 is not available in the current conversation context.
Choose an injected ID visible in context.
```

Ocorre "vez ou outra" — não determinístico. Aparece após sessões longas, tipicamente após compactação automática disparar.

## Root Cause

### Mecanismo

O OpenCode monta o contexto de cada turno a partir de **blocos injetados** com IDs internos. São tipicamente ~25 blocos:

| Prefixo | Conteúdo | Quantidade |
|---|---|---|
| `s` | System prompt | 1-2 |
| `a` | AGENTS.md | 1 |
| `r` | Rules (rules/*.md) | 9 |
| `R` | Editor rules (.opencode/rules/*.md) | 9 |
| `m` | Memory | 1 |
| `u` | User profile | 1 |
| `sk` | Skills | 1+ |
| `p` | Project context | 1+ |

Cada bloco recebe um ID incremental (b0, b1, ..., b29+).

### Gatilho

1. Contexto atinge ~50% (threshold de compactação automática)
2. `compaction.prune: true` → o compactador remove blocos que avalia como "não essenciais"
3. Alguns blocos são removidos do registro interno, mas referências pendentes sobrevivem
4. Na montagem do próximo turno: `startId b29` referencia um bloco que não existe mais → **erro**

### Por que "vez ou outra"

- Depende de QUAIS blocos são podados (não determinístico)
- Depende da ordem de compactação vs montagem de contexto (race condition)
- Mais provável com muitos blocos injetados (18 rules = 18 blocos extras)

## Mitigações (Ordem de Eficácia)

### 1. `prune: false` + `reserved: 16384` (Critical)

```jsonc
"compaction": {
  "prune": false,       // Não remove blocos — elimina a causa raiz
  "reserved": 16384     // Margem para todos os blocos injetados
}
```

Fundamento: ACON (ICML 2026) — pruning causa "silent information loss" em 23% das trajetórias. Factory.ai benchmark: anchored summarization sem prune = score 4.04 vs 3.43 com prune.

### 2. Compactar proativamente ANTES do threshold

Não esperar os 50% automáticos. No TUI:
```
/compact
```
Ou via tool: usar `compress` quando contexto atingir 35-40%.

Fundamento: Slipstream (arXiv:2605.08580) — 88-100% dos erros de compactação manifestam-se em ≤3 turnos. Compactação proativa reduz pressão no engine.

### 3. Reduzir número de blocos injetados

Consolidar rules redundantes. Ex: `functional-programming.md` + `immutability-first.md` → 1 arquivo. Menos blocos = menos pontos de falha no registro.

### 4. Desabilitar compactação automática (último recurso)

```jsonc
"compaction": {
  "auto": false
}
```

Gerenciar manualmente com `/compact` ou `compress` tool. Só recomendado se o erro persistir APÓS aplicar prune=false.

## Verificação Pós-Fix

Após aplicar as mitigações:
1. Reiniciar OpenCode
2. Rodar sessão longa (>20 turnos) com tarefas de build
3. Verificar se o erro NÃO reaparece
4. Se reaparecer: `auto: false` + gerenciamento manual

## Referências

- ACON: Optimizing Context Compression for Long-horizon LLM Agents (ICML 2026, arXiv:2510.00615)
- Factory.ai — Evaluating Context Compression for AI Agents (2026, 36K mensagens benchmark)
- Zylos Research — AI Agent Context Compression Strategies (Fev 2026)
- Slipstream — Trajectory-grounded Compaction Validation (arXiv:2605.08580, Mai 2026)
- OpenCode issue #12626 — Agent-driven Selective Context Management via Block IDs

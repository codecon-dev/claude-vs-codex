# Codebase Diagnosis Protocol (CLASSIFY → EXPLORE → DIAGNOSE → SUGGEST → RECOMMEND)

Metodologia estruturada para diagnóstico completo de codebases, fornecida pelo
usuário Gustavo (Jun 2026). Aplica-se a tarefas de revisão, auditoria, e
verificação de qualidade — especialmente após implementações em lote.

## Fase 0: CLASSIFY

Determine o tipo de intervenção antes de explorar:

| Tipo | Gatilho | Paradigma |
|------|---------|-----------|
| `correction` | Bug, erro, regressão, falha | RCA → Fix Strategy |
| `improvement` | Código funcional, refatoração, update | Gap Analysis → Modernização |
| `hybrid` | Ambos na mesma intervenção | Mixed (RCA primeiro, gap depois) |

## Fase 1: EXPLORE

Coleta de evidências. NUNCA diagnosticar no vácuo:
1. `repo_map` ou listagem manual de diretórios
2. `codebase_query` ou `search_files` para símbolos relevantes
3. Leitura completa dos arquivos-chave com `read_file`
4. Classificação temporal (operational/tactical/strategic)

Output: arquivos/símbolos afetados, dependências, classificação temporal.

## Fase 2: DIAGNOSE

### Para correction:
- Isolar causa raiz (mecanismo, não sintoma)
- Classificar erro: local/upstream/structural (Meta-Agent, arxiv 2605.25233)
- Classificar severidade: critical/moderate/minor
- Pesquisar padrões de falha na literatura 2026 (MCP tools)
- Validar cada hipótese contra ≥2 fontes

### Para improvement:
- Identificar padrão atual vs estado da arte 2026
- Classificar gap em 5 dimensões: Manutenibilidade, Modernidade, Segurança, Performance, Conformidade
- Classificar urgência: critical/high/moderate/low
- Pesquisar estado da arte com MCP tools

### Regra research-backed:
Toda hipótese diagnóstica deve ser validada contra literatura 2026.
Nenhuma afirmação sobre causa raiz sem fonte citada.

## Fase 3: SUGGEST

### Para correction:
- Gerar ≥2 hipóteses para bugs complexos (SWE-Adept, arxiv 2603.01327)
- Cada hipótese: estratégia + trade-offs + confiança
- Counterfactual analysis: mudança mínima vs recomendada
- Pesquisar abordagens da comunidade

### Para improvement:
- Gerar hipóteses de melhoria: padrão alvo + estratégia + caminho de migração
- Default: Strangler Fig (incremental). Big bang só para <5K linhas sem testes.
- Auditar dependências via depscope_* (package_exists → check_malicious → check_typosquat → get_vulns)

## Fase 4: RECOMMEND

- Resumo da abordagem + justificativa
- Confiança: HIGH/MEDIUM/LOW
- Esforço estimado: LOW (<2h) / MEDIUM (2-8h) / HIGH (>8h)
- Escopo: N arquivos, N callsites
- Critérios de sucesso (checklist verificável)
- Riscos e mitigações (tabela)
- Próximos passos (ações concretas)

## Formato de Entrega

Relatório estruturado com seções:
```
═══════════════
📋 FASE 0: CLASSIFICAÇÃO
📋 FASE 1: EXPLORAÇÃO
📋 FASE 2: DIAGNÓSTICO (RCA + Gap Analysis)
📋 FASE 3: ESTRATÉGIAS (Fix + Improvement)
📋 FASE 4: RECOMENDAÇÃO
═══════════════
VEREDITO + CONFIDENCE + Pendências
```

## Quality Gate Pré-Entrega

Antes de entregar o relatório:
- [ ] Claims factuais têm [Fonte: ferramenta — origem — data]?
- [ ] Usei ferramentas MCP para pesquisa (≥2 fontes)?
- [ ] Erro classificado (local/upstream/structural)?
- [ ] Severidade classificada?
- [ ] Consultei memory por lições anteriores?
- [ ] Hipóteses são research-backed?
- [ ] Fase 4 completa: abordagem + esforço + critérios + riscos + próximos passos?

## References

- **TraceCoder** (arxiv 2602.06875, 2026): trace-driven debugging
- **Meta-Agent** (arxiv 2605.25233, 2026): error typing (local/upstream/structural)
- **SWE-Adept** (arxiv 2603.01327, 2026): hypothesis branching
- **CodeTaste** (arxiv 2603.04177, 2026): gap analysis
- **Strangler Fig Pattern** (amux.io, 2026): worktree isolation
- **Slice-and-Gate Strategy** (claudeguide.io, 2026): ≤400 lines/slice

## Session Reference

Protocolo completo executado em 2026-06-21 no Projeto Glauco:
5 bugs encontrados, 4 gaps de melhoria. 20 arquivos analisados.
Relatório: `docs/diagnostico-2026-06-21.md`

## Post-Diagnosis Integration Pattern

Quando o diagnóstico revela módulos implementados mas NÃO conectados ao pipeline
("dead modules"), aplicar este padrão de integração em 3 pontos de injeção:

### Padrão: Inject → Wire → Verify

**1. Identificar pontos de injeção naturais no grafo/pipeline:**
- `setup_node` — enriquecimento de estado inicial (AST, docs, config)
- `agent_node` — enriquecimento de prompt (knowledge, constraints, CoT)
- `logging` — substituição de `print()` por logger estruturado

**2. Para cada módulo morto, mapear para o ponto de injeção correto:**
| Tipo de módulo | Ponto de injeção | Exemplo |
|---|---|---|
| Análise estática (AST, compiler) | `setup_node` → `PipelineState` fields | `go_ast.parse_go_directory()` |
| Knowledge base (docs, patterns) | `setup_node` → append ao system prompt | `build_graded_appendix()` |
| Constraints + CoT | `agent_node` → append ao system prompt | `get_negative_constraints()` |
| Logging estruturado | `agent_node` → substituir `print()` | `pipeline_logger.get_logger()` |
| Adversarial templates | `agent_node` → append ao system prompt | `ADVERSARIAL_PROMPT` |

**3. Verificar que cada integração:**
- [ ] Adiciona import no nó alvo
- [ ] Chama a função do módulo no ponto correto do fluxo
- [ ] Passa lint + typecheck (0 errors)
- [ ] Não quebra testes existentes
- [ ] O módulo passa de "importável" para "chamado em runtime"

### Anti-padrão: Library-First, Integration-Never

Criar módulos com APIs públicas corretas mas nunca conectá-los ao pipeline
resulta em "código morto" — compila, passa lint, é importável, mas nunca
executa em runtime. A integração deve ser parte da definição de "done".

### Sessão de referência

2026-06-21 — Projeto Glauco: 7 módulos TIER 2 integrados ao pipeline LangGraph
em 3 pontos de injeção (setup_node, run_agent_node, logging). 10 `print()`
substituídos por `pipeline_logger`. Appendix Fabric + CoT + adversarial review
injetados nos 17 system prompts. AST summary no PipelineState.

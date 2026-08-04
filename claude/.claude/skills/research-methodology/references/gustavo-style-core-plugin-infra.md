# Gustavo-Style-Core Plugin — Infraestrutura para o Projeto Glauco UDESC

## Contexto

Plugin nativo OpenCode em Rust+napi-rs (~80 ferramentas, 24 módulos).
Todas as ferramentas relevantes para o projeto chaincode Fabric + LLM
estão documentadas em:
`~/Documentos/proposta-ferramentas-agentes-projeto-glauco-2026.md`

## Pipeline Automático de Hooks (DESCOBERTA CRÍTICA)

O plugin opera um pipeline de 4 camadas **automaticamente** após cada tool call.
OS SUBAGENTES NÃO PRECISAM CHAMAR FERRAMENTAS DE INFRAESTRUTURA — tudo é
transparente. [V] Fonte: `ts/hooks.ts:163-228`.

### Camadas (tool.execute.after)

| Camada | Sistema | Gatilho | Efeito |
|--------|---------|---------|--------|
| L0 | DCI Grep | grep/bash output >4000 chars | Enriquece output com dados de CallGraph |
| L1 | Context Firewall | read >5000 chars, outras >8000 chars | Intercepta, armazena em FTS5, tracking de budget |
| L2 | Auto-Index | Após writes (bash, write, edit) | Reconstrução incremental do índice vetorial |
| L3 | Select Filter | output >100 chars | Compressão NLP, metadados de token savings |

### chat.params (pré-request)

- Detecta complexidade da mensagem → ajusta maxOutputTokens automaticamente
  (simple=1024, standard=4096, complex=8192, max=16384)
- Semantic cache lookup → se resposta similar existe, retorna do cache

### chat.message (pós-resposta)

- Cache write automático para mensagens >= 15 chars
- Structured output preference para agentes build/tester

## Sistema de Recovery

[V] Fonte: `ts/tools/recovery.ts` — 147 linhas.

- `withRecovery`: Bounded retry (1 tentativa). Se ferramenta dependente de
  call graph falhar, reconstrói call graph e retenta.
- `ensureCallGraph`: Lazy build — constrói call graph sob demanda se
  `call_graph.db` não existir.
- `withStructuredError`: Classifica falhas (tool_empty, tool_failure) com
  sugestão de correção. Sem retry — para ferramentas independentes.

## Modelo de Embedding

**Default**: Qwen3-Embedding-4B (2560d nativo, MRL→1024d, 32K contexto),
servido via llama.cpp HTTP API (localhost). [V] `src/model_hub/models.rs:33`.
[V] `src/lib.rs:354` — confirmação no construtor.

Alternativas disponíveis: Qwen3-Embedding-0.6B (1024d), Qwen3-Embedding-8B
(4096d, MTEB 70.58 #1), BGE-M3 (1024d), JinaCode (768d, código).

Scoring: Kompress-v2-base (classificador keep/discard).

## Call Graph — Suporte a Go Verificado

[V] `src/code_intel/tree_sitter_ops.rs:40` — tree-sitter-go carregado.
[V] `src/code_structure/extractor.rs:657-660` — Go import extraction.
[V] `src/code_structure/extractor.rs:412-491` — call extraction via regex
agnóstico de linguagem (filtra keywords).

**build-call-graph suporta Go nativamente.** Extração de símbolos via
tree-sitter-go, chamadas via regex, imports via Go-specific regex.

## Ferramentas-Chave para o Projeto

### Navegação de Código
- `build-call-graph` — call graph Go→SQLite em 1 chamada
- `trace-impact` — análise multi-hop com risk scoring (GraSP)
- `codebase-query` — busca semântica agnóstica de linguagem
- `smart-context` — contexto enriquecido (imports, callers)

### Auditoria (SARC)
- Trilha de auditoria com hash chain (PAG→execução→PAA)
- KPI verification determinística
- Sistema de escalation para ações de alto risco

### Memória
- Memory Graph: Zettelkasten com BGE-M3 embeddings
- Heuristics Store: padrões descobertos pelo agente
- Quality Tracker: métricas por task

### Infraestrutura
- Semantic Cache: 2 camadas (SHA-256 + Qwen3 cosine)
- Select Filter: compressão NLP via Kompress
- Text Analysis: compactação verbatim, scoring de linhas, detecção de código
- Prompt Cache: otimização de prefix cache (DeepSeek)

## Auditoria de Capacidades do Plugin

Metodologia para verificar capabilities de qualquer módulo:

1. Ler `index.ts` — registro completo de ferramentas (factory function)
2. Ler `src/lib.rs` — exports NAPI (funções Rust disponíveis)
3. Cross-reference: TS tool definitions ↔ Rust implementations
4. Verificar suporte a linguagens: buscar imports de tree-sitter no Rust
5. Verificar hooks: `ts/hooks*.ts` para pipelines automáticos

Esta metodologia foi usada em 3 rodadas de auditoria para produzir o
documento de proposta de ferramentas (v1.0→v3.1, Jun/2026).

## Referências

- Documento de proposta: `~/Documentos/proposta-ferramentas-agentes-projeto-glauco-2026.md` (v3.1)
- Plugin: `~/.config/opencode/plugins/gustavo-style-core/`
- Sessão: 15/jun/2026 — 3 rodadas de auditoria + documentação
- Projeto: Glauco Scheffel, UDESC — detecção de vulnerabilidades em chaincode Fabric com LLMs

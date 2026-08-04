---
name: codebase-memory-usage
description: "Uso do MCP codebase-memory para analise e escrita de codigo — 14 ferramentas estruturadas (search_graph, trace_path, query_graph, search_code, get_code_snippet, get_architecture, detect_changes, manage_adr) expostas como MCP. Indexacao em 159 linguagens via Tree-Sitter ASTs + Hybrid LSP (9 linguagens), sub-ms queries, 99.2% reducao de tokens vs exploracao arquivo-por-arquivo. Substitui grep/read para navegacao estrutural em repositorios indexados. Paper: Vogel et al. (2026), arXiv 2603.27277."
---

# Codebase Memory MCP — Guia de Uso v2.0

> Paper: Vogel, Meyer-Eschenbach, Kohler, Grunewald, Balzer (2026).
> "Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP."
> arXiv:2603.27277. 83% answer quality, 10× fewer tokens, 2.1× fewer tool calls vs file exploration.
> [V] Fonte: arXiv:2603.27277 + README.md oficial (github.com/DeusData/codebase-memory-mcp)

## Visao Geral

Single static binary C, zero dependencias. Indexa repositorios em um knowledge graph
SQLite persistente com 159 linguagens via Tree-Sitter + Hybrid LSP. Exposicao via 14 MCP tools.
Auto-detecta 11 coding agents (Claude Code, Codex, Gemini CLI, Zed, OpenCode, etc.).

**Versao: 0.8.1 (latest)** ✅ Todas as features documentadas disponiveis.
[V] Fonte: `codebase-memory-mcp --version`

**Performance de referencia** (Apple M3 Pro):
| Operacao | Tempo |
|---|---|
| Django full index (49K nodes) | ~6s |
| TypeScript compiler (40K files, 7.4K LSP overrides) | ~50s |
| Linux kernel full index (28M LOC, 2.1M nodes) | ~3 min |
| Cypher query | <1ms |
| BFS call-path tracing (depth=5) | ~0.3ms |
| Dead code detection | ~150ms |
| Incremental re-index (XXH3 hash) | ~1.2s |

[V] Fonte: arXiv:2603.27277 Table 8 + Release notes v0.8.0.

## Quando Usar vs Quando NAO Usar

[V] Fonte: arXiv:2603.27277, Section 5.1 — Graph vs Text trade-off analysis.

**GANHA do file exploration (83% quality, 10× menos tokens):**
- Cross-file structural queries (call chains, dependency paths, hub detection)
- Caller ranking e impacto de mudancas (blast radius)
- Arquitetura de alto nivel (packages, routes, hotspots, clusters)
- Navegacao multi-hop (transitive dependencies)

**PERDE para file exploration (16/31 repos em full source context):**
- Macro-heavy C (0.58 vs 1.00 quality — macros nao estao na AST)
- Exhaustive grep/code search com contexto de linha completo
- Leitura de source code linha-por-linha (grafo armazena estrutura, nao source)
- Meta-programacao dinamica (reflection, dynamic dispatch)

**Arquitetura otima: hibrida.** Graph queries para estruturais, file exploration como fallback.

## Projetos Indexados

`mcp__codebase-memory-mcp__list_projects` — lista todos.

Atuais (Jun/2026): 9 projetos. Para indexar novo:
`mcp__codebase-memory-mcp__index_repository(repo_path="/path", mode="full")`

Modos: `full` (todas as 6 fases do pipeline), `moderate` (fast + semantico),
`fast` (estrutura apenas), `cross-repo-intelligence` (CROSS_* edges entre projetos).

Auto-index config: `auto_index_limit` controla limite de arquivos para indexacao automatica
na primeira conexao. Ativar via CLI:
```bash
codebase-memory-mcp config set auto_index true
codebase-memory-mcp config set auto_index_limit 50000
```

**`.cgrignore`**: arquivo na raiz do projeto para excluir diretorios/arquivos da indexacao
(similar ao `.gitignore`). Use para evitar indexar `node_modules`, `vendor`, `build/`, etc.
[V] Fonte: Reddit r/LocalLLaMA + issues #394.

## As 14 Ferramentas (Categorizadas como no Paper)

### Indexing (4)

**`index_repository`**: indexa repositorio. Modos: full/moderate/fast/cross-repo-intelligence.
Para cross-repo: target_projects=["*"] apos indexar projetos individuais.

**`index_status`**: progresso da indexacao. Use para verificar se indexacao grande terminou.

**`list_projects`**: todos projetos indexados com node/edge counts.

**`delete_project`**: remove projeto e seu grafo.

### Query (4)

**`search_graph`** — busca estrutural, 3 modos independentes (podem combinar):
- `query` — BM25 full-text via SQLite FTS5 com camel_case tokenizer. Boosting: Functions/Methods +10, Routes +8, Classes +5.
- `name_pattern` — regex para nomes de simbolos.
- `semantic_query` — array de keywords; usa Nomic embed model (768d int8) com 11-signal scoring (TF-IDF, RRI, AST profiles, data flow, Halstead, MinHash, etc.).
- Filtros adicionais: `label`, `file_pattern`, `relationship`, `min_degree`/`max_degree`, `exclude_entry_points`, `include_connected`.

**`trace_path`** (alias `trace_call_path`) — rastreamento de call graph:
- direction: inbound (callers), outbound (callees), both
- depth: 1-5
- mode: calls (CALLS edges), data_flow (CALLS+DATA_FLOWS com args), cross_service (HTTP_CALLS+ASYNC_CALLS)
- `risk_labels=true` → classificacao CRITICAL/HIGH/MEDIUM/LOW
- `parameter_name` → escopo para data_flow
- `include_tests` (default false)

**`query_graph`** — Cypher-like (openCypher subset), read-only. Suporta MATCH, WHERE, RETURN, ORDER BY, LIMIT. Default row ceiling: 100K.
- Node labels: Project, Package, Folder, File, Module, Function, Method, Class, Interface, Enum, Type, Route, Variable, Field, Channel, Section
- Edge types: CALLS, IMPORTS, DEFINES, DEFINES_METHOD, IMPLEMENTS, INHERITS, HTTP_CALLS, GRPC_CALLS, ASYNC_CALLS, HANDLES, DECORATES, USAGE, USES_TYPE, THROWS, READS, WRITES, CONFIGURES, TESTS, TESTS_FILE, CONTAINS_FILE, CONTAINS_FOLDER, DATA_FLOWS (com arg/param mapping), FILE_CHANGES_WITH (git co-change coupling), SIMILAR_TO (MinHash+LSH, Jaccard scored), SEMANTICALLY_RELATED (vocabulary-mismatch, score >= 0.80), EMITS, LISTENS_ON, CROSS_HTTP_CALLS, CROSS_ASYNC_CALLS, CROSS_CHANNEL

**`ingest_traces`**: importa runtime traces para enriquecer o knowledge graph.

### Analysis (3)

**`detect_changes`** — git diff → simbolos afetados + blast radius + risk classification:
- `scope`, `depth` (default 2), `since` (git ref ou data), `base_branch` (default main)
- Retorna simbolos impactados com severidade (CRITICAL/HIGH/MEDIUM/LOW)

**`get_graph_schema`** — node labels, edge types, property definitions, relationship patterns.

**`get_architecture`** — visao geral de alto nivel. Aspects:
- "packages" — estrutura de pacotes
- "dependencies" — dependencias
- "routes" — HTTP/gRPC/GraphQL endpoints
- "services" — microservicos detectados
- "hotspots" — funcoes mais chamadas (hub detection)
- "clusters" — Louvain communities (modulos funcionais)
- "all" — tudo acima

**Sempre retorna** `node_labels` (contagem por tipo: Function, Class, Variable, etc.)
e `edge_types` (contagem por tipo: CALLS, IMPORTS, SIMILAR_TO, etc.) mesmo sem
aspects explicitos. Use para diagnostico rapido da composicao do projeto:
muitas Variables vs poucas Functions = JSON/TS gerado; muitos SIMILAR_TO =
duplicacao significativa.

### Code (3)

**`get_code_snippet`** — le source code de um simbolo por qualified_name exato.
`include_neighbors=true` inclui simbolos adjacentes. Path traversal protegido por
realpath() containment checks.

**Metadados retornados** (alem do source):
| Campo | Descricao | Uso |
|---|---|---|
| `fp` | Fingerprint deterministico via AST (hex) | Detectar funcoes identicas sem SIMILAR_TO |
| `sp` | Structural profile (distribuicao de statement types) | Comparar forma da funcao (loops, branches, calls) |
| `bt` | Bag of tokens (identificadores extraidos) | Busca textual leve sem query_graph |
| `callers` | Contagem de callers inbound | Impacto sem precisar de trace_path |
| `callees` | Contagem de callees outbound | Complexidade de dependencia |
| `signature` | Assinatura completa com tipos | Verificar API sem abrir arquivo |
| `docstring` | Docstring extraido do AST | Documentacao inline |

**`search_code`** — graph-augmented grep sobre arquivos indexados.
Deduplica matches em containing functions, rankeia por importancia estrutural.
Modos: compact (signatures), full (com source), files (apenas paths).
Suporta paginacao (page_offset, page_limit).

**`manage_adr`** — Architecture Decision Records. Persiste decisoes arquiteturais
entre sessoes. Modos: get, update, create, sections.

## Arquitetura Interna (Paper Secao 3)

### Pipeline de 6 Fases

1. **Structure** — file discovery; Project, Package, Folder, File nodes + containment
2. **Extraction** — definicoes via Tree-Sitter (pthreads worker pool); Function, Method, Class, Interface, Enum, Type nodes
3. **Resolution** — call/usage/semantic resolution; CALLS, IMPORTS, USAGE, IMPLEMENTS, INHERITS, DECORATES edges
4. **Enrichment** — TESTS, HTTP route matching, config linking, git co-change
5. **Flush** — bulk INSERT SQLite com deferred index creation
6. **Post-index** — Louvain communities, XXH3 file hashes

**Controle de paralelismo**: `CBM_WORKERS` env var (default: CPU count).
Em containers Docker/LXC com CPU limits, reduza para evitar sobrecarga:
`CBM_WORKERS=4`.
[V] Fonte: Release notes v0.8.0 + issue #363.

### 6-Strategy Call Resolution Cascade

[V] Fonte: arXiv:2603.27277, Secao 3.4. (Todas as versoes)

| # | Estrategia | Confianca | Descricao |
|---|---|---|---|
| 1 | Import map | 0.95 | Split callee; lookup prefix no import map; exact match |
| 2 | Import map suffix | 0.85 | Fallback suffix-based contra import-resolved module paths |
| 3 | Same module | 0.90 | Prefix callee com module do arquivo; exact match |
| 4 | Unique name | 0.75 | Simple name lookup; aceita se exatamente 1 candidato |
| 5 | Suffix match | 0.55 | Multiplos candidatos / suffix match + import-distance scoring |
| 6 | Fuzzy | 0.30-0.40 | String similarity como ultimo recurso |

Estrategias 1-3 resolvem ~80% das chamadas em codebases bem estruturados.

**Hybrid LSP type resolution** (9 linguagens: C/C++, Go, Python, PHP,
TypeScript/JavaScript, C#, Java, Kotlin, Rust). Tier 1/2/3 architecture —
Tier 1 (per-file scope tracking), Tier 2 (cross-LSP pre-built registry),
Tier 3 (metadata-driven, skipping AST re-walk). Opera em batch mode, bypassa
o cascade e produz edges de confianca mais alta.
[V] Fonte: Release notes v0.7.0, v0.8.0.
**Performance LSP** (v0.8.0): microsoft/TypeScript (40.689 files) indexado em
**50s** (antes do fix O(n): 5.100s = 85 minutos). Ganho de 100× no walker de
AST para arquivos largos.
[V] Fonte: Release notes v0.7.0, v0.8.0.

### Louvain Community Detection

Particiona o call graph em comunidades funcionais usando modularity optimization.
Usa edges CALLS, HTTP_CALLS, ASYNC_CALLS. Produz Community nodes + MEMBER_OF edges
usados por `get_architecture(aspects=["clusters"])`.

### Incremental Sync

File watcher com adaptive polling. XXH3 content hash (~30 GB/s) detecta mudancas;
arquivos alterados sao re-indexados incrementalmente (~4x mais rapido que full).

### SIMILAR_TO Edges (Near-Clone Detection)

MinHash + Locality-Sensitive Hashing com Jaccard scoring. Detecta codigo duplicado
ou quase-duplicado entre funcoes. Acessivel via `query_graph` com edge SIMILAR_TO.

## Cross-Service & Cross-Repo (Diferencial)

[V] Fonte: README.md oficial + arXiv:2603.27277.

- **HTTP route a call-site matching**: 6 framework-specific extractors (Python FastAPI/Flask, Go net/http, Java Spring, Kotlin Ktor, Express.js, Laravel) com confidence scoring (0.0-1.0)
- **gRPC, GraphQL, tRPC detection** + protobuf route extraction
- **Channel detection**: EMITS/LISTENS_ON para Socket.IO, EventEmitter, pub-sub em 8 linguagens
- **Cross-repo**: CROSS_HTTP_CALLS, CROSS_ASYNC_CALLS, CROSS_CHANNEL edges; multi-galaxy 3D layout

## Infraestrutura como Codigo

Dockerfiles, Kubernetes manifests, Kustomize sao indexados como graph nodes
com cross-references. Acessivel via `search_graph` e `get_architecture`.

## Seguranca

[V] Fonte: SECURITY.md + arXiv:2603.27277, Secao 3.8.

- **8-layer CI audit**: static allow-list, binary string audit, network egress (strace),
  install path validation, smoke tests, graph UI audit, 23 adversarial JSON-RPC payloads,
  vendored dependency SHA-256 integrity
- **Time-bomb detection**: CI escaneia `time()`/`sleep()` perto de chamadas perigosas
- **MCP tool handler audit**: tracking de read count contra expected maximum
- **CodeQL SAST** em cada push (taint analysis, CWE detection, data flow)
- **Fuzz testing**: 60s por build de inputs mutados contra MCP server e Cypher parser
- **Antivirus nativo por plataforma**: Windows Defender (ML heuristics), ClamAV (Linux/macOS)
- VirusTotal 0/72, SLSA Level 3, OpenSSF Scorecard gate
- SQLite authorizer bloqueia ATTACH/DETACH (prevencao SQL injection)
- `cbm_validate_shell_arg()` bloqueia metacharacters antes de `popen()`/`system()`
- `realpath()` containment no get_code_snippet (prevencao path traversal)
- Process-kill restriction: apenas PIDs spawnados pelo servidor
- Release binaries: Sigstore cosign + SLSA provenance + SBOM CycloneDX + SHA-256 checksums
- 100% local processing — sem dados enviados para servidores externos

**Vulnerability reporting**: martin.vogel.tech@gmail.com. Resposta em 48h, fix em 7 dias.

## Features Adicionais

- **3D graph visualization UI**: `http://localhost:9749` (variante `--ui`)
- **Team artifact**: `graph.db.zst` compressed snapshot para onboarding instantaneo de teammates
- **Background watcher**: auto-sync incremental em file changes
- **Auto-detect**: 11 agents detectados automaticamente na instalacao
- **11-signal semantic scoring**: TF-IDF, RRI, AST profiles, data flow, Halstead, MinHash, etc.

## Pitfalls

### 1. Projeto nao indexado
Se `list_projects` nao mostrar o projeto, indexar primeiro:
`index_repository(repo_path="/caminho", mode="full")`

### 2. qualified_name errado no get_code_snippet
O `qualified_name` deve ser EXATO como aparece no `search_graph`.
Se nao encontrar, passe apenas o nome curto — o sistema sugere matches.

### 3. Macro-heavy C (baixa qualidade)
Macros sao invisiveis para Tree-Sitter AST. Em codebases C com macros pesados,
a qualidade cai para 0.58 (paper). Use file exploration como fallback.

### 4. Confundir search_graph com search_code
- `search_graph` = busca ESTRUTURAL (simbolos, definicoes, relacionamentos)
- `search_code` = busca TEXTUAL (grep) enriquecida com grafo

### 5. trace_path sem include_tests
Por default, testes sao filtrados. Para rastrear uso em testes:
`trace_path(include_tests=true)`

### 6. query_graph row ceiling
Default ceiling de 100K rows. Para codebases muito grandes, pode truncar resultados.
Use LIMIT no query ou filtre com mais precisao.

### 7. Auto-index limit
Se o projeto tem muitos arquivos (>50K), o auto-index pode nao disparar.
Configure `auto_index_limit` ou indexe manualmente com `index_repository`.

### 8. Cross-repo intelligence requer indexacao previa
Antes de usar `cross-repo-intelligence`, indexe cada projeto individualmente
com `mode="full"` primeiro.

### 9. Indexacao lenta em projetos com muitas dependencias
Use `.cgrignore` na raiz do projeto para excluir `node_modules`, `vendor`,
`build/`, `dist/`, `.venv/` e outros diretorios gerados. Reduz tempo de
indexacao e evita poluicao do grafo com codigo de terceiros.
Formato: um glob por linha (similar ao `.gitignore`).

### 10. Silent index degradation — node count suspeito
[V] Fonte: GitHub issue #333. Se `list_projects` reporta node count muito baixo
(ex: ~500 nodes para 72K LOC), o indice pode estar silenciosamente degradado.
Workaround: deletar `-shm` e `-wal` files no cache dir (`~/.cache/codebase-memory-mcp/`)
e reindexar com `mode="full"`. Sintoma: queries retornam vazias ou incompletas
mesmo com `status:"indexed"`.

### 11. Server hang apos indexacao grande
[V] Fonte: GitHub issue #52. Se o MCP server travar apos `list_projects` em repos
grandes, mate com SIGKILL e delete os arquivos `-shm` e `-wal` do SQLite no
cache dir antes de reiniciar. Esses arquivos ficam corrompidos se o WAL write
for interrompido.

### 12. Linux cgroup CPU limits ignorados
[V] Fonte: GitHub issue #363. Em containers Docker/LXC com CPU limits, o worker
count default pode ser excessivo. Use `CBM_WORKERS` env var para limitar:
```bash
CBM_WORKERS=4 codebase-memory-mcp
```

### 13. query_graph nao suporta EXISTS, COUNT DISTINCT, multi-label union
[V] Fonte: Verificado em v0.8.1 (Jun 2026). Apesar de listados nos release notes
v0.8.0 como "query layer additions", os operadores `EXISTS {}`, `COUNT(DISTINCT)`,
e `(n:A|B)` retornam parser errors no tool MCP `query_graph`. Sao features do
query engine interno, nao expostas via MCP. Use workarounds: DISTINCT simples,
COUNT simples, queries separadas para NOT EXISTS.

### 14. search_code em projetos com arquivos de dados (JSON/CSV)
[V] Fonte: Testado em projeto-analise-inadimplencia (Jun 2026). `search_code`
retorna raw_matches de arquivos como `coverage.json` (coverage data), `.turbovec/file_mtimes.json`
e outros data files. O output pode exceder 50KB e floodar contexto. Para projetos
com muitos arquivos de dados, use `path_filter` regex para limitar escopo:
`search_code(pattern="hdbscan", path_filter="\\.py$")`

### 15. semantic_query precisa de projeto com tamanho minimo
[V] Fonte: Testado em projeto-analise-inadimplencia (2.6K nodes, Jun 2026).
`semantic_query` retornou scores 0.0 ou negativos em projeto pequeno. O Nomic
embed model (768d) precisa de massa critica de codigo para produzir scores
significativos. Em projetos < 5K nodes, prefira `query` (BM25) ou `name_pattern`.

### 16. trace_path requer funcao com CALLS edges no grafo
[V] Fonte: Testado em ambos os projetos (Jun 2026). Funcoes que so chamam
bibliotecas externas (plotly, pandas, numpy) retornam callees vazios — o
grafo so contem edges entre simbolos do proprio codebase. Classes/metodos
precisam do qualified_name completo. Use `search_graph` primeiro para encontrar
o nome exato, depois `trace_path` com o qualified_name.

## Cheatsheet de Cypher-like (query_graph)

```cypher
-- Funcoes que chamam X
MATCH (f:Function)-[:CALLS]->(t:Function {name: 'target_func'})
RETURN f.name, f.file_path

-- Classes com mais metodos
MATCH (c:Class)-[:DEFINES_METHOD]->(m:Method)
RETURN c.name, count(m) as method_count ORDER BY method_count DESC LIMIT 10

-- Rotas HTTP e seus handlers
MATCH (r:Route)-[:HANDLES]->(h)
RETURN r.method, r.key_path, h.name

-- Cadeia de chamadas de 3 hops
MATCH path = (start:Function {name: 'main'})-[:CALLS*1..3]->(end:Function)
RETURN [n in nodes(path) | n.name] as call_chain

-- Dead code: funcoes sem callers (excluindo entry points)
-- NOTA: query_graph nao suporta EXISTS. Use duas queries:
-- 1) MATCH (f:Function) RETURN f.name (todas funcoes)
-- 2) MATCH (caller)-[:CALLS]->(callee) RETURN DISTINCT callee.name (funcoes chamadas)
-- Subtraia 2 de 1 para encontrar dead code.

-- Codigo similar/duplicado
MATCH (f1:Function)-[s:SIMILAR_TO]->(f2:Function)
WHERE s.jaccard > 0.85
RETURN f1.name, f2.name, s.jaccard ORDER BY s.jaccard DESC

-- Cross-service HTTP calls
MATCH (f:Function)-[h:HTTP_CALLS]->(r:Route)
WHERE h.confidence > 0.8
RETURN f.name, h.url_path, r.key_path

-- Cross-repo edges
MATCH (f1:Function)-[c:CROSS_HTTP_CALLS]->(f2:Function)
RETURN f1.file_path, f2.file_path, c.url_path

-- gRPC calls
MATCH (f:Function)-[g:GRPC_CALLS]->(target)
RETURN f.name, g.service, g.method, g.confidence

-- Git co-change coupling (arquivos que mudam juntos)
MATCH (f1:File)-[fc:FILE_CHANGES_WITH]->(f2:File)
WHERE fc.coupling_score > 0.7
RETURN f1.name, f2.name, fc.coupling_score, fc.co_changes ORDER BY fc.coupling_score DESC

-- gRPC calls
## Fluxo Pratico Pre-Coding (Validado pela Comunidade)

[V] Fonte: Reddit r/ClaudeAI — u/studiomeyer_io (Mai 2026). Rotina de 60-90s antes de escrever codigo.

```
1. Memory MCP  → carrega contexto cross-sessao (decisoes, aprendizados)
2. Index Graph → index_repository() — graph estrutural do codebase
3. Web Search  → SearXNG: praticas atuais, breaking changes, APIs novas
4. Library Docs → Context7/WebFetch: docs atualizadas das libs usadas
5. Write Code  → AGORA sim: com memoria + grafo + docs + search
```

**Principio chave:** "O modelo é o ORCHESTRADOR, não a fonte de conhecimento.
Os MCP servers são o sistema. Memory lembra, o graph conhece o código,
search conhece o presente, docs mantêm o modelo honesto."

**Hooks recomendados (externos ao MCP, via Claude Code/OpenCode):**
- **Read-before-edit guard**: PreToolUse hook que bloqueia Edit/Write em
  arquivos não lidos na sessão. ~20 linhas de bash.
- **Re-index hook**: Stop hook que executa `index_repository` ao final
  da sessão + PostToolUse no Edit/Write se muitos arquivos mudaram.

Para PESQUISA EXTERNA (documentacao, APIs, papers): usar `searxng_web_search`
Para ANALISE DE CODIGO (repositorio local): usar codebase-memory tools

Fluxo tipico hibrido:
1. `search_graph` → encontra o simbolo estruturalmente
2. `trace_path` → analisa impacto e dependencias
3. `get_code_snippet` → le o codigo fonte relevante
4. `searxng_web_search` → documentacao externa da API/framework (se necessario)
5. `Edit`/`Write` → modifica o codigo
6. `detect_changes` → verifica impacto da mudanca (se necessario)

## Referencias

- Vogel et al. (2026). "Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP." arXiv:2603.27277.
- GitHub: https://github.com/DeusData/codebase-memory-mcp
- SOTA reference: research-methodology/references/code-knowledge-graph-sota.md
- `references/langchain-integration.md` — Compilacao from source + integracao com LangChain/LangGraph via `langchain-mcp-adapters`. Cobre build do binario, adapter Python, type pitfalls (StdioConnection vs Connection), lifecycle management, e uso com `create_react_agent`.

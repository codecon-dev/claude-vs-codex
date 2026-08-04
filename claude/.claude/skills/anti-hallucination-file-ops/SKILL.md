---
name: anti-hallucination-file-ops
description: Use when reading files and generating new files based on them — protocolo de verificacao anti-alucinacao em 4 fases com checkpoint pre-write obrigatorio (Read do fonte antes de Write/Edit), script de cross-validation, e sub-agent verificador. Previne alucinacoes em cascata e perda de grounding por compressao de contexto.
version: 1.5.0
author: Gustavo Michels de Camargo
license: MIT
metadata:
  hermes:
    tags: [anti-hallucination, file-ops, verification, grounding, self-correction, language-agnostic]
    related_skills: [functional-coding-profile, research-methodology]
    # removidas (nao existem neste projeto): hermes-agent-skill-authoring
---

# Anti-Hallucination File Operations

## Overview

Alucinacoes em operacoes de arquivo seguem um padrao recorrente: o agente le um arquivo, processa mentalmente, e gera um novo arquivo — mas introduz informacao que NAO existe no fonte. Esta skill define um protocolo em 4 fases e fornece um script verificador para quebrar esse ciclo.

**Fundamentacao (Maio 2026, com correcoes de verificacao cruzada):**

- Agentes frontier tem taxa de alucinacao em tool-use de 8-36% (Digital Applied, Apr 2026; SQ Magazine Dextra Labs benchmark, Apr 2026)
- Hallucination rates: 15-52% em 37 modelos (Dextra Labs, Apr 2026); <1.5% em grounded summarization (melhor caso)
- Agentes hierarquicos tem novos vetores de alucinacao: agent-to-agent, sub-agentes que reportam operacoes inexistentes (Law.com, Apr 30 2026)
- Erro acumula exponencialmente: 95% por passo → ~60% apos 10 passos (Dynatrace Perform 2026; 0.95^10 ≈ 0.60)
- RAG com span-level verification reduz alucinacao em 75-90% (Digital Applied, Apr 2026)
- Multi-Agent Reinforced Self-Check (MARCH, arxiv 2603.24579, 2026): checker isolado sem acesso ao output do solver
- GSAR: verificacao tipada de grounding com 4-way claim typology (arxiv 2604.23366, 2026)
- The Reasoning Trap (ICLR 2026 under review): raciocinio mais forte PODE amplificar tool hallucination — paradoxo documentado pelo SIMPLETOOLHALLUBENCH
- The Illusion of Insight (arxiv 2601.00514, 2026): mid-reasoning shifts raramente melhoram accuracy; sao sintomas de inferencia instavel
- AgentHallu (Liu et al., arxiv 2601.06818, Jan 2026): benchmark de atribuicao de alucinacao em agentes multi-step
- ToolBeHonest (Zhang et al., EMNLP 2024): benchmark diagnostico multi-nivel para tool-use hallucination

NOTA: A claim anterior sobre "Reflexion: +15.2% TruthfulQA, +9.8% GSM8K" nao foi confirmada como ICLR 2026. O paper original Reflexion e Shinn et al., NeurIPS 2023. A referencia na skill research-methodology pode precisar de correcao.

**Principio central:** Nunca confiar na memoria de uma leitura. Sempre reler o trecho especifico antes de gerar output baseado nele.

**Pesquisa de referencia:** `references/anti-hallucination-research-2026.md` contem
achados da literatura de 2026 sobre tecnicas de reducao de alucinacao (GenAI ML
Institute, MyEngineeringPath 5-stage pipeline, Zylos Research LLM-as-Judge) e PRs
relevantes do Hermes Agent (#6395 context compression quality, #7983 compression
floor e budget overhaul).

**Template de auditoria/avaliacao:** `references/evaluation-report-pattern.md`
define o padrao para relatorios de avaliacao de codigo/prompts/arquitetura com
grounding por linha, matriz de severidade e STATUS tracking pos-refatoracao.

**Metodologia de auditoria multi-passe:** `references/multi-pass-code-audit.md`
define os 5 passes de auditoria de codigo (formato/biblioteca, bordas/input,
cross-language, atomicidade, classificacao) com taxonomia de bugs e checklist
de saida. Complementa o protocolo anti-alucinacao com foco em runtime edge
cases e consistencia de interface.

## When to Use

- Ler um arquivo e gerar outro baseado no primeiro (ex: ler `hdbscan_clustering.py` e gerar `test_correcoes.py`)
- Modificar um arquivo com base em claims sobre seu conteudo
- Gerar documentacao, relatorios ou analises baseadas em arquivos lidos
- Qualquer operacao onde o output depende de claims factuais extraidas de arquivos

**Nao usar para:** operacoes triviais de copy/move, format-only changes, ou quando o output nao faz claims sobre o fonte.

## Prerequisites (System-Level)

Esta skill depende de configuracoes no nivel do sistema para funcionar. Sem estes
pre-requisitos, o protocolo de 4 fases opera com eficacia reduzida.

> **Portado do Hermes/OpenCode.** Os pre-requisitos originais eram
> `~/.hermes/SOUL.md`, `personality`, `agent.tool_use_enforcement` e
> `display.show_reasoning` — nenhum existe no Claude Code. Os equivalentes
> funcionais estao abaixo.

1. **Regras comportamentais persistentes:** o papel do SOUL.md e cumprido pelo
   `CLAUDE.md` do projeto (carregado a cada sessao) e pelas memorias em
   `~/.claude/projects/<projeto>/memory/`. As regras anti-alucinacao devem estar
   escritas la, nao apenas nesta skill. Template em
   `references/soul-md-anti-hallucination-template.md` — adaptar o conteudo para
   `CLAUDE.md`.

2. **Verbosidade:** o equivalente e a instrucao de estilo no `CLAUDE.md`. Evitar
   pedir tom entusiastico — priorizar precisao factual sobre fluencia.

3. **Tool-use enforcement:** nao ha flag equivalente. A disciplina e imposta pelo
   protocolo desta skill (checkpoint pre-write obrigatorio) e, se necessario, por
   um hook `PreToolUse` em `settings.json` que bloqueie `Write`/`Edit` sem `Read`
   previo. O Claude Code ja exige `Read` antes de `Edit` no mesmo arquivo — isso
   cobre parte do enforcement nativamente.

4. **Show reasoning:** o extended thinking e visivel por padrao no Claude Code.
   Nao ha config a ajustar.

5. **Skill auto-load:** o `CLAUDE.md` do projeto deve rotear esta skill para
   tarefas de leitura/escrita derivada. A tabela de roteamento em
   `CLAUDE.md` ja faz isso: "Gerar arquivo derivado de outro arquivo →
   `anti-hallucination-file-ops`".

6. **Compressao de contexto:** nao ha threshold configuravel no Claude Code — a
   compactacao e automatica quando a janela enche. Isso *reforca* a necessidade
   do checkpoint da Fase 3: apos qualquer compactacao, o grounding original foi
   perdido e a releitura e obrigatoria, sem excecao.

## Protocolo de 4 Fases

### Fase 1: Pre-Read Grounding

Antes de processar qualquer arquivo fonte:

1. **Ler com metadados:** `Read(path)` → armazenar line count e hash conceitual (nomes de funcoes, classes, constantes principais)
2. **Confirmar escopo:** Listar explicitamente quais claims serao extraidas (imports, funcoes, valores, tipos)
3. **Snapshot mental:** Antes de fechar o contexto do fonte, verificar: "entendi corretamente?" — reler passagens ambiguas

### Fase 2: Claims Extraction & Atomic Verification

Extrair claims atomicos do que se pretende escrever no arquivo gerado:

| Tipo de Claim | Exemplo | Como verificar |
|---|---|---|
| Import path | `from hdbscan_clustering import compute_min_cluster_size` | Grep no fonte |
| Function signature | `def compute_min_cluster_size(n_samples: int) -> int:` | Read do trecho exato no fonte |
| Constant value | `DEFAULT_MIN_CLUSTER_SIZE = 5` | Grep pelo nome da constante |
| String literal | `'euclidean'` | Grep pela string exata |
| Type annotation | `-> tuple[int, float]` | Read da assinatura real |
| Logic/structure claim | "a funcao X faz Y" | Read do corpo da funcao |

**Regra:** Para CADA claim, executar uma verificacao com ferramenta (Grep ou Read). NAO confiar em memoria.

### Fase 3: Pre-Write Cross-Validation (COM CHECKPOINT OBRIGATORIO)

**REGRA CRITICA:** Contexto pode ter sido comprimido desde a ultima leitura.
NAO confie em Read de turnos anteriores.

Antes de Write() ou Edit():

0. **CHECKPOINT: Reler o fonte AGORA.** Read(path_fonte) no trecho
   especifico que fundamenta o output. Marcadores de compressao de contexto
   ([CONTEXT COMPACTION]) indicam que o grounding original foi perdido.
   Reler eh obrigatorio. Se pular este passo, a taxa de alucinacao sobe de
   <2% para 8-36% (Digital Applied, Apr 2026; Dextra Labs, Apr 2026).

1. **Rodar script verificador:** `Bash("uv run --python 3.13 python <skill-dir>/scripts/verify_consistency.py {fonte} {gerado_preview}")`
   — `<skill-dir>` e o base directory informado ao carregar esta skill.
2. **Analisar discrepancia:** Para cada claim nao confirmado, decidir:
   - CORRIGIR: claim estava errado, ajustar
   - REMOVER: claim nao tem suporte, remover do output
   - DOCUMENTAR: claim eh inferencia justificada, documentar como "derivado, nao extraido"
3. **Re-verificar:** Apos correcoes, rodar script novamente

### Fase 4: Post-Write Verification

Apos Write():

1. **Ler arquivo gerado:** `Read(path_gerado)`
2. **Diff mental:** Para cada secao do gerado, identificar correspondencia no fonte
3. **Checklist final:**
   - [ ] Todos os imports no gerado existem no fonte (ou sao stdlib)?
   - [ ] Todos os nomes de funcoes/classes no gerado correspondem exatamente?
   - [ ] Nenhum valor numerico foi alterado?
   - [ ] Nenhuma string literal foi modificada?
   - [ ] Claims estruturais (arquitetura, fluxo) tem respaldo no fonte?

## Sub-Agent Verifier Pattern

Para tarefas complexas, delegar verificacao a um sub-agent isolado:

```
Agent(
  description="Verify claim grounding",
  subagent_type="Explore",
  prompt=f'''Verify consistency: every claim in {generated_path} is grounded in {source_path}.

    Rules:
    1. Read BOTH files completely
    2. Extract every factual claim from Generated (imports, function names, values, types)
    3. For each claim, search in Source using exact match
    4. Report: list of unverified claims with line numbers
    5. Do NOT add commentary — only verified/unverified matrix
    6. If you cannot verify a claim, mark it UNVERIFIED — do not guess
  '''
)
```

`subagent_type="Explore"` e deliberado: o verificador e read-only, nao deve
escrever arquivos. Delegar so quando o usuario pediu — caso contrario rode o
script `verify_consistency.py`, que e deterministico e mais barato.

**Por que sub-agent isolado:** MARCH (arxiv 2603.24579) demonstrou que um checker sem acesso ao raciocinio do solver detecta mais alucinacoes. O sub-agent NAO deve ver o raciocinio do agente principal.

## Script: verify_consistency.py

Local: `scripts/verify_consistency.py` (dentro desta skill)

**Requer Python 3.12+** (usa PEP 695 `type X = ...`). Neste ambiente o `python3`
do sistema e 3.9 e `uv run python` resolve para 3.11 — ambos falham com
`SyntaxError`. Sempre invocar com `uv run --python 3.13`.
[V] Verificado por execucao em 2026-07-23.

**Language-agnostic.** Funciona com Python, Markdown, plain text, JavaScript, TypeScript,
Rust, C++, YAML, JSON, e qualquer outro formato texto.

Modos de extracao:
- **Python (.py/.pyi/.pyx):** AST parser (imports, funcoes, classes, decorators, variaveis)
  + regex generico (strings, identificadores, numeros, URLs)
- **Todos os outros formatos:** regex generico (strings quoted, identificadores >=3 chars,
  constantes numericas, URLs, headers Markdown)

Claims ignorados automaticamente: strings triviais ('utf-8', 'r', 'w', etc.),
palavras-chave de linguagem (def, class, const, fn, pub, etc.), palavras comuns
em ingles (the, and, for, etc.), e numeros 0, 1, -1, 2.

Threshold: 90% (configuravel via `CONFIDENCE_THRESHOLD`). Para arquivos de
documentacao (Markdown, plain text) onde novo conteudo e esperado, considere
threshold mais baixo (60-70%) ou foque apenas nos claims tipo 'string_literal' e
'numeric_constant'.

Uso:
```bash
# Verificar arquivo gerado contra fonte
uv run --python 3.13 python <skill-dir>/scripts/verify_consistency.py <source_file> <generated_file>

# Para preview via stdin:
cat preview.md | uv run --python 3.13 python <skill-dir>/scripts/verify_consistency.py source.md -

# Com threshold customizado (via env):
CONFIDENCE_THRESHOLD=0.70 uv run --python 3.13 python <skill-dir>/scripts/verify_consistency.py fonte.md derivado.md
```

Output: JSON com matriz verified/unverified + confidence score formatado.

## Model-Aware Cache Keys

Cache sem model_id polui resultados entre modelos. Regra:

  key = SHA256(system_prompt + chaincode_path + agent_id + **model_id**)

Cache de deepseek-v4-flash NUNCA serve resposta para nex-n2-pro.
OpenRouter edge cache (`X-OpenRouter-Cache`) já é model-aware automaticamente.
[Fonte: Sessão 2026-06-22 — cache pollution fix]

## Common Pitfalls

1. **`Write` OVERWRITES the entire file.** Never use `Write` to edit an existing
   file — it replaces ALL content, not just a section. This caused a critical
   data loss incident (2026-06-22, Projeto Glauco) where a partial snippet
   overwrote a 462-line file. Recovery required `git checkout`.
   RULE: `Write` is ONLY for creating NEW files. For editing existing files,
   ALWAYS use `Edit`.
   *No Claude Code:* `Write` sobre arquivo existente exige `Read` previo na mesma
   sessao, e `Edit` falha se `old_string` nao casar exatamente — as duas travas
   reduzem, mas nao eliminam, o risco. A regra continua valendo.

2. **# type: ignore and # noqa inline blocked by quality gate.** Replace with
   proper type narrowing: `isinstance(x, dict)` instead of `x.get(...)  # type: ignore`.
   Same for `# noqa: PLC0415` — extract the import to module level.

3. **Cache pollution between models.** Always include `model_id` in cache keys.
   See Model-Aware Cache Keys section above.

4. **Inline # noqa may be blocked by ruff config.** If `tool.ruff.lint`
   blocks inline suppression, add per-file-ignores to pyproject.toml instead:
   `[tool.ruff.lint.per-file-ignores]` with `"path/file.py" = ["F841"]`.

5. **Confiar em memoria.** Voce leu o arquivo ha 5 turnos e acha que lembra. ERRO. SEMPRE releia o trecho especifico antes de fazer claims sobre ele.

2. **Single-pass verification.** Verificar so uma vez, no inicio ou so no final. ERRO. Verificar em 3 pontos: antes de processar (Fase 1), antes de escrever (Fase 3), depois de escrever (Fase 4).

3. **Assumir que nomes similares sao iguais.** `compute_min_samples` ≠ `compute_min_sample`. Verificar com Grep por string exata.

4. **Inferir sem documentar.** "A funcao X provavelmente faz Y" sem verificar no codigo fonte. ERRO. Se inferir, documentar como inferencia e verificar com Read.

5. **Pular verificacao para claims "obvios".** "Isso obviamente esta no fonte." ERRO. Toda claim deve ser verificada.

6. **Verificador contaminado.** O sub-agent verificador recebe o raciocinio do agente principal. ERRO. Sub-agent so deve receber os paths dos arquivos e instrucoes de verificacao.

7. **Ignorar claims negativos.** "A funcao NAO faz X." Verificar claims negativos tambem — eles podem ser tao alucinados quanto positivos.

8. **Nao usar o script.** Tentar verificar mentalmente. ERRO. Usar o script para verificacao sistematica.

9. **Prerequisites ausentes.** No Claude Code: `CLAUDE.md` sem as regras
   anti-alucinacao, ou a skill nao roteada para tarefas de escrita derivada. ERRO.
   Sem isso o modelo opera com comportamento default, que prioriza fluencia sobre
   precisao. Verificar a secao "Prerequisites" acima antes de atribuir falhas ao
   protocolo.

10. **Contexto comprimido sem re-grounding.** O contexto foi comprimido entre
    turnos (mensagem [CONTEXT COMPACTION]) e voce confiou na memoria. ERRO.
    A compressao de contexto TRUNCA e RESUME o historico — claims que voce
    "lembra" podem estar distorcidos ou ausentes. Ao detectar compactacao:
    (a) releia TODOS os arquivos fonte mencionados no summary; (b) NAO confie
    em claims sobre arquivos que nao foram relidos nesta janela de contexto;
    (c) trate o summary como uma pista, nao como fonte de verdade.
    [Fonte: Sessao 2026-05-06 — diagnostico de alucinacao do usuario Gustavo
    + Hermes Agent PR #6395, #7983]

11. **Stale references apos renomeacoes.** Renomear diretorios ou arquivos
    sem buscar referencias antigas deixa caminhos quebrados que enganam
    agentes futuros. ERRO. Apos qualquer rename de diretorio (ex:
    .opencode/skill/ -> .opencode/skills/), executar:
    grep -rn 'caminho/antigo' --include='*.md' .
    Atualizar TODAS as ocorrencias. Isso vale para AGENTS.md, docs/, README,
    e qualquer outro arquivo de documentacao que agentes futuros lerao.

12. **Auditoria sem validacao de formato.** Confiar que JSON/TOML/YAML
    estao validos porque "foram escritos corretamente". ERRO. Incluir
    validacao de formato na Fase 4 (Post-Write): parse JSON/TOML/YAML com
    as bibliotecas nativas da linguagem para confirmar que o arquivo e
    sintaticamente valido. Um arquivo malformado pode ser lido sem erro
    pelo Read mas causar falhas silenciosas no runtime.

13. **Mutação de arquivos durante a sessao (mid-session mutation).** Voce
    leu um arquivo, passou 10+ turnos analisando e escrevendo, e ao
    verificar na Fase 4 descobre que o arquivo foi refatorado por outro
    agente/processo. ERRO. Suas claims podem estar desatualizadas.
    SINTOMAS: (a) Read na Fase 4 retorna conteudo diferente do
    esperado; (b) numeros de linha divergem; (c) novas funcoes/parametros
    aparecem onde antes nao existiam. ACAO: (a) reler o arquivo completo;
    (b) fazer diff mental entre o estado inicial e atual; (c) atualizar
    o output para refletir AMBOS os estados (before/after) com marcadores
    de status; (d) documentar a mutacao no output para que leitores
    entendam que a analise foi feita sobre uma versao que ja nao existe.
    Este pitfall e particularmente comum em projetos com multiplos
    agentes ou CI/CD que dispara refatoracoes automaticas.
    [Fonte: Sessao 2026-05-10 — auditoria pdf2md prompts.py]

14. **Verificação single-source em relatórios multi-source.** Voce gerou um

15. **Default mismatch em interfaces cross-language.** Quando TS chama Python
    via subprocess (ex: `Bun.$\`python3.13 script.py ${arg}\``), os defaults
    do TS sobrescrevem os defaults do Python. Se o TS defaulta `level="chunk"`
    mas o Python defaulta `level="file"` para certo modo, o TS vence — e o
    comportamento é sutilmente errado. ERRO: confiar que o Python "corrige"
    defaults do caller. ACAO: auditar TODOS os defaults em ambos os lados da
    interface TS↔Python. Verificar não só a ordem dos args, mas os valores
    default quando args são omitidos.
    [Fonte: Sessão 2026-05-28 — auditoria turbovec tools, bug #17]

17. **Documentação como proxy do código fonte.** Voce leu o README, a
    descricao do repositorio, ou resultados de WebSearch sobre um projeto —
    e gerou claims sobre o CODIGO FONTE com base nessa documentacao. ERRO.
    Documentacao frequentemente esta desatualizada, descreve versoes antigas,
    ou lista arquivos/diretorios que nao existem no branch atual. Exemplo
    real (Jun 2026): `commercial-paper` e listado no README do fabric-samples
    mas NAO EXISTE no branch main; `off_chain_data` e descrito como chaincode
    mas os arquivos Go sao aplicacao cliente, nao chaincode. ACAO: SEMPRE
    clonar o repositorio e verificar o filesystem real (ls, find, grep).
    Documentacao e pista, nao fonte. A fonte e o codigo.
    [Fonte: Sessao 2026-06-09 — selecao de chaincodes Projeto Glauco UDESC]

19. **Confiar em nomes de classes/APIs de documentação sem verificar imports
    reais.** Wiki, README, e WebFetch descrevem APIs com nomes simplificados
    ou desatualizados. Exemplo real (Jun 2026, auditoria Headroom v0.25.0):
    (a) README mencionava "CodeCompressor" — a classe real é CodeAwareCompressor;
    (b) diagramas mostravam "ContextManager" como componente ativo — foi
    RETIRED no Phase B PR-B1 e o proxy reporta `_context_manager_status =
    "passthrough"`; (c) proxy era descrito como "Actix-web" em análise inicial —
    o Cargo.toml mostra axum 0.7. CORREÇÃO: após ler documentação, verificar:
    (1) imports e nomes de classes com Grep no código fonte;
    (2) status de features com Grep por "retired", "deprecated",
    "passthrough", "disabled"; (3) dependências reais no Cargo.toml/pyproject.toml.
    [Fonte: Sessao 2026-06-15 — 5 rodadas de cross-reference no documento Headroom
    produziram 6 erros corrigidos, 3 deles de docs→code mismatch]

20. **Output de ferramenta SAST como proxy de ground truth.** Voce executou
    uma ferramenta de analise estatica (revive-cc, PDChecker, gosec, Semgrep),
    leu os warnings, e gerou claims sobre VULNERABILIDADES CONFIRMADAS sem
    verificar cada warning contra o codigo fonte. ERRO GRAVE. Ferramentas
    SAST produzem alarmes, nao confirmacoes. Exemplo real (Jun 2026):
    PDChecker reportou 210 warnings com claims de privacy-arg, privacy-ret,
    privacy-br, e phantom-read. A analise inicial classificou 4-5 como
    "vulnerabilidades confirmadas". Apos Read do codigo fonte nas
    linhas exatas, 4 de 5 claims foram reclassificadas: privacy-arg virou
    risco de design (PutPrivateData legitimo), privacy-br virou FP
    (autorizacao legitima), phantom-read virou FP (query read-only).
    Apenas 1 claim (privacy-ret: transientBidJSON em fmt.Errorf) sobreviveu
    a verificacao contra codigo fonte. Taxa de FP do PDChecker: 4/5 = 80%
    nos claims de alta severidade. ACAO: para CADA warning de SAST que se
    pretende reportar como vulnerabilidade: (a) Read da linha exata
    apontada; (b) ler 10 linhas de contexto antes e depois; (c) classificar
    como CONFIRMADO / RISCO DE DESIGN / FALSO POSITIVO com justificativa;
    (d) NUNCA reportar contagem de vulnerabilidades sem esta verificacao.
    Consulte `references/sast-output-verification.md` para a metodologia
    completa com caso de estudo (PDChecker: 4/5 claims reclassificadas).
    [Fonte: Sessao 2026-06-11 — PDChecker analysis Projeto Glauco UDESC]

18. **Document generation about a codebase from memory.** You're writing a
    technical document (markdown report, paper, architecture doc) about a
    codebase you've read earlier in the session. You think you remember the
    function names, class names, agent names, vulnerability descriptions,
    formulas, line counts, or tool names. ERRO CRÍTICO. Session context may
    have been compressed — the summary is a RESUME, not the original source.
    You WILL fabricate if you don't re-read. Example (Jun 2026, Projeto
    Glauco): document v1.0 fabricated 9 of 17 agent names (Mappus instead
    of Maphus, Refrix instead of Pointrus, Cachix instead of Gorix, etc.),
    4 vulnerability descriptions, 1 formula (missing `min(loop_depth,5)` cap),
    and 1 line count (263 instead of 288). All because the agent relied on
    memory/context-summary instead of reading `prompts/agents/*.md` and
    `src/projeto_glauco/analysis/code_metrics.py`. CORREÇÃO: before writing
    ANY technical document about a codebase, extract claims from the document
    draft and verify each one against the actual source files:
    - Names (agents, functions, classes, tools) → Read or Grep
      in the actual source/prompt files
    - Formulas → Read of the implementation
    - Counts (lines, files, functions) → terminal grep/wc, not memory
    - Descriptions (vulnerability types, tool purposes) → read the first
      line of each prompt/tool file
    This is distinct from pitfall #17 (docs as proxy for code existence) —
    here the code IS in the repo but your memory of its exact content is
    degraded by context compression. The fix is the same: re-read the source.
    [Fonte: Sessão 2026-06-22 — auditoria documento Projeto Glauco v1.0→v1.1]

19. **Inspecao manual como proxy de contagem ferramental.** Voce contou
    funcoes, LOC, ou chamadas de API manualmente (olhando o codigo) e
    reportou esses numeros em um documento. ERRO. A contagem manual
    consistentemente subestima ou superestima metricas. Exemplo real
    (Jun 2026): documento reportava 53 funcoes, ~3000 LOC, PutState/GetState
    5/5 para secured-agreement; contagem via `grep` + `wc -l` revelou 56
    funcoes, 3501 LOC, PutState/GetState 4/1 — erros em 14 de 15 metricas
    quantitativas. Discrepancias: +3 funcoes (6%), +501 LOC (17%),
    PutState/GetState errado em 4/5 chaincodes. ACAO: SEMPRE usar
    ferramentas deterministicas para metricas quantitativas:
    - Funcoes Go: `grep -n '^func (s \*SmartContract)' *.go | wc -l`
    - LOC (sem testes): `cat *.go | grep -v _test.go | wc -l`
    - Chamadas de API: `grep -c 'PutState\|SetState' *.go`
    - Compilacao: `go build ./...`
    NUNCA confie em contagem manual para qualquer metrica numerica de codigo.
    Exemplo real (Jun 2026): documento do Projeto Glauco UDESC afirmava 53
    funcoes e ~3000 LOC; ferramentas revelaram 56 funcoes (+3: Name, Symbol,
    GetSubmittingClientIdentity) e 3501 LOC (+501). PutState/GetState estavam
    errados em 4 dos 5 chaincodes.
    [Fonte: Sessao 2026-06-11 — correcao de metricas chaincodes Projeto Glauco]
    JSONL/CSV linha por linha, uma única linha corrompida (JSON inválido,
    campo obrigatório ausente) crasha o load inteiro. ERRO: usar
    `json.loads(line)` sem try/except. ACAO: envolver cada parse de linha
    em try/except (JSONDecodeError, KeyError, ValueError) com skip + warning
    para stderr. Uma linha corrompida não deve invalidar todo o arquivo.
    [Fonte: Sessão 2026-05-28 — auditoria turbovec tools, bug #13-14]
    relatório de avaliação que referencia múltiplos arquivos fonte
    (ex: markdown.py + visualization.py) + fontes externas
    (WebFetch, literatura) + requerimentos do usuário (WhatsApp).
    Rodar verify_consistency.py contra UM único arquivo fonte retorna
    confidence < 50% — o que É ESPERADO, não uma falha.
    ERRO: tratar baixa confidence como sinal de alucinação e descartar
    o relatório. ACAO: (a) executar verify_consistency.py contra CADA
    fonte primária separadamente; (b) verificar manualmente claims que
    dependem de fontes externas (web, mensagens do usuário) — o script
    não pode verificá-las; (c) reportar o confidence combinado
    (média dos confidences por fonte) ou declarar explicitamente que
    claims externos foram verificados manualmente via Read.
    Para relatórios de avaliação que citam números de linha, o teste
    real é: os números de linha conferem com o fonte? — não se o
    relatório inteiro é um subconjunto de um único fonte.
    [Fonte: Sessão 2026-05-13 — avaliação relatórios clustering CAJ]

## Verification Checklist

- [ ] Fase 1 executada: arquivo fonte lido com Read, nao confiando em leitura anterior
- [ ] Fase 2 executada: claims atomicos extraidos e cada um verificado com Grep/Read
- [ ] Fase 3 executada: CHECKPOINT (Read do fonte AGORA) + verify_consistency.py antes do write
- [ ] APOS Edit: `python3 -c "compile(open(FILE).read(), ...)"` verifica sintaxe imediatamente
- [ ] Se o Edit adicionou funcao, verificar com `grep -n "def nome" FILE` que foi inserida
- [ ] Verificar que nao ha `# type: ignore` ou `# noqa` — usar type narrowing em vez de supressao
- [ ] Nao usar `python3 -c` com `sed -i` como workaround — corrompe strings/indentacao
- [ ] Fase 4 executada: arquivo gerado relido e claims conferidos
- [ ] Fase 4 executada: formatos validados (JSON/TOML/YAML parse com lib nativa)
- [ ] Fase 4 executada: busca de referencias obsoletas (grep por paths antigos)
- [ ] Context Compaction: se [CONTEXT COMPACTION] detectado, fontes foram relidos nesta janela
- [ ] Sub-agent verificador usado para tarefas complexas (>5 claims)
- [ ] Nenhum claim marcado como "obvio" sem verificacao
- [ ] Claims inferidos estao documentados como "derivado, nao extraido"
- [ ] Output JSON do script mostra confidence >= 0.95

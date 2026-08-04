# claude-vs-codex — Configuração operacional

Projeto de comparação entre agentes de código. As skills em `.claude/skills/` e os
MCPs em `.mcp.json` são o ferramental de trabalho. Este arquivo é o roteador:
qual ferramenta usar, quando, e o que fazer quando ela não está disponível.

## Estado da infraestrutura (verificado em 2026-07-23)

| MCP | Comando | Estado |
|---|---|---|
| `exa` | HTTP `mcp.exa.ai/mcp` | ⏸ aguarda aprovação |
| `parallel` | HTTP `search.parallel.ai/mcp` | ⏸ aguarda aprovação |
| `websearch` | `npx -y websearch-mcp` | ⏸ aprovação + **backend `localhost:3001` OFFLINE** |
| `filesystem` | `@modelcontextprotocol/server-filesystem /Users/gabriel/workspace` | ⏸ aguarda aprovação |
| `playwright` | `npx -y @playwright/mcp@latest` | ⏸ aguarda aprovação |
| `arxiv` | `uvx arxiv-mcp-server --storage-path ~/.arxiv-mcp-server/papers` | ⏸ aprovação (storage será criado no 1º uso) |
| `codebase-memory-mcp` | `~/.local/bin/codebase-memory-mcp` (v0.9.0, arm64) | ⏸ aprovação (binário OK) |

Aprovar rodando `claude` e aceitando os servidores do `.mcp.json`. Verificar com
`claude mcp list`.

**`mcp-servers.json.txt` é a config de origem (Linux, `/home/gus`) — não é lida por
nada. A config ativa é `.mcp.json`, já portada para macOS.** Não editar o `.txt`
esperando efeito.

Além desses, a sessão tem MCPs de conta já conectados: Figma, Notion, Gmail, Google
Drive/Calendar, Tally, chrome-devtools, claude-in-chrome.

## Roteamento de skills

Skills locais em `.claude/skills/`. Invocar via `Skill` **antes** de começar o
trabalho, não depois.

As 18 skills foram portadas do OpenCode/Hermes para o Claude Code em 2026-07-23.
Tradução aplicada:

| OpenCode/Hermes | Claude Code |
|---|---|
| `read_file` / `write_file` / `patch` | `Read` / `Write` / `Edit` |
| `search_files` | `Grep` (conteúdo) ou `Glob` (nomes) |
| `execute_code` / `terminal(...)` | `Bash` |
| `web_search` / `web_extract` | `WebSearch` / `WebFetch` |
| `delegate_task(goal=, context=, toolsets=)` | `Agent(description=, subagent_type=, prompt=)` |
| `browser_*` | `mcp__playwright__*` / chrome-devtools |
| `mcp_<server>_<tool>` | `mcp__<server>__<tool>` (duplo underscore) |
| `skill_view("x")` | `/x` via `Skill` |
| tool `memory` (`target: user`/`memory`) | arquivos em `~/.claude/projects/<proj>/memory/` |
| `todo` | `TaskCreate` / `TaskUpdate` |
| `send_message` | `PushNotification` |
| `cronjob` | `/schedule`, `/loop`, `ScheduleWakeup` |
| `AGENTS.md` | `CLAUDE.md` (ler ambos se existirem) |
| `.opencode/opencode.json` | `.mcp.json` + `.claude/settings.json` |

Onde uma capacidade do Hermes não tem equivalente (SOUL.md, `tool_use_enforcement`,
`compression.threshold`), a skill agora traz um bloco **Portabilidade** explicando
o que fazer no lugar. Não tente ler caminhos `~/.hermes/` ou
`~/.config/opencode/` — não existem aqui.

### Código
| Gatilho | Skill |
|---|---|
| Escrever/revisar/refatorar código em qualquer linguagem | `functional-coding-profile` |
| Código Python | `python-coding-conventions` (+ `functional-coding-profile`) |
| Navegar estrutura de repositório indexado | `codebase-memory-usage` |
| Bug com causa não óbvia | `systematic-debugging` |
| Antes de commit | `requesting-code-review` |
| Limpar código recém-alterado | `simplify-code` |
| Planejar implementação | `writing-plans` |
| Gerar arquivo derivado de outro arquivo | `anti-hallucination-file-ops` |
| Entrar em repositório novo | `project-context-analysis` |

### Pesquisa e escrita acadêmica
| Gatilho | Skill |
|---|---|
| Qualquer busca externa (web, arXiv, MCP de busca) | `research-methodology` — **obrigatória** |
| Revisão de literatura / SOTA | `academic-literature-review` → `literature-workflow` |
| Escrever paper ML (NeurIPS/ICML/ICLR) | `research-paper-writing` |
| Avaliar paper para publicação | `academic-peer-review` |
| Rodar ferramenta concorrente como baseline | `academic-baseline-validation` |
| **Antes de submeter qualquer resultado de pesquisa** | `integrity-verification` — gate bloqueante |

`arxiv` e `polymarket` são skills de consulta a API — usar quando o assunto aparecer.

## Roteamento de MCPs

**Busca web** — ordem de preferência:
1. `exa` (busca semântica, melhor para pesquisa técnica/acadêmica)
2. `parallel` (busca ampla)
3. `websearch` (só se o backend `localhost:3001` estiver de pé)
4. `WebSearch`/`WebFetch` nativos — fallback sempre disponível

Nunca fonte única: `research-methodology` exige cross-validation em 2+ fontes
independentes de alta autoridade.

**Papers** — `arxiv` MCP para busca/download; skill `arxiv` para a API direta.

**Navegação de código** — `codebase-memory-mcp` para queries estruturais
(call chains, blast radius, arquitetura, dependências transitivas). Grep/Read
para leitura linha-a-linha e busca exaustiva de texto. Arquitetura híbrida: o
grafo guarda estrutura, não source.

Indexar antes do primeiro uso num repo:
`index_repository(repo_path="...", mode="full")`.

**Arquivos** — ferramentas nativas (Read/Edit/Write/Grep/Glob) são a via padrão.
O MCP `filesystem` só serve para alcançar caminhos fora do diretório de trabalho
dentro de `/Users/gabriel/workspace`.

**Browser** — `playwright` para automação headless/testes; `chrome-devtools` para
debug de performance/rede/console; `claude-in-chrome` para dirigir o Chrome real
do usuário. Escolher um por tarefa, não misturar.

## Regras invioláveis

1. **Pesquisa antes de decisão técnica.** Pergunta obrigatória antes de responder:
   "preciso buscar informação atualizada para fundamentar isto?" Conhecimento
   interno não basta para escolhas de stack, versão ou API.
2. **Claims atômicos.** Decompor afirmações em statements verificáveis
   isoladamente antes de buscar, e citar fonte por statement.
3. **Checkpoint pré-write.** Ao gerar arquivo derivado de outro, reler a fonte
   imediatamente antes de escrever — sem confiar em contexto comprimido.
4. **`integrity-verification` é bloqueante** antes de entregar resultado de
   pesquisa. Não é opcional nem "se der tempo".
5. **Reportar o real.** Ferramenta indisponível, teste falhando ou etapa pulada
   se declaram explicitamente — nunca se contornam em silêncio.

## Sobreposição com comandos nativos

Três skills duplicam comandos que o Claude Code já traz. Preferir o nativo, salvo
pedido explícito do usuário:

- `simplify-code` → `/simplify`
- `requesting-code-review` (etapa do revisor) → `/code-review`, `/security-review`
- revisão de PR alheio → `/review`

As skills continuam úteis pelo protocolo que documentam (fail-closed, baseline de
testes, matriz SAFE/CAREFUL/RISKY) — use-as como checklist mesmo rodando o nativo.

## Gaps conhecidos

- Os `references/*.md` das skills **não foram adaptados** — só os 18 `SKILL.md`.
  Vários citam `/home/gus`, `~/.config/opencode/` e nomes de ferramenta antigos.
  São material de leitura (logs de sessão, notas de pesquisa), não instruções
  executáveis; ao lê-los, traduzir mentalmente pela tabela acima.
- `websearch-mcp` depende de um serviço HTTP local em `:3001` que não está
  rodando. Enquanto isso, tratar como indisponível.
- `scripts/verify_consistency.py` (skill `anti-hallucination-file-ops`) exige
  Python 3.12+. O `python3` do sistema é 3.9 e `uv run python` resolve para 3.11 —
  invocar sempre com `uv run --python 3.13`.
- Não há skill instalada para: conversão markdown→PDF (usar `pandoc` via `Bash`),
  OCR/PDF local (o `Read` nativo lê PDF), diagramas Excalidraw (usar Mermaid),
  busca em base de conhecimento local (usar `Grep`/`Glob`).

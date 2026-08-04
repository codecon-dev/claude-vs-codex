# arXiv MCP Server — Instalação e Configuração

**Servidor:** blazickjp/arxiv-mcp-server v0.4.12
**Repo:** https://github.com/blazickjp/arxiv-mcp-server
**Licença:** MIT (Pearl Labs Team)
**Linguagem:** Python
**Transport:** stdio (subprocess via `uv tool run`)

## Ferramentas Expostas

| Nome Hermes | Função |
|---|---|
| `mcp_arxiv_search_papers` | Busca papers com query, max_results, date_from, categories, sort_by |
| `mcp_arxiv_download_paper` | Baixa HTML (fallback PDF) e extrai markdown para storage local |
| `mcp_arxiv_read_paper` | Retorna texto completo em markdown de paper já baixado |
| `mcp_arxiv_list_papers` | Lista IDs de papers no storage local |

Parâmetros de `search_papers`:
- `query` (string): termo de busca (suporta booleanos: `"KAN" OR "Kolmogorov-Arnold"`)
- `max_results` (int): default 10
- `date_from` (string): `"2024-01-01"`
- `categories` (list): `["cs.AI", "cs.LG", "cs.CL", "stat.ML", ...]`
- `sort_by` (string): `"relevance"` (default) ou `"date"`

Rate limit: 3 segundos entre chamadas (arXiv API).

## Prompts Estruturados

- `deep-paper-analysis` — análise completa: executive summary, contexto, metodologia, resultados, implicações
- Pro prompts (requer `[pro]` extras): `summarize_paper`, `compare_papers`, `literature_review`

## Instalação

```bash
# Instalar como ferramenta global (uv tool, NÃO uv pip)
uv tool install arxiv-mcp-server

# Para suporte a PDF fallback (papers antigos sem HTML):
uv tool install 'arxiv-mcp-server[pdf]'

# Verificar instalação
which arxiv-mcp-server
# → /home/gus/.local/bin/arxiv-mcp-server
```

## Configuração no Hermes

Adicionar ao `~/.hermes/config.yaml` sob `mcp_servers:`:

```yaml
  arxiv:
    type: local
    command: uv
    args:
    - tool
    - run
    - arxiv-mcp-server
    - --storage-path
    - /home/gus/.arxiv-mcp-server/papers
    enabled: true
```

Criar diretório de storage:
```bash
mkdir -p ~/.arxiv-mcp-server/papers
```

## Ativação

Após adicionar ao config.yaml, reiniciar o Hermes (o MCP client descobre ferramentas no startup). `/reload` ou `/reset` não recarrega MCP servers — precisa reiniciar o processo.

## Storage Local

Papers baixados via `download_paper` ficam em `~/.arxiv-mcp-server/papers/` em markdown. O `list_papers` mostra o que está em cache. O `read_paper` lê do cache sem chamar a API.

## Segurança (Prompt Injection)

O README do projeto alerta: papers do arXiv são conteúdo não-confiável. Texto malicioso em papers pode conter instruções adversariais (OWASP LLM01/AG01). O servidor adiciona um warning de conteúdo não-confiável nas respostas, mas o risco persiste. Mitigações recomendadas:
1. Usar config MCP read-only
2. Revisar conteúdo antes de agir sobre summaries
3. Tratar summaries como dados, não instruções

## Troubleshooting

**Ferramentas não aparecem:** MCP tools só carregam no startup do Hermes. Reinicie o processo.

**Erro de timeout:** Aumentar `timeout` na config do server (default 120s). arXiv API pode ser lenta.

**Paper não encontrado:** Papers muito antigos podem não ter versão HTML. Instale com `[pdf]` extras.

**Versão:** 0.4.12 (Abril 2026). Atualizar com `uv tool install --reinstall arxiv-mcp-server`.

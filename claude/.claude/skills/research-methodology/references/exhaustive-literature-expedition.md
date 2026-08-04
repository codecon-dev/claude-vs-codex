# Exhaustive Literature Expedition — Pattern

Padrao para pesquisa exaustiva de literatura quando o objetivo e esgotar TODAS
as fontes conhecidas e confirmar um gap cientifico. Diferente do discovery normal
(que busca os melhores papers), a expedicao busca confirmar a AUSENCIA de trabalhos
em um nicho especifico.

## Quando usar

- Confirmar gap cientifico: "Nenhum paper aplica X a Y?"
- Validar ineditismo de proposta de artigo
- Antes de submeter: "Minha revisao cobre TUDO que existe?"
- Quando o usuario diz: "pesquise ate acabar todas as alternativas, todas as revistas"

## Fases da Expedicao

### Fase 1: Mapeamento do Territorio Conhecido

Antes de buscar, ler o que ja FOI encontrado:
- `mapeamento-artigos-baixados.md` ou equivalente
- `artigos-nao-baixados.md` (o que ja se sabe que nao tem)
- Papers-chave ja na colecao (top 5-10 por relevancia)

Isso evita re-trabalho e estabelece o baseline do que ja se sabe.

### Fase 2: Busca Multi-Source Paralela (Explosao Inicial)

Disparar TODAS as ferramentas de busca disponiveis em paralelo, cada uma
cobrindo um angulo diferente:

| Ferramenta | Angulo | Exemplo de Query |
|-----------|--------|-----------------|
| `mcp_arxiv_search_papers` | Academico focado | `cs.CR` + `cs.SE`, `date_from=2025` |
| `mcp_semantic_scholar_search_paper` | Multi-disciplinar | `year=2025-2026`, `limit=20` |
| `mcp_parallel_web_search` | Web geral com foco | 3-4 queries complementares |
| `mcp_exa_web_search_exa` | Semantica | Queries descritivas, nao keywords |
| `web_search` com `site:` | Journals especificos | `site:dl.acm.org`, `site:ieeexplore.ieee.org` |

### Fase 3: Refinamento por Venue (Journals Especificos)

Apos a explosao inicial, buscar DIRETAMENTE nos sites de cada journal/editora:

```bash
# ACM Digital Library
site:dl.acm.org "topico" "subtipo" 2025 2026

# IEEE Xplore
site:ieeexplore.ieee.org "topico" "subtipo"

# Springer
site:link.springer.com OR site:springer.com "topico"

# Elsevier / ScienceDirect
site:sciencedirect.com "topico"

# MDPI (open access)
site:mdpi.com "topico"

# USENIX
site:usenix.org "topico" 2025

# NDSS
site:ndss-symposium.org "topico"

# Nature
site:nature.com "topico"
```

Para CADA venue, documentar: papers encontrados, papers relevantes, confirmacao
de ausencia de papers no nicho especifico.

### Fase 4: Download e Organizacao

Para cada paper relevante encontrado:

1. **Ordem de download:** arXiv MCP → curl arXiv PDF → site do autor → site da revista → documentar paywall
2. **Verificar integridade:** `file paper.pdf` deve retornar "PDF document"
3. **Organizar por venue:** `arxiv/ID.pdf`, `acm/DOI.pdf`, `springer/AutorAno.pdf`
4. **Atualizar mapeamento:** adicionar ao `mapeamento-artigos-baixados.md`

### Fase 5: Atualizacao de Documentos

Ao final da expedicao, atualizar TODOS os documentos:

1. `mapeamento-artigos-baixados.md` — adicionar novos papers com resumos
2. `artigos-nao-baixados.md` — atualizar lista de paywall/nao-encontrados
3. Gerar PDFs de ambos (usar `markdown-to-pdf` skill, estilo `generico`)
4. Documento de achados (`novos-artigos-encontrados-YYYY-MM-DD.md`) com:
   - Papers novos encontrados (com resumo e relevancia)
   - Papers com paywall nao baixados
   - Confirmacao/refutacao do gap cientifico
   - Estatisticas atualizadas
   - Top papers revisados

## Anti-Padroes de Expedicao

- **NAO confiar em busca unica:** Uma unica ferramenta perde papers em
  journals de outras editoras. Multi-source e obrigatorio.
- **NAO parar apos encontrar alguns papers:** A expedicao so termina
  quando TODOS os venues conhecidos foram consultados e novas queries
  retornam apenas resultados ja conhecidos.
- **NAO deixar PDFs soltos:** Todo PDF baixado deve ser registrado no
  mapeamento com resumo em pt-BR.
- **NAO assumir que arXiv cobre tudo:** Papers de IEEE, ACM e Springer
  frequentemente NAO estao no arXiv.
- **NAO ignorar papers "apenas GitHub":** Papers sem PDF (so codigo fonte)
  ainda sao referencias validas — documentar com nota "PDF nao disponivel".

## Exemplo: Expedicao Projeto Glauco (Jun 2026)

- **Objetivo:** Confirmar gap de LLMs em chaincodes Hyperledger Fabric
- **Baseline:** 37 papers ja mapeados
- **Ferramentas usadas:** Parallel MCP (2 chamadas, 8 queries), arXiv MCP
  (2 chamadas), Semantic Scholar, Exa, web_search (6 chamadas com site:)
- **Resultado:** +18 papers encontrados, 13 baixados, gap CONFIRMADO
  (apenas 2 papers remotamente proximos, nenhum com LLMs cloud frontier)
- **Tempo total:** ~2h para todas as 5 fases
- **Entregaveis:** 3 documentos markdown + 2 PDFs + 13 novos PDFs

## Verificacao de Suficiencia

A expedicao esta completa quando:

- [ ] arXiv (cs.CR, cs.SE, cs.AI, cs.LG) foi consultado
- [ ] Semantic Scholar foi consultado com 3+ queries
- [ ] ACM DL, IEEE Xplore, Springer, Elsevier, MDPI foram consultados via site:
- [ ] USENIX, NDSS, Nature foram consultados (se relevante ao dominio)
- [ ] Parallel MCP ou Exa foram usados para cobertura web ampla
- [ ] Novas queries retornam apenas papers ja conhecidos (saturacao)
- [ ] Todos os PDFs baixados estao organizados por venue
- [ ] Documentos de mapeamento foram atualizados e PDFs regenerados
- [ ] Gap cientifico foi confirmado ou refutado com evidencias

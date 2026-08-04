# Metodologia de Campanha de Pesquisa Exaustiva Multi-Rodada

> Destilado de 3 expedições de pesquisa (4/jun/2026) para o projeto Glauco/UDESC.
> ~75 papers mapeados, ~63 baixados, ~30 venues consultados.

## Princípio

Quando o usuário pede pesquisa "até acabar todas as alternativas", NÃO parar após 1-2 rodadas. O padrão é:

1. Rodada 1: arXiv + Semantic Scholar + web_search amplo
2. Rodada 2: Conferências e journals NÃO cobertos na rodada 1
3. Rodada 3: Tópicos de nicho + grupos de pesquisa + adversarial

Cada rodada gera novos papers. A rodada N+1 é informada pelo que NÃO foi encontrado na rodada N.

## Template de Rodadas

### Rodada 1 — Cobertura Ampla
- arXiv (cs.CR, cs.SE, cs.AI, cs.LG)
- Semantic Scholar (se API disponível, senão fallback web_search)
- Web search: 3-5 queries com ângulos distintos
- Extração: ler abstracts, baixar PDFs candidatos
- **Objetivo:** Cobertura máxima, identificar gaps

### Rodada 2 — Venues Específicos
Conferências: CCS, ESEC/FSE, ASE, ISSTA, ESORICS, RAID, ACSAC, EuroS&P, AsiaCCS, FSE, MSR, ICST
Journals: TSE, TOSEM, TDSC, JSS, IST, EMSE, ASE Journal, SQJ, Computers & Security, Information Fusion
Editoras: ACM DL, IEEE Xplore, Springer, Elsevier/ScienceDirect, MDPI, USENIX, NDSS
- **Objetivo:** Encontrar papers que não estão no arXiv

### Rodada 3 — Nicho e Grupos
- Tópicos de nicho: adversarial attacks em VD, cross-language, ensemble, fuzzing com LLM, Fabric-specific
- Grupos de pesquisa: buscar por autores-chave (Olivieri/Venezia, Pearce/NYU, Barr/UCL, Le/Iowa, Chen/UMD, Ray/Columbia)
- Repositórios: Awesome-LLMs-for-Vulnerability-Detection (GitHub), LLM-vuln-research-explorer
- **Objetivo:** Saturation — garantir que nada relevante escapou

## Armadilhas

1. **Queries amplas com "LLM" no arXiv:** O arXiv está inundado. Sempre filtrar por categoria (cs.CR, cs.SE). Usar `ti:` (title-only) para reduzir falsos positivos.

2. **arXiv rate limiting (HTTP 429):** Block persiste por ~60s. Fallback: `web_search` com prefixo `site:arxiv.org`. Não re-tentar imediatamente.

3. **Semantic Scholar rate limiting:** Mesmo tratamento. API key opcional para limites maiores.

4. **Assumir que 1-2 rodadas bastam:** Se o usuário pediu "até acabar", o padrão são 3+ rodadas. A rodada 3 encontra papers que as rodadas 1-2 perderam.

5. **Não verificar o Awesome-LLMs-for-Vulnerability-Detection:** Índice comunitário curado com 87+ papers. Referência rápida para verificar completude.

## Organização de PDFs

Após download, organizar por venue:
```
pdfs/
  arxiv/     — arXiv preprints
  acm/       — ACM DL papers
  ieee/      — IEEE Xplore papers  
  springer/  — Springer papers
  usenix/    — USENIX papers
  ndss/      — NDSS papers
  icse/      — ICSE papers
  nature-sr/ — Nature Scientific Reports
  ebsco/     — EBSCO papers
```

Documentos de mapeamento em Markdown + PDF:
- `mapeamento-artigos-baixados.md` — Catálogo completo com resumos pt-BR
- `artigos-nao-baixados.md` — Papers com paywall e motivos

## Sessão de Referência

Sessão 2026-06-04 (projeto Glauco/UDESC):
- 3 rodadas, ~75 papers mapeados, ~63 PDFs baixados
- Gap científico confirmado: apenas 2 papers aplicam ML/transformers a chaincodes Fabric
- NENHUM aplica LLMs frontier a este domínio
- 30+ venues consultados, saturação atingida na rodada 3

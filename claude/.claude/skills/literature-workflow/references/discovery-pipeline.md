# Literature Discovery — Pipeline de Descoberta de Literatura

Pipeline sistematico para descobrir papers academicos relevantes a partir
de uma pergunta de pesquisa. Usa Semantic Scholar MCP (200M+ papers,
citacoes, BibTeX) e arXiv MCP (download full-text) como fontes primarias.

## Quando usar

- Inicio de um novo artigo: "Preciso encontrar papers sobre X"
- Expansao de revisao de literatura: "Quais papers relevantes eu nao
  encontrei ainda?"
- Validacao de cobertura: "Minha revisao cobre todos os trabalhos
  importantes?"

## Dois Modos de Operacao

Esta skill opera em dois modos, dependendo da clareza da pergunta de
pesquisa do usuario. Inspirado no mode spectrum do ARS (fidelity ↔
balanced ↔ originality).

### Modo Full (default) — Passos 1 a 6

**Ativar quando:** O usuario tem uma pergunta de pesquisa CLARA e
delimitada. Ex: "Encontre papers sobre LLMs como geradores de heuristicas
para VRP."

**Fluxo:** Executa os 6 passos completos: formulacao de queries → busca
paralela → deduplicacao e scoring → snowballing → exportacao .bib →
relatorio. Template-heavy, alta fidelidade.

### Modo Socratico (guided)

**Ativar quando:** O usuario NAO tem pergunta de pesquisa clara. Sinais:
- Topico vago: "Quero pesquisar sobre IA e educacao"
- Duvida sobre foco: "Nao sei bem por onde comecar"
- Exploração inicial: "Me ajuda a entender o que existe sobre X"
- Frases como: "guia minha pesquisa", "me ajuda a pensar", "explora o topico"

**Regra de segurança:** Intencao ambigua → escolher Socratico (mais
seguro; usuario pode trocar para Full depois).

**Fluxo:** 5 camadas de questionamento Socratico adaptadas do ARS
`socratic_mentor_agent` (v2.8), template-light, foco em exploração.

## Modo Socratico — 5 Camadas

> **Filosofia:** "Nao existe pergunta de pesquisa errada. Existe pergunta
> que ainda nao foi refinada o suficiente para ser respondida com
> evidencias." — adaptado de ARS v2.8.

### Camada 1: Clarificacao do Topico

**Objetivo:** Transformar interesse vago em pergunta delimitada.

**Perguntas-guia:**
1. "Qual o dominio especifico? (ex: 'IA na educacao' → 'LLMs na avaliacao
   de redacoes' ou 'sistemas de tutoria inteligente'?)"
2. "Qual o recorte temporal? (ultimos 2 anos? 5 anos? classico?)"
3. "Ha uma tecnologia ou metodo especifico que te interessa?"

**Acao:** Gerar 2-3 formulacoes alternativas da pergunta de pesquisa e
pedir que o usuario escolha ou refine.

**Checkpoint:** Usuario deve confirmar uma pergunta antes de avancar para
a Camada 2. Se ainda vago, iterar (max 3 rodadas).

---

### Camada 2: Desafio de Suposicoes

**Objetivo:** Identificar e questionar premissas nao declaradas. Inspirado
no `devils_advocate_agent` do ARS.

**Perguntas-guia:**
1. "Que suposicoes voce esta fazendo sobre esse topico? (ex: 'LLMs sao
   melhores que metodos tradicionais para X')"
2. "Se essa suposicao estiver errada, a pergunta ainda faz sentido?"
3. "Existe um angulo contra-intuitivo que valeria a pena explorar?"

**Acao:** Para cada suposicao identificada, gerar uma contra-query (ex:
"limitations of LLMs for [topico]") que sera usada na Camada 3.

---

### Camada 3: Grounding na Literatura (Busca Leve)

**Objetivo:** Fazer uma busca exploratoria RAPIDA (max 3 papers) para
ancorar a discussao em evidencias reais, evitando frame-lock prematuro.

**Procedimento:**
1. Gerar 2 queries a partir da pergunta refinada na Camada 1 + contra-query
   da Camada 2
2. Buscar no Semantic Scholar com `limit=5` (leve, rapida)
3. Ler abstracts dos top 3
4. Apresentar ao usuario: "Estes papers sugerem que o estado da arte em X
   e [tendencia]. Isso alinha com o que voce esperava?"

**Importante:** NAO fazer snowballing nem busca exaustiva nesta camada.
O objetivo e informar a discussao, nao esgotar a literatura.

---

### Camada 4: Refinamento Metodologico

**Objetivo:** Ajudar o usuario a decidir COMO abordar a pergunta.

**Perguntas-guia:**
1. "Que tipo de contribuicao voce imagina? (survey, metodo novo, estudo
   comparativo, taxonomia, ensaio teorico?)"
2. "Existem papers recentes (2025-2026) que fizeram algo similar? Se sim,
   qual o gap que eles deixaram?"
3. "Que bases de dados / fontes voce usaria para responder essa pergunta?"

**Acao:** Se o usuario ja tem uma abordagem, fazer busca focada no GAP
(debunking query: "limitations of [metodo similar]").

---

### Camada 5: Sintese e Plano de Busca

**Objetivo:** Produzir uma pergunta de pesquisa FINAL, um plano de busca
e depois DISPARAR o Modo Full.

**Entregaveis:**
1. **Pergunta de pesquisa refinada:** 1-2 frases, com escopo claro
2. **Angulos de busca:** 3-5 formulacoes para o Modo Full
3. **Criterios de inclusao/exclusao:** O que entra e o que fica de fora
4. **Metrica de suficiencia:** "Quando saberei que encontrei o suficiente?"

**Apos confirmacao do usuario**, executar automaticamente o Modo Full
(Passos 1-6).

```
═══════════════════════════════════════════════════════
  SINTESE SOCRATICA — Plano de Pesquisa
  Topico original: "[topico vago]"
  Pergunta refinada: "[pergunta final]"
  Tipo de artigo: [survey / metodo novo / comparativo / ...]
═══════════════════════════════════════════════════════

Angulos de busca:
  1. [query 1]
  2. [query 2]
  3. [query 3 — contra-evidencia]
  4. [query 4 — HyDE]
  5. [query 5 — angulo complementar]

Criterios de inclusao:
  - Temporal: [2022-2026]
  - Venues: [lista ou "todos"]
  - Tipo: [artigos / preprints / ambos]

Metrica de suficiencia: [ex: "20+ papers com score >= 5"]

⟳ Executando Modo Full automaticamente...
```

### Regras do Modo Socratico

- **NAO avance sem confirmacao:** Cada camada so avanca apos o usuario
  confirmar. Excecao: se o usuario disser "avanca tudo" ou "modo rapido",
  pular confirmacoes intermediarias mas manter checkpoint na Camada 1.
- **NAO force uma pergunta:** Se o usuario quiser continuar explorando,
  ofereca iterar na mesma camada com novos angulos.
- **Maximo de iteracoes por camada:** 3. Apos isso, resuma o que foi
  discutido e sugira prosseguir.
- **Modo Full e sempre o destino:** O Socratico e um preambulo; a entrega
  final e SEMPRE o resultado do Modo Full (relatorio + .bib).
- **Registre o historial:** Ao final, inclua no relatorio uma secao
  "Percurso Socratico" resumindo as decisoes tomadas em cada camada.

## Principios

1. **Busca paralela diversificada:** Nunca confie em uma unica query.
   Reformule o topico em 3-5 variantes semanticas (veja Protocolo 3
   do `research-methodology`).
2. **Snowballing obrigatorio:** Os papers mais relevantes frequentemente
   NAO aparecem na busca por keywords, mas sao descobertos seguindo
   citacoes.
3. **Scoring objetivo:** Cada paper recebe um score baseado em
   relevancia, atualidade, autoridade e citacoes.
4. **Exportacao rastreavel:** Toda referencia gerada inclui a fonte
   (query ou snowball) para auditabilidade.

## Passo 1: Formulacao de Queries

A partir da pergunta de pesquisa, gere 3-5 queries complementares:

```
Pergunta: "LLMs como geradores de heuristicas para otimizacao combinatoria"

Query 1 (termos primarios):
  "large language models" "combinatorial optimization" heuristics

Query 2 (angulo metodologico):
  "LLM" "neural combinatorial optimization" "evolutionary algorithm"

Query 3 (angulo de aplicacao):
  "language model" "vehicle routing" OR "TSP" heuristic generation

Query 4 (debunking / contra-evidencia):
  "limitations of LLMs" "optimization" "heuristic search"

Query 5 (HyDE — documento hipotetico ideal):
  "generating heuristics with large language models for routing problems"
```

Use ingles SEMPRE. Adicione filtros de ano (`year="2022-2026"`) e
limite de resultados (`limit=15`) em cada query.

## Passo 2: Busca Paralela

Execute TODAS as queries simultaneamente no Semantic Scholar:

```python
# Use mcp_semantic_scholar_search_paper para cada query
for query in [q1, q2, q3, q4, q5]:
    search_paper(query=query, year="2022-2026", limit=15,
                 fields=["title", "year", "authors", "abstract",
                         "citationCount", "externalIds"])
```

Para cada resultado, colete: titulo, autores, ano, abstract, citationCount,
DOI/arXiv ID.

Se o topico for muito academico (papers exclusivamente no arXiv), complemente
com `mcp_arxiv_search_papers` usando as mesmas queries com filtro de categoria
(ex: `cs.AI`, `cs.LG`, `math.OC`).

## Passo 3: Deduplicacao e Scoring

Junte todos os resultados das queries paralelas e:

### 3.1 Deduplicacao

Remova duplicatas (mesmo DOI, mesmo arXiv ID, ou titulos com similaridade
> 90%). Mantenha a entrada com mais metadados.

### 3.2 Scoring (0-10)

| Criterio | Peso | Como avaliar |
|----------|------|-------------|
| Relevancia do titulo/abstract | 35% | Quantos termos da pergunta aparecem? |
| Atualidade | 25% | 2026=10, 2025=8, 2024=6, 2023=4, 2022=2 |
| Citacoes | 20% | 100+=10, 50+=8, 10+=5, <10=2 |
| Venue | 20% | Top conf (NeurIPS, ICML, ICLR, Nature)=10, arXiv=5 |

Score >= 7: Alta prioridade (leia completo)
Score 5-6: Media prioridade (leia abstract, decida)
Score < 5: Baixa prioridade (descarte ou arquive)

## Passo 4: Snowballing

A partir dos top-3 papers (maior score), execute snowballing:

### 4.1 Backward (quem este paper cita?)

```python
get_paper(paper_id="DOI:...", fields=["references", "references.title",
    "references.year", "references.citationCount"])
```

Isso revela a base teorica do paper. Papers muito citados nas referencias
de multiplos papers sao candidatos a "fundacao" da area.

### 4.2 Forward (quem cita este paper?)

```python
get_paper(paper_id="DOI:...", fields=["citations", "citations.title",
    "citations.year", "citations.isInfluential"])
```

Isso revela trabalhos posteriores que construiram sobre o paper. Filtre
por `isInfluential=true` para encontrar os trabalhos mais impactantes
que citam este paper.

### 4.3 Integracao

Adicione os papers descobertos por snowballing ao conjunto, re-score,
e repita o snowballing para os novos top papers (max 2 iteracoes para
evitar explosao combinatoria).

## Passo 5: Exportacao .bib

Para cada paper com score >= 5, gere a entrada `.bib`:

```python
get_citation(paper_id="DOI:...", format="bibtex")
```

Organize as entradas no arquivo `.bib` agrupadas por tema/subtema.
Adicione um comentario `% score: N, source: query-X ou snowball-Y`
para rastreabilidade.

### Template de saida .bib

```bibtex
% ── LLMs para Otimizacao Combinatoria ─────────────────────────────
% score: 9, source: query-1 (termos primarios)

@article{hottung2025vrpagent,
  title={VRP Agent: Large Language Models as Heuristic Generators
         for Vehicle Routing},
  author={Hottung, Andr{\'e} and ...},
  ...
}
```

## Passo 6: Relatorio de Descoberta

Gere um resumo estruturado para o usuario:

```
RELATORIO DE DESCOBERTA — "LLMs para Heuristicas de Otimizacao"
==============================================================

Queries executadas: 5
Papers encontrados (total): 47
Apos deduplicacao: 38
Apos scoring >= 5: 22
Snowballing adicionou: 8
Total final: 30 papers

Top 5 por score:
 1. [9] Hottung et al. (2025) — VRPAgent: LLMs for VRP
 2. [9] Ye et al. (2024) — ReEvo: LLMs as Hyper-Heuristics (NeurIPS)
 3. [8] Romera-Paredes et al. (2024) — FunSearch (Nature)
 4. [8] Liu et al. (2023) — Heuristics for CO: Survey
 5. [7] Da Ros et al. (2026) — Large Neighborhood Search for Routing

Cobertura temporal: 2022-2026
Principais venues: NeurIPS (4), arXiv (8), Nature (1), ICLR (2)
Entradas .bib geradas: 22 em referencias.bib
```

## Pitfalls

- **NAO confie apenas na busca por keywords:** O paper mais importante
  pode usar terminologia diferente da sua query. Snowballing resolve isso.
- **NAO ignore papers com poucas citacoes se forem muito recentes:**
  Um paper de 2026 com 2 citacoes pode ser o estado da arte.
- **NAO exagere no snowballing:** 2 iteracoes sao suficientes. Alem
  disso, o grafo de citacoes explode e o sinal se dilui.
- **Verifique o venue real:** Semantic Scholar pode listar "arXiv" como
  venue mesmo para papers ja aceitos em conferencias. Confira no site
  oficial (use `web_search` com o titulo exato).
- **TLDR != abstract:** O TLDR do Semantic Scholar e gerado por IA.
  Sempre leia o abstract real antes de decidir incluir um paper.
- **NAO limite a busca a Semantic Scholar + arXiv:** Para pesquisa
  exaustiva, adicione Parallel MCP (`mcp_parallel_web_search` +
  `mcp_parallel_web_fetch`), Exa (`mcp_exa_web_search_exa`), e
  `web_search` com prefixos `site:dl.acm.org`, `site:ieeexplore.ieee.org`,
  `site:springer.com`, `site:sciencedirect.com`, `site:mdpi.com`,
  `site:usenix.org`, `site:ndss-symposium.org`. Queries amplas no arXiv
  sofrem contaminacao por papers irrelevantes de LLM -- prefira categorias
  focadas (`cs.CR`, `cs.SE`) ou `ti:` (title-only).
- **Organize PDFs baixados por venue de origem:** Use subpastas `arxiv/`,
  `acm/`, `springer/`, `ieee/`, `ndss/`, `usenix/`, `nature-sr/`.
  Nomenclatura: `arxiv/ID.pdf` para arXiv, `AutorAno_Venue.pdf` para
  outros. O ecossistema de skills do projeto referencia pastas por venue
  (`mapeamento-artigos-baixados.md` espera essa organizacao).

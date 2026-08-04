# Literature Mapping Update Workflow

Workflow para atualizar documentos de mapeamento de literatura (`mapeamento-artigos-baixados.md`)
quando novos PDFs são adicionados a um diretório de projeto de pesquisa.

## Trigger

- Usuário adicionou novos PDFs à pasta do projeto e pede para "atualizar os markdown"
- Professor/orientador pergunta "já estão no md os novos arquivos?"
- Nova rodada de downloads foi concluída e os PDFs precisam ser catalogados

## Fase 1: Cross-Reference Filesystem vs Mapeamento

### 1.1 Listar PDFs no disco

NUNCA use `search_files` com `target='files'` para listar muitos PDFs — o output
pode causar `JSONDecodeError` quando há 50+ resultados. Use `find`:

```bash
find /caminho/pdfs -name "*.pdf" -not -name "artigos-nao-baixados*" -not -name "mapeamento-artigos*" | sort
```

### 1.2 Extrair paths do mapeamento existente

Leia o arquivo de mapeamento e extraia todos os paths de arquivo referenciados
com regex: `` `([^`]+\.pdf)` ``

### 1.3 Cruzar listas

Para cada PDF no disco, verificar se aparece no mapeamento. Tentar match exato
do path relativo. Se nomes de arquivo diferem (ex: `arxiv/2312.12575v3-1.pdf` vs
`ieee-sp/Ullah2024_LLMs_Cannot_Reliably_Identify.pdf`), verificar se o mesmo
paper já está referenciado com outro nome de arquivo.

## Fase 2: Batch Fetch Metadata

### 2.1 arXiv papers (IDs no formato XXXX.XXXXX)

Usar a API do arXiv em batch (até ~15 IDs por chamada):

```
https://export.arxiv.org/api/query?id_list=ID1,ID2,...&max_results=20
```

**SEMPRE use HTTPS**. HTTP retorna 301 redirect e resposta vazia.

Parse do XML: `<title>`, `<name>` (autores), `<published>` (ano),
`<summary>` (abstract), `<category term="...">` (categoria).

### 2.2 ACM papers (DOI: 10.1145/XXXX)

Arquivos ACM usam naming inconsistente:
- `3691620.3695013.pdf` → DOI: `10.1145/3691620.3695013`
- `t3795692.pdf` → DOI: `10.1145/3795692` (remover prefixo `t`)
- `t3576915.3624366.pdf` → DOI: `10.1145/3576915.3624366`

Usar `mcp_semantic_scholar_get_paper` com `paper_id="DOI:10.1145/XXXX"` e
`fields="title,year,authors,abstract,venue,externalIds"`.

### 2.3 Identificar duplicatas

Verificar `externalIds.ArXiv` nos resultados do Semantic Scholar. Se o arXiv ID
já está no mapeamento, marcar o paper ACM como duplicata e pular.

## Fase 3: Atualizar Documentos Markdown

### 3.1 Estrutura de entrada

Cada paper catalogado segue o formato:
```markdown
### X.Y Autores (Ano) — Título Abreviado

- **Autores:** Nome1, Nome2, Nome3
- **Ano:** YYYY
- **Veículo:** Nome da Conferência/Periódico
- **DOI:** 10.XXXX/XXXX
- **Arquivo:** `pasta/arquivo.pdf`

**Resumo (pt-BR)**

Resumo de 3-5 linhas em português com as principais contribuições e resultados.

**Relevância:** Uma frase conectando o paper ao projeto.
```

### 3.2 Usar patch para inserções grandes

Para adicionar múltiplas entradas de uma vez, use `patch` com `old_string`
apontando para o marcador de seção existente (ex: `## Resumo Estatístico`)
e `new_string` contendo as novas categorias + estatísticas atualizadas.

### 3.3 Atualizar estatísticas

- Atualizar cabeçalho (total de artigos, categorias, data)
- Atualizar tabela de resumo estatístico
- Atualizar contagem de PDFs baixados
- Adicionar entrada no histórico de atualizações

## Fase 4: Verificação Inicial

- [ ] Nenhum PDF no disco ficou sem catalogar (exceto os explicitamente excluídos)
- [ ] Papers duplicados foram identificados e marcados
- [ ] Estatísticas batem (soma das categorias = total)
- [ ] Datas de atualização estão corretas
- [ ] Arquivos de mapeamento e não-baixados foram ambos atualizados

## Fase 5: Post-Update Cross-File Audit (OBRIGATÓRIO)

Após a atualização, executar auditoria completa de consistência entre os arquivos.

### 5.1 Recontar entradas reais vs tabela

Para CADA categoria, contar o número REAL de entradas (seções `### X.Y`) e
comparar com o número na tabela de estatísticas. Discrepâncias comuns:
- Entradas duplicadas ou fantasmas inflando a contagem (ex: seção 2.2
  declarada como \"mesmo paper que 2.1\" mas contada separadamente)
- Notas de rodapé incorretas (ex: \"Categoria 1 aumentou +1\" quando o
  paper está em outra categoria)
- Entradas faltantes (ex: tabela diz 26 mas só existem 15 seções)

### 5.2 Verificar consistência cross-file

Os dois arquivos de mapeamento DEVEM concordar:
- `mapeamento-artigos-baixados.md`: total de artigos mapeados
- `artigos-nao-baixados.md`: total de referências mapeadas, PDFs baixados
- Fórmula: mapeados + não-baixados = referências totais
- Se um arquivo diz ~102 e o outro ~90, há inconsistência

### 5.3 Verificar artigos não-baixados por duplicatas

Para cada artigo listado como \"não baixado\" (paywall), verificar se uma
versão preprint (arXiv) já existe no mapeamento. Se existir, adicionar
nota: \"Versão preprint disponível em arXiv:XXXX (já baixada, entrada X.Y)\".

### 5.4 Verificar entradas duplicadas entre categorias

Papers sobre Fabric podem aparecer em múltiplas categorias (Cat 1: Fabric
específico, Cat 10: ACM). Confirmar que a tabela de estatísticas reflete
a categoria onde o paper está listado, não onde \"deveria\" estar.

### 5.5 Renumerar após remoção de entradas

Quando uma entrada é removida ou fundida (ex: 2.2 removida por ser duplicata
de 2.1), TODAS as entradas subsequentes daquela categoria precisam ser
renumeradas. Use `patch` sequencial para cada `### X.Y` afetado.

### 5.6 Atualizar cabeçalho, rodapé e histórico

Após todas as correções:
- Atualizar cabeçalho (total de artigos, categorias)
- Atualizar rodapé (datas, menção à auditoria)
- Atualizar histórico de atualizações com contagens corretas
- Atualizar `artigos-nao-baixados.md` com as mesmas contagens

### Checklist de Auditoria Final
- [ ] Cada categoria: contagem real = contagem na tabela
- [ ] Soma das categorias = total declarado
- [ ] Total mapeados + não-baixados = referências totais (consistente nos 2 arquivos)
- [ ] Nenhuma entrada \"fantasma\" inflando contagem
- [ ] Notas de rodapé correspondem à realidade
- [ ] Papers com preprint arXiv disponível estão sinalizados
- [ ] Numeração de entradas é sequencial (sem gaps)
- [ ] Cabeçalho, rodapé e histórico estão atualizados

## Anti-Padrões

1. **Usar search_files para listar PDFs** — quebra com JSON quando há muitos arquivos
2. **Esquecer o `-L` no curl da API arXiv** — HTTP retorna 301, resposta vazia
3. **Assumir formato de nome de arquivo ACM** — prefixo `t` precisa ser removido
4. **Não verificar duplicatas arXiv vs ACM** — mesmo paper pode existir nas duas fontes
5. **Usar write_file em vez de patch** — write_file requer reler o arquivo inteiro (problema com arquivos >50KB já paginados)
6. **Confiar nas contagens da tabela sem recontar** — a tabela de estatísticas frequentemente tem números herdados de versões anteriores que não batem com a realidade. SEMPRE contar as entradas reais (`### X.Y`) e comparar com a tabela.
7. **Atualizar só um arquivo e esquecer o outro** — `mapeamento-artigos-baixados.md` e `artigos-nao-baixados.md` precisam ter contagens consistentes. Atualizar um sem o outro cria discrepância.
8. **Assumir que categorias temáticas são mutuamente exclusivas** — um paper sobre Fabric pode estar na Cat 10 (ACM) mesmo sendo relevante para Cat 1 (Fabric). A nota de rodapé precisa refletir onde o paper ESTÁ, não onde \"deveria\" estar.
9. **Não verificar se papers "não-baixados" têm preprint disponível** — papers listados como paywall podem ter versão arXiv já baixada. Verificar cada um contra o mapeamento.
10. **Auditoria de uma passada só** — uma única passada NÃO é suficiente. A primeira passada pega erros de contagem; a segunda pega erros de categorização; a terceira pega erros de granularidade fina que as anteriores não viram. Cada rodada revela problemas que a rodada anterior não conseguia ver porque o contexto estava poluído por erros mais óbvios.
11. **Mover paper sem planejar renumeração** — cada movimento de paper entre categorias dispara uma cascata de renumeração. Remover 1 entrada do meio de uma categoria com N entradas requer N-posição patches de renumeração. Calcule o custo ANTES de decidir mover.
12. **Manter nota de rodapé obsoleta** — após fundir entradas duplicadas ou renumerar, notas como "(2.2 é duplicata de 2.1)" ficam incorretas. Após qualquer mudança estrutural, revise TODAS as notas de rodapé e referências cruzadas.
13. **Categorizar por proximidade superficial** — um paper com "blockchain" ou "smart contract" no título não necessariamente pertence à categoria blockchain. Verificar o conteúdo real: um paper que descobriu CVE real em código geral é método de detecção geral, não blockchain.

## Fase 6: Multi-Round Audit Protocol (OBRIGATÓRIO)

Uma ÚNICA passada de auditoria NÃO é suficiente. São necessárias MÚLTIPLAS rodadas
com focos diferentes. Tentar fazer tudo em uma rodada produz auditoria superficial.

### Round 1 — Structural & Counting (Contagens e Estrutura)

Foco: números batem? Entradas existem? Duplicatas?

- Contar entradas reais (`### X.Y`) por categoria e comparar com tabela
- Identificar entradas duplicadas (mesmo paper com títulos diferentes)
- Verificar notas de rodapé (ex: "Categoria 1 aumentou +1" quando paper está em outra)
- Corrigir totais e renumerações básicas
- **PITFALL**: Confiar na tabela sem recontar — a tabela frequentemente tem números herdados

### Round 2 — Semantic Categorization (Categorização Semântica)

Foco: papers estão nas categorias CORRETAS?

- Para CADA paper, verificar se a categoria reflete o conteúdo REAL do paper
- Papers sobre reprodutibilidade de LLMs (ex: Numerical Nondeterminism) NÃO pertencem
  a "LLM + Detecção de Vulnerabilidade" — pertencem a "Reprodutibilidade"
- Papers sem resumo (apenas "Relevância") devem ser preenchidos
- Notas e referências obsoletas (ex: "(2.2 é duplicata de 2.1)" após renumeração)
  devem ser atualizadas
- **PITFALL**: Assumir que a categoria original está correta — categorias são
  frequentemente atribuídas por proximidade temática superficial, não por
  análise do conteúdo real do paper

### Round 3 — Fine-Grain Recategorization (Recategorização Fina)

Foco: o que a Rodada 2 não pegou?

- Papers em "Benchmarks" que são na verdade métodos de detecção → mover para
  categoria de método
- Papers em "Blockchain/Contexto Amplo" que são métodos gerais de detecção
  (não específicos de blockchain) → mover para categoria de detecção geral
- Cada movimento requer: remover da categoria origem, renumerar entradas
  subsequentes, adicionar na categoria destino, atualizar estatísticas
- **PITFALL**: Subestimar o custo de renumeração — remover UMA entrada do meio
  de uma categoria com 12 entradas requer 6+ patches só de renumeração

### Verificação Programática (entre rodadas)

Após CADA rodada, verificar contagens com script:

```bash
python3 -c "
import re
with open('mapeamento-artigos-baixados.md') as f:
    content = f.read()
cats = re.findall(r'^## (Categoria \d+:.*)$', content, re.MULTILINE)
sections = re.split(r'^## Categoria \d+:', content, flags=re.MULTILINE)[1:]
for cat, section in zip(cats, sections):
    entries = re.findall(r'^### \d+\.\d+ ', section, re.MULTILINE)
    print(f'{cat}: {len(entries)} artigos')
total = len(re.findall(r'^### \d+\.\d+ ', content, re.MULTILINE))
print(f'Total: {total}')
"
```

Este script confirma programaticamente que a soma das categorias = total declarado.
NUNCA confie em contagem manual após múltiplos patches.

### Checklist Pós-Recategorização

- [ ] Nota de rodapé da tabela reflete TODAS as realocações feitas
- [ ] Rodapé do documento menciona as rodadas de auditoria
- [ ] Cabeçalho reflete contagem final correta
- [ ] Nenhum "### X.Y" ficou com numeração errada na categoria afetada
- [ ] `artigos-nao-baixados.md` foi atualizado com as mesmas contagens
- [ ] Verificação programática confirma total = soma das categorias

---

## Sessões de Referência

- **2026-06-08 (inicial):** Projeto Glauco UDESC — 28 papers catalogados (14 ACM + 14 arXiv), mapeamento expandido de 67 → 83 artigos (após auditoria), arquivo de 58KB → 81KB. Contagem inicial errada de 95 foi corrigida na auditoria.
- **2026-06-08 (Rodada 1 — contagens):** Tabela dizia 95 mas real era 83 (Cat 9: 26→15, Cat 1: 6→5, Cat 2: 13→12); entrada 2.2 era duplicata de 2.1 e foi fundida; nota sobre Barger estava incorreta; ~102 referências era inconsistente com ~90. Foram necessários 15 patches de correção + 12 de renumeração.
- **2026-06-08 (Rodada 2 — categorização semântica):** 2.6 (Numerical Nondeterminism) movido para Cat 8 por ser sobre reprodutibilidade, não detecção de vulnerabilidades. Entrada 1.4 estava sem Resumo — preenchida. Nota obsoleta sobre duplicata corrigida.
- **2026-06-08 (Rodada 3 — recategorização fina):** 4.6 (Tailored Prompts) movido para Cat 3 — é método de detecção SC, não benchmark. 7.2 (VulInstruct) movido para Cat 2 — é método geral de detecção (descobriu CVE real), não específico de blockchain. Total manteve-se em 83. Verificação programática confirmou 5+12+6+6+5+2+1+3+15+14+14=83.

# Deep Investigation Report — Metodologia

**Baseado na sessão de pesquisa sobre o Claude Code leak (Jun 2026)**
**25+ fontes consultadas, 17 seções, 24 referências, 42KB markdown, 141KB PDF**

## Quando Usar Este Padrão

- Usuário pede "pesquise a fundo", "descubra todos os mecanismos",
  "investigue", "estude de acordo com o estado da arte", "pesquisa
  multi-camadas"
- O tópico é técnico e tem múltiplas dimensões (arquitetura, segurança,
  implementação, comparações)
- O usuário quer um documento auditável, referenciado, não um resumo
- O output final deve ser um PDF salvo em `docs/`

## Estratégia de Busca Paralela (Fase 1)

A chave para cobertura máxima: **disparar 4-6 buscas independentes em paralelo**
no PRIMEIRO turno, cada uma com uma variação diferente da query.

### Padrão de Queries para Cobertura Máxima

```
Batch 1 (turno inicial, todas em paralelo):
  Query A: Termo principal + "architecture" + "mechanisms" + "techniques"
  Query B: Termo principal + "reverse engineering" + "source code"
  Query C: Repositório específico + "github" + implementação alternativa
  Query D: Paper acadêmico + "arxiv" + análise técnica
  Query E: "how it works" + "internals" + termo principal
  Query F: Termo principal + "security" + "leak" (se aplicável)
```

Para cada resultado promissor, web_smart_read com max_tokens=8192 para
capturar o máximo de detalhe já na primeira leitura.

### Fontes Típicas por Tipo

| Tipo de Fonte | Ferramenta | Prioridade |
|---|---|---|
| Artigos/Análises | web_search + web_smart_read | Alta |
| Papers acadêmicos | mcp_arxiv_search_papers + mcp_arxiv_download_paper | Alta |
| Repositórios GitHub | web_search + web_smart_read | Alta |
| Documentação oficial | web_smart_read | Média |
| Gists técnicos | web_smart_read | Média |
| LinkedIn/X threads | web_smart_read (se disponível) | Baixa |

## Estratégia de Leitura Multi-Camada (Fase 2)

### Três Níveis de Profundidade

**Nível 1 — Overview:** web_smart_read com max_tokens=8192 para capturar
o escopo da fonte. Extrair: título, autor, data, claims principais,
estrutura do conteúdo.

**Nível 2 — Detalhamento:** web_read_section ou web_smart_read com
query_context para extrair partes específicas (ex: "5-layer context
compaction pipeline", "bash security 23 checks").

**Nível 3 — Cross-reference:** Confirmar cada claim contra fonte
independente. Critérios:
- Claim em 3+ fontes → [V] VERIFICADO
- Claim em 2 fontes + coerentes → [V] VERIFICADO
- Claim em 1 fonte confiável → [?] INCERTO (mencionar fonte)
- Claim inferida → [I] INFERIDO (explicitar base)
- Claim sem fonte → REMOVER do documento

### Decisão de Subagentes

Se o número de fontes promissoras exceder ~8 no Batch 1, NÃO ler todas
sequencialmente — usar `delegate_task` com batches de 2-3 subagentes
para ler fontes independentes em paralelo.

## Síntese Estruturada (Fase 3)

### Template de Documento

```markdown
# Título: [Tópico] — Análise Completa

**Data:** [data]
**Autor:** [nome]
**Propósito:** [descrição]

---

## 1. Contexto

[O que é, como surgiu, por que importa]

## 2. Arquitetura Geral

[Visão de alto nível, componentes principais, stack]
[Tabela de componentes com linhas/função quando relevante]

## [N]. Subsistema 1

### [N.1] Detalhamento

[Descrição técnica, mecanismos, algoritmos]
[Código/blocos quando demonstrativo]

### [N.2] Comparação

[Como se compara com alternativas conhecidas]
[Tabela de características]

## [N+1]. Subsistema 2

[...repetir para cada subsistema...]

## [N+2]. Lições e Aplicações

[O que pode ser aproveitado, o que já existe equivalente,
o que poderia ser implementado]

## [N+3]. Referências

1. Autor (Ano). *Título*. Fonte. URL
2. Autor (Ano). *Título*. arXiv:XXXX.XXXXX
...
```

### Tabelas

Para dados multi-dimensionais, usar tabelas markdown:
- Header escuro para categoria
- Zebra striping visual
- Colunas: Feature/Dimension | Sistema A | Sistema B | Notas
- Células com valores específicos (nunca "sim/não" genérico)

### Marcadores de Confiança

- `[V]` — Verificado contra fonte lida neste turno
- `[I]` — Inferido de informação verificada (explicitar base)
- `[?]` — Incerto, fonte única ou memória

## Auditoria de Claims (Fase 4)

Antes de entregar o documento, verificar cada claim:

1. Para cada claim factual, confirmar que foi lida no fonte neste turno
2. Se claim veio de turno anterior: reler o fonte
3. Se claim não for encontrada: remover ou adicionar ressalva
4. Claims [I] devem explicitar a base da inferência

Marcar cada claim no documento com formato:
```
[V] Claim: Claude Code's auto mode runs a separate Sonnet 4.6 classifier
    per tool call (yoloClassifier.ts, 1,495 lines).
    Fonte: Blake Crosley analysis + arXiv 2604.14228
```

## PDF Delivery (Fase 5)

### Via markdown-to-pdf skill (preferido)

```bash
python3 ~/.hermes/skills/productivity/markdown-to-pdf/scripts/convert.py \
  -i documento.md \
  -s engenharia \
  --toc --number-headings
```

### Via weasyprint direto (fallback)

```python
import markdown
import weasyprint

html = markdown.markdown(
    md_content,
    extensions=["fenced_code", "codehilite", "tables", "toc", "smarty"]
)
# Envelopar em HTML com CSS profissional
weasyprint.HTML(string=html_doc).write_pdf("output.pdf")
```

### CSS Essencial para o Estilo

- Fonte: Liberation Sans 10.5pt + Liberation Mono 8.5pt para código
- Margens: 2.5cm A4
- Paleta: engineering blue (#1a1a2e headers, #16213e h2)
- Tabelas: header escuro #1a1a2e, zebra #f8f9fa
- Code blocks: fundo #1e1e2e, texto #cdd6f4
- Page breaks: evitar quebra em tabelas e code blocks
- @page com running header e número de página

## Estrutura de Diretórios

```
docs/
  relatorio.md        ← Documento fonte (markdown, auditável)
  relatorio.pdf       ← Documento final (PDF, leitura)
```

## Exemplo: Claude Code Leak (Jun 2026)

Esta metodologia foi usada para investigar o vazamento do código fonte
do Claude Code (31 Mar 2026, 512K linhas TypeScript vazadas).

**Números da sessão:**
- 25+ fontes consultadas
- 5 rods de web_search (6 queries paralelas no turno 1)
- 15 web_smart_read (max_tokens=8192 para profundidade)
- 1 paper arXiv baixado (2604.14228, ~42K tokens)
- 3+ web_smart_read de repositórios GitHub
- 1 gist técnico
- Documento final: 17 seções, 24 referências, 42KB markdown
- PDF: 141KB, A4, formatação profissional

**Documentos gerados:**
- `docs/claude-code-leak-engenharia-reversa.md`
- `docs/claude-code-leak-engenharia-reversa.pdf`

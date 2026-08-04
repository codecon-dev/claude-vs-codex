# Evaluation/Audit Report Pattern

Template para relatórios de avaliação de código, prompts, arquitetura ou
configuração. Usado quando o output é um documento markdown analisando um
artefato do projeto (arquivo fonte, config, prompt, etc.).

## Estrutura do Relatório

### 1. Header
```markdown
# Título — escopo claro

**Data:** [data]
**Versão avaliada:** [arquivo] ([tamanho])
**Contexto:** [projeto, stack, dependências relevantes]
```

### 2. Metodologia
- Listar skills carregados (anti-hallucination-file-ops, etc.)
- Listar TODOS os arquivos fonte lidos com read_file neste turno
- Listar fontes externas consultadas (web_search + web_extract)
- Declarar que cada claim foi verificada contra fonte

### 3. Findings (ordenados por severidade: CRÍTICO > ALTO > MÉDIO > BAIXO)

Cada finding:
```markdown
## N. [SEVERIDADE] Título descritivo

**[STATUS: RESOLVIDO|PARCIAL|NÃO RESOLVIDO|DOCUMENTADO]**

### Evidência
[Citação literal do código fonte com número de linha e path]

### Análise
[Explicação do problema, consequências, exemplos concretos]

### Fundamentação Teórica (opcional)
[Citações de papers, docs, ou benchmarks relevantes]

### Recomendação
[Código concreto da solução proposta, ou passos detalhados]
```

### 4. Sumário Executivo
- Matriz de priorização (tabela: #, Problema, Impacto, Status)
- Resultado agregado (X/Y resolvidos)
- Pendências com prioridade

### 5. Referências
- Código fonte do projeto (paths + números de linha)
- Documentação externa (URLs)
- Papers e literatura acadêmica (arXiv IDs)

## Regras

1. **Toda claim factual DEVE referenciar linha exata do fonte.** Ex: `prompts.py:52` não `prompts.py:~50`
2. **Números de linha DEVEM ser verificados com read_file imediatamente antes do write.**
3. **STATUS markers:** Se o artefato foi modificado durante a análise, cada finding deve incluir `[STATUS: ...]` indicando se a recomendação já foi implementada.
4. **Mid-session mutation:** Se arquivos mudaram entre reads, documentar no header com "Versão inicial" vs "Versão atual" e atualizar todos os STATUS markers.
5. **Severidade segue matriz de risco:** CRÍTICO = causa corrupção silenciosa ou perda de dados. ALTO = degradação significativa de qualidade. MÉDIO = melhoria importante mas não bloqueante. BAIXO = melhoria cosmética ou de manutenibilidade.

## Anti-Padrões

- ❌ "A função X faz Y" sem citação de linha
- ❌ "O código tem um problema com Z" sem evidência do fonte
- ❌ Recomendações vagas ("melhorar o prompt") sem código concreto
- ❌ Severidade inflada (tudo é CRÍTICO)
- ❌ Ignorar mutações mid-session e entregar relatório baseado em versão obsoleta

## Exemplo Real

Sessão 2026-05-10: `/home/gus/pdf2md/docs/avaliacao-prompt-vlm.md`
— 10 findings, 36 KB, com STATUS tracking after/before refatoração.

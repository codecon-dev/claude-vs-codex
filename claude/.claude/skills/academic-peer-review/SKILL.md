---
name: academic-peer-review
description: Metodologia de revisão crítico-avaliativa de artigos acadêmicos para avaliação de publicação — análise de escopo, rigor metodológico, consistência técnica e gaps que inviabilizam aprovação.
category: research
version: 1.0.0
author: Hermes Agent
metadata:
  hermes:
    tags: [peer-review, publication, academic, paper-evaluation, venue-fit, methodology]
    related_skills: [integrity-verification, literature-workflow, research-methodology]
    # removidas (nao existem neste projeto): sbc-article-writer
---

# Academic Peer Review — Revisão Crítico-Avaliativa para Publicação

## Quando usar

- Autor(a) pede avaliação do artigo antes de submissão ("review this paper", "avalia o artigo", "gap analysis")
- Precisa decidir se um artigo é publicável em venue específico
- Precisa identificar gaps metodológicos que bloqueiam aprovação
- Precisa priorizar correções (o que é crítico vs. o que é melhoria)

**Não usar para:** verificação de integridade acadêmica (usar `integrity-verification`), revisão de literatura (usar `literature-workflow`), correção ortográfica/gramatical.

## Princípios Fundamentais

### 1. Venue first, paper second
Sempre começar lendo o CFP/scope do venue alvo. Um artigo tecnicamente correto mas fora de escopo será rejeitado antes de qualquer avaliação de mérito.

### 2. Evidence-grounded, not opinion-based
Cada claim da revisão deve referenciar evidência concreta: uma linha do artigo, um dado de validação, uma seção do CFP. "Parece fraco" não é revisão — "a Precision reportada difere dos dados brutos em 5%" é.

### 3. Separar blocking de non-blocking
Distinguir claramente o que inviabiliza publicação (gap mortal) do que é melhoria desejável. Revisores humanos fazem isso implicitamente — a revisão deve explicitar.

### 4. Preferred language
Se o usuário escreveu em português e o artigo é em inglês, a REVISÃO deve ser no mesmo idioma da interação (português), mas os GAPs devem referenciar termos e seções do artigo em inglês para rastreabilidade.

## Workflow Obrigatório (5 fases)

### Fase 1: Leitura do Venue

1. Extrair o CFP/scope do venue alvo (via WebSearch ou URL fornecida)
2. Identificar:
   - Tema central e foco do ano (ex: "From Automation to Agentic Intelligence")
   - Tópicos de interesse (TECHNOLOGIES, SERVICE MANAGEMENT, METHODS, etc.)
   - Critérios de rejeição explícitos (page limits, double submission, self-plagiarism)
   - Formato de revisão (single-blind/double-blind)
   - Política de publicação (IEEE Xplore, open access)
3. **Avaliar fit temático** — este artigo pertence a este venue? Se marginal, sinalizar como RISCO ALTO DE DESALINHAMENTO.

### Fase 2: Auditoria Metodológica

Avaliar estes 6 pilares, cada um com possível veredito: OK / GAP MENOR / GAP MAIOR / GAP MORTAL

**Pilar 1 — Baseline experimental**
- A comparação é contra a ferramenta/baseline correta, ou contra a mais fraca possível?
- [PITFALL] go vet e staticcheck não são ferramentas de segurança — comparar LLMs contra eles é trivial e não informativo.
- [PITFALL] Se existem ferramentas dedicadas na área (ex: HFCCT para HLF, Slither para Solidity), a ausência de comparação contra elas é GAP MORTAL.
- [CORREÇÃO] Ferramentas dedicadas e determinísticas rodam em segundos e custam zero — não há desculpa para não executá-las. Se o usuário alega "saiu caro", explicar que apenas o LLM foi caro, a ferramenta baseline é gratuita.

**Pilar 2 — Validação e inter-rater reliability**
- Validação single-reviewer sem Cohen's κ é insuficiente para conferência.
- Classificações subjetivas ("outside scope", "severity imprecise") exigem rubrica explícita.
- Se TP inclui "parciais" (categoria correta mas severidade errada), Precision está inflada.

**Pilar 3 — Reproducibilidade**
- Quantas execuções por condição experimental? Uma única execução é insuficiente para LLMs (não-determinismo mesmo a temperature=0.0).
- Model IDs, snapshot de leaderboard, e configuração de decoding estão documentados?
- Caching (ex: OpenRouter response caching) afeta resultados e deve ser documentado.

**Pilar 4 — Métricas**
- RR (Response Rate) mede conformidade de formato, não qualidade. Não usar como métrica primária.
- Precision sem Recall conta só metade da história.
- CRR (Correct Reasoning Rate) é necessário quando o modelo pode acertar o veredito mas errar o raciocínio (Ullah et al. 2024).
- Cross-model convergence não implica correção — todos os modelos podem convergir no mesmo erro sistemático.

**Pilar 5 — Corpus**
- Tamanho e representatividade: amostras/tutorial vs. produção.
- Generalização: resultados se aplicam apenas ao domínio testado.
- Viés de seleção: chaincodes de release única, mesmo framework SDK.

**Pilar 6 — Reprodutibilidade da ferramenta comparada**
- Se uma ferramenta foi excluída da avaliação principal (ex: por licença), ela não deve aparecer em métricas agregadas.
- "Reference run" em tabela separada é aceitável, desde que claramente rotulado.

### Fase 3: Auditoria de Consistência Interna

Verificar claims do artigo contra os dados brutos fornecidos ou citados:

- Números batem? (Precision reportada vs. dados brutos de validação)
- Tabelas usam a mesma rubrica que o texto?
- Severidade reportada como "HIGH" é a severidade auto-atribuída pelo LLM ou confirmada por validação?
- O título condiz com o que o experimento pode suportar? ("analysis" ≠ "assurance")
- Tabelas de posicionamento incluem trabalhos do mesmo grupo de pesquisa? Se sim, justificar ou remover.

### Fase 4: Sistematização de GAPs

Classificar cada gap encontrado em:

| Prioridade | Critério | Exemplo |
|-----------|----------|---------|
| **MORTAL** | Inviabiliza aprovação no venue | Fora de escopo, baseline errada, single-reviewer sem κ |
| **ALTO** | Enfraquece significativamente | Corpus pequeno, execução única, sem recall |
| **MÉDIO** | Limitação metodológica importante | CRR ausente, inflação de severidade |
| **BAIXO** | Melhoria desejável | Inconsistência de título, referência ambígua |

**Regra:** GAP MORTAL + GAP ALTO = recomendação de não submeter nas condições atuais.

### Fase 5: Recomendações Priorizadas

Para cada gap, oferecer:
1. **O que fazer** (ação concreta)
2. **Custo estimado** (tempo/dinheiro)
3. **Impacto na revisão** (removeria gap mortal? melhoraria significativamente?)

Quando o usuário questiona o custo de uma correção, considerar alternativas equivalentes:
- Executar ferramenta gratuita em vez de refazer experimento caro
- Amostra estratificada em vez de corpus completo
- Comparação teórica fundamentada em vez de execução
- Reformulação textual do claim em vez de novo experimento

## Pitfalls Conhecidos

### P1: Assumir que "caro = impossível"
Usuário pode dizer "refazer os testes saiu caro" — mas a correção necessária pode ser executar uma ferramenta gratuita (não refazer o caro). SEMPRE investigar se alternativa de baixo custo existe antes de concordar que o gap é intratável.

### P2: Revisar o artigo sem ler o venue CFP
Revisão sem contexto do venue alvo é opinião, não avaliação. O CFP define o que é relevante.

### P3: Confundir veredito com explicação
"FP" ou "TP" não é revisão — a explicação do *porquê* (qual padrão o modelo errou, qual evidência contradiz a claim) é o que tem valor científico.

### P4: Aceitar métricas substitutas como primárias
RR (Response Rate) não é qualidade de detecção. Cross-model convergence não é ground truth. SEMPRE questionar o que a métrica realmente mede.

### P5: Tratar "ausência de baseline" como aceitável
Comparar contra baseline fraca (ex: go vet para segurança) e concluir "somos melhores" é falácia. O baseline correto é a ferramenta DEDICADA da área, não a genérica.

## Exemplo de Estrutura de Saída

```
# AVALIAÇÃO CRÍTICO-AVALIATIVA PARA [VENUE]

**Revisor:** [seu perfil]
**Alvo:** [título do artigo]
**Venue:** [nome, ano, tema]

---

## 1. FIT COM ESCOPO — [PASS / RISCO ALTO / FORA DE ESCOPO]

[Análise do alinhamento temático com o CFP]

## 2. GAPS METODOLÓGICOS

### Gap 2.1 — [Nome do gap] ([MORTAL / ALTO / MÉDIO])

[Evidência do artigo] + [Evidência dos dados] + [Por que é problema]

### Gap 2.N — [...]

## 3. GAPS DE APRESENTAÇÃO E CONSISTÊNCIA

[...]

## 4. RESULTADOS QUE MERECEM DESTAQUE POSITIVO

[...] (o que o artigo acertou / contribuiu de relevante)

## 5. RECOMENDAÇÕES PRIORIZADAS

[Lista ordenada com ação, custo, impacto]

## VEREDITO FINAL

[APROVÁVEL / REQUER CORREÇÕES / IMPROVÁVEL] nas condições atuais.

Razões: [lista das 3-5 razões principais]
Venue alternativo: [sugestões]
```

## Referências

- CNSM 2026 CFP: cnsm-conf.org/2026/cfp.html — exemplo de análise de fit temático
- integrity-verification — usar para verificação de integridade (7 modos de falha)
- sbc-article-writer — usar para escrita/revisão de artigos SBC
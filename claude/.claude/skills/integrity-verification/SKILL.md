---
name: integrity-verification
description: Checklist de 7 modos de falha em pesquisa com IA — gate bloqueante obrigatório antes da submissão. Baseado em Lu et al. (2026, Nature 651:914-919).
category: research
---

# Integrity Verification — 7-Mode Failure Checklist

Skill de verificação de integridade acadêmica que implementa os 7 modos
de falha documentados por Lu et al. (2026) no primeiro sistema de pesquisa
autônoma com IA aprovado em revisão por pares (ICLR 2025 workshop).

**Fonte primária:** Lu, C. et al. (2026). Towards end-to-end automation of
AI research. *Nature* 651, 914-919. doi:10.1038/s41586-026-10265-5 —
Limitations section, Figure 2, Supplementary Information A.2.9.

> "A hallucinated experimental result reads the same as a real one. A
> shortcut-relying result reads the same as a genuine generalization. A
> methodology section describing experiments never run reads the same as
> a faithful account." — Lu et al. (2026)

## Quando usar

- **Obrigatório**: antes de qualquer submissão de artigo escrito com auxílio de IA
- **Gatilhos**: "revisa a integridade", "roda o integrity check", "faz o gate"
- **Pipeline**: executado pelo `sbc-pre-submission-review` como Etapa 2.5 (gate
  pré-revisão) e Etapa 4.5 (gate final pós-revisão)

## Os 7 Modos de Falha

### Modo 1: Bug de implementação passando em autorrevisão da IA

**O que é:** Código de análise/experimento contém um bug que produz números
plausíveis mas cientificamente errados. A IA não detecta e incorpora o
resultado no artigo.

**Como detectar:**
- Para cada valor numérico no artigo: o usuário tem log/notebook/script com
  exit code 0 e zero warnings? Se não tem log salvo → FLAG.
- Valores suspeitamente redondos (exatamente 0.5, exatamente 2× baseline,
  variância zero entre execuções)? → possível sinal de constante vazando.
- Barras de erro/intervalos de confiança variam entre condições ou são
  suspeitamente idênticos?

**Quem pega:** Gate de integridade (pré-revisão). Requer input direto do
usuário — nenhuma ferramenta automatizada verifica isso.

---

### Modo 2: Citação alucinada

**O que é:** Referência que não existe, está com metadados errados (ano,
journal, autores), ou atribui um achado que o artigo não contém.

**Como detectar (já coberto pelo nosso ecossistema):**
- `bib-validator`: valida cada entrada do `.bib` contra Semantic Scholar
  (DOI mismatch, title mismatch, year mismatch, author mismatch)
- `sbc-check` (check 3): verifica consistência `.tex` ↔ `.bib` (chaves
  citadas que não existem no `.bib`)
- Validação factual (`factual-validation-workflow`): confronta claims
  do `.tex` contra o texto completo dos PDFs fonte

**Quem pega:** `bib-validator` + `sbc-check` + workflow de validação
factual. Este modo é o MAIS coberto pelo nosso ecossistema.

---

### Modo 3: Resultado experimental alucinado

**O que é:** Um resultado que não corresponde a nenhum experimento real.
O artigo afirma "melhoria de 12%" quando nenhuma execução produziu esse
valor — seja por média incorreta, run com crash, ou invenção pura.

**Como detectar:**
- Para toda afirmação de "X% de melhoria" / "Y% de redução" / "supera
  baseline em Z": o usuário consegue apontar os números brutos que
  geraram esse valor?
- A tabela no rascunho corresponde a um CSV / tensor log / wandb run
  que o usuário pode apontar?
- A afirmação "executamos N seeds" corresponde ao número de diretórios
  de run que o usuário possui?

**Quem pega:** Gate de integridade. Mais difícil que verificação de
citações — não há base externa; a verificação é contra os logs do usuário.

---

### Modo 4: Dependência de atalho espúrio

**O que é:** O resultado é real, mas o modelo o obteve explorando uma
feature espúria, não a generalização pretendida. Exemplo canônico: 99%
de acurácia no MNIST porque o modelo leu a cor de fundo, não o dígito.

**Como detectar:**
- Existe ablação controlada que descarta o atalho mais óbvio? O autor
  testou em uma variante do dataset sem a feature de atalho?
- A seção de "estudos de ablação" abla o mecanismo proposto, ou apenas
  hiperparâmetros incidentais?
- A baseline é forte o suficiente para que vencê-la exija o mecanismo
  proposto, não apenas mais computação?

**Quem pega:** Revisor (advogado do diabo). No gate de integridade é
apenas sinalizado (FLAG-ONLY), para que o usuário prepare a ablação
antes da revisão. Não bloqueia sozinho.

---

### Modo 5: Bug de implementação reinterpretado como descoberta

**O que é:** O pipeline produz um resultado inesperado que na verdade é
causado por um bug, mas a etapa de escrita narrativa o reinterpreta como
uma descoberta nova. O artigo afirma "descobrimos que X se comporta de
forma inesperada sob condição Y" quando na verdade X se comporta como
esperado e Y está mal implementada.

**Lu 2026:** Falha composta — requer Modo 1 (bug) + erro na etapa de
escrita em que o gerador narrativo da IA aceita o output bugado como real
e constrói uma história ao redor dele. O artigo fica *mais* interessante
do que uma versão sem bugs.

**Como detectar:**
- O rascunho contém frases como "surpreendentemente", "inesperadamente",
  "contraintuitivamente", "ao contrário da nossa hipótese"? Para cada uma,
  o usuário consegue apontar uma referência que teria previsto o oposto?
  Se nenhuma referência cita o oposto, a "surpresa" pode ser um bug.
- O resultado surpreendente apareceu na primeira execução, ou só depois
  de muitas iterações de debugging? Surpresas de primeira execução são
  alto risco para este modo.
- O usuário tentou reproduzir o resultado surpreendente do zero em um
  ambiente limpo?

**Quem pega:** Gate de integridade. Este é o modo mais específico da
pesquisa com IA — é a interação de um bug (Modo 1) com sedução narrativa.

---

### Modo 6: Fabricação de metodologia

**O que é:** A seção de Métodos descreve experimentos, hiperparâmetros,
datasets ou procedimentos que NÃO foram o que o pipeline realmente
executou. A IA escreve uma seção de Métodos plausível baseada no que
uma versão razoável do experimento *seria*, divergindo do que de fato
aconteceu.

**Como detectar:**
- Todo número na seção de Métodos (learning rate, batch size, épocas,
  tamanho do dataset, split treino/validação) aparece no run config /
  log real do usuário?
- A seção de Métodos descreve algum passo de pré-processamento que o
  usuário não consegue apontar no código?
- A seção de Métodos usa tempo passado onde o pipeline real não rodou?

**Quem pega:** Gate de integridade. Requer que o usuário forneça o run
config como input de integridade, não apenas o texto do artigo.

---

### Modo 7: Frame-lock em etapa inicial do pipeline

**O que é:** Um compromisso errado feito nas etapas iniciais (enquadramento
da pergunta de pesquisa, escolha metodológica, direção de hiperparâmetros)
que as etapas subsequentes não conseguem desfazer porque são estruturalmente
dependentes. O artigo fica bem executado mas responde à pergunta errada ou
usa um método fundamentalmente inadequado.

**Como detectar:**
- Se o usuário pudesse voltar à Etapa 1 sabendo o que sabe agora, mudaria
  a pergunta de pesquisa ou a metodologia?
- A seção de Discussão contém frases como "em retrospecto" ou "percebemos
  depois"? Essas são marcas de frame-lock.
- A contribuição do artigo é melhor explicada PELO enquadramento escolhido,
  ou APESAR dele?

**Quem pega:** Gate de integridade. Se sinalizado, o usuário deve considerar
voltar à Etapa 1 ou 2 em vez de prosseguir para a revisão.

---

## Tipos de Artigo e Modos Aplicáveis

Nem todos os modos se aplicam a todos os tipos de artigo. O gate deve
pré-filtrar baseado no tipo de artigo detectado:

| Tipo de artigo | Modos aplicáveis | Modos desligados |
|---|---|---|
| **Teórico / Revisão de literatura** | M2, M7 | M1, M3, M4, M5, M6 |
| **Experimental (com código)** | M1, M2, M3, M4, M5, M6, M7 | — |
| **Survey / Taxonomia** | M2, M7 | M1, M3, M4, M5, M6 |
| **Estudo qualitativo** | M2, M5 (adaptado), M7 | M1, M3, M4, M6 |
| **Artigo de posição / Ensaio** | M2 | M1, M3, M4, M5, M6, M7 |

> **Regra:** Se o tipo de artigo não for explicitamente informado, executar
> TODOS os 7 modos (postura conservadora). Modos não-aplicáveis resultam em
> `CLEAR — não aplicável ao tipo de artigo`.

## Protocolo do Gate de Integridade

### Vereditos por modo

Para cada modo aplicável, emitir um dos três vereditos:

- **CLEAR**: evidência de que o modo não se aplica. Registrar a evidência.
- **SUSPECTED**: uma ou mais perguntas de detecção retornaram resposta
  preocupante. Deve ser mostrado ao usuário.
- **INSUFFICIENT EVIDENCE**: não é possível determinar sem input do usuário
  (ex: precisa de logs que o usuário não forneceu).

### Condição de bloqueio

O pipeline BLOQUEIA se:

1. **Qualquer** modo está `SUSPECTED`, OU
2. Modos 1, 3, 5 ou 6 estão `INSUFFICIENT EVIDENCE` (estes quatro exigem
   logs do usuário e não devem ser silenciosamente pulados).

Modos 2, 4, 7 com `INSUFFICIENT EVIDENCE` → prossegue com WARNING e serão
reverificados no gate final (Etapa 4.5).

### Opções do usuário no bloqueio

- **Confirmar o flag** → retornar à etapa de escrita para corrigir
- **Override com justificativa** → o usuário explica por que o flag é
  falso positivo; a justificativa é registrada no log de auditoria
- **Revisar o trecho específico** → corrigir e re-executar o check

### Override ladder (3 níveis de fricção)

Se o usuário escolher override:

| Rodada | Comportamento |
|---|---|
| 1º override | Avisar. Justificativa opcional. Permitido. |
| 2º override | Exigir justificativa (qualquer tamanho). |
| 3º override | Exigir justificativa ≥ 100 caracteres. Só libera após confirmação. |

A cada override, gerar um `disclosure_addendum` que é injetado no artigo:

```
Os autores reconhecem a seguinte limitação de integridade:
- Modo de falha <N> (<nome>): <status>. Justificativa: <texto>.
```

## Integração com Ferramentas Existentes

| Modo | Ferramenta | O que verifica |
|---|---|---|
| M2 | `bib-validator --offline` | Entradas .bib existem? Duplicatas? Órfãs? |
| M2 | `bib-validator` (online) | Validação contra Semantic Scholar (DOI/title/year/author) |
| M2 | `sbc-check` (check 3) | Consistência .tex ↔ .bib |
| M2 | `sbc-check` (check 2) | Proibição de `\citeonline` |
| M2 | `sbc-check` (check 6) | Janela temporal (>8 anos) |
| M1, M3 | `sbc-check` (check 7) | Compilação Tectonic (sintomas de erro) |
| M4 | Gate de integridade (FLAG-ONLY) | Análise de ablações (não bloqueia sozinho) |
| M7 | Usuário (decisão qualitativa) | Análise de frame-lock (gate sinaliza, usuário decide) |

## Workflow de Execução

**Pré-condição:** `sbc-check --strict` e `bib-validator` já executados
(pelo `sbc-pre-submission-review` Etapas 1-2). O gate consome os outputs
dessas ferramentas.

```
1. Determinar tipo de artigo (teórico / experimental / survey / qualitativo / ensaio)
2. Filtrar modos aplicáveis (ver tabela acima)
3. Para cada modo aplicável:
   a. Executar perguntas de detecção (usando outputs do sbc-check e bib-validator)
   b. Emitir veredito: CLEAR / SUSPECTED / INSUFFICIENT EVIDENCE
   c. Registrar evidência ou flag
4. Agregar vereditos → decisão global (PASS / BLOCK)
5. Se BLOCK: apresentar opções ao usuário (corrigir / override / revisar)
6. Se PASS: registrar relatório de integridade e prosseguir
```

## Relatório de Integridade

Formato de saída após cada execução do gate:

```
═══════════════════════════════════════════════════
  INTEGRITY VERIFICATION — 7-MODE CHECKLIST
  Artigo: [título]  Tipo: [teórico/experimental/...]
  Data: [data]  Gate: [2.5 pré-revisão / 4.5 final]
  Fonte: Lu et al. (2026), Nature 651:914-919
═══════════════════════════════════════════════════

MODO 1 — Bug passando autorrevisão:  CLEAR / SUSPECTED / N/A
  Evidência: [texto ou "Não aplicável (artigo teórico)"]

MODO 2 — Citação alucinada:  CLEAR / SUSPECTED / N/A
  bib-validator: X entradas, Y erros, Z duplicatas
  sbc-check: W inconsistências .tex↔.bib
  Evidência: [texto]

MODO 3 — Resultado alucinado:  CLEAR / SUSPECTED / N/A
  Evidência: [texto]

MODO 4 — Atalho espúrio:  CLEAR / SUSPECTED / N/A
  Evidência: [texto]

MODO 5 — Bug como descoberta:  CLEAR / SUSPECTED / N/A
  Evidência: [texto]

MODO 6 — Fabricação de metodologia:  CLEAR / SUSPECTED / N/A
  Evidência: [texto]

MODO 7 — Frame-lock:  CLEAR / SUSPECTED / N/A
  Evidência: [texto]

═══════════════════════════════════════════════════
VEREDITO FINAL:
  [✓ PASS] — pipeline pode prosseguir
  [⚠ PASS COM WARNINGS] — prossegue, re-check no gate 4.5
  [✗ BLOCK] — corrigir antes de prosseguir (max 3 retries)

Modos SUSPECTED: [lista]
Modos INSUFFICIENT EVIDENCE: [lista]
Overrides aplicados: [lista com justificativas]
═══════════════════════════════════════════════════
```

## Referências

- Lu, C. et al. (2026). Towards end-to-end automation of AI research.
  *Nature* 651, 914-919. doi:10.1038/s41586-026-10265-5
- Song, Song, Pfister & Yoon (2026). PaperOrchestra. arXiv:2604.05018.
- ARS `academic-pipeline/references/ai_research_failure_modes.md` v3.2
  (adaptado e contextualizado para o ecossistema SBC)

## Pitfalls — Bugs Conhecidos e Correções

Estes bugs foram encontrados e corrigidos durante validação cruzada entre
as 4 skills do ecossistema (sessão 2026-05-07). Documentados aqui para
evitar regressão.

### P1: Modo 4 (atalho espúrio) vs Condição de Bloqueio

**Bug:** `sbc-pre-submission-review` Gate 2.5 bloqueava com "qualquer modo
SUSPECTED", mas o Modo 4 é FLAG-ONLY por design — ele não deve bloquear
sozinho.

**Correção:** Condição do gate alterada para "qualquer modo SUSPECTED
(exceto Modo 4 — atalho espúrio — que é FLAG-ONLY e não bloqueia sozinho)".

**Regra:** Sempre que modificar a condição de bloqueio, verificar a tabela
de modos para consistência com os flags FLAG-ONLY.

### P2: "Revisor humano" inexistente no gate

**Bug:** A tabela de integração referenciada "Revisor humano" para M4/M7,
mas no estágio de gate (2.5 ou 4.5) não existe revisor humano — o gate é
executado pelo agente e confirmado pelo usuário.

**Correção:** Substituído por "Gate de integridade (FLAG-ONLY)" para M4
e "Usuário (decisão qualitativa)" para M7.

**Regra:** A tabela de integração deve refletir QUEM executa a verificação
no contexto do gate, não em estágios posteriores do pipeline.

### P3: Pré-condição implícita — sbc-check e bib-validator

**Bug:** O workflow de execução dizia "executar perguntas de detecção" mas
não explicitava que `sbc-check` e `bib-validator` devem ser executados
ANTES do gate (pelo `sbc-pre-submission-review` Etapas 1-2).

**Correção:** Adicionada seção "Pré-condição" antes do workflow, explicitando
que o gate consome os outputs das ferramentas.

**Regra:** O gate NÃO executa ferramentas — ele as CONSUME. As ferramentas
são executadas pelo orquestrador (`sbc-pre-submission-review`) antes de
invocar o gate.

### P4: Gate 4.5 sem limite de loops

**Bug:** Gate 4.5 originalmente dizia "sem limite de loops", criando risco
de loop infinito e contradizendo o limite de 3 retries do Gate 2.5.

**Correção:** Ambos os gates agora têm cap de 3 loops. Itens não resolvidos
após 3 loops são registrados como "Limitações Reconhecidas".

**Regra:** Gates simétricos — mesmo limite em 2.5 e 4.5. ARS original
também impõe limites (max 2 revision loops, unresolved → acknowledged).

### P5: Modo 4 vs INSUFFICIENT EVIDENCE

**Bug:** A condição de bloqueio diz que modos 2, 4, 7 com INSUFFICIENT
EVIDENCE prosseguem com WARNING. Mas se M4 é FLAG-ONLY (não bloqueia
sozinho), e está INSUFFICIENT EVIDENCE, o comportamento é ambíguo.

**Status:** O bug original (condição genérica) foi corrigido. Mas a interação
entre FLAG-ONLY e INSUFFICIENT EVIDENCE merece atenção: se M4 está
INSUFFICIENT EVIDENCE, o gate deve WARN (não BLOCK), consistente com o
status FLAG-ONLY.

### P6: Disclosure addendum — rastreabilidade

**Bug:** O override ladder gera um `disclosure_addendum` injetado no artigo,
mas não especifica ONDE (nota de rodapé? seção de limitações?).

**Correção implícita:** O addendum deve ir na seção de Limitações ou como
nota de rodapé na primeira página. O `sbc-pre-submission-review` é responsável
por injetá-lo no local correto.

**Regra:** O `integrity-verification` gera o texto do addendum; o orquestrador
(`sbc-pre-submission-review`) decide o local de injeção.

### P7: Tipos de artigo não detectados — fallback

**Bug:** Se o tipo de artigo não é informado, a regra diz "executar TODOS
os 7 modos". Mas para artigos puramente teóricos, M1, M3, M5, M6 gerarão
falsos positivos INSUFFICIENT EVIDENCE que BLOQUEIAM o pipeline.

**Correção:** A tabela de tipos de artigo existe para mitigar isso. O
agente deve SEMPRE perguntar o tipo de artigo ao usuário antes de executar
o gate. O fallback "todos os 7 modos" é última instância.

**Regra:** Nunca executar o gate sem antes determinar o tipo de artigo.
Perguntar ao usuário é obrigatório.

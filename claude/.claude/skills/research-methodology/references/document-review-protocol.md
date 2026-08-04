# Document Review Protocol

## Ativação
Sempre que o usuário pedir para "revisar", "validar", "verificar" ou "conferir"
um documento técnico/estratégico gerado durante a sessão. Também ativar
proativamente após gerar documentos longos (>100 linhas) com múltiplas claims
factuais — como catálogos de oportunidades, relatórios de pesquisa, ou
documentos de planejamento.

## Objetivo
Revisão em três eixos com categorização de achados e aplicação de melhorias.

## Eixo 1: Precisão Factual

Verificar cada claim contra a fonte original. Categorizar:

| Categoria | Significado | Ação |
|-----------|-------------|------|
| ✅ Confirmado | Fonte confirma exatamente | Manter |
| ⚠️ Imprecisão | Fonte confirma o núcleo mas detalhe impreciso | Corrigir nuance |
| ❌ Erro | Fonte contradiz o claim | Corrigir valor/fato |

**Claims a priorizar na verificação:**
1. Prazos (datas exatas de submissão)
2. Valores (R$, US$, faixas de financiamento)
3. Elegibilidade institucional (a ICT É membro/vinculada?)
4. Nomes de programas, editais, artigos de lei
5. Contatos (emails, telefones)
6. URLs e links

**Técnica:** Para cada claim numérico ou de elegibilidade, reler a fonte
original com `web_extract` ou `read_file` ANTES de emitir veredito.

## Eixo 2: Completude

Identificar o que está faltando:

| Gap | Exemplo | Ação |
|-----|---------|------|
| Oportunidade omitida | Edital relevante não listado | Adicionar seção |
| Seção sem detalhamento | Item na tabela sem descrição expandida | Adicionar corpo |
| Perfil de leitor não coberto | Documento assume leitor único | Adicionar guia de leitura |
| Horizonte temporal truncado | Plano só cobre curto prazo | Adicionar visão de longo prazo |
| Falta matriz de priorização | Lista plana sem ranking | Adicionar esforço vs. retorno |

## Eixo 3: Usabilidade

Avaliar se o documento funciona para TODOS os destinatários:

| Verificação | Pergunta |
|-------------|----------|
| Múltiplos perfis | Cada destinatário sabe quais seções o afetam? |
| Acionabilidade | Há passos concretos (checkboxes, prazos, responsáveis)? |
| Navegabilidade | A estrutura é clara? (TOC, numeração consistente) |
| Densidade | Há um "checklist imediato" para quem não quer ler tudo? |

## Categorização de Achados

| Nível | Significado | Exemplo |
|-------|-------------|---------|
| Bloqueante | Erro que inviabiliza ação (elegibilidade errada) | Listar edital que a ICT não pode submeter |
| Grave | Erro factual que distorce decisão | Valor 10x errado, prazo trocado |
| Moderado | Omissão ou imprecisão contextual | Falta ressalva, falta seção |
| Cosmético | Warnings de formatação, estilo | Overfull hbox no LaTeX |

## Aplicação de Melhorias

### Ordem de aplicação
1. Corrigir erros bloqueantes e graves (patch imediato)
2. Adicionar omissões moderadas (novas seções)
3. Melhorar usabilidade (checklist, guia de leitura, matriz)
4. Cosmeticos (se houver tempo)

### Ferramenta preferencial
Usar `patch` com `mode=replace` para edições cirúrgicas. Evitar reescrever o
arquivo inteiro a menos que as mudanças sejam >50% do conteúdo. Cada patch deve
ter `old_string` único e `new_string` correspondente.
### Verificação pós-patch

Após cada patch, verificar:
- O diff aplicado é exatamente o esperado?
- Não cortou `{` ou `}` no LaTeX?
- Não quebrou numeração de seções?
- Não introduziu linhas em branco em argumentos de comandos?

#### Verificação de Consistência Pós-Edição (Batch)

Após rodadas com múltiplos patches (>5 edições), executar estas verificações
estruturais — são os bugs mais comuns que sobrevivem a revisões de conteúdo:

1. **Sincronização de contadores descritivos:** Se o texto diz "3 abordagens"
   mas agora existem 4 subseções, o contador deve ser atualizado. Buscar por
   padrões como `\d+ (abordagens|técnicas|paradigmas|camadas|seções)` e
   verificar se o número ainda confere.

2. **Consistência venue/referência:** Se uma referência foi corrigida no corpo
   do texto (ex: "ICML 2025" → "ICLR/ICML 2025"), verificar se a tabela de
   papers na seção de fontes também foi atualizada. Body text e bibliography
   table devem contar a mesma história.

3. **Sincronização de matrizes derivadas:** Se novas técnicas foram adicionadas
   ao quadro comparativo, verificar se a matriz de esforço×savings, a tabela de
   aderência por caso de uso, e o fluxograma de decisão também foram atualizados.
   Tabelas derivadas são frequentemente esquecidas.

4. **Varredura de artefatos:** Após edições batch, buscar por strings que são
   tipicamente artefatos de edição: `[A]`, `\` solto no final de linha, linhas
   em branco duplas entre seções, marcadores de lista quebrados. Uma regex simples
   como `^\[[A-Z]\]$` captura stray single-character references.

5. **Propagação de renumeração:** Se uma seção foi inserida no meio do documento,
   verificar se TODAS as subseções subsequentes foram renumeradas. Ex: inserir
   7.1 Continuous Batching requer renumerar 7.1→7.2, 7.2→7.3, ... 7.6→7.7.
   Usar search_files com regex `^### 7\.\d` para listar todas e verificar
   sequência.

6. **Sincronização do TOC:** Se seções foram adicionadas ou renumeradas,
   verificar se o índice no topo do documento reflete a estrutura atual.
   Links quebrados no TOC são sinal de que a estrutura mudou sem atualização.

7. **Verificação de autores na tabela de papers:** Após adicionar novos papers,
   verificar se TODOS têm a coluna "Autores" preenchida. Buscar por `| — |`
   na tabela de papers — indica autor ausente.

## Multi-Round Review (Iterative Deepening)

Quando o usuário solicita múltiplas rodadas de revisão sobre o mesmo documento,
cada rodada subsequente deve ir mais fundo — não repetir a mesma verificação
superficial.

### Rodada 1 (primeira revisão)
Foco: **Precisão e completude.** Aplicar Eixos 1 e 2 com rigor. Identificar
técnicas/claims/dados ausentes. Corrigir erros factuais. Adicionar seções
faltantes. Rodada típica: 5-10 patches.

### Rodada 2+ (revisões subsequentes)
Foco: **Estrutura e profundidade.** O documento já está factualmente correto;
buscar:

1. **Técnicas/domínios inteiros ausentes** — o que a literatura cobre que o
   documento não menciona?
2. **Padrões estruturais fracos** — fluxogramas confusos, matrizes ilegíveis,
   seções muito finas que merecem expansão
3. **Bugs residuais** — artefatos de edição (stray characters, formatação
   quebrada), claims que sobreviveram à primeira rodada por serem plausíveis
   mas não verificados
4. **Otimizações de apresentação** — ASCII art → tabelas markdown, fluxogramas
   aninhados → perguntas independentes, métricas textuais → tabelas

### Rastreabilidade entre versões

Manter changelog no header do documento:

```markdown
> **Versão:** 1.2.0 — terceira rodada CRITIC + Reflexion.
> **Changelog v1.2.0:** [mudanças desta rodada]
```

E no footer ou seção de metodologia:

```markdown
> **Ciclo 1 (v1.0→v1.1):** [o que foi corrigido/adicionado]
> **Ciclo 2 (v1.1→v1.2):** [o que foi corrigido/adicionado]
```

Cada rodada deve ser rastreável: o que entrou, o que saiu, o que mudou.

### Critério de parada

Parar quando uma rodada não encontrar issues bloqueantes ou graves — apenas
moderados/cosméticos. Documentos de pesquisa típicos convergem em 2-3 rodadas.
Documentos abrangentes com múltiplos domínios (>15 técnicas, >5 seções principais)
podem levar 4-6 rodadas para convergência completa, especialmente quando cada
rodada adiciona novas técnicas descobertas em pesquisas de lacunas.

### Exemplo real (Jun 2026)

**Documento:** Pesquisa sobre otimização de tokens em LLMs (Markdown, ~1,300 linhas finais).

**Rodada 1 (v1.0→v1.1):**
- Corrigidas 3 claims não-verificadas (Anthropic batch, RepoCoder, Selective Context paper ID)
- Adicionadas 4 técnicas ausentes (speculative decoding, tokenizer efficiency, quantization, FlashAttention)
- Adicionadas matriz esforço×savings, fluxograma de decisão, seção de orçamento
- Documento: 29,282 → 42,422 bytes. 22 técnicas.

**Rodada 2 (v1.1→v1.2):**
- Corrigido artefato `[A]` (stray text de edição)
- Adicionadas 3 técnicas (continuous batching, automatic prefix caching, semantic caching)
- Expandida sparse attention com sliding window e Infini-attention
- Matriz ASCII → tabela markdown. Fluxograma aninhado → 3 perguntas independentes
- Documento: 42,422 → 47,693 bytes. 25 técnicas.

**Rodada 3 (v1.2→v1.3) — Foco: auditabilidade e OpenCode:**
- Corrigidos 4 autores ausentes (Li, Hou, Dekoninck, Guo)
- Adicionada tabela compaction vs compression vs summarization
- Nova seção 11: Mapeamento OpenCode (6 plugins, 4 quick wins, 4 RAG optimizations)
- Semantic cache threshold corrigido (0.85-0.95 → 0.85-0.92)
- Documento: 47,693 → 52,041 bytes. 25 técnicas.

**Rodada 4 (v1.3→v1.4) — Foco: técnicas faltantes:**
- Corrigida quote Morph duplicada
- Adicionada seção 3.4: Soft Compression (GIST, ICAE, 500xCompressor, Survey)
- Adicionada seção 5.5: Fine-Tuning & Distillation
- Corrigida numeração 7.0→7.7, referência ICML inconsistente
- Opus 4 retirement dates adicionados
- Documento: 52,041 → 58,871 bytes. 27 técnicas.

**Rodada 5 (v1.4→v1.5) — Refinamento cirúrgico:**
- Corrigida numeração de subseções 12.x→13.x
- Corrigido "3 abordagens"→"4 abordagens"
- Prompt Compression Survey: autores (Li, Liu, Su, Collier) e venue (NAACL 2025)
- Matriz esforço×savings atualizada com Fine-Tuning e Soft Compression
- Documento: 58,871 → 59,059 bytes. 27 técnicas.

**Rodada 6 (v1.5→v1.6) — Última técnica ausente:**
- Adicionado StreamingLLM / Attention Sinks (Xiao et al., ICLR 2024)
- Documento: 59,059 → 59,759 bytes. 27 técnicas, 18 papers, 57+ fontes.

**Lições do processo de 6 rodadas:**
1. Bugs de consistência (contadores, numeração, matrizes) são os mais persistentes
   e só emergem após múltiplos patches — a verificação batch pós-edição é essencial
2. Autores ausentes na tabela de papers são fáceis de passar despercebidos;
   a regex `| — |` na tabela de fontes captura todos
3. Quando uma seção ganha uma subseção nova, o texto introdutório que menciona
   o contador ("3 abordagens") precisa ser atualizado manualmente
4. Matrizes derivadas (esforço×savings, aderência por caso de uso) são
   frequentemente esquecidas quando novas técnicas entram no quadro comparativo
5. O critério de parada realista para documentos de pesquisa abrangentes
   (>15 técnicas, múltiplos domínios) é 4-6 rodadas, não 2-3

## Exemplo de Sessão Real (Maio 2026)

**Documento:** Catálogo de 21 oportunidades de fomento (~478 linhas markdown).

**Achados:**
- ❌ 2 erros factuais: valor FINEP (R$10M → R$5-40M), MOVER ambíguo
- ⚠️ 3 imprecisões: LABICOM como dono da infra, h-index sem fonte, PPGCA vínculo automático
- 📋 6 omissões: JUCESC 23/2026, Proeventos 18/2026, 4 itens da tabela sem seção detalhada
- 🎯 4 melhorias de usabilidade: sem checklist, sem guia de leitura, sem matriz esforço-retorno, sem visão 2027

**Ações aplicadas:** 8 patches, documento expandido de 478 para 583 linhas.
Versão atualizada de 1.0 para 1.1.

# Busca de Editais e Fomento no Brasil

## Ativação
Sempre que a tarefa envolver busca de editais, bolsas de pesquisa, fomento à
inovação, ou oportunidades de financiamento acadêmico no Brasil.

## Pré-requisito: Carregar Perfis dos Pesquisadores

ANTES de buscar editais, ler o CV Lattes ou currículo de cada pessoa envolvida.
Identificar intersecções de área entre os perfis para ranquear editais por
aderência. Exemplo: Prof. Gilmário (processamento de imagens) + Gustavo
(TensorFlow, OpenCV, C++) = editais de IA aplicada e visão computacional.

## Agências por Tier

| Tier | Agência | Escopo | Portal |
|------|---------|--------|--------|
| Federal | CNPq, CAPES, FINEP | Nacional | gov.br |
| Estadual | FAPESC (SC), FAPESP (SP), etc. | Estadual | fapesc.sc.gov.br |
| Institucional | UDESC (PROPPG, Centros) | Universidade | udesc.br |
| Indústria | EMBRAPII, SENAI, MOVER/Rota 2030 | Empresa-ICT | embrapii.org.br |
| Corporativo | NVIDIA, Google, Microsoft | Global | sites próprios |
| Internacional | Horizonte Europa (via FAPESC) | UE-Brasil | fapesc.sc.gov.br |

## Queries Padrão

Para cada agência, disparar buscas paralelas:

```
FAPESC: "FAPESC editais abertos 2026 bolsas pesquisa inovação"
CNPq: "CNPq editais abertos 2026 bolsas mestrado iniciação científica"
CNPq: "CNPq chamada universal 2026 edital aberto MCTI"
FINEP: "edital FINEP 2026 inovação inteligência artificial pesquisa empresas"
CAPES: "CAPES editais 2026 bolsas pesquisa pós-graduação computação"
UDESC: "UDESC edital interno pesquisa 2026 bolsas PRODIP PIBIC"
EMBRAPII: "Embrapii edital 2026 inteligência artificial visão computacional"
SENAI: "SENAI edital inovação indústria 2026 pesquisa desenvolvimento"
Corporativo: "NVIDIA academic grant 2026" / "Google academic research awards 2026"
```

## Extração de Dados

Para cada edital encontrado, extrair com `web_extract`:
- Número do edital e nome do programa
- Agência financiadora
- Prazo de submissão (data exata)
- Tipo de apoio (bolsa, auxílio, subvenção, premiação)
- Valor/recursos envolvidos
- Quem pode submeter (elegibilidade institucional E individual)
- Áreas temáticas cobertas
- Link para o edital completo

## Estrutura da Resposta

### 1. Tabela Resumo
Colunas: #, Edital/Programa, Agência, Prazo, Tipo, Recurso, Quem Atua, Prioridade.

### 2. Detalhamento por Oportunidade
Para cada oportunidade com prioridade URGENTE ou MÉDIA:
- Descrição
- Elegibilidade (institucional + individual)
- Como Atuar (passos concretos, distinguindo papel de cada pessoa)
- Estratégia Recomendada
- Prazo exato

### 3. Plano de Ação Cronológico
Tabela com ações por semana/mês, responsável, e entregável.

### 4. Recomendações Estratégicas
- Funding stack (sobreposição de fontes)
- Oportunidades de curtíssimo prazo (checklist)
- Matriz esforço vs. retorno

### 5. Contatos e Links
Tabela com órgão, site, e-mail, telefone.

## Pitfalls Específicos de Editais Brasileiros

### Elegibilidade Institucional ≠ Elegibilidade Individual
Sempre verificar AMBAS. Um pesquisador pode ser elegível, mas a instituição
dele não. Exemplos de armadilhas:

1. **ACAFE (FAPESC 16/2026):** A ACAFE congrega FUNDAÇÕES educacionais
   (UNOESC, UNIVALI, FURB, UNESC). Universidades ESTADUAIS como UDESC NÃO são
   membros. Erro comum: assumir que "universidade catarinense = membro ACAFE".

2. **CNPq PCI (12/2026):** O Programa de Capacitação Institucional é exclusivo
   para ICTs vinculadas ao MCTI (INPE, INPA, LNCC, etc.). Universidades
   estaduais como UDESC NÃO são elegíveis, mesmo tendo pesquisadores
   qualificados.

3. **EMBRAPII:** A ICT precisa estar CREDENCIADA como Unidade EMBRAPII, ou
   atuar como parceira de uma unidade credenciada. Não basta ter competência
   técnica — o credenciamento é um processo à parte.

4. **FAPESC vs FAPESP vs Outras:** Cada FAP estadual tem regras próprias.
   Pesquisadores de SC só podem submeter à FAPESC (não à FAPESP), a menos
   que o edital seja explicitamente multi-estadual.

### Portais com JS Pesado
- `gov.br/cnpq` tem loading dinâmico — às vezes `web_extract` retorna vazio.
  Usar `web_search` com `site:gov.br` como fallback.
- `finep.gov.br` usa frames — buscar no portal ou em sites espelho como
  ufsm.br/proinova.
- `fapesc.sc.gov.br` funciona bem com `web_extract`.

### Editais Encerrados como Referência
Editais encerrados recentemente são úteis para:
- Estimar valores e faixas de financiamento
- Identificar padrões de calendário (ex: PIBIC sempre em ago-set)
- Preparar propostas com antecedência para o próximo ciclo
Sempre marcar claramente como "ENCERRADO — referência para próxima edição".

### Validação de Prazos
- Data de PUBLICAÇÃO ≠ data de SUBMISSÃO. O prazo de submissão geralmente
  abre alguns dias após a publicação e fecha 30-60 dias depois.
- Verificar a data no corpo do edital (PDF), não apenas na página de resumo.
- Para editais "previstos", basear-se em calendários históricos e sinalizar
  com "[?] Data prevista — confirmar quando publicado".

## Checklist de Due Diligence para Pesquisadores (3 Perguntas-Chave)

Ao apresentar editais para um pesquisador, estas 3 perguntas SEMPRE surgem e
DEVEM ser respondidas preventivamente no documento:

1. **O que obrigatoriamente tem que ser entregue?** (entregáveis)
2. **Existe valor que o proponente/ICT tem que entrar?** (contrapartida financeira)
3. **Há bolsa para o coordenador/orientador?** (bolsa coordenação)

### Regra Sistêmica (vale para TODOS os mecanismos de fomento brasileiros)

**Nenhum edital brasileiro (CNPq, CAPES, FINEP, FAPESC, EMBRAPII) oferece
"bolsa de coordenação".** O coordenador é um pesquisador com vínculo
institucional, remunerado pela instituição. Bolsas são para alunos (IC,
mestrado, doutorado) ou pesquisadores em formação (PDJ, DTI, AT).

A ÚNICA exceção parcial é a bolsa PQ (Produtividade em Pesquisa) do CNPq,
que é individual por mérito, não vinculada a projeto específico.

### Padrões de Contrapartida por Agência

| Agência/Edital | Contrapartida Financeira? | Quem Paga? |
|---|---|---|
| CNPq Universal | ❌ Não exige | — (ICT entra com contrapartida econômica: salários, infra) |
| CNPq PIBIC | ❌ Não exige | — (bolsa 100% CNPq, orientador voluntário) |
| CAPES (bolsas PPG) | ❌ Não exige | — (bolsa 100% CAPES) |
| FAPESC (bolsas PDIG) | ❌ Não exige | — (recurso 100% agência/parceiro) |
| FAPESC (subvenção econômica) | ⚠️ Sim | EMPRESA proponente (não a ICT). % varia por edital |
| EMBRAPII | ⚠️ Sim, da empresa | 1/3 EMBRAPII + 1/3 empresa (financeiro) + 1/3 ICT (econômico OK) |
| FINEP (subvenção) | ✅ Sim, da empresa | 5-20% do valor total conforme porte da empresa. ICT não paga |
| Horizonte Europa + FAPESC | ❌ ICT isenta | FAPESC cobre contrapartida brasileira; UE financia consórcio |
| Grants corporativos | ❌ Não | Doação (NVIDIA, Google) |

### Padrões de Entregáveis

- **CNPq:** Relatório de Execução do Objeto (REO) em até 60 dias pós-vigência
  + prestação de contas financeira + artigos + formação RH
- **CAPES:** Relatórios semestrais + final + dissertação/tese
- **FAPESC:** Relatórios semestrais com parecer do coordenador + relatório
  final + contrapartida social (monitoria em eventos, cadastro consultor ad hoc)
- **EMBRAPII:** Conforme Manual de Operação + produto/processo desenvolvido
- **FINEP:** Relatórios periódicos + produto inovador (TRL 3→8)
- **PIBIC:** Relatório parcial (6m) + final (12m) + seminário IC

### Como Responder no Documento

Incluir uma seção dedicada com:
1. Tabela síntese (3 colunas: pergunta + resposta curta)
2. Tabelas por edital com marcadores ✅/❌/⚠️
3. Conclusão destacando que a ICT só entra com contrapartida ECONÔMICA

Consultar `references/brazilian-funding-mechanics.md` para exemplos completos
de cada edital.

---

## Exemplo de Sessão Real (Maio 2026)

**Contexto:** Prof. Gilmário (UDESC/DCC/LAPIS, processamento de imagens) +
Gustavo (graduando BCC, IA/visão computacional/C++). Busca de editais para
submissão conjunta.

**Resultado:** 26 oportunidades em 6 tiers (federal, estadual, institucional,
indústria, corporativo, internacional). 23 incluídas no documento final, 3
excluídas por não-elegibilidade (ACAFE, PCI, PROSUL encerrado).

**Lições aprendidas:**
1. Sempre cruzar elegibilidade institucional ANTES de listar
2. A FAPESC é a principal fonte para pesquisadores de SC
3. UDESC tem programas internos subutilizados (PRODIP, PROBIC)
4. Grants corporativos (NVIDIA, Google) são contínuos e complementares

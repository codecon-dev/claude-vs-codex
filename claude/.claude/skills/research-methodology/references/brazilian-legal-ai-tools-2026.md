# Domínio: Ferramentas de IA Jurídica Brasileira (2026)

Conhecimento compilado durante pesquisa intensiva para relatório técnico
(31/mai/2026, 44 fontes, 4 iterações de melhoria). Use como ponto de
partida para qualquer tarefa de avaliação de ferramentas de IA para
pesquisa de jurisprudência no Brasil.

## Taxonomia Arquitetural

Toda ferramenta de IA jurídica se enquadra em uma destas categorias,
com implicações diretas no risco profissional do advogado:

| Categoria | Descrição | Risco Alucinação | Risco Profissional |
|---|---|---|---|
| A - Recuperação Pura | IA otimiza busca, resultado = decisões REAIS | ZERO | MÍNIMO |
| B - Híbrida (Busca + Fontes) | IA gera texto analítico com fontes vinculadas | BAIXO | BAIXO |
| C - Geração com RAG | IA cria texto com base em documentos reais | MODERADO A ALTO | ALTO |
| D - Geração Pura | LLM genérico sem base jurídica especializada | ALTO | PROIBITIVO |

**Regra de ouro:** Ferramentas de Categoria A (recuperação) protegem o
advogado; Categorias C e D o expõem a risco disciplinar. A arquitetura
da ferramenta é o fator determinante de segurança, não o marketing.

## Framework Regulatório (2026)

### CNJ Resolução 615/2025 (vigente desde jul/2025)
- **Art. 19, §3º, II:** IA é instrumento AUXILIAR — vedada decisão autônoma.
  Magistrado permanece integralmente responsável.
- **2 níveis de risco** (baixo/alto), não 3 como algumas fontes reportam
- **CNIAJ:** Comitê Nacional de IA do Judiciário para governança
- **Transparência:** Partes têm direito de saber quando IA foi usada.
  Vedada IA "invisível".
- **Fonte primária:** atos.cnj.jus.br/atos/detalhar/6001
- **Análise autoritativa:** TJDFT (tjdft.jus.br, análise de Tiago Carneiro Rabelo)

### OAB Recomendação 001/2024 (11/nov/2024)
- **Item 2:** Escolher ferramentas que impeçam uso de dados para treinamento
- **Item 3.2, 3.7:** Advogado responsável por revisar INTEGRALMENTE resultados
- **Item 3.6:** Sócios responsáveis por supervisionar estagiários
- **Art. 77 CPC:** Violação = ato atentatório à dignidade da justiça
- **Art. 80 CPC:** Litigância de má-fé — multa de até 5% sobre valor da causa
- **Item 4.1–4.3:** Consentimento do cliente OBRIGATÓRIO, por escrito

### Casos Judiciais Emblemáticos
- **STJ, HC 1.094.270 (19/mai/2026):** Min. Schietti — 16/16 citações
  fabricadas por IA. Ofício à OAB. Advogado não pode culpar ferramenta.
- **TRT-2, 1001128-84 (fev/2026):** Multa de 5% + ofício OAB-SP.
  "Culpa dos estagiários" rejeitada pelo relator.
- **STF:** Jurisprudência fabricada por IA = ato de má-fé processual

## Ferramentas Principais (Score Ponderado)

| Ferramenta | Cat. | Score | Preço (a partir) | Destaque |
|---|---|---|---|---|
| Thomson Reuters | C | 4.3 | Enterprise | ERP + IA integrados |
| Jurisprudências.ai | A | 4.0 | < Jus IA | Risco ZERO de alucinação |
| Locus.IA | C | 4.0 | R$ 249,90 | Air-gapped (offline) |
| InteliLaw | C | 3.9 | Não divulgado | Rastreabilidade ponta a ponta |
| Advogando.AI | Auditor | 3.9 | — | Protocolo Anti-Alucinação Jur® |
| Perplexity Pro | B | 3.5 | ~R$ 110 | Fontes verificáveis |
| Turivius/GPTuri | C | 3.3 | Não divulgado | Pesquisa + jurimetria |
| ChatADV | C | 2.9 | ~R$ 97 | WhatsApp integrado |
| Jus IA | C | 2.3 | R$ 138,90 | **ALTO risco documentado** |

## Ferramenta com Risco Documentado de Alucinação

**Jus IA (Jusbrasil):** Múltiplas reclamações no Reclame Aqui (ago/2025–mai/2026).
Sistema de validação "confirmada"/"suspeita" apenas checa existência do
número na base, NÃO verifica conteúdo. NÃO recomendar para pesquisa de
jurisprudência sem verificação manual exaustiva.

## Stack Recomendado para Segurança Máxima

1. **Jurisprudências.ai** — pesquisa primária (recuperação, risco zero)
2. **Advogando.AI** — auditoria de citações (3 camadas, 15 domínios oficiais)
3. **Locus.IA Air-Gapped** — redação de peças com IA offline (se necessário)

## Critérios de Avaliação (8 dimensões, pesos)

| Dimensão | Peso |
|---|---|
| Confiabilidade | 30% |
| Auditabilidade | 20% |
| Cobertura de tribunais | 15% |
| Funcionalidades | 10% |
| LGPD/Sigilo | 10% |
| Transparência | 5% |
| Maturidade | 5% |
| Custo-benefício | 5% |

## Armadilhas na Avaliação de Ferramentas

- **"Base de treinamento em jurisprudência real" NÃO elimina alucinação.**
  O problema é a arquitetura generativa, não a base de treinamento.
  Ferramentas como ChatADV e Jus IA treinam em dados reais mas ainda
  podem fabricar citações.

- **RAG reduz mas NÃO elimina alucinação.** O modelo ainda pode combinar
  informações incorretamente, interpretar erroneamente o alcance de um
  julgado, ou gerar citações plausíveis mas falsas.

- **"Validação automática" insuficiente.** Checar existência de número
  na base ≠ verificar conteúdo da citação.

- **"Revisão humana" declarada ≠ revisão real.** STJ (Schietti, 2026):
  advogado alegou ter revisado, mas 16/16 citações eram falsas.

## Fontes-Chave para Pesquisas Futuras

- atos.cnj.jus.br/atos/detalhar/6001 — CNJ 615/2025 texto oficial
- oab.org.br/noticia/62704 — OAB Rec. 001/2024
- tjdft.jus.br — Análise autoritativa da CNJ 615
- jurisprudencias.ai/blog — Comparativos técnicos
- conjur.com.br — Cobertura jornalística de casos
- reclameaqui.com.br — Relatos de usuários sobre Jus IA
- stj.jus.br — Decisões oficiais sobre IA

---

*Compilado em 31/mai/2026. Atualizar com novos desenvolvimentos
regulatórios e novas ferramentas a cada 3-6 meses.*

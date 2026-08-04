# Exemplo: Revisão Crítico-Avaliativa para CNSM 2026

**Contexto:** Artigo "Open-Weight Large Language Models for Pre-Deployment Security Assurance of Hyperledger Fabric Chaincodes" avaliado para CNSM 2026.

**Tema CNSM 2026:** "Evolving Network and Service Management: From Automation to Agentic Intelligence"

## Lições Aprendidas

### 1. Fit temático é o primeiro filtro
CNSM é sobre gerenciamento de redes e serviços. O artigo era sobre segurança de código blockchain. A conexão existia pelos tópicos "Distributed Ledger Technology" e "Generative AI and LLMs", mas a contribuição central não era sobre gerenciamento — era sobre detecção de vulnerabilidades.

**Sinal de alerta:** se o artigo poderia ser submetido a 3+ venues diferentes sem reformulação, o fit com cada um deles é fraco.

### 2. Baseline correta muda o veredito
O artigo comparava LLMs contra go vet e staticcheck, que são ferramentas genéricas Go (não de segurança). O baseline correto era HFCCT (Li et al. 2022), uma ferramenta dedicada que cobre 15/17 categorias da mesma taxonomia e roda em segundos.

**Ação:** sempre pesquisar se existe ferramenta dedicada na área-alvo antes de definir baseline.

### 3. Dados de validação podem contradizer claims do artigo
O artigo reportava Precision ~51% para GLM-5.2. Os dados brutos de validação mostravam 26/56 = 46% (ou 51% excluindo 5 OS findings — classificação subjetiva). A diferença de 5% é pequena, mas a dependência de classificação subjetiva para chegar ao valor reportado é um problema metodológico.

**Ação:** sempre comparar números do artigo contra dados brutos de validação antes de aceitar claims.

### 4. "Caro" pode significar apenas "uma parte é cara"
Usuário achou que teria que refazer o pipeline LLM inteiro (caro em API credits). A correção era executar HFCCT (gratuito, determinístico, segundos por chaincode). A confusão surgiu porque o usuário assumiu que "rodar HFCCT no mesmo corpus" exigiria re-executar os LLMs.

**Ação:** quando o usuário disser "saiu caro", verificar se a correção necessária é realmente na parte cara ou em uma parte gratuita que ele não considerou.

### 5. Nemotron foi o melhor modelo mas foi excluído por licença
127 findings (vs. 19-56 dos modelos da avaliação principal), maior cobertura de categorias. Excluído porque NVIDIA não liberou os pesos sob licença permissiva. Isto criou uma ambiguidade: o artigo mencionava Nemotron em todas as tabelas como "reference run" mas não o incluía nas métricas agregadas.

**Ação:** modelos excluídos por critério devem ser removidos COMPLETAMENTE ou incluídos com ressalva — o meio-termo (tabelas separadas + menção no texto agregado) enfraquece a narrativa.

### 6. Cross-model convergence como proxy frágil
Todos os 5 modelos emitiram o mesmo FP sistemático (phantom read em atb-queries). A causa raiz não era variabilidade estocástica — era gap de conhecimento de domínio (MVCC semantics). Isto mostra que convergência entre modelos não é evidência de correção.

**Ação:** FPs sistemáticos merecem análise de causa raiz, não apenas reporte de "convergência não é confiável." Se todos os modelos erram da mesma forma, o problema é de representação do conhecimento, não de confiabilidade do LLM.

## Seções que funcionaram bem na revisão

1. **Verificação de dados brutos contra claims do artigo** — confrontar tabelas do artigo contra relatórios de validação reais
2. **Classificação MORTAL/ALTO/MÉDIO/BAIXO** — ajudou o usuário a priorizar
3. **Alternativas de baixo custo** — oferecer opções concretas em vez de apenas apontar o problema
4. **Veredito final com venue alternativo** — mesmo que o artigo não sirva para CNSM, apontar para onde ele serve

## Referências utilizadas

- CNSM 2026 CFP: https://www.cnsm-conf.org/2026/cfp.html (lido via browser em 26/06/2026)
- Dados de validação: `results/relatorio-validacao-glm52-2026-06-23.md` (46% Precision para GLM-5.2)
- Comparativo SAST vs LLM: `results/sast-vs-llm-comparativo-2026-06-23.md` (260 findings, 0 SAST security findings)
- HFCCT: https://github.com/bugfrog1024/HFCCT (ferramenta gratuita, Go + Python, 2022)

# Hyperledger Fabric Chaincode Security — Research Landscape (Jun 2026)

Compilado durante sessão 2026-06-02 (Gustavo Michels de Camargo + Prof. Glauco Scheffel, UDESC).
Atualizado durante sessão 2026-06-03 — 1ª rodada: busca profunda com 3 strings (+11 papers, +3 ferramentas).
Atualizado durante sessão 2026-06-03 — 2ª rodada: ângulos complementares (+14 papers, +3 ferramentas). Total: ~45 referências.
Atualizado durante sessão 2026-06-04 — 3ª rodada: pesquisa exaustiva multi-source (+18 papers, +5 refs técnicas). Total: ~60 referências.

## Gap Científico Confirmado

- Literatura de LLM + smart contract security é dominada por Ethereum/Solidity
- **Zero papers** aplicando LLMs à detecção de vulnerabilidades em chaincodes Hyperledger Fabric
- ACM Computing Surveys (Sheng et al., Nov 2025) confirma: foco é C/C++, Java, Solidity — Fabric é ausente
- SecLens (arXiv:2604.01637): 12 modelos, 406 tarefas, 10 linguagens — nenhuma delas Go/chaincode
- Steenhoek et al. (ICLR 2025, arXiv:2403.17218): SOTA LLMs atingem apenas 54.5% balanced accuracy em vuln detection; scaling NÃO resolve
- Survey "How far have we been" (ACM/ICST 2025): cobre toda a literatura LLM+vuln detection — Fabric/Go ausente
- "From Large to Mammoth" (NDSS 2025): testa Java e C/C++ apenas — Go ausente

## Papers-Chave Mapeados (2021-2026) — ~45 referências

### Específicos de Fabric (8 papers)
1. HFContractFuzzer (Ding et al., 2021) — fuzzing em chaincodes Go, arXiv:2106.11210
2. Li et al. (EASE 2022) — framework symbex+AST, 15 chaincodes, 17 vulns catalogadas, 15 detectadas, precisão 91%, recall 100% **[Paper base]**
3. Chen et al. (ISSRE 2024) — privacy leakage em Fabric, dataset zm-stack/Chaincode
4. Detection of Read-Write Issues in Hyperledger Fabric Smart Contracts (ACM 2025) — static analysis via abstract interpretation, DOI: 10.1145/3672608.3707721
5. Detection of Phantom Reads in Hyperledger Fabric (Unipr, 2024) — formal methods para phantom reads
6. Chaincode Vulnerability Detection Based on Pre-Training Model (Shandong University, 2026) — Journal of Shandong University, Vol. 61(3), pp. 20-28, DOI: 10.6040/j.issn.1671-9352.9.2025.001
7. SC-SIF: Smart Contract Security Assessment Integrated Framework (IEEE 2022) — framework integração multi-técnica
8. AGTS: Automated Generation of Smart Contract Test Suites for Hyperledger Fabric (Nature Scientific Reports, 2025) — symbolic execution + fuzz testing, DOI: 10.1038/s41598-025-14218-2
9. ⭐ **Park & Yang (2026)** — \"Privacy-Preserving Anomaly Detection in Hyperledger Fabric Chaincode Using Compact Local Transformer Models\". AANN 2026, IEEE. ÚNICO outro paper aplicando transformers a chaincodes. Usa sLM locais, não LLMs cloud. **[Confirma gap — paper mais próximo tem arquitetura diferente]**

### ⭐ CRÍTICOS — Reprodutibilidade & Não-Determinismo (3 papers)
9. **Nondeterminism in LLM Inference** (NeurIPS 2025 Oral, arXiv:2506.09501) — Até 9% variação em accuracy e 9.000 tokens de diferença por GPU count/tipo/batch size. DeepSeek-R1-Distill-Qwen-7B testado. Causa: não-associatividade FP. Propõe LayerCast. **[Fundamental para justificar múltiplas rodadas]**
10. **TBIK: Tree-Based Invariant Kernels** (2025, arXiv:2511.17826) — Extensão do NeurIPS 2025. Resolve não-determinismo entre diferentes Tensor Parallel sizes. Kernels em Triton integrados com vLLM e FSDP. Bit-wise idêntico entre TP sizes. **[Complemento direto ao paper NeurIPS 2025 — cobre batch invariance + TP invariance]**
11. **Agent Behavioral Reproducibility** (2026, arXiv:2605.28840) — \"How Consistent Are LLM Agents?\". Padrão \"structural consistency, parametric variance\": TSS=0.87 (tool sequence) vs AC=0.69 (arguments). TSS prediz sucesso (d=0.81). 60% da divergência nos primeiros 2 passos. **[Métricas TSS/AC aplicáveis ao design experimental]**
12. **SEC-bench** (NeurIPS 2025, arXiv:2506.11791) — Framework automatizado de benchmarking. $0.87/instância. PoC gen max 18.0%, patching max 34.0%. github.com/SEC-bench
13. **SCONE-bench** (Anthropic/MATS, 2025) — 405 contratos explorados 2020-2025. Métrica em dólares. Opus 4.5: 65% sucesso.

### ⭐ Ground Truth & Metodologia de Injeção (5 papers — Sessão 11/jun/2026)
**Problema:** SAST baseline executado em 5 chaincodes oficiais Fabric revelou zero vulnerabilidades confirmadas — ground truth esparso inviabiliza métricas RR/AR/CRR. Pesquisa focada em como a literatura resolve este problema.

14. ⭐ **FORGE** (Chen et al., ICSE 2026, arXiv:2506.18795) — Framework LLM-driven para construção automatizada de datasets de vulnerabilidade. Pipeline: extrai vulnerabilidades de audit reports reais → classifica em CWE. 6.454 audit reports → 81.390 arquivos Solidity, 27.497 vulnerabilidades, 296 CWEs. **[Metodologia de extração automatizada — requer audit reports de chaincode, que são escassos]**
15. ⭐ **NVIDIA Project Marinade** (TheCyberArchive, 2026) — Synthetic Vulnerability Injection with LLM Agents. Arquitetura: skill-file approach → build-analyze-inject-validate loop → difficulty modes (easy/medium/hard). Injeta vulnerabilidades realistas e tunáveis em codebases reais. **[Diretamente aplicável — LLM agents podem injetar vulnerabilidades nos chaincodes existentes]**
16. ⭐ **DagVul** (Jiang et al., 2026, arXiv:2602.06687) — Framework que modela vulnerability reasoning como DAG. Identifica 12 systematic failure patterns. Benchmark com expert-curated causal reasoning. **[Evidência de que LLMs falham em raciocínio causal — justifica necessidade de ground truth deterministico]**
17. ⭐ **SecMutBench** (ICLR 2026) — 339 programas, 30 CWEs, 1.869 mutantes. Traditional mutation scores inflam LLM performance em 2.2×. Propõe Security Mutation Score (SMS). **[Evidência de que métricas tradicionais superestimam performance]**
18. **Hadzagic et al.** (IJCA 2026) — Balanced dataset synthetic: 71 vulnerabilidades, 30 pares secure/insecure. CodeBERT fine-tuned: 94.13% F1. **[Evidência de que datasets balanceados produzem resultados robustos]**

### LLM + Vulnerability Detection — Geral (10 papers)
12. **Steenhoek et al. (ICLR 2025)** — "To Err is Machine", arXiv:2403.17218. SOTA 54.5% balanced accuracy. Scaling não resolve. **[Paper fundamental para motivação]**
13. **Xiao et al. (2025)** — "Logic Meets Magic", arXiv:2501.07058. Prompt engineering reduz FP em 60%, mas recall cai para 13% em Solidity v0.8.
14. **Bu et al. (2025)** — "Enhancing SC Vuln Detection in DApps", arXiv:2504.05006. Fine-tuning Llama3-8B/Qwen2-7B → F1=0.83. 215 DApps, 4.998 contratos.
15. **VulInstruct** (2025) — "Specification-Guided Vulnerability Detection with LLMs", arXiv:2511.04014. Extrai especificações de segurança de vulns históricas. Encontrou CVE-2025-56538.
16. **LLMxCPG** (USENIX 2025, arXiv:2507.16585) — Code Property Graph + LLM para detecção context-aware.
17. **FocusVul** (2025, arXiv:2505.17460) — Context extraction para melhorar eficiência de LM-based vuln detection.
18. **LLMPFA** (2025, arXiv:2601.18844) — Reducing false positives in static bug detection with LLMs.
19. **The Semantic Trap** (2025, arXiv:2601.22655) — Fine-tuned LLMs podem aprender padrões funcionais em vez de causas raiz. Questiona validade de fine-tuning.
20. **VulDetectBench** (2024, arXiv:2406.07595) — 17 modelos, 5 tasks de dificuldade crescente. >80% accuracy em identificação, <30% em tarefas detalhadas.
21. **Explainable Vuln Detection** (2024, arXiv:2406.09701) — Estudo abrangente de capacidades de LLMs em detectar e explicar vulnerabilidades.

### LLMs + JavaScript/Polyglot Vulnerability (2 papers)
22. **ForgeJS/ArenaJS/JudgeJS** (2025, arXiv:2512.01255) — "LLMs Cannot Reliably Detect Vulnerabilities in JavaScript". Primeiro benchmark sistemático para JS. 3 princípios: comprehensiveness, no underestimation, no overestimation.
23. Integration of LLMs and Static Analysis for Security Vulnerability Detection (ScienceDirect, 2026) — abordagem híbrida LLM+SAST, DOI: 10.1016/j.cose.2026.104174

### Few-Shot & Prompt Engineering (2 papers)
24. **LFM: Few-Shot Example Selection** (NDSS 2026, arXiv:2510.27675) — Learn from Mistakes algorithm. Dificuldade de selecionar exemplos few-shot efetivos.
25. **LLMs for Code Vulnerability Detection** (DSN 2025) — GPT-4o, Gemini 2.0 Flash, Llama 3.1. Melhor F1=0.16 para identificar tipo. Patching 45.77% sucesso.

### Comparative Evaluation (1 paper)
26. **From Large to Mammoth** (NDSS 2025) — 10 modelos (LLaMA-2, CodeLLaMA, LLaMA-3, Mistral, Mixtral, Gemma, CodeGemma, Phi-2, Phi-3, GPT-4). Impacto de parâmetros, quantização, context window. Java e C/C++.

### Surveys & SLRs (4 papers)
27. Sheng et al. (ACM Computing Surveys, Nov 2025, arXiv:2502.07049) — "LLMs in Software Security"
28. **How far have we been** (ACM/ICST 2025) — Survey de TODOS os papers LLM+vuln detection. Acurácia média 62.8%.
29. **SLR: Detecting Software Vulnerabilities with LLMs** (2025, arXiv:2507.22659) — SLR abrangente.
30. **SLR: LLMs in Code Security — From Vulnerabilities to Remediation** (2026, arXiv:2412.15004) — Atualizada Março 2026.
31. **Label-Efficient CVD Mapping** (2025, arXiv:2604.00079) — 5 famílias label-efficient.

### Pitfalls & Critical Analysis (1 paper)
32. **Chasing Shadows: Pitfalls in LLM Security Research** (2025, arXiv:2512.09549) — LLMs não distinguem funções vulneráveis de patched.

### LLM + Smart Contract (Solidity/Ethereum — limitação)
33-40: SmartGuard, LLM-SmartAudit, ICBCTIS 2025, Forge (ICSE 2026), SecLens, Tailored Prompts, Weissberg Code Metrics, LLM-BSCVM
41. CASTLE (Tihanyi et al., arXiv:2503.09433) — 250 benchmarks C, 25 CWEs
42. COMPSAC 2026 (arXiv:2605.11163) — LLMs vs SAST

### Não-ArXiv / Paywall (rastreados mas não baixados)
- SV-TrustEval-C — IEEE S&P 2025 (structure & semantic reasoning evaluation)
- SmartLLMSentry — SSRN 2025 (comprehensive LLM smart contract framework)
- HCBERT — Hybrid pre-trained model for smart contract vulnerability detection
- Park & Yang (2026) — AANN 2026, IEEE (chaincode + transformers, apenas repo GitHub)
- Agent4Vul (Jie et al., 2025) — Science China Information Sciences, Springer paywall
- Taghavi Far & Feyzi (2025) — Intl J Info Security, Springer paywall
- Ni et al. (2025) — EMSE, Springer paywall

### Novos Benchmarks e Surveys (Sessão 2026-06-04)
- **TOSSS** (Damie et al., 2026, arXiv:2603.10969) — CVE-based benchmark, 14 modelos, security score 0-1, reproduzível
- **SafeGenBench** (Li et al., ByteDance, 2025, arXiv:2506.05692) — SAST + LLM-judge para código gerado
- **SecVulEval** (2025, arXiv:2505.19828) — Statement-level, F1 < 24%
- **SecTest-Eval** (2025) — Local exploit generation benchmark, GPT-4.1 56% sucesso
- **SecRepoBench** (2025, arXiv:2504.21205) — Repository-level, 58% → 28% degradação
- **CIPHER** (2025, arXiv:2602.01438) — Cryptographic vulnerability benchmark, 17 categorias
- **LLM-SmartAudit** (Wei et al., 2024, arXiv:2410.09381) — Multi-agent SC auditing
- **Ince et al.** (2025, arXiv:2504.04685) — Systematic review SC vuln detection with LLMs
- **Li et al.** (2025, arXiv:2504.11711) — \"Hitchhiker's Guide to Program Analysis Part II\"
- **Ni et al.** (2025) — EMSE, 7 RQs em 5 dimensões, LLMs têm eficácia limitada
- **CVE-Factory** (2025, arXiv:2602.03012) — Expert-level agentic tasks, LiveCVEBench

## Ferramentas SAST para Fabric (8 ferramentas)
- **revive^CC** (MIT, 6 vulns blockchain-specific, Go) — **executado 11/jun/2026: 0 vulns confirmadas em 5 chaincodes oficiais.**
- **gosec** (8.700+★, CII Best Practices, 50+ regras CWE) — **executado 11/jun/2026: 0 vulns em 5 chaincodes.**
- **PDChecker** (Apache-2.0, 15 regras Fabric-específicas) — fork do revive com `chaincode.toml`. 3 regras de privacy leakage + phantom read + pointer safety + overflow checks. Repo: `github.com/zm-stack/PDChecker`. **Executado 11/jun/2026: 210 warnings, 1 vuln confirmada (privacy-ret auction-dutch: transientBidJSON vaza em fmt.Errorf). >95% FP em unchecked-parameter e chaincode-pointer. Lição crítica: SEMPRE verificar achados SAST contra código fonte — 4/5 claims iniciais eram FP.**
- Chaincode Scanner (Chainsecurity, comercial, 9 riscos)
- UBF-ChaincodeScan (IEEE 2023, acadêmica)
- SC-SIF (IEEE 2022, framework de integração)
- **Chaincode Analyzer** (LF Decentralized Trust Labs, open source, ⚠️ archived)
- **ShieldContract** (Rust, Fabric + Solana)

## Categorias de Vulnerabilidade (Framework Unificado)
V1-V4: revive^CC (non-deterministic execution, world state, phantom reads, unsafe imports)
V5: Privacy Leakage (zm-stack/Chaincode)
V6-V10: OWASP SC Top 10 + Li et al. (access control, input validation, business logic, chaincode invocation, ledger manipulation)
V11-V13: OWASP SC Top 10 2026 novos — Price Oracle Manipulation, Flash Loan Attacks, Proxy & Upgradeability

## OWASP Smart Contract Top 10 — 2026
Atualizado com 3 novas categorias (SC03 Price Oracle, SC04 Flash Loan, SC10 Proxy/Upgradeability). Foco Solidity/EVM. Para Fabric/Go, categorias relevantes: SC01 (Access Control), SC02 (Business Logic), SC05 (Input Validation).

## Produção das Sessões
- Sessão 2026-06-02: documento completo ~/Documentos/pesquisa-exploratoria-chaincode-llm-2026.md (v1.5, 450 linhas, 20 referências)
- Sessão 2026-06-03 1ª rodada: busca profunda com 3 strings (~60 resultados brutos, 11 papers novos, 3 ferramentas)
- Sessão 2026-06-03 2ª rodada: ângulos complementares (~14 papers novos, 3 ferramentas, fontes: Awesome-LLMs-for-Vulnerability-Detection, NDSS, USENIX, NeurIPS)
- Sessão 2026-06-04 3ª rodada: pesquisa exaustiva multi-source (~18 papers, 13 PDFs baixados, 4 paywall). Fontes: arXiv, ACM, IEEE, Springer, Elsevier, MDPI, USENIX, NDSS, Nature, Semantic Scholar, Exa, Parallel MCP. Documento detalhado: ~/projeto-glauco/pdfs/novos-artigos-encontrados-2026-06-04.md
- Sessão 2026-06-04 4ª rodada (noite): venues não cobertos + Awesome-LLMs index + adversarial attacks. +9 papers (VulTriage, Synthesizing Multi-Agent Harnesses, QRS, Sifting the Noise, AgenticSCR, MulVul, VulnLLM-R, Du FSE adversarial, Elsayed Rust crypto)
- **FINAL: ~90 referências mapeadas (83 artigos baixados + 7 não-baixados), 82 PDFs em disco. Gap científico confirmado: apenas 2 papers (Ding 2021 fuzzing, Park 2026 sLM local) aplicam ML a chaincodes Fabric. NENHUM aplica LLMs frontier.**
- Total acumulado: ~90 referências mapeadas, 82 PDFs baixados em ~/projeto-glauco/pdfs/
- Atualizado em 8/jun/2026: +28 papers (14 ACM + 14 arXiv), auditoria de contagens (95→83 artigos únicos)
- Sessao 2026-06-11: SAST baseline completo executado nos 5 chaincodes oficiais (Projeto Glauco UDESC):
 - **revive-cc** (commit a67e8ab): 6 warnings, 0 vulns confirmadas
 - **gosec v2.21.4**: 4 warnings, 0 vulns
 - **PDChecker** (fork revive, 15 regras): 210 warnings, 1 vuln confirmada (privacy-ret auction-dutch)
 - **Total combinado: 224 warnings, 1 vuln, >210 FP.** Ground truth parcialmente esparso — requer injecao controlada.
 - **Licao SAST:** Verificar TODOS os achados contra codigo fonte. PDChecker reportou "privacy-ret" como return value leak; verificacao revelou que e vazamento em `fmt.Errorf` (mensagem de erro inclui `transientBidJSON`). 4/5 claims iniciais reclassificadas apos leitura de codigo.
 - **PoC injecao:** Metodologia CASTLE+Marinade validada — revive-cc detecta vulnerabilidades injetadas em high-throughput (range-over-map, goroutines). 2/3 classes confirmadas.
 - **zm-stack/Chaincode analisado:** 2002 chaincodes, 95 importam fabric-samples, sem ground truth rotulado. 4/10 amostra com potenciais vulnerabilidades.
 - **GoLiSA Benchmark Validation (Park & Yang 2026):** 464 files (32 VULN + 432 SAFE) com ground truth congelado. revive-cc TPR=93.8% (so perde C4/phantom read), TNR=66.0%. PDChecker TPR=100% mas TNR=1.2% (FP massivo). **gosec TPR=0% — irrelevante para chaincode.** Metodo e resultados em references/golisa-benchmark-sast-evaluation.md.
 - Documento principal: `~/projeto-glauco/selecao-chaincodes-experimento.md` (v7.0, 15 secoes, secao 6.7 com validacao externa).

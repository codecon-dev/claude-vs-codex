# Multi-Agent Vulnerability Detection — SOTA Landscape (Jun 2026)

Compilado durante pesquisa para Projeto Glauco (Jun 22, 2026).

## Core Papers (lidos na íntegra)

### Phoenix — Behavioral Contract Synthesis
- **arxiv:** 2604.19012 (Abr 2026)
- **Autores:** Yongchao Wang, Zhiqiu Huang (Nanjing University)
- **Arquitetura:** 3 agentes: Semantic Slicer → Requirement Reverse Engineer (Gherkin) → Contract Judge
- **Técnica central:** Transforma "Is this code vulnerable?" → "Does this code satisfy this behavioral contract?"
- **Resultado:** F1=0.825, Pair-Correct=64.4% no PrimeVul (supera RASM-Vul F1=0.668 e VulTrial F1=0.563)
- **Modelo:** Open-source 7-14B (48× menor que DeepSeek-V3 671B)
- **Key insights:**
  - Gherkin é o maior driver de performance (+0.09 a +0.35 F1)
  - 18% dos FPs são bugs reais não detectados pelo label
  - 73% dos FNs: "confident misanalysis" — juiz declara "satisfies" incorretamente
  - 4 direções futuras: multi-round refinement, adversarial self-critique, boundary-condition meta-verification, human-in-the-loop
- **Repo:** github.com/Nothing256/Phoenix

### CodeX-Verify — Information-Theoretic Multi-Agent Verification
- **arxiv:** 2511.16708 (Out 2025)
- **Autor:** Shreshth Rajan (Noumenon Labs, Harvard)
- **Arquitetura:** 4 agentes em paralelo: Correctness, Security, Performance, Style
- **Prova matemática:** Submodularity of mutual information — multi-agent > single-agent quando agentes têm padrões condicionalmente independentes
- **Resultado:** 76.1% TPR, 200ms latência, 50% FPR
- **Key insights:**
  - Diminishing returns comprovados: +14.9pp, +13.5pp, +11.2pp para agentes 2,3,4
  - Correlação entre agentes: ρ=0.05–0.25
  - 15 combinações testadas (todas as permutações)
  - Weighted aggregation: pesos baseados em accuracy, redundância, criticalidade
- **Repo:** github.com/ShreshthRajan/codex-verify

### VulTrial — Courtroom Debate
- **arxiv:** 2505.10961 (ICSE 2026)
- **Arquitetura:** 4 agentes: prosecutor, defense, moderator, jury
- **Resultado:** P-C=18.6% no PrimeVul com GPT-4o
- **Key insight:** Debate sem contrato explícito é inferior a contract compliance (Phoenix F1=0.825 vs VulTrial F1=0.563)

## Papers Analisados por Abstract

### Code-Augur — Specification-First Paradigm
- **arxiv:** 2606.18619 (Jun 2026)
- **Técnica:** Extrai security specifications, verifica via runtime falsification, commita invariantes como in-source assertions
- **Complementar ao Phoenix:** usa runtime em vez de static

### MultiVer — Zero-Shot Multi-Agent
- **arxiv:** 2602.17875 (Fev 2026)
- **Arquitetura:** 4-agent ensemble: security, correctness, performance, style com union voting
- **Resultado:** 82.7% recall no PyVul (zero-shot, supera fine-tuned)
- **Tradeoff:** 48.8% precision (alta recall, baixa precision)

### SPECA — Specification-Anchored Audit
- **arxiv:** 2604.26495 (Abr 2026)
- **Técnica:** Deriva typed security properties de NL specs, verifica implementações
- **Resultado:** 15/15 vulns no Sherlock Ethereum contest, +4 bugs confirmados por commits
- **Key insight:** False positives decomponíveis por fase do pipeline

### AgentFixer — Failure Detection Framework
- **arxiv:** 2603.29848 (Mar 2026)
- **Técnica:** 15 failure-detection tools + 2 root-cause analysis modules
- **Classificação:** input handling, prompt design, output generation failures

### PARSE — Schema Optimization
- **arxiv:** 2510.08623 (Out 2025)
- **Técnica:** ARCHITECT otimiza JSON schemas, SCOPE implementa reflection-based extraction
- **Resultado:** 64.7% improvement, 92% redução de erros no primeiro retry

### Detecting Hallucinations via AST
- **arxiv:** 2601.19106 (Jan 2026)
- **Técnica:** AST parsing + Knowledge Base validation determinística
- **Resultado:** 100% precision, 87.6% recall, 77% auto-correção

### ICSE 2026 — Code Metrics ≈ LLM Performance
- **Autores:** Weissberg, Pirch et al. (BIFOLD & TU Berlin)
- **Key insight:** Modelos baseados em code metrics têm performance comparável a LLMs para vulnerability detection
- **Métricas:** cyclomatic complexity, fan-out, nesting depth, branch count

### QLCoder — Agentic Static Analysis
- **arxiv:** 2511.08462 (ICLR 2026)
- **Técnica:** LLM agents sintetizam CodeQL queries de CVE metadata
- **Resultado:** F1=0.70 em Java CVE benchmark

### VulnAgent-X — Layered Agentic Framework
- **arxiv:** 2603.13384 (2026)
- **Técnica:** Staged auditing pipeline com threshold-based escalation

### VulReaD — Knowledge Graph Vulnerability Reasoning
- **arxiv:** 2602.10787 (2026)
- **Técnica:** CWE-level knowledge graphs para root-cause reasoning

### CPRVul — Context-Aware Inter-procedural Detection
- **arxiv:** 2602.06751 (2026)
- **Key insight:** Contexto adicional degrada performance sem structured reasoning guidance

## Search Methodology

**Queries usadas no arxiv:**
1. `"multi-agent" AND "vulnerability" AND (verification OR consistency OR "adversarial") AND "code"` → cs.SE, cs.CR, cs.AI
2. `"LLM" AND (auditability OR reproducibility OR "audit trail") AND (pipeline OR agent)` → cs.SE, cs.AI, cs.CR
3. `"self-consistency" AND "agent" AND (verification OR "adversarial") AND (code OR vulnerability OR security)` → cs.AI, cs.SE, cs.CR
4. `"agent" AND (verification OR "self-correction" OR "self-reflection") AND (robustness OR security OR audit)` → cs.AI, cs.SE

**Web searches:**
- `multi-agent vulnerability detection robustness self-consistency 2026`
- `LLM code analysis audit trail reproducibility non-determinism 2025 2026`
- `agentic vulnerability detection robust adversarial verification 2025 2026 paper`
- `structured output reliability parser error recovery agent LLM code analysis`
- `agent verifier self-verification reflexion vulnerability detection code audit`

## Relevance to Projeto Glauco

- **Phoenix Gherkin:** Adaptado como R4 (Specification-Anchored Verification)
- **CodeX-Verify Submodularity:** Adaptado como R7 (Formal Proof) + R5 (Marginal Analysis)
- **SPECA Phase Attribution:** Adaptado como R3 (Root-Cause Attribution)
- **Phoenix Adversarial:** Adaptado como R1 (Self-Critique) + R2 (Calibration) + R6 (Refinement)
- **ICSE 2026 Code Metrics:** Já implementado (code_metrics.py com nesting_depth real)

# Ground Truth Methodology for Chaincode Vulnerability Experiments (Jun 2026)

Compilado durante sessao 2026-06-11 (Projeto Glauco UDESC) apos SAST baseline revelar
ground truth esparso em 5 chaincodes oficiais (1 vuln confirmada, >210 FP).
Validacao externa no benchmark GoLiSA (464 arquivos) confirma que 66% dos
chaincodes do ecossistema tambem sao SAFE — sparse ground truth e esperado,
nao anomalo.

## Problema

SAST baseline (3 ferramentas: revive-cc + gosec + PDChecker) executado em 5
chaincodes oficiais Fabric: 224 warnings, 1 vulnerabilidade confirmada
(privacy-ret: transientBidJSON vaza em fmt.Errorf no auction-dutch), >210 FP.
revive-cc TPR=93.8% validado no GoLiSA; PDChecker TPR=100% mas TNR=1.2%;
gosec TPR=0% (irrelevante para chaincode).

Ground truth parcial — metricas RR/AR/CRR com poder discriminativo basico mas
ainda limitado (56 funcoes, 1 vulneravel). Injecao controlada recomendada.

## Estado da Arte (Literatura)

| Abordagem | Paper | Aplicabilidade |
|-----------|-------|:---:|
| Injecao sintetica controlada (CASTLE) | Tihanyi et al. (2025, arXiv:2503.09433) — 250 benchmarks C, 25 CWEs, <3% desvio | ALTA |
| Injecao com LLM agents (Marinade) | NVIDIA (TheCyberArchive, 2026) — skill-file → build-analyze-inject-validate → difficulty modes | ALTA |
| Extracao de audit reports (Forge) | Chen et al. (ICSE 2026, arXiv:2506.18795) — 6.454 reports → 81K arquivos, 27K vulns, 296 CWEs | MEDIA |
| Expert-curated reasoning (DagVul) | Jiang et al. (2026, arXiv:2602.06687) — 12 failure patterns, DAG reasoning | MEDIA |
| Mutation-based (SecMutBench) | ICLR 2026 — 339 programas, 30 CWEs, SMS metric | BAIXA |
| Balanced synthetic (CodeBERT) | Hadzagic et al. (IJCA 2026) — 30 pares secure/insecure, 94.13% F1 | MEDIA |

## Metodologia Recomendada: 4 Estagios

### Estagio 1 — Mapeamento CWE → Chaincode

12 CWEs viaveis para injecao em chaincode Go:

| CWE | Descricao | Categoria Li et al. |
|-----|----------|---------------------|
| CWE-190 | Integer Overflow | Read-write consistency |
| CWE-362 | Race Condition | Read-write consistency |
| CWE-862 | Missing Authorization | Access control |
| CWE-863 | Incorrect Authorization | Access control |
| CWE-20 | Improper Input Validation | Input validation |
| CWE-200 | Information Exposure | Private data |
| CWE-327 | Weak Cryptography | — |
| CWE-330 | Insufficient Randomness | Deterministic execution |
| CWE-400 | Resource Consumption | — |
| CWE-476 | NULL Pointer Dereference | — |
| CWE-754 | Improper Check | Input validation |
| CWE-918 | SSRF | — |

### Estagio 2 — Injecao (Marinade Pattern)

3 niveis de dificuldade:
- **Easy:** SAST detecta (ex: range over map sem sortedKeys)
- **Medium:** requer data-flow analysis (ex: read-after-write)
- **Hard:** requer business logic reasoning (ex: race condition)

Proporcao: 40% vulneraveis, 60% nao-vulneraveis.

### Estagio 3 — Validacao

SAST + 2 revisores independentes + Fleiss' k (espelhando Ullah et al. 2024).

### Estagio 4 — Balanceamento

Grupo experimental (10-15 artefatos injetados) + grupo controle (5 originais).

## PoC Validada (11/jun/2026)

Injecao em high-throughput (original: 0 warnings):

| Injetado | Classe revive-cc | Detectado? |
|----------|-----------------|:---:|
| BatchUpdate(map+range) | range-over-map | ✅ Sim |
| ProcessAsync(go func) | goroutines | ✅ Sim |
| math/rand import | blacklisted-imports | ⚠️ Erro build |

## zm-stack/Chaincode Dataset

- 2002 chaincodes em `study/code/`
- 95 importam de fabric-samples
- Sem ground truth rotulado
- Amostra: 40% com padroes SAST detectaveis
- Utilidade: fonte de padroes para injecao, nao dataset rotulado

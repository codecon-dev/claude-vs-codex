# Literature Improvement Workflow — Session Example

## Target Article

**Title:** "Open-Weight LLMs for Hyperledger Fabric Chaincode Security:
Complementarity, Coverage, and Limitations"
**Venue:** CNSM 2026
**File:** `Artigo/conference_101719.tex`
**Authors:** Scheffel, G.V., Camargo, G., et al. (UDESC/USP)

## Claims to Validate

1. First evaluation of open-weight LLMs for source-level HLF Go chaincode
2. SAST (go vet, staticcheck) produces zero security findings
3. Cross-model agreement does not imply correctness
4. RR/Precision/CRR metric framework separates reliability from correctness

## Search Axes Used

### Axis A: Smart Contract + LLM (15 papers, 5 relevant)
```
mcp_arxiv_search_papers(
  query="LLM OR large language model AND smart contract AND vulnerability detection AND multi-agent OR static analysis",
  categories=["cs.CR","cs.SE","cs.AI"],
  date_from="2025-06-01",
  max_results=15
)
```
Key finds: ParaVul (F1=0.94, Solidity), SmartFuzz (multi-agent fuzzing),
Decoupled SC Audits (0.6B-4B params beat 34B).

### Axis B: Multi-Agent + Vulnerability Detection (15 papers, 8 relevant)
```
mcp_arxiv_search_papers(
  query="multi-agent AND code review OR security analysis OR vulnerability AND LLM OR language model",
  categories=["cs.CR","cs.SE","cs.MA"],
  date_from="2025-09-01",
  max_results=15
)
```
Key finds: 3+1 Heterogeneous (2604.21282, AAMAS 2026), Argus (2604.06633),
MulVul (2601.18847), FORGE (2606.03453), FuzzingBrain V2 (2605.21779),
MAVM (2601.17762), VulnAgent-R2 (2603.13384).

### Axis C: Open-Weight LLMs + Code Security (15 papers, 5 relevant)
```
mcp_arxiv_search_papers(
  query="open-weight OR open source AND LLM AND code security OR vulnerability detection OR SAST",
  categories=["cs.SE","cs.AI"],
  date_from="2025-12-01",
  max_results=15
)
```
Key finds: 2606.11672 (open-source LLMs not yet SAST replacement),
2601.19239 (project-scale evaluation, low recall, high FDR),
Code-Augur (2606.18619, specification-first), AgentFloor (2605.00334),
"Sifting the Noise" (2601.22952, FP filtering 92% to 6.3%).

### Axis D: Hyperledger Fabric + Security (15 papers, 0 relevant on LLM)
```
mcp_arxiv_search_papers(
  query="Hyperledger Fabric AND chaincode OR security OR vulnerability OR static analysis",
  categories=["cs.CR","cs.SE"],
  date_from="2025-09-01",
  max_results=15
)
```
Result: ZERO papers combining HLF + LLM for vulnerability detection.
All HLF papers are about ZK-Rollups, PIR, access control, IoT.
Confirms the article's gap claim.

## Most Impactful Paper

**2604.21282** — "Strategic Heterogeneous Multi-Agent Architecture for
Cost-Effective Code Vulnerability Detection" (Wang, AAMAS 2026)

Why it matters:
- Establishes the evaluation standard: bootstrap 95% CI, McNemar's test,
  MCC, False Positive Rate per CWE
- Adversarial verifier with different model family improves precision
  +10.3pp (p < 1e-6)
- Shows SAST baseline MCC = 0 (directly supports article's SAST claim)
- Game-theoretic formalization of multi-agent verification
- Per-CWE FPR analysis (11% to 100%) reveals structural vs semantic
  vulnerability detection asymmetry
- Threats to Validity section structure (Internal/External/Construct)
- Cost analysis: $0.002/sample

## Papers Downloaded and Read in Full

1. 2604.21282 — 3+1 Heterogeneous (AAMAS 2026) — read completely
2. 2601.19239 — Project-Scale Empirical Study — read substantial portions
3. 2606.18619 — Code-Augur — read substantial portions
4. 2606.11672 — Open-Source LLM vs SAST — read completely
5. 2604.06633 — Argus — read completely
6. 2601.18847 — MulVul — abstract only (masked)
7. 2601.22952 — Sifting the Noise — abstract only (masked)
8. 2603.13384 — VulnAgent-R2 — abstract only (masked)
9. 2605.21779 — FuzzingBrain V2 — abstract only
10. 2606.03453 — FORGE — abstract only

## Improvement Report Structure

Generated report at `results/relatorio-melhorias-artigo-2026.md` with:
- 8 sections covering all article sections
- Priority levels (ALTA/MEDIA/BAIXA) with effort estimates
- Specific improvements: bootstrap CI on Precision, FPR per-category table,
  adversarial verifier specification, Threats to Validity section,
  cross-model agreement analysis, cost quantification
- 6 new BibTeX entries for references.bib

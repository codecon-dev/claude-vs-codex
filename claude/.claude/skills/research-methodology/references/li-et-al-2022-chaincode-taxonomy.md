# Li et al. (2022) — HLF Chaincode Vulnerability Taxonomy

**Reference:** Peiru Li, Shanshan Li, Mengjie Ding, Jiapeng Yu, He Zhang, Xin Zhou, Jingyue Li.
*A Vulnerability Detection Framework for Hyperledger Fabric Smart Contracts Based on Dynamic and Static Analysis.*
EASE 2022, June 13–15, Gothenburg, Sweden. ACM.
DOI: `10.1145/3530019.3531342`
Repo: `https://github.com/PerryLee69/HFCCT`
Paper ID (ACM): `3530019.3531342`

> **Role in Glauco project:** This paper provides the 17-vulnerability taxonomy used as ground truth
> (`\cite{Li:2022}`) in the article *Open-Weight LLMs for Static Security Analysis of Hyperledger Fabric
> Chaincodes*. The taxonomy is referenced in the HLF Analysis Skill system prompt and in the
> vulnerability injection methodology (CASTLE+Marinade mapping to Li categories).

---

## 17 Vulnerability Types (Table 1)

### Category A: Non-determinism from Language Instructions (IDs 1–6)

| ID | Vulnerability | Description |
|----|--------------|-------------|
| 1 | **Global Variable** | Global vars can be changed locally. If involved in ledger writes → inconsistent state across peers. |
| 2 | **Random Number Generation** | `rand()` yields different values per endorsing peer → divergent ledger state. |
| 3 | **System Timestamp** | `time.Now()` called at different instants per peer → non-deterministic endorsement. |
| 4 | **Map Structure Iteration** | Go map iteration order is non-deterministic. If iteration drives ledger writes → inconsistency. |
| 5 | **Reified Object Addresses** | Pointer values (memory addresses) depend on runtime environment → different across peers. |
| 6 | **Concurrency of Program** | Goroutines without proper synchronization → race conditions → non-deterministic execution. |

### Category B: Non-determinism from External Access (IDs 7–10)

| ID | Vulnerability | Description |
|----|--------------|-------------|
| 7 | **Web Service** | External API calls may return different results to different peers. |
| 8 | **External Library Calling** | Third-party libs may have non-deterministic behavior or side effects. |
| 9 | **System Command Execution** | `os/exec` results vary per peer environment. |
| 10 | **External File Accessing** | File system reads depend on peer-local state. |

### Category C: HF Platform-Specific (IDs 11–15)

| ID | Vulnerability | Description |
|----|--------------|-------------|
| 11 | **Range Query Risks** | `GetQueryResult()`, `GetHistoryForKey()` not re-executed during validation → phantom reads undetected. |
| 12 | **Field Declarations** | Fields in chaincode struct persist across transactions inconsistently (not every peer executes every tx). |
| 13 | **Cross-Channel Chaincode Invocation** | Invoking chaincode on different channel → no guarantee of data isolation. |
| 14 | **Read-Write Conflict** | `GetState` after `PutState` for same key in same tx returns pre-update value (HF doesn't support read-your-writes). |
| 15 | **Unchecked Input Arguments** | No bounds/validation on input → panic on out-of-bounds access. |

### Category D: Practical Experience (IDs 16–17)

| ID | Vulnerability | Description |
|----|--------------|-------------|
| 16 | **Unhandled Errors** | `_` used to discard error return values → silent failures. |
| 17 | **Golang Grammar Errors** | Unused imports, unused variables, incorrect assignments → compilation issues. |

---

## Detection Methods (Table 2)

### AST-Based (Static — 9 vulnerabilities)

High efficiency, low false negative, higher false positive. Applied to vulnerabilities with fixed syntactic patterns:

| ID | Vulnerability | Detection Rule |
|----|--------------|---------------|
| 7 | Web Service | Check imports: `net/http` |
| 8 | External Library | Check imports: `database/sql` and similar |
| 9 | System Command | Check imports: `os/exec` |
| 10 | External File | Check imports: blacklisted packages |
| 6 | Concurrency | Check AST for `GoStmt` nodes (goroutines) |
| 11 | Range Query | Check for `GetQueryResult()`, `GetHistoryForKey()`, etc. |
| 12 | Field Declarations | Check chaincode struct is empty (no fields) |
| 14 | Read-Write Conflict | Find `PutState` then `GetState` for same key in same function |
| 16 | Unhandled Errors | Check for `_` variable usage in assignments |

### Symbolic Execution-Based (Dynamic — 6 vulnerabilities)

Higher accuracy, lower efficiency. Applied to state-dependent vulnerabilities:

| ID | Vulnerability | Detection Approach |
|----|--------------|-------------------|
| 2, 3, 4 | Random/Timestamp/Map Iter | Execute same test case multiple times; compare ledger state consistency |
| 1 | Global Variable | Assign different values; execute multiple times; compare state |
| 15 | Unchecked Input | Generate empty/zero-value test cases; observe if panic occurs |
| 17 | Golang Grammar | Detected by running any unit test |

---

## HFCCT Architecture

Four components in the framework:

| Component | Language | Role |
|-----------|----------|------|
| `CCAST.go` | Go | Parses chaincode into AST via `go/ast`, `go/parser`, `go/token` |
| `CCSE.py` | Python | Symbolic execution — constraint collection, Z3 solving, test file generation |
| `CCSA.py` | Python | AST-based static vulnerability detection |
| `HFCCT.py` | Python | Orchestrator — invokes above components, generates final test report |

**Symbolic execution pipeline (6 steps):**
1. Extract Init/Invoke parameter lists
2. Solve constraints for Init → generate MockInit test code
3. Solve constraints for Invoke branches → generate MockInvoke test code
4. Solve constraints for functions called within Invoke branches
5. Randomly match MockInit+MockInvoke, shuffle order, generate test files
6. Execute each test file multiple times via MockStub, compare results, generate report

---

## Evaluation Results (15 chaincodes from GitHub)

| Metric | Value | Notes |
|--------|-------|-------|
| Precision | **91%** | 2 FP in "unhandled errors" (20/22 correct) |
| Recall | **100%** | 30 manually injected vulnerabilities, all detected |
| Avg. time | **68s** | Per chaincode (varies by complexity and branch count) |
| vs HFCContractFuzzer | 68s vs 13min+ | HFCCT faster and more effective on all 15 |

**Vulnerability distribution in wild (Figure 5):**
- Unhandled Errors: 45%
- Range Query Risks: 30%
- Random/Timestamp/Map Iteration: 15%
- Golang Grammar Errors: 10%

**2 vulnerabilities NOT detected by HFCCT:** Cross-Channel Invocation (13) and Reified Object Addresses (5).

---

## Key Design Decisions Relevant to LangGraph System

1. **Hybrid approach beats pure static or pure dynamic.** AST for syntactic patterns, symbolic execution for state-dependent bugs.
2. **LLMs can substitute symbolic execution.** The 6 dynamic-detection vulnerabilities require understanding of program semantics — exactly what LLMs excel at. The 9 AST-based vulnerabilities are mechanical and should stay as static rules.
3. **MockStub enables offline testing.** No Docker/Fabric network needed — unit tests run locally against in-memory key-value store.
4. **10 executions per test case** — documented need for stability measurement (aligns with Yuan et al. 2025 on LLM non-determinism).
5. **Ground truth methodology:** Manual injection of 30 vulns into random chaincodes for recall measurement.

---

## Mapping to Glauco Project

| Li et al. Concept | Glauco Project Equivalent |
|-------------------|--------------------------|
| 17-vuln taxonomy | Ground truth (`\cite{Li:2022}`) in HLF Analysis Skill system prompt |
| AST rules (9 vulns) | SAST baseline (revive-cc, gosec) |
| Symbolic exec (6 vulns) | LLM Auditor node in LangGraph pipeline |
| HFCCT orchestrator | LangGraph StateGraph with 4 nodes |
| MockStub unit tests | 10-run stability protocol (temp=0) |
| Manual vuln injection | CASTLE + Marinade injection pipeline |
| 2 human reviewers | Fleiss' k validation |

---

## File Locations

- PDF: `/home/gus/projeto-glauco/3530019.3531342.pdf`
- Markdown: `/home/gus/projeto-glauco/3530019.3531342.md` (724 lines, 57 KB)
- Source: `/home/gus/pdf2md/inputs/3530019.3531342.pdf`

**Verification status:** [V] Paper read in full (all 724 lines of markdown conversion, cross-referenced against PDF). All claims above sourced from the paper text. No DOI fabrication — DOI confirmed from paper header.

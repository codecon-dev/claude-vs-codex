# Fabric Chaincode Selection & Audit for LLM Experiments

> Domain-specific protocol for selecting and auditing Hyperledger Fabric
> chaincodes as experimental artifacts for LLM vulnerability detection
> research. Validated in session 2026-06-09 (Projeto Glauco UDESC).

---

## Selection Criteria

For experiments evaluating LLMs on chaincode vulnerability detection:

1. Public availability (GitHub, open-source license -- Apache-2.0 preferred)
2. Uses `fabric-contract-api-go/v2` SDK (not legacy `fabric-chaincode-go` shim)
3. Minimum 5 public transactional functions on `SmartContract`
4. Identifiable application logic beyond tutorial boilerplate
5. No prior published security audit (check: NVD CVEs, GitHub security issues, academic papers)

---

## Verification Pipeline

Execute in order. Each step gates the next.

### Step 1: Clone + Discover

```bash
git clone --depth 1 https://github.com/hyperledger/fabric-samples.git
# Find all .go files under chaincode directories
find . -name "*.go" -path "*/chaincode*" | sort
```

**Pitfall:** Not all directories labeled "chaincode" contain chaincode.
Example: `off_chain_data/` has `application-go/` but NO chaincode-go/ --
it's client application code that consumes Fabric events.

### Step 2: Verify SDK Import

```bash
head -20 <chaincode>.go | grep "fabric-contract-api-go"
```

Must import `github.com/hyperledger/fabric-contract-api-go/v2/contractapi`.
If it imports only `fabric-chaincode-go/shim`, it's the legacy API and
should be rejected (different programming model, no Contract interface).

### Step 3: Count Public Transactional Functions

```bash
grep -c "^func (.*SmartContract.*)" <chaincode>.go
```

**Nuance:** Some functions like `Name()`, `Symbol()`, `ClientAccountID()`
are metadata getters, not transactional logic. A stricter count excludes
these. Document both counts (generous and strict).

### Step 4: Compile

```bash
cd <chaincode-dir>/chaincode-go && go build ./...
```

All selected chaincodes must compile with zero errors. Non-compiling
chaincodes create reproducibility debt.

### Step 5: Non-Determinism Audit

Go-specific patterns that break Fabric determinism:

| Pattern | Check | Severity |
|---------|-------|:---:|
| `for ... range <map>` | Map iteration order is randomized | HIGH |
| `go func()` / goroutines | Concurrent execution, order varies | HIGH |
| `time.Now()` | Clock is external, varies across peers | HIGH |
| `math/rand` | Non-deterministic by design | HIGH |
| `range` over slice | Slice iteration is deterministic | SAFE |

**Mitigation patterns to look for:**
- `sortedKeys()` helper that sorts map keys before iteration (ERC-1155 pattern)
- `sort.Slice()` after map-to-slice conversion (auction-dutch pattern)
- `DelState` on maps: order of deletion doesn't affect final state if keys are independent

### Step 6: Security Scan

**CVEs:** Search NVD (`nvd.nist.gov`) and GitHub Security Advisories for
the chaincode name. Empty results = good for the "no prior audit" criterion.

**Literature cross-reference:** Search the project's paper mapping for
mentions of the specific chaincode. If any paper already analyzed it for
security, it violates the "no prior audit" criterion.

---

## Known Chaincode Inventory (fabric-samples, main branch, Jun 2026)

| Chaincode | Go | SDK v2 | Functions | Verdict |
|-----------|:---:|:---:|:---:|---|
| token-erc-1155 | ✅ | ✅ | 17 | SELECTED |
| asset-transfer-secured-agreement | ✅ | ✅ | 14 | SELECTED |
| auction-dutch | ✅ | ✅ | 8 | SELECTED |
| token-utxo | ✅ | ✅ | 7 | SELECTED |
| high-throughput | ✅ | ✅ | 7 | SELECTED |
| token-erc-20 | ✅ | ✅ | 10 | Subset of ERC-1155 |
| token-erc-721 | ✅ | ✅ | 10+ | Subset of ERC-1155 |
| auction-simple | ✅ | ✅ | 6 | Subset of auction-dutch |
| asset-transfer-basic | ✅ | ✅ | 3 | Tutorial |
| asset-transfer-ledger-queries | ✅ | ✅ | <5 | Tutorial |
| asset-transfer-private-data | ✅ | ✅ | <5 | Tutorial |
| asset-transfer-abac | ✅ | ✅ | <5 | Tutorial |
| asset-transfer-events | ✅ | ✅ | <5 | Tutorial |
| asset-transfer-sbe | ❌ (Java) | - | - | Wrong language |
| fabcar | ❌ (removed) | - | - | Removed from main |
| commercial-paper | ❌ (removed) | - | - | Exists in release-2.2 only (3 functions) |
| off_chain_data | ❌ | - | - | Application code, not chaincode |

---

## Academic Resources

- **zm-stack/Chaincode** (`github.com/zm-stack/Chaincode`): 2002 chaincodes
  in `study/code/`. ~95 import from fabric-samples; ~7 overlap with the
  5 selected (0.35% -- essentially independent). Uses PDChecker
  (revive-based with `chaincode.toml`). Good for external validation.

- **CASTLE** (Tihanyi et al., 2025, arXiv:2503.09433): 250 C micro-benchmarks,
  25 CWEs. Methodology for controlled vulnerability injection with
  deterministic ground truth (<3% deviation across runs). Adaptable to
  chaincode domain.

---

## Pitfalls

1. **Commercial-paper appears in older docs but was removed from main branch.**
   Always check the current branch, not documentation or tutorials.

2. **Directory name is NOT the chaincode name.** `off_chain_data/` sounds
   like it should have a chaincode but doesn't. Verify by looking for
   `chaincode-go/` subdirectory.

3. **Some samples have BOTH Go and non-Go versions.** asset-transfer-sbe is
   Java-only in main. Check language before assuming Go.

4. **"Functions" count can be misleading.** Metadata getters (Name, Symbol,
   ClientAccountID) inflate counts. Report both the generous count and
   the strict (transactional-only) count.

5. **Recommend SAST tool carefully.** Only recommend tools you have actually
   run. revive-cc detects 6 Fabric-specific vulnerability classes but has
   installation complexity (requires GOPATH, make, manual binary move).
   gosec is easier to install but doesn't understand Fabric semantics.

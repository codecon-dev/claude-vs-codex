# SAST Execution Workflow for Hyperledger Fabric Chaincodes

Compiled during session 2026-06-11 — Projeto Glauco UDESC.
Three SAST tools executed on 5 chaincodes from fabric-samples + validation on GoLiSA benchmark (464 files).

## Tool Installation

### revive-cc (chaincode-specific, 6 classes)
```bash
git clone https://github.com/sivachokkapu/revive-cc.git
cd revive-cc
go build -o revive .   # ignore fixture build errors (expected)
```
Binario: `./revive`

### gosec (general Go SAST — CONTROLE NEGATIVO, TPR=0% em chaincode)
```bash
GOBIN=/tmp go install github.com/securego/gosec/v2/cmd/gosec@v2.21.4
```
Binario: `/tmp/gosec`

NOTA (Jun 2026): gosec TPR=0% no benchmark GoLiSA (464 arquivos). Incluir apenas
como controle negativo. Requer contexto de modulo Go (`go.mod`) — executar com
`gosec ./...` dentro do diretorio do chaincode, nunca em arquivos isolados.

### PDChecker (revive fork, 15 classes incluindo privacy)
```bash
git clone https://github.com/zm-stack/PDChecker.git
cd PDChecker && go build -o pdchecker .
```
Binario: `./pdchecker`. Usa `chaincode.toml` como config.

PDChecker = revive-cc + 9 regras adicionais (privacy-arg, privacy-ret, privacy-br,
phantom-read, chaincode-pointer, conversion-overflow, math-overflow,
unhandled-error, unchecked-parameter).

## Execution

### revive-cc
```bash
revive -formatter stylish <dir>/*.go
```

### PDChecker
```bash
pdchecker -config chaincode.toml -formatter stylish <dir>/*.go
```

## FP Classification Workflow

For each SAST finding:
1. Read the exact source line with `read_file`
2. Classify: FP if mitigation exists (e.g., sortedKeys after range), API-required cast
   (e.g., protobuf int32), type-only import (e.g., time.Time struct field), legitimate
   authorization check (privacy-br), or read-only query (phantom-read)
3. Document in report with file:line and justification

CRITICAL: PDChecker privacy rules have high FP rate. Always verify against source code.
In reference session, 4/5 initial PDChecker claims were FP (privacy-arg→design risk,
privacy-br→FP authorization, phantom-read→FP query-only).

## Verification Commands (complementary to SAST)
```bash
# Count public functions
grep -n '^func (s \*SmartContract)' *.go | grep -v _test.go
# LOC (excluding tests)
wc -l *.go | grep -v _test.go
# Goroutines / insecure imports / nondeterminism sources
grep -rn 'go func' *.go | grep -v _test.go
grep -n '"os"\|"os/exec"\|"reflect"\|"unsafe"\|"math/rand"\|"crypto/md5"' *.go | grep -v _test.go
grep -rn 'time\.Now\|math/rand' *.go | grep -v _test.go
```

## Results (2026-06-11, v7.3)

5 chaincodes from fabric-samples main branch:

| Chaincode | revive-cc | gosec | PDChecker | Notable |
|-----------|:---:|:---:|:---:|---|
| token-erc-1155 | 2 FP | 0 | 78 | 4 math overflow (latent) |
| secured-agreement | 2 FP | 0 | 34 | 2 privacy-arg (design risk) |
| auction-dutch | 0 | 0 | 76 | 2 privacy-ret (1 VULN CONFIRMED) |
| token-utxo | 1 FP | 0 | 21 | 1 math overflow |
| high-throughput | 0 | 0 | 1 | Clean |

Total: 224 warnings, 1 vuln confirmed (privacy-ret: transientBidJSON leaked in fmt.Errorf).

## GoLiSA Benchmark Validation

revive-cc validated against frozen benchmark (464 files, 32 VULN, 432 SAFE):
- TPR=93.8% (misses only C4/phantom read — class absent from revive-cc rules)
- TNR=66.0%
- F1=0.287

PDChecker: TPR=100% but TNR=1.2% (12,148 warnings, 99% files flagged).
gosec: TPR=0% (zero detections on all 657 files).

See `references/golisa-benchmark-sast-evaluation.md` for full protocol.

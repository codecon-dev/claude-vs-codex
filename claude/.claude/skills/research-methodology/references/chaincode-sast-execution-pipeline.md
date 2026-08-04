# SAST Verification Methodology (Chaincode)

## Regra de Ouro
SEMPRE verificar achados SAST contra código fonte. Ferramentas SAST,
especialmente as com regras não-calibradas, produzem >90% de falsos
positivos em algumas categorias.

## Pipeline de 3 ferramentas

| Ferramenta | Escopo | Instalação |
|-----------|--------|-----------|
| revive-cc | 6 classes Fabric (não-determinismo) | git clone + go build |
| gosec | 50+ regras CWE gerais (Go) — **controle negativo** | go install github.com/securego/gosec/v2/cmd/gosec@v2.21.4 |
| PDChecker | 15 regras Fabric (privacy + lógica) | git clone github.com/zm-stack/PDChecker + go build |
| Semgrep (Park & Yang) | 5 regras HLF customizadas (precision-oriented) | Docker: `docker run --rm -v $DIR:/src:ro returntocorp/semgrep:latest semgrep --config /tmp/rules.yml /src` |

**Nota sobre gosec (Jun 2026):** Validacao empirica no benchmark GoLiSA
(464 arquivos, 32 vulnerabilidades) mostrou gosec TPR=0%. A ferramenta
nao detecta vulnerabilidades de nao-determinismo em chaincode Fabric.
Sua inclusao como baseline tem valor apenas como CONTROLE NEGATIVO —
demonstrar que SAST generico nao substitui ferramentas especificas de
chaincode. Ver `golisa-benchmark-sast-evaluation.md` para dados completos.

## Comandos de execução

```
# revive-cc
revive -formatter stylish chaincode_dir/*.go

# gosec  
cd chaincode_module && gosec -quiet -fmt=text ./...

# PDChecker
pdchecker -config chaincode.toml -formatter stylish chaincode_dir/*.go

# Semgrep (Park & Yang rules) — Docker required
# Save hlf_consensus.yml from Park & Yang repo to /tmp/
docker run --rm -v $(pwd):/src:ro returntocorp/semgrep:latest \
  semgrep --config /tmp/hlf_consensus.yml --no-git-ignore /src
```

## Classificação de achados

Após executar as 3 ferramentas, para CADA warning:

1. Ler o código fonte na linha reportada (read_file)
2. Classificar: Confirmado / Risco latente / Risco de design / Falso positivo

## Regras com alta taxa de FP (>90%)

| Ferramenta | Regra | Taxa FP | Motivo |
|-----------|-------|:---:|--------|
| revive-cc | range-over-map | Alta | sortedKeys() ordena após range |
| revive-cc | blacklisted-imports | Alta | time usado como tipo, não time.Now() |
| gosec | G115 (int overflow) | Alta | int32 casts exigidos por API protobuf Fabric |
| PDChecker | unchecked-parameter | >95% | Sinaliza todo parâmetro, mesmo verificado |
| PDChecker | chaincode-pointer | >98% | & e * são idiomáticos em Go |
| PDChecker | privacy-* | Média | Verificar se é vazamento real ou autorização |
| PDChecker | phantom-read | Alta | Só relevante em contexto transacional |

## Pitfall: gosec Reproducibility Requires go.mod

gosec requires Go module context to function. Running on individual `.go` files
outside a `go.mod` module produces 0 results (silent import failure). The original
4 warnings (auction-dutch integer overflow) were obtained with `gosec ./...` inside
the module directory. Re-execution on isolated files failed. Always run gosec from
within the chaincode directory with `./...` pattern, not on individual files.

## Pitfall: PDChecker Claims Require Source Code Verification

PDChecker's 15 rules include privacy-specific checks (privacy-arg, privacy-ret,
privacy-br) that flag legitimate code patterns as vulnerabilities. In the reference
session, 4 of 5 initial PDChecker claims were false positives when verified against
source code. Always read the flagged line with `read_file` before classifying
a PDChecker warning as a confirmed vulnerability.

## Pitfall: Semgrep Rules Are API-Specific (Precision vs Recall Trade-off)

Park & Yang's Semgrep rules (F1=82.8% on GoLiSA) are precision-oriented — they
match exact API calls. The `hlf-map-iteration-putstate` rule requires `PutState()`
inside the range loop. If your chaincodes use `DelState()` or `SetState()`, Semgrep
produces 0 findings. revive-cc's `range-over-map` rule catches these variants but
at higher FP rate. This is the precision-recall trade-off: Semgrep Precision=88.9%,
revive-cc Precision=16.9%. Use both for complementary coverage.

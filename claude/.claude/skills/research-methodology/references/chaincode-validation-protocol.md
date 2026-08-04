# Chaincode Validation Protocol for Fabric Security Experiments

> Compilado durante sessao 2026-06-09 — Projeto Glauco UDESC.
> Atualizado 2026-06-11 — metricas quantitativas com ferramentas deterministicas.
> 5 rodadas de auditoria em documento de selecao de chaincodes.
> Padrao: verificacao progressiva com profundidade crescente.

---

## 1. Visao Geral

Quando um experimento academico requer a selecao de chaincodes Hyperledger
Fabric como artefatos de estudo, a validacao deve seguir um protocolo de
profundidade progressiva. Cada rodada revela uma classe diferente de erro
que a rodada anterior nao detectaria.

---

## 2. Protocolo de 5 Rodadas

### Round 1 — Existence Verification (Verificacao de Existencia)

**Erro tipico detectado:** Listar artefatos que nao existem no branch atual.

- Clonar o repositorio (`git clone --depth 1`)
- Verificar existencia de cada diretorio com `find` ou `ls`
- NAO confiar em memoria de sessoes anteriores — branches evoluem
- Exemplo real: `commercial-paper` foi removido do `fabric-samples` main;
  `off_chain_data` nunca teve diretorio `chaincode-go/`

**Ferramentas:** `git clone`, `find`, `ls`

---

### Round 2 — Compilation & SDK Verification (Compilacao e SDK)

**Erro tipico detectado:** Chaincode que nao compila ou usa SDK errado.

- `go build ./...` em cada chaincode
- Verificar imports: deve usar `fabric-contract-api-go/v2`, NAO `shim` legado
- Verificar que implementa `contractapi.Contract`, nao `shim.Chaincode`
- Documentar versoes exatas de dependencias (`go.mod`)

**Ferramentas:** `go build`, `grep "fabric-contract-api-go"`, `head go.mod`

---

### Round 3 — Code Pattern Audit (Auditoria de Padroes de Codigo)

**Erro tipico detectado:** Vulnerabilidades estruturais invisiveis em compilacao.

- Nao-determinismo: `range` sobre `map[K]V` (ordem aleatoria em Go)
- Goroutines: `go func()` ou `go nomeFuncao()`
- Variaveis globais: `^var ` no escopo de pacote
- Imports inseguros: `math/rand`, `time.Now()`, `os.Args`, `unsafe`, `net/http`, `reflect`
- Read-after-write: `PutState` seguido de `GetState` da mesma chave
- Atomicidade de operacoes multi-step: multiplas chamadas a `PutState`/`DelState` sem rollback

**Padrao de mitigacao observado (ERC-1155):** `sortedKeys()` antes de iterar mapas.
**Padrao de mitigacao observado (auction-dutch):** `sort.Slice` apos popular slice de mapa.

**Ferramentas:** `grep`, `sed`, inspecao manual de secoes criticas

---

### Round 4 — Literature Cross-Reference (Cruzamento com Literatura)

**Erro tipico detectado:** Claim de ineditismo sem verificar se os artefatos
ja foram analisados em papers existentes.

- Buscar nos 83+ papers do mapeamento do projeto
- Verificar se algum paper ja usou estes chaincodes especificos
- Verificar CVEs no NVD para cada chaincode
- Verificar issues de seguranca no GitHub do repositorio

**Ferramentas:** `search_files` no diretorio de mapeamento, NVD search, GitHub Issues

---

### Round 5 — External Dataset Verification (Verificacao de Datasets Externos)

**Erro tipico detectado:** Claim de que dataset externo e independente sem
verificar sobreposicao real.

- Clonar o dataset externo (ex: `zm-stack/Chaincode`)
- Contar arquivos e verificar estrutura
- Verificar sobreposicao com os chaincodes selecionados (`grep -rl`)
- Documentar ferramentas usadas pelo dataset (ex: PDChecker = revive + chaincode.toml)
- Quantificar sobreposicao como porcentagem

**Ferramentas:** `git clone`, `find`, `grep -rl`, `wc -l`

---

## 3. Metricas Quantitativas — Comandos Deterministicos

**PITFALL CRITICO (2026-06-11): Inspecao manual como proxy de contagem.**
Contar funcoes, LOC ou chamadas de API manualmente produz erros
sistematicos. Na sessao 2026-06-11, 14 de 15 metricas quantitativas
estavam erradas no documento — correcoes de ate +355 LOC e +181% em
PutState/GetState. SEMPRE usar ferramentas deterministicas.

### Comandos por Metrica

**Funcoes publicas (Go, Fabric chaincode):**
```bash
grep -n '^func (s \*SmartContract)' *.go | grep -v _test.go
```

**LOC (excluindo arquivos de teste):**
```bash
wc -l *.go | grep -v _test.go
# Ou, se _test.go estiver no mesmo padrao:
cat *.go | grep -v _test.go | wc -l
```

**PutState / SetState (mutações de ledger):**
```bash
grep -c 'PutState\|SetState' *.go | grep -v _test.go
```

**GetState (leituras de ledger):**
```bash
grep -c 'GetState' *.go | grep -v _test.go
```

**Imports (excluindo arquivos de teste):**
```bash
grep -h '"' *.go | grep -v _test.go | grep -E '^\s+"' | sort -u
```

**Compilacao Go:**
```bash
cd <diretorio-com-go.mod> && go build ./...
```

**Goroutines (nao-determinismo):**
```bash
grep -rn 'go func\|go .*()' *.go | grep -v _test.go
```

**Range over map (nao-determinismo):**
```bash
grep -rn 'for.*:= range' *.go | grep -v _test.go
# Revisar cada ocorrencia — algumas sao seguras (sortedKeys, sort.Slice pos-range)
```

### Anti-Padrao: Contagem Manual

| Metrica | Contagem manual (v3.5) | Ferramenta (v4.0) | Erro |
|---------|----------------------|-------------------|------|
| ERC-1155 funcoes | 17 | 19 | -2 (Name, Symbol omitidos) |
| ERC-1155 LOC | 1190 | 1161 | +29 |
| ERC-1155 GetState | 9 | 7 | +2 |
| Secured LOC | 610 | 791 | -181 (-23%) |
| Secured PutState | 5 | 4 | +1 |
| Secured GetState | 5 | 1 | +4 (+400%) |
| Auction funcoes | 8 | 9 | -1 (GetSubmittingClientIdentity omitido) |
| Auction LOC | 500 | 855 | -355 (-42%) |
| Auction PutState | 5 | 7 | -2 |
| UTXO LOC | 370 | 379 | -9 |
| UTXO GetState | 6 | 5 | +1 |
| HT LOC | 330 | 315 | +15 |
| HT GetState | 5 | 2 | +3 (+150%) |
| Total funcoes | 53 | 56 | -3 |
| Total LOC | ~3000 | 3501 | -501 (-14%) |

14 de 15 metricas erradas. Unica correta: token-utxo PutState (4).

---

## 4. Armadilhas Especificas de Domínio

### Confundir aplicacao cliente com chaincode

- `application-go/` ou `application-typescript/` = CLIENTE (interage com chaincode via SDK)
- `chaincode-go/` = CHAINCODE (executa no peer)
- Regra dos 3 criterios: (a) importa contractapi? (b) implementa Contract? (c) assinatura correta?

### Assumir que o branch main contem o que a memoria lembra

- Fabric-samples passou por reestruturacao — varios exemplos classicos foram removidos
- Sempre verificar com `ls` no branch clonado, nunca confiar em memoria

### Fabricar DOIs ou venues de papers

- Se nao leu o paper, nao invente o DOI
- Use Semantic Scholar ID como identificador verificavel se o DOI for desconhecido
- Exemplo: `Semantic Scholar ID: 8defcc31ca61b11093d3ebdd5bd2d0c2efcb55d9` em vez de DOI fabricado

### Contar metricas manualmente

- Contagem visual de funcoes/LOC/chamadas de API e nao-confiavel
- Erro medio: 17% em LOC, 400% em GetState, 42% em LOC de auction-dutch
- Sempre usar `grep`, `wc -l`, `go build` — ferramentas deterministicas

---

## 5. Sessoes de Referencia

### Sessao 2026-06-09
**Projeto:** Glauco UDESC — Open-Weight LLMs for Static Security Analysis of
Hyperledger Fabric Chaincodes
**Rodadas:** 4 rodadas de auditoria no documento de selecao
**Artefato final:** `selecao-chaincodes-experimento.md` (v3.2, 495 linhas)
**Erros corrigidos:**
- v1→v2: 2 chaincodes inexistentes substituidos (commercial-paper, off_chain_data)
- v2→v3: Funcoes contadas (53 na epoca), SAST baseline adicionado, threats to validity, reproducibilidade
- v3→v3.1: Auditoria de codigo fonte (sortedKeys, sort.Slice, atomicidade do Prune), achado de ground truth esparso
- v3.1→v3.2: CASTLE autores corrigidos (Karakaya→Tihanyi), zm-stack dataset verificado (2002 files, 0.35% overlap), Li et al. autores completos

### Sessao 2026-06-11
**Rodadas:** Recontagem ferramental de todas as metricas + SAST baseline
**Artefato final:** `selecao-chaincodes-experimento.md` (v4.0)
**Acoes:**
- revive-cc instalado e executado: 6 warnings, 0 vulns confirmadas
- Contagem de funcoes via `grep`: 53→56 (+3: Name, Symbol, GetSubmittingClientIdentity)
- LOC via `wc -l`: ~3000→3501 (+501, +17%)
- PutState/GetState corrigidos em 4/5 chaincodes
- Compilacao Go verificada em todos os 5 (Go 1.22)
- gosec identificado como baseline complementar pendente

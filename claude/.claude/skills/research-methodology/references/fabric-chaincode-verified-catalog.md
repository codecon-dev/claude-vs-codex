# Fabric Chaincode Verified Catalog — Projeto Glauco (UDESC)

> Verificado em 9/jun/2026 contra o branch `main` de `github.com/hyperledger/fabric-samples`.
> Metodo: clone shallow → grep funcoes publicas → verificar imports SDK → contar LOC.

## Verification Workflow (Anti-Hallucination for Chaincode Claims)

```
1. git clone --depth 1 https://github.com/hyperledger/fabric-samples.git
2. find <chaincode>/ -name "*.go" -path "*/chaincode*" | sort
3. grep -n "^func " <chaincode>/*.go | grep -v "_test"
4. head -20 <chaincode>/chaincode-go/chaincode/*.go  # verificar imports
5. Confirmar: fabric-contract-api-go/v2 (NAO shim direto)
6. Contar funcoes publicas (excluir helpers privados e _test)
7. wc -l <arquivos principais>  # estimativa LOC
```

## Pitfall: fabric-samples Directory Structure

NAO confiar em documentacao ou README. SEMPRE verificar o filesystem real:

- `commercial-paper/` → **NAO EXISTE** no branch main (Jun 2026). Estava em branches antigos.
- `off_chain_data/` → Nao tem `chaincode-go/`. Os arquivos Go sao aplicacao cliente, nao chaincode.
- `asset-transfer-secured-agreement/` → chaincode Go existe em `chaincode-go/`.
- `token-erc-1155/` → chaincode Go existe em `chaincode-go/`.
- `auction-dutch/` → chaincode Go existe em `chaincode-go/smart-contract/`.
- `high-throughput/` → chaincode Go existe em `chaincode-go/`.

## Verified Chaincode Catalog (9/jun/2026)

### 1. token-erc-1155
- **Path:** `token-erc-1155/chaincode-go/chaincode/contract.go`
- **SDK:** `fabric-contract-api-go/v2`
- **Funcoes publicas:** 17 (Mint, MintBatch, Burn, BurnBatch, TransferFrom, BatchTransferFrom, BatchTransferFromMultiRecipient, IsApprovedForAll, SetApprovalForAll, BalanceOf, BalanceOfBatch, ClientAccountBalance, ClientAccountID, SetURI, URI, BroadcastTokenExistance, Initialize)
- **LOC:** ~1190 (contract.go)
- **Complexidade:** Alta — multi-token com batch, approval, metadados
- **Dominio:** Tokens digitais

### 2. asset-transfer-secured-agreement
- **Path:** `asset-transfer-secured-agreement/chaincode-go/`
- **SDK:** `fabric-contract-api-go/v2`
- **Funcoes publicas:** 14 (CreateAsset, ChangePublicDescription, AgreeToSell, AgreeToBuy, VerifyAssetProperties, TransferAsset, GetAssetHashId, ReadAsset, GetAssetPrivateProperties, GetAssetSalesPrice, GetAssetBidPrice, QueryAssetSaleAgreements, QueryAssetBuyAgreements, QueryAssetHistory)
- **LOC:** ~610 (asset_transfer.go + asset_transfer_queries.go)
- **Complexidade:** Alta — private data collections + SBE + multi-org
- **Dominio:** Negociacao segura de ativos

### 3. auction-dutch
- **Path:** `auction-dutch/chaincode-go/smart-contract/`
- **SDK:** `fabric-contract-api-go/v2`
- **Funcoes publicas:** 8 (CreateAuction, Bid, SubmitBid, RevealBid, CloseAuction, EndAuction, QueryAuction, QueryBid)
- **LOC:** ~500 (auction.go + auctionQueries.go)
- **Complexidade:** Alta — sealed bids, hash commitment, two-phase reveal
- **Dominio:** Leilao holandes com lances selados

### 4. token-utxo
- **Path:** `token-utxo/chaincode-go/chaincode/token_contract.go`
- **SDK:** `fabric-contract-api-go/v2`
- **Funcoes publicas:** 7 (Mint, Transfer, ClientUTXOs, ClientID, Name, Symbol, Initialize)
- **LOC:** ~370
- **Complexidade:** Media — modelo UTXO com consumo atomico
- **Dominio:** Tokens (modelo UTXO)

### 5. high-throughput
- **Path:** `high-throughput/chaincode-go/high-throughput.go`
- **SDK:** `fabric-contract-api-go/v2`
- **Funcoes publicas:** 7 (Update, Get, Prune, Delete, UpdateStandard, GetStandard, DelStandard)
- **LOC:** ~330
- **Complexidade:** Media — delta aggregation, pruning, concorrencia
- **Dominio:** Estado concorrente de alta frequencia

## Chaincodes Verificados e Descartados

| Chaincode | Motivo |
|-----------|--------|
| asset-transfer-basic | Tutorial boilerplate (3 funcoes) |
| asset-transfer-ledger-queries | Tutorial extension |
| asset-transfer-private-data | Tutorial |
| asset-transfer-sbe | Java, nao Go |
| asset-transfer-events | Tutorial |
| asset-transfer-abac | Tutorial |
| fabcar | Legado, removido do main |
| token-erc-20 | Subconjunto do ERC-1155 |
| token-erc-721 | Subconjunto do ERC-1155 |
| auction-simple | Versao simplificada do dutch |
| commercial-paper | **NAO EXISTE** no branch main |
| off_chain_data | **NAO E CHAINCODE** — app cliente |
| CoCoME/LibraryMS/LoanPS | C#, nao Go chaincodes publicos |
| Phantom Reads Benchmark | Usa shim direto, nao contractapi |

## Code Audit Findings — Nondeterminism & Fabric Anti-Patterns (9/jun/2026)

Auditoria adicional de padroes de codigo nos 5 chaincodes selecionados:

| Chaincode | Map Iteration | Mitigation | Imports | Put/Get | Verdict |
|-----------|:---:|------------|---------|:---:|---|
| ERC-1155 | 4 locais | `sortedKeys()` + comment | reflect only in test | 6/9 | Deterministico |
| secured-agreement | 0 | N/A | shim/statebased direct | 5/5 | Deterministico |
| auction-dutch | 1 (revealedBidMap) | `sort.Slice` after iteration | sha256 native | 5/1 | Deterministico |
| token-utxo | 1 (utxoInputs→DelState) | Order doesn't affect final state | Clean | 4/6 | Deterministico |
| high-throughput | 0 | N/A | strconv safe | 2/5 | Deterministico |

**Key finding:** All 5 chaincodes are surprisingly well-written regarding nondeterminism.
ERC-1155 explicitly documents the issue with a comment:
`"This is necessary because iterating maps in Go is not deterministic"`.

**Sparse ground truth risk:** If SAST baseline (revive-cc) and human review find few confirmed
vulnerabilities, the experiment may have insufficient positive samples for meaningful
RR/AR/CRR metrics. Mitigation: discuss vulnerability injection (CASTLE pattern) or dataset
expansion with the professor.

5 chaincodes, 53 funcoes publicas, 4 dominios distintos, todos com `fabric-contract-api-go/v2`.

Cobre a taxonomia Li et al. (2022): read-write consistency, endorsement, private data, deterministic execution, access control.

## Referencias Cruzadas

- Li et al. (2022): "A Vulnerability Detection Framework for Hyperledger Fabric Smart Contracts Based on Dynamic and Static Analysis" — taxonomia HLF
- Ullah et al. (2024): arXiv:2312.12575v3 — metodologia RR/AR/CRR, 10 execucoes
- Yuan et al. (2025): NeurIPS 2025, arXiv:2506.09501 — nondeterminism em greedy + temp=0
- zm-stack/Chaincode: dataset academico de chaincodes para validacao externa

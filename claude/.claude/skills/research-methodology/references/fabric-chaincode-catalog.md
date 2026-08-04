# Catálogo de Chaincodes Hyperledger Fabric para Experimentos

> Compilado em 9 de junho de 2026 para o Projeto Glauco (UDESC).
> Organizado por fonte: oficial, acadêmica, comunidade.
> Todos os chaincodes listados são open-source com licença permissiva.

---

## FONTE 1 — Oficial Hyperledger fabric-samples
**Repo:** `github.com/hyperledger/fabric-samples`
**Licença:** Apache-2.0
**Obs.:** Exemplos didáticos — podem ou não conter vulnerabilidades reais. Precisam de auditoria prévia.

| # | Chaincode | Descrição | Complexidade |
|---|-----------|-----------|:---:|
| 1 | asset-transfer-basic | CRUD básico de ativos. Hello World do Fabric. | Baixa |
| 2 | asset-transfer-ledger-queries | Range queries + CouchDB JSON queries com índices. | Média |
| 3 | asset-transfer-private-data | Private data collections, hash verification, controle de acesso. | Média |
| 4 | asset-transfer-sbe (Java) | State-Based Endorsement — política de endosso por chave. | Alta |
| 5 | asset-transfer-secured-agreement | Implicit private data + SBE + controle de propriedade. | Alta |
| 6 | asset-transfer-events | Emissão/captura de eventos customizados no ciclo CRUD. | Média |
| 7 | asset-transfer-abac | Attribute-Based Access Control por identidade. | Média |
| 8 | token-erc-20 | Tokens fungíveis account-based. Risco: overflow, double-spend. | Média |
| 9 | token-erc-721 | NFTs account-based. Risco: unicidade, transferência indevida. | Média |
| 10 | token-erc-1155 | Multi-token (fungível + não-fungível). Combina ERC-20 + ERC-721. | Alta |
| 11 | token-utxo | Tokens fungíveis UTXO. Risco: gasto duplo. | Média |
| 12 | commercial-paper | ⚠️ **NAO EXISTE** no branch main (Jun 2026). Estava em branches antigos. | — |
| 13 | fabcar | Legado Fabric 1.4. Removido do branch main. Pode ter padroes obsoletos. | Baixa |
| 14 | off_chain_data | ⚠️ **NAO E CHAINCODE** — arquivos Go sao aplicacao cliente que consome eventos. | — |
| 15 | high-throughput | Otimizado para TPS alto. Risco: race conditions, non-determinism. | Média |

---

## FONTE 2 — Chaincodes Acadêmicos (Papers Mapeados)

| # | Chaincode | Paper | Descrição |
|---|-----------|-------|-----------|
| 16 | CoCoME | AGTS (Nature SR 2025) | Sistema de vendas — inventário, pedidos, pagamentos. |
| 17 | LibraryMS | AGTS (Nature SR 2025) | Biblioteca — empréstimos, devoluções, reservas, multas. |
| 18 | LoanPS | AGTS (Nature SR 2025) | Processamento de empréstimos — aprovação, desembolso. |
| 19 | Phantom Reads Benchmark | Negrini et al. (2024) | Benchmark com phantom reads documentadas. Ground truth via análise estática formal. |
| 20 | Read-Write Issues Benchmark | Olivieri et al. (SAC 2025) | Benchmark com read-write set issues documentados. Garantias formais. |

**Destaque:** Chaincodes #19 e #20 têm vulnerabilidades catalogadas com ground truth — ideais como baseline de validação.

---

## FONTE 3 — Comunidade Open-Source

| # | Chaincode | Repo | Descrição |
|---|-----------|------|-----------|
| 21 | supply-chain-management | `saicharanpogul/supply-chain-management-using-hyperledger-fabric` | Cadeia de suprimentos multi-parte. |
| 22 | car-supply-chain | `RohitDSonawane/hyperledger-fabric-car-supply-chain` | Cadeia automotiva — peças, montagem, concessionárias. |
| 23 | pharma-supply-chain | Vários forks no GitHub | Rastreamento de medicamentos, lotes, temperatura. |
| 24 | food-traceability | Vários forks no GitHub | Alimentos fazenda→prato, certificações, recalls. |
| 25 | Fabric Private Chaincode (FPC) | `hyperledger/fabric-private-chaincode` | Chaincodes em Intel SGX enclave. Confidencialidade. |

---

## Recomendação de Seleção para o Experimento

Para as 150 amostras (previstas no design atual), uma estratégia de diversificação:

- **Tier 1 — Oficiais Go (#1-3, #5-8, #10-12, #14-15):** ~12 chaincodes. Cobertura ampla de features Fabric. Extrair funções individuais como amostras.
- **Tier 2 — Acadêmicos com ground truth (#19-20):** Validação de baseline. Vulnerabilidades conhecidas e documentadas.
- **Tier 3 — Comunidade (#21-24):** Vulnerabilidades reais não-catalogadas. Maior validade ecológica.

Cada chaincode pode gerar múltiplas amostras (funções individuais), permitindo atingir 150 com 15-20 chaincodes bem escolhidos.

---

## Vulnerabilidades-Alvo (OWASP SC Top 10 2026 + Fabric-Específicas)

Vulnerabilidades conhecidas do ecossistema Fabric que os chaincodes acima podem expor:

- Non-deterministic execution (leitura de timestamp, random, iteracao de map)
- Phantom reads (range queries em transacoes concorrentes)
- Read-write set inconsistency
- Integer overflow/underflow (especialmente tokens)
- Access control bypass (ABAC, SBE, private data)
- Double-spend (UTXO, account-based tokens)
- Event emission inconsistency
- Off-chain data desync
- Race conditions (high-throughput)

*Documento complementar ao `chaincode-fabric-security-landscape.md`.*

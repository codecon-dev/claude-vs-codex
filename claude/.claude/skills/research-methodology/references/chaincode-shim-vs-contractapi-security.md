# Chaincode Fabric: shim vs contractapi — Impacto na Segurança

## Descoberta (Jun 2026, Projeto Glauco UDESC)

Análise dos 32 arquivos VULNERABLE do benchmark GoLiSA (Park & Yang 2026)
revelou padrão: **0/22 arquivos C1 (time.Now) usam contractapi v2 —
todos usam shim legado.**

## Dados

| Classe | Qtd | contractapi v2 | shim |
|--------|:---:|:---:|:---:|
| C1 (time.Now) | 22 | 0 | 22 |
| C2 (goroutine) | 1 | 0 | 1 |
| C3 (map iter) | 3 | 1 | 2 |
| C4 (phantom) | 2 | 0 | 2 |
| C6 (global) | 4 | 0 | 4 |

Nossos 5 chaincodes fabric-samples usam contractapi v2 e têm
0 vulnerabilidades C1-C6 confirmadas.

## Implicações

1. **Controle pela API:** Ao comparar datasets, controlar shim vs contractapi.
2. **Seleção:** Chaincodes oficiais (contractapi) tendem ao extremo seguro.
3. **Injeção:** Padrões shim não portam diretamente para contractapi.
4. **Generalização:** Resultados podem não transferir entre APIs.

## Fontes

- Park & Yang (2026). AANN 2026. Benchmark GoLiSA.
- Olivieri et al. (2023). ECOOP 2023. GoLiSA.
- Projeto Glauco UDESC (Jun 2026). Doc v7.8.

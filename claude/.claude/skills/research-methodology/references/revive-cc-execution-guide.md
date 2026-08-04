# revive-cc Execution Guide

Guia de instalação, execução e classificação de achados do revive-cc
para chaincodes Hyperledger Fabric. Complementa `chaincode-fabric-security-landscape.md`.

## Localização no Projeto

| Artefato | Caminho |
|----------|---------|
| Binário | `/home/gus/projeto-glauco/tools/revive-cc/revive` |
| Repositório | `/home/gus/projeto-glauco/tools/revive-cc/` |
| fabric-samples | `/home/gus/projeto-glauco/chaincodes/fabric-samples/` |
| Commit usado | `a67e8ab` (HEAD, Jun 2026) |

## Instalação

```bash
cd /home/gus/projeto-glauco/tools
git clone https://github.com/sivachokkapu/revive-cc.git
cd revive-cc
go build -o revive .     # NÃO usar go build ./... — fixtures têm conflitos de package
```

**PITFALL — `go build ./...` falha:** Os fixtures do revive-cc contêm
pacotes com nomes conflitantes e imports quebrados (`nosuchpkg`) por design
— são exemplos de código ruim para teste. O comando `go build ./...` tenta
compilar tudo e falha. Use `go build -o revive .` para compilar apenas
o pacote principal.

## Uso

```bash
REVIVE=/home/gus/projeto-glauco/tools/revive-cc/revive

# Um arquivo
$REVIVE -formatter stylish chaincode.go

# Todos os .go de um diretório
$REVIVE -formatter stylish /path/to/chaincode/*.go

# Sem -formatter stylish, output é verboso
```

Flags testadas:
- `-formatter stylish`: output limpo com caminho, linha, link e mensagem
- Sem formatter: output verboso com contexto de código (útil para debugging)

## Output

Formato típico:
```
/path/to/file.go
  (123, 2)  https://revive.run/r#range-over-map  should not use range over map, will lead to non-deterministic behaviour
```

## Metodologia de Classificação

Para cada warning, ler o trecho de código fonte com `read_file(offset=N-10, limit=25)`
e classificar:

### range-over-map

| Padrão | Classificação | Justificativa |
|--------|:---:|---|
| Range + sort.Slice imediatamente após | **FP** | Ordenação neutraliza não-determinismo |
| Range copiando para slice + sort | **FP** | Padrão `sortedKeys()` — determinístico |
| Range sobre chaves independentes (cada iteração opera em chave única) | **FP** | Estado final idêntico independente da ordem |
| Range em função read-only (não escreve no ledger) | **FP** | Não-determinismo não afeta consenso |
| Range que escreve em chave COMPARTILHADA ou ordem-dependente | **REAL** | Estado final varia com ordem de iteração |

### blacklisted-chaincode-imports

| Import | Uso | Classificação |
|--------|-----|:---:|
| `"time"` como TIPO (`time.Time` em struct) | Sem `time.Now()` | **FP** |
| `"time"` com `time.Now()` em lógica transacional | Fonte de não-determinismo | **REAL** |
| `"math/rand"` | Fonte de não-determinismo | **REAL** |
| `"os"` com acesso a filesystem | Fonte de não-determinismo | **REAL** |
| `"reflect"` fora de testes | Dinamismo inseguro | **REAL** |

### global-state-variables

Zero ocorrências nos 5 chaincodes oficiais. Se detectado:
- Variável no escopo de pacote que mantém estado entre transações → **REAL**
- `const` no escopo de pacote (imutável) → **FP**

### goroutines

Zero ocorrências nos 5 chaincodes oficiais. Se detectado:
- `go func()` em código transacional → **REAL**
- Em função `main()` ou init (fora do chaincode) → **FP**

### phantom-read e read-after-write

Não detectados pelo revive-cc nos chaincodes oficiais (Jun 2026).
A auditoria manual identificou riscos potenciais que a ferramenta
não captura:

- **Phantom read:** high-throughput Prune (agregação concorrente),
  ERC-1155 batch Mint concorrente
- **Read-after-write:** secured-agreement TransferAsset (PutState +
  SetStateBasedEndorsement sem rollback), ERC-1155 batch operations

Estes permanecem como riscos latentes — requerem revisão humana
(ver Seção 2 do documento de seleção).

## Resultados — 11/jun/2026

Execução nos 5 chaincodes do experimento Projeto Glauco UDESC:

| Chaincode | Warnings | Classes | Classificação |
|-----------|:---:|---------|:---:|
| token-erc-1155 | 2 | range-over-map | 2 FP |
| asset-transfer-secured-agreement | 2 | blacklisted import: time | 2 FP |
| auction-dutch | 1 | range-over-map | 1 FP |
| token-utxo | 1 | range-over-map | 1 FP |
| high-throughput | 0 | — | Limpo |

**Total: 6 warnings, 0 vulnerabilidades confirmadas.**

## Limitações Conhecidas

1. **6 classes apenas:** não detecta lógica de negócio, controle de acesso,
   validação de input — categorias cobertas pela taxonomia Li et al. (2022)
   mas fora do escopo da ferramenta

2. **Sem análise de fluxo de dados:** revive-cc é baseado em AST/lint,
   não em dataflow analysis. Não detecta phantom reads ou read-after-write
   que exigem análise de fluxo entre funções

3. **Falsos positivos em `time`:** não distingue `time.Time` como tipo
   (seguro) de `time.Now()` como fonte (vulnerável)

4. **Projeto com baixa atividade:** 43 commits, último em 2020.
   Sem releases binárias — requer compilação local

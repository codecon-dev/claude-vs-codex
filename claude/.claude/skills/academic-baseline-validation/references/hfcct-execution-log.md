# Execução do HFCCT (Li et al., 2022) no Projeto Glauco

## Contexto

HFCCT é a ferramenta SAST dedicada para chaincodes Hyperledger Fabric proposta por Li et al. (SAC 2022). Usa AST parsing (Go standard library) + symbolic execution (Z3) + pattern matching (regex). Fonte: `github.com/bugfrog1024/HFCCT` (fork antigo, não mantido).

## Instalação

```bash
cd /home/gus/projeto-glauco/tools
git clone https://github.com/PerryLee69/HFCCT.git HFCCT
cd HFCCT
pip install z3-solver chardet  # dependências (CCSE.py precisa de Z3)
```

**Nota**: `z3-solver` pode ser pesado. O componente CCSA.py (análise estática) não precisa de Z3 — só CCSE.py (symbolic execution). Foi possível validar CCSA.py isoladamente sem instalar Z3.

## Componentes

```
HFCCT.py    → Entry point (orquestra CCSA.py e CCSE.py, gera Test_Report.txt)
CCSA.py     → Chaincode Static Analysis: 8 checks regex/AST-based
CCSE.py     → Chaincode Symbolic Execution: requer Z3, executa testes gerados
CCAST.go    → Go AST parser (subprocess `go run CCAST.go <file>`)
chaincodes/ → samples originais dos autores (Fabric 1.4/2.0, `shim` API)
```

## 8 Checks do CCSA.py

| Método | Taxonomia Li et al. | Mecanismo | Funcionou com contractapi? |
|--------|---------------------|-----------|--------------------------|
| `check_import` | V-07/08/09/10 | Regex blacklist de pacotes importados | ✅ Yes |
| `check_goroutine` | V-06 | Busca `*ast.GoStmt` no AST | ✅ Yes |
| `check_field_declare` | V-12 | Parsing textual de `shim.Start(new(...))` | ❌ Assume `shim` package |
| `check_cross_channel` | V-13 | Pattern matching de InvokeStub | ⚠️ Depends on shim API |
| `check_range_query` | V-11 | Regex para `GetStateByRange` / `GetStateByPartialCompositeKey` | ✅ Yes |
| `check_re_addr` | V-05 | Busca `&` e ponteiros | ⚠️ Alta taxa de FP |
| `check_read_after_write` | V-14 | Pattern de `PutState` antes de `GetState` na mesma chave | ❌ Assume `shim.Start` |
| `check_unhandle_err` | V-16 | Busca `_` em contextos de atribuição multi-retorno | ⚠️ Confunde `_` de range loops |

## Resultado no Corpus (15 chaincodes Fabric 2.2)

### Total
- **25 findings em 5 chaincodes** (atb-basic, token-erc20, token-utxo, cp-digibank, cp-magneto)
- 10 chaincodes não geraram nenhum finding

### Por categoria

| Categoria | Claims | VPs | FPs | Precisão |
|-----------|--------|-----|-----|----------|
| V-16 Unhandled Errors | 17 | 16 | 1 | **94%** |
| V-05 Reified Object Address | 6 | 0 | 6 | **0%** |
| V-11 Range Query Risk | 2 | 2 | 0 | **100%** |
| **Total** | **25** | **18** | **7** | **72%** |

## Análise dos FPs

### V-16 (1 FP): `for _, asset := range assets {`
HFCCT detectou `_` na linha 35 do atb-basic. Mas este `_` é do iterador `for range`, não de um erro ignorado. **Root cause**: regex não distingue `_` de range loop vs `_` de múltiplo retorno.

### V-05 (6 FPs):
```go
// cp-digibank:16 e cp-magneto:16
contract := new(commercialpaper.Contract)

// token-utxo:97 e token-utxo:199
utxo := &UTXO{...}
```
HFCCT flag toda instância de `&` como "reified object address". **Root cause**: não entende que `&UTXO{}` é struct literal idiomático em Go, não é "reified address" como unsafe.Pointer. Taxa de FP catastrófica nesta categoria.

### Categorias NÃO detectadas (que o pipeline LLM detectou):
- V-01 (Global Variable): HFCCT não tem check
- V-04 (Map Iteration): HFCCT não tem check (o único TP HIGH do LLM)
- V-14 (Read-Write Conflict): check existe mas assume `shim.Start` — falha com contractapi
- V-15 (Unchecked Input Args): HFCCT não tem check
- V-17 (Grammar Errors): HFCCT não tem check
- V-03 (System Timestamp): não tem check

## Limitações da Ferramenta

1. **API antiga**: Foi escrita para `github.com/hyperledger/fabric/core/chaincode/shim` (Fabric 1.x/2.0). Chaincodes modernos usam `fabric-contract-api-go/contractapi`. Vários checks falham porque procuram `shim.Start(new(...))`.

2. **Parsing textual frágil**: `check_read_after_write` extrai método do `shim.Start(new(X))` — se o chaincode não tem essa estrutura, a função falha silenciosamente.

3. **Regex simples não compreendem contexto**: `_` em range loop ≠ `_` de erro ignorado. `&UTXO{}` ≠ `unsafe.Pointer`. 

4. **Sem semantic awareness**: Não entende MVCC do Fabric, não reconhece phantom reads (V-11) além do pattern name. Não diferencia iterator de range query de loop de map.

5. **CCSE.py (symbolic execution) requer Z3**: Não foi executado nesta validação. Talvez melhore cobertura mas é incompatível com Python 3.13.

## Exemplo de Execução Isolada (CCSA.py apenas)

```python
import sys
sys.path.insert(0, '/home/gus/projeto-glauco/tools/HFCCT')
from CCSA import CCSA

ccsa = CCSA('/path/to/chaincode/go/file.go', 'test_flag')

for method_name in ccsa.available_methods:
    result = getattr(ccsa, method_name)()
    if result:
        print(f'{method_name}: {result}')
```

## Implicações para o Artigo

HFCCT NÃO substitui o pipeline LLM:
- Cobre apenas 3/17 categorias que o LLM cobre
- Precisão global 72% (não 100% como esperado de ferramenta SAST)
- Categoria V-05 é completamente inútil (0% precisão)

Mas HFCCT É útil como baseline para V-16 e V-11:
- V-16: HFCCT tem 94% precisão vs LLM 80%
- V-11: HFCCT tem 100% precisão (LLM tem FP sistemático por MVCC)

**Conclusão para o artigo**: Ferramentas são COMPLEMENTARES. HFCCT como filtro prévio para V-16/V-11, LLM para categorias complexas que HFCCT não cobre.

## Referências

Li, J., et al. (2022). A Vulnerability Detection Framework for Hyperledger Fabric Smart Contracts Based on Dynamic and Static Analysis. SAC 2022. https://doi.org/10.1145/3530019.3531342

Repositório: https://github.com/PerryLee69/HFCCT

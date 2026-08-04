# Python Testing Pitfalls (2026)

## pytest Bytecode Cache Staleness

**Sintoma:** Testes passam via `python -c` mas falham via `pytest`. Ou vice-versa.

**Causa:** `__pycache__/` contém bytecode compilado de versão anterior do módulo.
O pytest importa módulos que podem estar com `.pyc` stale.

**Correção:**
```bash
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type d -name .pytest_cache -exec rm -rf {} +
```

**Prevenção:** Sempre limpar caches antes do quality gate final:
```bash
find . -type d \( -name __pycache__ -o -name .pytest_cache \) -exec rm -rf {} + &&
uv run ruff check --fix . && uv run basedpyright src/ && uv run pytest -v
```

## ruff B017 — `pytest.raises(Exception)` proibido

**Erro:** `B017 Do not assert blind exception: Exception`

**Correção:** Para frozen dataclasses, usar `FrozenInstanceError`:
```python
from dataclasses import FrozenInstanceError

def test_is_frozen(self) -> None:
    obj = MyDataclass(...)
    with pytest.raises(FrozenInstanceError):
        obj.field = "hacked"  # type: ignore[misc]
```

**Padrão:** `pytest.raises(Exception)` → `pytest.raises(FrozenInstanceError)` para dataclasses.
Para outros casos, usar a exceção mais específica possível (TypeError, ValueError, etc.).

## `# noqa` — proibido mesmo em tests

**Regra:** Zero `# noqa` no codebase. Para imports condicionais em testes, usar `pytest.importorskip`:
```python
# ERRADO:
import langchain_mcp_adapters  # noqa: F401

# CORRETO:
pytest.importorskip("langchain_mcp_adapters", reason="langchain-mcp-adapters não instalado")
```

## JSON Parse Strategy Ordering

**Problema:** Estratégia `braces` (primeiro `{` até último `}`) é gulosa — captura
o dict interno de um array de findings em vez do array completo.

**Sintoma:** Array JSON de findings `[{...}, {...}]` é parseado como 0 findings porque
a estratégia `braces` extrai o primeiro dict `{...}` (que não tem chave `findings`).

**Correção:** Ordenar estratégias: `regex → array → braces → keyvalue`.
`array` deve vir antes de `braces` porque arrays de findings são mais específicos
que objetos JSON genéricos.

```python
strategies = [
    ("json_block", _extract_json_via_regex),
    ("array", _extract_json_via_array),     # ANTES de braces
    ("braces", _extract_json_via_braces),
    ("keyvalue", _extract_json_via_keyvalue),
]
```

## PipelineLogger `0.0` Filtering

**Problema:** `_emit()` filtrava campos com valor `0.0` como "vazios", removendo
`dur_ms` de eventos instantâneos (ex: `agent_done` logo após `agent_start`).

**Correção:** `0.0` é valor válido para métricas. Filtrar apenas strings vazias e `None`:
```python
# ERRADO:
data = {k: v for k, v in data.items() if v not in ("", 0.0, None)}

# CORRETO:
data = {k: v for k, v in data.items() if v not in ("", None)}
```

Se necessário filtrar `0.0` para campos específicos, usar verificação por chave:
```python
data = {k: v for k, v in data.items() if v not in ("", None) or k == "dur_ms"}
```

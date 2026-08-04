# Type Narrowing Patterns — Quality Gate Compliance (Jun 2026)

## Context

O quality gate do Hermes bloqueia `# type: ignore` e `# pyright: ignore` inline.
basedpyright nao consegue fazer type narrowing atraves de `hasattr(x, "get")` em `object`.
A solucao e usar `isinstance()` para narrow antes de acessar atributos.

## Pattern 1: `object` → `dict` via isinstance

```python
def process(data: object) -> str:
    if isinstance(data, dict):
        return str(data.get("name", ""))  # narrow-ed, safe
    if isinstance(data, str):
        return data
    return str(getattr(data, "name", ""))  # ToolCall object fallback
```

## Pattern 2: `Sequence[object]` com type narrowing

```python
from collections.abc import Sequence  # NAO from typing import Sequence

def process(items: Sequence[object]) -> None:
    for item in items:
        if isinstance(item, dict):
            name = item.get("name", "")  # narrow-ed
        else:
            name = getattr(item, "name", "")  # ToolCall/LangChain object
```

## Pattern 3: `asyncio.gather` com `return_exceptions=True`

```python
raw_results = await asyncio.gather(*tasks, return_exceptions=True)
for raw in raw_results:
    if isinstance(raw, BaseException):
        result = f"Erro: {raw}"
    else:
        result = compact(str(raw), 3000)
```
NUNCA use `isinstance(raw, Exception)` — `BaseException` cobre
`KeyboardInterrupt`, `SystemExit`, e `CancelledError` alem de `Exception`.

## Rule: Proibido inline suppression

- ❌ `# type: ignore[union-attr]` — BLOQUEADO pelo quality gate
- ❌ `# type: ignore[arg-type]` — BLOQUEADO
- ❌ `# pyright: ignore` — BLOQUEADO
- ✅ `isinstance(x, dict)` + narrow → sem supressao necessaria
- ✅ `from __future__ import annotations` — sempre na primeira linha
- ✅ `from collections.abc import Sequence` — nunca `typing.Sequence`

## False Positive: Quality Gate "ERROR collecting tests"

Quando TODOS os 3 arquivos de teste (`test_core.py`, `test_fabric_plan.py`,
`test_knowledge.py`) falham simultaneamente com "ERROR collecting tests",
a causa e SEMPRE o sandbox do Hermes sem `uv sync`. Os testes passam
localmente com `uv run pytest tests/ -q` (114/114).

NAO modificar codigo para "corrigir" esse erro — e ambiental.

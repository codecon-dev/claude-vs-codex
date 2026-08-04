# Python JSON Type Narrowing — Without `# type: ignore`

## Problem

`json.loads()` returns `Any`. When you do `raw.get("functions")`, the return type
is `object | None`. `isinstance(raw, list)` narrows the type but the narrowing
doesn't propagate through generator expressions inside ternaries.

This forces `# type: ignore` comments that are banned by project rules
(`# type: ignore` and `# pyright: ignore` are lint errors).

## Correct Pattern: Intermediate Variable with Explicit Type

```python
# ❌ WRONG — type: ignore required because narrowing doesn't propagate
raw: dict[str, object] = json.loads(result.stdout)
funcs_raw = raw.get("functions")
funcs: tuple[FuncInfo, ...] = (
    tuple(_build_func(f) for f in funcs_raw)  # type: ignore[union-attr]
    if isinstance(funcs_raw, list)
    else ()
)

# ✅ CORRECT — extract to intermediate typed variable
raw: dict[str, object] = json.loads(result.stdout)
funcs_raw = raw.get("functions")
funcs_list: list[object] = funcs_raw if isinstance(funcs_raw, list) else []
funcs: tuple[FuncInfo, ...] = tuple(
    _build_func(f) for f in funcs_list if isinstance(f, dict)
)
```

## For Primitive Conversions

```python
# ❌ WRONG
def _int(v: object) -> int:
    return int(v) if v is not None else 0  # type: ignore[arg-type]

# ✅ CORRECT
def _int(v: object) -> int:
    if v is None:
        return 0
    if isinstance(v, (int, float)):
        return int(v)
    return int(str(v))
```

## For Struct Construction

```python
# ❌ WRONG
line_raw: int = s.get("line", 0)

# ✅ CORRECT  
line_raw: object = s.get("line", 0)
line_val: int = int(str(line_raw)) if line_raw is not None else 0
```

## Pattern Summary

For every `raw.get("key")` that needs iteration or conversion:

1. Extract to `_raw` variable (type `object | None`)
2. Narrow with `isinstance(_raw, list)` into typed variable `_list: list[object]`
3. Operate on the typed variable

This eliminates ALL `# type: ignore` without changing runtime behavior.

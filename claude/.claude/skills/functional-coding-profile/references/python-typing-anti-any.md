# Python Typing: Anti-Any Reference (State of the Art — May 2026)

> Condensed from `/home/gus/Projeto-Ricardo-Agua-Joinville/.opencode/rules/no-any.md`
> Applies to Python 3.13+ with basedpyright strict mode.

## Why Any Is Toxic

`Any` is simultaneously **top type** and **bottom type** — a soundness violation. Every `Any`
annotation disables type checking for that variable entirely. basedpyright strict mode reports
implicit `Any` as errors, but EXPLICIT `Any` in annotations bypasses the checker.

```python
x: Any = 42
x.nonexistent_method()  # basedpyright: SILENCE. Runtime: AttributeError.
```

## Decision Table

| Situation | Use | Since |
|-----------|-----|-------|
| Opaque any-value | `object` | 3.0 |
| Generic type preserved across positions | `def f[T](x: list[T]) -> T` | 3.12 |
| Duck typing (structural interface) | `Protocol` | 3.8 |
| Unknown `*args, **kwargs` | `*args: object, **kwargs: object` | 3.0 |
| Function never returns | `-> Never` | 3.11 |
| Exhaustiveness checking (match/if-else) | `assert_never(x)` | 3.11 |
| Custom type narrowing | `TypeIs[T]` | 3.13 |
| Fixed-key dict | `TypedDict(closed=True)` | 3.15 |
| Generic callback preserving signature | `Callable[P, T]` + `ParamSpec` | 3.10 |
| Fluent API returning self | `-> Self` | 3.11 |
| Literal-only string (anti-injection) | `LiteralString` | 3.11 |
| Verified method override | `@override` | 3.12 |
| Semi-structured data (JSON, YAML) | `type` recursive alias (PEP 695) | 3.12 |
| Variable-arity generics | `*tuple[*Ts]` + `TypeVarTuple` | 3.11 |
| Passing type as value | `TypeExpr[T]` (PEP 747) | 3.15+ |

## Pattern Quick-Reference

### 1. Opaque → `object`
```python
def process(data: object) -> int: ...  # allows only universal ops
```

### 2. Preserved generic → `def f[T]` (PEP 695)
```python
def first[T](items: list[T]) -> T: ...  # T inferred from input
```

### 3. Structural interface → `Protocol` (PEP 544)
```python
class Clusterable(Protocol):
    def fit(self, X: NDArray, y=None) -> Self: ...
    def predict(self, X: NDArray) -> NDArray: ...
```

### 4. Unknown args → `object`
```python
def __init__(self, *args: object, **kwargs: object) -> None: ...
```

### 5. Never returns → `Never`
```python
def fatal(msg: str) -> Never: raise RuntimeError(msg)
```

### 6. Exhaustiveness → `assert_never`
```python
match status:
    case Status.ACTIVE: ...
    case Status.INACTIVE: ...
assert_never(status)  # new enum member → type error
```

### 7. Custom narrowing → `TypeIs[T]` (PEP 742, NOT TypeGuard)
```python
def is_clusterable(obj: object) -> TypeIs[Clusterable]: ...
# Narrows BOTH branches: True→T, False→~T
```

### 8. Fixed-key dict → `TypedDict(closed=True)` (PEP 728)
```python
class Config(TypedDict, closed=True):
    min_cluster_size: int
    min_samples: int
```

### 9. Callback → `ParamSpec` + `Concatenate` (PEP 612)
```python
P = ParamSpec('P')
def decorator(f: Callable[P, T]) -> Callable[P, T]: ...
```

### 10. Recursive JSON → `type` alias (PEP 695)
```python
type JSONValue = str | int | float | bool | None | list[JSONValue] | dict[str, JSONValue]
```

### 11. Fluent API → `Self` (PEP 673)
```python
def add_step(self, step: Step) -> Self:
    self.steps.append(step)
    return self
```

### 12. Anti-injection → `LiteralString` (PEP 675)
```python
def execute(query: LiteralString, *params: object) -> ResultSet: ...
```

### 13. Verified override → `@override` (PEP 698)
```python
@override
def fit(self, X: NDArray, y=None) -> Self: ...
```

## PEP Reference

| PEP | Title | Python |
|-----|-------|--------|
| 483 | Theory of Type Hints | 3.5 |
| 484 | Type Hints | 3.5 |
| 544 | Protocols: Structural Subtyping | 3.8 |
| 612 | Parameter Specification Variables (`ParamSpec`) | 3.10 |
| 646 | Variadic Generics (`TypeVarTuple`, `Unpack`) | 3.11 |
| 647 | User-Defined Type Guards (`TypeGuard`) | 3.10 |
| 673 | Self Type (`Self`) | 3.11 |
| 675 | Arbitrary Literal String Type (`LiteralString`) | 3.11 |
| 695 | Type Parameter Syntax (`def f[T]`, `type A = ...`) | 3.12 |
| 698 | Override Decorator (`@override`) | 3.12 |
| 728 | TypedDict with Typed Extra Items (`closed`, `extra_items`) | 3.15 |
| 742 | Narrowing Types with `TypeIs` | 3.13 |
| 747 | TypeExpr: Type Hint for a Type Expression | 3.15 |

## basedpyright Enforcement

```toml
[tool.basedpyright]
typeCheckingMode = "strict"
reportAny = true
reportExplicitAny = true
```

## Exception Rule

`Any` is permitted ONLY with `# ANY: <technical justification>` comment and code review approval.

**Valid exceptions:** third-party library limitation, stdlib gap with bug report reference.

**Rejected exceptions:** laziness, "legacy code", "too much work to type properly."

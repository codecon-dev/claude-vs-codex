# Python 3.13 FrozenList Dataclass Pattern

## Contexto

Junho 2026. Projeto de benchmark VRP que usa dataclasses frozen=True com
coleções imutáveis. O plano de implementação exigia `FrozenList` para
coleções homogêneas (não `tuple`).

## Problema: Type Checker Rejeita `list` na Construção

Se os campos do dataclass são tipados como `FrozenList[T]`, o Pyright
rejeita passar `list[T]` no construtor, mesmo que `__post_init__` converta:

```python
# ❌ Pyright ERROR: list[int] not assignable to FrozenList[NodeId]
@dataclass(frozen=True)
class VRPInstance:
    nodes: FrozenList[NodeId] = field(default_factory=FrozenList)

inst = VRPInstance(nodes=[0, 1, 2])  # type error
```

## Solução: `Sequence[T]` + Helper `_freeze()`

Tipar campos como `Sequence[T]` (que cobre `list` e `FrozenList`) e
converter no `__post_init__`:

```python
from collections.abc import Sequence
from frozenlist import FrozenList

def _freeze(seq: Sequence[object]) -> FrozenList[object]:
    """Converte Sequence em FrozenList congelada."""
    fl = FrozenList(seq) if not isinstance(seq, FrozenList) else seq
    fl.freeze()
    return fl

@dataclass(frozen=True)
class VRPInstance:
    nodes: Sequence[NodeId] = field(default_factory=list)
    coords: Sequence[Coord2D] = field(default_factory=list)

    def __post_init__(self) -> None:
        object.__setattr__(self, "nodes", _freeze(self.nodes))
        object.__setattr__(self, "coords", _freeze(self.coords))
```

Runtime: funciona (converte list → FrozenList).
Type check: satisfeito (Sequence aceita list).
Imutabilidade: garantida (FrozenList.freeze()).

## Herança com `__post_init__`

Subclasses devem chamar `super().__post_init__()` ANTES de congelar
seus próprios campos:

```python
@dataclass(frozen=True)
class VRPTWInstance(VRPInstance):
    time_windows: Sequence[TimeWindow] = field(default_factory=list)

    def __post_init__(self) -> None:
        super().__post_init__()  # congela campos da classe base
        object.__setattr__(self, "time_windows", _freeze(self.time_windows))
```

## PEP 695 `type` Statement e Ruff

`type Coord2D = tuple[float, float]` (PEP 695) funciona em Python 3.12+,
mas causa `SyntaxError` no ruff se ele está configurado para Python 3.12
do sistema enquanto o projeto usa 3.13:

```
SyntaxError: invalid syntax (line 19, column 6)
```

**Fix:** ruff.toml standalone (sem prefixo `[tool.ruff]`) com
`target-version = "py313"`. O pyproject.toml `[tool.ruff]` também funciona
mas se houver conflito, o ruff usa a versão do sistema.

```toml
# ruff.toml (standalone, sem prefixo)
line-length = 100
target-version = "py313"

[lint]
select = ["E", "F", "W", "I", "UP", "B", "SIM", "RUF"]
```

## Registry Genérico (PEP 695)

```python
# PEP 695 — type parameter syntax (Python 3.12+)
class Registry[T]:
    def __init__(self) -> None:
        self._registry: dict[str, Callable[..., T]] = {}

# NÃO usar Generic[T] (estilo antigo) — ruff UP046 reclama
```

## Fontes

- frozenlist: frozenlist.aio-libs.org
- PEP 695: Type Parameter Syntax
- PEP 705: ReadOnly Types
- Sessão 2026-06-28: implementação de VRPInstance com FrozenList

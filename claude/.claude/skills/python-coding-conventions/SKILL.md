---
name: python-coding-conventions
description: Convenções Python 3.13+ — dataclasses, tipagem, StrEnum, async, erros, logging, dependências, anti-padrões
---

# Python Coding Conventions 3.13+ (2026)

Convenções rígidas para código Python. Carregar em TODA tarefa de escrita/revisão
de código Python, junto com `functional-coding-profile`.

> **Portabilidade:** este documento era um resumo de `~/.config/opencode/rules/`,
> que **não existe neste ambiente**. O conteúdo abaixo é autossuficiente — não
> tente ler aquele diretório nem presuma regras que não estejam escritas aqui.
> Detalhamento adicional em `references/python-testing-pitfalls-2026.md` e nas
> `references/` de `functional-coding-profile`.

## Hard Constraints (base-constraints.md)

- **NUNCA** `python`, `python3`, `pip`, `poetry`, `conda`. Sempre `uv run` / `uv add`.
- **NUNCA** `git push`. Push requer humano.
- **NUNCA** `# type: ignore` ou `# pyright: ignore`.
- **NUNCA** `Any` do módulo `typing`.
- **NUNCA** expor secrets em código/logs.
- **NUNCA** modificar `.venv/`, `node_modules/`, `.turbovec/`.
- **NUNCA** deletar lockfiles (`uv.lock`, `package-lock.json`, `Cargo.lock`).
- **SEMPRE** verificar dependências antes de instalar (depscope).
- **SEMPRE** `smart_context` para arquivos >500 linhas.

## Dataclasses Imutáveis (§1.1)

```python
# OBRIGATÓRIO — frozen dataclass com tipos imutáveis internos
@dataclass(frozen=True)
class ModelConfig:
    threshold: float
    learning_rate: float
    labels: tuple[str, ...]        # tuple, nunca list
    mapping: Mapping[str, float]    # Mapping, nunca dict
    tags: frozenset[str]            # frozenset, nunca set

# Atualização: replace(), nunca mutar
new_config = replace(config, threshold=0.8)
```

**PROIBIDO:** `dict` para chaves conhecidas em tempo de desenvolvimento.
`dict[str, Any]` é duplamente proibido (viola `dict` + `Any`).

## TypedDict — Só para I/O Externo (§1.2)

```python
# CERTO: TypedDict para parsing de JSON externo
class ApiResponse(TypedDict):
    user_id: str
    score: float

# CERTO: dados internos usam dataclass
@dataclass(frozen=True)
class UserScore:
    user_id: str
    score: float
```

TypedDict NÃO é substituto de dataclass. Sem runtime enforcement, sem `__post_init__`, sem pattern matching.

## StrEnum para Status/Modos

```python
from enum import StrEnum

class SystemStatus(StrEnum):
    OK = "ok"
    HEALTHY = "healthy"
    DEGRADED = "degraded"

# NUNCA: if status == 'ok'
# SEMPRE: if status == SystemStatus.OK
# SEMPRE: match com assert_never para exaustão
def handle(status: SystemStatus) -> str:
    match status:
        case SystemStatus.OK: return 'green'
        case SystemStatus.HEALTHY: return 'blue'
        case SystemStatus.DEGRADED: return 'yellow'
    assert_never(status)
```

Campos que DEVEM ser StrEnum: `status`, `mode`, `state`, `category`, `type`, `role`, `level`, `kind`, `phase`, `action`, `scope`.

## Any — PROIBIDO

14 substituições documentadas:

| Em vez de `Any` | Use |
|---|---|
| `x: Any` | `x: object` |
| `def f(x: Any) -> Any` | `def f[T](x: T) -> T` |
| `callback: Callable[..., Any]` | `callback: Callable[P, T]` + `ParamSpec` |
| `model: Any` (duck typing) | `model: SomeProtocol` (Protocol) |
| `*args: Any, **kwargs: Any` | `*args: object, **kwargs: object` |
| `-> Any` (não retorna) | `-> Never` |
| `isinstance(x, T): x is Any` | `def f(x: object) -> TypeIs[T]` |

## # type: ignore — PROIBIDO

8 mecanismos proibidos:
1. `# type: ignore`
2. `# pyright: ignore`
3. `# noqa` (para erros reais)
4. Rebaixamento de severidade em `pyproject.toml`
5. `typing.cast()` para calar erros
6. `Any` para calar erros
7. `# pyright: basic` por arquivo
8. `# pyright: reportX=false` por arquivo

3 exceções legítimas (exigem link + prazo): bug no type checker, stub incorreto, incompatibilidade temporária.

## Tipagem Moderna Obrigatória

```python
from __future__ import annotations  # OBRIGATÓRIO no topo de todo .py

# PEP 695: type statement e genéricos modernos
type Vector = list[float]        # nunca TypeAlias
class Stack[T]:                   # nunca Generic[T]
    def push(self, item: T) -> None: ...

# PEP 696: TypeVar com default (3.13+)
T = TypeVar('T', default=str)

# PEP 742: TypeIs sobre TypeGuard (3.13+)
def is_valid(obj: object) -> TypeIs[MyType]: ...

# X | None sobre Optional[X] (PEP 604)
def load(path: str) -> Data | None: ...
```

## Controle de Fluxo

- 3+ branches na mesma variável → `match`/`case` + `assert_never()`.
- `case Tipo():` (com parênteses) para match de tipo. **Nunca** `case Tipo:`.
- Máximo 2 níveis de aninhamento. McCabe ≤ 10. Funções ≤ 30 linhas.

## Variáveis

```python
# Toda atribuição com anotação explícita
x: int = 0
dados: list[str] = []

# Constantes com Final
MAX_RETRIES: Final[int] = 3
_CONFIG: Final[dict[str, str]] = {"key": "value"}

# Constantes de classe
class Config:
    MAX_SIZE: ClassVar[Final[int]] = 1024
```

## Async

- `TaskGroup` (3.11+) como padrão. NUNCA `gather` sem `return_exceptions=True`.
- NUNCA bloquear event loop: `asyncio.sleep()`, `httpx`, não `time.sleep()`, `requests`.
- `CancelledError`: capturar, limpar, re-raise. NUNCA suprimir.

## Erros

```python
class AppError(Exception):
    def __init__(self, message: str, code: str = "UNKNOWN_ERROR") -> None:
        super().__init__(message)
        self.message = message
        self.code = code

class ValidationError(AppError):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"Validation error on '{field}': {message}", "VALIDATION_ERROR")
        self.field = field
```

- Raise low, catch high. Fail fast.
- `raise NewError(...) from e` — preservar causa raiz.
- Atributos estruturados (`.code`, `.field`, `.retryable`), não strings.
- ExceptionGroup + `except*` para operações paralelas.
- NUNCA: bare `except:`, `except Exception: pass`.

## Logging

- `structlog` é o padrão recomendado.
- `print()` PROIBIDO em produção.
- NUNCA `logging.basicConfig()` em bibliotecas.
- Contexto vinculado: `logger.bind(request_id=..., user_id=...)`.

## Estrutura de Projeto (§5)

### Config Centralization (Single Source of Truth)

**Toda configuracao deve ser definida no arquivo `config.py` do pacote e
referenciada pelo resto do codigo.** Nunca fazer hardcode de valores default
nos modulos consumidores.

```python
# config.py — UNICA fonte de verdade
DEFAULT_MODEL: Final[str] = "deepseek/deepseek-v4-flash"
DEFAULT_VERIFIER_MODEL: Final[str] = "qwen/qwen3.5-flash-02-23"
OPENROUTER_BASE_URL: Final[str] = "https://openrouter.ai/api/v1"
TEMPERATURE: Final[float] = 0.0
AGENT_IDS: Final[tuple[str, ...]] = tuple(f"{i:02d}" for i in range(1, 18))
```

```python
# Consumidores importam, nao redeclaram
from projeto_glauco.config import DEFAULT_VERIFIER_MODEL, OPENROUTER_BASE_URL

# CERTO
llm = ChatOpenAI(model=DEFAULT_VERIFIER_MODEL, base_url=OPENROUTER_BASE_URL)

# ERRADO — hardcoded strings
llm = ChatOpenAI(model="qwen/qwen3.5-flash-02-23", base_url="https://openrouter.ai/api/v1")
```

Antes de adicionar qualquer string magica, verificar se `config.py` ja tem
uma constante equivalente. Se nao tiver, adicionar em `config.py` primeiro.

### Checklist Anti-Hardcode
- [ ] Nenhum ID de modelo como string literal fora de `config.py`
- [ ] Nenhuma URL como string literal fora de `config.py`
- [ ] Nenhum valor default numerico magico fora de `config.py`
- [ ] Grep pelo valor literal para confirmar remocao
- [ ] Docstrings de modulo referenciam `config.CONSTANT_NAME`

## Dependências

- Ranges explícitos: `"httpx>=0.28,<1.0"`. NUNCA `==` fixo, NUNCA `*`.
- `uv.lock` versionado no VCS.
- `uv sync --frozen` em CI.
- Auditar ANTES de `uv add`: depscope_check_malicious + depscope_check_typosquat.

## Anti-Padrões Proibidos

1. Mutação de argumentos in-place
2. `Any` em annotations
3. `# type: ignore` / `# pyright: ignore` / `# noqa`
4. Bare `except:`
5. `class Foo(Generic[T])` (pré-PEP 695)
6. `match` como `switch` para 1-2 valores
7. `case int:` sem parênteses (reatribui o nome `int`)

## Verificação Pré-Commit

```bash
uv run ruff check --fix . && uv run ruff format . && uv run basedpyright src/
```

Checklist final:
- [ ] `from __future__ import annotations` no topo?
- [ ] Zero `Any`?
- [ ] Zero `# type: ignore`?
- [ ] Dataclasses `frozen=True` com `tuple`/`frozenset`/`Mapping`?
- [ ] Status/modos são `StrEnum`?
- [ ] 3+ branches → `match`/`case` + `assert_never()`?
- [ ] Toda variável com anotação de tipo?
- [ ] Constantes com `Final`?
- [ ] `uv run`, nunca `python`?
- [ ] basedpyright strict limpo?

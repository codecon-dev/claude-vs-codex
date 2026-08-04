# Hermes Patch Tool — Escaping Pitfall

## Problem

`patch()` do Hermes as vezes escapa triple quotes (`"""`) como `\"\"\"` em
arquivos Python. Isso corrompe docstrings e gera SyntaxError:

```python
# Antes do patch (correto):
def foo():
    """Docstring."""

# Depois do patch (corrompido):
def foo():
    \"\"\"Docstring.\"\"\"
```

## Deteccao

Apos `patch()` que toca em docstrings Python, SEMPRE verifique:
```bash
uv run python -c "import ast; ast.parse(open('arquivo.py').read())"
```

## Workaround

Se o patch corrompeu o arquivo, use `terminal` com Python string replacement:

```bash
python3 -c "
content = open('arquivo.py').read()
content = content.replace('\\\\\"\\\\\"\\\\\"', '\"\"\"')
open('arquivo.py', 'w').write(content)
"
```

Alternativa: `mcp_filesystem_edit_file` — parece menos suscetivel ao escaping
(comportamento varia por versao).

## Ocorrencias documentadas

- Sessao 2026-06-16 — HG-Memory: 3 ocorrencias (graph_store.py:253,
  memory_service.py:195, reranker.py)
- Padrao: sempre ocorre com `patch(mode='replace')` em arquivos `.py`
  quando o `old_string` ou `new_string` contem `"""`.
- `patch(mode='patch')` (V4A) parece menos afetado.

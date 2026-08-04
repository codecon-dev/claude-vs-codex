# Python Typing & Library Pitfalls (2026)

Armadilhas encontradas em projetos Python 3.13 com basedpyright strict.

## @override em properties

`typing.override` em property decorators é rejeitado pelo basedpyright strict.
Use override implícito via ABC/Protocol:

```python
# ❌ basedpyright strict rejeita
@override
@property
def size(self) -> int: ...

# ✅ override implícito
@property
def size(self) -> int: ...
```

## Neo4j session.run() conflito query

O parâmetro `query` de um método colide com o kwarg interno do driver:

```python
# ❌ TypeError: got multiple values for argument 'query'
async def query_nodes(self, query: str = ''):
    await session.run(cypher, query=query)

# ✅ renomeie
async def query_nodes(self, query_text: str = ''):
    await session.run(cypher, search_text=query_text)
```

## TurboVec IdMapIndex — API surface

- `IdMapIndex` não expõe `.size` → track com `self._count`
- `IdMapIndex.remove()` aceita apenas scalar → loop item a item
- `IdMapIndex.load()` não restaura `_uid_to_int` → rebuild após load
- `bit_width=4` requer vetores L2-normalizados

## graphiti vs graphiti-core

- `graphiti` (0.1.13) = client TCP lightweight
- `graphiti-core` (0.29.2) = engine completo (LLM + embedder + cross-encoder)
- graphiti-core exige OpenAI API key para os 3 componentes
- Para LLM local: usar `LLMEntityExtractor` customizado (OpenAI-compatible)

## Servidor/daemon false positive

`uv add uvicorn` ou `uv pip install uvicorn` pode ser bloqueado pelo detector
de servidor. Use `uv pip install "uvicorn[standard]"` com aspas ou instale
fastapi e uvicorn separadamente.

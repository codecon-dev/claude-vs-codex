# LLM Gateway Cache Pattern — 2-Camadas para Economia de Tokens

## Contexto

Junho 2026. Sistema de benchmark VRP que compara métodos clássicos vs LLMs como
hyper-heurísticas. Necessidade de economizar tokens/custo em chamadas OpenRouter,
inspirado no projeto-glauco (multi-agent pipeline).

## Padrão: Gateway Unificado com Cache de 2 Camadas

### Camada 1 — Semantic L2 Cache (SQLite, model-aware)

Chave de cache = SHA256 de (messages + model_id + temperature). O `model_id`
é OBRIGATÓRIO na chave — cache de um modelo não deve poluir outro.

```python
def compute_key(self, messages, model, temperature):
    payload = json.dumps({
        "messages": list(messages),
        "model": model,
        "temperature": temperature,
    }, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
```

Cache hits retornam em ~0.003s com ZERO custo de tokens (vs 6-8s primeira chamada).

### Camada 2 — OpenRouter Edge Cache (header)

Header `X-OpenRouter-Cache: true` em TODAS as chamadas. Hits retornam em ~50ms
com zero cost de tokens. É automaticamente model-aware via request body.

```python
OPENROUTER_CACHE_HEADERS: dict[str, str] = {"X-OpenRouter-Cache": "true"}

client = ChatOpenAI(
    model=model,
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
    default_headers=OPENROUTER_CACHE_HEADERS,
    timeout=timeout,
)
```

### Fluxo do Gateway

```
complete(messages, model, temperature)
  → 1. Consulta L2 cache (SQLite, model-aware)
       HIT → retorna zero-cost
       MISS →
  → 2. Chama OpenRouter com edge cache header
       → armazena resposta no L2 cache
       → retorna resposta
```

## API do langchain-openai (1.x)

**IMPORTANTE:** `ChatOpenAI` usa `api_key=` e `base_url=`, NÃO
`openai_api_key=` / `openai_api_base=` (esses eram da versão 0.x).

```python
# ✅ CORRETO (langchain-openai >= 1.0)
ChatOpenAI(
    model="deepseek/deepseek-v4-flash",
    api_key="sk-or-...",
    base_url="https://openrouter.ai/api/v1",
    default_headers={"X-OpenRouter-Cache": "true"},
    timeout=120,
    max_tokens=4096,
    temperature=0.7,
)

# ❌ ERRADO (API legada 0.x — gera erro de validação Pydantic)
ChatOpenAI(
    openai_api_key="sk-or-...",
    openai_api_base="https://openrouter.ai/api/v1",
)
```

Erro quando se usa a API legada:
```
openai.OpenAIError: Missing credentials. Please pass an `api_key`...
```

## Integração com LangGraph

O gateway funciona como singleton compartilhado entre os nós do grafo.
Nós `generate` e `reflect` chamam `gateway.complete()`. O estado do grafo
(`LLMExperimentState`) é serializado (Pydantic BaseModel) — instâncias VRP
são serializadas para `dict` no estado, não passadas como objetos.

```python
# state.py — Pydantic BaseModel, não dataclass
class LLMExperimentState(BaseModel):
    instance_data: dict[str, Any] = Field(default_factory=dict)
    candidates: Annotated[list[Candidate], operator.add] = Field(default_factory=list)
```

## Modelo de Teste

DeepSeek V4 Flash (`deepseek/deepseek-v4-flash`) via OpenRouter para testes.
Tem dificuldade com structured output (gera código Python inválido com
frequência). Adapter ReEvo usa fallback para Savings (heurística clássica)
quando o LLM não produz código executável.

## Pitfalls

1. **OPENROUTER_API_KEY no ~/.bashrc, não no .env.** Se `source ~/.bashrc`
   não carrega em subshell, extrair com:
   `export OPENROUTER_API_KEY=$(grep OPENROUTER_API_KEY ~/.bashrc | cut -d= -f2)`
2. **Cache SQLite thread-safe.** Usar `threading.Lock()` para serializar
   acesso. Best-effort: nunca bloquear pipeline em caso de erro de cache.
3. **Pyright reclama de `result.statistic`/`result.pvalue` do scipy.** Usar
   `float(result.statistic)` com variável intermediária tipada.
4. **`type X = ...` (PEP 695) causa SyntaxError no ruff** se ele usa Python
   3.12 do sistema. Configurar `target-version = "py313"` no ruff.toml
   standalone (sem prefixo `[tool.ruff]`).

## Fontes

- OpenRouter Response Caching: openrouter.ai/docs/guides/features/response-caching
- langchain-openai ChatOpenAI: langchain docs (v1.x)
- Padrão extraído do projeto-glauco (Jun 2026): cache em todos os 5 pontos
  de chamada API.

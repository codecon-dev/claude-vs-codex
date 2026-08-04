# Python Project Setup Pitfalls (uv + hatchling)

Pitfalls comuns ao criar projetos Python com `uv` e `hatchling`, encontrados
em setups de projetos LangGraph, LangChain e ecossistemas similares.

---

## 1. Hatchling: "Unable to determine which files to ship"

**Sintoma:**
```
ValueError: Unable to determine which files to ship inside the wheel...
The most likely cause of this is that there is no directory that matches
the name of your project (projeto_glauco).
```

**Causa:** O `hatchling` espera encontrar um diretório de pacote com o nome
do projeto (normalizado: hífens → underscores) dentro de `src/` ou na raiz.
Se o diretório não existe, o build falha.

**Solução (2 opções):**

Opção A — criar o diretório do pacote:
```bash
mkdir -p src/<project_name>/
# e criar src/<project_name>/__init__.py
```

Opção B — configurar explicitamente no `pyproject.toml`:
```toml
[tool.hatch.build.targets.wheel]
packages = ["src/<project_name>"]
```

**Preferir Opção A + B juntos** para evitar ambiguidade.

---

## 2. uv sync: dependências resolvem mas projeto não builda

**Sintoma:** `uv sync` baixa todas as dependências mas falha no build do
próprio projeto com erro do hatchling.

**Causa:** O build do pacote local é separado da resolução de dependências.
O hatchling tenta construir o wheel e encontra problemas estruturais.

**Solução:** Garantir que o diretório do pacote existe com `__init__.py`
ANTES de rodar `uv sync`.

---

## 3. Python version mismatch (pip vs python3)

**Sintoma:**
```
python3 --version  # Python 3.12.3
pip --version      # python 3.13
```

**Causa:** Múltiplas versões de Python instaladas. O `pip` pode estar
linkado a uma versão diferente do `python3` default.

**Solução:** Usar `uv` como gerenciador único. O `uv` gerencia versões
de Python automaticamente e evita o mismatch.

```bash
uv python list           # ver versões disponíveis
uv sync --python 3.12    # pin específico
```

---

## 4. OpenRouter + LangChain: API key e .env

**Padrão recomendado:**

`.env.example` (comitar):
```
OPENROUTER_API_KEY=your_key_here
OPENROUTER_TEST_MODEL=nex-agi/nex-n2-pro:free
```

`.env` (NÃO comitar — adicionar ao `.gitignore`):
```
OPENROUTER_API_KEY=sk-or-v1-...
```

**Modelo gratuito para testes:** `nex-agi/nex-n2-pro:free`
- 262K context window, 17B ativos/397B total (MoE)
- Suporta reasoning, function calling, structured outputs
- $0/M tokens (input e output)

**Smoke test mínimo:**
```python
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

load_dotenv()
llm = ChatOpenRouter(
    model="nex-agi/nex-n2-pro:free",
    temperature=0.0,
    max_tokens=50,
)
response = llm.invoke("Responda 'OK'.")
```

**Nota de tipo:** `response.content` em `langchain-openrouter` tem tipo
`str | list[str | dict]`. Fazer cast explícito: `str(response.content)`.

---

## 5. .git/index.lock residual

**Sintoma:**
```
fatal: Unable to create '.git/index.lock': File exists.
```

**Causa:** Um processo git anterior (commit, rebase, merge) foi
interrompido e deixou o lock file.

**Solução:**
```bash
rm .git/index.lock
```
Só remover se tiver certeza de que não há outro processo git rodando.

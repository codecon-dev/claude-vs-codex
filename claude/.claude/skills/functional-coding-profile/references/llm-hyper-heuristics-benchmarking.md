# LLM-as-Hyper-Heuristics Implementation Patterns

> Padrões extraídos da implementação de ReEvo (NeurIPS 2024) e VRPAgent
> (arXiv:2510.07073v1) para benchmarking de otimização combinatória.
> Sessão: Jun 2026 — artigo Sistemas Inteligentes UDESC.

## Quando Aplicar

- Implementar adapters fiéis a papers de LLM-as-hyper-heuristics (ReEvo, VRPAgent,
  HeurAgenix, FunSearch, EoH)
- Construir sistemas de benchmark que comparam métodos clássicos vs LLMs
- Extrair pseudocódigo de papers para reimplementação em Python

## Arquitetura Recorrente (Ports & Adapters)

Todos os frameworks LLM-CO seguem o mesmo padrão arquitetural:

```
Protocol VRPAlgorithm (contrato único)
  ↑ implements
  ├── ClassicalAdapters (NN, Savings, 2-opt, LNS, OR-Tools)
  └── LLMAdapters (ReEvo, VRPAgent, HeurAgenix, FunSearch)
       ├── LLMGateway (cache de 2 camadas: L2 SQLite + edge cache)
       ├── LangGraph loop (generate → evaluate → reflect → mutate)
       └── Fallback para heurística clássica quando LLM falha
```

**Decisão crítica:** o adapter LLM SEMPRE deve ter fallback para uma heurística
clássica. Modelos menores (DeepSeek V4 Flash, etc.) têm baixa taxa de produção
de código válido executável. O fallback garante que o benchmark sempre retorna
uma solução viável, mesmo que o LLM não produza nada útil.

## Padrão de Extração de Pseudocódigo de Papers

1. Despachar subagentes (delegate_task) para estudar cada paper em paralelo,
   extraindo: (a) algoritmo/pseudocódigo, (b) prompts, (c) parâmetros,
   (d) mecanismo de avaliação, (e) hiperparâmetros
2. Subagentes devem retornar resumos técnicos com pseudocódigo extraível
3. Salvar resumos em `Docs-Referencias/<Paper>_resumo_tecnico.md`
4. Implementar adapters seguindo o pseudocódigo fielmente

## Padrão de Implementação do ReEvo

Loop evolutivo: init → evaluate → [selection → short-term reflection →
crossover → long-term reflection → elitist mutation → survivor selection] → aggregate

Pontos críticos:
- Selection EVITA pares com fitness igual (F_i != F_j) — força diversidade
- Short-term reflection compara pares worse/better (< 20 palavras)
- Long-term reflection é STATEFUL (string persistente entre iterações)
- Elitist mutation amostra n_pop * p_mutation variantes do elite
- Survivor selection é elitista: top-n_pop de P ∪ offspring
- Reflections NÃO consomem budget de avaliação (só tokens LLM)
- Budget medido em #avaliações de heurística, não tokens

Parâmetros do paper: n_pop=10, n_eval_max=100, p_crossover=1.0, p_mutation=0.5,
T_init=T_g+0.3 (diversidade na inicialização).

## Padrão de Implementação do VRPAgent

Dois componentes desacoplados:
1. Fase de descoberta (offline): GA com elitismo + biased crossover 80/20
2. Fase de resolução (online): LNS com greedy best-position insertion

**Garantia de viabilidade (independente do LLM):**
- Solução inicial = 1 tour por cliente (sempre viável)
- LLM só decide QUAIS clientes remover e EM QUE ORDEM reinserir
- Reinserção é greedy best-position que só considera posições viáveis
- ACCEPT só compara soluções completas e viáveis

**Fitness (Eq. 1):** média(Obj) em I_train + λ * Len(código), λ=2e-4

**4 mutações:** Ablation, Extend, Adjust-Parameters, Refactor (1 sorteada aleatoriamente)

Parâmetros: N_init=100, N_E=10, N_C=30, 40 iterações GA, bias crossover=80%.

## Padrão de Grafo LangGraph para Loop Evolutivo

```python
graph = StateGraph(LLMExperimentState)
graph.add_node("init", init_node)
graph.add_node("evaluate", evaluate_node)
graph.add_node("evolve", evolve_node)
graph.add_node("aggregate", aggregate_node)
graph.add_edge(START, "init")
graph.add_edge("init", "evaluate")
graph.add_edge("evaluate", "evolve")
graph.add_conditional_edges("evolve", should_continue, path_map=["evolve", "aggregate"])
graph.add_edge("aggregate", END)
```

Estado Pydantic com `Annotated[list[T], operator.add]` para campos que múltiplos
nós paralelos escrevem (reducer evita InvalidUpdateError).

## Cache de 2 Camadas (inspirado no projeto-glauco)

1. **L2 SQLite Cache (model-aware):** chave SHA256 inclui model_id. Cache hit
   retorna zero-cost. Reduz 6.66s → 0.0028s.
2. **OpenRouter Edge Cache:** header `X-OpenRouter-Cache: true` em todas as
   chamadas. Cache hit retorna ~50ms.

Ambas as camadas são model-aware: troca de modelo não polui cache do modelo anterior.

## Erros Comuns e Soluções

| Erro | Causa | Solução |
|------|-------|---------|
| `Missing credentials` no ChatOpenAI | `source ~/.bashrc` não carrega em subshell | Exportar OPENROUTER_API_KEY explicitamente |
| Pyright `reportArgumentType` em FrozenList | `list[T]` não é `FrozenList[T]` | Usar `Sequence[T]` nos campos + `_freeze()` em `__post_init__` |
| LLM não produz código válido | Modelos menores têm baixa taxa de structured output | Fallback para heurística clássica (Savings, NN) |
| `InvalidUpdateError` no LangGraph | Múltiplos nós paralelos escrevem mesmo campo | `Annotated[list[T], operator.add]` reducer |
| ruff `SyntaxError` em `type X = ...` | ruff usando Python do sistema (3.12) | Configurar `target-version = "py313"` no ruff.toml |
| pytest `ModuleNotFoundError` | Módulo não no path | `pythonpath = ["src"]` em `[tool.pytest.ini_options]` |
| ChatOpenAI params | API mudou entre versões | Usar `api_key=` e `base_url=` (não `openai_api_key=`) |

## Estrutura de Diretórios Recomendada

```
src/vrp_benchmark/
  core/           # domínio imutável (domain, metrics, protocols, registry)
  adapters/
    io/            # parsers VRPLIB, Solomon
    classical/     # heurísticas puras + adapters
    llm/           # gateway, cache, grafo LangGraph, nodes, prompts, adapters
  pipeline/        # composição funcional de experimentos
  analysis/        # Wilcoxon, Friedman, ECDF, gap-to-BKS
  storage/         # SQLite para persistência
```

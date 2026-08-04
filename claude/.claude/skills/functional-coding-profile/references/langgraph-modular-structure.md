# LangGraph Multi-Agent Pipeline — Modular File Structure

## Context

June 2026, projeto-glauco (UDESC). A LangGraph pipeline with 17 parallel agents analyzing
Hyperledger Fabric chaincodes via codebase-memory-mcp grew to 430 lines in a single
`pipeline.py` (god module). Modularization into 7 files eliminated the god module
while keeping zero circular dependencies.

## When to Apply

- LangGraph project exceeds 400 lines in a single file
- Pipeline has ≥3 distinct concerns (state, nodes, graph builder, entry point)
- Fan-out pattern with `Send` used for parallel agent execution
- MCP tools shared across parallel agents

## Target File Structure

```
src/<package>/
  __init__.py        # version, package docstring
  __main__.py        # CLI entry point (minimal)
  config.py          # constants + module-level singletons (shared MCP session, locks)
  state.py           # Pydantic models: PipelineState, AgentResult
  helpers.py         # pure functions: load, parse, truncate
  codebase_mcp.py    # MCP adapter (if applicable)
  graph.py           # build_graph() + _fan_out()
  pipeline.py        # run_pipeline() — entry point only, no node logic
  nodes/
    __init__.py      # re-exports all nodes
    setup.py         # setup_node
    index.py         # index_node
    agents.py        # run_agent_node (fan-out target)
    aggregate.py     # aggregate_node
```

## Module Responsibilities

| Module | Size | Responsibility |
|--------|:----:|---------------|
| `config.py` | ~20 lines | Constants, shared MCP session (`_shared_client`, `_shared_tool_map`, `_tool_lock`) |
| `state.py` | ~30 lines | Pydantic models (`PipelineState`, `AgentResult`) |
| `helpers.py` | ~50 lines | Pure functions: `load_prompts()`, `truncate()`, `parse_agent_output()` |
| `graph.py` | ~50 lines | `build_graph()` + `_fan_out()`, imports all nodes |
| `pipeline.py` | ~70 lines | `run_pipeline()` — creates state, invokes graph, returns output path |
| `nodes/setup.py` | ~40 lines | Validates repo, loads prompts, returns partial state |
| `nodes/index.py` | ~65 lines | Indexes repo via MCP, populates shared session singleton |
| `nodes/agents.py` | ~120 lines | `run_agent_node` — ReAct loop with shared MCP session + `asyncio.Lock` |
| `nodes/aggregate.py` | ~90 lines | Deduplicates, sorts, saves report, cleans up shared session |

## Dependencies (acyclic)

```
config ←── state, helpers, nodes
state  ←── nodes
helpers ←── nodes
nodes  ←── graph
graph  ←── pipeline
pipeline ←── main.py, __main__.py
```

Zero cycles. Every import is top-down.

## Key Patterns

### 1. Shared MCP Session (config.py)

```python
import asyncio

_shared_client: object | None = None
_shared_tool_map: dict[str, BaseTool] = {}
_shared_project: str = ""
_tool_lock = asyncio.Lock()
```

Populated by `index_node`, consumed by `run_agent_node`, cleaned up by `aggregate_node`.
The `asyncio.Lock` serializes tool calls across parallel agents sharing one MCP process.

### 2. Fan-out Target Must Handle dict State

LangGraph `Send` sends state as `dict`, NOT as the Pydantic model:

```python
async def run_agent_node(state: PipelineState | dict) -> dict[str, Any]:
    if isinstance(state, dict):
        state = PipelineState(**state)
    assert isinstance(state, PipelineState)
    # ... rest of logic
```

Missing this causes `AttributeError: 'dict' object has no attribute 'agent_id'`.

**CRITICAL:** `Send` only passes the fields you include in its dict. Include ALL fields the target node needs:

```python
def _fan_out(state: PipelineState) -> list[Send]:
    return [
        Send("run_agent", {
            "agent_id": agent_id,
            "system_prompt": state.prompts[agent_id],
            "project_name": state.project_name,   # ⚠️ REQUIRED
            "repo_path": state.repo_path,         # ⚠️ REQUIRED
            "model": state.model,                 # ⚠️ REQUIRED
            "temperature": state.temperature,     # ⚠️ REQUIRED
        })
        for agent_id in AGENT_IDS
    ]
```

### 3. Graph Builder with Conditional Edges

```python
def build_graph() -> CompiledStateGraph:
    graph = StateGraph(PipelineState)
    graph.add_node("setup", setup_node)
    graph.add_node("index", index_node)
    graph.add_node("run_agent", run_agent_node)
    graph.add_node("aggregate", aggregate_node)

    graph.add_edge(START, "setup")
    graph.add_edge("setup", "index")
    graph.add_conditional_edges("index", _fan_out, path_map=["run_agent"])
    graph.add_edge("run_agent", "aggregate")
    graph.add_edge("aggregate", END)
    return graph.compile()
```

## Pitfalls

1. **Burying node logic in graph builder.** Keep `build_graph()` under 50 lines — just wiring.
2. **Circular imports from nodes to config.** Config must be a leaf — imported by everything, imports nothing from the package.
3. **Creating MCP sessions per agent.** One binary × 17 = file descriptor exhaustion. Use shared session + lock.
4. **Forgetting dict→Pydantic conversion.** `Send` always sends dict. Always check at top of fan-out target.
5. **Send dict missing state fields.** `Send` only passes the fields you include in its dict — LangGraph merges it with accumulated state, but if a field's default is `""` and you didn't include it, downstream nodes get the default, not the value set by upstream nodes. Include ALL fields the target node reads: `project_name`, `repo_path`, `model`, `temperature` — not just `agent_id` and `system_prompt`. Session 2026-06-21: agent [15] received `project_name=""` because `_fan_out` omitted it.
6. **Parallel fan-out without reducer on shared fields.** When N parallel nodes all write to the same state field (e.g., `results`), the field MUST use `Annotated[list[T], operator.add]` (or equivalent reducer). Without it, LangGraph raises `InvalidUpdateError: Can receive only one value per step`. Pydantic `BaseModel` with `Annotated` works — LangGraph reads metadata via `typing.get_type_hints()`. Session 2026-06-21: 17 agents writing to `results` crashed until `operator.add` reducer was added.

## Source

Session 2026-06-21: projeto-glauco modularization. Pipeline went from 430-line god module
to 7 focused modules (660 total lines across 10 files). All tests passing. Zero cycles.

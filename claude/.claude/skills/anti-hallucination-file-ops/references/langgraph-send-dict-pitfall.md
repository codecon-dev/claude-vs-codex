# LangGraph Send API — dict vs Pydantic Pitfall

## Context

June 2026, projeto-glauco. A LangGraph fan-out pattern using `Send` failed with
`AttributeError: 'dict' object has no attribute 'agent_id'` because the target
node assumed `PipelineState` but received `dict`.

## The Bug

```python
# graph builder
def _fan_out(state: PipelineState) -> list[Send]:
    return [Send("run_agent", {"agent_id": aid, "system_prompt": p}) for aid in ids]

# target node — BUG: assumes PipelineState
async def run_agent_node(state: PipelineState) -> dict[str, Any]:
    agent_id = state.agent_id  # AttributeError: 'dict' object has no attribute 'agent_id'
```

## The Fix

Always handle both `dict` and Pydantic in fan-out target nodes:

```python
async def run_agent_node(state: PipelineState | dict) -> dict[str, Any]:
    if isinstance(state, dict):
        state = PipelineState(**state)
    agent_id = state.agent_id  # safe
```

## Why It Happens

LangGraph's `Send` API serializes state as `dict` (JSON-serializable). The runtime
passes this dict directly to the target node, bypassing Pydantic validation. Only
the initial state and edge-to-edge transitions go through Pydantic.

## Detection

- Symptom: `AttributeError: 'dict' object has no attribute 'X'` during fan-out execution
- Occurrence: only in nodes reached via `Send` (conditional edges with `path_map`)
- Nodes reached via `add_edge()` always receive the Pydantic model

## Prevention

```python
# Template for ALL fan-out target nodes
async def my_node(state: MyState | dict) -> dict[str, Any]:
    if isinstance(state, dict):
        state = MyState(**state)
    # ... rest uses state.my_field safely
```

## Source

Session 2026-06-21: projeto-glauco pipeline.py → run_agent_node failure.
Three attempts before root cause was identified. Fix: 3 lines.

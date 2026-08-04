# LangGraph Pipeline Debugging Patterns

## Core Issue: `Send` Fan-Out State Propagation

**Symptom:** Agents in a parallel fan-out receive empty/default state fields, causing
LLM hallucination or confusion.

**Root cause:** LangGraph `Send` creates a **partial state** for the target node.
Only fields explicitly included in the `Send` dict are propagated. Fields omitted
revert to their Pydantic model defaults (e.g., `""` for `str`, `{}` for `dict`).

This is NOT auto-merge with the graph-level state — it's a deliberate design to
allow per-branch state overrides.

### Diagnostic Signals

1. **Agent reports seeing wrong/empty values** — e.g., "Projeto MCP: (já indexado)"
   where the project name should appear but shows empty
2. **LLM hallucinates meaning from empty fields** — interprets whitespace or
   punctuation literally (e.g., treats "MCP" as the project name because the
   message reads "Projeto MCP: (já indexado)" with nothing after the colon)
3. **Some agents work, others don't** — if some fields are set at graph level
   but not in `Send`, behavior is non-deterministic across branches

### Debugging Flow

```
1. Identify which state fields the target node accesses
   → grep for `state.` in the target node function

2. Trace back to the `Send` call site (usually a `_fan_out` function)
   → verify every accessed field is in the Send dict

3. If any field is missing, the agent receives Pydantic default
   → add the field to Send dict
```

### Fix Pattern

```python
# BEFORE (broken): only agent_id and system_prompt
Send("run_agent", {
    "agent_id": agent_id,
    "system_prompt": state.prompts[agent_id],
})

# AFTER (fixed): all fields the target node needs
Send("run_agent", {
    "agent_id": agent_id,
    "system_prompt": state.prompts[agent_id],
    "project_name": state.project_name,
    "repo_path": state.repo_path,
    "model": state.model,
    "temperature": state.temperature,
})
```

### Defense in Depth: Singleton Fallback

Even with correct `Send`, add a fallback in the target node for critical fields:

```python
project = state.project_name or cfg._shared_project
```

This uses a module-level singleton (set during indexing) as a safety net if
the state field is somehow empty.

### Type Narrowing with Pydantic + LangGraph

LangGraph sometimes passes `dict` instead of the Pydantic model to `Send` targets.
Use an assert to narrow the type for type checkers:

```python
if isinstance(state, dict):
    state = PipelineState(**state)
assert isinstance(state, PipelineState)  # type narrowing for pyright
```

## Related: Pydantic Default Values Trap

When `PipelineState` has `project_name: str = ""`, any `Send` that omits
`project_name` gets the empty string, NOT the value from the graph-level state.
This is correct Pydantic behavior but surprising in the LangGraph context.

## Checklist for Fan-Out Debugging

- [ ] List all fields accessed by `state.` in target node
- [ ] Verify all are present in `Send` dict at call site
- [ ] Add singleton fallback for critical fields
- [ ] Verify type narrowing works for both `dict` and model inputs
- [ ] Test with a single agent before full 17-agent parallel run

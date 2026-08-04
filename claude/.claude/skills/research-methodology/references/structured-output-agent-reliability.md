# Structured Output Reliability with LLM Agents (2026)

## Context

June 2026, projeto-glauco (UDESC). 17 LangGraph agents using `ChatOpenAI` via OpenRouter
with `bind_tools()` for codebase-memory-mcp tool calling. 29% of agents failed to produce
parseable JSON output — the ReAct loop exhausted 15 iterations without a final answer,
leaving `response.content` containing mid-analysis thoughts like "Let me verify the imports...".

## Problem Space

LLM agents using tool calling (function calling) have a structural tension with structured
output enforcement. Research findings:

| Source | Finding |
|--------|---------|
| LangChain issue #28848 | `bind_tools()` and `with_structured_output()` are **mutually exclusive** — cannot be combined on the same model instance |
| LangChain Forum (2026) | Standard workaround: two-phase approach (tools → structured output in separate calls) |
| Tianpan.co (2025) | JSON mode via prompt is a "soft instruction", not a hard constraint — fails in production |
| n8n docs (2026) | "Structured output parsing is often not reliable when working with agents" |
| OpenRouter docs (2026) | `response_format` with `json_schema` supported for compatible models; DeepSeek has known bug with structured output + thinking mode (vllm #41132) |
| Reddit r/LangChain (2025) | `with_structured_output()` internally treats the schema as a tool — breaks concurrent tool calling |

## Solution: 3-Layer Defense

### Layer 1 — Multi-Strategy Parser (defense in depth)

Instead of a single `{...}` extraction, try 4 strategies in sequence, each attempted on
both raw text and repaired text (trailing commas, Unicode quotes, BOM removed):

1. **json_block**: ` ```json ... ``` ` fenced block
2. **braces**: first `{` to last `}`
3. **array**: `[...]` as fallback — extracts findings array directly
4. **keyvalue**: regex of `{...}` blocks with known field keys (`file`, `line`, `severity`, `description`, `confidence`)

### Layer 2 — Post-ReAct Gate (iteration exhaustion safety net)

When the ReAct loop exhausts `MAX_AGENT_ITERATIONS` without a final answer (`response.tool_calls`
still non-empty), inject a final message forcing JSON and call the LLM **without tools**:

```python
if response.tool_calls:
    messages.append(HumanMessage(
        content="ITERAÇÕES ESGOTADAS. Produza AGORA APENAS o JSON final. "
                "Responda SOMENTE com o bloco ```json ... ```."
    ))
    response = await llm.ainvoke(messages)  # no tools, forces text/JOSN
```

### Layer 3 — Strong System Prompt Appendix

Append to every system prompt:
```
Ao terminar, produza APENAS o JSON final.
```

## Why Not `response_format` / `with_structured_output()`

- `with_structured_output()` is incompatible with `bind_tools()` on the SAME model instance (LangChain #28848)
- `response_format={"type": "json_object"}` at API level may conflict with tool-calling responses
- DeepSeek v4 models have a bug where `json_schema` mode + reasoning mode produces output in `reasoning` field instead of `content` (vllm #41132)

## However: `with_structured_output()` as a SEPARATE gate call WORKS

The key insight (user suggestion, confirmed via LangChain docs): `with_structured_output()` works
fine on a SEPARATE model instance — the conflict only occurs when you try to bind BOTH tools
and structured output to the SAME model. The architecture becomes:

```
llm = ChatOpenAI(...)

# ReAct loop — tools only (no structured output)
llm_with_tools = llm.bind_tools(tools)

# Post-ReAct gate — structured output only (no tools)
llm_structured = llm.with_structured_output(AgentReport, method="json_mode")
```

**Why `method="json_mode"` (not `json_schema`):**

| Method | What it does | Compatibility |
|--------|-------------|---------------|
| `json_mode` | `response_format={"type": "json_object"}` — forces valid JSON, any shape | Wide — works with any OpenAI-compatible API |
| `json_schema` | `response_format={"type": "json_schema", "json_schema": {...}}` — enforces exact schema | Narrow — DeepSeek has known bug (vllm #41132), strict schema rules |

`json_mode` + Pydantic validation on receipt is the sweet spot: forces JSON without depending
on schema enforcement that breaks on some providers.

### Pydantic Model for Structured Output

```python
from pydantic import BaseModel, Field
from typing import Any

class AgentReport(BaseModel):
    """Schema for structured output — injected via response_format={"type": "json_object"}."""
    agent_id: str = Field(default="", description="ID do agente (ex: 'V-01', '01')")
    agent_name: str = Field(default="", description="Nome do agente especialista")
    vulnerability_name: str = Field(default="", description="Nome da vulnerabilidade analisada")
    findings: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Lista de findings. Cada finding é um objeto com file, line, function, "
                    "severity, confidence, description, evidence, reasoning, etc.",
    )
```

### Complete Gate Pattern (agents.py)

```python
# ReAct loop (unchanged)
for _iteration in range(MAX_AGENT_ITERATIONS):
    response = await llm_with_tools.ainvoke(messages)
    # ... tool execution ...

# Post-ReAct gate: structured output via API
if response.tool_calls:
    print(f"[{agent_id}] Loop esgotado — forçando structured output...")
else:
    print(f"[{agent_id}] Extraindo structured output...")

try:
    report = await llm_structured.ainvoke(messages)
    # report is AgentReport (Pydantic) or dict
    if isinstance(report, dict):
        result = AgentResult(
            agent_id=report.get("agent_id", agent_id),
            agent_name=report.get("agent_name", ""),
            vulnerability_name=report.get("vulnerability_name", ""),
            findings=report.get("findings", []),
        )
    else:
        result = AgentResult(
            agent_id=report.agent_id or agent_id,
            agent_name=report.agent_name,
            vulnerability_name=report.vulnerability_name,
            findings=report.findings,
        )
    return {"results": [result]}
except Exception:
    pass  # fall through to multi-strategy parser

# Fallback: multi-strategy parser (4 strategies + repair)
result = parse_agent_output(str(response.content), agent_id)
return {"results": [result]}
```

## Final Architecture (5 layers, Jun 2026)

```
Layer 0 — Structured Output via API
  llm.with_structured_output(AgentReport, method="json_mode")
  ↓ (falls through on API failure)

Layer 1 — JSON fenced block
  regex: ```json ... ```
  ↓ (falls through if no block found)

Layer 2 — Braces extraction
  first { to last }
  ↓ (falls through if no braces)

Layer 3 — Array extraction
  [...] as findings list
  ↓ (falls through if no array)

Layer 4 — Key-value regex
  individual {...} blocks with known field keys
  ↓ (falls through to error)

Error: "JSON não encontrado (4 estratégias esgotadas)"
```

## Key Papers & References

- vllm-project/vllm issue #41132 — DeepSeek V3.2 & V4 incorrect structured output when thinking enabled
- langchain-ai/langchain issue #28848 — `bind_tools` not callable after `with_structured_output`
- OpenRouter Structured Outputs docs — openrouter.ai/docs/guides/features/structured-outputs
- collinwilkins.com/articles/structured-output — "LLM Structured Outputs: Schema Validation for Real Pipelines (2026)"
- tianpan.co/blog/2025-10-29-structured-outputs-llm-production — "Beyond JSON Mode: Getting Reliable Structured Outputs from LLMs in Production"

## Source

Session 2026-06-21: projeto-glauco JSON parse failure diagnosis. Web search + web_extract
across OpenRouter docs, LangChain GitHub issues, LangChain Forum, Reddit r/LangChain,
vllm GitHub, and independent blogs. Implemented 3-layer defense.

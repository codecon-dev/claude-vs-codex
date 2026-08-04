# OpenCode Plan Audit — Session 2026-05-30

> Worked example of the Pass 0-4 audit methodology applied to a real plan.
> **46 bugs found across 4 passes.** Plan: RIG + RepoAnchor + Quality Pipeline for `~/.config/opencode/`.

## Context

Project: OpenCode configuration hub (`~/.config/opencode/`). Dual Python venvs (root + `tools/scripts/`).
TypeScript tools use `import { tool } from "@opencode-ai/plugin"` with `context.worktree`.
Agent prompts are `.md` files with YAML frontmatter listing allowed tools.

---

## Pass 0 — Filesystem Cross-Reference (25 bugs)

**Method:** Verified every path, import, pattern, dependency, and tool name against actual files on disk.
This pass alone caught 54% of all bugs.

### Path errors (5 bugs)
- `uv run python tools/scripts/x.py` → fails: root venv lacks tools/scripts deps. Fixed: `uv run --project tools/scripts/ python x.py`
- `workspaceRoot` → undefined. Fixed: `context.worktree`
- `from tools.scripts.memory_router import ROUTES` → path broken. Fixed: `sys.path.insert(0, 'tools/scripts')`
- `import type { ToolDefinition } from "../types"` → invented API. Fixed: `import { tool } from "@opencode-ai/plugin"`
- `||` (double pipe) in markdown table → breaks formatting. Fixed: `|`

### Dependency errors (3 bugs)
- `from jsonschema import validate` → not in `pyproject.toml`. Fixed: use `json.load` + manual asserts
- `import yaml` → `pyyaml` not installed. Fixed: document `uv add pyyaml` as pre-requisite; use grep-based KPIs
- `npx tsc --noEmit` → no `tsconfig.json`. Fixed: replaced with import verification (later revised again in Pass 3)

### Config fabrication (5 bugs)
- `[tool.uv.sources]` → doesn't exist in `pyproject.toml`. Fixed: use `[project.dependencies]` and `[dependency-groups]`
- `[project.scripts]` in root → root has no entry points. Fixed: use `tools/scripts/pyproject.toml`
- `[project.optional-dependencies]` → PEP 735 uses `[dependency-groups]`. Fixed
- `--output` and `--validate` flags → not documented in algorithm. Fixed: remove invented flags
- `uv.lock` ALL entries → 100+ transitive deps. Fixed: filter direct only (≤30)

### Tool name errors (2 bugs)
- `codebase_memory_mcp` → MCP tools use `mcp_<server>_<tool>` prefix. Fixed: `mcp_codebase_memory_mcp_search_graph`
- `rig_query` referenced but not in agent YAML frontmatter tool lists. Fixed: add `rig_query: true`

### Schema errors (2 bugs)
- `build_command` was `required` but `script` and `static-site` components have none. Fixed: make optional
- `$id: "https://opencode.local/..."` → fictitious domain. Fixed: `urn:opencode:rig:v1`

### Trigger/gitignore/consistency errors (8 bugs)
- Quality tracker had no mechanism to trigger collection. Fixed: add AGENTS.md instruction
- `.opencode/metrics/quality.jsonl` auto-generated but not in `.gitignore`. Fixed
- AGENTS.md Commands used wrong `uv run` path (inconsistent with plan body). Fixed
- `--rig` flag passed by T2 but not documented in T1 query mode. Fixed
- Multi-word keywords like `"what does"` can't match whitespace tokenization. Fixed: atomic keywords
- T9 used old `ToolDefinition` pattern (same bug as T2, propagated). Fixed
- Python template had `\\\"` escapes from string nesting. Fixed: real `"""`
- `marksman` listed as required system dep → it's an LSP, not build-critical. Moved to optional diagnostic

---

## Pass 1 — Structural Gaps (8 bugs)

**Method:** Checked for missing sections, undocumented modes, literature gaps.
Bugs found: missing ARISE paper citation, undocumented query mode, missing `uv add pyyaml` task,
missing AGENTS.md entry for `rig_query`, missing `.gitignore` guidance, `system_deps` version ambiguity,
`--record` JSON CLI fragility.

### Key findings
- ARISE (arXiv:2605.03117, May 2026) adds data-flow slicing, +17.0 Function Recall@1
- T1 only documented generation mode; T2 needed query mode too
- `uv add pyyaml` was mentioned but no task scheduled it
- Record mode using JSON on CLI is fragile for nested agent-generated JSON

---

## Pass 2 — Internal Consistency (8 bugs)

**Method:** Checked for contradictions between plan sections, inconsistent commands, misleading language.

### Key findings
- "OBRIGATÓRIA" + graceful degradation fallback = contradictory rule
- RIG paper gains measured on Claude Code/Cursor/Codex, not OpenCode → added transferability caveat
- RepoAnchor paper is primarily diagnostic, pattern is experimental → added experimental status note

---

## Pass 3 — Runtime Execution (5 bugs)

**Method:** Mental simulation of each command at runtime. "If I ran this command right now from the project root, would it work?"

### BUG-42: CWD vs Script Path (CRITICAL — 19 locations affected)
**Root cause:** `uv run --project tools/scripts/ python <script>.py` uses the tools/scripts VENV but runs from PROJECT ROOT CWD. `python build_graph.py` looks for the script at `./build_graph.py`, not `./tools/scripts/build_graph.py`.

**Why Pass 0-2 missed it:** All previous passes assumed `--project` changed the working directory. It doesn't — it only resolves dependencies from the target project's `pyproject.toml`.

**Fix:** Every command changed from `python <script>.py` to `python tools/scripts/<script>.py`. Affected: T1 Query Mode, T2 TS wrapper, T4 usage/KPI, T5 trigger/query/KPIs, T8 persistence, verification section — 19 locations total.

### BUG-43: Node can't parse TypeScript
`node --check tools/rig-query.ts` fails because Node.js doesn't understand TypeScript syntax (type annotations, `import { tool }` from `@opencode-ai/plugin`). Replaced with `grep -c '@opencode-ai/plugin'`.

### BUG-44: Literature claim vs tool capability
Plan claimed `mcp_codebase_memory_mcp_search_graph` provides data-flow slicing. ARISE paper introduces its OWN graph with statement-level definition-use edges. codebase-memory-mcp provides STRUCTURAL graph only (files/classes/functions/calls). The two are different graph types. Fixed by acknowledging the gap and recommending AST-based data-flow analysis as complement.

### BUG-45: Tool auto-discovery assumption
Plan assumed OpenCode auto-discovers new `tools/*.ts` files. Verified: `export default tool({...})` in `tools/` is auto-detected. Added note to T2 documenting this.

### BUG-46: Phase numbering conflict
T3 introduced "PHASE 0" as new scaffolding step, but explore agent already has phase numbering (1-3). Renamed to "Phase 0 (Scaffolding) — PRE-existente" to clarify it runs before existing phases.

---

## Bug Distribution by Pass

| Pass | Count | % | Dominant Category |
|------|-------|---|-------------------|
| Pass 0 (Filesystem) | 25 | 54% | Path/pattern errors |
| Pass 1 (Structural) | 8 | 17% | Missing sections, literature |
| Pass 2 (Consistency) | 8 | 17% | Contradictions, caveats |
| Pass 3 (Runtime) | 5 | 11% | CWD, tool capability, numbering |

## Bug Distribution by Severity

| Severity | Count | Examples |
|----------|-------|----------|
| CRITICAL | 14 | Wrong tool pattern, CWD mismatch, invented config sections, missing deps |
| IMPORTANTE | 14 | MCP tool prefix, import paths, missing triggers, literature precision |
| MODERADO | 18 | Keyword atomics, naming, .gitignore, contradictory language |

---

## Key Takeaways for Plan Auditing

1. **Pass 0 catches 54% of bugs alone.** Always cross-reference with actual files first. Never trust memory.
2. **Dual-venv projects are a trap.** `uv run --project` sets the venv but NOT the CWD. Verify every command's working directory independently. This single trap created 19 bugs in one plan.
3. **Tool patterns must be READ, not remembered.** Even when you "know" the pattern, re-read 2 source files to confirm. The `ToolDefinition` + `Bun.$` pattern was invented; the real pattern was `import { tool } from "@opencode-ai/plugin"`.
4. **Config sections cannot be assumed.** `pyproject.toml`, `package.json`, `opencode.jsonc` — read them before referencing their structure. PEP 735 changed `optional-dependencies` to `dependency-groups`.
5. **Literature claims need verification.** ARISE's +17.0 data-flow gain requires a SEPARATE graph type from what codebase-memory-mcp provides. Don't attribute capabilities to tools they don't have.
6. **Multi-pass is essential.** No single pass catches everything. Pass 0 catches path errors, Pass 1 catches structural gaps, Pass 2 catches contradictions, Pass 3 catches runtime failures. Each pass reveals bugs invisible to previous passes.
7. **Plan headers should list new deps explicitly.** `uv add pyyaml` was mentioned but no task scheduled it — pre-requisites need task-level assignment, not just header notes.
8. **JSON on CLI is a fragility vector.** Agent-generated JSON with nested quotes breaks `--record '...'`. Prefer stdin pipes.

# Cross-Reference Audit: Worked Example (OpenCode Config Hub)

> From session 2026-05-30: auditing plan `RIG + RepoAnchor + Quality Pipeline`
> against actual project at `~/.config/opencode/`.

## Methodology

**Pass 0 (Filesystem Cross-Reference)** was run BEFORE any other pass.
This caught 25 bugs that would have broken execution. Without Pass 0,
the plan would have failed on 12 critical issues.

### Files Read for Cross-Reference

| Plan Claim | File Checked | Finding |
|------------|-------------|---------|
| "Use `ToolDefinition` + `Bun.$`" | `tools/codebase-query.ts:1` | Real pattern: `import { tool } from "@opencode-ai/plugin"` |
| "`workspaceRoot` variable" | `tools/codebase-query.ts:27` | Real variable: `context.worktree` |
| "`path` import" | `tools/repo-map.ts:2` | Real import: `import path from "path"` with `import.meta.dir` |
| "Parse `[tool.uv.sources]`" | `pyproject.toml` | Section doesn't exist. Uses `[project.dependencies]` + `[dependency-groups]` |
| "Parse `[project.scripts]`" (root) | `pyproject.toml` | Root has no `[project.scripts]`. Only `tools/scripts/pyproject.toml` has it. |
| "All entries from `uv.lock` → runtime-depends" | N/A (logic) | Would produce 100+ transitive deps. Should filter to direct only. |
| "`from jsonschema import validate`" | `pyproject.toml:7-29` | `jsonschema` not in dependencies |
| "`import yaml`" | `pyproject.toml:7-29` | `pyyaml` not in dependencies |
| "`uv run index-status`" | `tools/scripts/pyproject.toml:32` | Entry point in tools/scripts, needs `uv run --project tools/scripts/` |
| "`codebase_memory_mcp` tool" | `opencode.jsonc:91-116` | MCP tools are prefixed: `mcp_codebase_memory_mcp_search_graph` |
| "`rig_query` in explore agent" | `agents/explore.md:4-19` | Tool not in YAML frontmatter `tools:` list |
| "`rig_query` in debugger agent" | `agents/debugger.md:4-12` | Tool not in YAML frontmatter `tools:` list |
| "`|| **RIG**` in markdown table" | Markdown spec | Double pipe breaks table formatting |
| "`npx tsc --noEmit`" | No `tsconfig.json` in project | `tsc` would fail without module resolution config |
| "`marksman` as system_dep" | `AGENTS.md:227` | Marksman is LSP, not build dependency |
| "`tree-sitter >=0.23` inline version" | YAML spec | Ambiguous for automated parsing |
| "Keywords `"what does"`, `"test command"`" | Tokenization logic | Whitespace split would break compound keywords |

### Root Causes (Why These Bugs Happen)

1. **Pattern memory decay:** Writing tool code from memory instead of reading 2 existing files
2. **Config section hallucination:** Assuming `[tool.uv.sources]` exists because uv projects "usually" have it
3. **Transitive assumption:** "uv.lock has all deps, so include them all" — wrong for context quality
4. **Venv blindness:** Forgetting the project has TWO separate venvs (root + tools/scripts/)
5. **MCP naming unawareness:** Not knowing MCP tools get prefixed by the OpenCode harness
6. **Frontmatter blindness:** Forgetting agents have explicit tool allowlists in YAML headers

### Prevention Checklist

Before finalizing any plan that touches an existing project:

- [ ] Read 2+ existing files of each TYPE the plan creates (tool wrappers, scripts, agents)
- [ ] Read the actual `pyproject.toml`/`package.json` — don't assume sections
- [ ] Check all `import` statements against actual dependency lists
- [ ] Verify all CLI commands work with the project's venv/package-manager setup
- [ ] Check agent tool lists (YAML frontmatter) when adding new tool references
- [ ] Validate markdown table syntax (single `|`, not `||`)
- [ ] Test tokenization logic against sample keywords (no compound keywords with spaces)
- [ ] Document all new dependencies explicitly

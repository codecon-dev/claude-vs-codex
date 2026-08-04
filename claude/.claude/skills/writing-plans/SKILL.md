---
name: writing-plans
description: "Write implementation plans: bite-sized tasks, paths, code."
version: 1.2.0
author: Hermes Agent (adapted from obra/superpowers)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [planning, design, implementation, workflow, documentation]
    related_skills: [requesting-code-review]
    # removidas (nao existem neste projeto): subagent-driven-development, test-driven-development
---

# Writing Implementation Plans

## Overview

Write comprehensive implementation plans assuming the implementer has zero context for the codebase and questionable taste. Document everything they need: which files to touch, complete code, testing commands, docs to check, how to verify. Give them bite-sized tasks. DRY. YAGNI. TDD. Frequent commits.

Assume the implementer is a skilled developer but knows almost nothing about the toolset or problem domain. Assume they don't know good test design very well.

**Core principle:** A good plan makes implementation obvious. If someone has to guess, the plan is incomplete.

## When to Use

**Always use before:**
- Implementing multi-step features
- Breaking down complex requirements
- Delegating implementation to subagents via the `Agent` tool

**Don't skip when:**
- Feature seems simple (assumptions cause bugs)
- You plan to implement it yourself (future you needs guidance)
- Working alone (documentation matters)

## Bite-Sized Task Granularity

**Each task = 2-5 minutes of focused work.**

Every step is one action:
- "Write the failing test" — step
- "Run it to make sure it fails" — step
- "Implement the minimal code to make the test pass" — step
- "Run the tests and make sure they pass" — step
- "Commit" — step

**Too big:**
```markdown
### Task 1: Build authentication system
[50 lines of code across 5 files]
```

**Right size:**
```markdown
### Task 1: Create User model with email field
[10 lines, 1 file]

### Task 2: Add password hash field to User
[8 lines, 1 file]

### Task 3: Create password hashing utility
[15 lines, 1 file]
```

## Plan Document Structure

### Header (Required)

Every plan MUST start with:

```markdown
# [Feature Name] Implementation Plan

> **Execution note:** implement this plan task-by-task; delegate with the `Agent` tool only if the user asks.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

---
```

### Task Structure

Each task follows this format:

````markdown
### Task N: [Descriptive Name]

**Objective:** What this task accomplishes (one sentence)

**Files:**
- Create: `exact/path/to/new_file.py`
- Modify: `exact/path/to/existing.py:45-67` (line numbers if known)
- Test: `tests/path/to/test_file.py`

**Step 1: Write failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

**Step 2: Run test to verify failure**

Run: `pytest tests/path/test.py::test_specific_behavior -v`
Expected: FAIL — "function not defined"

**Step 3: Write minimal implementation**

```python
def function(input):
    return expected
```

**Step 4: Run test to verify pass**

Run: `pytest tests/path/test.py::test_specific_behavior -v`
Expected: PASS

**Step 5: Commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specific feature"
```
````

## Writing Process

### Step 1: Understand Requirements

Read and understand:
- Feature requirements
- Design documents or user description
- Acceptance criteria
- Constraints

### Step 2: Explore the Codebase

Use the native tools to understand the project:

```
# Understand project structure (find files by name pattern)
Glob(pattern="src/**/*.py")

# Look at similar features (search file contents)
Grep(pattern="similar_pattern", path="src/", glob="*.py")

# Check existing tests
Glob(pattern="tests/**/*.py")

# Read key files
Read(file_path="src/app.py")
```

`Glob` finds files by path pattern; `Grep` searches inside them. When the repo is
indexed, `mcp__codebase-memory-mcp__get_architecture` gives the high-level map in
one call instead of many.

### Step 3: Design Approach

Decide:
- Architecture pattern
- File organization
- Dependencies needed
- Testing strategy

### Step 4: Write Tasks

Create tasks in order:
1. Setup/infrastructure
2. Core functionality (TDD for each)
3. Edge cases
4. Integration
5. Cleanup/documentation

### Step 5: Add Complete Details

For each task, include:
- **Exact file paths** (not "the config file" but `src/config/settings.py`)
- **Complete code examples** (not "add validation" but the actual code)
- **Exact commands** with expected output
- **Verification steps** that prove the task works

### Step 6: Review the Plan

Check:
- [ ] Tasks are sequential and logical
- [ ] Each task is bite-sized (2-5 min)
- [ ] File paths are exact
- [ ] Code examples are complete (copy-pasteable)
- [ ] Commands are exact with expected output
- [ ] No missing context
- [ ] DRY, YAGNI, TDD principles applied

### Step 7: Save the Plan

```bash
mkdir -p docs/plans
# Save plan to docs/plans/YYYY-MM-DD-feature-name.md
git add docs/plans/
git commit -m "docs: add implementation plan for [feature]"
```

## Principles

### DRY (Don't Repeat Yourself)

**Bad:** Copy-paste validation in 3 places
**Good:** Extract validation function, use everywhere

### YAGNI (You Aren't Gonna Need It)

**Bad:** Add "flexibility" for future requirements
**Good:** Implement only what's needed now

```python
# Bad — YAGNI violation
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.preferences = {}  # Not needed yet!
        self.metadata = {}     # Not needed yet!

# Good — YAGNI
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
```

### TDD (Test-Driven Development)

Every task that produces code should include the full TDD cycle:
1. Write failing test
2. Run to verify failure
3. Write minimal code
4. Run to verify pass

Escreva o teste antes da implementacao (RED-GREEN-REFACTOR).

### Frequent Commits

Commit after every task:
```bash
git add [files]
git commit -m "type: description"
```

## Common Mistakes

### Wrong Integration Pattern
**Before planning, confirm HOW the user wants to integrate.** Don't assume MCP server, plugin, CLI wrapper, or native tool — ask or check docs first.

**Bad:** User asks to extend their agent → you plan an MCP server architecture
**Good:** User asks to extend their agent → you check what the tool actually
supports (skills in `.claude/skills/`, hooks in `settings.json`, an MCP server in
`.mcp.json`) → plan against the mechanism they actually use

When the user explicitly rejects your proposed approach (e.g. "não quero MCP, quero tools nativas"), STOP and re-plan from scratch using the correct pattern. Don't try to retrofit the old plan.

### Vague Tasks

**Bad:** "Add authentication"
**Good:** "Create User model with email and password_hash fields"

### Incomplete Code

**Bad:** "Step 1: Add validation function"
**Good:** "Step 1: Add validation function" followed by the complete function code

### Missing Verification

**Bad:** "Step 3: Test it works"
**Good:** "Step 3: Run `pytest tests/test_auth.py -v`, expected: 3 passed"

### Missing File Paths

**Bad:** "Create the model file"
**Good:** "Create: `src/models/user.py`"

## Audit and Validate (Before Execution)

**A plan is a hypothesis until validated against source documentation.** Before
handing a plan to execution, run an audit pass. This catches API errors,
wrong imports, nonexistent format options, missing dependencies, and
inconsistencies between sections.

### When to audit

- Plan references external APIs, SDKs, or libraries (not just your own code)
- Plan was written from memory or summary (not by re-reading docs in this turn)
- Plan has 10+ tasks (higher surface area for drift)
- User explicitly asks for review/validation

### How to audit

Use **multiple passes** with distinct focus areas. Each pass catches bugs the previous pass can't see.
**Pass 0 is mandatory for plans that touch existing projects.** Skip it only for greenfield plans with zero existing code.

**Pass 0: Filesystem Cross-Reference (MANDATORY for existing projects)** — This is the highest-ROI pass. Before any other audit, verify EVERY claim in the plan against the ACTUAL files on disk. Plans written from memory or summary routinely fabricate:
- Tool/import patterns that don't match the project's actual code (e.g. inventing `ToolDefinition` + `Bun.$` when the project uses `import { tool } from "@opencode-ai/plugin"`)
- Paths that don't resolve (e.g. `uv run python tools/scripts/x.py` when the project uses dual venvs and needs `uv run --project tools/scripts/ python x.py`)
- Dependencies that aren't installed (e.g. `from jsonschema import validate` when `jsonschema` isn't in `pyproject.toml`)
- Tool names that don't exist (e.g. bare `codebase_memory_mcp` when MCP tools are prefixed `mcp__codebase-memory-mcp__search_graph`)
- Config sections that don't exist (e.g. `[tool.uv.sources]` when the project uses `[project.dependencies]`)

**Procedure:**
1. For each file path in the plan: `Read` or `Grep` to confirm it exists or its parent dir exists
2. For each code snippet claiming to follow "existing pattern": read 1-2 actual files to verify the pattern matches (imports, function signatures, tool wrappers)
3. For each dependency/import: check `pyproject.toml`, `package.json`, or equivalent to confirm it's installed
4. For each CLI command: verify the flags and syntax match the actual tool version
5. For each external tool reference (MCP, LSP, etc.): verify the exact name/path matches the project config

**Pass 1: Syntax verification** — Check format strings, enum values, package names, dependency existence. Catch typos, wrong casing, missing deps.

**Pass 2: Source verification** — Read actual source code or official docs. Verify EVERY function signature, import path, parameter name, return type. The official docs may contradict assumptions.

**Pass 3: Runtime correctness** — Can each code snippet execute standalone? Are all variables defined within the snippet? Do patterns document their data structure assumptions? Would multiline attribute values break?

**Crucial check for Pass 3:** For every CLI command, ask "if I run this exact command from the project root RIGHT NOW, will it work?" Pay special attention to:
- **Working directory vs script path:** `uv run --project subdir/ python script.py` uses subdir's venv but runs from CWD. If `script.py` is in `subdir/`, it won't be found. Use `python subdir/script.py` or verify the working directory.
- **Tool runtime vs check-time:** `node --check file.ts` fails on TypeScript. `npx tsc --noEmit` needs tsconfig.json. Verify the actual tool works on the actual file type.
- **Literature claims vs tool capabilities:** Papers describe ideal systems. Don't attribute paper capabilities to installed tools without verifying. ARISE's data-flow slicing ≠ codebase-memory-mcp's structural graph.

**Pass 4: Cross-section consistency** — Does section A contradict section B? Does the Quick Reference match the detailed docs? Are all referenced components actually documented?

### Common bugs found by audits

| Pattern                          | Example                                    | Fix                                  |
|----------------------------------|--------------------------------------------|--------------------------------------|
| Wrong format/enum value          | `format="raw_text"` doesn't exist          | Check source: it's `"raw"`           |
| Wrong import path                | `from lib.module import func`              | Verify in source or PyPI/GitHub      |
| Missing hidden dependency        | SDK depends on nodejs-wheel (~30MB)        | Check `install_requires` or README   |
| Wrong package name               | npm `poml` ≠ POML package                  | Verify on registry                   |
| **kwargs unpacking — check docs  | `client.call(**result)` assumed dangerous  | Verify official pattern; some APIs     |
|                                   | when docs show it as recommended           | return dicts DESIGNED for **unpacking  |
| Used but undocumented component  | `<human-msg>` in examples but not in ref   | Add to reference or remove           |
| Tasks too large                  | Single task creates 300-line file          | Split into 2-5 min chunks            |
| Unsourced claims                 | "solo-dev risk" without evidence           | Source or remove                     |
| **Undefined variable in snippet** | Pydantic section uses `client` never defined| Every code block must be self-contained|
| **Multiline XML attribute**      | `<let value='[\n  {...}\n]'/>` fails parse | Use `<let src="file.json">` instead  |
| **Undocumented data assumption** | Template accesses `doc.metadata.source`    | Add "Data structure assumption" note |
| **Tool wrapper pattern mismatch** | Plan invents `ToolDefinition` + `Bun.$` but project uses `import { tool } from "@opencode-ai/plugin"` | Read 2 existing tool files to extract the real pattern before writing any tool code |
| **Dual-venv path error** | `uv run python tools/scripts/x.py` when project has separate `tools/scripts/.venv/` | Use `uv run --project tools/scripts/ python x.py` — check `pyproject.toml` for venv isolation |
| **Missing dependency import** | Plan's KPI validation uses `import yaml` / `from jsonschema import validate` but deps not in `pyproject.toml` | Check `pyproject.toml` dependencies before writing validation code; prefer stdlib-only KPIs |
| **MCP tool name without prefix** | Referencing `codebase_memory_mcp` as tool name | No Claude Code as tools MCP seguem `mcp__<server>__<tool>` (duplo underscore) — confira os nomes reais em `claude mcp list` / `.mcp.json` |
| **Config section fabrication** | Plan references `[tool.uv.sources]` that doesn't exist in actual `pyproject.toml` | Read the actual config file; don't assume sections exist based on memory or convention |
| **Agent tool list not updated** | Plan adds tool to agent workflow but forgets the YAML frontmatter `tools:` list | When adding a new tool to an agent's workflow, always include a step to update the frontmatter |
| **Contradictory language** | Plan says \"OBRIGATÓRIA\" but then provides graceful degradation fallback — the reader can't tell which takes precedence | Use \"REQUIRED when X available\" instead of absolute mandatory + fallback; make the condition explicit in the rule text |
| **JSON on CLI** | Plan passes complex JSON inline on command line as `--record '{\"key\":\"value\",...}'` — nested quotes break with agent-generated content | Prefer stdin pipe for complex data: `echo '...' | script.py --record` |
| **CWD ≠ venv directory** | `uv run --project subdir/ python script.py` finds the right venv but runs from CWD — `script.py` must be at CWD or use full path `python subdir/script.py` | Always verify both venv resolution AND script path resolution independently; `--project` only affects the former |
| **Node on TypeScript** | `node --check file.ts` fails because Node doesn't parse TypeScript syntax | Use `grep` to verify imports, or accept that syntax validation needs `tsc` with proper config |
| **Literature attribution** | Plan claims tool X provides capability Y based on paper Z, but paper Z describes its OWN tool, not tool X | Verify: read the paper's methodology section — does it use the same tool? Does the installed tool's docs list this capability? |

### Audit output format

Add an AUDIT LOG section to the plan header:

```markdown
## AUDIT LOG (v1 → v2)

N issues found and fixed:

| ID    | Severity  | Issue                           | Fix                                 |
|-------|-----------|---------------------------------|-------------------------------------|
| BUG-1 | Critical  | format="raw_text" doesn't exist | Changed to format="raw"             |
| BUG-2 | Significant | Missing dependency X          | Added to install instructions       |
```

This makes the plan self-documenting — future readers see what was caught.

See `references/example-audited-plan.md` for a concrete example with 30 bugs
caught across 3 audit passes.

See `references/cross-reference-audit-example.md` for a Pass 0 (Filesystem Cross-Reference)
worked example: 25 bugs caught in a single plan by verifying every path, import, tool name,
and command against actual project files.

See `references/opencode-plan-audit-session-2026-05-30.md` for a complete 3-pass audit
trail on an OpenCode project plan: 41 bugs total, categorized by pass and bug type, with
root cause analysis of each category.

## Execution Handoff

After saving the plan, offer the execution approach:

**"Plan complete and saved. Want me to execute it task by task, or dispatch a
fresh subagent per task with two-stage review (spec compliance, then code
quality)?"**

Default to executing inline — it is cheaper and keeps you in the loop. Delegate
only when the user asks for it. When delegating:
- Fresh `Agent` call per task, with the full task spec in the prompt (subagents
  share no context with you)
- Spec compliance review after each task
- Code quality review after spec passes — the `/requesting-code-review` skill or
  the built-in `/code-review` command
- Proceed only when both reviews approve

## Remember

```
Bite-sized tasks (2-5 min each)
Exact file paths
Complete code (copy-pasteable)
Exact commands with expected output
Verification steps
DRY, YAGNI, TDD
Frequent commits
```

**A good plan makes implementation obvious.**

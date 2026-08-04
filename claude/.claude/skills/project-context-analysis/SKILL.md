---
name: project-context-analysis
description: "Use when starting work in a new repository, when the user asks to analyze their projects, or when context about conventions and toolchains is needed before coding. Reads CLAUDE.md/AGENTS.md, profiles the user, and extracts project rules and MCP server configs."
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [project-context, agents-md, onboarding, opencode, mcp, repository-analysis]
    related_skills: [requesting-code-review]
    # removidas (nao existem neste projeto): hermes-agent, github-code-review
---

# Project Context Analysis

## Overview

When starting work with a user who has existing projects, your first job is to
understand three things:

1. **Who the user is** — background, preferences, communication style
2. **What the projects are** — tech stack, conventions, architecture
3. **What tooling governs the projects** — OpenCode, Cursor, Claude Code, MCP
   servers

This skill covers how to gather that context efficiently and respectfully.
Skipping this step leads to violated conventions, wrong tool choices, and
frustrated users. Doing it well means future tasks in the same project need
zero re-explanation.

The primary source of truth is `CLAUDE.md` at the project root — the file Claude
Code loads automatically every session. `AGENTS.md` plays the same role for
OpenCode/Codex CLI/Cursor; when a repo has both, read both (they may diverge).
Secondary sources include `.mcp.json` (MCP server config for Claude Code;
`.opencode/opencode.json` under OpenCode), `.claude/settings.json` (permissions,
hooks, env), `package.json`/`pyproject.toml`/`Cargo.toml` (dependencies and
scripts), and `tsconfig.json` or equivalent (compiler strictness).

## When to Use

- User says "analyze my project", "what can be improved?", or "get to know me"
- Starting work in a new repository that has a CLAUDE.md or AGENTS.md
- User asks for a project audit or code review (also load
  `references/project-audit-workflow.md`)
- User mentions multiple projects and says "analyze all of them"
- After CLAUDE.md / AGENTS.md has been updated — re-read to catch new rules

Don't use for:
- Quick single-file fixes where project conventions don't matter
- The user explicitly says "just do X, don't analyze anything"
- Projects without any CLAUDE.md, AGENTS.md, CODEBUDDY.md, or `.claude/`
  directory (nothing to analyze)
- Tasks where you already loaded this skill in the current session and the
  project hasn't changed

---

## 1. User Profiling (When Requested)

If the user asks you to "get to know them better" or "ask more about me", use
structured questions covering:

| Category | Questions to ask |
|---|---|
| Identity | Name, age (if comfortable), location/timezone |
| Professional | Role, employment status, tech stack, areas of expertise |
| Goals | Why they use Claude Code / what they want help with |
| Communication | Preferred style (direct/verbose), language, analogy tolerance |
| Accessibility | Neurodivergence, sensory preferences, formatting needs |
| Frustrations | Things assistants do that annoy them |

**Store answers in persistent memory immediately after receiving them.** In
Claude Code that means one file per fact in
`~/.claude/projects/<projeto>/memory/` with `metadata.type: user`, plus a
one-line pointer in that directory's `MEMORY.md`.

**Preference embedding rule:** When the user expresses a
style/format/workflow preference, save it to BOTH memory (who they are) AND
the relevant skill or `CLAUDE.md` (how to do this class of task for them). Do
not rely on memory alone for behavioral preferences — memory informs, but
`CLAUDE.md` and skills are what actually steer execution.

---

## 2. CLAUDE.md / AGENTS.md Analysis

Esses arquivos contem:
- Architecture overview
- Tech stack and conventions
- Quality checks and CI/CD
- Tool-specific rules (MCP servers, LSP config)
- Output schemas and data contracts
- Forbidden patterns

### How to read CLAUDE.md / AGENTS.md

1. **Read the file directly** — use `Read` on `<project>/CLAUDE.md` (and
   `AGENTS.md` if present)
2. **If the file is large/truncated**, paginate with `offset`/`limit` or
   follow links to referenced documents
3. **Extract and store** key facts as memory files in
   `~/.claude/projects/<projeto>/memory/`, one fact per file with
   `metadata.type: project`, and index each in `MEMORY.md`:
   ```
   - [Titulo](arquivo.md) — <concise summary of tech stack, conventions, rules>
   ```

### What to extract

- **Entry points** — main files, scripts, commands
- **Toolchain** — package manager (uv, npm, pip, poetry), linter, type checker
- **Conventions** — quote style, line length, import style, docstring format
- **Quality gates** — what checks must pass before a change is valid
- **Data schemas** — input/output formats, API contracts
- **Forbidden patterns** — things explicitly prohibited (e.g., `any` in TS,
  global `np.nan_to_num`)
- **MCP / external tools** — which servers are configured, which is primary

---

## 3. MCP-Specific Context

When `CLAUDE.md` / `AGENTS.md` mentions MCP servers:

- **Identify the primary toolset.** Often one MCP server is designated as
  PRIMARY for a class of work (e.g. `codebase-memory-mcp` for structural code
  navigation).
- **Respect tool prohibitions.** If the project file says "native tools are
  PROHIBITED when server X exists", do not use native file ops.
- **Research obligations.** Some configs mandate proactive web search / MDN
  lookup before implementing.
- **Store the MCP server list** so future sessions know what's available.

**To discover the actual MCP servers for a project,** read `.mcp.json` at the
project root and confirm they are actually reachable with `claude mcp list` —
do not assume a static list, and do not assume a configured server is
connected. A server in `.mcp.json` may be pending approval, unauthenticated, or
pointing at a backend that is down. Under OpenCode the equivalent file is
`.opencode/opencode.json`.

**Config layering in Claude Code** (later overrides earlier): user
`~/.claude/settings.json` → project `.claude/settings.json` → local
`.claude/settings.local.json`. Skills resolve from `~/.claude/skills/` (global)
and `.claude/skills/` (project). Check both before concluding a skill is
missing.

---

## 4. Workflow: Contextualizing Multiple Projects

When a user says "analyze all of them" referring to multiple projects:

1. Read each `CLAUDE.md` (and `AGENTS.md`) sequentially
2. Summarize each project in 3-5 bullet points
3. Store all summaries in memory
4. Present a consolidated overview to the user
5. Ask what they want to work on next

Do NOT start coding on any project before completing the analysis loop, unless
the user explicitly asks you to.

---

## 5. Project Audit (When User Asks "What Can Be Improved?")

When the user asks for a code review, project audit, or improvement
suggestions, follow the workflow in `references/project-audit-workflow.md`.
Key phases:

1. **Context Loading** — read CLAUDE.md / AGENTS.md, config, run typecheck/lint for
   baseline
2. **Structural Inspection** — entry points → engine/core → state → features
   → config → tests
3. **Deep Read** — critical files with attention to type safety, functional
   purity, performance, framework-specific gotchas
4. **Categorization** — CRÍTICO/IMPORTANTE/MODERADO/MENOR + ELOGIOS
5. **Prioritized Table** — ordered by ROI (Impact/Esforço ratio), max 7-10
   items

Output format: architecture rating, issues grouped by severity with inline
explanation, things done exceptionally well, prioritized action table.

---

## Common Pitfalls

1. **Not trusting user assertions.** If the user says something is installed,
   configured, or already done, accept it after at most one clarification
   question. Repeated verification wastes turns and erodes trust. The user
   knows their environment better than you do.

2. **Treating CLAUDE.md / AGENTS.md as advisory.** The rules in those files are
   **orders**, not suggestions. If it says "Use Serena for all file
   operations" → you MUST use Serena. If it says "NEVER use `any`" → your
   code must not use `any`. Violating those rules is a critical execution
   error in that project's context.

3. **Forgetting project context between sessions.** After reading CLAUDE.md
   and analyzing projects, save key facts to persistent memory using the
   `memory` tool. This prevents re-asking or re-reading in future sessions.

4. **Assuming MCP servers are static.** The server list in an older session or
   a different project may not apply. Always read `.mcp.json` (and run `claude mcp list`)
   for the current project before making assumptions about available tools.

5. **Starting to code before analysis completes.** When analyzing multiple
   projects, finish the full loop (read → summarize → store → present) before
   writing any code. Premature coding on project A while project B is still
   unread leads to inconsistent context.

## Verification Checklist

- [ ] CLAUDE.md (and AGENTS.md / CODEBUDDY.md if present) read completely
- [ ] Key facts saved as memory files (metadata.type: project) with project
      prefix
- [ ] User preferences saved to BOTH memory (metadata.type: user) AND relevant
      skills
- [ ] MCP servers identified from actual `.mcp.json` AND confirmed reachable
      with `claude mcp list` (not assumed)
- [ ] Quality gates documented: typecheck, lint, test commands and their order
- [ ] Forbidden patterns noted explicitly (e.g., "never `any`", "no global
      np.nan_to_num")
- [ ] If user asked for audit: `references/project-audit-workflow.md` loaded
      and followed
- [ ] Related skills loaded when relevant

## Reference Files

- `references/gustavo-project-stack.md` — Example multi-project analysis with
  OpenCode/Hermes conventions, Python/uv toolchain, and SolidStart/Three.js
  stack. Useful as a template for how to structure project context summaries.
- `references/project-audit-workflow.md` — Systematic 5-phase project audit
  workflow: context loading → structural inspection → deep read → severity
  categorization → prioritized recommendations. Includes quick-reference
  patterns for TypeScript, SolidJS, Three.js, and general code review.
- `references/opencode-config-audit.md` — OpenCode-specific configuration
  hub audit framework. 6 categories (rules, agents, commands, plugins, tests,
  config), evaluation criteria per category, output format template, and
  common issues checklist. Use when user asks to evaluate ~/.config/opencode/
  setups.

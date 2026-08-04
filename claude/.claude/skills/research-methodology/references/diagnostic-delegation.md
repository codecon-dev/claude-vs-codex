# Parallel Subagent Delegation for Diagnostics (Jun 2026)

## Pattern: 3-way parallel exploration for large codebase diagnostics

When performing a CLASSIFY→EXPLORE→DIAGNOSE→SUGGEST→RECOMMEND diagnostic
on a project with 14+ source files, 17+ prompts, and multiple scripts,
use delegate_task to fan out exploration into parallel subagents:

```
delegate_task(tasks=[
  {goal: "Phase 1 EXPLORE — 6 core files", toolsets: ["terminal","file","search"]},
  {goal: "Phase 2 DIAGNOSE — verifier, compaction, tools, scripts", toolsets: ["terminal","file","search"]},
  {goal: "Phase 3 PROMPTS — audit 17 agent prompts", toolsets: ["file","search","terminal"]},
])
```

## Why

- Each subagent has isolated context → no budget exhaustion
- 3 subagents running in parallel → 5-6 minutes vs 15+ sequentially
- Hub consolidates findings into the structured report template
- Subagents MUST include source citations in their reports

## Delegation Contract

Each subagent must:
1. Include specific line numbers for all findings
2. Report bugs, inconsistencies, dead code, unpopulated fields, unused imports
3. Return structured output (not free-form text)

## Pitfalls

- `write_file` overwrites ENTIRE file — never use on source files; use `patch` instead
- If a patch fails due to file structure changes, `read_file` the whole file before retrying
- Avoid `execute_code` for file manipulation — JSON parsing issues in sandbox
- `# noqa` comments are blocked by Hermes quality gate — restructure code to avoid lint violations
- `shlex.split()` + `shell=False` for subprocess calls instead of `shell=True`

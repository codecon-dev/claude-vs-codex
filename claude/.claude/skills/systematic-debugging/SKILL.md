---
name: systematic-debugging
description: "4-phase root cause debugging: understand bugs before fixing."
version: 1.1.0
author: Hermes Agent (adapted from obra/superpowers)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [debugging, troubleshooting, problem-solving, root-cause, investigation]
    related_skills: [writing-plans]
    # removidas (nao existem neste projeto): test-driven-development, subagent-driven-development
---

# Systematic Debugging

## Overview

Random fixes waste time and create new bugs. Quick patches mask underlying issues.

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

**Violating the letter of this process is violating the spirit of debugging.**

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to Use

Use for ANY technical issue:
- Test failures
- Bugs in production
- Unexpected behavior
- Performance problems
- Build failures
- Integration issues

**Use this ESPECIALLY when:**
- Under time pressure (emergencies make guessing tempting)
- "Just one quick fix" seems obvious
- You've already tried multiple fixes
- Previous fix didn't work
- You don't fully understand the issue

**Don't skip when:**
- Issue seems simple (simple bugs have root causes too)
- You're in a hurry (rushing guarantees rework)
- Someone wants it fixed NOW (systematic is faster than thrashing)

## The Four Phases

You MUST complete each phase before proceeding to the next.

---

## Phase 1: Root Cause Investigation

**BEFORE attempting ANY fix:**

### 1. Read Error Messages Carefully

- Don't skip past errors or warnings
- They often contain the exact solution
- Read stack traces completely
- Note line numbers, file paths, error codes

**Action:** Use `Read` on the relevant source files. Use `Grep` to find the error string in the codebase.

### 2. Reproduce Consistently

- Can you trigger it reliably?
- What are the exact steps?
- Does it happen every time?
- If not reproducible → gather more data, don't guess

**Action:** Use the `terminal` tool to run the failing test or trigger the bug:

```bash
# Run specific failing test
pytest tests/test_module.py::test_name -v

# Run with verbose output
pytest tests/test_module.py -v --tb=long
```

### 3. Check Recent Changes

- What changed that could cause this?
- Git diff, recent commits
- New dependencies, config changes

**Action:**

```bash
# Recent commits
git log --oneline -10

# Uncommitted changes
git diff

# Changes in specific file
git log -p --follow src/problematic_file.py | head -100
```

### 4. Gather Evidence in Multi-Component Systems

**WHEN system has multiple components (API → service → database, CI → build → deploy):**

**BEFORE proposing fixes, add diagnostic instrumentation:**

For EACH component boundary:
- Log what data enters the component
- Log what data exits the component
- Verify environment/config propagation
- Check state at each layer

Run once to gather evidence showing WHERE it breaks.
THEN analyze evidence to identify the failing component.
THEN investigate that specific component.

### 5. Trace Data Flow

**WHEN error is deep in the call stack:**

- Where does the bad value originate?
- What called this function with the bad value?
- Keep tracing upstream until you find the source
- Fix at the source, not at the symptom

**Action:** Use `Grep` to trace references:

```python
# Find where the function is called
Grep("function_name(", path="src/", file_glob="*.py")

# Find where the variable is set
Grep("variable_name\\s*=", path="src/", file_glob="*.py")
```

### Phase 1 Completion Checklist

- [ ] Error messages fully read and understood
- [ ] Issue reproduced consistently
- [ ] Recent changes identified and reviewed
- [ ] Evidence gathered (logs, state, data flow)
- [ ] Problem isolated to specific component/code
- [ ] Root cause hypothesis formed

**STOP:** Do not proceed to Phase 2 until you understand WHY it's happening.

---

## Phase 2: Pattern Analysis

**Find the pattern before fixing:**

### 1. Find Working Examples

- Locate similar working code in the same codebase
- What works that's similar to what's broken?

**Action:** Use `Grep` to find comparable patterns:

```python
Grep("similar_pattern", path="src/", file_glob="*.py")
```

### 2. Compare Against References

- If implementing a pattern, read the reference implementation COMPLETELY
- Don't skim — read every line
- Understand the pattern fully before applying

### 3. Identify Differences

- What's different between working and broken?
- List every difference, however small
- Don't assume "that can't matter"

### 4. Understand Dependencies

- What other components does this need?
- What settings, config, environment?
- What assumptions does it make?

---

## Phase 3: Hypothesis and Testing

**Scientific method:**

### 1. Form a Single Hypothesis

- State clearly: "I think X is the root cause because Y"
- Write it down
- Be specific, not vague

### 2. Test Minimally

- Make the SMALLEST possible change to test the hypothesis
- One variable at a time
- Don't fix multiple things at once

### 3. Verify Before Continuing

- Did it work? → Phase 4
- Didn't work? → Form NEW hypothesis
- DON'T add more fixes on top

### 4. When You Don't Know

- Say "I don't understand X"
- Don't pretend to know
- Ask the user for help
- Research more

---

## Phase 4: Implementation

**Fix the root cause, not the symptom:**

### 1. Create Failing Test Case

- Simplest possible reproduction
- Automated test if possible
- MUST have before fixing
- Escreva o teste que reproduz o bug ANTES de corrigir (disciplina TDD)

### 2. Implement Single Fix

- Address the root cause identified
- ONE change at a time
- No "while I'm here" improvements
- No bundled refactoring

### 3. Verify Fix

```bash
# Run the specific regression test
pytest tests/test_module.py::test_regression -v

# Run full suite — no regressions
pytest tests/ -q
```

### 4. If Fix Doesn't Work — The Rule of Three

- **STOP.**
- Count: How many fixes have you tried?
- If < 3: Return to Phase 1, re-analyze with new information
- **If ≥ 3: STOP and question the architecture (step 5 below)**
- DON'T attempt Fix #4 without architectural discussion

### 5. If 3+ Fixes Failed: Question Architecture

**Pattern indicating an architectural problem:**
- Each fix reveals new shared state/coupling in a different place
- Fixes require "massive refactoring" to implement
- Each fix creates new symptoms elsewhere

**STOP and question fundamentals:**
- Is this pattern fundamentally sound?
- Are we "sticking with it through sheer inertia"?
- Should we refactor the architecture vs. continue fixing symptoms?

**Discuss with the user before attempting more fixes.**

This is NOT a failed hypothesis — this is a wrong architecture.

---

## Red Flags — STOP and Follow Process

If you catch yourself thinking:
- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "Add multiple changes, run tests"
- "Skip the test, I'll manually verify"
- "It's probably X, let me fix that"
- "I don't fully understand but this might work"
- "Pattern says X but I'll adapt it differently"
- "Here are the main problems: [lists fixes without investigation]"
- Proposing solutions before tracing data flow
- **"One more fix attempt" (when already tried 2+)**
- **Each fix reveals a new problem in a different place**

**ALL of these mean: STOP. Return to Phase 1.**

**If 3+ fixes failed:** Question the architecture (Phase 4 step 5).

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Issue is simple, don't need process" | Simple issues have root causes too. Process is fast for simple bugs. |
| "Emergency, no time for process" | Systematic debugging is FASTER than guess-and-check thrashing. |
| "Just try this first, then investigate" | First fix sets the pattern. Do it right from the start. |
| "I'll write test after confirming fix works" | Untested fixes don't stick. Test first proves it. |
| "Multiple fixes at once saves time" | Can't isolate what worked. Causes new bugs. |
| "Reference too long, I'll adapt the pattern" | Partial understanding guarantees bugs. Read it completely. |
| "I see the problem, let me fix it" | Seeing symptoms ≠ understanding root cause. |
| "One more fix attempt" (after 2+ failures) | 3+ failures = architectural problem. Question the pattern, don't fix again. |

## Quick Reference

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| **1. Root Cause** | Read errors, reproduce, check changes, gather evidence, trace data flow | Understand WHAT and WHY |
| **2. Pattern** | Find working examples, compare, identify differences | Know what's different |
| **3. Hypothesis** | Form theory, test minimally, one variable at a time | Confirmed or new hypothesis |
| **4. Implementation** | Create regression test, fix root cause, verify | Bug resolved, all tests pass |

## Claude Code Integration

### Investigation Tools

Use these tools during Phase 1:

- **`Grep`** — Find error strings, trace function calls, locate patterns
- **`Glob`** — Locate files by name pattern
- **`Read`** — Read source code with line numbers for precise analysis
- **`Bash`** — Run tests, check git history, reproduce bugs
- **`WebSearch`/`WebFetch`** — Research error messages, library docs
- **`mcp__codebase-memory-mcp__trace_path`** — Trace call chains across files
  when the repo is indexed (cheaper than reading file by file)

### With the Agent tool

For complex multi-component debugging, dispatch investigation subagents.
**Only delegate when the user asked for it** — otherwise investigate inline.

```
Agent(
    description="Investigate test failure",
    subagent_type="general-purpose",
    prompt="""Follow the systematic-debugging skill:
    1. Read the error message carefully
    2. Reproduce the issue
    3. Trace the data flow to find root cause
    4. Report findings — do NOT fix yet

    Error: [paste full error]
    File: [path to failing code]
    Test command: [exact command]

    Return: root cause + evidence (file:line). Do not apply fixes."""
)
```

Use `subagent_type="Explore"` instead when the subagent only needs to locate
code and must not write files.

### With test-first discipline

When fixing bugs:
1. Write a test that reproduces the bug (RED)
2. Debug systematically to find root cause
3. Fix the root cause (GREEN)
4. The test proves the fix and prevents regression

## Multi-Pass Code Audit (distinct from single-issue debugging)

When the task is "find all bugs in this codebase" (not "fix this one bug"), use a
multi-pass approach. Each pass focuses on a different **failure category**. This
catches bugs that single-pass review misses because each pass uses a different lens.

### Pass Structure

| Pass | Focus | What to check |
|------|-------|---------------|
| 1. **API & Structure** | Are external APIs used correctly? | Read official docs for every library. Verify method signatures, return types, parameter constraints. Check for deprecated APIs. |
| 2. **Types & Classification** | Are values classified/typed correctly? | Enum values, type guards, isinstance checks, enum/string classification logic, scope/tuple/list mismatches. |
| 3. **Runtime Edge Cases** | What breaks with real-world input? | Empty strings, None/undefined, very long inputs, unicode, null bytes, NaN/Inf, negative numbers, k > len(collection). |
| 4. **Data Integrity** | Can data get corrupted? | Atomic writes, race conditions, partial failure recovery, deserialization of corrupted data, missing fields. |

### Execution Rules

1. **Read the source FRESH each pass.** Don't rely on memory from previous passes.
   Use `Read` — context compression loses details.
2. **Test, don't assume.** For each potential bug, write a minimal reproduction
   script. "fnmatch probably supports **" → test it → it doesn't.
3. **Fix immediately, then continue.** Don't accumulate a bug list. Fix each bug
   as you find it, then verify with a test. This prevents regression from
   interacting fixes.
4. **Run the full test suite after each pass.** Catches regressions from fixes.
5. **Stop when a pass finds 0 bugs.** Diminishing returns after 4-5 passes.

### Pass 1: API & Structure

- Read official docs for EVERY external library used (don't trust memory)
- Verify method signatures match actual usage
- Check return types (e.g., `encode([])` returns `(0,)` not `(0, dim)`)
- Look for deprecated method names
- Verify file format assumptions against docs

### Pass 2: Types & Classification

- Every `isinstance()` check — does it cover all expected types? (list AND tuple?)
- Every classification function — test each branch with actual inputs
- Enum/string matching — do all expected values have handlers?
- Default values — are they correct for the intended mode?
- Off-by-one in line/row counting (0-indexed vs 1-indexed)

### Pass 3: Runtime Edge Cases

- Empty inputs: empty string, empty list, empty file
- Boundary values: k=0, k=-1, k > len, negative indices
- Unicode: non-ASCII, surrogates, null bytes, replacement chars
- Numeric: NaN, Inf, very large numbers, float precision
- Very long inputs: 10k+ word strings, 100+ line files

### Pass 4: Data Integrity

- Are file writes atomic? (write-to-temp + rename)
- What happens if process crashes mid-write?
- Can corrupted files be loaded without crashing?
- Are there race conditions with concurrent access?
- Does deserialization handle missing/malformed fields?

### Real-World Example: 25 bugs across 4 passes

Session (2026-05-28) auditing turbovec OpenCode tools:
- Pass 1 (10 bugs): glob ** patterns, fnmatch limitations, preamble off-by-one,
  gitignore nested dirs, import extraction early termination, non-atomic saves
- Pass 2 (7 bugs): scope tuple vs list, decorated_definition classification,
  CLI argument validation, level default bugs, k validation
- Pass 3 (4 bugs): scope tuple in-memory loss, entity_type for decorated defs,
  single-function fallback losing metadata, preamble end_line off-by-one
- Pass 4 (4 bugs): corrupted JSONL crash, missing "id" field crash,
  non-atomic chunks.jsonl save, k=-1 OverflowError

See `references/python-ts-edge-cases.md` for the specific edge case catalog.

## Language-Specific Debugger Guides

For language-specific debugging tools and workflows, see:

- **Python:** `references/python-debugging.md` — pdb, debugpy, remote-pdb, breakpoint(), post-mortem debugging, debugging Hermes-specific processes (gateway, tui_gateway, _SlashWorker), pytest + pdb integration
- **Node.js:** `references/nodejs-debugging.md` — `node inspect` REPL, Chrome DevTools Protocol (CDP), attaching to running processes, debugging Hermes ui-tui, breakpoints, heap snapshots, CPU profiles
- **LangGraph:** `references/langgraph-pipeline-debugging.md` — Send fan-out state propagation, Pydantic default traps, agent confusion diagnosis

## Real-World Impact

From debugging sessions:
- Systematic approach: 15-30 minutes to fix
- Random fixes approach: 2-3 hours of thrashing
- First-time fix rate: 95% vs 40%
- New bugs introduced: Near zero vs common

**No shortcuts. No guessing. Systematic always wins.**

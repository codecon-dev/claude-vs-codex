# Source-Code Cross-Reference Audit for Technical Documents

Pattern for auditing technical documents (proposals, design docs, SOTA reports) that make claims about source code capabilities — verifying every claim against actual source files with line-level precision.

## When to Use

When you produce a technical document that:
- Describes tools/plugins/frameworks and their capabilities
- Makes claims about language support, tool counts, API signatures
- Will be reviewed by a technical audience (professor, client, peer)
- Needs to be "approval-ready" with zero factual errors

**Contrast with CRITIC+Reflexion**: CRITIC verifies against external sources (web, papers). This pattern verifies against INTERNAL source code that's already on disk.

## Protocol: Progressive Deepening Rounds

Apply in sequential rounds — each round targets a different dimension. Do NOT try to do all dimensions in one pass.

### Round 1 — Factual Accuracy (Code Cross-Reference)
Goal: every claim about the tool matches the actual source code.
- Read the tool registration file (e.g., `index.ts`, `tools/*.ts`)
- For each claim: verify tool name, description, arguments, supported languages
- Read the Rust/backend source for default values, model names, constants
- Check counts: "X ferramentas" → count actual tool() registrations
- Source: `ts/tools/*.ts` + `src/*/mod.rs` + `src/lib.rs`

### Round 2 — Completeness (Missing Modules)
Goal: no tool category was omitted.
- Read the composition root (`index.ts`, `lib.rs`) to find ALL registered modules
- Cross-reference against what the document covers
- Add sections for any module completely absent from the document
- Source: `index.ts` (tool registration map) + `src/lib.rs` (NAPI exports)

### Round 3 — Hidden Architecture (Hooks + Pipelines)
Goal: automated systems that aren't obvious from tool lists are documented.
- Read hook files (`hooks.ts`, `hooks-*.ts`)
- Document automatic pipelines (e.g., "after every tool call, 4-layer pipeline executes")
- Read recovery/error-handling files
- Read configuration files (spec.json, never-stub.json)
- Source: `ts/hooks*.ts` + `ts/tools/recovery.ts` + `src/*/spec.json`

### Round 4 — Consistency (Cross-Section + Counts)
Goal: no internal contradictions, all counts are exact.
- Re-read the full document end-to-end
- Verify every numeric claim (tool count, line count, page count)
- Check that version tags are consistent
- Check that "X suporta Y" claims are verified in Round 1-3 sources
- Source: the document itself (cross-section) + `ts/types.ts` (canonical API surface)

### Round 5+ — Literature + Completeness Deepening
Goal: academic references are correct and complete.
- Verify arXiv IDs, paper titles, author names via arXiv API
- Search for additional references cited in the source code
- Add domain-specific details discovered in deeper source inspection
- Source: `mcp_arxiv_get_abstract` + source code comments referencing papers

## Anti-Patterns

1. **Trying all dimensions in one round**: Each dimension requires a different type of attention. Round 1 (factual) and Round 2 (completeness) are different cognitive tasks.
2. **Rewriting instead of patching**: After the initial write, use surgical `patch` operations. Full rewrites risk introducing new errors.
3. **Skipping the hooks layer**: The most valuable discoveries (automatic pipelines, recovery systems) are in hooks files, not tool files.
4. **Trusting descriptions over code**: Tool description strings may be outdated. The actual implementation (Rust backend) is authoritative.

## Verification Syntax

Use consistent markers for traceability:
```
[V] Fonte: `path/to/file.ts:line` — what was verified.
[V] Fonte: `path/to/file.rs:start-end` — context lines.
[V] Fonte: arXiv:XXXX.XXXXX — paper title snippet.
```

## Reference Session

2026-06-15: Proposal document for Professor Glauco Scheffel (UDESC) — 6 rounds, 19 pages, ~80 tools, 15 references. Document: `~/Documentos/proposta-ferramentas-agentes-projeto-glauco-2026.pdf`. Source: `~/.config/opencode/plugins/gustavo-style-core/`. 10 factual errors found and corrected across rounds.

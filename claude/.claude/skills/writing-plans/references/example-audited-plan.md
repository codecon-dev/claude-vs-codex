# Example: Well-Audited Plan — POML Skill Implementation

This plan went through 4 audit passes, catching 37 bugs total.

## Multi-Pass Audit Methodology

Each pass has a distinct focus, creating defense-in-depth:

| Pass    | Focus                  | Key checks                                   |
|---------|------------------------|----------------------------------------------|
| 1. Syntax | Format correctness     | Wrong enum values, missing deps, casing       |
| 2. Source | Documentation truth    | Verify EVERY claim against source code/docs   |
| 3. Runtime | Execution safety      | Self-contained snippets, defined variables    |
| 4. Consistency | Cross-section     | Contradictions, undocumented assumptions      |

### Pass 1: Syntax (v1 → v2, 22 issues)
- format="raw_text" doesn't exist → should be "raw"
- Missing dependency: nodejs-wheel (~30MB)
- Package naming: npm "poml" ≠ POML; actual is "pomljs"
- Tasks not bite-sized → split from 10 to 19
- Unsourced claims → sourced or removed

### Pass 2: Source Verification (v2 → v3, 8 issues)
- **prompt avoidance contradicts official POML OpenAI docs (CRITICAL)
- Missing `<runtime>` component (verified in OpenAI integration docs)
- Missing format option "dict" (OutputFormat has 6 values, not 5)
- Missing `stylesheet=`, `output_file=` params in poml()
- Return type oversimplified (list|dict|str|PomlFrame, not just dict)
- Missing stable docs URL (separate from latest)

### Pass 3: Runtime Correctness (v3 → v4, 7 issues)
- Pydantic snippet: `client` used but never defined → NameError at runtime
- LangGraph pattern: `parse_response()` undefined, `client` out of scope
- Chat vs Non-Chat: `ctx` variable undefined in code example
- Multiline JSON in XML `<let value='...'/>` — risks parser rejection
- Pattern 6 (RAG): `doc.metadata.source` assumption undocumented
- `<stepwise-instructions>` incorrectly removed in v2 → restored (verified in Python API)

### Pass 4: Consistency (same pass, merged with pass 3)
- POML "NOT for RAG" contradicted Pattern 6 using POML for RAG assembly
  → Clarified: NOT for retrieval, OK for prompt assembly

## Key Audit Patterns Demonstrated

1. **Source verification**: poml.poml() signature verified against
   `github.com/microsoft/poml/blob/main/python/poml/api.py`

2. **Official docs cross-check**: `<human-msg>` and `<ai-msg>` verified
   against stable docs (not just latest dev branch)

3. **Package naming verification**: npm "poml" ≠ POML package; actual is
   "pomljs"

4. **Dependency discovery**: nodejs-wheel (bundled Node.js binary, ~30MB)
   found by inspecting package dependencies — not mentioned in README

5. **Contradiction with official docs**: Plan recommended avoiding
   `**prompt` unpacking, but official POML OpenAI integration docs SHOW
   `**params` as the recommended pattern. The return dict is designed
   for unpacking because `<runtime>` params (model, temperature, etc.)
   are silently dropped by explicit extraction.

6. **Self-contained snippets**: Every code block must define its own
   variables (no cross-section dependencies). A `client = OpenAI()` in
   section A does not save section B from a NameError.

7. **Data structure assumptions**: When template code accesses
   `doc.metadata.source`, document what the retriever must provide.

Full plan: ~/Documentos/plano-skill-poml-2026.md (v4, 1648 lines, 37 bugs)

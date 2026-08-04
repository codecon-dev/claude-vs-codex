# Brainstorm Document Refinement Pattern

> Session reference: 2026-06-05, `opencode-brainstorm-tecnicas-sota-2026.md`
> Protocol applied: CRITIC + Reflexion v3.5.0, 10 rounds
> Final: v9.0.0, ~86KB, 27 items, 10 structural sections

## When to Use This Pattern

When the document being refined is a **brainstorm/ideation document** (structured
list of items, each with title + description + implementation + impact), as
opposed to a narrative paper, legal analysis, or literature survey.

## Document Structure Template

For brainstorm documents, this structure proved effective across 4 rounds:

```
# Title
> Version + methodology note

## Origem das Fontes (Source Origins table)

## ITEM N: Title
**↓ Depende de:** ... **↑ Habilita:** ...
**Origem:** ...
**O que é:** ...
**Como implementar no [target]:**
**Impacto:**
[V] Fonte: ...

## Tabela-Resumo (Summary table: # | Técnica | Origem | Complexidade | ROI)

## Quick Wins (ordered by immediate leverage)

## Dependências entre Itens (topological dependency graph)

## O Que NÃO Funciona (anti-applicable techniques with reasons)

## [Target] Consolidado (concrete example applying quick wins)

## Notas de Precisão e Verificação (audit trail of rounds)
```

## Round Specialization for Brainstorm Documents

### Round 1 — Completeness
- For each SOURCE (not just each claim), ask: "What techniques from this source
  are MISSING from the document?"
- Re-read source summaries and check for gaps in coverage
- Add entire new ITEMS for missing techniques
- Target: every source should have proportional representation

### Round 2 — Precision
- For numerical claims: verify against PRIMARY source (arXiv full-text, not
  secondary summaries). Numbers in secondary sources may be rounded or
  context-stripped.
- For author names and years: check paper metadata directly
- Remove claims with no verifiable source (even if they "sound right")
- Clarify when two different numbers are both correct (e.g., 54 tools vs 37
  tool prompts — different counting methods from different sources)

### Round 3 — Deep Verification & Gap Analysis
- Verify specific claims by visiting URLs and reading primary sources directly
- Search for NEW categories of tools/papers not covered in earlier rounds
- Check benchmark leaderboards for most current numbers
- Identify emerging paradigms (e.g., Agentic GraphRAG) that the document
  should acknowledge
- **PITFALL:** Accepting benchmark numbers from secondary sources without
  checking the leaderboard. Always verify against the current leaderboard
  (e.g., leaderboard.steel.dev for BrowseComp) — numbers change monthly.

### Round 4 — CrossCheck & Consistency
- Verify that every referenced tool/framework/paper appears in ALL relevant
  sections: Source Origins, relevant section body, recommendations tables,
  and dependency graph
- Check cross-references between ITEMs (↓/↑ arrows) match actual ITEM numbers
- Check that the dependency graph matches the roadmap phases
- Check that the TL;DR mentions the most impactful items
- **PITFALL — Orphan references:** A tool referenced in 10 places but MISSING
  from the recommendations table (or vice versa). Sessão 2026-06-09: Browser
  Use MCP was referenced in ITEM 15, dependency graph, roadmap, and summary
  table, but ABSENT from MCPs Recomendados (section 3.3), TL;DR, and regra
  prática. Fixed with 3 surgical patches.

### Round 5 — Exactitude (Metadata & Version Audit)

**Quando usar:** Quando o documento passou por múltiplos rounds de adição
de conteúdo e os metadados podem ter ficado desatualizados — versões de
ferramentas, DOIs, contagem de estrelas no GitHub, números de versão de
specs. Este round é LEVE (poucas mudanças) mas de ALTO IMPACTO (credibilidade).

**Procedimento:**
1. **Verificar versões de ferramentas:** cada ferramenta citada com número
   de versão (ex: "arXiv MCP v0.4.12") deve ser verificada contra a release
   page do GitHub. Versões mudam silenciosamente entre a pesquisa e a
   entrega.
2. **Verificar DOIs e URLs:** claims que citam papers específicos devem
   incluir o DOI completo quando disponível (ex: Nature Communications
   10.1038/s41467-025-58551-6). URLs de blogs e artigos devem ser
   verificadas (não precisam ser re-lidas, apenas confirmadas como válidas).
3. **Verificar contagens de estrelas:** GitHub stars mencionados no
   documento (ex: "GPT Researcher 27.3k★") devem ser verificados contra
   o valor atual. Pequenas variações (27.3k → 27.5k) são aceitáveis;
   diferenças grandes (>20%) indicam dados desatualizados.
4. **Verificar status de specs e padrões:** se o documento menciona
   specs em desenvolvimento (ex: MCP, IETF drafts), verificar o status
   atual. Adicionar nota sobre padronização se relevante.
5. **Verificar nomes de autores e venues:** cada paper citado deve ter
   autores corretos e venue atualizado. Ex: "REVEAL" → "Tariq &
   Kementchedjhieva, FEVER 2026".

**PITFALL — Version staleness:** Versões de ferramentas em documentos
escritos há semanas podem estar desatualizadas. Sempre verificar a
release page do GitHub, não o README (que pode não refletir a latest).

**PITFALL — DOI omission:** Citar um paper sem DOI reduz a verificabilidade.
Sempre que possível, adicionar o DOI completo à primeira citação do paper.

**Session evidence:** Sessão 2026-06-09 (Round 5, v1.4.0→v1.5.0). 2 erros
encontrados: arXiv MCP v0.4.12→v0.5.0 (latest release), SourceCheckup sem
DOI→DOI adicionado. 4 verificações confirmadas (GPT Researcher 27.3k★,
Claude Scholar 4.1k★, ListenLabs 92%, SourceCheckup 50-90%). MCP IETF
standardization adicionada como contexto.

### Round 6 — API Audit & Implementation Feasibility

**Quando usar:** Quando o documento propõe implementações concretas em um
sistema-alvo com API específica (ex: plugins OpenCode, MCP servers,
extensões de framework). Este round verifica se as propostas são FACTIBLES
com a API atual, não aspiracionais.

**Procedimento:**
1. **Ler a documentação da API real do sistema-alvo:** não confiar em
   memória ou assumptions de rounds anteriores. Buscar a documentação
   oficial, guias de plugins, e issues abertas no GitHub.
2. **Identificar features que NÃO existem:** buscar issues abertas para
   features que o documento assume como disponíveis. Ex: "plugins podem
   registrar slash commands" — verificar se isso é suportado ou é um
   feature request em aberto.
3. **Para cada feature não suportada:** documentar workarounds disponíveis
   (ex: custom tools em vez de slash commands, custom commands em vez de
   plugin-registered commands). Adicionar nota de dependência externa.
4. **Verificar formato real de plugins:** comparar o formato descrito no
   documento com o formato real dos plugins existentes no sistema do
   usuário. Ex: documento dizia `@opencode-ai/plugin` mas plugins reais
   usam `callBackend` interno.
5. **Atualizar exemplos de código/uso:** se o documento tem exemplos
   "Como implementar" ou "Exemplo de sessão", garantir que usam a API
   real, não uma idealizada.

**PITFALL — Aspirational API:** Assumir que features em feature request
já estão implementadas. Sempre verificar o status real: issue aberta =
não implementada. Documentar como dependência externa.

**PITFALL — Published vs internal module format:** O formato de plugin
publicado (usando `@opencode-ai/plugin`) pode diferir do formato interno
usado nos plugins locais (`callBackend`). Verificar qual formato o
sistema-alvo realmente usa.

**Session evidence:** Sessão 2026-06-09 (Round 6, v1.5.0). Descoberta
crítica: OpenCode plugins NÃO podem registrar slash commands (issue #10262
em aberto). Documento referenciada `/research` em 23 lugares. Atualizado:
seção 7 usa `tool_call()`, seção 3.1 documenta 3 workarounds, header
sinaliza dependência externa. API de módulos corrigida (callBackend, não
@opencode-ai/plugin).
### Round 7 — Plugin Mapping & Deep Architecture Dive
- Map every brainstorm item to existing local plugins/configs
- Classify coverage: FULL (already implemented), PARTIAL (gaps), NONE (greenfield)
- Deep-dive into INTERNAL MECHANISMS of source systems — not just features,
  but how they implement them (query loops, authorization pipelines, compaction
  strategies, indexing pipelines, type resolution algorithms)
- Each deep-dive section should link back to specific ITEMs it inspires
- **PITFALL:** Don't claim a plugin implements a feature just because its
  name or description suggests it. Verify against actual source code
  (e.g., `auto-compact` plugin has EMPTY backend — it's a stub).

### Round 8 — Coverage-Aware Roadmap
- Replace generic "Quick Wins" section with a PHASED roadmap
- Prioritize by current coverage: FULL items need maintenance only, PARTIAL
  need gap-filling, NONE are greenfield investments
- Each roadmap action should cite specific ITEM numbers + justification
- Add cross-phase dependency diagram
- Verify consistency: if ITEM X depends on codebase-memory-mcp, the roadmap
  must show that dependency explicitly

### Round 9 — Redundancy & Compatibility Audit
- **Remove stale sections** that were superseded by later rounds (e.g., old
  "Quick Wins" after Roadmap was added)
- **External tool compatibility:** verify claims about what external tools
  can do FOR the target system against the external tool's actual README.
  Example: codebase-memory-mcp installs PreToolUse hooks in Claude Code/Codex/
  Gemini/Antigravity but NOT in OpenCode — don't claim otherwise.
- **Path conventions:** verify that all file paths in implementation examples
  follow the convention used by existing plugins (e.g., `.opencode/` prefix).
- **Mechanism clarification:** distinguish MCP server vs plugin nativo
  consistently in every "Como implementar" section.

### Round 10 — Precision Final
- **Model vs technique attribution:** don't imply a technique causes a
  performance gap that's actually between different models. Example:
  "SGAgent: +9.4pp (51.3% → 60.7%)" wrongly attributes the Claude-3.5→Claude-4
  upgrade to SGAgent. Correct: "SGAgent achieved 51.3% with Claude-3.5
  and 60.7% with Claude-4."
- **Complexity recalibration:** if an item's implementation changed between
  rounds (e.g., from "just configure MCP server" to "requires plugin nativo"),
  update complexity in the summary table.
- **Number consistency:** if a claim changed (e.g., "8 itens desbloqueados"
  → "7 itens"), check ALL occurrences: TL;DR, Roadmap, dependency diagram.

## Multi-Round Surgical Patch Technique

For documents that grow large (>30KB) through multiple rounds of refinement,
prefer surgical `patch` operations over full `write_file` rewrites:

1. **One patch = one logical change.** Don't batch unrelated fixes.
2. **Use unique context strings** (3-5 lines) to ensure the patch anchors
   correctly. Generic context like "## Section Title" can match multiple
   places.
3. **Verify after every patch** with `read_file(offset, limit)` on the
   affected section. Don't accumulate unverified patches.
4. **When a patch fails** (no match found), switch to `read_file` to find
   the current text, then retry with the exact string.
5. **Prefer patching existing sections** over adding entirely new sections
   via `write_file` — it's less disruptive to the document structure.
6. **Exception:** when adding 3+ new ITEMs or entire new sections, a
   single `write_file` may be more efficient than 10+ patches. Use judgment.

**Session 2026-06-09:** 4-round refinement of research-tools SOTA document
(57KB→70KB, 16 ITEMs, 8 anti-padrões). Rounds 1-2 used full rewrites;
Rounds 3-4 used surgical patches (8+ patches each) to add sections, fix
cross-references, and ensure consistency without corrupting adjacent content.

## Key Differences from Narrative Document Refinement

| Aspect | Narrative (paper/article) | Brainstorm (this pattern) |
|---|---|---|
| Unit of work | Section/paragraph | ITEM (self-contained) |
| Completeness check | "What topics are missing?" | "What techniques from each source are missing?" |
| Cross-references | Internal consistency of narrative | Dependency graph between items |
| Negative space | Counter-arguments, limitations | Anti-applicable techniques with reasons |
| Deliverable | Coherent prose | Structured catalog with prioritization |
| Editing strategy (mature doc) | Full rewrite | Surgical patches (see below) |

### Multi-Round Surgical Patches Technique

After round 2-3, when the document exceeds ~50KB, switch from `write_file`
(full rewrite) to targeted `patch` operations. This prevents:

1. **Context corruption:** Full rewrites risk losing content from previous rounds
   due to context window compression.
2. **Diff blindness:** Targeted patches produce reviewable diffs. Full rewrites
   hide what actually changed.
3. **Cascading corruption:** In documents >30KB, patches can corrupt adjacent
   tables/headings. Mitigation: use unique context strings (3-5 lines), verify
   with `read_file(offset, limit)` after each patch.

**When to use full rewrite vs patch:**
- Rounds 1-2: `write_file` (document is small, changes are structural)
- Rounds 3+: `patch` (document is mature, changes are targeted)
- Exception: if >30% of document needs restructuring, `write_file` is acceptable

**Evidence:** Sessão 2026-06-09 — 50+ patches applied across rounds 3-8 on a
75KB document. Zero file corruption. All diffs reviewable. Technique validated
against the pitfall "Patch cascading corruption" documented above.

### Round 3b — Deep Verification + Benchmark Update (opcional, intercalar após R2 ou R8)

**Quando usar:** Quando o documento cita benchmarks numéricos, recomenda
ferramentas externas ativamente mantidas, ou faz claims sobre o estado da
arte que podem estar desatualizados entre a pesquisa inicial e a entrega.

**Procedimento:**
1. **Verificar benchmarks contra leaderboards atuais:** Scores de papers
   (ex: Gaia2) podem ser de meses atrás. Buscar leaderboards atualizados
   (ex: BrowseComp Maio 2026, 47 modelos). Se scores mudaram, atualizar
   E explicar a diferença (ex: Gaia2 mede robustness adversarial,
   BrowseComp mede browsing research — scores NÃO são comparáveis).
2. **Buscar categorias de ferramentas não descobertas:** Usar queries
   amplas (ex: "browser automation MCP agent research 2026") para
   encontrar ferramentas que NÃO apareceram nas buscas focadas dos rounds
   anteriores. Ferramentas com GitHub stars muito altos (50k+) que foram
   omitidas são sinal de gap de descoberta.
3. **Verificar segurança das ferramentas recomendadas:** Buscar
   vulnerabilidades conhecidas (ex: "MCP security vulnerability 2026").
   Adicionar seção de segurança se aplicável.
4. **Distinguir benchmarks que medem coisas diferentes:** Dois benchmarks
   podem reportar scores para a "mesma" capacidade mas medirem dimensões
   diferentes. Explicitar a distinção no documento.
5. **Verificar atividade dos repositórios:** GitHub stars, data do último
   commit, issues abertas. Ferramentas abandonadas devem ser sinalizadas.

**PITFALL — Benchmark conflation:** Não assuma que dois benchmarks medem
a mesma coisa só porque ambos envolvem "search". Gaia2 (42.1% GPT-5) mede
robustness em cenários adversariais; BrowseComp (90.1% GPT-5.5 Pro) mede
browsing persistente. Citar Gaia2 como evidência de capacidade de web
research é enganoso — use BrowseComp.

**PITFALL — Missing high-signal tools:** Se uma ferramenta tem 50k+ GitHub
stars e é relevante para o domínio mas não apareceu nas buscas iniciais,
o processo de descoberta tem um gap. A causa típica: queries muito
específicas que não capturam categorias adjacentes. Exemplo: buscar
"academic research MCP" não retorna "browser-use MCP" (96k★) porque a
ferramenta é categorizada como browser automation, não academic research.

**Session evidence:** Sessão 2026-06-05 (research-tools-coding-agents-sota-2026.md,
v1.2.0, 3 rounds). Round 3 descobriu: Browser Use MCP (96k★, omitido nos
rounds 1-2), BrowseComp Leaderboard (47 modelos, Maio 2026 — scores 2x
maiores que Gaia2), MCP RCE vulnerability (OX Security, Abr 2026),
Agentic GraphRAG como paradigma emergente (3 papers, 2026).
### Round 11 — Terminology & Version Consistency
- **Eliminate ambiguous terminology:** terms like "Plugin MCP" conflate two
  separate mechanisms (Plugin Nativo vs MCP Server). Audit ALL items and
  replace with the correct term.
- **Version header/footer consistency:** multi-round patches can cause
  version numbers to drift between header and footer. Verify both match.
- **Contraparte clarification:** when citing a source as "contraparte",
  qualify the scope — a technique may work in System X but NOT in System Y.
  Don't imply universal compatibility.
- **Changelog reconstruction:** if patches overwrote changelog entries from
  previous rounds, reconstruct them. A changelog with gaps is worse than
  no changelog — it creates a false impression of fewer review cycles.

### Round 12 — Reader Experience
- **Deep Dive summary table:** when a section exceeds 400 lines of detail,
  add a 4-row summary table at the top so readers can navigate without
  reading the entire section.
- **Leitura Recomendada:** compile all cited papers into a single reference
  table with arXiv IDs, themes, and ITEM cross-references. Add project URLs.
- **Minimal changes:** rounds 9+ should be surgical — the document is mature.
  Don't restructure; add navigation aids and fix remaining terminology.
## Session Data

### 2026-06-09 (v1.5.0, 6 rounds) — Research Tools SOTA (FINAL)
- Document: `research-tools-coding-agents-sota-2026.md`
- Final: v1.5.0, ~73KB, 16 ITEMs, 8 anti-padrões, 30 refs
- Rounds: 6 (Completeness → Precision → Deep Verify → CrossCheck → Exactitude → API Audit)
- Key discoveries: Browser Use MCP (96k★) — critical gap; BrowseComp vs Gaia2
  medem capacidades diferentes; Agentic GraphRAG paradigma emergente (3 papers);
  MCP RCE vulnerability (OX Security, 150M+ downloads); OpenCode não suporta
  slash commands via plugins (issue #10262); arXiv MCP v0.5.0 (não v0.4.12)
- Pitfalls: slash commands assumidos como suportados (23 refs corrigidas);
  plugin module format incorreto (@opencode-ai/plugin → callBackend interno);
  Browser Use MCP referenciado mas ausente de 3 seções críticas; Gaia2 scores
  (42.1%) usados como evidência de web research quando BrowseComp (90.1%) é
  o benchmark correto
- Technique: Multi-Round Surgical Patches — R1-2 full rewrites, R3-6 surgical
  patches (8+ each) para evitar corrupção de conteúdo adjacente em documento 70KB+

### 2026-06-09 (v1.3.0, 4 rounds) — Research Tools SOTA (intermediate)
- Document: `research-tools-coding-agents-sota-2026.md`
- Final: v1.3.0, ~1,218 lines, ~70KB, 16 ITEMs, 8 anti-padrões, 30 refs
- Sources: 35+ ferramentas, 18 papers, 25+ artigos
- Rounds: 4 (Completeness +5 ITEMs/papers, Precision +9 fixes, Deep Verify
  +Browser Use MCP +BrowseComp +GraphRAG, CrossCheck +3 consistency fixes)
- Key discoveries: Browser Use MCP (96k★) — critical gap in research tool
  coverage; BrowseComp benchmarks (GPT-5.5 Pro 90.1%) are more relevant for
  research agents than Gaia2 (42.1%); Agentic GraphRAG emerging paradigm
  (3 papers, 2026); MCP security vulnerability (OX Security, Apr 2026,
  150M+ downloads affected); Agent Memory frameworks (Mem0 48k★, Zep) as
  prior art for session persistence
- Pitfalls encountered: Browser Use MCP referenced in 10 places but missing
  from 3 critical sections (MCPs Recomendados, TL;DR, regra prática);
  Gaia2 vs BrowseComp conflated as measuring same capability; MCP Gateway
  pattern not acknowledged as prior art for orchestrator
- Technique applied: Multi-Round Surgical Patches — Rounds 1-2 used full
  rewrites (40KB→57KB→65KB), Rounds 3-4 used surgical patches (8+ each) to
  avoid corrupting adjacent content. Added to pattern as formal technique.

### 2026-06-05 (v9.0.0, 10 rounds) — FINAL
- Document: `opencode-brainstorm-tecnicas-sota-2026.md`
- Final: v9.0.0, ~1,620 lines, ~86KB, 27 items, 10 structural sections
- Sources: 4 projects (claw-code, serena, Claude Code internals, codebase-memory-mcp)
- Papers verified with primary source: 8 (arXiv full-text extraction)
- Rounds: 10 (Completeness +5 items, Precision, Auditability, Structure +5 sections,
  Plugin Mapping + Deep Dive with 4 subsystem analyses with ITEM cross-refs table,
  Coverage-Aware Roadmap with 19 phased actions + dependency diagram,
  Redundancy + Compatibility Audit, Precision Final with SGAgent/ITEM 4/roadmap fixes,
  Terminology & Version Consistency with changelog reconstruction,
  Reader Experience with Deep Dive summary table + Leitura Recomendada)
- Key discoveries: 59.3% of brainstorm items already partially/fully implemented
  in existing 12 OpenCode plugins; codebase-memory-mcp does NOT install hooks in
  OpenCode (only Claude Code/Codex/Gemini/Antigravity); SGAgent 9.4pp gap is
  model-dependent not technique-dependent; `auto-compact` plugin is a stub with
  empty backend; Louvain community detection IS available via codebase-memory-mcp
- Pitfalls encountered: inflated claim (+40% accuracy), year correction (2025→2026),
  stale section (Quick Wins superseded by Roadmap), external tool compatibility
  assumption, path convention inconsistency (.opencode/), version header/footer
  drift, "Plugin MCP" ambiguous terminology, changelog corruption from cascading
  patches, residual citations surviving across sections

### 2026-06-05/09 (v1.6.1, 8 rounds) — Research Tools SOTA
- Document: `research-tools-coding-agents-sota-2026.md`
- Final: v1.6.1, ~75KB, 16 ITEMs, 8 anti-padrões, 30 referências
- Sources: 35+ ferramentas, 18 papers, 30+ artigos
- Rounds: 8 (Completeness → Precision → Deep Verify → CrossCheck → Exactitude →
  API Audit → Residual Audit → Final Polish)
- Key discoveries:
  - Round 3: Browser Use MCP (90k★) omitted from initial scope. BrowseComp 2026
    benchmark supersedes Gaia2 for web research (90.1% vs 42.1% — different
    capabilities). Agentic GraphRAG as emerging paradigm.
  - Round 5: arXiv MCP version wrong (v0.4.12→v0.5.0). SourceCheckup DOI missing.
  - Round 6: CRITICAL — OpenCode plugins CANNOT register slash commands
    (issue #10262). 23 references to `/research` corrected to `tool_call()`.
  - Round 8: Browser Use stars inflated (96k→~90k after cross-referencing).
- Pitfalls encountered: plugin API assumption (slash commands), star count
  volatility (cross-reference 3+ sources), arXiv version drift, browser-use
  missing from 3 critical sections (Source Origins, MCPs Recomendados, TL;DR),
  MCP security vulnerability (OX Security Apr 2026) added as anti-padrão.
- Technique validated: Multi-Round Surgical Patches — after round 2 (>57KB),
  all subsequent rounds used targeted `patch` operations instead of full
  `write_file`. This prevented context corruption and kept diffs reviewable.
  50+ patches applied across rounds 3-8 with zero file corruption.

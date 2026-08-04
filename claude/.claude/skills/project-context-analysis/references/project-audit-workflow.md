# Project Audit Workflow

Systematic code review / project audit pattern for identifying bugs, code quality
issues, performance problems, and architectural gaps. Used when the user asks
"what can be improved?" or "review this project."

## When to Use

- User asks for project improvements, code review, or audit
- User says "o que pode ser melhorado?", "review my code", "audit this"
- After implementing a feature, before declaring done (self-audit)
- Pre-deploy sanity check on personal projects

## Phase 1: Context Loading (2-3 min)

1. Read AGENTS.md / CLAUDE.md / CODEBUDDY.md if present
2. Read package.json / Cargo.toml / pyproject.toml for deps and scripts
3. Read tsconfig.json or equivalent for compiler strictness
4. Run typecheck + lint to capture existing errors baseline
5. Search for TODO/FIXME/HACK/XXX patterns

## Phase 2: Structural Inspection (5-10 min)

Read files in priority order:
1. **Entry points** — app.tsx, main.ts, index.ts, routes
2. **Engine/core** — the "engine" or "core" module if it exists
3. **State management** — stores, contexts, signals
4. **Feature modules** — themes, components, pages
5. **Config** — build config (vite, webpack, etc.), CI workflows
6. **Tests** — what's tested? what's not?

Use `search_files` with `target: "files"` to discover structure (e.g., all test files,
all types files).

## Phase 3: Deep Read of Critical Files (10-20 min)

For each critical file, read with attention to:
- **Type safety**: `any` usage, missing return types, unsafe casts
- **Functional purity**: mutation of arguments, global mutable state, side effects in pure-looking functions
- **Performance**: hot-path allocations, unnecessary work per frame, draw calls, shader complexity
- **Error handling**: swallowed errors, missing error boundaries, unhandled promise rejections
- **SolidJS-specific**: destructuring reactive props (prohibited), effects with async callbacks, interval leaks
- **Three.js-specific**: disposal hygiene, resize order, MSAA vs FXAA, shader compatibility (GLSL version)
- **Conventions compliance**: is the code following its own documented rules (AGENTS.md)?

## Phase 4: Issue Categorization

Classify every finding into one of:

| Severity | Icon | Description |
|---|---|---|
| **CRÍTICO** | 🔴 | Bugs, security issues, data loss risk, build failures |
| **IMPORTANTE** | 🟠 | Test gaps, type safety holes, scalability concerns, architectural smells |
| **MODERADO** | 🟡 | Code organization, dead code, minor performance, documentation mismatches |
| **MENOR** | ⚪ | Style nits, naming, optional improvements, nice-to-haves |

Also note **ELOGIOS** (things done exceptionally well) — balanced feedback builds trust.

## Phase 5: Prioritized Recommendations

Output a table with:

| # | Ação | Impacto | Esforço |
|---|------|---------|---------|
| 1 | Highest priority fix | Alto/Médio/Baixo | time estimate |
| 2 | ... | ... | ... |

- Impact = how much value the fix delivers (bug prevention, performance, maintainability)
- Esforço = estimated time to implement
- Order by Impact/Esforço ratio (highest ROI first)
- Maximum 7-10 items to avoid overwhelming

## Common Issue Patterns (Quick Reference)

### TypeScript projects
- `baseUrl` deprecated in TS 6.0+ → migrate to `paths` with `rootDir`
- Missing `noUncheckedIndexedAccess`, `erasableSyntaxOnly` for strictness
- Type definition files not found for dependencies

### SolidJS projects
- `createSignal` at module level reading localStorage during SSR
- `createEffect` with async callbacks (signals not tracked)
- `setInterval`/`setTimeout` outside `onMount` (SSR memory leak)
- Destructuring reactive props (breaks reactivity)

### Three.js projects
- Resize order: camera.aspect → camera.updateProjectionMatrix() → renderer.setSize() → composer.setSize()
- MSAA doesn't work with EffectComposer — need FXAA/SMAA pass
- GLSL 1.0 with WebGL2 — may cause warnings
- `dispose()` hygiene: geometries, materials, textures, render targets
- `antialias: true` on WebGLRenderer with post-processing = wasted GPU memory
- `resize` listener without debounce → `composer.setSize()` allocates render targets; mobile orientation/virtual-keyboard can fire dozens of events rapidly

### General
- Global event listeners without focus checks (keydown on window leaks to inputs)
- Unused exported functions (dead API surface)
- Single test file for entire project = zero coverage for core logic
- Linter config exists but rules don't match documented conventions

### SEO & i18n
- `hreflang` alternates pointing to same URL with localStorage-based i18n — crawlers can't index alternate language versions; use query params or separate paths
- `<html lang="...">` hardcoded in SSR without client-side correction via inline script — if JS fails, users see wrong language chrome
- `new Date().getFullYear()` in SSR component — freezes at build time on static sites (minor, but noted)

### Code Style
- Nested ternary chains for icon/component dispatch — `Record<Enum, Component>` gives exhaustiveness checking and better readability
- `createEffect` that closes modal or resets scroll position on signal change — destroys user context; prefer memoizing state across transitions

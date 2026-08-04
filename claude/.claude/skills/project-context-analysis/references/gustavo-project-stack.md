# Reference: Gustavo's Project Stack

User: Gustavo Michels de Camargo
Profile: AI/Software engineer, Python-focused, prefers direct technical pt-BR communication.

---

## ~/jarbas/

Single-file HTML application — PISA item registration form for "Professor Jarbas".

- **File**: `criar_dados.html` (inline CSS + JS)
- **Output schema**: JSON with PISA item fields (item_id, description, alternatives a-e, correct_answer, content_area, cognitive_process, proficiency_level, context_category, author, date_created, source, status, a/b calibration parameters)
- **LocalStorage keys**: `pisa_draft` (auto-save, 5s debounce), `pisa_author`
- **Language**: pt-BR for all UI text
- **Tooling**: OpenCode with MCP servers (mdn, css, linkinator, webdev, scrap, **serena**)
- **Critical rule**: Serena is PRIMARY for code manipulation; native tools prohibited when Serena exists

## ~/Projeto-Ricardo-Agua-Joinville/

HDBSCAN clustering pipeline for water utility customer segmentation.

- **Language**: Python 3.13+
- **Package manager**: `uv` (NOT pip/poetry)
- **Entry point**: `hdbscan_clustering.py` (~9K lines, monolithic)
- **GPU backend**: `gpu_backend.py` (cuML with CPU fallback)
- **Pipeline**: load_data → engineer_features → build_preprocessor → preprocess_data → run_clustering (PaCMAP + HDBSCAN) → validate_and_report → save
- **Output**: `output/hdbscan/<timestamp>/` with figures/, eda/, feature_store/, embeddings/
- **Quality gates**: `uv run ruff check --fix .`, `uv run basedpyright hdbscan_clustering.py`, `uv run python test_correcoes.py`, `uv run pytest tests/`
- **Conventions**: `from __future__ import annotations` mandatory, single quotes, line-length 100, Google/NumPy docstrings, basedpyright strict
- **Data leakage guards**: `DIVIDA_MORADOR_ATUAL` must be dropped, rolling windows use `shift(1)`, no global `np.nan_to_num()`, PII columns stripped from output
- **Input**: `dados_limpo.csv` in project root

## ~/thecodergus.github.io/

Personal portfolio site with interactive 3D themes.

- **Framework**: SolidStart 1.3.2 + SolidJS 1.9.12 + Vinxi 0.5.11
- **Styling**: Tailwind CSS v4 with `@theme` tokens, `data-theme` scoping
- **3D**: Three.js ^0.184.0 (raw API, no R3F), EffectComposer with ShaderPass + UnrealBloomPass
- **Themes**: AI, Blockchain, Software, Web — each with own scene, colors, camera preset, post-processing preset
- **I18n**: pt-br (default) / en, context-based via `createContext`, localStorage key: `portfolio-language`
- **Routing**: File-based in `src/routes/`, prerender configured for `/` and `/doom`
- **Deploy**: GitHub Pages via `.github/workflows/deploy.yml`
- **Conventions**: TypeScript strict, NEVER use `any`, ALWAYS use `enum` for categorization, `unknown` + type guards preferred
- **Theme contract**: `ThemeModule` interface (sceneKind, colorScheme, createScene, cameraPreset, postPreset)
- **SSR flash prevention**: Inline blocking script reads `localStorage` theme before first paint

# PDF-to-Markdown Conversion Landscape (May 2026)

Domain knowledge bank assembled during evaluation of the `pdf2md` project — tools,
papers, benchmarks, and techniques for PDF-to-Markdown conversion quality improvement.

## Tool Ecosystem

| Tool | Author | Best For | Limitation | License |
|------|--------|----------|-----------|---------|
| **Docling** (≥2.63) | IBM Research | Table extraction (97.9% accuracy), structure hierarchy | VLM mode needs external API; local models heavy | MIT |
| **Granite-Docling-258M** | IBM | One-shot VLM specialized for documents, 258M params, Apache 2.0 | Very new (Sep 2025); small model may miss complex layouts | Apache 2.0 |
| **Marker** (+Chandra 9B) | Datalab/EndlessAI | Hyperlinks, references, images, batch processing | GPL for commercial; complex tables weaker than MinerU | GPL/commercial |
| **MinerU** (v2.5) | OpenDataLab | Academic papers, LaTeX, HTML tables, 84 languages | GPU recommended; complex deployment | Code-friendly; models AGPL |
| **Nougat** | Meta | Scientific PDFs, LaTeX equations | Slow autoregressive; multi-column struggles | MIT |
| **olmOCR-2** (8B) | AllenAI | Large-scale OCR, grounding with bounding boxes | English-only; 8B params | Apache 2.0 |
| **LightOnOCR-2** (1B) | LightOn | SOTA for 1B params, 6× faster, multilingual | New (Jan 2026) | — |
| **PaddleOCR-VL** (0.9B) | Baidu | 109 languages, structure + tables | Complex tuning/deployment | Apache 2.0 |
| **DeepSeek-OCR** (3B) | DeepSeek | Memory-efficient, ~100 languages | Lower performance vs larger models | MIT |
| **MarkItDown** | Microsoft | Fast multi-format extraction | Low structural fidelity; no TOC | MIT |
| **Qianfan-OCR** (4B) | Baidu | 192 languages, Layout-as-Thought, 25 element types | 4B params; license unclear | — |
| **GLM-OCR** (0.9B) | Z.AI/Zhipu AI | SOTA OmniDocBench #2 (95.22), 4GB VRAM, MIT | Pipeline dependency (PP-DocLayout-V3) | MIT |
| **NuMarkdown-8B-Thinking** (7B) | NuMind | Reasoning OCR VLM, Arena #2, GRPO layout-centric | 7B VRAM requirement | MIT |
| **NuExtract3** (4B) | NuMind | Dual: structured JSON extraction + image-to-Markdown | Not SOTA for pure Markdown conversion; extraction-first | Apache 2.0 |
| **Nemotron Nano VL** (8B) | NVIDIA | #1 OCRBench v2, charts/diagrams/document QA | 8B VRAM requirement | NVIDIA Open |

**Sources:**
- Jimmy Song (2025). "Best Open Source PDF to Markdown Tools (2026)." jimmysong.io/blog/pdf-to-markdown-open-source-deep-dive/
- Hugging Face (Oct 2025). "Supercharge Your OCR Pipelines with Open Models." huggingface.co/blog/ocr-open-models

## Key Benchmarks

### OmniDocBench v1.7 — Official Leaderboard (Apr 2026)

**Source:** github.com/opendatalab/OmniDocBench (CVPR 2025, updated 2026-04-30)

End-to-end metric: `Overall = ((1 - TextEditDist) × 100 + TableTEDS + FormulaCDM) / 3`

| Model | Size | Overall↑ | TextEdit↓ | FormulaCDM↑ | TableTEDS↑ | ReadOrderEdit↓ |
|-------|------|----------|------------|-------------|------------|-----------------|
| **MinerU2.5-Pro** | 1.2B | **95.75** | 0.036 | **97.45** | **93.42** | 0.120 |
| GLM-OCR | 0.9B | 95.22 | 0.044 | 97.18 | 92.83 | 0.133 |
| PaddleOCR-VL-1.5 | 0.9B | 94.93 | 0.038 | 96.89 | 91.67 | 0.130 |
| PaddleOCR-VL | 0.9B | 94.18 | 0.040 | 95.91 | 90.65 | 0.135 |
| Qianfan-OCR | 4B | 93.90 | 0.040 | 95.08 | 90.53 | 0.130 |
| Youtu-Parsing | 2.5B | 93.74 | 0.044 | 93.63 | 92.02 | **0.116** |
| Ovis2.6-30B-A3B | 30B | 93.70 | **0.035** | 95.17 | 89.44 | 0.135 |
| Logics-Parsing-v2 | 4B | 93.33 | 0.041 | 95.65 | 88.42 | 0.137 |
| Gemini 3 Pro | — | 92.91 | 0.064 | 95.99 | 89.15 | 0.165 |

**Dataset:** 1,651 PDF pages, 10 document types, 5 layout types, 5 language types.
28 block-level annotation types, 4 span-level types. Composite metric balances
text, table, formula, and reading order quality.

**PITFALL:** CodeSOTA and PapersWithCode may show outdated scores from earlier
benchmark versions (e.g., v1.5). Always verify against the GitHub repo directly.

### OlmOCR-Bench (2026)

| Model | Score |
|-------|-------|
| **Chandra OCR 2** (9B) | **85.9** |
| olmOCR-2 (8B) | 82.4 |
| dots.ocr (3B) | 79.1 |
| DeepSeek-OCR (3B) | 75.4 |

Unit-test style evaluation (table relation checks, etc.). English-only. PDFs from
public sources annotated by closed-source VLMs.

**Source:** allenai/olmOCR-2 model card; codesota.com/ocr

### OCRBench v2 (2025-2026)

| Model | Notes |
|-------|-------|
| **Nemotron Nano VL** (8B) | #1 overall, ~10K QA pairs, 31 scenarios |
| Seed1.6-vision | Leader in English visual text reasoning |

**Source:** nvidia.com blog Nemotron Nano VL; codesota.com/ocr

### Procycons 2025: Docling vs Unstructured vs LlamaParse
- **Docling**: 97.9% table cell accuracy, best section structure, linear speed (6-65s)
- **Unstructured**: 75% cell accuracy (complex tables), inconsistent line breaks, slowest (51-141s)
- **LlamaParse**: Fastest (~6s constant), but struggles with multi-column, word merging, hallucination
- 5 corporate sustainability reports, diverse layouts

**Source:** procycons.com/en/blogs/pdf-data-extraction-benchmark/ (Mar 2025)

### Table Extraction Benchmark (arXiv:2603.18652)
- 21 parsers evaluated on 451 tables from real arXiv papers
- **LLM-as-Judge** (Pearson r=0.93) >> TEDS (r=0.68) >> GriTS (r=0.70)
- DeepSeek-v3.2, GPT-5-mini, Gemini-3-Flash-Preview, Claude Opus 4.6 tested as judges
- Human validation: 1,554 ratings on 518 ground-truth/parsed table pairs

**Source:** arxiv.org/html/2603.18652v1 (Mar 2026)

## Critical Techniques for Quality Improvement

### 1. Copy Lookup Decoding (CLD) — arXiv:2512.18122
- Exploits n-gram overlap between PDF text and Markdown output
- Filters copyable vs non-copyable text (ERNIE Layout + LoRA, 27 MB)
- Reading-order-aware candidate generation with "topping" mechanism
- **Result**: 1.70× speed-up with zero quality loss
- Models tested: Nougat-base (349M), Kosmos-2.5 (1.37B), Llama-3.2-11B-Vision, Qwen2-VL-72B
- GitHub: github.com/Fireblossom/CopyLookup

### 2. Granite-Docling (IBM, Sep 2025)
- 258M parameter VLM purpose-built for document conversion
- **DocTags**: universal markup separating structure from content (accepted at ICCV 2025)
- One-shot page conversion preserving layout, tables, equations, reading order
- Apache 2.0 license — fully self-hostable
- **Key architecture**: Granite 3 language backbone + SigLIP2 vision encoder
- Replaces multiple specialist models with single compact VLM
- Experimental multilingual: Arabic, Chinese, Japanese
- Docling-eval package and leaderboard planned for 2026

**Source:** ibm.com/new/announcements/granite-docling-end-to-end-document-conversion

### 3. Two-Pass: Nougat + Docling
- Eric J. Ma (Dec 2024): "By combining Nougat-OCR for text-based elements and Docling
  for visual content, you can extract high-quality data from published literature."
- Nougat excels at equations and text; Docling excels at figures and structure

**Source:** ericmjl.github.io/blog/2024/12/20/

### 4. Post-OCR Correction with VLMs
- VLMs for correcting traditional OCR outputs with constrained decoding
- Reduces hallucination in ambiguous regions
- Self-awareness of visual uncertainty + refusal mechanism

**Source:** arxiv.org/html/2506.20168v2 — "Seeing is Believing? Mitigating OCR Hallucinations"

### 5. Grounding for Reading Order
- Modern VLMs (Chandra, dots.ocr, OlmOCR-2, Granite-Docling) emit bounding boxes
  alongside text
- Ensures correct reading order for multi-column layouts
- "Anchors" maintain spatial correspondence between input and output

**Source:** huggingface.co/blog/ocr-open-models (Oct 2025)

## Pipeline Approaches

| Approach | Pros | Cons |
|----------|------|------|
| **Pipeline-based** (Marker, MinerU) | Specialist models per task; controllable | Error propagation between stages; complex |
| **End-to-end VLM** (Granite-Docling, Nougat) | Single model; fewer failure points | Harder to debug individual failures |
| **Hybrid** (Docling Standard + VLM enrichments) | Best of both; specialist + VLM for gaps | Orchestration complexity |
| **Two-pass** (PyMuPDF text + VLM markup) | Exact text + structural formatting | Requires alignment of text to layout |

## Common Quality Issues
1. **Table extraction**: column misalignment, merged cells lost, row/column swaps
2. **Reading order**: multi-column layouts scrambled, figure captions detached
3. **Formula conversion**: LaTeX delimiters wrong, subscripts/superscripts lost
4. **Header/footer contamination**: page numbers, chapter titles in body text
5. **Repetition artifacts**: identical lines from OCR/VLM hallucination loops
6. **Hallucinated content**: VLM invents text not present on the page

## Evaluation Metrics Hierarchy (by correlation with human judgment)
1. LLM-as-Judge (r=0.93) — semantic evaluation on 0-10 scale
2. GriTS — Grid Table Similarity (r=0.70)
3. TEDS — Tree Edit Distance Similarity (r=0.68)
4. BLEU/ROUGE — text overlap (poor for structured documents)

## Key Takeaway for pdf2md Evaluation
The project's architecture is strong (Clean Architecture, 3 modes, 6 providers, profile-based
prompts), but the quality ceiling is determined by:
1. Using general-purpose VLMs instead of document-specialized ones (Granite-Docling gap)
2. Not exploiting copyable text from PyMuPDF (CLD gap)
3. No automated quality evaluation (LLM-as-Judge gap)
4. No configurable table extraction options (TableFormerMode, do_cell_matching)
5. No post-OCR correction with LLMs for character-level errors
6. No smart OCR auto-detection (scanned vs. native PDF)

## Additional Papers (May 2026 Research Session)

### Formula Extraction Benchmark (arXiv:2512.09874)
- 20+ parsers evaluated on 2,000+ formulas from synthetic PDFs
- LLM-as-Judge: Pearson r=0.78 vs CDM r=0.34 vs text similarity r≈0
- Human validation: 750 ratings on 250 formula pairs (30 evaluators)
- **Source:** arxiv.org/abs/2512.09874 (Dez 2025)

### Post-OCR Correction — ICLR 2026 (Brazilian Portuguese)
- Fritzen & Balreira: Gemma 3 reduces CER from 5.12 to 1.69 in PT-BR
- Smaller LMs (ByT5) outperform LLMs for post-OCR (Santos et al., NeurIPS 2024)
- **Source:** openreview.net/forum?id=6mrtHalbuh (Fev 2026)

### Docling Production Guide (Iterathon, Fev 2026)
- Docling v2.72.0: Granite-Docling-258M, 114ms/page on L4 GPU
- 99.9% cost savings vs LlamaParse ($3 vs $3,000 per 1M pages)
- Smart OCR auto-detection: check first 3 pages for extractable text
- TableStructureOptions with do_cell_matching and TableFormerMode.ACCURATE
- **Source:** iterathon.tech/blog/docling-production-deployment-guide-2026

### OpenDataLoader PDF v2.0 (Mar 2026)
- XY-Cut++ reading order algorithm (4 phases)
- Hybrid AI engine + direct extraction heuristic
- 4 free AI add-ons: OCR, Table, Formula, Chart analysis
- Apache 2.0 license
- **Source:** pdfa.org/opendataloader-pdf-v20-tops-open-source-pdf-benchmarks-in-pdf-data-loading/

### Post-OCR Correction Survey (EmergentMind, Nov 2025)
- Evolution: rule-based → discriminative feature-based → neural encoder-decoder → LLM multimodal
- CER/WER metrics; synthetic noise pretraining; human-in-the-loop
- **Source:** emergentmind.com/topics/post-ocr-document-correction

## NuMarkdown-8B-Thinking: Reasoning OCR VLM (2025)

- Fine-tune of Qwen 2.5-VL-7B with synthetic Doc→Reasoning→Markdown + GRPO RL
- **Thinking tokens**: model spends 20-500% of answer length on internal reasoning about layout
- **Arena ranking** (Trueskill-2, ~500 votes): #2 behind Gemini Flash Reasoning, ahead of GPT-4o and OCRFlux-3B
- Output: GitHub-flavored Markdown with HTML tables, LaTeX math
- 7B params, MIT license
- **Best for**: documents with complex layouts, intricate tables, where reasoning about structure matters
- **HF:** numind/NuMarkdown-8B-Thinking

**Source:** numind/NuMarkdown-8B-Thinking model card; marktechpost.com (Aug 2025)

## NuExtract3: Unified Extraction + Markdown (2025)

- 4B VLM unifying structured extraction (JSON templates) + image-to-Markdown
- **Dual mode**: template-based JSON extraction AND document-to-Markdown conversion
- Output: Markdown + HTML tables + LaTeX math + `<figure>` tags for images
- Internal benchmark: 0.651 avg structured extraction score (leader in class)
- Apache 2.0, GGUF quantized versions available for CPU
- **Markdown→Structured pipeline**: NuExtract3 (0.701 thinking, 0.683 no-thinking) outperforms Chandra OCR 2 (0.665) on downstream extraction quality from generated Markdown
- **NOT SOTA for pure OCR**: designed for extraction pipelines, not standalone PDF→Markdown
- **HF:** numind/NuExtract3, numind/NuExtract3-GGUF (quantized)

**Source:** numind/NuExtract3-GGUF model card; numind.ai/blog

## Session Reconciliation Lesson (May 2026)

Two AI-generated analyses produced conflicting model rankings because:
1. CodeSOTA aggregator showed OmniDocBench v1.5 data (GLM-OCR 94.62) while official GitHub had v1.7 (GLM-OCR 95.22, MinerU2.5-Pro 95.75 at #1)
2. Earlier session (same day) had Qianfan-OCR at #1 with score 93.12 — outdated, actual v1.7 score is 93.90 at #5
3. Neither analysis caught MinerU2.5-Pro as the actual leader

**Rule:** Always verify aggregator sites (CodeSOTA, PapersWithCode) against the benchmark's official
GitHub repository. Check the CHANGELOG or README for the latest version number and update date.
Cross-reference 2+ independent sources for model rankings.

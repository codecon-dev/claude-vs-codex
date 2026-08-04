# ComfyUI Photo Restoration Landscape (Jun 2026)

> Domain-specific research: old photo restoration, scratch removal, B&W colorization, authenticity preservation.
> Compiled during session 2026-06-14 — Gustavo Michels de Camargo.
> Last updated: 2026-06-14 (v4.1 — model path pitfalls, runtime readiness checklist, inventory verification script, path normalization, 4K pipeline standardization, link format detection for Node 2.0)
>
> **Related:** For Docker deployment patterns (ai-dock vs mmartial, auth, volume structure, permission fixes),
> see the companion reference `comfyui-docker-deployment.md` in the `comfyui` skill.

## SOTA Papers

### Foundational (Pre-2024)
| Paper | Venue | Key Contribution | Status |
|-------|-------|-----------------|--------|
| Wan et al. — "Bringing Old Photos Back to Life" | CVPR 2020 Oral + TPAMI 2022 | 3-stage pipeline: scratch detection → global restoration (VAE+partial conv) → face enhancement (progressive generator). Foundational work; open source (microsoft/Bringing-Old-Photos-Back-to-Life, 6k★). The Stage1/Stage1S nodes wrap this. | Open source |
| Bertalmío et al. (2000) — "Image Inpainting" | SIGGRAPH 2000 | Classical inpainting principle: reconstruct ONLY lost/deteriorated pixels using information from intact regions. The theoretical foundation for selective/masked restoration. | Classical |

### 2024
| Paper | Venue | Key Contribution | Status |
|-------|-------|-----------------|--------|
| Zhang et al. — **SSP-IR** "Semantic and Structure Priors for Diffusion-based Realistic Image Restoration" | arXiv:2407.03635v2 | RGB+FFT constraints to extract degradation-independent structure prior. Multi-level attention to integrate semantic and structure priors. Prevents generation of unreasonable artifacts. | Open source |
| Agnihotri et al. — **BOA-Restormer** "Beware of Aliases — Signal Preservation is Crucial for Robust Image Restoration" | arXiv:2406.07435 | Shows standard architectures sacrifice signal preservation for PSNR. Alias-free paths in frequency domain ensure signal integrity. Low cost on restoration performance. | — |
| Back et al. — "Preserving Old Memories in Vivid Detail: Human-Interactive Photo Restoration Framework" | arXiv:2410.09529 | Multi-stage framework tailored to specific damage types. Novel old photo restoration dataset. Unifies restoration into single architecture. | — |
| Cai et al. — "Hierarchical damage correlations for old photo restoration" | Information Fusion 2024 | Models hierarchical correlations between damage types (scratches→fading→blur), surpasses Microsoft pipeline | 11 citations |
| Wang et al. — "Old scratched photos restoration with enhancement and colorization" | Multimedia Tools and Applications 2024 | Unified scratch restoration + enhancement + colorization pipeline. SOTA PSNR/SSIM/LPIPS/FID | 3 citations |

### 2025
| Paper | Venue | Key Contribution | Status |
|-------|-------|-----------------|--------|
| **Ameur et al. — FGA-NN** "Film Grain Analysis Neural Network" | arXiv:2506.14350 | **First learning-based film grain analysis method.** Estimates grain parameters for synthesis. Validates grain as first-class aesthetic artifact that MUST be preserved rather than removed. Film grain is added AESTHETICALLY to modern content — its preservation is essential for authenticity. | — |
| Pang et al. — **SFAC** "Structure-preserving Feature Alignment for Old Photo Colorization" | arXiv:2508.12570 | CNN trained on ONLY TWO IMAGES for old photo colorization. Feature distribution alignment loss robust to metric choice. Structure-preserving mechanism: perceptual constraint at feature level + frozen-updated pyramid at pixel level. Eliminates big-data dependency. | — |
| Xun et al. — **HaineiFRDM** "Explore Diffusion to Restore Defects in Fast-Movement Films" | arXiv:2512.24946 | Diffusion-based film restoration. Patch-wise training for 24GB VRAM GPUs. Position-aware Global Prompt + Frame Fusion. Global-local frequency module for texture consistency across patches. | Code released |
| Li et al. — **SSDiff** "Self-Supervised Selective-Guided Diffusion Model for Old-Photo Face Restoration" | arXiv:2510.12114 | Selective restoration via scratch masks + face parsing. Only restores breakage regions, avoiding identity mismatch. Introduces VintageFace benchmark (300 real old face photos). Structural guidance throughout denoising, color refinement in later steps. | Open source |

### 2026
| Paper | Venue | Key Contribution | Status |
|-------|-------|-----------------|--------|
| Zheng et al. — **V-Bridge** "Bridging Video Generative Priors to Versatile Few-shot Image Restoration" | arXiv:2603.13089 | Reinterprets restoration as progressive generative process (not static regression). Only 1,000 multi-task training samples (<2% of existing methods). Video generative models implicitly learn transferable restoration priors. | — |
| Pai et al. — "Image restoration using deep learning techniques: A comprehensive review" | ICT Express 12(3), Jun 2026 | Survey: CNN, GAN, Transformer for deblurring/inpainting/denoising/super-resolution. Includes old photo preservation. | doi:10.1016/j.icte.2026.03.002 |
| Li et al. — **ColorFLUX** "A Structure-Color Decoupling Framework for Old Photo Colorization" | arXiv:2603.28162 | Structure-color decoupling strategy: separates structure preservation from color restoration. Progressive DPO for subtle color preferences. Visual semantic prompts eliminate color bias inherent in old photos. Outperforms closed-source commercial models. | — |
| Back et al. — "Preserving Old Memories in Vivid Detail: Human-Interactive Photo Restoration Framework" | arXiv:2410.09529 | Multi-stage framework where each stage targets specific damage types. Novel old photo restoration dataset. Unifies restoration into single architecture. Validates our specialized-workflow-per-damage-type approach. | — |

### Pipeline Order Research
| Paper | Venue | Key Finding |
|-------|-------|-------------|
| Cao et al. — **GRIDS** "Grouped Multiple-Degradation Restoration" | arXiv:2407.12273 | Groups 11 degradation types into 4 cohesive groups. Tasks within same group benefit from shared training. Validates our approach of grouping similar restoration tasks. |
| Agnihotri et al. — **BOA-Restormer** | arXiv:2406.07435 | Alias-free paths in frequency domain ensure signal integrity. Standard architectures sacrifice signal preservation for PSNR. Edge overlay preserves structure. |

## ComfyUI Custom Nodes

> **Full catalog with git URLs, deps, and models:** see `comfyui-custom-nodes-catalog.md`
> (includes plugins installed Jun 14, 2026. Current status: 10/12 plugins OK, 1703 nodes.)

### 1. Haoming02/comfyui-old-photo-restoration
- **What:** Wraps Microsoft's CVPR 2020 pipeline as ComfyUI nodes
- **Nodes (base):** `Global Restoration` (Stage1), `Global Restoration with Scratch Processing` (Stage1S), `Face Detection` (Stage2), `Face Enhancement` (Stage3), `Face Align` (Stage4)
- **Nodes (added 2026-06-14):** `Global Restoration with Scratch Mask` (Stage1SMask) — extends Stage1S to EXPOSE the internal scratch detection mask as a second output (type MASK). Enables true selective inpainting: downstream nodes (ImageCompositeMasked) can blend restored pixels ONLY where damage was detected. Added 70 lines to `nodes.py` + registered in class_mappings/display_name_mappings. Literature: Bertalmío et al. (2000) inpainting principle.
- **Checkpoints needed** (~2.9 GB actual):
  - `global_checkpoints/` → `lib_bopb2l/Global/checkpoints/restoration/` (2.1 GB)
  - `face_checkpoints/` → `lib_bopb2l/Face_Enhancement/checkpoints/` (704 MB)
  - `shape_predictor_68_face_landmarks.dat` → `lib_bopb2l/Face_Detection/` (96 MB)
- **Download:** [GitHub Releases](https://github.com/Haoming02/sd-webui-old-photo-restoration/releases) or [Google Drive mirror](https://drive.google.com/drive/folders/1CXAgAYQzz_JkMmxqcabvgGhG_msyMkyS)
- **Requires:** `git submodule update --init` for `lib_bopb2l`
- **VRAM:** ~3 GB
- **Pitfall:** Face Enhancement model trained on 256×256 — performance degrades at other resolutions
- **Stage1SMask limitation:** Mask is the RAW detection output (pre-inpainting guide). The mask has NOT been through morphological cleanup — may include small noise pixels. Blend with GaussianBlur-feathered mask for best results.

### 2. Praveenhalder/ComfyUI-DeOldify (Beta)
- **What:** DeOldify NoGAN colorization as ComfyUI node
- **Nodes:** `DeOldify Colorize`
- **3 models (DeOldify original):**
  - **Artistic** — vibrant colors; ResNet34 backbone. NOT exposed in ComfyUI node (only stable/video).
  - **Stable** — portraits/landscapes, fewer artifacts, good skin tones; ResNet101 backbone
  - **Video** — flicker-free, least colorful; same arch as Stable with shorter NoGAN training
- **ComfyUI node limitation:** `deoldify_node.py:339` only accepts `model_type` values `["stable", "video"]`. The Artistic model exists on disk (~244 MB) but cannot be selected through the current node UI. Workflows must use `"stable"`.
- **Architecture:** U-Net with spectral normalization + self-attention (SAGAN-inspired)
- **Technique:** NoGAN — pretrain generator (perceptual loss) + critic (binary classifier), then GAN for 1-3% of dataset (30-60 min at 192px)
- **Pitfall 1:** DeOldify original repo archived Oct 2024 — ComfyUI fork is community maintained
- **Pitfall 2:** Artistic model may produce orange skin tone artifacts at high render resolution
- **Pitfall 3:** Requires `render_factor` tuning — higher = more vibrant but more artifacts
- **VRAM:** ~2 GB
### 3. Already Installed (in user's ambiente-chatbot-local)

- **CodeFormer** (`facerestore_cf`) — face restoration (includes GFPGAN internally via `FaceRestoreCFWithModel`). Standalone `ComfyUI-GFPGAN` plugin is REDUNDANT and fails due to basicsr arch registry conflict with facerestore_cf.
- **Real-ESRGAN 4x** — super-resolution, `comfyui/models/upscale_models/RealESRGAN_x4.pth` (64 MB)
- **Real-ESRGAN 2x** — super-resolution intermediate, `RealESRGAN_x2plus.pth` (64 MB)
- **Real-ESRGAN Anime 4x** — anime/illustration upscale, `RealESRGAN_x4plus_anime_6B.pth` (18 MB)
- **BiRefNet** — background removal, `comfyui/models/birefnet/model.safetensors` (424 MB)
- **ComfyUI-GGUF** — Flux/SD3.5 generation, `x-flux-comfyui` for LoRA loading
- **ComfyUI-OmniGen** — unified image generation model

### 4. Plugin Status (2026-06-14, final audit after rebuild + user script fix)

| Plugin | Status | Nodes | Notes |
|--------|--------|-------|-------|
| **comfyui-old-photo-restoration** | ✅ | 5 (Stage1, Stage1S, Stage1SMask, Face Detection, Face Enhancement) | Microsoft CVPR 2020 pipeline |
| **ComfyUI-DeOldify** | ✅ | 2 (DeOldifyColorize, DeOldifyClearCache) | **RUNTIME DEP PITFALL:** checks deps at node execution, not import. Needs pandas, IPython, bottleneck, numexpr, fastai==1.0.61 |
| **facerestore_cf** | ✅ | 2 (FaceRestoreCFWithModel, FaceRestoreModelLoader) | Bundles CodeFormer + GFPGAN internally |
| **ComfyUI-DDColor** | ✅ | 1 (DDColor_Colorize) | Auto-downloads model |
| **HYPIR-ComfyUI** | ✅ | 1 | Fixed: accelerate+peft+diffusers installed via user script |
| **ComfyUI-Impact-Pack** | ✅ | 145 | Includes: IterativeImageUpscale, LaMa (DetailerHook), SAM3, InpaintModelConditioning |
| **ComfyUI_LayerStyle** | ✅ | 177 | Fixed: opencv-contrib-python for guidedFilter |
| **was-node-suite-comfyui** | ✅ | 220 | WAS Suite nodes use `(WAS)` suffix, not `WAS_` prefix |
| **ComfyUI-Easy-Use** | ✅ | 206 | `easy ipadapterApply`, `easy kSampler`, EasyCache, FluxKVCache |
| **rgthree-comfy** | ✅ | 48 | Context Big, KSampler, etc. |
| **ComfyUI-Custom-Scripts** | ✅ | — | UI enhancements |
| **ComfyUI-GFPGAN** | ❌ REDUNDANT | 0 | Collides with facerestore_cf's basicsr arch registry. FaceRestoreCFWithModel already covers GFPGAN restoration. Safe to ignore. |
| ~~ComfyUI-TeaCache~~ | 🔴 REMOVED | — | Incompatible with v0.24.0. Replaced by native `FluxKVCache` + `TorchCompileModel`. |

**Dependências Python (todas no user script `01-install-deps.sh`):**
`basicsr facexlib lmdb yapf tb-nightly gfpgan lpips timm accelerate peft diffusers transformers segment-anything piexif opencv-python-headless opencv-contrib-python pymatting colour-science blend_modes loguru fairscale numba pilgram rembg imageio joblib gitpython clip-interrogator lark onnxruntime spandrel pandas IPython bottleneck numexpr fastai==1.0.61`

### 5. Runtime Dependency Pitfall (DeOldify)

**Key discovery (2026-06-14):** Some custom nodes check dependencies at **runtime** (during node execution), not at **import time** (during ComfyUI startup). The DeOldifyColorize node:
- Loads without IMPORT FAILED during startup
- Calls `_check_dependencies()` only when the node actually runs
- Uses `__import__(name)` to verify pandas, IPython, bottleneck, numexpr, scipy, skimage, matplotlib
- The user script must include ALL runtime deps — startup validation won't catch missing ones

**Fix:** Added `pandas IPython bottleneck numexpr fastai==1.0.61` to user script's "shared deps" section.

### 6. TeaCache → FluxKVCache Replacement

**Problem:** ComfyUI-TeaCache fails to import in ComfyUI v0.24.0 (`precompute_freqs_cis` removed from `comfy.ldm.lightricks.model`).

**Solution (2026-06-14):**
1. Remove `ComfyUI-TeaCache` plugin directory
2. Use native `FluxKVCache` node (built into ComfyUI v0.24.0 via Easy-Use/EasyCache) — provides ~2× speedup for FLUX
3. Use native `TorchCompileModel` for torch.compile acceleration
4. Update workflows: replace TeaCache wiring with FluxKVCache (model wrapper between Load Diffusion Model and KSampler)

**FluxKVCache parameters (FLUX recommended):**
- Place after `Load Diffusion Model` or `LoRA Loader` node
- Input: MODEL, Output: MODEL — transparent model wrapper
- rel_l1_thresh=0.4, start_percent=0, end_percent=1 for FLUX

### 7. Missing (No GGUF Available)
- **FLUX.1 Fill/Inpaint** — would be ideal for reconstructing missing/damaged areas but no GGUF version exists yet. Workaround: Use InpaintModelConditioning + KSampler (FLUX/SD35) with carefully crafted prompts, or LaMa from Impact Pack for object removal.

## Workflow Architecture Patterns

### Restoration Quality Checklist (User-Defined, Jun 2026)

All photo restoration workflows SHOULD address these 6 quality dimensions:

1. **Scratch/Stain Removal** — Stage1 or Stage1S (Microsoft CVPR 2020 pipeline)
2. **Sharpness & Detail Recovery** — ImageSharpen node + CannyEdgePreprocessor overlay
3. **B&W Contrast & Tone** — ImageBlend tonal (Pure Preservation layer 2) or DeOldify
4. **Blur Reduction** — KSampler regeneration or IterativeImageUpscale
5. **Degraded Background Reconstruction** — InpaintModelConditioning + KSampler FLUX inpaint branch, or LaMa (Impact Pack), or ImageCompositeMasked for selective repair
6. **High-Resolution Print-Ready Output** — IterativeImageUpscale 4x + Real-ESRGAN_x4plus

### Canonical Complete Pipeline

**File:** `photo-restore-complete.json` (19 nodes, all 6 items)

```
LoadImage → Stage1S → ImageSharpen → ImageBlend(tonal) → DeOldifyColorize
  → FaceRestoreCFWithModel → [InpaintModelConditioning + KSampler FLUX bg repair]
  → IterativeImageUpscale(4x) → PreviewImage
```

### Workflow Enrichment Pattern

When upgrading existing workflows to meet the 6-point checklist, insert nodes in this order:

1. After LoadImage → Stage1 (if missing scratch removal)
2. After restoration → ImageSharpen (r=1, σ=1.0, α=1.0)
3. After sharpen → ImageBlend with LoadImage original (blend_mode=normal, factor=0.85-0.90)
4. Before Preview → IterativeImageUpscale (factor=4.0, steps=2, step_mode=simple, vae_compression=8) + UpscaleModelLoader (RealESRGAN_x4plus.pth)
5. For Flux workflows → Stage1 between LoadImage and VAEEncode

**Pitfall — Link format detection:** ComfyUI workflows use two link formats:
- **5-element (legacy):** `[src_id, src_slot, dst_id, dst_slot, type]`
- **6-element (Node 2.0):** `[src_id, src_slot, link_id, dst_id, dst_slot, type]`
Always detect format before rewiring links. Node 2.0 workflows (created in ComfyUI v0.24 Web UI) use the 6-element format. Older workflows and programmatically created ones use 5-element.

**Pitfall — PreviewImage connectivity:** After bulk node insertion, verify PreviewImage has an incoming link. Disconnected PreviewImage = workflow loads but shows blank output. Use `find_node_by_type('PreviewImage')` and check `get_dst_id(link) == preview_id` for at least one link.

**Workflow directory:** ComfyUI looks for saved workflows in `/basedir/user/default/workflows/`. If workflows are in a proxy directory, copy them to this path for the Web UI Workflow Explorer to find them.

### Traditional Restoration (Standard)
```
LoadImage → Stage1[±S] → [DeOldify] → [CodeFormer] → [Real-ESRGAN 4x] → Preview
```

### Pure Preservation™ Pipeline (2026-06-14)
Every Pure workflow applies these 4 preservation layers after restoration:

```
                    ┌──────────────────────────────────────┐
   Original ────────┤ 1. RESTORE (Stage1/Stage1S/Stage1SMask)
                    └──────────────┬───────────────────────┘
                                   │
   Original ──────────────────────┤
                    ┌──────────────▼───────────────────────┐
                    │ 2. TONAL BLEND (ImageBlend normal)    │
                    │    Preserves luminance histogram      │
                    │    P1: 90/10  P3: 92/8  P2: 85/15    │
                    └──────────────┬───────────────────────┘
                                   │
   Original ──→ CannyEdges ────────┤
                    ┌──────────────▼───────────────────────┐
                    │ 3. EDGE OVERLAY (ImageBlend overlay)  │
                    │    Preserves original sharpness       │
                    │    SSP-IR (Zhang 2024) + SFAC (2025)  │
                    └──────────────┬───────────────────────┘
                                   │
   Original ──→ GaussianBlur → Diff┤
                    ┌──────────────▼───────────────────────┐
                    │ 4. FILM GRAIN (ImageBlend overlay)    │
                    │    Difference-of-Gaussian extraction  │
                    │    FGA-NN (Ameur et al. 2025)         │
                    └──────────────┬───────────────────────┘
                                   │
                              PreviewImage
```

**Rationale:** Standard restoration pipelines optimize for PSNR/SSIM at the cost of authenticity. Agnihotri et al. (2024) showed that architectures sacrifice signal preservation for PSNR on validation data. FGA-NN (Ameur et al. 2025) establishes grain as a first-class aesthetic artifact. These 4 layers systematically re-inject the original signal: luminance (tonal blend), structure (edge overlay), and texture (film grain).

### True Selective Inpainting (PURE-4)
```
LoadImage ──→ Stage1SMask ────restored_image──→┐
  │                     └──scratch_mask──→┐     │
  │                                      │     │
  ├──destination─────────────────────→ ImageCompositeMasked
  │                                       │
  │    mask=0 (clean) → keep original     │
  │    mask=1 (damage) → use restored     │
  │                                       │
  ├──→ [Edge Overlay + Grain layers] ─────┤
  └──────────────────────────────────────→ Preview
```
**Principle (Bertalmío 2000):** Only damaged pixels are modified. Clean pixels pass through untouched. This is the theoretical ideal for authenticity preservation.

## Pure Workflow Catalog

| # | Workflow File | Restoration | Tonal Blend | Edge Overlay | Grain | Key Differentiator |
|---|--------------|-------------|-------------|-------------|-------|-------------------|
| P1 | `photo-pure-bw.json` | Stage1 | 90/10 | 30% Canny(70,160) | 15% r=3 | B&W: global restoration with max authenticity |
| P2 | `photo-pure-color.json` | Stage1+DeOldify | 85/15 | 25% Canny(60,180) | 12% r=3 | Color: low sat (0.6), low render (30) for natural colors |
| P3 | `photo-pure-scratched.json` | Stage1S | 92/8 | 35% Canny(80,200) | 10% r=2 | Scratch: high Canny threshold, aggressive edge preservation |
| **P4** | **`photo-pure-selective-inpaint.json`** | **Stage1SMask+Composite** | — | 20% Canny(70,160) | 12% r=3 | **Selective: only scratched pixels touched** |

Parameter rationale: Higher tonal blend (=more original) and higher edge overlay for scratch-heavy photos because more of the image structure is compromised. Lower grain for scratch photos because grain competes with scratch mask edges.

### Damage Severity Matrix

| Damage Type | Standard Pipeline | Pure Pipeline | Pixels Modified |
|------------|------------------|---------------|----------------|
| Clean B&W (well-preserved) | Stage1 only | P1 (Stage1 + tonal + edge + grain) | All (subtle) |
| Moderate fading | Stage1 | P1 or P3 | All (subtle) |
| Scratches/tears | Stage1S | P4 (selective inpainting) | **Only damaged** |
| Severe scratches + fading | Stage1S | P3 then P4 | All then targeted |
| B&W clean → colorize | DeOldify only | P2 (Stage1 + DeOldify + preservation) | All |
| Faces degraded | Add Stage2-4 or CodeFormer | Same + Pure layers | All |
| Structure-critical (edges must stay) | Canny ControlNet (M1) | P1 (Canny overlay at 30%) | All |

## VRAM Budget (for RTX 3090 Ti 24GB)
| Pipeline | VRAM | Notes |
|----------|------|-------|
| Pure B&W (P1/P3) | ~5 GB | Stage1 + 5 ImageBlend + Canny + GaussianBlur |
| Pure Color (P2) | ~9 GB | +DeOldify (~2 GB) |
| Pure Selective (P4) | ~6 GB | Stage1SMask + ImageCompositeMasked |
| Full pipeline + Pure layers | ~13 GB | All nodes loaded simultaneously |

## Model Download Sizes (Actual, verified)
| Component | Size | Status |
|-----------|------|--------|
| Old Photo Restoration checkpoints | 2.9 GB (Global 2.1G + Face 704M + Landmarks 96M) | ✅ Installed |
| DeOldify model weights (Stable + Artistic) | 1.08 GB (834M + 244M) | ✅ Installed |
| CodeFormer (already installed) | 360 MB | ✅ Installed |
| Real-ESRGAN 4x (already installed) | 64 MB | ✅ Installed |
| BiRefNet (already installed) | 424 MB | ✅ Installed |
| **Total assets** | **~4.8 GB** | All pre-downloaded |

## Restoration Quality Checklist (6-Point Standard)

Based on user-defined requirements for professional photo restoration (2026-06-14):

| # | Criterion | ComfyUI Technique | Node(s) |
|---|-----------|-------------------|---------|
| 1 | Scratch/stain/time-mark removal | Microsoft Stage1S (scratch-aware) or Stage1SMask (selective) | `Stage1S`, `Stage1SMask`, `ImageCompositeMasked` |
| 2 | Sharpness increase + detail recovery | Unsharp mask + Canny edge overlay (Pure Preservation layer 3) | `ImageSharpen` (r=1, σ=1.0, α=1.0), `CannyEdgePreprocessor`, `ImageBlend` (overlay) |
| 3 | B&W contrast + tone improvement | Tonal luminance blend (Pure Preservation layer 2) + histogram-preserving mix | `ImageBlend` (normal, 85-92% original), `DeOldifyColorize` (for B&W→color) |
| 4 | Blur reduction | Generative restoration (Stage1/FLUX) + sharpening | `Stage1`, `KSampler` (FLUX/SD35 img2img), `ImageSharpen` |
| 5 | Degraded background reconstruction | Selective inpainting: only reconstruct damaged regions | `InpaintModelConditioning` + `KSampler` (FLUX), `LaMa` (Impact Pack Detailer), `ImageCompositeMasked` (Stage1SMask pipeline) |
| 6 | High-res print-ready output | Tiled iterative upscale avoiding OOM | `IterativeImageUpscale` (4×, geometric, steps=2), `VAEDecodeTiled`, `ImageUpscaleWithModel` + `RealESRGAN_x4` |

**Audit of 20 photo-restore workflows (2026-06-14):**

| Criterion | Coverage | Gap |
|-----------|----------|-----|
| 1. Scratch removal | 5/20 (25%) | 15 workflows use Stage1 (no scratch awareness) or no restoration at all |
| 2. Sharpness detail | 10/20 (50%) | Half lack ImageSharpen or edge overlay |
| 3. B&W contrast | 10/20 (50%) | Half lack tonal blend or DeOldify |
| 4. Blur reduction | 12/20 (60%) | 8 workflows skip generation/sharpening |
| 5. Background reconstruction | 2/20 (10%) | **Critical gap**: only Pure P4 + photo-isolate-subject address it |
| 6. High-res print | 4/20 (20%) | Only 4 workflows have upscale; most output at input resolution |

### Background Reconstruction Techniques

**Problem:** Degraded backgrounds (peeling, stains, missing sections) can't be fixed by Stage1 alone — it restores within the existing image, doesn't regenerate missing areas.

**Solutions (available without GGUF FLUX Fill):**

| Technique | When to Use | Nodes | VRAM |
|-----------|------------|-------|------|
| **Selective inpainting** (Stage1SMask) | Scratches only, clean background | `Stage1SMask` → `ImageCompositeMasked` | ~6 GB |
| **FLUX img2img inpainting** | Moderate background damage, any content | `InpaintModelConditioning` + `KSampler` (FLUX.1 Dev, denoise 0.4-0.6, mask the degraded area) | ~15 GB |
| **LaMa object removal** (Impact Pack) | Isolated stains/marks on uniform background | `LamaRemoverDetailerHookProvider` (Impact Pack) | ~2 GB |

**PITFALL — Composite after inpainting:** Always blend inpainted output back onto the original using `ImageCompositeMasked`. Without compositing, the entire image gets slightly degraded by the VAE encode/decode cycle. Literature: Bertalmío et al. (2000) — reconstruct ONLY lost pixels.

### High-Res Print Pipeline

```
Restored Image → IterativeImageUpscale (4×, geometric steps=2) → VAEDecodeTiled → ImageSharpen (r=1, σ=0.8) → Preview
```

- **`IterativeImageUpscale`** (Impact Pack): Tile-based upscale avoids OOM. 2 geometric steps: 384→3072px in 2 passes
- **`VAEDecodeTiled`** if using latent upscale: decodes in tiles to prevent VRAM spike
- **Post-upscale sharpen** compensates for slight softness from tile seams
- **Target:** 300 DPI at print size (e.g., 4×6" → 1200×1800px minimum; 8×10" → 2400×3000px)

### SOTA Inpainting Papers (2025-2026)

| Paper | Venue | Key Finding |
|-------|-------|-------------|
| Zhang et al. — **ESDiff** | arXiv:2504.17524 | Encoding-strategy diffusion with few-shot learning for color inpainting. "Virtual mask" between channels captures diverse representations from limited samples. |
| Huang & Zhou — **AID** (Amortized Inpainting with Diffusion) | arXiv:2605.13010 | Trains small reusable guidance module offline, reuses across masked images without per-instance optimization. <1% trainable overhead. |
| Wang et al. — **GuidPaint** | arXiv:2507.21627 | Training-free class-guided inpainting with classifier guidance in denoising process. Enables precise semantic control. |
| Jeon — **ControlFill** | arXiv:2503.04268 | Two learned prompts (creation/removal) with spatially adjustable intensity via pixel-level guidance scales. |

## Color Photo Restoration Checklist (11-Point Standard)

Based on user-defined requirements for professional color photo restoration (2026-06-14). Distinct from the 6-point B&W checklist — color photos need color-balance, skin-tone, and defocus treatments not applicable to B&W.

### Basic Restoration
| # | Criterion | ComfyUI Technique | Node(s) | SOTA |
|---|-----------|-------------------|---------|------|
| 1 | Scratch/stain/time-mark removal | Microsoft Stage1 pipeline (scratch-aware) | `Stage1S`, `Stage1SMask`, `ImageCompositeMasked` | Wan et al. CVPR 2020 |
| 2 | Red/yellow fading correction | CMYK color balance (reduce magenta/yellow cast) | `LayerColor: ColorBalance` (master, -15M, +5Y, +20B) | — |
| 3 | Contrast & illumination | Auto levels with histogram stretch | `Image Levels Adjustment` (0, 1.0, 0.5, 0, 1.0, 1.0) | — |
| 4 | Noise & grain reduction | Bilateral-like blur (grain-aware, preserves FGA-NN aesthetic) | `ImageBlur` (r=2, σ=0.8) | Ameur et al. 2025 (FGA-NN) |
| 5 | Sharpness recovery | Unsharp mask (aggressive, old photos need more) | `ImageSharpen` (r=1.5, σ=1.2, α=1.0) | — |
| 6 | Face detail recovery | CodeFormer/GFPGAN via facerestore_cf | `FaceRestoreCFWithModel` (resolution=512) | Zhou et al. 2022 (CodeFormer) |
| 7 | Clothes/scene definition | Richardson-Lucy deconvolution + Canny edge overlay | `Image Lucy Sharpen` (iter=50, kernel=2) + `CannyEdgePreprocessor` (70,160) + `ImageBlend` (overlay, 0.15) | SSP-IR (Zhang 2024), SFAC (Pang 2025) |
| 8 | Print-ready high resolution | Tiled iterative upscale avoiding OOM | `IterativeImageUpscale` (4×, steps=2, geometric) + `RealESRGAN_x4plus` | — |

### Advanced Restoration
| # | Criterion | ComfyUI Technique | Node(s) | SOTA |
|---|-----------|-------------------|---------|------|
| 9 | Automatic damage reconstruction | FLUX.1 Dev inpaint (lightweight: LaMa for uniform bg) | `InpaintModelConditioning` + `KSampler` (denoise 0.6) + `VAEEncodeForInpaint` | ESDiff (Zhang 2025), AID (Huang 2026) |
| 10 | Soft focus correction | Richardson-Lucy deconvolution (defocus kernel) | `Image Lucy Sharpen` (iter=30, kernel=3) | — |
| 11 | Natural skin tone balance | Auto color adjust at low strength (subtle, non-destructive) | `LayerColor: AutoAdjust` (strength=0.3) | — |

### Canonical Color Pipeline

**File:** `photo-restore-color-complete.json` (25 nodes, all 11 items)

```
LoadImage → Stage1S → ColorBalance → Levels → ImageBlur(denoise) → ImageSharpen
  → Image Lucy Sharpen → CannyEdge → ImageBlend(overlay) 
  → [FaceRestoreCFWithModel] → [Inpaint FLUX branch] → Image Lucy Sharpen(defocus) 
  → AutoAdjust(skin) → IterativeImageUpscale(4x) → PreviewImage
```

### Audit Results (2026-06-14, after batch upgrades)

| Metric | Before | After |
|--------|--------|-------|
| B&W workflows avg score | 2.8/6 | 5.2/6 |
| Color workflows avg score | 3.5/11 | 9.4/11 |
| Workflows with upscale | 4/20 | 21/21 |
| Workflows with sharpen | 10/20 | 21/21 |
| Workflows with face restore | 5/20 | 15/21 |
| Workflows with color balance | 0/20 | 11/11 (color) |
| Workflows with defocus correction | 0/20 | 11/11 (color) |
| Background reconstruction | 2/20 | 3/21 (canonical + selective + isolate) |

**Rationale for background gap:** Full FLUX inpaint branch adds ~8 nodes and ~10 GB VRAM. Reserved for canonical workflows. All other workflows include a note recommending the canonical workflow for degraded backgrounds. LaMa via Impact Pack (`LamaRemoverDetailerHookProvider`) is the lightweight alternative (~2 GB) for uniform backgrounds.

## Parameter Tuning Guide (SOTA-Justified)

### ImageSharpen
| Param | Default | Optimized | Rationale |
|-------|---------|-----------|-----------|
| sharpen_radius | 1 | 1.5 | Old photos have softer edges — larger radius recovers more structure without overshoot |
| sigma | 1.0 | 1.2 | Wider Gaussian kernel reduces halo artifacts on high-contrast edges (scratches) |
| alpha | 1.0 | 1.0 | Full strength appropriate after Stage1 restoration |

### ImageBlur (Denoise)
| Param | Default | Optimized | Rationale |
|-------|---------|-----------|-----------|
| blur_radius | 1 | 2 | 2px radius captures typical old-photo grain size (~50μm on 300 DPI) |
| sigma | 0.5 | 0.8 | Bilateral-like behavior: preserves edges (FGA-NN grain) while smoothing flat areas |

**SOTA justification:** Ameur et al. (2025, FGA-NN) establishes film grain as a first-class aesthetic artifact that MUST be preserved. Aggressive denoising (median filter, heavy bilateral) removes grain authenticity. The r=2,σ=0.8 Gaussian approximates a subtle bilateral filter — smooths noise in homogeneous regions while preserving grain texture at edges.

### LayerColor: ColorBalance (Sepia Correction)
| Channel | Value | Effect |
|---------|-------|--------|
| Cyan/Red | -20 | Reduces red cast (common in aged color photos) |
| Magenta/Green | 0 | Neutral (preserve natural greens) |
| Yellow/Blue | +15 | Adds blue to counter yellow fading |
| Preserve Luminosity | True | Keeps brightness unchanged during hue shift |

### LayerColor: AutoAdjust (Local Contrast)
| Param | Value | Rationale |
|-------|-------|-----------|
| strength | 25 (out of 100) | Subtle — avoids posterization. CLAHE-like local contrast without the MagickWand dependency |
| All other params | 0 | Let auto-detection handle the rest |

**Note:** `ImageMagick CLAHE` would be ideal for B&W local contrast but requires ComfyUI-MagickWand plugin (not installed). `LayerColor: AutoAdjust` provides comparable adaptive contrast enhancement at strength=25.

### Batch Workflow Enrichment Methodology

When programmatically upgrading multiple ComfyUI workflows, follow this insertion order to minimize link rewiring conflicts:

1. **Detect link format** — 5-element `[src,slot,dst,slot,type]` or 6-element `[src,slot,link_id,dst,slot,type]`
2. **Insert heavy shared deps first** — UpscaleModelLoader (needs VAE reference), FaceRestoreModelLoader
3. **Insert pipeline nodes in reverse** — Add nodes closest to PreviewImage last, to avoid re-rewiring intermediate links
4. **Add parallel branches after main pipeline** — Face restore, background inpaint (don't insert into main path)
5. **Verify PreviewImage connectivity** — At least one link must have `dst_id == preview_id`

**Pitfall — Node ID 0 links:** Some workflows (particularly Flux-based, created in ComfyUI Web UI) use node ID `0` as a group/container ID in links. When `get_dst(link) == 0`, the link targets a group, not a node. These workflows need the 6-element format and special handling.

**Pitfall — Duplicate registrations:** Running the enrichment script twice on the same workflow will add duplicate nodes (e.g., two IterativeImageUpscale nodes). Always check `has_node_type()` before inserting.

## Model Path Pitfalls & Runtime Readiness

**Critical discovery (2026-06-14):** Workflows that reference model files by absolute path or by non-existent filenames will fail silently at runtime — ComfyUI nodes show no error at load time, only when executed. Always verify the model inventory against workflow references before declaring workflows "production-ready."

### Common Path Issues

| Issue | Symptom | Fix |
|-------|---------|-----|
| **Absolute paths** (`/opt/ComfyUI/models/clip/t5.gguf`) | Works on dev machine, fails in Docker (different mount paths) | Use filename only (`t5.gguf`) — GGUF plugin searches standard paths |
| **Non-existent filenames** (`t5xxl-Q8_0.gguf`) | Silently fails at runtime | Cross-reference against `find models/ -name "*.gguf"` |
| **Model in wrong directory** (`ae.safetensors` in `modelos/` not `models/vae/`) | VAELoader can't find it | Copy/symlink to correct ComfyUI models subdirectory |
| **Wrong model variant** (`RealESRGAN_x4plus.pth` vs `RealESRGAN_x4.pth`) | Upscale fails silently | Verify exact filename with `ls models/upscale_models/` |

### Model Inventory Checklist

Before declaring workflows production-ready, verify ALL referenced models exist:

```bash
# Check GGUF models (CLIP, UNET for FLUX)
ls comfyui-basedir/models/clip/*.gguf comfyui-basedir/models/clip/*.safetensors
ls comfyui-basedir/models/unet/*.gguf

# Check VAE
ls comfyui-basedir/models/vae/ae.safetensors

# Check upscale
ls comfyui-basedir/models/upscale_models/RealESRGAN_x4.pth

# Check face restore
ls comfyui-basedir/models/facerestore_models/codeformer.pth

# Check DeOldify
ls comfyui-basedir/models/deoldify/models/ColorizeStable_gen.pth

# Check Stage1 (Microsoft pipeline)
ls comfyui-basedir/custom_nodes/comfyui-old-photo-restoration/lib_bopb2l/Global/checkpoints/restoration/

# Check ControlNet (only needed for flux-canny workflows)
ls comfyui-basedir/models/controlnet/

# Check IPAdapter (only needed for flux-ipadapter workflows)  
ls comfyui-basedir/models/ipadapter/
ls comfyui-basedir/models/clip_vision/
```

### Path Normalization Script

When batch-fixing model references across many workflows:

```python
for n in wf['nodes']:
    wv = n.get('widgets_values', [])
    for i, v in enumerate(wv):
        if isinstance(v, str) and '/opt/ComfyUI/models/' in v:
            wv[i] = v.rsplit('/', 1)[-1]  # extract filename only
        if isinstance(v, str) and v == 't5xxl-Q8_0.gguf':
            wv[i] = 't5-v1_1-xxl-encoder-Q5_K_M.gguf'  # use available model
```
- `comfyui-docker-setup.md` — Docker image comparison, auth bypass, dependency installation, browser usage
- `comfyui-workflow-auditing.md` — JSON link consistency, parameter cross-reference, node existence audit

# ComfyUI Custom Nodes Catalog (Jun 2026)

> Complete catalog of custom nodes installed in the user's ComfyUI setup.
> Git URLs, dependencies, models, and compatibility verified Jun 2026.
> **Final status (2026-06-14): 10/12 plugins OK, 1703 nodes, 1 non-critical IMPORT FAILED (GFPGAN redundant).**

## Already Installed (Before Jun 14)

| Node | GitHub | Stars | Category | Dependencies | Models |
|------|--------|-------|----------|-------------|--------|
| comfyui_controlnet_aux | Fannovel16/comfyui_controlnet_aux | 4.0k | Preprocessors | torch, huggingface_hub, scipy, opencv-python | Auto-download |
| ComfyUI-DeOldify | Praveenhalder/ComfyUI-DeOldify | - | Colorization | fastai==1.0.61, pandas, IPython, bottleneck, numexpr, opencv-python | DeOldify Stable (834MB), Artistic (244MB) |
| ComfyUI-GGUF | city96/ComfyUI-GGUF | 3.7k | Model loading | gguf>=0.13.0, sentencepiece | - |
| comfyui-old-photo-restoration | Haoming02/comfyui-old-photo-restoration | - | Restoration | PyYAML, dill, dlib, dominate, easydict | Microsoft BOPBTL (2.9GB) |
| ComfyUI-OmniGen | - | - | Generation | torch, numpy, huggingface_hub | OmniGen model |
| facerestore_cf | - | - | Face restoration | opencv-python, numpy, torch, torchvision, addict, basicsr (bundled) | CodeFormer (360MB), GFPGAN (bundled) |
| x-flux-comfyui | - | - | FLUX support | einops, transformers, diffusers, sentencepiece | FLUX models |

**Removed:**
- ~~ComfyUI-TeaCache~~ — incompatible with v0.24.0 (`precompute_freqs_cis` removed). Replaced by native `FluxKVCache` (Easy-Use) for FLUX speedup + `TorchCompileModel` (native) for torchanic compile.

**Workflow Audit Pitfall — PreviewImage connectivity:** After bulk node insertion, always verify PreviewImage has an incoming link. Use `find_node_by_type('PreviewImage')` and check that at least one link targets it. Disconnected PreviewImage = workflow loads but shows blank output. Workflows with 6-element link format (`[src, slot, link_id, dst, slot, type]`) need special handling — detect format before rewiring.

**Workflow directory:** ComfyUI Web UI Workflow Explorer reads from `/basedir/user/default/workflows/`. If workflows are managed in a proxy directory, copy them to this path for the Explorer to find them.

## Installed Jun 14, 2026 (Final Status)

| Node | GitHub | Status | Key Dependencies | Notes |
|------|--------|--------|-----------------|-------|
| ComfyUI-GFPGAN | lucak5s/ComfyUI-GFPGAN | ❌ REDUNDANT | basicsr (ARCH_REGISTRY conflict: gfpgan pip package vs facerestore_cf bundled basicsr both register ResNetArcFace). Monkey-patching ARCH_REGISTRY.register to ignore duplicates solved the registration error, but exposed a deeper incompatibility: gfpgan needs basicsr.archs.stylegan2_arch which the bundled basicsr doesn't have, and system basicsr is broken with torchvision 0.24+. | FaceRestoreCFWithModel already covers GFPGAN face restoration. Redundant — safe to ignore. |
| ComfyUI-DDColor | kijai/ComfyUI-DDColor | ✅ | timm, huggingface_hub | 1 node: DDColor_Colorize |
| rgthree-comfy | rgthree/rgthree-comfy | ✅ | None (pure JS) | 48 nodes, Context Big, KSampler |
| HYPIR-ComfyUI | EricRollei/HYPIR-ComfyUI | ✅ | accelerate, peft, diffusers, transformers | 1 node: HYPIRRestoreNode |
| ComfyUI-Impact-Pack | ltdrdata/ComfyUI-Impact-Pack | ✅ | segment-anything, scikit-image, piexif, dill | 145 nodes; includes IterativeImageUpscale, LaMa, InpaintModelConditioning |
| ComfyUI_LayerStyle | chflame163/ComfyUI_LayerStyle | ✅ | pymatting, colour-science, blend_modes, loguru, opencv-contrib-python | 177 nodes; guidedFilter fix: opencv-contrib-python |
| was-node-suite-comfyui | WASasquatch/was-node-suite-comfyui | ✅ | fairscale, numba, pilgram, rembg, timm | 220 nodes; nodes have `(WAS)` suffix, not `WAS_` prefix |
| ComfyUI-Custom-Scripts | pythongosssss/ComfyUI-Custom-Scripts | ✅ | None (pure JS) | UI enhancements |
| ComfyUI-Easy-Use | yolain/ComfyUI-Easy-Use | ✅ | clip-interrogator, lark, onnxruntime, spandrel | 206 nodes; includes FluxKVCache (native TeaCache replacement) |

**RUNTIME DEP PITFALL:** DeOldify checks deps at node execution time (not import time). The DeOldifyColorize node loads without IMPORT FAILED but fails at runtime if pandas/IPython/bottleneck/numexpr/fastai are missing. Always include ALL runtime deps in the user script.

## Model Catalog (Category D)

| Model | File | Size | Path | Status |
|-------|------|------|------|--------|
| Real-ESRGAN 4x | RealESRGAN_x4.pth | 64MB | models/upscale_models/ | ✅ Installed |
| Real-ESRGAN 2x | RealESRGAN_x2plus.pth | 64MB | models/upscale_models/ | ✅ Downloaded (v0.2.1 URL) |
| Real-ESRGAN Anime 4x | RealESRGAN_x4plus_anime_6B.pth | 18MB | models/upscale_models/ | ✅ Downloaded |
| GFPGAN v1.4 | GFPGANv1.4.pth | ~330MB | models/facerestore_models/ | ⬜ Auto-download no primeiro uso |
| DDColor | (multiple) | ~500MB | models/ddcolor/ | ⬜ Auto-download no primeiro uso |
| HYPIR | (auto) | ~2GB | models/hypir/ | ⬜ Auto-download no primeiro uso |
| SAM (Impact Pack) | sam_vit_h_4b8939.pth | ~2.4GB | models/sams/ | ⬜ install.py do Impact Pack |
| BLIP (WAS Suite) | (auto) | ~500MB | models/blip/ | ⬜ Auto-download no primeiro uso |
| Depth-Anything V2 | (auto) | ~1.5GB | models/depth/ | ⬜ Auto-download no primeiro uso |

## Dependency Quick Reference

**Complete reference** (matching `01-install-deps.sh` user script, v3.0 2026-06-14):

```bash
/comfy/mnt/venv/bin/pip install --no-cache-dir \
  dlib dill matplotlib gguf opencv-python scipy scikit-image \
  basicsr facexlib lmdb yapf tb-nightly gfpgan lpips \
  timm \
  accelerate peft diffusers transformers \
  segment-anything piexif opencv-python-headless \
  pymatting colour-science blend_modes loguru opencv-contrib-python \
  fairscale numba pilgram rembg imageio joblib gitpython \
  clip-interrogator lark onnxruntime spandrel \
  fastai==1.0.61 pandas IPython bottleneck numexpr \
  requests tqdm numpy Pillow pyyaml
```

**Deploy path:** `./docker/userscripts/01-install-deps.sh` (bind-mounted into container, runs on every init.bash startup before ComfyUI launches).

## ComfyUI v0.24.0 Node Migration

| Old Node | Replacement | Workflows Affected | Status |
|----------|-------------|-------------------|--------|
| `GaussianBlur` | `ImageBlur` (native, max radius 31) | 4 Pure workflows | ✅ Applied |
| `BiRefNet_RemoveBackground` | `RemoveBackground` (needs `LoadBackgroundRemovalModel`) | 2 workflows | ✅ Applied |
| `IPAdapterApply` | `easy ipadapterApply` (Easy-Use) | 2 workflows | ✅ Applied |
| `IPAdapterModelLoader` | `easy ipadapterApply` (Easy-Use) | 2 workflows | ✅ Applied |
| `TeaCache` (standalone plugin) | `FluxKVCache` (native, Easy-Use) + `TorchCompileModel` (native) | 1 workflow (flux-hyper-4step) | ✅ Applied + plugin removed |

**Backup:** `proxy/workflows_backup/` contains all 39 original workflow JSONs.

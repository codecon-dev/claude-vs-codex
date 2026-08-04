# ComfyUI Workflow Auditing (Jun 2026)

> JSON workflow validation, link consistency, parameter cross-reference.
> Compiled during session 2026-06-14 — Gustavo Michels de Camargo.

## Link Consistency Audit

**Critical bug pattern:** When generating ComfyUI workflow JSON programmatically, `last_link_id` and node output `links` arrays must be consistent with the root `links` array.

### The Bug

```python
# WRONG — link IDs are ad-hoc, don't match array positions
nodes = [{"outputs": [{"links": [1, 9, 14]}]}]  # refs IDs 1, 9, 14
links = [[...], [...], [...]]  # only 3 entries (positions 0-2)
wf["last_link_id"] = 22  # arbitrarily set, doesn't match
```

**Symptoms in ComfyUI:** Nodes show broken connections, missing wires, or fail to load.

### The Fix

Use a `connect()` function that auto-assigns sequential link IDs and updates both ends:

```python
links = []  # dense array, link_id = position in array

def connect(nodes, links, src_id, src_slot, dst_id, dst_slot, dtype):
    link_id = len(links)
    links.append([src_id, src_slot, dst_id, dst_slot, dtype])
    nodes_by_id[src_id]["outputs"][src_slot]["links"].append(link_id)
    nodes_by_id[dst_id]["inputs"][dst_slot]["link"] = link_id
    return link_id

# After all connections:
wf["last_link_id"] = len(links) - 1
```

### Audit Script

```python
def verify_wf(nodes, links):
    """Check all links are bidirectionally consistent."""
    nodes_by_id = {n["id"]: n for n in nodes}
    for i, link in enumerate(links):
        if link is None: continue
        src_n, src_s, dst_n, dst_s, dtype = link
        src = nodes_by_id[src_n]
        dst = nodes_by_id[dst_n]
        # Source output must list this link
        assert i in src["outputs"][src_s]["links"], f"L{i}: src missing"
        # Destination input must reference this link
        assert dst["inputs"][dst_s]["link"] == i, f"L{i}: dst mismatch"
```

## Parameter Value Audit

Cross-reference widget values against node source code to verify ranges.

### ImageBlend
- `blend_factor`: [0.0, 1.0]
- `blend_mode`: `normal`, `multiply`, `screen`, `overlay`, `soft_light`, `difference`
- **Grain extraction uses `difference` mode** — computes `|A - B|` (absolute difference). This is an approximation; true signed subtraction isn't available as a built-in ComfyUI node.

### CannyEdgePreprocessor
- `low_threshold`: [1, 255], must be < `high_threshold`
- `high_threshold`: [1, 255]
- Typical values: (60,180) normal, (80,200) for scratch-heavy photos

### GaussianBlur
- `radius`: any positive float. Typical 2-3 for grain extraction.
- `sigma`: typically set equal to radius or higher

### DeOldifyColorize (source: `deoldify_node.py:335-351`)
- `model_type`: `["stable", "video"]` — **Artistic model NOT selectable** in ComfyUI node
- `render_factor`: INT [8, 45], default 35. Lower = more conservative colors
- `post_process`: BOOLEAN, default True
- `saturation`: FLOAT [0.0, 4.0], default 0.75. 0.60 = subtle, 1.0 = standard
- `device`: `["cuda", "cpu"]`

### ImageCompositeMasked
- `destination`: base layer (kept where mask=0)
- `source`: overlay layer (used where mask=1)
- `mask`: MASK tensor, 0=keep destination, 1=use source
- `x`, `y`: integer offsets (almost always 0,0)

### Stage1SMask (custom node, added 2026-06-14)
- Outputs: `(IMAGE, MASK)` — restored image + scratch detection mask
- Mask: BHW float32 [0,1], where 1=scratch/damage
- Usage with ImageCompositeMasked: restore ONLY damaged pixels

## Node Existence Audit

Verify that all `type` values in a workflow JSON correspond to real ComfyUI nodes.
Use `curl -s http://localhost:8188/object_info` to get the live node registry.

**Cross-reference command:**
```bash
curl -s http://localhost:8188/object_info | python3 -c \
  "import json,sys; d=json.load(sys.stdin); print('\n'.join(sorted(d.keys())))"
```

Built-in nodes present in v0.24.0:
- LoadImage, PreviewImage, SaveImage, ImageBlend, ImageBlur, ImageCompositeMasked
- RemoveBackground, BriaRemoveImageBackground
- KSampler, VAEDecode, VAEEncode, VAELoader, CLIPTextEncode
- CheckpointLoaderSimple, UNETLoader, UpscaleModelLoader, ImageUpscaleWithModel

## v0.24.0 Node Migration Table

Nodes renamed or removed between older ComfyUI and v0.24.0:

| Old Node (Pre-v0.24.0) | Status | Replacement / Fix |
|-------------------------|--------|-------------------|
| `GaussianBlur` | ❌ Renamed | `ImageBlur` — parameters: blur_radius (1-31), sigma (0.1-10.0) |
| `FaceRestoreCFWithModel` | ⚠️ Needs dep | From `facerestore_cf` — requires `dill` in venv. Also: new `GFPGAN` alternative. |
| `BiRefNet_RemoveBackground` | ❌ Removed | `RemoveBackground` (built-in, requires BACKGROUND_REMOVAL model loaded via LoadBackgroundRemovalModel) or `BriaRemoveImageBackground` |
| `IPAdapterApply` | ⚠️ Alt available | `easy ipadapterApply` from ComfyUI-Easy-Use (same functionality, different input names) |
| `IPAdapterModelLoader` | ⚠️ Alt available | `easy ipadapterApply` — Easy-Use nodes self-load the model |

## ComfyUI Log Diagnostics

Custom nodes that fail to import are silently skipped. Check logs:

```bash
docker logs <container> 2>&1 | grep "IMPORT FAILED"
```

Common causes:
- Missing Python deps: `No module named 'blend_modes'`, `'dlib'`, `'gguf'`
- Fix: install deps in `/comfy/mnt/venv/bin/pip install <package>`
- After installing deps: `docker exec <container> supervisorctl restart comfyui`

## Structural Link Graph Audit (2026-06-14)

Beyond individual node validation, audit the entire link graph for topological integrity.

### Orphan Node Detection

```python
def audit_orphans(nodes, links):
    """Detect nodes with no incoming/outgoing connections."""
    f = 6 if links and len(links[0]) == 6 else 5

    has_in = set()
    has_out = set()
    for li in links:
        has_out.add(li[0])
        has_in.add(li[3] if f == 6 else li[2])

    issues = []
    for n in nodes:
        nid, nt = n['id'], n['type']
        if nt == 'LoadImage' and nid not in has_out:
            issues.append(f"LoadImage [{nid}] no outgoing links")
        elif nt == 'PreviewImage' and nid not in has_in:
            issues.append(f"PreviewImage [{nid}] no incoming links")
        elif nt not in ('FaceRestoreModelLoader', 'UpscaleModelLoader', 'VAELoader',
                        'UnetLoaderGGUF', 'DualCLIPLoaderGGUF',
                        'CLIPVisionLoader', 'ControlNetLoader'):
            # CannyEdgePreprocessor can be source-only
            if nt != 'CannyEdgePreprocessor' and nid not in has_in:
                issues.append(f"No-input orphan: [{nid}] {nt}")
            if nid not in has_out:
                issues.append(f"No-output orphan: [{nid}] {nt}")
    return issues
```

**Key exceptions:** `CannyEdgePreprocessor` can legitimately be source-only (fed by LoadImage output). Loader nodes (`FaceRestoreModelLoader`, `UpscaleModelLoader`, `VAELoader`, `UnetLoaderGGUF`, `DualCLIPLoaderGGUF`) are always source-only by design.

### Link Count Sanity

Expected link count ≥ (node count − 1). If links < nodes − 1, the graph is under-connected — some nodes are stranded.

### Duplicate Node Detection

Count nodes by type. Common anti-patterns:
- >2 `ImageSharpen` nodes: remove redundant ones, keep pre-upscale + post-upscale
- >1 `FaceRestoreModelLoader`: only one needed
- >1 `UpscaleModelLoader`: only one needed

### Face Restore Integrity

For all `FaceRestoreCFWithModel` nodes:
1. Must have matching `FaceRestoreModelLoader` connected via MODEL link
2. Must have at least one IMAGE input from the pipeline
3. Output being orphaned is ACCEPTABLE — face restore runs as parallel branch, user views output separately

## Model Name Validation (2026-06-14)

**Critical bug pattern:** Workflow JSON references a model filename that doesn't exist on disk.

**Real case:** 18 workflows referenced `RealESRGAN_x4plus.pth` but the installed file was `RealESRGAN_x4.pth`. This caused silent failure — ComfyUI loaded the workflow but the upscale node produced garbage output.

**Validation script:**
```bash
# Check all upscale model references in workflows
for f in photo-*.json; do
  ref=$(cat "$f" | python3 -c "import json,sys; d=json.load(sys.stdin);
    n=[n for n in d['nodes'] if n['type']=='UpscaleModelLoader'];
    print(n[0]['widgets_values'][0] if n else 'N/A')" 2>/dev/null)
  exists=$(ls comfyui-basedir/models/upscale_models/"$ref" 2>/dev/null && echo YES || echo NO)
  echo "$f: $ref → exists=$exists"
done
```

## Pipeline Order Validation (SOTA 2026)

Optimal restoration pipeline order based on literature:

```
LoadImage → Stage1(S) → ColorBalance → Levels → Denoise → Sharpen
    → [DeOldify] → [FaceRestore] → [EdgeOverlay] → [BgInpaint]
    → IterativeUpscale(4×,3pass) → PostSharpen → Preview
```

**Principles (literature-validated):**
1. **Scratch removal FIRST** — Stage1 before any color/contrast work (Wan et al. CVPR 2020)
2. **Color correction BEFORE denoise** — denoising on color-corrected image preserves intent
3. **Denoise BEFORE sharpen** — sharpening noise amplifies artifacts (BOA-Restormer, Agnihotri 2024)
4. **Edge overlay AFTER colorization** — structure-color decoupling (ColorFLUX, Li et al. 2026)
5. **Upscale LAST** — all corrections at native resolution, then scale
6. **Post-upscale sharpen** — compensates tile seam softness from iterative upscale

## 4K Upscale Pipeline (2026-06-14)

**Canonical 4K upscale chain:**
```
RestoredImage → UpscaleModelLoader(RealESRGAN_x4.pth)
    → IterativeImageUpscale(4×, steps=3, geometric, vae_compression=8)
    → ImageSharpen(r=0.5, σ=0.8) → PreviewImage
```

**Key decisions:**
- `IterativeImageUpscale` over `ImageUpscaleWithModel`: multi-pass geometric is smoother than single-pass for large factors
- `steps=3` over `steps=2`: 3 geometric passes produce smoother results at 4×
- Post-sharpen compensates for subtle softness at tile boundaries
- `RealESRGAN_x4.pth` is the installed model (NOT `RealESRGAN_x4plus.pth` — doesn't exist)
- `RealESRGAN_x2plus.pth` available as alternative for 2× intermediate passes

## Checklist-to-Node Mapping

### B&W Photo Quality (6-point)
| # | Criterion | Node(s) | Widgets |
|---|-----------|---------|---------|
| 1 | Scratch/stain removal | `Stage1`, `Stage1S`, `Stage1SMask` | — |
| 2 | Sharpness/detail | `ImageSharpen`, `CannyEdgePreprocessor`+`ImageBlend`(overlay) | sharpen: r=1.5,σ=1.2; edge: overlay 15% |
| 3 | B&W contrast/tone | `ImageBlend`(normal), `LayerColor: AutoAdjust` | blend: factor 0.85-0.92; auto: strength=25 |
| 4 | Blur reduction | `Stage1`, `KSampler`, `ImageSharpen` | — |
| 5 | Background reconstruction | `InpaintModelConditioning`+`KSampler`, `ImageCompositeMasked` | FLUX inpaint: denoise 0.4-0.6 |
| 6 | High-res print | `IterativeImageUpscale`(4×,3pass) + `ImageSharpen`(post) | steps=3, geometric |

### Color Photo Quality (11-point)
| # | Criterion | Node(s) | Widgets |
|---|-----------|---------|---------|
| 1 | Scratch/stain removal | `Stage1`, `Stage1S`, `Stage1SMask` | — |
| 2 | Red/yellow fading fix | `LayerColor: ColorBalance` | master: -15M, +5Y, +20B |
| 3 | Contrast/illumination | `Image Levels Adjustment` | black=0, white=1.0, gamma=0.5 |
| 4 | Noise/grain reduction | `ImageBlur` | r=2, σ=0.8 (bilateral-like, grain-aware per FGA-NN) |
| 5 | Sharpness | `ImageSharpen` | r=1.5, σ=1.2 |
| 6 | Face detail recovery | `FaceRestoreModelLoader` + `FaceRestoreCFWithModel` | face_size=512 |
| 7 | Clothes/scene definition | `Image Lucy Sharpen` + `CannyEdgePreprocessor`+`ImageBlend` | lucy: iter=50,k=2; edge: overlay 15% |
| 8 | High-res print | `IterativeImageUpscale`(4×,3pass) + `ImageSharpen`(post) | steps=3, geometric |
| 9 | Damage reconstruction | `InpaintModelConditioning`+`KSampler` | FLUX inpaint Heavy branch |
| 10 | Soft focus fix | `Image Lucy Sharpen` | iter=30, kernel=3 (Richardson-Lucy deconv) |
| 11 | Natural skin tones | `LayerColor: AutoAdjust` | strength=0.3, subtle auto balance |

## See Also
- `comfyui-photo-restoration-landscape.md` — node documentation, workflow catalog, SOTA papers
- `comfyui-docker-setup.md` — dependency installation in Docker venv

## ComfyUI v0.24.0 Migration — Node Renames

When migrating workflows from ComfyUI v0.2.x (ai-dock) or v0.18.x to v0.24.0 (mmartial),
these node types were renamed:

| Old Node | New Node (v0.24.0) | Notes |
|----------|-------------------|-------|
| `GaussianBlur` | `ImageBlur` | Mesmos parâmetros (`blur_radius`, `sigma`). Max radius: 31. |
| `BiRefNet_RemoveBackground` | `RemoveBackground` | Precisa de `bg_removal_model` input (via `LoadBackgroundRemovalModel`). ComfyUI pode auto-carregar modelo default. |
| `IPAdapterApply` | `easy ipadapterApply` | Easy-Use (yolain/ComfyUI-Easy-Use) precisa estar instalado. Combina model loading + application. |
| `IPAdapterModelLoader` | `easy ipadapterApply` | Mesmo nó do Easy-Use que acima — input vazio = modo loader, com inputs = modo applier. |

### Script de migração em lote

```python
import json, os

replacements = {
    "GaussianBlur": "ImageBlur",
    "BiRefNet_RemoveBackground": "RemoveBackground",
    "IPAdapterApply": "easy ipadapterApply",
    "IPAdapterModelLoader": "easy ipadapterApply",
}

for fname in os.listdir(wf_dir):
    if not fname.endswith('.json'): continue
    with open(fname) as fh:
        wf = json.load(fh)
    for node in wf.get('nodes', []):
        old = node.get('type', '')
        if old in replacements:
            node['type'] = replacements[old]
    with open(fname, 'w') as fh:
        json.dump(wf, fh, indent=2)
```

### Auditoria de workflow — checklist v0.24.0

Após migrar workflows, verificar:

- [ ] Todos os `type` de nós existem em `curl http://localhost:8188/object_info`
- [ ] `last_link_id` >= índice máximo não-None em links (ComfyUI tolera gaps)
- [ ] Nós com `IMPORT FAILED` nos logs: `docker logs <container> 2>&1 | grep "IMPORT FAILED"`
- [ ] Modelos referenciados existem no filesystem do basedir

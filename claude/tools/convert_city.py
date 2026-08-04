"""Converte o kit modular do Kenney num único GLB versionado (city_kit.glb).

Módulo IMPURO por natureza: opera sobre o estado global do Blender
(`bpy.data`/`bpy.ops`) e faz I/O. Roda fora do venv do projeto, no Python 3.11
exigido pelo bpy 4.5 (docs/decisions.md Q5):

    uv run --no-project --python 3.11 --with bpy==4.5.4 \
        python tools/convert_city.py \
        --kit "cidade/Starter-Kit-City-Builder-<commit>" \
        --out assets/city_kit.glb

Pipeline (docs/decisions.md D15/Q24):
1. Importa cada um dos 15 GLB de `models/` e renomeia o objeto para o stem do
   arquivo (`road-straight.glb` -> nó `road-straight`). Os GLB do fonte
   referenciam `models/Textures/colormap.png` por URI externo — o import
   resolve o caminho relativo e o export re-embute.
2. Escala cada módulo UMA vez na conversão (regra Q3/D5): 1 tile do kit
   -> CITY_TILE_SIZE = 9.6 m (docs/decisions.md Q25; espelhado em
   `src/gta_base/config.py`).
3. Deduplica os materiais dos 15 imports num único `colormap` (§2.2: o kit
   inteiro usa um material) e empacota a imagem.
4. Exporta um único GLB Y-up com cada módulo como nó nomeado e textura
   embutida. Sem animações, sem skins (restrição 6 da CITY-1).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# 1 tile do kit em metros (docs/decisions.md Q25; = config.CITY_TILE_SIZE).
TILE_SIZE = 9.6


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)


def apply_transforms(obj: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def bounds(obj: bpy.types.Object) -> tuple[Vector, Vector]:
    lo = Vector((float("inf"),) * 3)
    hi = Vector((float("-inf"),) * 3)
    for vertex in obj.data.vertices:
        world = obj.matrix_world @ vertex.co
        lo = Vector(map(min, lo, world))
        hi = Vector(map(max, hi, world))
    return lo, hi


def import_module(glb: Path) -> bpy.types.Object:
    """Importa um GLB do kit e devolve a malha renomeada para o stem."""
    before = {o.name for o in bpy.data.objects}
    bpy.ops.import_scene.gltf(filepath=str(glb))
    added = [o for o in bpy.data.objects if o.name not in before]
    meshes = [o for o in added if o.type == "MESH"]
    if len(meshes) != 1:
        raise RuntimeError(f"{glb.name}: esperava 1 malha, encontrei {len(meshes)}")
    # Nós extras (empties de agrupamento) não entram no GLB final.
    for extra in added:
        if extra is not meshes[0]:
            bpy.data.objects.remove(extra, do_unlink=True)
    obj = meshes[0]
    obj.parent = None
    obj.name = glb.stem
    obj.data.name = glb.stem
    apply_transforms(obj)
    obj.matrix_world = Matrix.Scale(TILE_SIZE, 4) @ obj.matrix_world
    apply_transforms(obj)
    return obj


def dedupe_materials(objects: list[bpy.types.Object]) -> None:
    """Um material para a cidade inteira (§2.2): o 1º import é o canônico."""
    canonical: bpy.types.Material | None = None
    for obj in objects:
        for slot in obj.material_slots:
            if canonical is None:
                canonical = slot.material
            slot.material = canonical
    if canonical is None:
        raise RuntimeError("nenhum material encontrado nos módulos")
    canonical.name = "colormap"
    for material in list(bpy.data.materials):
        if material is not canonical:
            bpy.data.materials.remove(material)
    print(f"[material] canônico: {canonical.name}")


def pack_images() -> None:
    for image in list(bpy.data.images):
        # `has_data` é falso para imagem em disco ainda não carregada; o
        # critério de lixo é dimensão nula (caso alpha_texture 0x0 do cop).
        if tuple(image.size) == (0, 0):
            bpy.data.images.remove(image)
            continue
        if image.packed_file is None:
            image.pack()
        print(f"[imagem] {image.name}: packed=True size={tuple(image.size)}")


def convert(kit: Path, out_path: Path) -> None:
    models = sorted((kit / "models").glob("*.glb"))
    if len(models) != 15:
        raise RuntimeError(f"esperava 15 GLB em {kit / 'models'}, achei {len(models)}")
    reset_scene()
    objects = [import_module(glb) for glb in models]
    dedupe_materials(objects)
    pack_images()

    for obj in objects:
        lo, hi = bounds(obj)
        print(
            f"[módulo] {obj.name}: footprint {hi.x - lo.x:.3f} x {hi.y - lo.y:.3f} m, "
            f"altura {hi.z - lo.z:.3f} m, base z={lo.z:.4f}"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        export_animations=False,
        export_skins=False,
        export_image_format="AUTO",
        export_yup=True,
    )
    print(f"[ok] exportado: {out_path} ({out_path.stat().st_size} bytes)")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    convert(args.kit.resolve(), args.out.resolve())
    return 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    raise SystemExit(main(argv))

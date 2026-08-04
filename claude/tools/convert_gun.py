"""Converte a Colt 1911 (arma/psx-old-colt-1911) em GLB em tamanho real.

Módulo IMPURO por natureza: opera sobre o estado global do Blender
(`bpy.data`/`bpy.ops`) e faz I/O. Roda fora do venv do projeto, no Python 3.11
exigido pelo bpy 4.5 (docs/decisions.md Q5):

    uv run --no-project --python 3.11 --with bpy==4.5.4 \
        python tools/convert_gun.py \
        --arma "arma/psx-old-colt-1911/source/PSX_Old_Colt1911.glb" \
        --out assets/colt1911.glb

Pipeline (docs/decisions.md D9 e prompt3.md §2.1):
1. Importa o GLB fonte. O importador converte Y-up -> Z-up do Blender
   (+Z glTF vira -Y) e o export com `export_yup=True` desfaz — a boca, que já
   aponta para +Z no fonte, é preservada sem rotação.
2. Escala uniforme para o comprimento real de uma 1911 Government (0,216 m;
   o fonte mede 0,3702 m, fator ~0,583).
3. Translada a origem para o centro do cabo — medido como o centroide dos
   vértices da região traseira-baixa (atrás do gatilho e abaixo da linha do
   cano), que no fonte desce até 0,17 m abaixo do ferrolho.
4. Renomeia o nó para `colt1911`, empacota a textura e exporta GLB Y-up.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Comprimento real de uma 1911 Government: 216 mm (docs/decisions.md, fontes
# do prompt3.md §10: Wikipedia en/de convergem em 210-219 mm).
TARGET_LENGTH = 0.216
NODE_NAME = "colt1911"


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)


def mesh_objects() -> list[bpy.types.Object]:
    return [o for o in bpy.data.objects if o.type == "MESH"]


def the_gun() -> bpy.types.Object:
    meshes = mesh_objects()
    if len(meshes) != 1:
        raise RuntimeError(f"esperava 1 malha no GLB fonte, encontrei {len(meshes)}")
    return meshes[0]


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


def normalize_scale(obj: bpy.types.Object) -> None:
    """Escala uniforme: comprimento (eixo -Y/+Y do Blender = Z do glTF) real."""
    lo, hi = bounds(obj)
    length = hi.y - lo.y
    factor = TARGET_LENGTH / length
    obj.matrix_world = Matrix.Scale(factor, 4) @ obj.matrix_world
    apply_transforms(obj)
    print(f"[escala] fator={factor:.4f} (comprimento {length:.4f} -> {TARGET_LENGTH})")


def move_origin_to_grip(obj: bpy.types.Object) -> None:
    """Origem no centro do cabo: centroide da região traseira-baixa.

    No espaço do Blender pós-import, a boca aponta para -Y; o cabo fica em
    y > 0 (traseira) e z abaixo da linha do cano. Medido no fonte (§2.1): a
    faixa do cano ocupa z(glTF y) em [-0,011, +0,061]; o cabo desce até -0,173.
    O corte inferior usa a metade de baixo do bounding box.
    """
    lo, hi = bounds(obj)
    z_mid = (lo.z + hi.z) / 2.0
    grip = [
        obj.matrix_world @ v.co
        for v in obj.data.vertices
        if (obj.matrix_world @ v.co).y > 0.0 and (obj.matrix_world @ v.co).z < z_mid
    ]
    if not grip:
        raise RuntimeError("nenhum vértice na região esperada do cabo (y>0, z baixo)")
    center = sum(grip, Vector()) / len(grip)
    obj.matrix_world = Matrix.Translation(-center) @ obj.matrix_world
    apply_transforms(obj)
    print(
        f"[origem] cabo com {len(grip)} vértices; centroide era "
        f"({center.x:.4f},{center.y:.4f},{center.z:.4f})"
    )


def pack_images() -> None:
    for image in bpy.data.images:
        if image.packed_file is None and image.has_data:
            image.pack()
        packed = image.packed_file is not None
        print(f"[imagem] {image.name}: packed={packed} size={tuple(image.size)}")


def convert(source: Path, out_path: Path) -> None:
    reset_scene()
    if not source.exists():
        raise FileNotFoundError(source)
    bpy.ops.import_scene.gltf(filepath=str(source))
    gun = the_gun()
    apply_transforms(gun)

    normalize_scale(gun)
    move_origin_to_grip(gun)
    gun.name = NODE_NAME

    lo, hi = bounds(gun)
    print(f"[bbox] min=({lo.x:.4f},{lo.y:.4f},{lo.z:.4f})")
    print(f"[bbox] max=({hi.x:.4f},{hi.y:.4f},{hi.z:.4f})")

    pack_images()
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
    parser.add_argument("--arma", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    convert(args.arma.resolve(), args.out.resolve())
    return 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    raise SystemExit(main(argv))

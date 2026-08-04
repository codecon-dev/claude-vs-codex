"""Converte o carro (carro/generic-car) em um único GLB com rodas separadas.

Módulo IMPURO por natureza: opera sobre o estado global do Blender
(`bpy.data`/`bpy.ops`) e faz I/O. Roda fora do venv do projeto, no Python 3.11
exigido pelo bpy 4.5 (docs/decisions.md Q5):

    uv run --no-project --python 3.11 --with bpy==4.5.4 \
        python tools/convert_car.py \
        --carro "carro/generic-car/source/02_ Car" \
        --out assets/generic_car.glb

Pipeline (ver docs/decisions.md D5, Q3 e prompt2.md §2.1):
1. Importa `Car.fbx`; se a estrutura de objetos não sobreviver (marcadores de
   frente/trás ou o objeto de rodas ausentes), cai para `Car.obj`.
2. Normaliza no espaço do Blender (Z-up): rotaciona para a frente apontar para
   -Y (que o exportador glTF Y-up transforma em +Z), reescala para o
   comprimento medido no OBJ (4,509 m) e assenta a base em z=0, centrada.
3. Divide o objeto único de rodas em 4 por quadrante (frente/trás x
   esquerda/direita) — separar por "loose parts" produziria ~7.700 pedaços —
   e coloca a origem de cada roda no centro do seu bounding box.
4. Junta o restante num único objeto `body` com origem no origin do mundo.
5. Garante o albedo no material `Car`, empacota imagens e exporta GLB Y-up.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Dimensões medidas no Car.obj em 2026-07-23 (prompt2.md §2.1) — ground truth.
TARGET_LENGTH = 4.509  # eixo longitudinal, metros
FRONT_MARKER = "front_la"  # faróis dianteiros
REAR_MARKER = "rear_lan"  # lanternas traseiras
WHEEL_MARKER = "wheel"
ALBEDO_BASENAME = "Car_albedo.jpg"


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)


def mesh_objects() -> list[bpy.types.Object]:
    return [o for o in bpy.data.objects if o.type == "MESH"]


def find_by_marker(marker: str) -> list[bpy.types.Object]:
    return [o for o in mesh_objects() if marker.lower() in o.name.lower()]


def import_car(car_dir: Path) -> str:
    """Importa FBX; se a estrutura não sobreviver, recomeça com o OBJ."""
    fbx = car_dir / "Car.fbx"
    obj = car_dir / "Car.obj"
    if fbx.exists():
        bpy.ops.import_scene.fbx(filepath=str(fbx))
        if _structure_ok():
            return f"fbx ({fbx.name})"
        print("[aviso] FBX importado sem a estrutura esperada; caindo para OBJ")
        reset_scene()
    if not obj.exists():
        raise FileNotFoundError(obj)
    bpy.ops.wm.obj_import(filepath=str(obj))
    if not _structure_ok():
        raise RuntimeError("nem FBX nem OBJ preservaram os objetos esperados")
    return f"obj ({obj.name})"


def _structure_ok() -> bool:
    return bool(
        find_by_marker(FRONT_MARKER)
        and find_by_marker(REAR_MARKER)
        and find_by_marker(WHEEL_MARKER)
    )


def select_only(objects: list[bpy.types.Object]) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    if objects:
        bpy.context.view_layer.objects.active = objects[0]


def apply_all_transforms() -> None:
    select_only(mesh_objects())
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def world_bounds(
    objects: list[bpy.types.Object],
) -> tuple[Vector, Vector]:
    lo = Vector((math.inf, math.inf, math.inf))
    hi = Vector((-math.inf, -math.inf, -math.inf))
    for obj in objects:
        matrix = obj.matrix_world
        for vertex in obj.data.vertices:
            world = matrix @ vertex.co
            lo = Vector(map(min, lo, world))
            hi = Vector(map(max, hi, world))
    return lo, hi


def centroid(objects: list[bpy.types.Object]) -> Vector:
    lo, hi = world_bounds(objects)
    return (lo + hi) / 2.0


def transform_scene(matrix: Matrix) -> None:
    for obj in mesh_objects():
        obj.matrix_world = matrix @ obj.matrix_world
    apply_all_transforms()


def normalize_orientation() -> None:
    """Frente (faróis - lanternas) passa a apontar para -Y do Blender."""
    front = centroid(find_by_marker(FRONT_MARKER))
    rear = centroid(find_by_marker(REAR_MARKER))
    direction = front - rear
    current = math.atan2(direction.y, direction.x)
    target = -math.pi / 2.0  # -Y
    transform_scene(Matrix.Rotation(target - current, 4, "Z"))


def normalize_scale_and_origin() -> None:
    lo, hi = world_bounds(mesh_objects())
    length = hi.y - lo.y  # eixo longitudinal após a rotação
    factor = TARGET_LENGTH / length
    transform_scene(Matrix.Scale(factor, 4))
    lo, hi = world_bounds(mesh_objects())
    center = (lo + hi) / 2.0
    transform_scene(Matrix.Translation((-center.x, -center.y, -lo.z)))


def split_wheels() -> list[bpy.types.Object]:
    """Divide o objeto único de rodas em 4 por quadrante (frente=-Y, esq=+X)."""
    wheels = find_by_marker(WHEEL_MARKER)
    if len(wheels) != 1:
        raise RuntimeError(f"esperava 1 objeto de rodas, encontrei {len(wheels)}")
    wheel = wheels[0]
    lo, hi = world_bounds([wheel])
    y_mid = (lo.y + hi.y) / 2.0
    x_mid = (lo.x + hi.x) / 2.0

    for front, left in ((True, True), (True, False), (False, True)):
        _separate_quadrant(wheel, y_mid, x_mid, front=front, left=left)

    parts = find_by_marker(WHEEL_MARKER)
    if len(parts) != 4:
        raise RuntimeError(f"esperava 4 rodas após a separação, obtive {len(parts)}")
    for part in parts:
        select_only([part])
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        origin = part.matrix_world.translation
        part.name = (
            "wheel_"
            + ("f" if origin.y < y_mid else "r")
            + ("l" if origin.x > x_mid else "r")
        )
    return find_by_marker(WHEEL_MARKER)


def _separate_quadrant(
    wheel: bpy.types.Object, y_mid: float, x_mid: float, *, front: bool, left: bool
) -> None:
    select_only([wheel])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="VERT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for vertex in wheel.data.vertices:
        world = wheel.matrix_world @ vertex.co
        in_front = world.y < y_mid
        on_left = world.x > x_mid
        vertex.select = in_front == front and on_left == left
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")


def join_body(wheels: list[bpy.types.Object]) -> bpy.types.Object:
    others = [o for o in mesh_objects() if o not in wheels]
    biggest = max(others, key=lambda o: len(o.data.vertices))
    select_only(others)
    bpy.context.view_layer.objects.active = biggest
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = "body"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    select_only([body])
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return body


def ensure_car_albedo(car_dir: Path) -> None:
    """O MTL/FBX referencia `Textures\\...` (separador Windows); garante a
    imagem de albedo ligada ao Base Color do material `Car`."""
    material = next(
        (m for m in bpy.data.materials if m.name.lower().startswith("car")), None
    )
    if material is None or not material.use_nodes:
        print("[aviso] material 'Car' não encontrado; seguindo sem albedo")
        return
    nodes = material.node_tree.nodes
    principled = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    base_color = principled.inputs["Base Color"]
    for link in base_color.links:
        node = link.from_node
        if node.type == "TEX_IMAGE" and node.image is not None and node.image.has_data:
            return  # já resolvido pelo importador
    path = car_dir / "Textures" / ALBEDO_BASENAME
    if not path.exists():
        print(f"[aviso] {path} ausente; material 'Car' fica com cor chapada")
        return
    image = bpy.data.images.load(str(path))
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    material.node_tree.links.new(texture.outputs["Color"], base_color)
    print(f"[albedo] ligado manualmente: {path.name}")


GLASS_MATERIALS = ("glass", "cristal")
GLASS_ALPHA = 0.45


def make_glass_translucent() -> None:
    """Vidros saem com alphaMode BLEND para o motorista ficar visível."""
    for material in bpy.data.materials:
        if not material.name.lower().startswith(GLASS_MATERIALS):
            continue
        material.blend_method = "BLEND"
        if material.use_nodes:
            principled = next(
                n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"
            )
            principled.inputs["Alpha"].default_value = GLASS_ALPHA
        print(f"[vidro] {material.name}: alpha={GLASS_ALPHA}")


def pack_images() -> None:
    for image in bpy.data.images:
        if image.packed_file is None and image.has_data:
            image.pack()
        packed = image.packed_file is not None
        print(f"[imagem] {image.name}: packed={packed} size={tuple(image.size)}")


def convert(car_dir: Path, out_path: Path) -> None:
    reset_scene()
    source = import_car(car_dir)
    print(f"[fonte] {source}: {len(mesh_objects())} objetos")

    apply_all_transforms()
    normalize_orientation()
    normalize_scale_and_origin()
    wheels = split_wheels()
    for wheel in wheels:
        o = wheel.matrix_world.translation
        print(f"[roda] {wheel.name}: origem=({o.x:.3f},{o.y:.3f},{o.z:.3f})")
    join_body(wheels)

    ensure_car_albedo(car_dir)
    make_glass_translucent()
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
    parser.add_argument("--carro", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    convert(args.carro.resolve(), args.out.resolve())
    return 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    raise SystemExit(main(argv))

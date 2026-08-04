"""Converte os FBX do personagem em um único GLB com clipes nomeados.

Módulo IMPURO por natureza: opera inteiramente sobre o estado global do Blender
(`bpy.data`/`bpy.ops`) e faz I/O de arquivos. Roda fora do venv do projeto,
no Python 3.11 exigido pelo bpy 4.5:

    uv run --no-project --python 3.11 --with bpy==4.5.4 \
        python tools/convert_assets.py \
        --personagem "drive-download-20260723T220246Z-1-001/personagem" \
        --out assets/ryan_gomes.glb

Pipeline (ver docs/pipeline-assets.md):
1. Importa a malha base `ryan gomes.fbx` (skin + esqueleto, sem animação).
2. Para cada FBX de animação: importa, captura a action, renomeia para o nome
   do clipe, empilha como NLA track no armature base e DELETA a malha duplicada.
3. Empacota a textura embutida e exporta um único GLB (NLA tracks viram
   animações nomeadas; ver docs/decisions.md Q5 e Q3).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy

BASE_MESH_STEM = "ryan gomes"


def clip_name(stem: str) -> str:
    """'Entering Car' -> 'entering_car'."""
    return stem.strip().lower().replace(" ", "_")


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_fbx(path: Path) -> tuple[list[bpy.types.Object], list[bpy.types.Action]]:
    """Importa um FBX e retorna (objetos novos, actions novas)."""
    objects_before = set(bpy.data.objects)
    actions_before = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=str(path))
    new_objects = [o for o in bpy.data.objects if o not in objects_before]
    new_actions = [a for a in bpy.data.actions if a not in actions_before]
    return new_objects, new_actions


def find_armature(objects: list[bpy.types.Object]) -> bpy.types.Object:
    armatures = [o for o in objects if o.type == "ARMATURE"]
    if len(armatures) != 1:
        raise RuntimeError(f"Esperava 1 armature, encontrei {len(armatures)}")
    return armatures[0]


def pick_action(actions: list[bpy.types.Action], source: Path) -> bpy.types.Action:
    """Cada FBX do Mixamo traz 1 AnimationStack; se vier mais, fica a mais rica."""
    if not actions:
        raise RuntimeError(f"{source.name}: nenhuma action importada")
    return max(actions, key=lambda a: len(a.fcurves))


def remove_objects(objects: list[bpy.types.Object]) -> None:
    for obj in objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    # Remove malhas/materiais/imagens duplicados que ficaram órfãos.
    bpy.data.orphans_purge(do_recursive=True)


def stash_clip(armature: bpy.types.Object, action: bpy.types.Action, name: str) -> None:
    action.name = name
    action.use_fake_user = True
    if armature.animation_data is None:
        armature.animation_data_create()
    track = armature.animation_data.nla_tracks.new()
    track.name = name
    start = int(action.frame_range[0])
    track.strips.new(name, start, action)
    track.mute = True  # trilhas não devem tocar umas sobre as outras no export


def pack_images() -> None:
    for image in bpy.data.images:
        if image.packed_file is None and image.has_data:
            image.pack()


def report_images() -> None:
    for image in bpy.data.images:
        packed = image.packed_file is not None
        print(f"[imagem] {image.name}: packed={packed} size={tuple(image.size)}")


def convert(personagem_dir: Path, out_path: Path) -> None:
    base_fbx = personagem_dir / f"{BASE_MESH_STEM}.fbx"
    if not base_fbx.exists():
        raise FileNotFoundError(base_fbx)
    animation_fbxs = sorted(
        p for p in personagem_dir.glob("*.fbx") if p.stem != BASE_MESH_STEM
    )
    if not animation_fbxs:
        raise RuntimeError(f"Nenhum FBX de animação em {personagem_dir}")

    reset_scene()
    base_objects, _ = import_fbx(base_fbx)
    base_armature = find_armature(base_objects)
    print(f"[base] {base_fbx.name}: {len(base_objects)} objetos")

    for fbx in animation_fbxs:
        new_objects, new_actions = import_fbx(fbx)
        action = pick_action(new_actions, fbx)
        name = clip_name(fbx.stem)
        remove_objects(new_objects)
        stash_clip(base_armature, action, name)
        print(f"[clipe] {fbx.name} -> '{name}' ({len(action.fcurves)} fcurves)")

    pack_images()
    report_images()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        export_animation_mode="NLA_TRACKS",
        export_animations=True,
        export_skins=True,
        export_image_format="AUTO",
        export_yup=True,
    )
    print(f"[ok] exportado: {out_path} ({out_path.stat().st_size} bytes)")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--personagem", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    convert(args.personagem.resolve(), args.out.resolve())
    return 0


if __name__ == "__main__":
    # bpy consome argv próprios; os nossos vêm depois de "--" quando presente.
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    raise SystemExit(main(argv))

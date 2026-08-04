"""Converte os cinco FBX do policial em um único GLB com clipes nomeados.

Módulo IMPURO por natureza: opera sobre o estado global do Blender
(`bpy.data`/`bpy.ops`) e faz I/O. Roda fora do venv do projeto, no Python 3.11
exigido pelo bpy 4.5 (docs/decisions.md Q5):

    uv run --no-project --python 3.11 --with bpy==4.5.4 \
        python tools/convert_cop.py \
        --cop "drive-download-20260723T220246Z-1-001/cop" \
        --out assets/cop.glb

Diferenças em relação a tools/convert_assets.py (decisions.md Q18; POL-1
proíbe alterar aquele script): não existe FBX de malha base sem animação —
`Walking.fbx` doa malha+skin (os cinco carregam malha idêntica) e a sua
action vira o clipe `walking`; cada FBX traz imagens duplicadas e uma
`alpha_texture` 0x0 sem dados, removidas antes do export.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy

DONOR_STEM = "Walking"


def clip_name(stem: str) -> str:
    """'Walking' -> 'walking'."""
    return stem.strip().lower().replace(" ", "_")


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_fbx(path: Path) -> tuple[list[bpy.types.Object], list[bpy.types.Action]]:
    objects_before = set(bpy.data.objects)
    actions_before = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=str(path))
    new_objects = [o for o in bpy.data.objects if o not in objects_before]
    new_actions = [a for a in bpy.data.actions if a not in actions_before]
    return new_objects, new_actions


def find_armature(objects: list[bpy.types.Object]) -> bpy.types.Object:
    armatures = [o for o in objects if o.type == "ARMATURE"]
    if len(armatures) != 1:
        raise RuntimeError(f"esperava 1 armature, encontrei {len(armatures)}")
    return armatures[0]


def pick_action(actions: list[bpy.types.Action], source: Path) -> bpy.types.Action:
    if not actions:
        raise RuntimeError(f"{source.name}: nenhuma action importada")
    return max(actions, key=lambda a: len(a.fcurves))


def remove_objects(objects: list[bpy.types.Object]) -> None:
    for obj in objects:
        bpy.data.objects.remove(obj, do_unlink=True)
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
    track.mute = True


def drop_dataless_images() -> None:
    """A `alpha_texture` dos FBX vem 0x0 e sem dados (prompt4.md §2.1) — some
    antes do export para não deixar textura fantasma no GLB."""
    for image in list(bpy.data.images):
        if not image.has_data:
            print(f"[imagem] removendo sem dados: {image.name}")
            bpy.data.images.remove(image)


def pack_images() -> None:
    for image in bpy.data.images:
        if image.packed_file is None and image.has_data:
            image.pack()
        packed = image.packed_file is not None
        print(f"[imagem] {image.name}: packed={packed} size={tuple(image.size)}")


def convert(cop_dir: Path, out_path: Path) -> None:
    donor_fbx = cop_dir / f"{DONOR_STEM}.fbx"
    if not donor_fbx.exists():
        raise FileNotFoundError(donor_fbx)
    animation_fbxs = sorted(p for p in cop_dir.glob("*.fbx") if p.stem != DONOR_STEM)
    if not animation_fbxs:
        raise RuntimeError(f"nenhum FBX de animação em {cop_dir}")

    reset_scene()
    donor_objects, donor_actions = import_fbx(donor_fbx)
    armature = find_armature(donor_objects)
    stash_clip(armature, pick_action(donor_actions, donor_fbx), clip_name(DONOR_STEM))
    if armature.animation_data is not None:
        armature.animation_data.action = None  # só as NLA tracks exportam
    print(f"[doador] {donor_fbx.name}: {len(donor_objects)} objetos")

    for fbx in animation_fbxs:
        new_objects, new_actions = import_fbx(fbx)
        action = pick_action(new_actions, fbx)
        name = clip_name(fbx.stem)
        remove_objects(new_objects)
        stash_clip(armature, action, name)
        print(f"[clipe] {fbx.name} -> '{name}' ({len(action.fcurves)} fcurves)")

    drop_dataless_images()
    pack_images()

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
    parser.add_argument("--cop", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    convert(args.cop.resolve(), args.out.resolve())
    return 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    raise SystemExit(main(argv))

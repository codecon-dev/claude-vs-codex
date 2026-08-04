"""Remoção do root motion embutido nos clipes (puro). Ver docs/decisions.md Q6.

Os clipes de locomoção do asset gravam a progressão do nó raiz na própria
animação (walking: 1.983 m por loop). A translação do personagem no mundo é
responsabilidade exclusiva de `core.state.update`; se a pose mantivesse o
root motion, o mesh andaria duas vezes e saltaria de volta ao fim de cada
loop. Aqui subtraímos apenas a progressão linear do nó raiz, preservando o
balanço lateral e vertical do ciclo de passada.
"""

from __future__ import annotations

from dataclasses import replace

from gta_base.animation.pose import LocalTransform, Pose
from gta_base.assets.loader import ClipData, NodeData
from gta_base.core.math3d import Vec3

_ZERO: Vec3 = (0.0, 0.0, 0.0)


def root_displacement(clip: ClipData, root: int) -> Vec3:
    """Deslocamento (último - primeiro keyframe) da translação do nó raiz."""
    channel = clip.channels.get((root, "translation"))
    if channel is None:
        return _ZERO
    first = channel.values[0]
    last = channel.values[-1]
    return (
        float(last[0] - first[0]),
        float(last[1] - first[1]),
        float(last[2] - first[2]),
    )


def remove_root_motion(
    pose: Pose, clip: ClipData, nodes: tuple[NodeData, ...], t: float
) -> Pose:
    """Subtrai a progressão linear dos nós raiz; demais nós ficam intactos."""
    if clip.duration <= 0.0:
        return pose
    fraction = (t % clip.duration) / clip.duration
    result: dict[int, LocalTransform] = dict(pose)
    for index, node in enumerate(nodes):
        if node.parent != -1:
            continue
        dx, dy, dz = root_displacement(clip, index)
        if dx == 0.0 and dy == 0.0 and dz == 0.0:
            continue
        transform = result[index]
        tx, ty, tz = transform.translation
        result[index] = replace(
            transform,
            translation=(
                tx - dx * fraction,
                ty - dy * fraction,
                tz - dz * fraction,
            ),
        )
    return result

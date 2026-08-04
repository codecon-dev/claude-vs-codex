"""Cross-fade entre dois clipes (puro). Ver docs/decisions.md Q4."""

from __future__ import annotations

from collections.abc import Mapping

from gta_base.animation.pose import LocalTransform, Pose
from gta_base.animation.rootmotion import remove_root_motion
from gta_base.animation.sampling import sample_clip
from gta_base.assets.loader import ClipData, NodeData
from gta_base.core.math3d import lerp_vec3, slerp
from gta_base.core.state import AnimationState


def blend_poses(a: Pose, b: Pose, alpha: float) -> Pose:
    """lerp para translação/escala, slerp para rotação, por nó."""
    return {
        index: LocalTransform(
            translation=lerp_vec3(a[index].translation, b[index].translation, alpha),
            rotation=slerp(a[index].rotation, b[index].rotation, alpha),
            scale=lerp_vec3(a[index].scale, b[index].scale, alpha),
        )
        for index in a
    }


def animation_pose(
    clips: Mapping[str, ClipData],
    nodes: tuple[NodeData, ...],
    animation: AnimationState,
) -> Pose:
    """Pose final do frame: clipe atual, com fade do anterior se em transição."""
    current = _clip_pose(clips[animation.current], nodes, animation.clip_time)
    alpha = animation.blend_alpha
    if animation.previous is None or alpha >= 1.0:
        return current
    previous = _clip_pose(
        clips[animation.previous], nodes, animation.previous_clip_time
    )
    return blend_poses(previous, current, alpha)


def _clip_pose(clip: ClipData, nodes: tuple[NodeData, ...], t: float) -> Pose:
    """Amostra o clipe e descarta o root motion embutido (decisions.md Q6)."""
    return remove_root_motion(sample_clip(clip, nodes, t), clip, nodes, t)

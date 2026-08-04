"""Animação esquelética — funções puras (amostragem, pose, blending)."""

from gta_base.animation.pose import (
    LocalTransform,
    Pose,
    global_transforms,
    joint_matrices,
    rest_pose,
)
from gta_base.animation.sampling import sample_clip

__all__ = [
    "LocalTransform",
    "Pose",
    "global_transforms",
    "joint_matrices",
    "rest_pose",
    "sample_clip",
]

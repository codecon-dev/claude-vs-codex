"""Camada de mira sobre a pose de locomoção (puro; decisions.md Q12).

Substitui a rotação local de `upper_arm_right` por uma pose de mira constante
(braço erguido para a frente), com slerp pela rampa `aim`; o recuo empurra da
mira para a pose de recuo. Corpo inferior e demais nós ficam intocados —
o equivalente enxuto do "layered blend per bone" da indústria.
"""

from __future__ import annotations

from gta_base.animation.pose import LocalTransform, Pose
from gta_base.config import GUN_AIM_ROTATION, GUN_RECOIL_ROTATION
from gta_base.core.math3d import slerp


def aim_overlay(pose: Pose, aim_node: int, aim: float, recoil: float) -> Pose:
    """Pose final do braço armado; com `aim == 0` devolve a pose intacta."""
    if aim <= 0.0:
        return pose
    base = pose[aim_node]
    rotation = slerp(base.rotation, GUN_AIM_ROTATION, aim)
    if recoil > 0.0:
        rotation = slerp(rotation, GUN_RECOIL_ROTATION, recoil)
    overlay = dict(pose)
    overlay[aim_node] = LocalTransform(base.translation, rotation, base.scale)
    return overlay

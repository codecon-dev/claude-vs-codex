"""Camada de mira (Q12): só o braço muda, e conforme as rampas."""

from __future__ import annotations

import numpy as np

from gta_base.animation.pose import LocalTransform
from gta_base.config import GUN_AIM_ROTATION, GUN_RECOIL_ROTATION
from gta_base.core.math3d import IDENTITY_QUAT
from gta_base.weapon.aim import aim_overlay

ARM = 1


def _pose() -> dict[int, LocalTransform]:
    return {
        0: LocalTransform((0.0, 0.0, 0.0), IDENTITY_QUAT, (1.0, 1.0, 1.0)),
        ARM: LocalTransform((0.1, 0.2, 0.3), IDENTITY_QUAT, (1.0, 1.0, 1.0)),
    }


def test_zero_aim_returns_pose_untouched() -> None:
    pose = _pose()
    assert aim_overlay(pose, ARM, 0.0, 0.0) is pose


def test_full_aim_replaces_arm_rotation() -> None:
    overlay = aim_overlay(_pose(), ARM, 1.0, 0.0)
    assert np.allclose(overlay[ARM].rotation, GUN_AIM_ROTATION, atol=1e-6)


def test_full_recoil_reaches_recoil_pose() -> None:
    overlay = aim_overlay(_pose(), ARM, 1.0, 1.0)
    assert np.allclose(overlay[ARM].rotation, GUN_RECOIL_ROTATION, atol=1e-6)


def test_other_nodes_and_trs_are_preserved() -> None:
    pose = _pose()
    overlay = aim_overlay(pose, ARM, 0.7, 0.3)
    assert overlay[0] == pose[0]
    assert overlay[ARM].translation == pose[ARM].translation
    assert overlay[ARM].scale == pose[ARM].scale
    assert not np.allclose(overlay[ARM].rotation, IDENTITY_QUAT, atol=1e-3)

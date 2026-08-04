"""Portão da fase 4: amostragem de keyframes vs matrizes esperadas."""

from __future__ import annotations

import math

import numpy as np

from gta_base.animation.pose import joint_matrices
from gta_base.animation.sampling import sample_clip
from gta_base.assets.loader import (
    ChannelData,
    ClipData,
    Interpolation,
    NodeData,
    SkinData,
)
from gta_base.core.math3d import IDENTITY_QUAT, ONE_SCALE, rotation_y, translation


def _quat_y(angle: float) -> tuple[float, float, float, float]:
    return (0.0, math.sin(angle / 2), 0.0, math.cos(angle / 2))


NODES = (
    NodeData("root", -1, (0.0, 0.0, 0.0), IDENTITY_QUAT, ONE_SCALE),
    NodeData("child", 0, (0.0, 1.0, 0.0), IDENTITY_QUAT, ONE_SCALE),
)
# Bind: root na identidade, child em T(0,1,0) -> inversas conhecidas.
SKIN = SkinData(
    joint_nodes=(0, 1),
    inverse_bind=np.stack(
        [np.eye(4, dtype=np.float32), translation((0.0, -1.0, 0.0)).astype(np.float32)]
    ),
)
# Root gira de 0 a 90 graus em Y ao longo de 2 segundos.
ROTATION_CHANNEL = ChannelData(
    times=np.array([0.0, 2.0], dtype=np.float32),
    values=np.array([_quat_y(0.0), _quat_y(math.pi / 2)], dtype=np.float32),
)
CLIP = ClipData(
    name="giro",
    duration=2.0,
    channels={(0, "rotation"): ROTATION_CHANNEL},
)


def test_sample_at_start_matches_bind_pose() -> None:
    pose = sample_clip(CLIP, NODES, 0.0)
    joints = joint_matrices(NODES, pose, SKIN)
    assert np.allclose(joints[0], np.eye(4), atol=1e-12)
    assert np.allclose(joints[1], np.eye(4), atol=1e-12)


def test_sample_midpoint_is_45_degrees() -> None:
    pose = sample_clip(CLIP, NODES, 1.0)
    joints = joint_matrices(NODES, pose, SKIN)
    expected_root = rotation_y(math.pi / 4)
    expected_child = (
        rotation_y(math.pi / 4) @ translation((0.0, 1.0, 0.0))
    ) @ translation((0.0, -1.0, 0.0))
    assert np.allclose(joints[0], expected_root, atol=1e-9)
    assert np.allclose(joints[1], expected_child, atol=1e-9)


def test_sample_end_is_90_degrees() -> None:
    pose = sample_clip(CLIP, NODES, 2.0, loop=False)
    joints = joint_matrices(NODES, pose, SKIN)
    assert np.allclose(joints[0], rotation_y(math.pi / 2), atol=1e-9)


def test_loop_wraps_time() -> None:
    pose_wrapped = sample_clip(CLIP, NODES, 3.0)  # 3.0 % 2.0 == 1.0
    pose_direct = sample_clip(CLIP, NODES, 1.0)
    assert pose_wrapped == pose_direct


def test_step_channel_holds_previous_keyframe() -> None:
    step_channel = ChannelData(
        times=np.array([0.0, 1.0], dtype=np.float32),
        values=np.array([[1.0, 1.0, 1.0], [2.0, 2.0, 2.0]], dtype=np.float32),
        interpolation=Interpolation.STEP,
    )
    clip = ClipData(name="degrau", duration=1.0, channels={(0, "scale"): step_channel})
    pose = sample_clip(clip, NODES, 0.9)
    assert pose[0].scale == (1.0, 1.0, 1.0)
    pose_end = sample_clip(clip, NODES, 1.0, loop=False)
    assert pose_end[0].scale == (2.0, 2.0, 2.0)


def test_time_clamps_outside_range_when_not_looping() -> None:
    pose = sample_clip(CLIP, NODES, 99.0, loop=False)
    joints = joint_matrices(NODES, pose, SKIN)
    assert np.allclose(joints[0], rotation_y(math.pi / 2), atol=1e-9)


def test_unanimated_node_keeps_rest_transform() -> None:
    pose = sample_clip(CLIP, NODES, 1.0)
    assert pose[1].translation == (0.0, 1.0, 0.0)
    assert pose[1].rotation == IDENTITY_QUAT

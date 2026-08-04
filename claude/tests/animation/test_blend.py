"""Cross-fade entre clipes (puro)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from gta_base.animation.blend import animation_pose, blend_poses
from gta_base.animation.pose import LocalTransform
from gta_base.assets.loader import ChannelData, ClipData, NodeData
from gta_base.config import ClipName
from gta_base.core.math3d import IDENTITY_QUAT, ONE_SCALE
from gta_base.core.state import AnimationState

NODES = (NodeData("root", -1, (0.0, 0.0, 0.0), IDENTITY_QUAT, ONE_SCALE),)


def _static_clip(name: str, translation: tuple[float, float, float]) -> ClipData:
    channel = ChannelData(
        times=np.array([0.0, 1.0], dtype=np.float32),
        values=np.array([translation, translation], dtype=np.float32),
    )
    return ClipData(name=name, duration=1.0, channels={(0, "translation"): channel})


CLIPS = {
    ClipName.NEUTRAL_IDLE.value: _static_clip("neutral_idle", (0.0, 0.0, 0.0)),
    ClipName.WALKING.value: _static_clip("walking", (2.0, 0.0, 0.0)),
}


def _pose(translation: tuple[float, float, float]) -> dict[int, LocalTransform]:
    return {0: LocalTransform(translation, IDENTITY_QUAT, ONE_SCALE)}


def test_blend_endpoints() -> None:
    a, b = _pose((0.0, 0.0, 0.0)), _pose((2.0, 0.0, 0.0))
    assert blend_poses(a, b, 0.0) == a
    assert blend_poses(a, b, 1.0) == b


def test_blend_midpoint_lerps_translation() -> None:
    a, b = _pose((0.0, 0.0, 0.0)), _pose((2.0, 0.0, 0.0))
    mid = blend_poses(a, b, 0.5)
    assert mid[0].translation == pytest.approx((1.0, 0.0, 0.0))


def test_blend_uses_slerp_for_rotation() -> None:
    quarter = (0.0, math.sin(math.pi / 4), 0.0, math.cos(math.pi / 4))
    a = {0: LocalTransform((0.0, 0.0, 0.0), IDENTITY_QUAT, ONE_SCALE)}
    b = {0: LocalTransform((0.0, 0.0, 0.0), quarter, ONE_SCALE)}
    mid = blend_poses(a, b, 0.5)
    expected = (0.0, math.sin(math.pi / 8), 0.0, math.cos(math.pi / 8))
    assert mid[0].rotation == pytest.approx(expected)


def test_animation_pose_without_transition_is_current_clip() -> None:
    animation = AnimationState(
        current=ClipName.WALKING,
        previous=None,
        clip_time=0.5,
        previous_clip_time=0.0,
        transition_elapsed=1.0,
    )
    pose = animation_pose(CLIPS, NODES, animation)
    assert pose[0].translation == pytest.approx((2.0, 0.0, 0.0))


def test_animation_pose_mid_transition_blends_both_clips() -> None:
    animation = AnimationState(
        current=ClipName.WALKING,
        previous=ClipName.NEUTRAL_IDLE,
        clip_time=0.1,
        previous_clip_time=0.6,
        transition_elapsed=0.1,  # alpha = 0.1 / CLIP_FADE_SECONDS = 0.5
    )
    pose = animation_pose(CLIPS, NODES, animation)
    assert pose[0].translation == pytest.approx((1.0, 0.0, 0.0))

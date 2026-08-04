"""Root motion: remoção da progressão da raiz e casamento com as velocidades."""

from __future__ import annotations

import math

import numpy as np
import pytest

from gta_base.animation.rootmotion import remove_root_motion, root_displacement
from gta_base.animation.sampling import sample_clip
from gta_base.assets.loader import (
    ChannelData,
    CharacterData,
    ClipData,
    NodeData,
    load_character,
)
from gta_base.config import CHARACTER_GLB, RUN_SPEED, WALK_SPEED, ClipName
from gta_base.core.math3d import IDENTITY_QUAT, ONE_SCALE

NODES = (
    NodeData("root", -1, (0.0, 0.0, 0.0), IDENTITY_QUAT, ONE_SCALE),
    NodeData("child", 0, (0.0, 1.0, 0.0), IDENTITY_QUAT, ONE_SCALE),
)


def _clip(values: list[list[float]]) -> ClipData:
    times = np.linspace(0.0, 2.0, len(values), dtype=np.float32)
    channel = ChannelData(times=times, values=np.array(values, dtype=np.float32))
    return ClipData(
        name="forward", duration=2.0, channels={(0, "translation"): channel}
    )


def test_root_displacement_is_last_minus_first() -> None:
    clip = _clip([[0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 0.0, 2.0]])
    assert root_displacement(clip, 0) == pytest.approx((0.0, 0.0, 2.0))


def test_root_displacement_without_channel_is_zero() -> None:
    clip = ClipData(name="empty", duration=1.0, channels={})
    assert root_displacement(clip, 0) == (0.0, 0.0, 0.0)


def test_remove_root_motion_pins_root_in_place() -> None:
    clip = _clip([[0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 0.0, 2.0]])
    for t in (0.0, 0.5, 1.0, 1.5, 2.5):
        pose = sample_clip(clip, NODES, t)
        stripped = remove_root_motion(pose, clip, NODES, t)
        assert stripped[0].translation == pytest.approx((0.0, 0.0, 0.0), abs=1e-6)


def test_remove_root_motion_preserves_cyclic_sway() -> None:
    # Balanço lateral em X sem progressão líquida: deve sobreviver intacto.
    clip = _clip([[0.0, 0.0, 0.0], [0.1, 0.0, 1.0], [0.0, 0.0, 2.0]])
    pose = sample_clip(clip, NODES, 1.0)
    stripped = remove_root_motion(pose, clip, NODES, 1.0)
    assert stripped[0].translation == pytest.approx((0.1, 0.0, 0.0), abs=1e-6)


def test_remove_root_motion_keeps_children_untouched() -> None:
    clip = _clip([[0.0, 0.0, 0.0], [0.0, 0.0, 2.0]])
    pose = sample_clip(clip, NODES, 1.0)
    stripped = remove_root_motion(pose, clip, NODES, 1.0)
    assert stripped[1] == pose[1]


@pytest.fixture(scope="module")
def character() -> CharacterData:
    return load_character(CHARACTER_GLB)


def _root_index(character: CharacterData) -> int:
    return next(
        index for index, node in enumerate(character.nodes) if node.parent == -1
    )


@pytest.mark.parametrize(
    ("clip_name", "speed"),
    [(ClipName.WALKING, WALK_SPEED), (ClipName.RUNNING, RUN_SPEED)],
)
def test_world_speed_matches_clip_root_motion(
    character: CharacterData, clip_name: ClipName, speed: float
) -> None:
    """WALK_SPEED/RUN_SPEED devem casar com a cadência gravada no clipe."""
    clip = character.clips[clip_name]
    displacement = root_displacement(clip, _root_index(character))
    natural = math.hypot(displacement[0], displacement[2]) / clip.duration
    assert natural == pytest.approx(speed, rel=0.02)


def test_walking_root_stays_near_start_after_removal(
    character: CharacterData,
) -> None:
    """Sem root motion, a raiz oscila (< 0.3 m) em vez de progredir ~2 m."""
    clip = character.clips[ClipName.WALKING]
    root = _root_index(character)
    baseline = remove_root_motion(
        sample_clip(clip, character.nodes, 0.0), clip, character.nodes, 0.0
    )[root].translation
    for t in np.linspace(0.0, float(clip.duration), 9):
        stripped = remove_root_motion(
            sample_clip(clip, character.nodes, float(t)),
            clip,
            character.nodes,
            float(t),
        )
        dx = stripped[root].translation[0] - baseline[0]
        dz = stripped[root].translation[2] - baseline[2]
        assert math.hypot(dx, dz) < 0.3

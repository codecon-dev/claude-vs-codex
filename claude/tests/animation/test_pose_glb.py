"""Skinning contra o GLB real: propriedades que qualquer rig válido satisfaz."""

from __future__ import annotations

import numpy as np
import pytest

from gta_base.animation.pose import (
    global_transforms,
    joint_matrices,
    rest_pose,
    topological_order,
)
from gta_base.animation.sampling import sample_clip
from gta_base.assets.loader import CharacterData, load_character
from gta_base.config import CHARACTER_GLB, ClipName


@pytest.fixture(scope="module")
def character() -> CharacterData:
    return load_character(CHARACTER_GLB)


def test_bind_pose_joint_matrices_are_identity(character: CharacterData) -> None:
    """global(bind) x inverse_bind == I — valida hierarquia e transposições."""
    joints = joint_matrices(character.nodes, rest_pose(character.nodes), character.skin)
    assert np.abs(joints - np.eye(4)).max() < 1e-4


def test_topological_order_visits_parents_first(character: CharacterData) -> None:
    order = topological_order(character.nodes)
    seen: set[int] = set()
    for index in order:
        parent = character.nodes[index].parent
        assert parent == -1 or parent in seen
        seen.add(index)
    assert len(seen) == len(character.nodes)


def test_idle_pose_is_finite_and_differs_from_bind(character: CharacterData) -> None:
    pose = sample_clip(character.clips[ClipName.NEUTRAL_IDLE], character.nodes, 0.5)
    joints = joint_matrices(character.nodes, pose, character.skin)
    bind = joint_matrices(character.nodes, rest_pose(character.nodes), character.skin)
    assert np.isfinite(joints).all()
    assert np.abs(joints - bind).max() > 0.01


def test_animated_global_transforms_stay_near_origin(
    character: CharacterData,
) -> None:
    """Sanidade de escala: nenhuma junta anda dezenas de metros no idle."""
    pose = sample_clip(character.clips[ClipName.NEUTRAL_IDLE], character.nodes, 1.0)
    transforms = global_transforms(character.nodes, pose)
    positions = transforms[:, :3, 3]
    assert np.abs(positions).max() < 3.0

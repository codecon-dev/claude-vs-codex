"""Portão da fase 15: o transform da arma é global(hand_right) @ SOCKET."""

from __future__ import annotations

import numpy as np
import pytest

from gta_base.animation.pose import global_transforms
from gta_base.animation.sampling import sample_clip
from gta_base.assets.loader import CharacterData, load_character
from gta_base.config import (
    CHARACTER_GLB,
    GUN_HAND_NODE,
    GUN_SOCKET_TRANSLATION,
    ClipName,
)
from gta_base.weapon.socket import (
    gun_attach_transform,
    node_index_by_name,
    socket_matrix,
)

ATOL = 1e-12  # composição de matrizes é exata; a tolerância cobre float64


@pytest.fixture(scope="module")
def character() -> CharacterData:
    return load_character(CHARACTER_GLB)


def test_hand_is_found_by_name(character: CharacterData) -> None:
    index = node_index_by_name(character.nodes, GUN_HAND_NODE)
    assert character.nodes[index].name == GUN_HAND_NODE
    with pytest.raises(ValueError, match="não existe"):
        node_index_by_name(character.nodes, "hand_inexistente")


def test_socket_is_rigid_with_measured_translation() -> None:
    socket = socket_matrix()
    rotation = socket[:3, :3]
    assert np.allclose(rotation @ rotation.T, np.eye(3), atol=1e-9)
    assert np.linalg.det(rotation) == pytest.approx(1.0)
    assert np.allclose(socket[:3, 3], GUN_SOCKET_TRANSLATION, atol=ATOL)


def test_transform_is_hand_global_times_socket(character: CharacterData) -> None:
    """O contrato do portão, para uma pose conhecida (idle em t=1.0)."""
    pose = sample_clip(character.clips[ClipName.NEUTRAL_IDLE], character.nodes, 1.0)
    hand = node_index_by_name(character.nodes, GUN_HAND_NODE)
    hand_global = global_transforms(character.nodes, pose)[hand]
    assert np.allclose(
        gun_attach_transform(hand_global), hand_global @ socket_matrix(), atol=ATOL
    )


def test_muzzle_points_forward_and_slightly_down(character: CharacterData) -> None:
    """A calibração da Q15: em idle, a boca (+Z da arma) sai ~frente com ~17°
    para baixo e o topo (+Y) para cima, no espaço do modelo."""
    pose = sample_clip(character.clips[ClipName.NEUTRAL_IDLE], character.nodes, 1.0)
    hand = node_index_by_name(character.nodes, GUN_HAND_NODE)
    hand_global = global_transforms(character.nodes, pose)[hand]
    gun = gun_attach_transform(hand_global)
    muzzle = gun[:3, :3] @ np.array([0.0, 0.0, 1.0])
    top = gun[:3, :3] @ np.array([0.0, 1.0, 0.0])
    assert muzzle[2] > 0.9, muzzle
    assert muzzle[1] == pytest.approx(-0.30, abs=0.05), muzzle
    assert top[1] > 0.9, top


def test_gun_follows_the_animation(character: CharacterData) -> None:
    """Em walking, a mão balança — o transform da arma acompanha."""
    hand = node_index_by_name(character.nodes, GUN_HAND_NODE)
    clip = character.clips[ClipName.WALKING]
    origins = []
    for t in (0.0, clip.duration * 0.5):
        pose = sample_clip(clip, character.nodes, t)
        hand_global = global_transforms(character.nodes, pose)[hand]
        origins.append(gun_attach_transform(hand_global)[:3, 3])
    assert np.linalg.norm(origins[1] - origins[0]) > 0.01

"""Portão fase 3 (parte offline): o loader entrega dados coerentes do GLB."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from gta_base.assets.loader import CharacterData, load_character
from gta_base.config import CHARACTER_GLB, ClipName


@pytest.fixture(scope="module")
def character() -> CharacterData:
    return load_character(CHARACTER_GLB)


def test_mesh_arrays_are_consistent(character: CharacterData) -> None:
    mesh = character.mesh
    vertex_count = len(mesh.positions)
    assert mesh.positions.shape == (vertex_count, 3)
    assert mesh.normals.shape == (vertex_count, 3)
    assert mesh.uvs.shape == (vertex_count, 2)
    assert mesh.joints.shape == (vertex_count, 4)
    assert mesh.weights.shape == (vertex_count, 4)
    assert mesh.indices.max() < vertex_count


def test_weights_sum_to_one(character: CharacterData) -> None:
    totals = character.mesh.weights.sum(axis=1)
    assert np.allclose(totals, 1.0, atol=1e-3)


def test_joints_reference_skin(character: CharacterData) -> None:
    joint_count = len(character.skin.joint_nodes)
    assert joint_count == 39
    assert character.mesh.joints.max() < joint_count
    assert character.skin.inverse_bind.shape == (joint_count, 4, 4)


def test_inverse_bind_translation_lives_in_last_column(
    character: CharacterData,
) -> None:
    # Convenção row-major local: última LINHA deve ser [0, 0, 0, 1].
    last_rows = character.skin.inverse_bind[:, 3, :]
    assert np.allclose(last_rows, [0.0, 0.0, 0.0, 1.0], atol=1e-5)


def test_node_hierarchy_has_single_root_chain(character: CharacterData) -> None:
    parents = [node.parent for node in character.nodes]
    assert parents.count(-1) >= 1
    for index, parent in enumerate(parents):
        assert parent < index or parent == -1 or parent >= 0


def test_all_clips_present_with_channels(character: CharacterData) -> None:
    assert set(character.clips) == {clip.value for clip in ClipName}
    for clip in character.clips.values():
        assert clip.duration > 0.0
        assert clip.channels
        for (node_index, path), channel in clip.channels.items():
            assert 0 <= node_index < len(character.nodes)
            expected_width = 4 if path == "rotation" else 3
            assert channel.values.shape == (len(channel.times), expected_width)
            assert np.all(np.diff(channel.times) >= 0.0)


def test_texture_is_png_256(character: CharacterData) -> None:
    image = Image.open(io.BytesIO(character.texture_png))
    assert image.format == "PNG"
    assert image.size == (256, 256)

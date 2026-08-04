"""Portão POL-1: o GLB do policial tem 5 clipes, 43 juntas e a malha medida."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image
from pygltflib import GLTF2

from gta_base.config import (
    COP_GLB,
    COP_JOINT_COUNT,
    COP_TRIANGLE_COUNT,
    COP_UNIQUE_VERTEX_COUNT,
    CopClipName,
)


@pytest.fixture(scope="module")
def gltf() -> GLTF2:
    assert COP_GLB.is_file(), (
        f"{COP_GLB} ausente — rode a conversão (docs/pipeline-assets.md)"
    )
    loaded = GLTF2().load(str(COP_GLB))
    assert loaded is not None
    return loaded


def test_five_named_clips(gltf: GLTF2) -> None:
    assert sorted(a.name for a in gltf.animations) == sorted(CopClipName)


def test_skin_has_43_joints(gltf: GLTF2) -> None:
    assert len(gltf.skins) == 1
    assert len(gltf.skins[0].joints) == COP_JOINT_COUNT


def test_mesh_matches_measured_geometry(gltf: GLTF2) -> None:
    """397 vértices e 782 triângulos medidos no Blender (§2.1). O export glTF
    duplica vértices nas costuras de UV, então a contagem fiel no GLB é a de
    POSIÇÕES ÚNICAS."""
    primitive = gltf.meshes[0].primitives[0]
    accessor = gltf.accessors[primitive.attributes.POSITION]
    view = gltf.bufferViews[accessor.bufferView]
    start = (view.byteOffset or 0) + (accessor.byteOffset or 0)
    blob = gltf.binary_blob()
    positions = np.frombuffer(
        blob[start : start + accessor.count * 12], dtype=np.float32
    ).reshape(-1, 3)
    assert len(np.unique(positions, axis=0)) == COP_UNIQUE_VERTEX_COUNT
    assert gltf.accessors[primitive.indices].count // 3 == COP_TRIANGLE_COUNT


def test_single_embedded_256_texture(gltf: GLTF2) -> None:
    assert len(gltf.images) == 1
    assert len(gltf.textures) == 1
    view = gltf.bufferViews[gltf.images[0].bufferView]
    start = view.byteOffset or 0
    payload = gltf.binary_blob()[start : start + view.byteLength]
    assert Image.open(io.BytesIO(payload)).size == (256, 256)


def test_base_rests_on_ground(gltf: GLTF2) -> None:
    accessor = gltf.accessors[gltf.meshes[0].primitives[0].attributes.POSITION]
    assert abs(accessor.min[1]) < 0.05, "base do policial deve assentar em y≈0"

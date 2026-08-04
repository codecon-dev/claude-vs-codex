"""Portão da fase 7: o GLB do carro tem 4 rodas nomeadas, escala e frente +Z."""

from __future__ import annotations

import numpy as np
import pytest
from pygltflib import GLTF2

from gta_base.config import CAR_DIMENSIONS, CAR_GLB, WHEEL_NODES


@pytest.fixture(scope="module")
def gltf() -> GLTF2:
    assert CAR_GLB.is_file(), (
        f"{CAR_GLB} ausente — rode a conversão (docs/pipeline-assets.md)"
    )
    loaded = GLTF2().load(str(CAR_GLB))
    assert loaded is not None
    return loaded


def test_has_four_named_wheel_nodes(gltf: GLTF2) -> None:
    names = {node.name for node in gltf.nodes if node.mesh is not None}
    assert set(WHEEL_NODES) <= names
    assert "body" in names


def test_front_wheels_point_to_positive_z(gltf: GLTF2) -> None:
    by_name = {node.name: node for node in gltf.nodes}
    for name in WHEEL_NODES:
        x, _, z = by_name[name].translation
        assert (z > 0.5) == name.startswith("wheel_f"), name
        assert (x > 0.0) == name.endswith("l"), name


def test_bbox_matches_measured_dimensions(gltf: GLTF2) -> None:
    lo = np.full(3, np.inf)
    hi = np.full(3, -np.inf)
    for node in gltf.nodes:
        if node.mesh is None:
            continue
        offset = np.array(node.translation or (0.0, 0.0, 0.0))
        for primitive in gltf.meshes[node.mesh].primitives:
            accessor = gltf.accessors[primitive.attributes.POSITION]
            lo = np.minimum(lo, np.array(accessor.min) + offset)
            hi = np.maximum(hi, np.array(accessor.max) + offset)
    dims = hi - lo
    assert np.allclose(dims, CAR_DIMENSIONS, atol=0.02), dims
    assert abs(lo[1]) < 0.02, "base do carro deve assentar em y=0"


def test_car_material_has_albedo_texture(gltf: GLTF2) -> None:
    car = next(m for m in gltf.materials if m.name == "Car")
    assert car.pbrMetallicRoughness is not None
    assert car.pbrMetallicRoughness.baseColorTexture is not None
    assert gltf.images, "GLB sem imagens embutidas"

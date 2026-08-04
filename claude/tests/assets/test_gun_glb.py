"""Portão da fase 13: o GLB da arma tem tamanho real, boca +Z e origem no cabo."""

from __future__ import annotations

import numpy as np
import pytest
from numpy.typing import NDArray
from pygltflib import GLTF2

from gta_base.config import GUN_DIMENSIONS, GUN_GLB, GUN_NODE


@pytest.fixture(scope="module")
def gltf() -> GLTF2:
    assert GUN_GLB.is_file(), (
        f"{GUN_GLB} ausente — rode a conversão (docs/pipeline-assets.md)"
    )
    loaded = GLTF2().load(str(GUN_GLB))
    assert loaded is not None
    return loaded


@pytest.fixture(scope="module")
def positions(gltf: GLTF2) -> NDArray[np.float32]:
    node = next(n for n in gltf.nodes if n.name == GUN_NODE)
    assert node.mesh is not None
    primitive = gltf.meshes[node.mesh].primitives[0]
    accessor = gltf.accessors[primitive.attributes.POSITION]
    view = gltf.bufferViews[accessor.bufferView]
    start = (view.byteOffset or 0) + (accessor.byteOffset or 0)
    blob = gltf.binary_blob()
    return np.frombuffer(
        blob[start : start + accessor.count * 12], dtype=np.float32
    ).reshape(-1, 3)


def test_single_named_mesh_node(gltf: GLTF2) -> None:
    mesh_nodes = [n for n in gltf.nodes if n.mesh is not None]
    assert len(mesh_nodes) == 1
    assert mesh_nodes[0].name == GUN_NODE


def test_real_world_dimensions(positions: NDArray[np.float32]) -> None:
    dims = positions.max(axis=0) - positions.min(axis=0)
    length, height = GUN_DIMENSIONS
    assert abs(dims[2] - length) <= length * 0.05, f"comprimento {dims[2]:.4f}"
    assert abs(dims[1] - height) <= height * 0.05, f"altura {dims[1]:.4f}"


def test_muzzle_points_to_positive_z(positions: NDArray[np.float32]) -> None:
    """Mesma medição da §2.1: à frente só há cano/ferrolho (sem massa baixa);
    a massa que desce (o cabo) fica atrás da origem."""
    lo = positions.min(axis=0)
    front = positions[positions[:, 2] > 0.08]
    rear = positions[positions[:, 2] < 0.0]
    assert len(front) > 0 and len(rear) > 0
    assert front[:, 1].min() > lo[1] + 0.04, "massa baixa (cabo) à frente"
    assert rear[:, 1].min() == pytest.approx(lo[1]), "o ponto mais baixo é o cabo"
    assert positions[:, 2].max() > abs(positions[:, 2].min()), "mais cano à frente"


def test_origin_inside_grip_region(positions: NDArray[np.float32]) -> None:
    """A origem (ponto de pega, D9) cai dentro do bbox, na metade traseira."""
    lo = positions.min(axis=0)
    hi = positions.max(axis=0)
    assert (lo < 0.0).all() and (hi > 0.0).all(), "origem fora do bbox"
    grip = positions[(positions[:, 2] < 0.0) & (positions[:, 1] < 0.0)]
    assert len(grip) > 0, "sem vértices de cabo atrás/abaixo da origem"
    nearest = np.linalg.norm(positions - np.zeros(3), axis=1).min()
    assert nearest < 0.03, f"vértice mais próximo da origem a {nearest:.3f} m"


def test_texture_embedded(gltf: GLTF2) -> None:
    assert gltf.images, "GLB sem imagem embutida"
    assert all(img.bufferView is not None for img in gltf.images)
    material = gltf.materials[0]
    assert material.pbrMetallicRoughness.baseColorTexture is not None

"""Portão CITY-1: kit fundido com nós nomeados, escala em tiles e textura
embutida (prompt5.md §8)."""

from __future__ import annotations

import numpy as np
import pytest
from pygltflib import GLTF2

from gta_base.config import CITY_GLB, CITY_TILE_SIZE, CityModule

# Transbordos medidos no fonte (prompt5.md §2.2 e conversão 2026-07-23):
# building-small-d mede 1,00 x 1,05 tile e grass-trees-tall 1,072 x 1,006
# (folhagem que vaza no vizinho). O footprint NOMINAL segue 1 tile.
_OVERFLOWING = {
    CityModule.BUILDING_SMALL_D: 1.05,
    CityModule.GRASS_TREES_TALL: 1.072,
}


@pytest.fixture(scope="module")
def gltf() -> GLTF2:
    assert CITY_GLB.is_file(), (
        f"{CITY_GLB} ausente — rode a conversão (docs/pipeline-assets.md)"
    )
    loaded = GLTF2().load(str(CITY_GLB))
    assert loaded is not None
    return loaded


def _positions(gltf: GLTF2, mesh_index: int) -> np.ndarray:
    accessor = gltf.accessors[gltf.meshes[mesh_index].primitives[0].attributes.POSITION]
    view = gltf.bufferViews[accessor.bufferView]
    start = (view.byteOffset or 0) + (accessor.byteOffset or 0)
    blob = gltf.binary_blob()
    return np.frombuffer(blob[start : start + accessor.count * 12], np.float32).reshape(
        -1, 3
    )


def _node_by_name(gltf: GLTF2, name: str):
    for node in gltf.nodes:
        if node.name == name:
            return node
    raise AssertionError(f"nó {name!r} não existe no GLB")


def test_all_15_modules_exist_as_named_nodes(gltf: GLTF2) -> None:
    names = {node.name for node in gltf.nodes}
    assert names >= {str(m) for m in CityModule}


def test_footprint_is_one_tile(gltf: GLTF2) -> None:
    for module in CityModule:
        node = _node_by_name(gltf, str(module))
        positions = _positions(gltf, node.mesh)
        span = positions.max(axis=0) - positions.min(axis=0)
        limit = _OVERFLOWING.get(module, 1.01) * CITY_TILE_SIZE
        for axis in (0, 2):  # X e Z
            assert span[axis] <= limit + 1e-3, f"{module}: {span[axis]:.3f} m"
        # O footprint nominal preenche o tile (>= 99% em pelo menos um eixo).
        assert max(span[0], span[2]) >= 0.99 * CITY_TILE_SIZE, f"{module}"


def test_base_rests_on_ground(gltf: GLTF2) -> None:
    for module in CityModule:
        node = _node_by_name(gltf, str(module))
        min_y = float(_positions(gltf, node.mesh)[:, 1].min())
        assert abs(min_y) < 0.05, f"{module}: base em y={min_y:.4f}"


def test_texture_embedded_single_material(gltf: GLTF2) -> None:
    assert len(gltf.materials) == 1
    assert len(gltf.images) == 1
    assert gltf.images[0].uri is None, "textura deve estar embutida, não em URI"
    assert gltf.images[0].bufferView is not None


def test_no_skins_or_animations(gltf: GLTF2) -> None:
    assert gltf.skins == []
    assert gltf.animations == []

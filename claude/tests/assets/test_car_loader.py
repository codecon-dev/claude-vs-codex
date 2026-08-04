"""O loader do carro produz partes consistentes prontas para o renderizador."""

from __future__ import annotations

import pytest

from gta_base.assets.car import CarData, load_car
from gta_base.config import CAR_GLB, WHEEL_NODES


@pytest.fixture(scope="module")
def car() -> CarData:
    return load_car(CAR_GLB)


def test_parts_cover_body_and_wheels(car: CarData) -> None:
    nodes = {part.node for part in car.parts}
    assert nodes == {"body", *WHEEL_NODES}
    assert len(car.parts) >= 5  # o body sozinho tem uma primitiva por material


def test_arrays_are_consistent(car: CarData) -> None:
    for part in car.parts:
        count = part.positions.shape[0]
        assert part.positions.shape == (count, 3)
        assert part.normals.shape == (count, 3)
        assert part.uvs.shape == (count, 2)
        assert part.indices.ndim == 1
        assert int(part.indices.max()) < count


def test_car_material_part_is_textured(car: CarData) -> None:
    textured = [part for part in car.parts if part.texture is not None]
    assert textured, "nenhuma parte usa a textura de albedo"
    assert car.textures
    for part in textured:
        assert 0 <= part.texture < len(car.textures)  # type: ignore[operator]


def test_wheel_translations_match_config(car: CarData) -> None:
    wheels = car.wheel_translations
    assert set(wheels) == set(WHEEL_NODES)
    for name, (x, _, z) in wheels.items():
        assert (z > 0.0) == name.startswith("wheel_f"), name
        assert (x > 0.0) == name.endswith("l"), name

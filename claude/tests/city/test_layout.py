"""Portão CITY-3: layout puro, determinístico e com as garantias da §8."""

from __future__ import annotations

import math

import pytest

from gta_base.city.layout import (
    BUILDING_MODULES,
    ROAD_MODULES,
    Placement,
    building_aabbs,
    generate_city,
    half_tiles,
    is_road_tile,
    nearest_road_position,
    road_positions,
    tile_center,
)
from gta_base.config import (
    CITY_BUILDING_HEIGHTS,
    CITY_SEED,
    CITY_TILE_SIZE,
)

# Teto prático medido na CITY-2 (decisions.md Q23): ~8.000 módulos a ~9 ms.
_MEASURED_MODULE_CEILING = 8000
_STRAIGHT_METERS_REQUIRED = 150.0


@pytest.fixture(scope="module")
def city() -> tuple[Placement, ...]:
    return generate_city(CITY_SEED)


def test_same_seed_same_layout(city: tuple[Placement, ...]) -> None:
    assert generate_city(CITY_SEED) == city


def test_different_seed_different_layout(city: tuple[Placement, ...]) -> None:
    assert generate_city(CITY_SEED + 1) != city


def test_every_road_is_reachable(city: tuple[Placement, ...]) -> None:
    """Um único componente conexo de vias — nenhum quarteirão ilhado."""
    roads = {(p.tile_x, p.tile_z) for p in city if p.module in ROAD_MODULES}
    start = next(iter(roads))
    seen = {start}
    frontier = [start]
    while frontier:
        x, z = frontier.pop()
        for neighbor in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if neighbor in roads and neighbor not in seen:
                seen.add(neighbor)
                frontier.append(neighbor)
    assert seen == roads


def test_no_building_on_road_tile(city: tuple[Placement, ...]) -> None:
    for p in city:
        if p.module in BUILDING_MODULES:
            assert not is_road_tile(p.tile_x, p.tile_z), (p.tile_x, p.tile_z)


def test_straight_road_of_at_least_150m(city: tuple[Placement, ...]) -> None:
    roads = {(p.tile_x, p.tile_z) for p in city if p.module in ROAD_MODULES}
    half = half_tiles()
    # A rua que passa pela origem atravessa a cidade inteira em Z.
    column = [(0, tz) for tz in range(-half, half + 1)]
    assert all(tile in roads for tile in column)
    length = (len(column) - 1) * CITY_TILE_SIZE
    assert length >= _STRAIGHT_METERS_REQUIRED


def test_at_least_three_distinct_building_heights(
    city: tuple[Placement, ...],
) -> None:
    heights = {
        CITY_BUILDING_HEIGHTS[str(p.module)]
        for p in city
        if p.module in BUILDING_MODULES
    }
    assert len(heights) >= 3, f"alturas presentes: {sorted(heights)}"


def test_city_fits_measured_ceiling(city: tuple[Placement, ...]) -> None:
    assert len(city) <= _MEASURED_MODULE_CEILING


def test_player_origin_is_road() -> None:
    assert is_road_tile(0, 0)


def test_building_aabbs_only_on_building_tiles(
    city: tuple[Placement, ...],
) -> None:
    boxes = building_aabbs(city)
    n_buildings = sum(1 for p in city if p.module in BUILDING_MODULES)
    assert len(boxes) == n_buildings
    for box in boxes:
        assert box.max_x - box.min_x == pytest.approx(CITY_TILE_SIZE)
        assert box.max_z - box.min_z == pytest.approx(CITY_TILE_SIZE)


def test_nearest_road_position_is_a_road_center(
    city: tuple[Placement, ...],
) -> None:
    roads = road_positions(city)
    snapped = nearest_road_position(roads, (14.0, 0.0, 17.0))
    assert snapped in roads
    # O ponto está a menos de um período de quarteirão de distância.
    assert math.hypot(snapped[0] - 14.0, snapped[2] - 17.0) < 4 * CITY_TILE_SIZE


def test_tile_center_scale() -> None:
    assert tile_center(2, -3) == (2 * CITY_TILE_SIZE, 0.0, -3 * CITY_TILE_SIZE)

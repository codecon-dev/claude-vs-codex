"""Portão CITY-4: parede não atravessa, desliza, sem tunelamento (§8)."""

from __future__ import annotations

import math

import pytest

from gta_base.city.collision import resolve_movement
from gta_base.city.layout import Aabb
from gta_base.config import (
    CAR_COLLISION_RADIUS,
    CAR_MAX_SPEED,
    PLAYER_COLLISION_RADIUS,
)

# Um prédio de um tile centrado em (0, 0), como os do layout (CITY_TILE_SIZE).
BOX = Aabb(-4.8, -4.8, 4.8, 4.8)
R = PLAYER_COLLISION_RADIUS


def _clearance(x: float, z: float, box: Aabb = BOX) -> float:
    cx = min(max(x, box.min_x), box.max_x)
    cz = min(max(z, box.min_z), box.max_z)
    return math.hypot(x - cx, z - cz)


def test_free_position_is_untouched() -> None:
    start = (20.0, 0.0, 20.0)
    end = (21.3, 0.0, 22.7)
    assert resolve_movement(start, end, R, (BOX,)) == end


def test_walking_into_wall_does_not_penetrate() -> None:
    start = (-6.0, 0.0, 0.0)
    end = (-4.0, 0.0, 0.0)  # dentro da parede oeste
    x, y, z = resolve_movement(start, end, R, (BOX,))
    assert y == 0.0
    assert _clearance(x, z) >= R - 1e-9


def test_wall_slide_preserves_tangential_motion() -> None:
    """Andar em diagonal contra a parede: barra em X, desliza em Z."""
    start = (-5.15, 0.0, 0.0)
    end = (-4.6, 0.0, 1.2)
    x, _, z = resolve_movement(start, end, R, (BOX,))
    assert x == pytest.approx(BOX.min_x - R, abs=1e-6)
    assert z == pytest.approx(end[2], abs=1e-6), "componente tangencial mantida"


def test_car_at_max_speed_does_not_tunnel_in_one_step() -> None:
    """Um passo de dt grande (hitch de 0,5 s) a 16,7 m/s: 8,35 m de avanço,
    muito maior que o raio — sem sub-passos atravessaria a parede."""
    dt = 0.5
    start = (-7.0, 0.0, 0.0)
    end = (start[0] + CAR_MAX_SPEED * dt, 0.0, 0.0)  # terminaria em +1,35
    x, _, z = resolve_movement(start, end, CAR_COLLISION_RADIUS, (BOX,))
    assert x <= BOX.min_x - CAR_COLLISION_RADIUS + 1e-9
    assert _clearance(x, z) >= CAR_COLLISION_RADIUS - 1e-9


def test_variable_dt_yields_similar_result() -> None:
    """Um passo de 0,1 s vs. dez de 0,01 s: mesmo destino, sem salto grosseiro."""
    start = (-6.5, 0.0, -1.0)
    velocity = (4.0, 0.0, 1.5)

    def step(position: tuple[float, float, float], dt: float):
        target = (
            position[0] + velocity[0] * dt,
            0.0,
            position[2] + velocity[2] * dt,
        )
        return resolve_movement(position, target, R, (BOX,))

    coarse = step(start, 0.1)
    fine = start
    for _ in range(10):
        fine = step(fine, 0.01)
    assert math.hypot(coarse[0] - fine[0], coarse[2] - fine[2]) < 0.25


def test_center_inside_box_is_ejected() -> None:
    """Estado degenerado (spawn dentro do prédio): sai pelo eixo mais curto."""
    inside = (4.0, 0.0, 0.3)
    x, _, z = resolve_movement(inside, inside, R, (BOX,))
    assert _clearance(x, z) >= R - 1e-9


def test_corner_between_two_boxes() -> None:
    """Canto entre dois prédios vizinhos: o empurrão de um não joga no outro."""
    other = Aabb(-4.8, 4.8 + 9.6, 4.8, 4.8 + 19.2)  # quarteirão ao norte
    start = (-5.5, 0.0, 8.0)
    end = (-4.5, 0.0, 10.0)
    x, _, z = resolve_movement(start, end, R, (BOX, other))
    assert _clearance(x, z, BOX) >= R - 1e-9
    assert _clearance(x, z, other) >= R - 1e-9

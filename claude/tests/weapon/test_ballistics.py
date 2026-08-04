"""Portão da fase 16: o raio parte da boca na direção esperada (Q13/Q14)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from gta_base.config import GUN_MUZZLE_OFFSET, GUN_SHOT_RANGE
from gta_base.core.math3d import identity, rotation_y, translation
from gta_base.weapon.ballistics import (
    aim_direction,
    ground_hit,
    muzzle_position,
    tracer_end,
)


def test_aim_direction_matches_camera_forward() -> None:
    """Convenção de camera/orbit: yaw 0 põe a câmera em +Z olhando para -Z."""
    assert np.allclose(aim_direction(0.0, 0.0), (0.0, 0.0, -1.0))
    assert np.allclose(aim_direction(math.pi, 0.0), (0.0, 0.0, 1.0), atol=1e-12)
    assert np.allclose(aim_direction(0.0, math.pi / 2), (0.0, -1.0, 0.0), atol=1e-12)
    assert np.linalg.norm(aim_direction(0.7, 0.4)) == pytest.approx(1.0)


def test_muzzle_position_follows_gun_model() -> None:
    assert np.allclose(muzzle_position(identity()), GUN_MUZZLE_OFFSET)
    moved = translation((1.0, 2.0, 3.0)) @ rotation_y(math.pi / 2)
    x, y, z = GUN_MUZZLE_OFFSET
    # rotation_y(π/2) leva +Z em +X
    assert np.allclose(muzzle_position(moved), (1.0 + z, 2.0 + y, 3.0 + x), atol=1e-9)


def test_ground_hit_analytic_45_degrees() -> None:
    direction = (0.0, -math.sqrt(0.5), -math.sqrt(0.5))
    hit = ground_hit((0.0, 1.5, 0.0), direction)
    assert hit is not None
    assert np.allclose(hit, (0.0, 0.0, -1.5), atol=1e-9)


def test_ground_hit_straight_down() -> None:
    hit = ground_hit((2.0, 1.4, -3.0), (0.0, -1.0, 0.0))
    assert hit == (2.0, 0.0, -3.0)


def test_no_hit_when_parallel_or_upward_or_out_of_range() -> None:
    assert ground_hit((0.0, 1.5, 0.0), (0.0, 0.0, -1.0)) is None
    assert ground_hit((0.0, 1.5, 0.0), (0.0, 0.5, -0.866)) is None
    far = (0.0, -0.01, -math.sqrt(1.0 - 0.0001))
    assert ground_hit((0.0, 1.5, 0.0), far) is None  # t = 150 > alcance


def test_tracer_ends_at_hit_or_range() -> None:
    down = (0.0, -1.0, 0.0)
    assert tracer_end((0.0, 1.5, 0.0), down) == (0.0, 0.0, 0.0)
    level = (0.0, 0.0, -1.0)
    assert tracer_end((0.0, 1.5, 0.0), level) == (0.0, 1.5, -GUN_SHOT_RANGE)

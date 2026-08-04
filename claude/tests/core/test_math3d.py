"""Propriedades da álgebra 3D pura."""

from __future__ import annotations

import math

import numpy as np

from gta_base.core.math3d import (
    IDENTITY_QUAT,
    identity,
    look_at,
    perspective,
    quat_to_mat4,
    rotation_y,
    slerp,
    to_gl,
    translation,
    trs_to_mat4,
)


def test_translation_moves_point() -> None:
    p = translation((1.0, 2.0, 3.0)) @ np.array([0.0, 0.0, 0.0, 1.0])
    assert np.allclose(p[:3], [1.0, 2.0, 3.0])


def test_rotation_y_quarter_turn() -> None:
    p = rotation_y(math.pi / 2) @ np.array([0.0, 0.0, -1.0, 1.0])
    assert np.allclose(p[:3], [-1.0, 0.0, 0.0], atol=1e-12)


def test_quat_identity_is_identity_matrix() -> None:
    assert np.allclose(quat_to_mat4(IDENTITY_QUAT), identity())


def test_quat_half_turn_y() -> None:
    q = (0.0, math.sin(math.pi / 4), 0.0, math.cos(math.pi / 4))
    assert np.allclose(quat_to_mat4(q), rotation_y(math.pi / 2), atol=1e-12)


def test_trs_order_scales_before_rotating() -> None:
    m = trs_to_mat4((0.0, 0.0, 0.0), IDENTITY_QUAT, (2.0, 2.0, 2.0))
    p = m @ np.array([1.0, 0.0, 0.0, 1.0])
    assert np.allclose(p[:3], [2.0, 0.0, 0.0])


def test_look_at_puts_target_on_negative_z() -> None:
    view = look_at((0.0, 0.0, 5.0), (0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    target_in_view = view @ np.array([0.0, 0.0, 0.0, 1.0])
    assert np.allclose(target_in_view[:3], [0.0, 0.0, -5.0], atol=1e-12)


def test_perspective_maps_near_and_far_to_clip_bounds() -> None:
    proj = perspective(math.radians(60.0), 16 / 9, 0.1, 100.0)
    near = proj @ np.array([0.0, 0.0, -0.1, 1.0])
    far = proj @ np.array([0.0, 0.0, -100.0, 1.0])
    assert math.isclose(near[2] / near[3], -1.0, abs_tol=1e-9)
    assert math.isclose(far[2] / far[3], 1.0, abs_tol=1e-9)


def test_slerp_endpoints_and_midpoint() -> None:
    a = IDENTITY_QUAT
    b = (0.0, math.sin(math.pi / 4), 0.0, math.cos(math.pi / 4))  # 90° em Y
    assert np.allclose(slerp(a, b, 0.0), a)
    assert np.allclose(slerp(a, b, 1.0), b)
    mid = slerp(a, b, 0.5)  # 45° em Y
    expected = (0.0, math.sin(math.pi / 8), 0.0, math.cos(math.pi / 8))
    assert np.allclose(mid, expected, atol=1e-12)


def test_slerp_takes_shortest_path() -> None:
    b = (0.0, math.sin(math.pi / 4), 0.0, math.cos(math.pi / 4))
    negated = (-b[0], -b[1], -b[2], -b[3])  # mesma rotação, hemisfério oposto
    mid_direct = np.array(slerp(IDENTITY_QUAT, b, 0.5))
    mid_negated = np.array(slerp(IDENTITY_QUAT, negated, 0.5))
    assert np.allclose(np.abs(mid_direct), np.abs(mid_negated), atol=1e-12)


def test_to_gl_is_column_major_float32() -> None:
    m = translation((1.0, 2.0, 3.0))
    data = np.frombuffer(to_gl(m), dtype=np.float32).reshape(4, 4)
    assert np.allclose(data[3, :3], [1.0, 2.0, 3.0])

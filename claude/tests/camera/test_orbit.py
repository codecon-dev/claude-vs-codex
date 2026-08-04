"""Câmera orbital (pura)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from gta_base.camera.orbit import OrbitCamera, eye_position, orbit, view_matrix
from gta_base.config import CAMERA_HEIGHT_OFFSET, CAMERA_PITCH_LIMIT


def test_orbit_accumulates_yaw() -> None:
    camera = orbit(OrbitCamera(yaw=0.0), delta_yaw=0.5, delta_pitch=0.0)
    assert camera.yaw == pytest.approx(0.5)


def test_orbit_clamps_pitch() -> None:
    camera = orbit(OrbitCamera(pitch=0.0), delta_yaw=0.0, delta_pitch=99.0)
    assert camera.pitch == CAMERA_PITCH_LIMIT
    camera = orbit(camera, delta_yaw=0.0, delta_pitch=-99.0)
    assert camera.pitch == -CAMERA_PITCH_LIMIT


def test_orbit_returns_new_instance() -> None:
    original = OrbitCamera()
    orbit(original, 1.0, 1.0)
    assert original == OrbitCamera()


def test_eye_keeps_distance_from_target() -> None:
    camera = OrbitCamera(yaw=1.2, pitch=0.4, distance=4.0)
    target = (2.0, 0.0, -3.0)
    eye = eye_position(camera, target)
    distance = math.dist(eye, target)
    assert distance == pytest.approx(4.0)


def test_view_matrix_centers_target() -> None:
    """O alvo (tronco do personagem) deve estar no eixo -Z da view."""
    camera = OrbitCamera(yaw=0.7, pitch=0.2)
    position = (5.0, 0.0, 1.0)
    view = view_matrix(camera, position)
    target = np.array(
        [position[0], position[1] + CAMERA_HEIGHT_OFFSET, position[2], 1.0]
    )
    in_view = view @ target
    assert in_view[0] == pytest.approx(0.0, abs=1e-9)
    assert in_view[1] == pytest.approx(0.0, abs=1e-9)
    assert in_view[2] == pytest.approx(-camera.distance)

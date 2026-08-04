"""Câmera orbital de terceira pessoa (puro: estado -> novo estado / matriz)."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from gta_base.config import (
    CAMERA_DISTANCE,
    CAMERA_HEIGHT_OFFSET,
    CAMERA_PITCH_LIMIT,
)
from gta_base.core.math3d import Mat4, Vec3, look_at


@dataclass(frozen=True, slots=True)
class OrbitCamera:
    yaw: float = 0.0
    pitch: float = 0.3
    distance: float = CAMERA_DISTANCE


def orbit(camera: OrbitCamera, delta_yaw: float, delta_pitch: float) -> OrbitCamera:
    """Aplica movimento do mouse; pitch fica dentro do limite de conforto."""
    pitch = max(
        -CAMERA_PITCH_LIMIT, min(CAMERA_PITCH_LIMIT, camera.pitch + delta_pitch)
    )
    return replace(camera, yaw=camera.yaw + delta_yaw, pitch=pitch)


def eye_position(camera: OrbitCamera, target: Vec3) -> Vec3:
    """Posição da câmera na esfera em volta do alvo."""
    horizontal = camera.distance * math.cos(camera.pitch)
    return (
        target[0] + horizontal * math.sin(camera.yaw),
        target[1] + camera.distance * math.sin(camera.pitch),
        target[2] + horizontal * math.cos(camera.yaw),
    )


def view_matrix(
    camera: OrbitCamera,
    character_position: Vec3,
    height_offset: float = CAMERA_HEIGHT_OFFSET,
) -> Mat4:
    """Olha para o alvo (tronco do personagem ou carro), orbitando em volta."""
    target: Vec3 = (
        character_position[0],
        character_position[1] + height_offset,
        character_position[2],
    )
    return look_at(eye_position(camera, target), target, (0.0, 1.0, 0.0))

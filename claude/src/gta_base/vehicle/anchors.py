"""Âncoras do banco e da porta no mundo, e a pose da transição (Q7, puro).

O asset do carro não tem banco nem interior (prompt2.md §2.1): as âncoras são
constantes de projeto no espaço do carro (frente +Z, esquerda +X). A transição
entrar/sair é *in-place* (decisions.md Q7): o clipe fica sem root motion e o
personagem é posicionado por código, interpolando porta → banco.
"""

from __future__ import annotations

import math

from gta_base.config import DRIVER_DOOR_OFFSET, DRIVER_SEAT_OFFSET
from gta_base.core.math3d import Vec3
from gta_base.vehicle.model import VehicleState


def car_space_to_world(vehicle: VehicleState, offset: Vec3) -> Vec3:
    """Aplica rotação Y (heading) + translação do carro a um ponto local."""
    sin_h, cos_h = math.sin(vehicle.heading), math.cos(vehicle.heading)
    x, y, z = offset
    return (
        vehicle.position[0] + x * cos_h + z * sin_h,
        vehicle.position[1] + y,
        vehicle.position[2] - x * sin_h + z * cos_h,
    )


def door_world_position(vehicle: VehicleState) -> Vec3:
    return car_space_to_world(vehicle, DRIVER_DOOR_OFFSET)


def seat_world_position(vehicle: VehicleState) -> Vec3:
    return car_space_to_world(vehicle, DRIVER_SEAT_OFFSET)


def distance_to_door(position: Vec3, vehicle: VehicleState) -> float:
    door = door_world_position(vehicle)
    return math.hypot(position[0] - door[0], position[2] - door[2])


def transition_pose(
    vehicle: VehicleState, alpha: float, *, entering: bool
) -> tuple[Vec3, float]:
    """(posição, heading) do personagem durante a transição.

    `alpha` ∈ [0,1] é o progresso do clipe; entrando vai porta → banco, saindo
    o inverso. O heading é o do carro durante toda a transição — o giro do
    corpo até o banco está no próprio clipe.
    """
    progress = min(1.0, max(0.0, alpha))
    if not entering:
        progress = 1.0 - progress
    door = door_world_position(vehicle)
    seat = seat_world_position(vehicle)
    position: Vec3 = (
        door[0] + (seat[0] - door[0]) * progress,
        door[1] + (seat[1] - door[1]) * progress,
        door[2] + (seat[2] - door[2]) * progress,
    )
    return position, vehicle.heading

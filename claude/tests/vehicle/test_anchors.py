"""Âncoras e pose da transição porta → banco (decisions.md Q7)."""

from __future__ import annotations

import math

import pytest

from gta_base.config import DRIVER_DOOR_OFFSET
from gta_base.vehicle.anchors import (
    car_space_to_world,
    distance_to_door,
    door_world_position,
    seat_world_position,
    transition_pose,
)
from gta_base.vehicle.model import VehicleState


def _vehicle(position=(0.0, 0.0, 0.0), heading=0.0) -> VehicleState:
    return VehicleState(
        position=position, heading=heading, speed=0.0, steer=0.0, wheel_spin=0.0
    )


def test_identity_heading_keeps_offsets() -> None:
    vehicle = _vehicle(position=(1.0, 0.0, 2.0))
    door = door_world_position(vehicle)
    assert door == pytest.approx(
        (
            1.0 + DRIVER_DOOR_OFFSET[0],
            DRIVER_DOOR_OFFSET[1],
            2.0 + DRIVER_DOOR_OFFSET[2],
        )
    )


def test_rotation_quarter_turn_maps_left_to_forward() -> None:
    # heading = π/2: a frente do carro aponta para +X; a esquerda (+X local)
    # passa a apontar para -Z.
    vehicle = _vehicle(heading=math.pi / 2.0)
    world = car_space_to_world(vehicle, (1.0, 0.0, 0.0))
    assert world == pytest.approx((0.0, 0.0, -1.0), abs=1e-12)


def test_distance_to_door_is_planar() -> None:
    vehicle = _vehicle()
    door = door_world_position(vehicle)
    assert distance_to_door((door[0], 5.0, door[2]), vehicle) == pytest.approx(0.0)


def test_transition_goes_door_to_seat_and_back() -> None:
    vehicle = _vehicle(position=(3.0, 0.0, -1.0), heading=0.7)
    door = door_world_position(vehicle)
    seat = seat_world_position(vehicle)

    start, heading = transition_pose(vehicle, 0.0, entering=True)
    end, _ = transition_pose(vehicle, 1.0, entering=True)
    assert start == pytest.approx(door)
    assert end == pytest.approx(seat)
    assert heading == vehicle.heading

    out_start, _ = transition_pose(vehicle, 0.0, entering=False)
    out_end, _ = transition_pose(vehicle, 1.0, entering=False)
    assert out_start == pytest.approx(seat)
    assert out_end == pytest.approx(door)


def test_transition_alpha_is_clamped() -> None:
    vehicle = _vehicle()
    below, _ = transition_pose(vehicle, -1.0, entering=True)
    above, _ = transition_pose(vehicle, 2.0, entering=True)
    assert below == pytest.approx(door_world_position(vehicle))
    assert above == pytest.approx(seat_world_position(vehicle))

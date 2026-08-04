"""Portão da fase 9: saturações, raio de curva e estabilidade do modelo Q8."""

from __future__ import annotations

import math

from gta_base.config import (
    CAR_MAX_REVERSE_SPEED,
    CAR_MAX_SPEED,
    CAR_MAX_STEER,
    CAR_WHEELBASE,
)
from gta_base.core.math3d import Vec3
from gta_base.input.intent import MoveIntent
from gta_base.vehicle.model import (
    INITIAL_VEHICLE_STATE,
    VehicleState,
    max_steer_for_speed,
    update_vehicle,
)

FORWARD = MoveIntent(forward=1.0, strafe=0.0, run=False)
BACKWARD = MoveIntent(forward=-1.0, strafe=0.0, run=False)
LEFT = MoveIntent(forward=0.0, strafe=-1.0, run=False)
IDLE = MoveIntent(forward=0.0, strafe=0.0, run=False)
DT = 1.0 / 60.0


def _drive(
    state: VehicleState, intent: MoveIntent, seconds: float, dt: float = DT
) -> VehicleState:
    steps = round(seconds / dt)
    for _ in range(steps):
        state = update_vehicle(state, intent, dt)
    return state


def test_accelerates_and_saturates_at_max_speed() -> None:
    state = _drive(INITIAL_VEHICLE_STATE, FORWARD, seconds=10.0)
    assert state.speed == CAR_MAX_SPEED
    assert state.position != INITIAL_VEHICLE_STATE.position


def test_brakes_to_stop_then_reverses_and_saturates() -> None:
    fast = _drive(INITIAL_VEHICLE_STATE, FORWARD, seconds=5.0)
    state = _drive(fast, BACKWARD, seconds=10.0)
    assert state.speed == -CAR_MAX_REVERSE_SPEED


def test_coasts_to_zero_without_input() -> None:
    moving = _drive(INITIAL_VEHICLE_STATE, FORWARD, seconds=2.0)
    stopped = _drive(moving, IDLE, seconds=10.0)
    assert stopped.speed == 0.0


def test_steer_saturates_at_low_speed_and_shrinks_at_high_speed() -> None:
    assert max_steer_for_speed(0.0) == CAR_MAX_STEER
    assert max_steer_for_speed(1.0) == CAR_MAX_STEER
    assert max_steer_for_speed(CAR_MAX_SPEED) < math.radians(3.0)
    parked = _drive(INITIAL_VEHICLE_STATE, LEFT, seconds=2.0)
    assert parked.steer == CAR_MAX_STEER  # rampa chega ao máximo e satura


def test_turning_radius_matches_wheelbase_geometry() -> None:
    """Meia-volta a esterço cheio: diâmetro do círculo ≈ 2·L/tan(δ)."""
    speed = 3.0
    state = VehicleState(
        position=(0.0, 0.0, 0.0),
        heading=0.0,
        speed=speed,
        steer=CAR_MAX_STEER,
        wheel_spin=0.0,
    )
    start: Vec3 = state.position
    turned = 0.0
    while turned < math.pi:
        previous = state.heading
        state = update_vehicle(state, LEFT, DT)
        # trava a velocidade para isolar a cinemática do esterço
        state = VehicleState(
            position=state.position,
            heading=state.heading,
            speed=speed,
            steer=state.steer,
            wheel_spin=state.wheel_spin,
        )
        turned += state.heading - previous
    diameter = math.hypot(state.position[0] - start[0], state.position[2] - start[2])
    expected = 2.0 * CAR_WHEELBASE / math.tan(CAR_MAX_STEER)
    assert abs(diameter - expected) / expected < 0.05, (diameter, expected)


def test_result_is_stable_across_dt() -> None:
    intent = MoveIntent(forward=1.0, strafe=-0.6, run=False)
    coarse = _drive(INITIAL_VEHICLE_STATE, intent, seconds=2.0, dt=1.0 / 30.0)
    fine = _drive(INITIAL_VEHICLE_STATE, intent, seconds=2.0, dt=1.0 / 120.0)
    distance = math.hypot(
        coarse.position[0] - fine.position[0], coarse.position[2] - fine.position[2]
    )
    assert distance < 0.35, distance


def test_wheel_spin_follows_speed_sign() -> None:
    forward = _drive(INITIAL_VEHICLE_STATE, FORWARD, seconds=1.0)
    assert forward.wheel_spin > 0.0
    reverse = _drive(INITIAL_VEHICLE_STATE, BACKWARD, seconds=1.0)
    assert reverse.wheel_spin < 0.0

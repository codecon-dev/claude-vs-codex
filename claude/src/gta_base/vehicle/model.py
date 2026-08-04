"""Modelo de condução: bicicleta cinemática pura (docs/decisions.md Q8).

`(estado, intenção, dt) -> estado`, sem forças nem contatos: o carro roda num
plano y=0. Cinemática: `heading' = v/L·tan(δ)`, `posição' = forward·v`. O
esterço caminha ao alvo em rampa (CAR_STEER_RATE) e o alvo é saturado pelo
limite de aceleração lateral `atan(L·a_lat/v²)` — a mitigação padrão para o
modelo cinemático continuar válido em velocidade (Polack et al.; DigitalRune).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Final

from gta_base.config import (
    CAR_ACCELERATION,
    CAR_BRAKE_DECELERATION,
    CAR_COAST_DECELERATION,
    CAR_LATERAL_ACCEL_MAX,
    CAR_MAX_REVERSE_SPEED,
    CAR_MAX_SPEED,
    CAR_MAX_STEER,
    CAR_START_HEADING,
    CAR_START_POSITION,
    CAR_STEER_RATE,
    CAR_WHEEL_RADIUS,
    CAR_WHEELBASE,
)
from gta_base.core.math3d import Vec3
from gta_base.input.intent import MoveIntent


@dataclass(frozen=True, slots=True)
class VehicleState:
    position: Vec3
    heading: float  # yaw (rad); frente = (sin h, 0, cos h), como o personagem
    speed: float  # m/s, positivo para frente
    steer: float  # rad, positivo para a esquerda
    wheel_spin: float  # rad acumulados de rolagem (decisions.md Q10)


INITIAL_VEHICLE_STATE: Final[VehicleState] = VehicleState(
    position=CAR_START_POSITION,
    heading=CAR_START_HEADING,
    speed=0.0,
    steer=0.0,
    wheel_spin=0.0,
)


def max_steer_for_speed(speed: float) -> float:
    """Esterço máximo que mantém a aceleração lateral v²·tan(δ)/L limitada."""
    v_squared = speed * speed
    if v_squared <= 0.0:
        return CAR_MAX_STEER
    return min(
        CAR_MAX_STEER, math.atan(CAR_WHEELBASE * CAR_LATERAL_ACCEL_MAX / v_squared)
    )


def _advance_speed(speed: float, throttle: float, dt: float) -> float:
    if throttle > 0.0:
        if speed < 0.0:  # freando a ré
            return min(0.0, speed + CAR_BRAKE_DECELERATION * dt)
        return min(CAR_MAX_SPEED, speed + CAR_ACCELERATION * throttle * dt)
    if throttle < 0.0:
        if speed > 0.0:  # freando
            return max(0.0, speed - CAR_BRAKE_DECELERATION * dt)
        return max(
            CAR_MAX_REVERSE_SPEED * throttle, speed + CAR_ACCELERATION * throttle * dt
        )
    # Sem entrada: decai rumo a zero.
    if speed > 0.0:
        return max(0.0, speed - CAR_COAST_DECELERATION * dt)
    return min(0.0, speed + CAR_COAST_DECELERATION * dt)


def _advance_steer(steer: float, steer_input: float, speed: float, dt: float) -> float:
    target = steer_input * max_steer_for_speed(abs(speed))
    step = CAR_STEER_RATE * dt
    return steer + max(-step, min(step, target - steer))


def update_vehicle(state: VehicleState, intent: MoveIntent, dt: float) -> VehicleState:
    """Um passo de simulação do carro. Puro; W/S = acelerador, A/D = volante."""
    speed = _advance_speed(state.speed, intent.forward, dt)
    steer = _advance_steer(state.steer, -intent.strafe, speed, dt)
    heading = state.heading + speed / CAR_WHEELBASE * math.tan(steer) * dt
    position: Vec3 = (
        state.position[0] + math.sin(heading) * speed * dt,
        state.position[1],
        state.position[2] + math.cos(heading) * speed * dt,
    )
    return VehicleState(
        position=position,
        heading=heading,
        speed=speed,
        steer=steer,
        wheel_spin=state.wheel_spin + speed / CAR_WHEEL_RADIUS * dt,
    )

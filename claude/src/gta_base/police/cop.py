"""Máquina de estados e perseguição de um policial (puro; decisions.md D11/Q19).

`SPAWNING → CHASING → SHOOTING → DYING → DEAD`, com movimento por steering
mínimo de Reynolds (seek ao jogador + separation 1/r dos vizinhos) integrado
explicitamente por `dt` no plano y=0. As durações de clipe chegam por
parâmetro — o núcleo não lê GLB (mesmo padrão de `core/possession.py`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from enum import StrEnum

from gta_base.config import (
    COP_RUN_SPEED,
    COP_SEPARATION_RADIUS,
    COP_SEPARATION_WEIGHT,
    COP_SHOOT_COOLDOWN,
    COP_SHOOT_RANGE,
)
from gta_base.core.math3d import Vec3


class CopMode(StrEnum):
    SPAWNING = "spawning"
    CHASING = "chasing"
    SHOOTING = "shooting"
    DYING = "dying"
    DEAD = "dead"


ALIVE_MODES = frozenset({CopMode.SPAWNING, CopMode.CHASING, CopMode.SHOOTING})


@dataclass(frozen=True, slots=True)
class Cop:
    position: Vec3
    heading: float = 0.0
    mode: CopMode = CopMode.SPAWNING
    timer: float = 0.0  # tempo decorrido no modo corrente
    shoot_cooldown: float = 0.0  # em SHOOTING: tempo até o próximo disparo

    @property
    def is_alive(self) -> bool:
        return self.mode in ALIVE_MODES


def _distance_xz(a: Vec3, b: Vec3) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def _chase_velocity(cop: Cop, target: Vec3, others: tuple[Vec3, ...]) -> Vec3:
    """seek + separation (Reynolds, decisions.md Q19), saturado em RUN_SPEED."""
    dx, dz = target[0] - cop.position[0], target[2] - cop.position[2]
    distance = math.hypot(dx, dz)
    if distance > 1e-9:
        vx, vz = dx / distance * COP_RUN_SPEED, dz / distance * COP_RUN_SPEED
    else:
        vx, vz = 0.0, 0.0
    for other in others:
        ox, oz = cop.position[0] - other[0], cop.position[2] - other[2]
        r = math.hypot(ox, oz)
        if r < 1e-9 or r > COP_SEPARATION_RADIUS:
            continue
        vx += ox / r / r * COP_SEPARATION_WEIGHT
        vz += oz / r / r * COP_SEPARATION_WEIGHT
    speed = math.hypot(vx, vz)
    if speed > COP_RUN_SPEED:
        vx, vz = vx / speed * COP_RUN_SPEED, vz / speed * COP_RUN_SPEED
    return (vx, 0.0, vz)


def _face(cop: Cop, target: Vec3) -> float:
    dx, dz = target[0] - cop.position[0], target[2] - cop.position[2]
    if abs(dx) < 1e-9 and abs(dz) < 1e-9:
        return cop.heading
    return math.atan2(dx, dz)


def update_cop(
    cop: Cop,
    player_position: Vec3,
    others: tuple[Vec3, ...],
    dying_duration: float,
    dt: float,
) -> tuple[Cop, bool]:
    """Um passo puro. Retorna (novo estado, disparou neste passo?)."""
    match cop.mode:
        case CopMode.SPAWNING:
            # Existe alvo (a posição do jogador sempre chega) -> persegue.
            return replace(cop, mode=CopMode.CHASING, timer=0.0), False
        case CopMode.CHASING:
            if _distance_xz(cop.position, player_position) <= COP_SHOOT_RANGE:
                return (
                    replace(
                        cop,
                        mode=CopMode.SHOOTING,
                        timer=0.0,
                        shoot_cooldown=0.0,
                        heading=_face(cop, player_position),
                    ),
                    False,
                )
            vx, _, vz = _chase_velocity(cop, player_position, others)
            position = (
                cop.position[0] + vx * dt,
                cop.position[1],
                cop.position[2] + vz * dt,
            )
            heading = math.atan2(vx, vz) if (vx, vz) != (0.0, 0.0) else cop.heading
            return (
                replace(cop, position=position, heading=heading, timer=cop.timer + dt),
                False,
            )
        case CopMode.SHOOTING:
            if _distance_xz(cop.position, player_position) > COP_SHOOT_RANGE:
                return replace(cop, mode=CopMode.CHASING, timer=0.0), False
            cooldown = cop.shoot_cooldown - dt
            fired = cooldown <= 0.0
            if fired:
                cooldown += COP_SHOOT_COOLDOWN
            return (
                replace(
                    cop,
                    heading=_face(cop, player_position),
                    timer=cop.timer + dt,
                    shoot_cooldown=cooldown,
                ),
                fired,
            )
        case CopMode.DYING:
            timer = cop.timer + dt
            if timer >= dying_duration:
                return replace(cop, mode=CopMode.DEAD, timer=0.0), False
            return replace(cop, timer=timer), False
        case CopMode.DEAD:
            return replace(cop, timer=cop.timer + dt), False


def kill(cop: Cop) -> Cop:
    """Um acerto mata (COP_HITS_TO_KILL = 1): vivo -> DYING; senão intacto."""
    if not cop.is_alive:
        return cop
    return replace(cop, mode=CopMode.DYING, timer=0.0, shoot_cooldown=0.0)

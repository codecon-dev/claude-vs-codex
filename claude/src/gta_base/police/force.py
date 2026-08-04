"""Perseguição, spawn e nível de procurado (puro; prompt4.md §4, decisions Q21).

As quatro leituras da §4 são o contrato: o primeiro tiro arma a perseguição
(que não desarma); um acerto mata; cada morte gera dois novos policiais e
incrementa `wanted` em 1; o teto vale para VIVOS simultâneos e `wanted` não
tem teto. Aleatoriedade por semente explícita (D13) — nada de `random` global.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from gta_base.config import (
    COP_INITIAL_SPAWN,
    COP_MAX_ALIVE,
    COP_SPAWN_FOV_HALF_ANGLE,
    COP_SPAWN_MAX_DISTANCE,
    COP_SPAWN_MIN_DISTANCE,
    COP_SPAWN_PER_DEATH,
)
from gta_base.core.math3d import Vec3
from gta_base.police.cop import Cop, kill, update_cop

_TWO_PI = 2.0 * math.pi


@dataclass(frozen=True, slots=True)
class PoliceForce:
    active: bool = False  # armou com o primeiro tiro; não desarma (§4)
    wanted: int = 0  # número de mortes, sem teto
    spawned_total: int = 0  # sequência determinística do PRNG semeado
    cops: tuple[Cop, ...] = ()

    @property
    def alive_count(self) -> int:
        return sum(1 for cop in self.cops if cop.is_alive)


INITIAL_POLICE_FORCE = PoliceForce()


def _hash01(seed: int, index: int) -> float:
    """[0, 1) determinístico (mistura estilo splitmix64) — semente injetada."""
    x = (seed * 0x9E3779B97F4A7C15 + index * 0xBF58476D1CE4E5B9) & (2**64 - 1)
    x ^= x >> 30
    x = (x * 0xBF58476D1CE4E5B9) & (2**64 - 1)
    x ^= x >> 27
    return (x >> 11) / float(2**53)


def spawn_position(
    seed: int, index: int, player_position: Vec3, camera_yaw: float
) -> Vec3:
    """Anel de 15-25 m, fora do cone de visão da câmera (decisions.md Q21).

    A câmera orbital olha o jogador na direção `camera_yaw + π` (ver
    camera/orbit.eye_position); o spawn evita ±FOV_HALF em volta dela.
    """
    forward = camera_yaw + math.pi
    span = _TWO_PI - 2.0 * COP_SPAWN_FOV_HALF_ANGLE
    angle = forward + COP_SPAWN_FOV_HALF_ANGLE + _hash01(seed, 2 * index) * span
    distance = COP_SPAWN_MIN_DISTANCE + _hash01(seed, 2 * index + 1) * (
        COP_SPAWN_MAX_DISTANCE - COP_SPAWN_MIN_DISTANCE
    )
    return (
        player_position[0] + math.sin(angle) * distance,
        0.0,
        player_position[2] + math.cos(angle) * distance,
    )


def _spawn(
    force: PoliceForce,
    count: int,
    player_position: Vec3,
    camera_yaw: float,
    seed: int,
) -> PoliceForce:
    room = COP_MAX_ALIVE - force.alive_count
    to_spawn = max(0, min(count, room))
    fresh: list[Cop] = []
    for offset in range(to_spawn):
        index = force.spawned_total + offset
        position = spawn_position(seed, index, player_position, camera_yaw)
        dx = player_position[0] - position[0]
        dz = player_position[2] - position[2]
        fresh.append(Cop(position=position, heading=math.atan2(dx, dz)))
    return replace(
        force,
        cops=force.cops + tuple(fresh),
        spawned_total=force.spawned_total + to_spawn,
    )


def player_fired(
    force: PoliceForce, player_position: Vec3, camera_yaw: float, seed: int
) -> PoliceForce:
    """O primeiro disparo do jogador arma a perseguição; os demais não mudam."""
    if force.active:
        return force
    return _spawn(
        replace(force, active=True),
        COP_INITIAL_SPAWN,
        player_position,
        camera_yaw,
        seed,
    )


def register_kill(
    force: PoliceForce,
    cop_index: int,
    player_position: Vec3,
    camera_yaw: float,
    seed: int,
) -> PoliceForce:
    """Acerto (1 tiro mata): DYING, `wanted` +1 e dois novos até o teto."""
    victim = force.cops[cop_index]
    if not victim.is_alive:
        return force
    cops = (
        *force.cops[:cop_index],
        kill(victim),
        *force.cops[cop_index + 1 :],
    )
    force = replace(force, cops=cops, wanted=force.wanted + 1)
    return _spawn(force, COP_SPAWN_PER_DEATH, player_position, camera_yaw, seed)


def update_force(
    force: PoliceForce,
    player_position: Vec3,
    dying_duration: float,
    dt: float,
) -> tuple[PoliceForce, tuple[Vec3, ...]]:
    """Avança todos os policiais; retorna as posições de onde saíram tiros."""
    positions = [
        (index, cop.position) for index, cop in enumerate(force.cops) if cop.is_alive
    ]
    updated: list[Cop] = []
    shot_origins: list[Vec3] = []
    for index, cop in enumerate(force.cops):
        others = tuple(p for j, p in positions if j != index)
        cop, fired = update_cop(cop, player_position, others, dying_duration, dt)
        if fired:
            shot_origins.append(cop.position)
        updated.append(cop)
    return replace(force, cops=tuple(updated)), tuple(shot_origins)

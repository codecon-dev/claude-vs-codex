"""Portão POL-4: spawn, teto de vivos e nível de procurado (contrato da §4)."""

from __future__ import annotations

import math

from gta_base.config import (
    COP_MAX_ALIVE,
    COP_SPAWN_FOV_HALF_ANGLE,
    COP_SPAWN_MAX_DISTANCE,
    COP_SPAWN_MIN_DISTANCE,
)
from gta_base.police.force import (
    INITIAL_POLICE_FORCE,
    PoliceForce,
    player_fired,
    register_kill,
    spawn_position,
    update_force,
)

SEED = 42
PLAYER = (0.0, 0.0, 0.0)
CAMERA_YAW = 0.7
DYING = 2.6


def _armed() -> PoliceForce:
    return player_fired(INITIAL_POLICE_FORCE, PLAYER, CAMERA_YAW, SEED)


def test_no_shot_no_cops() -> None:
    force, shots = update_force(INITIAL_POLICE_FORCE, PLAYER, DYING, 0.1)
    assert not force.active
    assert force.cops == ()
    assert shots == ()


def test_first_shot_arms_the_pursuit() -> None:
    force = _armed()
    assert force.active
    assert force.alive_count == 2
    again = player_fired(force, PLAYER, CAMERA_YAW, SEED)
    assert again == force, "disparos seguintes não rearmam nem duplicam"


def test_each_kill_spawns_two_and_raises_wanted_by_one() -> None:
    force = _armed()
    force = register_kill(force, 0, PLAYER, CAMERA_YAW, SEED)
    assert force.wanted == 1
    assert force.alive_count == 1 + 2  # morreu 1 dos 2, nasceram 2
    assert len(force.cops) == 4  # o DYING permanece na cena (D11)


def test_kill_on_dead_cop_changes_nothing() -> None:
    force = register_kill(_armed(), 0, PLAYER, CAMERA_YAW, SEED)
    again = register_kill(force, 0, PLAYER, CAMERA_YAW, SEED)
    assert again == force


def test_alive_saturates_at_cap_but_wanted_does_not() -> None:
    force = _armed()
    for _ in range(150):
        force = register_kill(force, _first_alive(force), PLAYER, CAMERA_YAW, SEED)
    assert force.wanted == 150, "wanted é o número de mortes, sem teto"
    assert force.alive_count <= COP_MAX_ALIVE
    # +1 vivo por morte até o teto: com 150 mortes o teto foi atingido.
    assert force.alive_count == COP_MAX_ALIVE


def _first_alive(force: PoliceForce) -> int:
    return next(i for i, cop in enumerate(force.cops) if cop.is_alive)


def test_spawn_respects_ring_and_camera_cone() -> None:
    for index in range(200):
        x, y, z = spawn_position(SEED, index, PLAYER, CAMERA_YAW)
        assert y == 0.0
        distance = math.hypot(x, z)
        assert COP_SPAWN_MIN_DISTANCE <= distance <= COP_SPAWN_MAX_DISTANCE
        # fora do cone de visão: ângulo até o forward da câmera > FOV_HALF
        forward = CAMERA_YAW + math.pi
        angle = math.atan2(x, z)
        deviation = abs((angle - forward + math.pi) % (2 * math.pi) - math.pi)
        assert deviation >= COP_SPAWN_FOV_HALF_ANGLE - 1e-9


def test_spawn_is_deterministic_by_seed() -> None:
    a = spawn_position(SEED, 7, PLAYER, CAMERA_YAW)
    b = spawn_position(SEED, 7, PLAYER, CAMERA_YAW)
    c = spawn_position(SEED + 1, 7, PLAYER, CAMERA_YAW)
    assert a == b
    assert a != c


def test_update_force_reports_cop_shots() -> None:
    force = _armed()
    # dois passos: SPAWNING->CHASING e correr até o alcance leva tempo;
    # teleporta um policial para perto para forçar SHOOTING.
    force, _ = update_force(force, PLAYER, DYING, 0.05)
    from dataclasses import replace

    close = replace(force.cops[0], position=(3.0, 0.0, 0.0))
    force = replace(force, cops=(close, *force.cops[1:]))
    force, _ = update_force(force, PLAYER, DYING, 0.05)  # CHASING -> SHOOTING
    force, shots = update_force(force, PLAYER, DYING, 0.05)  # dispara
    assert len(shots) == 1
    assert shots[0][0] == 3.0

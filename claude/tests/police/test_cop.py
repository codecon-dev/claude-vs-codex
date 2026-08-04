"""Portão POL-3: máquina de estados do policial e perseguição, puras."""

from __future__ import annotations

import math

import pytest

from gta_base.config import COP_RUN_SPEED, COP_SHOOT_COOLDOWN, COP_SHOOT_RANGE
from gta_base.police.cop import Cop, CopMode, kill, update_cop

DYING_DURATION = 2.6  # duração medida do clipe dying (prompt4.md §2.1)
PLAYER = (0.0, 0.0, 0.0)


def step(cop: Cop, dt: float = 0.1, player=PLAYER, others=()) -> tuple[Cop, bool]:
    return update_cop(cop, player, tuple(others), DYING_DURATION, dt)


def test_spawning_starts_chasing_when_target_exists() -> None:
    cop, fired = step(Cop(position=(20.0, 0.0, 0.0)))
    assert cop.mode is CopMode.CHASING
    assert not fired


def test_chasing_moves_toward_player_at_run_speed() -> None:
    cop = Cop(position=(20.0, 0.0, 0.0), mode=CopMode.CHASING)
    before = cop.position
    cop, _ = step(cop, dt=1.0)
    moved = math.hypot(cop.position[0] - before[0], cop.position[2] - before[2])
    assert moved == pytest.approx(COP_RUN_SPEED, rel=1e-6)
    assert cop.position[0] < before[0], "andou na direção do jogador"


def test_chasing_switches_to_shooting_within_range() -> None:
    cop = Cop(position=(COP_SHOOT_RANGE - 0.5, 0.0, 0.0), mode=CopMode.CHASING)
    cop, _ = step(cop)
    assert cop.mode is CopMode.SHOOTING


def test_shooting_fires_on_cadence() -> None:
    cop = Cop(position=(5.0, 0.0, 0.0), mode=CopMode.SHOOTING)
    cop, fired = step(cop, dt=0.05)
    assert fired, "primeiro disparo sai imediatamente"
    cop, fired = step(cop, dt=0.05)
    assert not fired, "cadência satura dentro do ciclo do clipe"
    total, shots = 0.0, 0
    while total < COP_SHOOT_COOLDOWN + 0.1:
        cop, fired = step(cop, dt=0.1)
        total += 0.1
        shots += int(fired)
    assert shots == 1, "exatamente um disparo por ciclo do clipe"


def test_shooting_returns_to_chasing_out_of_range() -> None:
    cop = Cop(position=(5.0, 0.0, 0.0), mode=CopMode.SHOOTING)
    cop, _ = step(cop, player=(50.0, 0.0, 0.0))
    assert cop.mode is CopMode.CHASING


def test_one_hit_kills_and_dying_lasts_exactly_the_clip() -> None:
    cop = kill(Cop(position=(5.0, 0.0, 0.0), mode=CopMode.CHASING))
    assert cop.mode is CopMode.DYING
    cop, _ = step(cop, dt=DYING_DURATION - 0.01)
    assert cop.mode is CopMode.DYING
    cop, _ = step(cop, dt=0.01)
    assert cop.mode is CopMode.DEAD


def test_dead_is_absorbing_and_immune_to_kill() -> None:
    cop = Cop(position=(5.0, 0.0, 0.0), mode=CopMode.DEAD)
    for _ in range(10):
        cop, fired = step(cop, dt=1.0)
        assert cop.mode is CopMode.DEAD
        assert not fired
    assert kill(cop).mode is CopMode.DEAD
    assert kill(Cop(position=(0.0, 0.0, 0.0), mode=CopMode.DYING)).mode is (
        CopMode.DYING
    )


def test_separation_keeps_cops_apart() -> None:
    a = Cop(position=(20.0, 0.0, 0.3), mode=CopMode.CHASING)
    b = Cop(position=(20.0, 0.0, -0.3), mode=CopMode.CHASING)
    for _ in range(20):
        next_a, _ = step(a, dt=0.05, others=[b.position])
        next_b, _ = step(b, dt=0.05, others=[a.position])
        a, b = next_a, next_b
    gap = math.hypot(a.position[0] - b.position[0], a.position[2] - b.position[2])
    assert gap >= 0.6, f"policiais empilhados: {gap:.2f} m"


def test_variable_dt_is_stable_while_chasing() -> None:
    coarse = Cop(position=(20.0, 0.0, 0.0), mode=CopMode.CHASING)
    fine = coarse
    coarse, _ = step(coarse, dt=0.5)
    for _ in range(10):
        fine, _ = step(fine, dt=0.05)
    assert (
        math.hypot(
            coarse.position[0] - fine.position[0],
            coarse.position[2] - fine.position[2],
        )
        < 0.05
    ), "integração diverge de forma grosseira com dt variável"

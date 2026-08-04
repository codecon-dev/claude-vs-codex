"""Portão da fase 16: sacar/guardar, cadência e estabilidade em dt variável."""

from __future__ import annotations

import pytest

from gta_base.config import GUN_FIRE_COOLDOWN
from gta_base.weapon.model import (
    INITIAL_WEAPON_STATE,
    WeaponState,
    holster,
    tick_weapon,
    toggle_holster,
    try_fire,
)


def test_toggle_alternates_armed() -> None:
    drawn = toggle_holster(INITIAL_WEAPON_STATE)
    assert drawn.armed
    assert not toggle_holster(drawn).armed


def test_holster_is_unconditional() -> None:
    drawn = toggle_holster(INITIAL_WEAPON_STATE)
    assert not holster(drawn).armed
    assert not holster(INITIAL_WEAPON_STATE).armed


def test_fire_denied_when_unarmed() -> None:
    state, fired = try_fire(INITIAL_WEAPON_STATE)
    assert not fired
    assert state == INITIAL_WEAPON_STATE


def test_fire_when_armed_sets_cooldown_and_recoil() -> None:
    state, fired = try_fire(toggle_holster(INITIAL_WEAPON_STATE))
    assert fired
    assert state.cooldown == GUN_FIRE_COOLDOWN
    assert state.recoil == 1.0


def test_cadence_saturates_within_same_frame() -> None:
    """Dois disparos no mesmo frame produzem exatamente um."""
    state = toggle_holster(INITIAL_WEAPON_STATE)
    state, first = try_fire(state)
    state, second = try_fire(state)
    assert first and not second


def test_fire_allowed_again_after_cooldown() -> None:
    state, _ = try_fire(toggle_holster(INITIAL_WEAPON_STATE))
    state = tick_weapon(state, GUN_FIRE_COOLDOWN)
    _, fired = try_fire(state)
    assert fired


def test_aim_ramps_up_when_armed_and_down_when_holstered() -> None:
    state = toggle_holster(INITIAL_WEAPON_STATE)
    state = tick_weapon(state, 1.0)
    assert state.aim == 1.0
    state = tick_weapon(toggle_holster(state), 1.0)
    assert state.aim == 0.0


def test_variable_dt_is_stable() -> None:
    """10 passos de 0,05 s equivalem a 1 passo de 0,5 s (rampas lineares)."""
    fired_state, _ = try_fire(toggle_holster(INITIAL_WEAPON_STATE))
    small = fired_state
    for _ in range(10):
        small = tick_weapon(small, 0.05)
    big = tick_weapon(fired_state, 0.5)
    assert small.cooldown == pytest.approx(big.cooldown, abs=1e-9)
    assert small.aim == pytest.approx(big.aim, abs=1e-9)
    assert small.recoil == pytest.approx(big.recoil, abs=1e-9)


def test_state_is_immutable() -> None:
    with pytest.raises(AttributeError):
        WeaponState().armed = True  # type: ignore[misc]

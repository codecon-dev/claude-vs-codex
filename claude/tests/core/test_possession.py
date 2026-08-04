"""Portão da fase 10: transições e travas da máquina de posse (D7)."""

from __future__ import annotations

from gta_base.config import EXIT_MAX_SPEED, INTERACT_RADIUS
from gta_base.core.possession import (
    INITIAL_POSSESSION,
    PlayerMode,
    PossessionState,
    update_possession,
)

ENTER, EXIT = 5.5, 5.833  # durações reais dos clipes (prompt2.md §2.2)
DT = 1.0 / 60.0


def _step(state: PossessionState, **overrides: object) -> PossessionState:
    kwargs: dict[str, object] = {
        "interact": False,
        "distance_to_door": 10.0,
        "vehicle_speed": 0.0,
        "enter_duration": ENTER,
        "exit_duration": EXIT,
        "dt": DT,
    }
    kwargs.update(overrides)
    return update_possession(state, **kwargs)  # type: ignore[arg-type]


def test_interact_out_of_radius_does_not_enter() -> None:
    state = _step(
        INITIAL_POSSESSION, interact=True, distance_to_door=INTERACT_RADIUS + 0.1
    )
    assert state.mode is PlayerMode.ON_FOOT


def test_interact_within_radius_enters() -> None:
    state = _step(
        INITIAL_POSSESSION, interact=True, distance_to_door=INTERACT_RADIUS - 0.5
    )
    assert state.mode is PlayerMode.ENTERING
    assert state.timer == 0.0


def test_no_interact_never_transitions() -> None:
    assert _step(INITIAL_POSSESSION, distance_to_door=0.0).mode is PlayerMode.ON_FOOT
    driving = PossessionState(PlayerMode.DRIVING, 3.0)
    assert _step(driving, vehicle_speed=0.0).mode is PlayerMode.DRIVING


def test_entering_lasts_exactly_the_clip_duration() -> None:
    state = PossessionState(PlayerMode.ENTERING, 0.0)
    elapsed = 0.0
    while state.mode is PlayerMode.ENTERING:
        state = _step(state, interact=True)  # interact ignorado na transição
        elapsed += DT
    assert state.mode is PlayerMode.DRIVING
    assert abs(elapsed - ENTER) <= DT


def test_exit_blocked_while_moving() -> None:
    driving = PossessionState(PlayerMode.DRIVING, 1.0)
    moving = _step(driving, interact=True, vehicle_speed=EXIT_MAX_SPEED + 0.5)
    assert moving.mode is PlayerMode.DRIVING
    stopped = _step(driving, interact=True, vehicle_speed=EXIT_MAX_SPEED / 2.0)
    assert stopped.mode is PlayerMode.EXITING


def test_exiting_returns_on_foot_after_clip_duration() -> None:
    state = PossessionState(PlayerMode.EXITING, 0.0)
    elapsed = 0.0
    while state.mode is PlayerMode.EXITING:
        state = _step(state)
        elapsed += DT
    assert state.mode is PlayerMode.ON_FOOT
    assert abs(elapsed - EXIT) <= DT


def test_full_cycle() -> None:
    state = _step(INITIAL_POSSESSION, interact=True, distance_to_door=1.0)
    for _ in range(int(ENTER / DT) + 2):
        state = _step(state)
    assert state.mode is PlayerMode.DRIVING
    state = _step(state, interact=True, vehicle_speed=0.0)
    for _ in range(int(EXIT / DT) + 2):
        state = _step(state)
    assert state.mode is PlayerMode.ON_FOOT

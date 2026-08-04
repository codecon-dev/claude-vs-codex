"""Portão da fase 5: update puro do jogo e máquina de transição de clipes."""

from __future__ import annotations

import math

import pytest

from gta_base.config import CLIP_FADE_SECONDS, RUN_SPEED, WALK_SPEED, ClipName
from gta_base.core.state import INITIAL_STATE, Gait, GameState, update
from gta_base.input.intent import MoveIntent

STILL = MoveIntent(forward=0.0, strafe=0.0, run=False)
WALK = MoveIntent(forward=1.0, strafe=0.0, run=False)
RUN = MoveIntent(forward=1.0, strafe=0.0, run=True)


def test_idle_stays_put() -> None:
    state = update(INITIAL_STATE, STILL, camera_yaw=0.0, dt=0.016)
    assert state.position == INITIAL_STATE.position
    assert state.gait is Gait.IDLE
    assert state.animation.current is ClipName.NEUTRAL_IDLE


def test_walk_moves_away_from_camera() -> None:
    # Câmera em yaw=0 fica em +Z; andar para frente vai para -Z.
    state = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=1.0)
    assert state.position[0] == pytest.approx(0.0, abs=1e-12)
    assert state.position[2] == pytest.approx(-WALK_SPEED)
    assert state.gait is Gait.WALK


def test_run_is_faster_than_walk() -> None:
    walked = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=1.0)
    ran = update(INITIAL_STATE, RUN, camera_yaw=0.0, dt=1.0)
    assert abs(ran.position[2]) == pytest.approx(RUN_SPEED)
    assert abs(ran.position[2]) > abs(walked.position[2])


def test_heading_faces_movement_direction() -> None:
    state = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=0.016)
    assert state.heading == pytest.approx(math.pi)  # olhando para -Z


def test_strafe_respects_camera_yaw() -> None:
    intent = MoveIntent(forward=0.0, strafe=1.0, run=False)
    state = update(INITIAL_STATE, intent, camera_yaw=0.0, dt=1.0)
    # Câmera em +Z olhando para -Z; a direita dela (forward x up) é +X.
    assert state.position[0] == pytest.approx(WALK_SPEED)
    assert state.position[2] == pytest.approx(0.0, abs=1e-12)


def test_transition_records_previous_clip() -> None:
    state = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=0.016)
    assert state.animation.current is ClipName.WALKING
    assert state.animation.previous is ClipName.NEUTRAL_IDLE
    assert 0.0 < state.animation.blend_alpha < 1.0


def test_transition_completes_after_fade() -> None:
    state = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=0.016)
    state = update(state, WALK, camera_yaw=0.0, dt=CLIP_FADE_SECONDS)
    state = update(state, WALK, camera_yaw=0.0, dt=0.016)
    assert state.animation.previous is None
    assert state.animation.blend_alpha == 1.0


def test_walk_to_run_transition() -> None:
    state = update(INITIAL_STATE, WALK, camera_yaw=0.0, dt=1.0)
    state = update(state, RUN, camera_yaw=0.0, dt=0.016)
    assert state.animation.current is ClipName.RUNNING
    assert state.animation.previous is ClipName.WALKING


def test_clip_time_advances_with_dt() -> None:
    state = update(INITIAL_STATE, STILL, camera_yaw=0.0, dt=0.5)
    state = update(state, STILL, camera_yaw=0.0, dt=0.25)
    assert state.animation.clip_time == pytest.approx(0.75)


def test_update_is_pure() -> None:
    before = GameState(
        position=INITIAL_STATE.position,
        heading=INITIAL_STATE.heading,
        gait=INITIAL_STATE.gait,
        animation=INITIAL_STATE.animation,
    )
    update(INITIAL_STATE, RUN, camera_yaw=1.0, dt=1.0)
    assert before == INITIAL_STATE

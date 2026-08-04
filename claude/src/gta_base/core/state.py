"""Estado do jogo e update puro: (estado, intenção, dt) -> novo estado."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Final, assert_never

from gta_base.config import CLIP_FADE_SECONDS, RUN_SPEED, WALK_SPEED, ClipName
from gta_base.core.math3d import Vec3
from gta_base.input.intent import MoveIntent


class Gait(StrEnum):
    IDLE = "idle"
    WALK = "walk"
    RUN = "run"


def gait_clip(gait: Gait) -> ClipName:
    match gait:
        case Gait.IDLE:
            return ClipName.NEUTRAL_IDLE
        case Gait.WALK:
            return ClipName.WALKING
        case Gait.RUN:
            return ClipName.RUNNING
    assert_never(gait)


def gait_speed(gait: Gait) -> float:
    match gait:
        case Gait.IDLE:
            return 0.0
        case Gait.WALK:
            return WALK_SPEED
        case Gait.RUN:
            return RUN_SPEED
    assert_never(gait)


@dataclass(frozen=True, slots=True)
class AnimationState:
    current: ClipName
    previous: ClipName | None
    clip_time: float
    previous_clip_time: float
    transition_elapsed: float

    @property
    def blend_alpha(self) -> float:
        """0 = só o clipe anterior, 1 = só o atual (fade concluído)."""
        if self.previous is None:
            return 1.0
        return min(1.0, self.transition_elapsed / CLIP_FADE_SECONDS)


@dataclass(frozen=True, slots=True)
class GameState:
    position: Vec3
    heading: float  # yaw (rad) para onde o personagem aponta
    gait: Gait
    animation: AnimationState


INITIAL_STATE: Final[GameState] = GameState(
    position=(0.0, 0.0, 0.0),
    heading=0.0,
    gait=Gait.IDLE,
    animation=AnimationState(
        current=ClipName.NEUTRAL_IDLE,
        previous=None,
        clip_time=0.0,
        previous_clip_time=0.0,
        transition_elapsed=0.0,
    ),
)


def _gait_for(intent: MoveIntent) -> Gait:
    if not intent.is_moving:
        return Gait.IDLE
    return Gait.RUN if intent.run else Gait.WALK


def _move_direction(intent: MoveIntent, camera_yaw: float) -> Vec3 | None:
    """Direção XZ unitária relativa à câmera; None quando parado.

    A câmera fica em (+sin(yaw), +cos(yaw)) em relação ao personagem, então
    "frente" (W) é o oposto: (-sin(yaw), -cos(yaw)).
    """
    if not intent.is_moving:
        return None
    forward = (-math.sin(camera_yaw), -math.cos(camera_yaw))
    right = (-forward[1], forward[0])
    x = forward[0] * intent.forward + right[0] * intent.strafe
    z = forward[1] * intent.forward + right[1] * intent.strafe
    length = math.hypot(x, z)
    if length == 0.0:
        return None
    return (x / length, 0.0, z / length)


def _advance_animation(
    animation: AnimationState, target_clip: ClipName, dt: float
) -> AnimationState:
    if target_clip != animation.current:
        return AnimationState(
            current=target_clip,
            previous=animation.current,
            clip_time=dt,
            previous_clip_time=animation.clip_time + dt,
            transition_elapsed=dt,
        )
    finished = animation.blend_alpha >= 1.0
    return replace(
        animation,
        clip_time=animation.clip_time + dt,
        previous=None if finished else animation.previous,
        previous_clip_time=animation.previous_clip_time + dt,
        transition_elapsed=animation.transition_elapsed + dt,
    )


def update(
    state: GameState, intent: MoveIntent, camera_yaw: float, dt: float
) -> GameState:
    """Um passo de simulação. Puro: sem relógio, sem teclado, sem mutação."""
    gait = _gait_for(intent)
    direction = _move_direction(intent, camera_yaw)
    speed = gait_speed(gait)

    if direction is None:
        position = state.position
        heading = state.heading
    else:
        position = (
            state.position[0] + direction[0] * speed * dt,
            state.position[1],
            state.position[2] + direction[2] * speed * dt,
        )
        heading = math.atan2(direction[0], direction[2])

    return GameState(
        position=position,
        heading=heading,
        gait=gait,
        animation=_advance_animation(state.animation, gait_clip(gait), dt),
    )

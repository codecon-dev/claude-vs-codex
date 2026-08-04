"""Teclas abstratas -> intenção. A casca traduz keycodes reais para `Key`."""

from __future__ import annotations

from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from enum import StrEnum


class Key(StrEnum):
    FORWARD = "w"
    BACKWARD = "s"
    LEFT = "a"
    RIGHT = "d"
    RUN = "shift"


@dataclass(frozen=True, slots=True)
class MoveIntent:
    forward: float  # -1.0 (trás) .. 1.0 (frente)
    strafe: float  # -1.0 (esquerda) .. 1.0 (direita)
    run: bool

    @property
    def is_moving(self) -> bool:
        return self.forward != 0.0 or self.strafe != 0.0


def intent_from_keys(pressed: AbstractSet[Key]) -> MoveIntent:
    forward = (1.0 if Key.FORWARD in pressed else 0.0) - (
        1.0 if Key.BACKWARD in pressed else 0.0
    )
    strafe = (1.0 if Key.RIGHT in pressed else 0.0) - (
        1.0 if Key.LEFT in pressed else 0.0
    )
    return MoveIntent(forward=forward, strafe=strafe, run=Key.RUN in pressed)

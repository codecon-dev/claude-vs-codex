"""Posse do controle: ON_FOOT → ENTERING → DRIVING → EXITING → ON_FOOT (D7).

Puro. As travas vivem aqui: só entra dentro do raio da porta; só sai com o
carro praticamente parado. ENTERING/EXITING têm duração fixa (a do clipe) e
ignoram a entrada de movimento — quem decide isso é a casca ao rotear o input.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Final, assert_never

from gta_base.config import EXIT_MAX_SPEED, INTERACT_RADIUS


class PlayerMode(StrEnum):
    ON_FOOT = "on_foot"
    ENTERING = "entering"
    DRIVING = "driving"
    EXITING = "exiting"


@dataclass(frozen=True, slots=True)
class PossessionState:
    mode: PlayerMode
    timer: float  # segundos no modo atual


INITIAL_POSSESSION: Final[PossessionState] = PossessionState(
    mode=PlayerMode.ON_FOOT, timer=0.0
)


def update_possession(
    state: PossessionState,
    *,
    interact: bool,
    distance_to_door: float,
    vehicle_speed: float,
    enter_duration: float,
    exit_duration: float,
    dt: float,
) -> PossessionState:
    """Um passo da máquina. `interact` é o flanco da tecla (um frame)."""
    timer = state.timer + dt
    match state.mode:
        case PlayerMode.ON_FOOT:
            if interact and distance_to_door <= INTERACT_RADIUS:
                return PossessionState(PlayerMode.ENTERING, 0.0)
            return PossessionState(PlayerMode.ON_FOOT, timer)
        case PlayerMode.ENTERING:
            if timer >= enter_duration:
                return PossessionState(PlayerMode.DRIVING, 0.0)
            return PossessionState(PlayerMode.ENTERING, timer)
        case PlayerMode.DRIVING:
            if interact and abs(vehicle_speed) <= EXIT_MAX_SPEED:
                return PossessionState(PlayerMode.EXITING, 0.0)
            return PossessionState(PlayerMode.DRIVING, timer)
        case PlayerMode.EXITING:
            if timer >= exit_duration:
                return PossessionState(PlayerMode.ON_FOOT, 0.0)
            return PossessionState(PlayerMode.EXITING, timer)
    assert_never(state.mode)

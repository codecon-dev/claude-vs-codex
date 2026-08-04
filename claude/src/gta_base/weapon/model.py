"""Estado da arma e cadência de disparo (puro; decisions.md D11).

Estar armado é um eixo ortogonal à posse do controle — vive nesta dataclass,
não em `core/possession.py`. Atualização por função pura `(estado, dt)`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from gta_base.config import (
    GUN_AIM_FADE_SECONDS,
    GUN_FIRE_COOLDOWN,
    GUN_RECOIL_SECONDS,
)


@dataclass(frozen=True, slots=True)
class WeaponState:
    armed: bool = False
    cooldown: float = 0.0  # s até o próximo disparo permitido
    aim: float = 0.0  # rampa 0..1 da camada de mira (decisions.md Q12)
    recoil: float = 0.0  # 1.0 no instante do disparo, decai a 0


INITIAL_WEAPON_STATE = WeaponState()


def toggle_holster(state: WeaponState) -> WeaponState:
    """Saca/guarda. Guardar zera a cadência (nada fica devendo disparo)."""
    return replace(state, armed=not state.armed, cooldown=0.0)


def holster(state: WeaponState) -> WeaponState:
    """Guarda incondicionalmente (ex.: ao entrar no carro, D11)."""
    return replace(state, armed=False, cooldown=0.0)


def tick_weapon(state: WeaponState, dt: float) -> WeaponState:
    """Avança rampas: cooldown e recuo caem; a mira segue o estado armado."""
    target = 1.0 if state.armed else 0.0
    step = dt / GUN_AIM_FADE_SECONDS
    if target > state.aim:
        aim = min(target, state.aim + step)
    else:
        aim = max(target, state.aim - step)
    return WeaponState(
        armed=state.armed,
        cooldown=max(0.0, state.cooldown - dt),
        aim=aim,
        recoil=max(0.0, state.recoil - dt / GUN_RECOIL_SECONDS),
    )


def try_fire(state: WeaponState) -> tuple[WeaponState, bool]:
    """Dispara se armado e fora do intervalo mínimo; senão, estado intacto."""
    if not state.armed or state.cooldown > 0.0:
        return state, False
    return replace(state, cooldown=GUN_FIRE_COOLDOWN, recoil=1.0), True

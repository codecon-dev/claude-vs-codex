"""Acerto raio vs. cápsula (Q20): o tiro do jogador escolhe o alvo certo."""

from __future__ import annotations

from gta_base.police.cop import Cop, CopMode
from gta_base.police.hit import hit_cop_index

ORIGIN = (0.0, 1.4, 0.0)
FORWARD = (0.0, 0.0, 1.0)


def test_ray_through_torso_hits() -> None:
    cops = (Cop(position=(0.0, 0.0, 5.0)),)
    assert hit_cop_index(ORIGIN, FORWARD, cops) == 0


def test_ray_missing_sideways_does_not_hit() -> None:
    cops = (Cop(position=(1.0, 0.0, 5.0)),)  # 1 m ao lado > raio 0,35
    assert hit_cop_index(ORIGIN, FORWARD, cops) is None


def test_ray_over_the_head_does_not_hit() -> None:
    cops = (Cop(position=(0.0, 0.0, 5.0)),)
    assert hit_cop_index((0.0, 2.5, 0.0), FORWARD, cops) is None


def test_nearest_of_two_wins() -> None:
    far = Cop(position=(0.0, 0.0, 10.0))
    near = Cop(position=(0.0, 0.0, 4.0))
    assert hit_cop_index(ORIGIN, FORWARD, (far, near)) == 1


def test_behind_the_ray_does_not_hit() -> None:
    cops = (Cop(position=(0.0, 0.0, -5.0)),)
    assert hit_cop_index(ORIGIN, FORWARD, cops) is None


def test_dead_and_dying_are_transparent() -> None:
    dead = Cop(position=(0.0, 0.0, 3.0), mode=CopMode.DEAD)
    dying = Cop(position=(0.0, 0.0, 4.0), mode=CopMode.DYING)
    alive = Cop(position=(0.0, 0.0, 6.0), mode=CopMode.CHASING)
    assert hit_cop_index(ORIGIN, FORWARD, (dead, dying, alive)) == 2

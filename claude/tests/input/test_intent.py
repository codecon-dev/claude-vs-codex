"""Mapeamento teclas -> intenção (puro)."""

from __future__ import annotations

from gta_base.input.intent import Key, intent_from_keys


def test_no_keys_means_still() -> None:
    intent = intent_from_keys(frozenset())
    assert not intent.is_moving
    assert not intent.run


def test_forward() -> None:
    intent = intent_from_keys(frozenset({Key.FORWARD}))
    assert intent.forward == 1.0
    assert intent.strafe == 0.0
    assert intent.is_moving


def test_opposite_keys_cancel() -> None:
    intent = intent_from_keys(frozenset({Key.FORWARD, Key.BACKWARD}))
    assert intent.forward == 0.0
    assert not intent.is_moving


def test_diagonal_with_run() -> None:
    intent = intent_from_keys(frozenset({Key.FORWARD, Key.RIGHT, Key.RUN}))
    assert intent.forward == 1.0
    assert intent.strafe == 1.0
    assert intent.run


def test_run_alone_does_not_move() -> None:
    assert not intent_from_keys(frozenset({Key.RUN})).is_moving

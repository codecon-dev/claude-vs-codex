"""Rodas: esterço só nas dianteiras, rolagem em todas (decisions.md Q10)."""

from __future__ import annotations

import numpy as np

from gta_base.core.math3d import Vec3, rotation_x, rotation_y, translation
from gta_base.vehicle.wheels import wheel_local_matrices

TRANSLATIONS: dict[str, Vec3] = {
    "wheel_fl": (0.54, 0.37, 1.29),
    "wheel_fr": (-0.54, 0.37, 1.29),
    "wheel_rl": (0.54, 0.37, -1.55),
    "wheel_rr": (-0.54, 0.37, -1.55),
}


def test_front_wheels_steer_and_all_wheels_spin() -> None:
    spin, steer = 0.8, 0.4
    locals_ = wheel_local_matrices(TRANSLATIONS, spin, steer)
    for name, offset in TRANSLATIONS.items():
        expected = translation(offset)
        if name.startswith("wheel_f"):
            expected = expected @ rotation_y(steer)
        expected = expected @ rotation_x(spin)
        assert np.allclose(locals_[name], expected), name


def test_zero_spin_and_steer_is_pure_translation() -> None:
    locals_ = wheel_local_matrices(TRANSLATIONS, 0.0, 0.0)
    for name, offset in TRANSLATIONS.items():
        assert np.allclose(locals_[name], translation(offset)), name

"""Matrizes locais das rodas: rolagem em todas, esterço nas dianteiras (Q10)."""

from __future__ import annotations

from collections.abc import Mapping

from gta_base.core.math3d import Mat4, Vec3, rotation_x, rotation_y, translation


def wheel_local_matrices(
    translations: Mapping[str, Vec3], spin: float, steer: float
) -> dict[str, Mat4]:
    """Local de cada nó de roda: T · (esterço, se dianteira) · rolagem.

    A rolagem gira em torno do eixo X (o eixo do carro, esquerda-direita) e o
    esterço em torno de Y — nomes/eixos gravados por tools/convert_car.py.
    """
    locals_: dict[str, Mat4] = {}
    for name, offset in translations.items():
        matrix = translation(offset)
        if name.startswith("wheel_f"):
            matrix = matrix @ rotation_y(steer)
        locals_[name] = matrix @ rotation_x(spin)
    return locals_

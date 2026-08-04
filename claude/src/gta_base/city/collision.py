"""Colisão pura círculo x AABB de prédio, com empurrão (D19, decisions.md Q27).

Teste discreto de posição: o ponto mais próximo da AABB ao centro do círculo
dá a normal do empurrão (Ericson cap. 5) — remover só a componente normal é o
que produz o deslizar ao longo da parede. Tunelamento: quando o deslocamento
do passo excede o raio, o passo é subdividido (varredura conservadora simples,
sem TOI — Catto GDC 2013). Sem física de impulso, sem contato entre agentes.
"""

from __future__ import annotations

import math

from gta_base.city.layout import Aabb
from gta_base.core.math3d import Vec3

_PUSH_ROUNDS = 3  # empurrões por sub-passo (cantos entre duas caixas)


def _push_out(
    x: float, z: float, radius: float, boxes: tuple[Aabb, ...]
) -> tuple[float, float]:
    for _ in range(_PUSH_ROUNDS):
        moved = False
        for box in boxes:
            closest_x = min(max(x, box.min_x), box.max_x)
            closest_z = min(max(z, box.min_z), box.max_z)
            dx = x - closest_x
            dz = z - closest_z
            d2 = dx * dx + dz * dz
            if d2 >= radius * radius:
                continue
            moved = True
            if d2 > 1e-12:
                d = math.sqrt(d2)
                x += dx / d * (radius - d)
                z += dz / d * (radius - d)
            else:
                # Centro dentro da caixa: sai pelo eixo de menor penetração.
                exits = (
                    (x - box.min_x + radius, box.min_x - radius, None),
                    (box.max_x - x + radius, box.max_x + radius, None),
                    (z - box.min_z + radius, None, box.min_z - radius),
                    (box.max_z - z + radius, None, box.max_z + radius),
                )
                _, new_x, new_z = min(exits, key=lambda e: e[0])
                x = x if new_x is None else new_x
                z = z if new_z is None else new_z
        if not moved:
            break
    return x, z


def _reachable(start: Vec3, end: Vec3, radius: float, box: Aabb) -> bool:
    """A caixa toca a AABB varrida do movimento, expandida pelo raio?"""
    lo_x = min(start[0], end[0]) - radius
    hi_x = max(start[0], end[0]) + radius
    lo_z = min(start[2], end[2]) - radius
    hi_z = max(start[2], end[2]) + radius
    return (
        box.min_x <= hi_x
        and box.max_x >= lo_x
        and box.min_z <= hi_z
        and box.max_z >= lo_z
    )


def resolve_movement(
    start: Vec3, end: Vec3, radius: float, boxes: tuple[Aabb, ...]
) -> Vec3:
    """Posição final do passo `start -> end` respeitando os prédios.

    Posição livre não é alterada: sem caixa ao alcance do movimento, devolve
    `end` intacto. Com caixas, o passo é subdividido para que cada sub-passo
    avance no máximo um raio (sem tunelamento a qualquer `dt`).
    """
    near = tuple(box for box in boxes if _reachable(start, end, radius, box))
    if not near:
        return end
    dx = end[0] - start[0]
    dz = end[2] - start[2]
    steps = max(1, math.ceil(math.hypot(dx, dz) / radius))
    x, z = start[0], start[2]
    for _ in range(steps):
        x += dx / steps
        z += dz / steps
        x, z = _push_out(x, z, radius, near)
    return (x, end[1], z)

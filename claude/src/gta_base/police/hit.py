"""Acerto do tiro do jogador nos policiais (puro; decisions.md Q20).

Raio vs. cápsula vertical analítica: o raio acerta a cápsula sse a distância
mínima entre o segmento do raio (origem -> origem + direção·alcance) e o
segmento-eixo da cápsula é ≤ raio da cápsula (Geometric Tools/Ericson).
"""

from __future__ import annotations

import math

from gta_base.config import (
    COP_CAPSULE_BOTTOM,
    COP_CAPSULE_RADIUS,
    COP_CAPSULE_TOP,
    GUN_SHOT_RANGE,
)
from gta_base.core.math3d import Vec3
from gta_base.police.cop import Cop

_EPSILON = 1e-12


def _closest_t_between_segments(
    p1: Vec3, d1: Vec3, p2: Vec3, d2: Vec3
) -> tuple[float, float]:
    """Parâmetros (s, t) em [0,1]² dos pontos mais próximos de dois segmentos
    (Ericson, Real-Time Collision Detection, §5.1.9)."""
    r = (p1[0] - p2[0], p1[1] - p2[1], p1[2] - p2[2])
    a = sum(c * c for c in d1)
    e = sum(c * c for c in d2)
    f = sum(d2[i] * r[i] for i in range(3))
    if a <= _EPSILON and e <= _EPSILON:
        return 0.0, 0.0
    if a <= _EPSILON:
        return 0.0, max(0.0, min(1.0, f / e))
    c = sum(d1[i] * r[i] for i in range(3))
    if e <= _EPSILON:
        return max(0.0, min(1.0, -c / a)), 0.0
    b = sum(d1[i] * d2[i] for i in range(3))
    denom = a * e - b * b
    s = max(0.0, min(1.0, (b * f - c * e) / denom)) if denom > _EPSILON else 0.0
    t = (b * s + f) / e
    if t < 0.0:
        t, s = 0.0, max(0.0, min(1.0, -c / a))
    elif t > 1.0:
        t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    return s, t


def _ray_hits_cop(origin: Vec3, direction: Vec3, cop: Cop) -> float | None:
    """Parâmetro s ∈ [0,1] ao longo do raio se acerta a cápsula, senão None."""
    ray: Vec3 = (
        direction[0] * GUN_SHOT_RANGE,
        direction[1] * GUN_SHOT_RANGE,
        direction[2] * GUN_SHOT_RANGE,
    )
    base = cop.position
    axis_start: Vec3 = (base[0], base[1] + COP_CAPSULE_BOTTOM, base[2])
    axis: Vec3 = (0.0, COP_CAPSULE_TOP - COP_CAPSULE_BOTTOM, 0.0)
    s, t = _closest_t_between_segments(origin, ray, axis_start, axis)
    p = (origin[0] + ray[0] * s, origin[1] + ray[1] * s, origin[2] + ray[2] * s)
    q = (axis_start[0], axis_start[1] + axis[1] * t, axis_start[2])
    distance = math.dist(p, q)
    return s if distance <= COP_CAPSULE_RADIUS else None


def hit_cop_index(origin: Vec3, direction: Vec3, cops: tuple[Cop, ...]) -> int | None:
    """Índice do policial VIVO mais próximo atingido pelo raio, ou None."""
    best: tuple[float, int] | None = None
    for index, cop in enumerate(cops):
        if not cop.is_alive:
            continue
        s = _ray_hits_cop(origin, direction, cop)
        if s is not None and (best is None or s < best[0]):
            best = (s, index)
    return None if best is None else best[1]

"""Geometria do tiro (puro; decisions.md Q13/Q14).

Hitscan: raio da boca da arma na direção da câmera, resolvido analiticamente
contra o plano do chão `y = 0` — `t = -origem_y / direção_y`, válido para
direção descendente e `t` dentro do alcance.
"""

from __future__ import annotations

import math

from gta_base.config import GUN_MUZZLE_OFFSET, GUN_SHOT_RANGE
from gta_base.core.math3d import Mat4, Vec3

_PARALLEL_EPSILON = 1e-9


def aim_direction(yaw: float, pitch: float) -> Vec3:
    """Direção para onde a câmera orbital olha (unitária; ver camera/orbit)."""
    return (
        -math.sin(yaw) * math.cos(pitch),
        -math.sin(pitch),
        -math.cos(yaw) * math.cos(pitch),
    )


def muzzle_position(gun_model: Mat4) -> Vec3:
    """Boca da arma no mundo: model matrix da arma aplicada ao offset medido."""
    x, y, z = GUN_MUZZLE_OFFSET
    world = gun_model @ (x, y, z, 1.0)
    return (float(world[0]), float(world[1]), float(world[2]))


def ground_hit(origin: Vec3, direction: Vec3) -> Vec3 | None:
    """Interseção do raio com o chão `y = 0`, ou None (paralelo/subindo/longe)."""
    dy = direction[1]
    if dy >= -_PARALLEL_EPSILON:
        return None
    t = -origin[1] / dy
    if t < 0.0 or t > GUN_SHOT_RANGE:
        return None
    return (
        origin[0] + t * direction[0],
        0.0,
        origin[2] + t * direction[2],
    )


def tracer_end(origin: Vec3, direction: Vec3) -> Vec3:
    """Fim do traçante: o ponto de impacto, ou o alcance máximo no ar."""
    hit = ground_hit(origin, direction)
    if hit is not None:
        return hit
    return (
        origin[0] + GUN_SHOT_RANGE * direction[0],
        origin[1] + GUN_SHOT_RANGE * direction[1],
        origin[2] + GUN_SHOT_RANGE * direction[2],
    )

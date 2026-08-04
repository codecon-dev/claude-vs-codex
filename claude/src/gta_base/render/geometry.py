"""Geração de geometria auxiliar (funções puras; retornam arrays novos)."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def segment_lines(
    segments: list[tuple[tuple[float, float, float], tuple[float, float, float]]],
) -> NDArray[np.float32]:
    """Achata pares (a, b) em vértices (2N, 3) para desenho em LINES."""
    if not segments:
        return np.empty((0, 3), dtype=np.float32)
    return np.array([point for a, b in segments for point in (a, b)], dtype=np.float32)


def shot_mark_lines(
    point: tuple[float, float, float], half: float
) -> list[tuple[tuple[float, float, float], tuple[float, float, float]]]:
    """ "X" no chão no ponto de impacto (decisions.md Q14), levemente acima
    de y=0 para não brigar com o grid no depth buffer."""
    x, _, z = point
    y = 0.002
    return [
        ((x - half, y, z - half), (x + half, y, z + half)),
        ((x - half, y, z + half), (x + half, y, z - half)),
    ]


def grid_lines(half_extent: float, step: float) -> NDArray[np.float32]:
    """Segmentos de linha (V, 3) de um grid no plano XZ centrado na origem."""
    coords = np.arange(-half_extent, half_extent + step / 2, step, dtype=np.float64)
    segments: list[tuple[float, float, float]] = []
    for c in coords:
        coord = float(c)
        segments.append((coord, 0.0, -half_extent))
        segments.append((coord, 0.0, half_extent))
        segments.append((-half_extent, 0.0, coord))
        segments.append((half_extent, 0.0, coord))
    return np.array(segments, dtype=np.float32)

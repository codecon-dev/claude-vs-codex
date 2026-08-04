"""Geometria do grid (pura, sem GPU)."""

from __future__ import annotations

import numpy as np

from gta_base.render.geometry import grid_lines


def test_grid_covers_extent_symmetrically() -> None:
    grid = grid_lines(2.0, 1.0)
    assert grid.dtype == np.float32
    # 5 coordenadas (-2..2) x 2 segmentos x 2 pontos = 20 vértices
    assert grid.shape == (20, 3)
    assert np.all(grid[:, 1] == 0.0)
    assert grid.min() == -2.0
    assert grid.max() == 2.0


def test_grid_vertex_count_is_even() -> None:
    assert len(grid_lines(20.0, 1.0)) % 2 == 0

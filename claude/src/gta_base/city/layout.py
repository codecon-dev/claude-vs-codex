"""Geração pura do layout urbano: `(semente, dimensões) -> Placements` (D16).

Grade regular de quarteirões `CITY_BLOCK_TILES` x `CITY_BLOCK_TILES` separados
por ruas de 1 tile (decisions.md Q26), com duas variações: altura de prédio
por distância do centro (o análogo discreto do mapa de densidade do
CityEngine) e quarteirões trocados por praças/parques por sorteio da semente.
Sem I/O, sem relógio, sem aleatoriedade global (D13).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from gta_base.config import (
    CITY_BLOCK_TILES,
    CITY_BLOCKS,
    CITY_TILE_SIZE,
    CityModule,
)
from gta_base.core.math3d import Vec3

ROAD_MODULES: frozenset[CityModule] = frozenset(
    {
        CityModule.ROAD_STRAIGHT,
        CityModule.ROAD_STRAIGHT_LIGHTPOSTS,
        CityModule.ROAD_CORNER,
        CityModule.ROAD_INTERSECTION,
        CityModule.ROAD_SPLIT,
    }
)
BUILDING_MODULES: frozenset[CityModule] = frozenset(
    {
        CityModule.BUILDING_GARAGE,
        CityModule.BUILDING_SMALL_A,
        CityModule.BUILDING_SMALL_B,
        CityModule.BUILDING_SMALL_C,
        CityModule.BUILDING_SMALL_D,
    }
)

# Camadas de altura por distância normalizada do centro (Q26): centro alto,
# borda baixa. Cada tupla é o repertório sorteado dentro da camada.
_CORE_BUILDINGS = (CityModule.BUILDING_SMALL_B, CityModule.BUILDING_SMALL_C)
_MID_BUILDINGS = (
    CityModule.BUILDING_SMALL_A,
    CityModule.BUILDING_SMALL_D,
    CityModule.BUILDING_SMALL_B,
)
_EDGE_BUILDINGS = (
    CityModule.BUILDING_GARAGE,
    CityModule.BUILDING_SMALL_A,
    CityModule.BUILDING_SMALL_D,
)

_PARK_MODULES = (
    CityModule.GRASS,
    CityModule.GRASS_TREES,
    CityModule.GRASS_TREES_TALL,
)

_PLAZA_CHANCE = 0.10
_PARK_CHANCE = 0.18  # acumulada: sorteio em [_PLAZA_CHANCE, _PLAZA+_PARK)


@dataclass(frozen=True, slots=True)
class Placement:
    """Um módulo do kit num tile: a unidade do layout (D16)."""

    module: CityModule
    tile_x: int
    tile_z: int
    quarter_turns: int  # rotação em torno de +Y, múltiplos de 90°


@dataclass(frozen=True, slots=True)
class Aabb:
    """Caixa alinhada no plano XZ (colisão de prédio, D19)."""

    min_x: float
    min_z: float
    max_x: float
    max_z: float


def _hash01(seed: int, a: int, b: int, salt: int = 0) -> float:
    """[0, 1) determinístico por (semente, coordenadas) — splitmix64 (D13)."""
    x = (
        seed * 0x9E3779B97F4A7C15
        + a * 0xBF58476D1CE4E5B9
        + b * 0x94D049BB133111EB
        + salt * 0xD6E8FEB86659FD93
    ) & 0xFFFFFFFFFFFFFFFF
    x ^= x >> 30
    x = (x * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    x ^= x >> 27
    x = (x * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    x ^= x >> 31
    return x / 2**64


def tile_center(tile_x: int, tile_z: int) -> Vec3:
    """Centro do tile no mundo (os módulos são centrados no tile)."""
    return (tile_x * CITY_TILE_SIZE, 0.0, tile_z * CITY_TILE_SIZE)


def half_tiles(blocks: int = CITY_BLOCKS) -> int:
    """Extensão em tiles do centro à borda (a origem é um cruzamento)."""
    return blocks * (CITY_BLOCK_TILES + 1) // 2


def is_road_tile(tile_x: int, tile_z: int) -> bool:
    """Ruas correm a cada quarteirão+1 tiles nos dois eixos, passando pela
    origem — o jogador nasce em via pública (§6)."""
    period = CITY_BLOCK_TILES + 1
    return tile_x % period == 0 or tile_z % period == 0


def generate_city(
    seed: int, blocks_x: int = CITY_BLOCKS, blocks_z: int = CITY_BLOCKS
) -> tuple[Placement, ...]:
    """O layout inteiro como dado: mesmo `(semente, dimensões)`, mesmo layout."""
    period = CITY_BLOCK_TILES + 1
    half_x = blocks_x * period // 2
    half_z = blocks_z * period // 2
    placements: list[Placement] = []
    for tx in range(-half_x, half_x + 1):
        for tz in range(-half_z, half_z + 1):
            placements.append(_tile(seed, tx, tz, half_x, half_z))
    return tuple(placements)


def _tile(seed: int, tx: int, tz: int, half_x: int, half_z: int) -> Placement:
    period = CITY_BLOCK_TILES + 1
    on_z_street = tx % period == 0  # rua correndo ao longo de Z
    on_x_street = tz % period == 0
    if on_z_street and on_x_street:
        return Placement(CityModule.ROAD_INTERSECTION, tx, tz, 0)
    if on_z_street or on_x_street:
        along = tz if on_z_street else tx
        module = (
            CityModule.ROAD_STRAIGHT_LIGHTPOSTS
            if along % 3 == 0
            else CityModule.ROAD_STRAIGHT
        )
        return Placement(module, tx, tz, 0 if on_z_street else 1)

    block_x = (tx + half_x) // period
    block_z = (tz + half_z) // period
    roll = _hash01(seed, block_x, block_z)
    turns = int(_hash01(seed, tx, tz, salt=1) * 4.0)
    if roll < _PLAZA_CHANCE:
        in_block_x = (tx + half_x) % period - period // 2
        in_block_z = (tz + half_z) % period - period // 2
        center = in_block_x == 0 and in_block_z == 0
        module = CityModule.PAVEMENT_FOUNTAIN if center else CityModule.PAVEMENT
        return Placement(module, tx, tz, turns)
    if roll < _PLAZA_CHANCE + _PARK_CHANCE:
        pick = int(_hash01(seed, tx, tz, salt=2) * len(_PARK_MODULES))
        return Placement(_PARK_MODULES[pick], tx, tz, turns)

    # Quarteirão construído: camada de altura pela distância do centro (Q26).
    distance = math.hypot(tx, tz) / max(half_x, half_z)
    tier: tuple[CityModule, ...]
    if distance < 0.34:
        tier = _CORE_BUILDINGS
    elif distance < 0.67:
        tier = _MID_BUILDINGS
    else:
        tier = _EDGE_BUILDINGS
    pick = int(_hash01(seed, tx, tz, salt=3) * len(tier))
    return Placement(tier[pick], tx, tz, turns)


def road_positions(placements: tuple[Placement, ...]) -> tuple[Vec3, ...]:
    """Centros dos tiles de via — os pontos de spawn em via pública (§6)."""
    return tuple(
        tile_center(p.tile_x, p.tile_z) for p in placements if p.module in ROAD_MODULES
    )


def building_aabbs(placements: tuple[Placement, ...]) -> tuple[Aabb, ...]:
    """Uma AABB por prédio (D19) — só prédios; poste/árvore/calçada não."""
    half = CITY_TILE_SIZE / 2.0
    boxes: list[Aabb] = []
    for p in placements:
        if p.module in BUILDING_MODULES:
            x, _, z = tile_center(p.tile_x, p.tile_z)
            boxes.append(Aabb(x - half, z - half, x + half, z + half))
    return tuple(boxes)


def nearest_road_position(roads: tuple[Vec3, ...], position: Vec3) -> Vec3:
    """O ponto de via mais próximo — usado pela casca para pôr policiais e
    carro em via pública sem tocar nas regras de police/ (CITY-5)."""
    if not roads:
        raise ValueError("layout sem tiles de via")
    x, _, z = position
    return min(roads, key=lambda r: (r[0] - x) ** 2 + (r[2] - z) ** 2)

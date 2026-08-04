"""Anexo da arma ao osso da mão direita (puro; decisions.md D12/Q15).

O transform da arma no espaço do modelo do personagem é
`global(hand_right) @ SOCKET`, com o SOCKET constante em `config.py` —
translação medida (Q15) e rotação fixada por screenshot.
"""

from __future__ import annotations

from gta_base.assets.loader import NodeData
from gta_base.config import GUN_SOCKET_ROTATION, GUN_SOCKET_TRANSLATION
from gta_base.core.math3d import (
    Mat4,
    rotation_x,
    rotation_y,
    rotation_z,
    translation,
)


def node_index_by_name(nodes: tuple[NodeData, ...], name: str) -> int:
    """Busca por nome — nunca por índice fixo (prompt3.md §9)."""
    for index, node in enumerate(nodes):
        if node.name == name:
            return index
    raise ValueError(f"nó {name!r} não existe no esqueleto")


def socket_matrix() -> Mat4:
    rx, ry, rz = GUN_SOCKET_ROTATION
    return (
        translation(GUN_SOCKET_TRANSLATION)
        @ rotation_z(rz)
        @ rotation_y(ry)
        @ rotation_x(rx)
    )


def gun_attach_transform(hand_global: Mat4) -> Mat4:
    """Transform da arma no espaço do modelo, dado o global de `hand_right`."""
    return hand_global @ socket_matrix()

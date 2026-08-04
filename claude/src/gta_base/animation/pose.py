"""Pose local por nó e composição em matrizes globais/de junta (puro)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from gta_base.assets.loader import NodeData, SkinData
from gta_base.core.math3d import Quat, Vec3, trs_to_mat4


@dataclass(frozen=True, slots=True)
class LocalTransform:
    translation: Vec3
    rotation: Quat
    scale: Vec3


type Pose = Mapping[int, LocalTransform]


def rest_pose(nodes: tuple[NodeData, ...]) -> Pose:
    """Pose de descanso: o TRS gravado em cada nó do GLB."""
    return {
        index: LocalTransform(node.translation, node.rotation, node.scale)
        for index, node in enumerate(nodes)
    }


def topological_order(nodes: tuple[NodeData, ...]) -> tuple[int, ...]:
    """Índices ordenados com pais antes dos filhos (a ordem do GLB não garante)."""
    children: dict[int, list[int]] = {index: [] for index in range(len(nodes))}
    roots: list[int] = []
    for index, node in enumerate(nodes):
        if node.parent == -1:
            roots.append(index)
        else:
            children[node.parent].append(index)

    order: list[int] = []
    stack = list(reversed(roots))
    while stack:
        index = stack.pop()
        order.append(index)
        stack.extend(reversed(children[index]))
    if len(order) != len(nodes):
        raise ValueError("hierarquia de nós contém ciclo ou nó órfão inconsistente")
    return tuple(order)


def global_transforms(nodes: tuple[NodeData, ...], pose: Pose) -> NDArray[np.float64]:
    """Matriz global (len(nodes), 4, 4) de cada nó, compondo pais antes."""
    result = np.tile(np.eye(4, dtype=np.float64), (len(nodes), 1, 1))
    for index in topological_order(nodes):
        local = pose[index]
        matrix = trs_to_mat4(local.translation, local.rotation, local.scale)
        parent = nodes[index].parent
        result[index] = matrix if parent == -1 else result[parent] @ matrix
    return result


def joint_matrices(
    nodes: tuple[NodeData, ...], pose: Pose, skin: SkinData
) -> NDArray[np.float64]:
    """Matrizes de skinning (J, 4, 4): global da junta x inverse bind."""
    transforms = global_transforms(nodes, pose)
    joints = np.empty((len(skin.joint_nodes), 4, 4), dtype=np.float64)
    for slot, node_index in enumerate(skin.joint_nodes):
        joints[slot] = transforms[node_index] @ skin.inverse_bind[slot].astype(
            np.float64
        )
    return joints

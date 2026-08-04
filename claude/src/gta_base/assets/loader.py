"""Carrega o GLB do personagem em estruturas imutáveis prontas para o runtime.

Módulo de I/O (lê o arquivo do disco). Os arrays numpy retornados são tratados
como read-only pelo resto do código; buffers de GPU são responsabilidade de
`gta_base.render`.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from pygltflib import GLTF2

from gta_base.core.math3d import IDENTITY_QUAT, ONE_SCALE, ZERO_VEC3, Quat, Vec3

_COMPONENT_DTYPES: Mapping[int, str] = {
    5120: "i1",
    5121: "u1",
    5122: "i2",
    5123: "u2",
    5125: "u4",
    5126: "f4",
}
_TYPE_SIZES: Mapping[str, int] = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT4": 16,
}

type FloatArray = NDArray[np.float32]
type IndexArray = NDArray[np.uint32]


@dataclass(frozen=True, slots=True)
class MeshData:
    positions: FloatArray  # (N, 3)
    normals: FloatArray  # (N, 3)
    uvs: FloatArray  # (N, 2)
    joints: IndexArray  # (N, 4)
    weights: FloatArray  # (N, 4)
    indices: IndexArray  # (M,)


@dataclass(frozen=True, slots=True)
class NodeData:
    name: str
    parent: int  # -1 para raiz
    translation: Vec3
    rotation: Quat
    scale: Vec3


@dataclass(frozen=True, slots=True)
class SkinData:
    joint_nodes: tuple[int, ...]  # índices de nó, na ordem de JOINTS_0
    inverse_bind: FloatArray  # (J, 4, 4), row-major


class Interpolation(StrEnum):
    LINEAR = "LINEAR"
    STEP = "STEP"


@dataclass(frozen=True, slots=True)
class ChannelData:
    times: FloatArray  # (K,)
    values: FloatArray  # (K, 3) ou (K, 4)
    interpolation: Interpolation = Interpolation.LINEAR


@dataclass(frozen=True, slots=True)
class ClipData:
    name: str
    duration: float
    # (índice do nó, "translation" | "rotation" | "scale") -> canal
    channels: Mapping[tuple[int, str], ChannelData]


@dataclass(frozen=True, slots=True)
class CharacterData:
    mesh: MeshData
    skin: SkinData
    nodes: tuple[NodeData, ...]
    clips: Mapping[str, ClipData]
    texture_png: bytes


def load_character(path: Path) -> CharacterData:
    gltf = GLTF2().load(str(path))
    if gltf is None:
        raise FileNotFoundError(path)
    blob = gltf.binary_blob()
    if blob is None:
        raise ValueError(f"{path}: GLB sem chunk binário")

    return CharacterData(
        mesh=_read_mesh(gltf, blob),
        skin=_read_skin(gltf, blob),
        nodes=_read_nodes(gltf),
        clips=_read_clips(gltf, blob),
        texture_png=_read_texture(gltf, blob),
    )


def _read_accessor(gltf: GLTF2, blob: bytes, accessor_index: int) -> NDArray[np.number]:
    accessor = gltf.accessors[accessor_index]
    view = gltf.bufferViews[accessor.bufferView]
    dtype = np.dtype(_COMPONENT_DTYPES[accessor.componentType])
    width = _TYPE_SIZES[accessor.type]
    item_bytes = dtype.itemsize * width
    stride = view.byteStride or item_bytes
    start = (view.byteOffset or 0) + (accessor.byteOffset or 0)

    if stride == item_bytes:
        flat = np.frombuffer(
            blob, dtype=dtype, count=accessor.count * width, offset=start
        )
    else:
        raw = np.frombuffer(blob, dtype=np.uint8, offset=start)
        strided = np.lib.stride_tricks.as_strided(
            raw, shape=(accessor.count, item_bytes), strides=(stride, 1)
        )
        flat = np.ascontiguousarray(strided).view(dtype).reshape(-1)

    if width == 1:
        return flat.copy()
    if accessor.type == "MAT4":
        return flat.reshape(accessor.count, 4, 4).copy()
    return flat.reshape(accessor.count, width).copy()


def _read_mesh(gltf: GLTF2, blob: bytes) -> MeshData:
    primitive = gltf.meshes[0].primitives[0]
    attrs = primitive.attributes
    required = (
        attrs.POSITION,
        attrs.NORMAL,
        attrs.TEXCOORD_0,
        attrs.JOINTS_0,
        attrs.WEIGHTS_0,
    )
    if any(index is None for index in required) or primitive.indices is None:
        raise ValueError("primitivo sem os atributos esperados")
    return MeshData(
        positions=_read_accessor(gltf, blob, attrs.POSITION).astype(np.float32),
        normals=_read_accessor(gltf, blob, attrs.NORMAL).astype(np.float32),
        uvs=_read_accessor(gltf, blob, attrs.TEXCOORD_0).astype(np.float32),
        joints=_read_accessor(gltf, blob, attrs.JOINTS_0).astype(np.uint32),
        weights=_read_accessor(gltf, blob, attrs.WEIGHTS_0).astype(np.float32),
        indices=_read_accessor(gltf, blob, primitive.indices).astype(np.uint32),
    )


def _read_skin(gltf: GLTF2, blob: bytes) -> SkinData:
    if not gltf.skins:
        raise ValueError("GLB sem skin")
    skin = gltf.skins[0]
    if skin.inverseBindMatrices is None:
        raise ValueError("skin sem inverseBindMatrices")
    # glTF grava matrizes column-major; transpõe para a convenção row-major local.
    raw = _read_accessor(gltf, blob, skin.inverseBindMatrices).astype(np.float32)
    inverse_bind = np.ascontiguousarray(raw.transpose(0, 2, 1))
    return SkinData(joint_nodes=tuple(skin.joints), inverse_bind=inverse_bind)


def _read_nodes(gltf: GLTF2) -> tuple[NodeData, ...]:
    parents = [-1] * len(gltf.nodes)
    for parent_index, node in enumerate(gltf.nodes):
        for child in node.children or []:
            parents[child] = parent_index
    return tuple(
        NodeData(
            name=node.name or f"node{index}",
            parent=parents[index],
            translation=tuple(node.translation) if node.translation else ZERO_VEC3,
            rotation=tuple(node.rotation) if node.rotation else IDENTITY_QUAT,
            scale=tuple(node.scale) if node.scale else ONE_SCALE,
        )
        for index, node in enumerate(gltf.nodes)
    )


def _read_clips(gltf: GLTF2, blob: bytes) -> Mapping[str, ClipData]:
    clips: dict[str, ClipData] = {}
    for animation in gltf.animations:
        channels: dict[tuple[int, str], ChannelData] = {}
        duration = 0.0
        for channel in animation.channels:
            sampler = animation.samplers[channel.sampler]
            interpolation = Interpolation(sampler.interpolation or "LINEAR")
            target_node = channel.target.node
            if target_node is None:
                continue
            times = _read_accessor(gltf, blob, sampler.input).astype(np.float32)
            values = _read_accessor(gltf, blob, sampler.output).astype(np.float32)
            channels[(target_node, channel.target.path)] = ChannelData(
                times, values, interpolation
            )
            duration = max(duration, float(times[-1]))
        name = animation.name or f"clip{len(clips)}"
        clips[name] = ClipData(name=name, duration=duration, channels=channels)
    return clips


def _read_texture(gltf: GLTF2, blob: bytes) -> bytes:
    for image in gltf.images or []:
        if image.bufferView is None:
            continue
        view = gltf.bufferViews[image.bufferView]
        start = view.byteOffset or 0
        return bytes(blob[start : start + view.byteLength])
    raise ValueError("GLB sem textura embutida")

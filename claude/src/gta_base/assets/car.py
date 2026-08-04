"""Carrega um GLB estático (carro, arma) em estruturas imutáveis.

Módulo de I/O (lê o arquivo do disco), irmão de `assets.loader`. Cada primitiva
glTF vira uma `CarPart` — a unidade de draw call (docs/decisions.md Q9). Apesar
do nome histórico, `load_car` é genérico: serve para qualquer malha estática
sem skin (a arma da Q16 usa o mesmo caminho). Os arrays numpy retornados são
tratados como read-only pelo resto do código.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from pygltflib import GLTF2

from gta_base.assets.loader import FloatArray, IndexArray, _read_accessor
from gta_base.core.math3d import ZERO_VEC3, Vec3

WHITE: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)


@dataclass(frozen=True, slots=True)
class CarPart:
    node: str  # "body", "wheel_fl", ...
    translation: Vec3  # translação do nó no espaço do carro
    positions: FloatArray  # (N, 3)
    normals: FloatArray  # (N, 3)
    uvs: FloatArray  # (N, 2); zeros quando a primitiva não tem TEXCOORD_0
    indices: IndexArray  # (M,)
    base_color: tuple[float, float, float, float]
    texture: int | None  # índice em CarData.textures


@dataclass(frozen=True, slots=True)
class CarData:
    parts: tuple[CarPart, ...]
    textures: tuple[bytes, ...]  # PNG/JPEG embutidos, na ordem referenciada

    @property
    def wheel_translations(self) -> dict[str, Vec3]:
        return {
            part.node: part.translation
            for part in self.parts
            if part.node.startswith("wheel_")
        }


def load_car(path: Path) -> CarData:
    gltf = GLTF2().load(str(path))
    if gltf is None:
        raise FileNotFoundError(path)
    blob = gltf.binary_blob()
    if blob is None:
        raise ValueError(f"{path}: GLB sem chunk binário")

    textures: list[bytes] = []
    texture_slots: dict[int, int] = {}  # índice de material -> índice local
    parts: list[CarPart] = []
    for node in gltf.nodes:
        if node.mesh is None:
            continue
        name = node.name or f"node{node.mesh}"
        translation: Vec3 = tuple(node.translation) if node.translation else ZERO_VEC3
        for primitive in gltf.meshes[node.mesh].primitives:
            parts.append(
                _read_part(
                    gltf, blob, name, translation, primitive, textures, texture_slots
                )
            )
    if not parts:
        raise ValueError(f"{path}: GLB sem primitivas de malha")
    return CarData(parts=tuple(parts), textures=tuple(textures))


def _read_part(
    gltf: GLTF2,
    blob: bytes,
    node_name: str,
    translation: Vec3,
    primitive: Any,
    textures: list[bytes],
    texture_slots: dict[int, int],
) -> CarPart:
    attrs = primitive.attributes
    indices_accessor = primitive.indices
    material_index = primitive.material
    if attrs.POSITION is None or attrs.NORMAL is None or indices_accessor is None:
        raise ValueError(f"{node_name}: primitiva sem POSITION/NORMAL/indices")

    positions = _read_accessor(gltf, blob, attrs.POSITION).astype(np.float32)
    if attrs.TEXCOORD_0 is not None:
        uvs = _read_accessor(gltf, blob, attrs.TEXCOORD_0).astype(np.float32)
    else:
        uvs = np.zeros((positions.shape[0], 2), dtype=np.float32)

    base_color = WHITE
    texture: int | None = None
    if material_index is not None:
        material = gltf.materials[material_index]
        pbr = material.pbrMetallicRoughness
        if pbr is not None:
            if pbr.baseColorFactor is not None:
                base_color = tuple(pbr.baseColorFactor)
            if pbr.baseColorTexture is not None:
                texture = _texture_slot(
                    gltf, blob, pbr.baseColorTexture.index, textures, texture_slots
                )

    return CarPart(
        node=node_name,
        translation=translation,
        positions=positions,
        normals=_read_accessor(gltf, blob, attrs.NORMAL).astype(np.float32),
        uvs=uvs,
        indices=_read_accessor(gltf, blob, indices_accessor).astype(np.uint32),
        base_color=base_color,
        texture=texture,
    )


def _texture_slot(
    gltf: GLTF2,
    blob: bytes,
    texture_index: int,
    textures: list[bytes],
    texture_slots: dict[int, int],
) -> int:
    if texture_index in texture_slots:
        return texture_slots[texture_index]
    source = gltf.textures[texture_index].source
    if source is None:
        raise ValueError(f"textura {texture_index} sem imagem")
    image = gltf.images[source]
    if image.bufferView is None:
        raise ValueError(f"imagem {source} não está embutida no GLB")
    view = gltf.bufferViews[image.bufferView]
    start = view.byteOffset or 0
    textures.append(bytes(blob[start : start + view.byteLength]))
    texture_slots[texture_index] = len(textures) - 1
    return texture_slots[texture_index]

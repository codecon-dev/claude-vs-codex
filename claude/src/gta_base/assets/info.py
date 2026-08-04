"""Metadados de um GLB — módulo de I/O (lê arquivo; o resto do pacote é puro).

Usado pelo teste do portão da fase 2 e como verificação de sanidade no boot.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pygltflib import GLTF2


@dataclass(frozen=True, slots=True)
class GlbInfo:
    clip_names: tuple[str, ...]
    joint_count: int
    has_skin: bool
    has_embedded_texture: bool
    height_meters: float


def read_glb_info(path: Path) -> GlbInfo:
    """Abre o GLB e resume o que o runtime precisa garantir antes de rodar."""
    gltf = GLTF2().load(str(path))
    if gltf is None:
        raise FileNotFoundError(path)

    clip_names = tuple(sorted(animation.name or "" for animation in gltf.animations))
    skins = gltf.skins or []
    joint_count = len(skins[0].joints) if skins else 0
    has_embedded_texture = any(
        image.bufferView is not None for image in gltf.images or []
    )
    return GlbInfo(
        clip_names=clip_names,
        joint_count=joint_count,
        has_skin=bool(skins),
        has_embedded_texture=has_embedded_texture,
        height_meters=_mesh_height(gltf),
    )


def _mesh_height(gltf: GLTF2) -> float:
    """Altura (eixo Y, metros) do primeiro primitivo com POSITION.

    Os nós-raiz do GLB gerado têm transformação identidade (verificado na
    conversão), então o espaço da malha coincide com o espaço do mundo.
    """
    for mesh in gltf.meshes or []:
        for primitive in mesh.primitives:
            position_index = primitive.attributes.POSITION
            if position_index is None:
                continue
            accessor = gltf.accessors[position_index]
            if accessor.min is None or accessor.max is None:
                continue
            return float(accessor.max[1]) - float(accessor.min[1])
    raise ValueError("GLB sem primitivo com POSITION e min/max")

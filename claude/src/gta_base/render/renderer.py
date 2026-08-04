"""Renderizador da cena — MÓDULO IMPURO (mutação de estado de GPU isolada aqui).

Buffers, texturas e uniforms do ModernGL são mutados por performance; nada
disso escapa deste módulo. As entradas (CharacterData, matrizes) são imutáveis.
"""

from __future__ import annotations

import io
from collections.abc import Mapping
from dataclasses import dataclass

import moderngl
import numpy as np
from numpy.typing import NDArray
from PIL import Image

from gta_base.assets.car import CarData
from gta_base.assets.loader import CharacterData
from gta_base.config import FOG_END, FOG_START, MAX_JOINTS, SKY_COLOR
from gta_base.core.math3d import Mat4, to_gl, translation
from gta_base.render import shaders
from gta_base.render.geometry import grid_lines

GRID_HALF_EXTENT = 20.0
GRID_STEP = 1.0
GRID_COLOR = (0.78, 0.78, 0.78, 1.0)
BACKGROUND = (1.0, 1.0, 1.0)  # modo sem cidade (screenshots antigos)
_NO_FOG = (1.0e8, 2.0e8)  # rampa no infinito: neblina desligada
TRACER_COLOR = (0.95, 0.72, 0.10, 1.0)  # traçante do disparo (Q14)
MARK_COLOR = (0.20, 0.20, 0.20, 1.0)  # marca de impacto no chão (Q14)
_OVERLAY_MAX_VERTICES = 4096


def identity_joints(count: int) -> NDArray[np.float64]:
    """Pose de bind: uma identidade por junta."""
    return np.tile(np.eye(4, dtype=np.float64), (count, 1, 1))


def _uniform(program: moderngl.Program, name: str) -> moderngl.Uniform:
    member = program[name]
    if not isinstance(member, moderngl.Uniform):
        raise TypeError(f"{name} não é um uniform: {type(member).__name__}")
    return member


def _joints_to_gl(joint_matrices: NDArray[np.float64]) -> bytes:
    """Empacota (J,4,4) row-major como array column-major de MAX_JOINTS mat4."""
    count = joint_matrices.shape[0]
    if count > MAX_JOINTS:
        raise ValueError(f"{count} juntas excede MAX_JOINTS={MAX_JOINTS}")
    padded = identity_joints(MAX_JOINTS)
    padded[:count] = joint_matrices
    return np.ascontiguousarray(padded.transpose(0, 2, 1), dtype=np.float32).tobytes()


@dataclass(frozen=True, slots=True)
class _StaticDraw:
    """Uma primitiva estática (carro, arma) — model matrix composta por draw."""

    vao: moderngl.VertexArray
    node: str
    local: Mat4  # translação do nó (default quando não há override)
    base_color: tuple[float, float, float, float]
    texture: moderngl.Texture | None


@dataclass(frozen=True, slots=True)
class _CityDraw:
    """Um TIPO de módulo do kit — um draw instanciado por tipo (Q23)."""

    vao: moderngl.VertexArray
    instances: int


class SceneRenderer:
    """Grid + personagem skinned + malhas estáticas. Um por contexto OpenGL."""

    def __init__(
        self,
        ctx: moderngl.Context,
        character: CharacterData,
        car: CarData | None = None,
        gun: CarData | None = None,
        cop: CharacterData | None = None,
        city: CarData | None = None,
    ) -> None:
        self._ctx = ctx
        ctx.enable(moderngl.DEPTH_TEST)

        self._character_program = ctx.program(
            vertex_shader=shaders.CHARACTER_VERTEX,
            fragment_shader=shaders.CHARACTER_FRAGMENT,
        )
        self._flat_program = ctx.program(
            vertex_shader=shaders.FLAT_VERTEX,
            fragment_shader=shaders.FLAT_FRAGMENT,
        )
        self._u_char_proj = _uniform(self._character_program, "u_proj")
        self._u_char_view = _uniform(self._character_program, "u_view")
        self._u_char_model = _uniform(self._character_program, "u_model")
        self._u_char_joints = _uniform(self._character_program, "u_joints")
        self._u_char_texture = _uniform(self._character_program, "u_texture")
        self._u_flat_proj = _uniform(self._flat_program, "u_proj")
        self._u_flat_view = _uniform(self._flat_program, "u_view")
        self._u_flat_color = _uniform(self._flat_program, "u_color")

        # Programas com neblina (Q28): (cor, início, fim) por programa.
        self._fog_uniforms: list[
            tuple[moderngl.Uniform, moderngl.Uniform, moderngl.Uniform]
        ] = [
            (
                _uniform(self._character_program, "u_fog_color"),
                _uniform(self._character_program, "u_fog_start"),
                _uniform(self._character_program, "u_fog_end"),
            )
        ]

        self._character_vao = self._build_skinned_vao(ctx, character)
        self._cop_vao: moderngl.VertexArray | None = None
        self._cop_texture: moderngl.Texture | None = None
        if cop is not None:
            self._cop_vao = self._build_skinned_vao(ctx, cop)
            self._cop_texture = self._build_pixel_texture(ctx, cop.texture_png)

        grid = grid_lines(GRID_HALF_EXTENT, GRID_STEP)
        self._grid_vertex_count = len(grid)
        self._grid_vao = ctx.vertex_array(
            self._flat_program,
            [(ctx.buffer(grid.tobytes()), "3f", "in_position")],
        )

        # Linhas dinâmicas (traçante/marcas de tiro), reescritas por frame.
        self._overlay_vbo = ctx.buffer(reserve=_OVERLAY_MAX_VERTICES * 12, dynamic=True)
        self._overlay_vao = ctx.vertex_array(
            self._flat_program,
            [(self._overlay_vbo, "3f", "in_position")],
        )

        self._texture = self._build_pixel_texture(ctx, character.texture_png)

        self._car_draws: tuple[_StaticDraw, ...] = ()
        self._gun_draws: tuple[_StaticDraw, ...] = ()
        if car is not None or gun is not None:
            self._static_program = ctx.program(
                vertex_shader=shaders.STATIC_VERTEX,
                fragment_shader=shaders.STATIC_FRAGMENT,
            )
            self._u_static_proj = _uniform(self._static_program, "u_proj")
            self._u_static_view = _uniform(self._static_program, "u_view")
            self._u_static_model = _uniform(self._static_program, "u_model")
            self._u_static_color = _uniform(self._static_program, "u_base_color")
            self._u_static_use_tex = _uniform(self._static_program, "u_use_texture")
            self._u_static_texture = _uniform(self._static_program, "u_texture")
            self._fog_uniforms.append(
                (
                    _uniform(self._static_program, "u_fog_color"),
                    _uniform(self._static_program, "u_fog_start"),
                    _uniform(self._static_program, "u_fog_end"),
                )
            )
        if car is not None:
            self._car_draws = self._build_static_draws(ctx, car, moderngl.LINEAR)
        if gun is not None:
            # NEAREST preserva a estética PSX da textura da arma (prompt3 §2.1).
            self._gun_draws = self._build_static_draws(ctx, gun, moderngl.NEAREST)

        # Cidade instanciada (decisions.md Q23): buffers de malha por módulo
        # ficam prontos aqui; as instâncias chegam via set_city_instances.
        self._city_draws: tuple[_CityDraw, ...] = ()
        self._city_texture: moderngl.Texture | None = None
        self._city_buffers: dict[
            str, tuple[moderngl.Buffer, moderngl.Buffer, moderngl.Buffer]
        ] = {}
        if city is not None:
            self._city_program = ctx.program(
                vertex_shader=shaders.CITY_VERTEX,
                fragment_shader=shaders.CITY_FRAGMENT,
            )
            self._u_city_proj = _uniform(self._city_program, "u_proj")
            self._u_city_view = _uniform(self._city_program, "u_view")
            self._u_city_texture = _uniform(self._city_program, "u_texture")
            self._fog_uniforms.append(
                (
                    _uniform(self._city_program, "u_fog_color"),
                    _uniform(self._city_program, "u_fog_start"),
                    _uniform(self._city_program, "u_fog_end"),
                )
            )
            self._city_texture = self._build_pixel_texture(ctx, city.textures[0])
            for part in city.parts:
                interleaved = np.concatenate(
                    [part.positions, part.normals, part.uvs], axis=1
                ).astype(np.float32)
                self._city_buffers[part.node] = (
                    ctx.buffer(np.ascontiguousarray(interleaved).tobytes()),
                    ctx.buffer(part.indices.tobytes()),
                    ctx.buffer(reserve=16),  # instâncias; substituído no set
                )

    def set_city_instances(self, instances: Mapping[str, NDArray[np.float32]]) -> None:
        """Fixa o layout: módulo -> matrizes por instância (n, 16) column-major.

        Chamado uma vez por layout (a cidade é estática); cada módulo vira um
        único draw instanciado (Q23).
        """
        draws: list[_CityDraw] = []
        for node, matrices in instances.items():
            if node not in self._city_buffers:
                raise ValueError(f"módulo desconhecido no GLB da cidade: {node!r}")
            if len(matrices) == 0:
                continue
            vbo, ibo, _ = self._city_buffers[node]
            inst = self._ctx.buffer(
                np.ascontiguousarray(matrices, dtype=np.float32).tobytes()
            )
            self._city_buffers[node] = (vbo, ibo, inst)
            vao = self._ctx.vertex_array(
                self._city_program,
                [
                    (vbo, "3f 3f 2f", "in_position", "in_normal", "in_uv"),
                    (
                        inst,
                        "4f 4f 4f 4f/i",
                        "in_model0",
                        "in_model1",
                        "in_model2",
                        "in_model3",
                    ),
                ],
                index_buffer=ibo,
                index_element_size=4,
            )
            draws.append(_CityDraw(vao=vao, instances=len(matrices)))
        self._city_draws = tuple(draws)

    def _build_skinned_vao(
        self, ctx: moderngl.Context, data: CharacterData
    ) -> moderngl.VertexArray:
        mesh = data.mesh
        return ctx.vertex_array(
            self._character_program,
            [
                (ctx.buffer(mesh.positions.tobytes()), "3f", "in_position"),
                (ctx.buffer(mesh.normals.tobytes()), "3f", "in_normal"),
                (ctx.buffer(mesh.uvs.tobytes()), "2f", "in_uv"),
                (
                    ctx.buffer(mesh.joints.astype(np.float32).tobytes()),
                    "4f",
                    "in_joints",
                ),
                (ctx.buffer(mesh.weights.tobytes()), "4f", "in_weights"),
            ],
            index_buffer=ctx.buffer(mesh.indices.tobytes()),
            index_element_size=4,
        )

    @staticmethod
    def _build_pixel_texture(ctx: moderngl.Context, payload: bytes) -> moderngl.Texture:
        image = Image.open(io.BytesIO(payload)).convert("RGBA")
        texture = ctx.texture(image.size, 4, image.tobytes())
        texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        return texture

    def _build_static_draws(
        self, ctx: moderngl.Context, data: CarData, texture_filter: int
    ) -> tuple[_StaticDraw, ...]:
        textures: list[moderngl.Texture] = []
        for payload in data.textures:
            image = Image.open(io.BytesIO(payload)).convert("RGBA")
            texture = ctx.texture(image.size, 4, image.tobytes())
            texture.filter = (texture_filter, texture_filter)
            textures.append(texture)
        draws: list[_StaticDraw] = []
        for part in data.parts:
            vao = ctx.vertex_array(
                self._static_program,
                [
                    (ctx.buffer(part.positions.tobytes()), "3f", "in_position"),
                    (ctx.buffer(part.normals.tobytes()), "3f", "in_normal"),
                    (ctx.buffer(part.uvs.tobytes()), "2f", "in_uv"),
                ],
                index_buffer=ctx.buffer(part.indices.tobytes()),
                index_element_size=4,
            )
            draws.append(
                _StaticDraw(
                    vao=vao,
                    node=part.node,
                    local=translation(part.translation),
                    base_color=part.base_color,
                    texture=None if part.texture is None else textures[part.texture],
                )
            )
        return tuple(draws)

    def render(
        self,
        *,
        view: Mat4,
        proj: Mat4,
        model: Mat4,
        joint_matrices: NDArray[np.float64],
        car_model: Mat4 | None = None,
        car_locals: Mapping[str, Mat4] | None = None,
        gun_model: Mat4 | None = None,
        overlay_lines: tuple[
            tuple[NDArray[np.float32], tuple[float, float, float, float]], ...
        ] = (),
        cop_groups: tuple[tuple[NDArray[np.float64], tuple[Mat4, ...]], ...] = (),
    ) -> None:
        ctx = self._ctx
        # Com a cidade em cena o fundo é o céu e a neblina liga; o grid branco
        # sai do modo normal (D20/Q28). Sem cidade, o mundo antigo continua.
        city_active = bool(self._city_draws)
        ctx.clear(*(SKY_COLOR if city_active else BACKGROUND), depth=1.0)
        fog_start, fog_end = (FOG_START, FOG_END) if city_active else _NO_FOG
        for u_color, u_start, u_end in self._fog_uniforms:
            u_color.value = SKY_COLOR
            u_start.value = fog_start
            u_end.value = fog_end

        if city_active and self._city_texture is not None:
            self._u_city_proj.write(to_gl(proj))
            self._u_city_view.write(to_gl(view))
            self._city_texture.use(location=0)
            self._u_city_texture.value = 0
            for draw in self._city_draws:
                draw.vao.render(moderngl.TRIANGLES, instances=draw.instances)

        self._u_flat_proj.write(to_gl(proj))
        self._u_flat_view.write(to_gl(view))
        if not city_active:
            self._u_flat_color.value = GRID_COLOR
            self._grid_vao.render(moderngl.LINES, vertices=self._grid_vertex_count)

        for vertices, color in overlay_lines:
            clipped = vertices[:_OVERLAY_MAX_VERTICES]
            if len(clipped) == 0:
                continue
            self._overlay_vbo.orphan()
            self._overlay_vbo.write(np.ascontiguousarray(clipped, np.float32))
            self._u_flat_color.value = color
            self._overlay_vao.render(moderngl.LINES, vertices=len(clipped))

        opaque = tuple(d for d in self._car_draws if d.base_color[3] >= 1.0)
        translucent = tuple(d for d in self._car_draws if d.base_color[3] < 1.0)

        if opaque and car_model is not None:
            self._render_static(view, proj, car_model, car_locals or {}, opaque)
        if self._gun_draws and gun_model is not None:
            self._render_static(view, proj, gun_model, {}, self._gun_draws)

        self._u_char_proj.write(to_gl(proj))
        self._u_char_view.write(to_gl(view))
        self._u_char_model.write(to_gl(model))
        self._u_char_joints.write(_joints_to_gl(joint_matrices))
        self._texture.use(location=0)
        self._u_char_texture.value = 0
        self._character_vao.render(moderngl.TRIANGLES)

        # Policiais: grupos por pose — u_joints escrito uma vez por grupo (Q17).
        if self._cop_vao is not None and self._cop_texture is not None:
            self._cop_texture.use(location=0)
            for joints, cop_models in cop_groups:
                self._u_char_joints.write(_joints_to_gl(joints))
                for cop_model in cop_models:
                    self._u_char_model.write(to_gl(cop_model))
                    self._cop_vao.render(moderngl.TRIANGLES)

        # Vidros por último, com blending, para o motorista aparecer através.
        if translucent and car_model is not None:
            ctx.enable(moderngl.BLEND)
            ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
            self._render_static(view, proj, car_model, car_locals or {}, translucent)
            ctx.disable(moderngl.BLEND)

    def _render_static(
        self,
        view: Mat4,
        proj: Mat4,
        model: Mat4,
        locals_by_node: Mapping[str, Mat4],
        draws: tuple[_StaticDraw, ...],
    ) -> None:
        self._u_static_proj.write(to_gl(proj))
        self._u_static_view.write(to_gl(view))
        for draw in draws:
            local = locals_by_node.get(draw.node, draw.local)
            self._u_static_model.write(to_gl(model @ local))
            self._u_static_color.value = draw.base_color
            if draw.texture is not None:
                draw.texture.use(location=0)
                self._u_static_texture.value = 0
                self._u_static_use_tex.value = True
            else:
                self._u_static_use_tex.value = False
            draw.vao.render(moderngl.TRIANGLES)

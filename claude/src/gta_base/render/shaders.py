"""Fontes GLSL 330 do projeto (constantes puras; a compilação fica no renderer)."""

from __future__ import annotations

from typing import Final

from gta_base.config import MAX_JOINTS

CHARACTER_VERTEX: Final[str] = f"""
#version 330
uniform mat4 u_proj;
uniform mat4 u_view;
uniform mat4 u_model;
uniform mat4 u_joints[{MAX_JOINTS}];

in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
in vec4 in_joints;
in vec4 in_weights;

out vec3 v_normal;
out vec2 v_uv;
out float v_view_dist;

void main() {{
    mat4 skin =
        in_weights.x * u_joints[int(in_joints.x)] +
        in_weights.y * u_joints[int(in_joints.y)] +
        in_weights.z * u_joints[int(in_joints.z)] +
        in_weights.w * u_joints[int(in_joints.w)];
    vec4 world = u_model * skin * vec4(in_position, 1.0);
    vec4 view_pos = u_view * world;
    gl_Position = u_proj * view_pos;
    v_normal = mat3(u_model) * mat3(skin) * in_normal;
    v_uv = in_uv;
    v_view_dist = length(view_pos.xyz);
}}
"""

# Neblina linear por distância ao olho (decisions.md Q28): mistura para a cor
# do céu; com u_fog_end enorme o efeito é nulo (modo sem cidade).
_FOG_GLSL: Final[str] = """
uniform vec3 u_fog_color;
uniform float u_fog_start;
uniform float u_fog_end;

vec3 apply_fog(vec3 color, float dist) {
    float amount = clamp((dist - u_fog_start) / (u_fog_end - u_fog_start),
                         0.0, 1.0);
    return mix(color, u_fog_color, amount);
}
"""

CHARACTER_FRAGMENT: Final[str] = f"""
#version 330
uniform sampler2D u_texture;
{_FOG_GLSL}
in vec3 v_normal;
in vec2 v_uv;
in float v_view_dist;

out vec4 frag_color;

const vec3 LIGHT_DIR = normalize(vec3(0.4, 1.0, 0.6));

void main() {{
    vec3 normal = normalize(v_normal);
    float diffuse = max(dot(normal, LIGHT_DIR), 0.0);
    vec3 base = texture(u_texture, v_uv).rgb;
    vec3 color = base * (0.45 + 0.55 * diffuse);
    frag_color = vec4(apply_fog(color, v_view_dist), 1.0);
}}
"""

STATIC_VERTEX: Final[str] = """
#version 330
uniform mat4 u_proj;
uniform mat4 u_view;
uniform mat4 u_model;

in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;

out vec3 v_normal;
out vec2 v_uv;
out float v_view_dist;

void main() {
    vec4 view_pos = u_view * u_model * vec4(in_position, 1.0);
    gl_Position = u_proj * view_pos;
    v_normal = mat3(u_model) * in_normal;
    v_uv = in_uv;
    v_view_dist = length(view_pos.xyz);
}
"""

STATIC_FRAGMENT: Final[str] = f"""
#version 330
uniform sampler2D u_texture;
uniform vec4 u_base_color;
uniform bool u_use_texture;
{_FOG_GLSL}
in vec3 v_normal;
in vec2 v_uv;
in float v_view_dist;

out vec4 frag_color;

const vec3 LIGHT_DIR = normalize(vec3(0.4, 1.0, 0.6));

void main() {{
    vec3 normal = normalize(v_normal);
    float diffuse = max(dot(normal, LIGHT_DIR), 0.0);
    vec3 base = u_base_color.rgb;
    if (u_use_texture) {{
        base *= texture(u_texture, v_uv).rgb;
    }}
    vec3 color = base * (0.45 + 0.55 * diffuse);
    frag_color = vec4(apply_fog(color, v_view_dist), u_base_color.a);
}}
"""

CITY_VERTEX: Final[str] = """
#version 330
uniform mat4 u_proj;
uniform mat4 u_view;

in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
// Model matrix por instância (decisions.md Q23): 4 colunas com divisor 1.
in vec4 in_model0;
in vec4 in_model1;
in vec4 in_model2;
in vec4 in_model3;

out vec3 v_normal;
out vec2 v_uv;
out float v_view_dist;

void main() {
    mat4 model = mat4(in_model0, in_model1, in_model2, in_model3);
    vec4 view_pos = u_view * model * vec4(in_position, 1.0);
    gl_Position = u_proj * view_pos;
    v_normal = mat3(model) * in_normal;
    v_uv = in_uv;
    v_view_dist = length(view_pos.xyz);
}
"""

CITY_FRAGMENT: Final[str] = f"""
#version 330
uniform sampler2D u_texture;
{_FOG_GLSL}
in vec3 v_normal;
in vec2 v_uv;
in float v_view_dist;

out vec4 frag_color;

const vec3 LIGHT_DIR = normalize(vec3(0.4, 1.0, 0.6));

void main() {{
    vec3 normal = normalize(v_normal);
    float diffuse = max(dot(normal, LIGHT_DIR), 0.0);
    vec3 base = texture(u_texture, v_uv).rgb;
    frag_color = vec4(apply_fog(base * (0.45 + 0.55 * diffuse), v_view_dist), 1.0);
}}
"""

FLAT_VERTEX: Final[str] = """
#version 330
uniform mat4 u_proj;
uniform mat4 u_view;

in vec3 in_position;

void main() {
    gl_Position = u_proj * u_view * vec4(in_position, 1.0);
}
"""

FLAT_FRAGMENT: Final[str] = """
#version 330
uniform vec4 u_color;

out vec4 frag_color;

void main() {
    frag_color = u_color;
}
"""

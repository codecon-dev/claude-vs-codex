"""Álgebra 3D pura sobre numpy (float64; conversão para GL só na borda).

Convenções: matrizes 4x4 column-vector (`M @ v`), sistema right-handed do glTF
(+Y up, frente +Z, metros); quatérnios na ordem (x, y, z, w) do glTF.
Os arrays retornados são novos a cada chamada e nunca mutados depois de criados.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

type Mat4 = NDArray[np.float64]
type Vec3 = tuple[float, float, float]
type Quat = tuple[float, float, float, float]

IDENTITY_QUAT: Quat = (0.0, 0.0, 0.0, 1.0)
ONE_SCALE: Vec3 = (1.0, 1.0, 1.0)
ZERO_VEC3: Vec3 = (0.0, 0.0, 0.0)


def identity() -> Mat4:
    return np.eye(4, dtype=np.float64)


def translation(v: Vec3) -> Mat4:
    m = identity()
    m[:3, 3] = v
    return m


def scaling(v: Vec3) -> Mat4:
    m = identity()
    m[0, 0], m[1, 1], m[2, 2] = v
    return m


def rotation_y(angle: float) -> Mat4:
    c, s = math.cos(angle), math.sin(angle)
    m = identity()
    m[0, 0], m[0, 2] = c, s
    m[2, 0], m[2, 2] = -s, c
    return m


def rotation_x(angle: float) -> Mat4:
    c, s = math.cos(angle), math.sin(angle)
    m = identity()
    m[1, 1], m[1, 2] = c, -s
    m[2, 1], m[2, 2] = s, c
    return m


def rotation_z(angle: float) -> Mat4:
    c, s = math.cos(angle), math.sin(angle)
    m = identity()
    m[0, 0], m[0, 1] = c, -s
    m[1, 0], m[1, 1] = s, c
    return m


def quat_to_mat4(q: Quat) -> Mat4:
    x, y, z, w = q
    n = math.sqrt(x * x + y * y + z * z + w * w)
    if n == 0.0:
        return identity()
    x, y, z, w = x / n, y / n, z / n, w / n
    m = identity()
    m[0, 0] = 1.0 - 2.0 * (y * y + z * z)
    m[0, 1] = 2.0 * (x * y - z * w)
    m[0, 2] = 2.0 * (x * z + y * w)
    m[1, 0] = 2.0 * (x * y + z * w)
    m[1, 1] = 1.0 - 2.0 * (x * x + z * z)
    m[1, 2] = 2.0 * (y * z - x * w)
    m[2, 0] = 2.0 * (x * z - y * w)
    m[2, 1] = 2.0 * (y * z + x * w)
    m[2, 2] = 1.0 - 2.0 * (x * x + y * y)
    return m


def trs_to_mat4(t: Vec3, r: Quat, s: Vec3) -> Mat4:
    return translation(t) @ quat_to_mat4(r) @ scaling(s)


def perspective(fov_y: float, aspect: float, near: float, far: float) -> Mat4:
    f = 1.0 / math.tan(fov_y / 2.0)
    m = np.zeros((4, 4), dtype=np.float64)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = 2.0 * far * near / (near - far)
    m[3, 2] = -1.0
    return m


def look_at(eye: Vec3, target: Vec3, up: Vec3) -> Mat4:
    eye_v = np.array(eye, dtype=np.float64)
    forward = np.array(target, dtype=np.float64) - eye_v
    forward = forward / np.linalg.norm(forward)
    right = np.cross(forward, np.array(up, dtype=np.float64))
    right = right / np.linalg.norm(right)
    true_up = np.cross(right, forward)
    m = identity()
    m[0, :3], m[1, :3], m[2, :3] = right, true_up, -forward
    m[0, 3] = -float(right @ eye_v)
    m[1, 3] = -float(true_up @ eye_v)
    m[2, 3] = float(forward @ eye_v)
    return m


def lerp_vec3(a: Vec3, b: Vec3, alpha: float) -> Vec3:
    return (
        a[0] + (b[0] - a[0]) * alpha,
        a[1] + (b[1] - a[1]) * alpha,
        a[2] + (b[2] - a[2]) * alpha,
    )


def slerp(a: Quat, b: Quat, alpha: float) -> Quat:
    """Interpolação esférica de quatérnios (pseudocódigo do tutorial Khronos)."""
    dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
    if dot < 0.0:
        b = (-b[0], -b[1], -b[2], -b[3])
        dot = -dot
    if dot > 0.9995:
        q = lerp_quat(a, b, alpha)
        return normalize_quat(q)
    theta = math.acos(dot)
    sin_theta = math.sin(theta)
    wa = math.sin((1.0 - alpha) * theta) / sin_theta
    wb = math.sin(alpha * theta) / sin_theta
    return (
        wa * a[0] + wb * b[0],
        wa * a[1] + wb * b[1],
        wa * a[2] + wb * b[2],
        wa * a[3] + wb * b[3],
    )


def lerp_quat(a: Quat, b: Quat, alpha: float) -> Quat:
    return (
        a[0] + (b[0] - a[0]) * alpha,
        a[1] + (b[1] - a[1]) * alpha,
        a[2] + (b[2] - a[2]) * alpha,
        a[3] + (b[3] - a[3]) * alpha,
    )


def normalize_quat(q: Quat) -> Quat:
    n = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3])
    if n == 0.0:
        return IDENTITY_QUAT
    return (q[0] / n, q[1] / n, q[2] / n, q[3] / n)


def to_gl(m: Mat4) -> bytes:
    """Converte para o layout column-major float32 esperado pelo OpenGL."""
    return np.ascontiguousarray(m.T, dtype=np.float32).tobytes()

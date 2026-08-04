"""Amostragem de keyframes de um clipe (puro).

LINEAR: lerp para translação/escala, slerp para rotação (convenção glTF).
STEP: segura o keyframe anterior.
"""

from __future__ import annotations

import numpy as np

from gta_base.animation.pose import LocalTransform, Pose
from gta_base.assets.loader import ChannelData, ClipData, Interpolation, NodeData
from gta_base.core.math3d import Quat, Vec3, lerp_vec3, normalize_quat, slerp


def _segment(channel: ChannelData, t: float) -> tuple[int, int, float]:
    """Índices (anterior, próximo) e fração alpha para o instante t (clampado)."""
    times = channel.times
    if t <= float(times[0]):
        return 0, 0, 0.0
    if t >= float(times[-1]):
        last = len(times) - 1
        return last, last, 0.0
    nxt = int(np.searchsorted(times, t, side="right"))
    prev = nxt - 1
    t0, t1 = float(times[prev]), float(times[nxt])
    alpha = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
    return prev, nxt, alpha


def _sample_vec3(channel: ChannelData, t: float) -> Vec3:
    prev, nxt, alpha = _segment(channel, t)
    a = (
        float(channel.values[prev][0]),
        float(channel.values[prev][1]),
        float(channel.values[prev][2]),
    )
    if channel.interpolation is Interpolation.STEP or prev == nxt:
        return a
    b = (
        float(channel.values[nxt][0]),
        float(channel.values[nxt][1]),
        float(channel.values[nxt][2]),
    )
    return lerp_vec3(a, b, alpha)


def _sample_quat(channel: ChannelData, t: float) -> Quat:
    prev, nxt, alpha = _segment(channel, t)
    a = (
        float(channel.values[prev][0]),
        float(channel.values[prev][1]),
        float(channel.values[prev][2]),
        float(channel.values[prev][3]),
    )
    if channel.interpolation is Interpolation.STEP or prev == nxt:
        return normalize_quat(a)
    b = (
        float(channel.values[nxt][0]),
        float(channel.values[nxt][1]),
        float(channel.values[nxt][2]),
        float(channel.values[nxt][3]),
    )
    return slerp(a, b, alpha)


def sample_clip(
    clip: ClipData,
    nodes: tuple[NodeData, ...],
    t: float,
    *,
    loop: bool = True,
) -> Pose:
    """Pose no instante t: começa da pose de descanso e aplica os canais."""
    time = t % clip.duration if loop and clip.duration > 0.0 else t
    pose: dict[int, LocalTransform] = {}
    for index, node in enumerate(nodes):
        translation_channel = clip.channels.get((index, "translation"))
        rotation_channel = clip.channels.get((index, "rotation"))
        scale_channel = clip.channels.get((index, "scale"))
        pose[index] = LocalTransform(
            translation=(
                _sample_vec3(translation_channel, time)
                if translation_channel
                else node.translation
            ),
            rotation=(
                _sample_quat(rotation_channel, time)
                if rotation_channel
                else node.rotation
            ),
            scale=_sample_vec3(scale_channel, time) if scale_channel else node.scale,
        )
    return pose

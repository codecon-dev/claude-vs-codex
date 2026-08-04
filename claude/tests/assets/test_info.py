"""Portão da fase 2: o GLB versionado tem clipes nomeados, skin e textura."""

from __future__ import annotations

from gta_base.assets import read_glb_info
from gta_base.config import CHARACTER_GLB, EXPECTED_HEIGHT_RANGE, ClipName


def test_glb_exists() -> None:
    assert CHARACTER_GLB.is_file(), (
        f"{CHARACTER_GLB} ausente — rode a conversão (docs/pipeline-assets.md)"
    )


def test_glb_has_all_named_clips() -> None:
    info = read_glb_info(CHARACTER_GLB)
    assert info.clip_names == tuple(sorted(ClipName))


def test_glb_has_skin_and_embedded_texture() -> None:
    info = read_glb_info(CHARACTER_GLB)
    assert info.has_skin
    assert info.joint_count == 39
    assert info.has_embedded_texture


def test_glb_height_is_in_meters() -> None:
    info = read_glb_info(CHARACTER_GLB)
    low, high = EXPECTED_HEIGHT_RANGE
    assert low <= info.height_meters <= high, info.height_meters

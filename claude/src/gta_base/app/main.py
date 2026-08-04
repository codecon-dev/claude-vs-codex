"""Ponto de entrada — MÓDULO IMPURO (janela, relógio, GPU).

`uv run python -m gta_base` abre a janela numa cidade procedural (prompt5:
layout puro de `city/` por semente, desenhado por instancing — Q23/Q26): WASD
move (Shift corre), o mouse orbita a câmera, **E** entra/sai do carro, **F**
saca/guarda a Colt 1911, **ESPAÇO** dispara (hitscan na direção da câmera,
decisions.md Q13/Q14), ESC fecha. Dentro do carro a arma é guardada (D11). O
primeiro disparo arma a perseguição policial (prompt4 §4), com os spawns
levados à via pública mais próxima. Jogador e carro colidem com os prédios
(`city/collision`, D19). `--screenshot saida.png` renderiza um frame offscreen
e sai (`--pose driving` ao volante; `--pose shooting` mirando; `--pose
pursuit` a perseguição; `--pose city` a vista aérea com 100 policiais).

A casca segue a regra da spec: lê entrada e relógio, chama o núcleo puro
(`core.state`, `core.possession`, `vehicle`, `animation`), e entrega o
resultado ao renderizador.
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import moderngl
import moderngl_window
import numpy as np
from numpy.typing import NDArray
from PIL import Image

from gta_base.animation.blend import animation_pose
from gta_base.animation.pose import Pose, global_transforms, joint_matrices
from gta_base.animation.rootmotion import remove_root_motion
from gta_base.animation.sampling import sample_clip
from gta_base.assets.car import CarData, load_car
from gta_base.assets.loader import CharacterData, load_character
from gta_base.camera.orbit import OrbitCamera, orbit, view_matrix
from gta_base.city.collision import resolve_movement
from gta_base.city.layout import (
    Placement,
    building_aabbs,
    generate_city,
    is_road_tile,
    nearest_road_position,
    road_positions,
)
from gta_base.config import (
    CAMERA_DISTANCE,
    CAMERA_DRIVE_DISTANCE,
    CAMERA_DRIVE_HEIGHT_OFFSET,
    CAMERA_HEIGHT_OFFSET,
    CAMERA_ORBIT_SENSITIVITY,
    CAR_COLLISION_RADIUS,
    CAR_GLB,
    CHARACTER_GLB,
    CITY_GLB,
    CITY_SEED,
    CITY_TILE_SIZE,
    COP_GLB,
    COP_POSE_BUCKETS,
    GL_VERSION,
    GUN_AIM_NODE,
    GUN_GLB,
    GUN_HAND_NODE,
    PLAYER_COLLISION_RADIUS,
    POLICE_SEED,
    SHOT_MARK_HALF_SIZE,
    SHOT_TRACER_SECONDS,
    WINDOW_SIZE,
    WINDOW_TITLE,
    ClipName,
    CopClipName,
)
from gta_base.core.math3d import (
    Mat4,
    Vec3,
    identity,
    perspective,
    rotation_y,
    translation,
)
from gta_base.core.possession import (
    INITIAL_POSSESSION,
    PlayerMode,
    PossessionState,
    update_possession,
)
from gta_base.core.state import INITIAL_STATE, GameState, update
from gta_base.input.intent import Key, intent_from_keys
from gta_base.police.cop import Cop, CopMode
from gta_base.police.force import (
    INITIAL_POLICE_FORCE,
    PoliceForce,
    player_fired,
    register_kill,
    update_force,
)
from gta_base.police.hit import hit_cop_index
from gta_base.render.geometry import segment_lines, shot_mark_lines
from gta_base.render.renderer import MARK_COLOR, TRACER_COLOR, SceneRenderer
from gta_base.vehicle.anchors import (
    distance_to_door,
    seat_world_position,
    transition_pose,
)
from gta_base.vehicle.model import (
    INITIAL_VEHICLE_STATE,
    VehicleState,
    update_vehicle,
)
from gta_base.vehicle.wheels import wheel_local_matrices
from gta_base.weapon.aim import aim_overlay
from gta_base.weapon.ballistics import (
    aim_direction,
    ground_hit,
    muzzle_position,
    tracer_end,
)
from gta_base.weapon.model import (
    INITIAL_WEAPON_STATE,
    holster,
    tick_weapon,
    toggle_holster,
    try_fire,
)
from gta_base.weapon.socket import gun_attach_transform, node_index_by_name

FOV_Y = math.radians(60.0)
# FAR cobre a diagonal visível da cidade; a neblina satura em FOG_END=180 m e
# mascara o recorte (decisions.md Q28).
NEAR, FAR = 0.1, 400.0
CLIP_TIME_EPSILON = 1e-3  # clampa clipes não-loop antes do wrap (decisions.md Q7)
_MARKS_MAX = 64  # marcas de tiro mantidas no chão (as mais recentes)

# Preview do policial (POL-2): parado ao lado do carro, sem comportamento.
_COP_PREVIEW_POSITION = (-4.2, 0.0, 0.6)
_COP_PREVIEW_HEADING = 1.7  # de frente para o jogador

# O layout da cidade é dado puro por semente (D16); a casca só o converte em
# buffers de instância (Q23) e o consulta para colisão e spawns.
_CITY_PLACEMENTS = generate_city(CITY_SEED)
_CITY_AABBS = building_aabbs(_CITY_PLACEMENTS)
_CITY_ROADS = road_positions(_CITY_PLACEMENTS)


def _instance_matrix(
    tile_x: int, tile_z: int, quarter_turns: int
) -> NDArray[np.float32]:
    """Model matrix de um módulo no tile, como 16 floats column-major (Q23)."""
    world = translation(
        (tile_x * CITY_TILE_SIZE, 0.0, tile_z * CITY_TILE_SIZE)
    ) @ rotation_y(quarter_turns * math.pi / 2.0)
    return np.ascontiguousarray(world.T, dtype=np.float32).reshape(16)


def _city_instances(
    placements: tuple[Placement, ...],
) -> dict[str, NDArray[np.float32]]:
    """Placements -> matrizes por tipo de módulo, para o draw instanciado."""
    rows: dict[str, list[NDArray[np.float32]]] = {}
    for p in placements:
        rows.setdefault(str(p.module), []).append(
            _instance_matrix(p.tile_x, p.tile_z, p.quarter_turns)
        )
    return {name: np.stack(matrices) for name, matrices in rows.items()}


def _on_road(position: Vec3) -> bool:
    return is_road_tile(
        round(position[0] / CITY_TILE_SIZE), round(position[2] / CITY_TILE_SIZE)
    )


def _snap_spawns_to_roads(force: PoliceForce) -> PoliceForce:
    """Policiais recém-nascidos aparecem em via pública (CITY-5): a casca
    aplica a consulta pura da city/ sem tocar nas regras de police/."""
    if not any(
        c.mode is CopMode.SPAWNING and not _on_road(c.position) for c in force.cops
    ):
        return force
    cops = tuple(
        replace(c, position=nearest_road_position(_CITY_ROADS, c.position))
        if c.mode is CopMode.SPAWNING and not _on_road(c.position)
        else c
        for c in force.cops
    )
    return replace(force, cops=cops)


def _staged_swarm() -> PoliceForce:
    """100 policiais em perseguição na rua norte (evidência CITY-2)."""
    cops = []
    for i in range(100):
        column = (-3.0, -1.0, 1.0, 3.0)[i % 4]
        z = 6.0 + 2.4 * (i // 4)
        cops.append(
            Cop(
                (column, 0.0, z),
                math.atan2(-column, -z),
                CopMode.CHASING,
                (i * 0.37) % 0.7,
            )
        )
    return PoliceForce(active=True, wanted=42, cops=tuple(cops))


def _projection(size: tuple[int, int]) -> Mat4:
    return perspective(FOV_Y, size[0] / size[1], NEAR, FAR)


def _idle_pose(character: CharacterData, t: float) -> Pose:
    return sample_clip(character.clips[ClipName.NEUTRAL_IDLE], character.nodes, t)


def _clip_pose(
    character: CharacterData, name: ClipName, t: float, *, loop: bool
) -> Pose:
    """Pose de um clipe de veículo, sem root motion, clampada se não-loop."""
    clip = character.clips[name]
    if loop:
        clip_time = t % clip.duration if clip.duration > 0.0 else 0.0
    else:
        clip_time = min(t, clip.duration - CLIP_TIME_EPSILON)
    pose = sample_clip(clip, character.nodes, clip_time, loop=False)
    return remove_root_motion(pose, clip, character.nodes, clip_time)


def _gun_in_hand(character: CharacterData, pose: Pose, model: Mat4) -> Mat4:
    """Model matrix da arma no mundo: modelo @ global(hand_right) @ SOCKET."""
    hand = node_index_by_name(character.nodes, GUN_HAND_NODE)
    hand_global = global_transforms(character.nodes, pose)[hand]
    return model @ gun_attach_transform(hand_global)


def _cop_preview_group(
    cop: CharacterData,
) -> tuple[NDArray[np.float64], tuple[Mat4, ...]]:
    """Um policial parado em meio-passo (não há clipe de idle; prompt4 §2.1)."""
    clip = cop.clips[CopClipName.WALKING]
    pose = sample_clip(clip, cop.nodes, 0.4, loop=False)
    pose = remove_root_motion(pose, clip, cop.nodes, 0.4)
    joints = joint_matrices(cop.nodes, pose, cop.skin)
    model = translation(_COP_PREVIEW_POSITION) @ rotation_y(_COP_PREVIEW_HEADING)
    return joints, (model,)


def _staged_pursuit() -> PoliceForce:
    """Cena montada para a evidência POL-5: perseguição, tiro e um caído."""

    def facing_origin(x: float, z: float) -> float:
        return math.atan2(-x, -z)

    return PoliceForce(
        active=True,
        wanted=3,
        cops=(
            Cop((-3.0, 0.0, 6.0), facing_origin(-3.0, 6.0), CopMode.CHASING, 0.2),
            Cop((4.0, 0.0, 7.5), facing_origin(4.0, 7.5), CopMode.CHASING, 0.55),
            # Em via pública (CITY-5): x=-4,0 fica no tile de rua da origem.
            Cop((-4.0, 0.0, 9.5), facing_origin(-4.0, 9.5), CopMode.CHASING, 0.8),
            Cop((1.0, 0.0, 5.0), facing_origin(1.0, 5.0), CopMode.SHOOTING, 0.3),
            Cop((2.5, 0.0, 3.5), facing_origin(2.5, 3.5), CopMode.DEAD, 2.0),
        ),
    )


def _cop_clip_for(mode: CopMode) -> tuple[CopClipName, bool]:
    """Clipe e se ele faz loop, por modo (não há idle nem aim; prompt4 §2.1)."""
    match mode:
        case CopMode.SPAWNING | CopMode.CHASING:
            return CopClipName.RUNNING, True
        case CopMode.SHOOTING:
            return CopClipName.SHOOTING, True
        case CopMode.DYING:
            return CopClipName.DYING, False
        case CopMode.DEAD:
            return CopClipName.DEAD, True


def _cop_groups(
    cop: CharacterData, force: PoliceForce
) -> tuple[tuple[NDArray[np.float64], tuple[Mat4, ...]], ...]:
    """Grupos por pose quantizada (pose pooling, decisions.md Q17): policiais
    no mesmo clipe e balde de fase compartilham amostragem e `u_joints`."""
    joints_by_key: dict[tuple[CopClipName, int], NDArray[np.float64]] = {}
    models_by_key: dict[tuple[CopClipName, int], list[Mat4]] = {}
    for unit in force.cops:
        clip_name, loop = _cop_clip_for(unit.mode)
        clip = cop.clips[clip_name]
        if loop:
            bucket = int(unit.timer / clip.duration * COP_POSE_BUCKETS) % (
                COP_POSE_BUCKETS
            )
        else:
            fraction = min(unit.timer / clip.duration, 1.0)
            bucket = min(int(fraction * COP_POSE_BUCKETS), COP_POSE_BUCKETS - 1)
        key = (clip_name, bucket)
        if key not in joints_by_key:
            t = min(
                (bucket + 0.5) / COP_POSE_BUCKETS * clip.duration,
                clip.duration - CLIP_TIME_EPSILON,
            )
            pose = sample_clip(clip, cop.nodes, t, loop=False)
            pose = remove_root_motion(pose, clip, cop.nodes, t)
            joints_by_key[key] = joint_matrices(cop.nodes, pose, cop.skin)
            models_by_key[key] = []
        models_by_key[key].append(translation(unit.position) @ rotation_y(unit.heading))
    return tuple(
        (joints_by_key[key], tuple(models)) for key, models in models_by_key.items()
    )


def _car_model(vehicle: VehicleState) -> Mat4:
    return translation(vehicle.position) @ rotation_y(vehicle.heading)


def _car_locals(car: CarData, vehicle: VehicleState) -> dict[str, Mat4]:
    return wheel_local_matrices(
        car.wheel_translations, vehicle.wheel_spin, vehicle.steer
    )


def render_screenshot(
    character: CharacterData,
    car: CarData,
    gun: CarData,
    cop: CharacterData,
    city: CarData,
    out_path: Path,
    pose: str,
) -> None:
    """Um frame offscreen (contexto standalone, sem janela)."""
    size = WINDOW_SIZE
    ctx = moderngl.create_context(standalone=True, require=330)
    fbo = ctx.framebuffer(
        color_attachments=[ctx.renderbuffer(size, components=4)],
        depth_attachment=ctx.depth_renderbuffer(size),
    )
    fbo.use()
    renderer = SceneRenderer(ctx, character, car, gun, cop, city)
    renderer.set_city_instances(_city_instances(_CITY_PLACEMENTS))
    vehicle = INITIAL_VEHICLE_STATE

    if pose == "driving":
        seat = seat_world_position(vehicle)
        model = translation(seat) @ rotation_y(vehicle.heading)
        character_pose = _clip_pose(character, ClipName.DRIVING, t=1.0, loop=True)
        # De frente-esquerda, perto: o motorista aparece pelo para-brisa.
        camera = OrbitCamera(
            yaw=vehicle.heading + math.radians(25.0), pitch=0.25, distance=4.0
        )
        view = view_matrix(camera, vehicle.position, CAMERA_DRIVE_HEIGHT_OFFSET)
    elif pose == "shooting":
        model = identity()
        aim_node = node_index_by_name(character.nodes, GUN_AIM_NODE)
        character_pose = aim_overlay(_idle_pose(character, t=1.0), aim_node, 1.0, 0.0)
        # Lateral direita elevada: braço erguido, traçante e marca em quadro
        # (ângulo escolhido projetando boca e impacto para NDC dentro de ±1).
        camera = OrbitCamera(yaw=math.radians(70.0), pitch=0.45, distance=5.0)
        view = view_matrix(camera, (0.0, 0.0, 0.0))
    elif pose == "pursuit":
        model = identity()
        aim_node = node_index_by_name(character.nodes, GUN_AIM_NODE)
        character_pose = aim_overlay(_idle_pose(character, t=1.0), aim_node, 1.0, 0.0)
        camera = OrbitCamera(yaw=math.radians(115.0), pitch=0.42, distance=9.0)
        view = view_matrix(camera, (0.0, 0.0, 2.0))
    elif pose == "city":
        # Evidência CITY-2: a malha de módulos com o carro e 100 policiais.
        model = identity()
        character_pose = _idle_pose(character, t=1.0)
        camera = OrbitCamera(yaw=math.radians(195.0), pitch=0.5, distance=18.0)
        view = view_matrix(camera, (0.0, 0.0, 10.0))
    else:
        model = identity()
        character_pose = _idle_pose(character, t=1.0)
        view = view_matrix(OrbitCamera(yaw=math.radians(30.0)), (0.0, 0.0, 0.0))

    # No carro a arma fica guardada (D11); a pé ela aparece na mão.
    gun_model = (
        None if pose == "driving" else _gun_in_hand(character, character_pose, model)
    )
    overlay_lines: tuple[
        tuple[NDArray[np.float32], tuple[float, float, float, float]], ...
    ] = ()
    if pose == "shooting" and gun_model is not None:
        origin = muzzle_position(gun_model)
        # No frame estático o tiro sai na direção do corpo (+Z), inclinado
        # para baixo o bastante para o impacto cair dentro do quadro.
        direction = aim_direction(math.pi, 0.55)
        hit = ground_hit(origin, direction)
        marks = shot_mark_lines(hit, SHOT_MARK_HALF_SIZE) if hit else []
        overlay_lines = (
            (segment_lines(marks), MARK_COLOR),
            (segment_lines([(origin, tracer_end(origin, direction))]), TRACER_COLOR),
        )

    if pose == "pursuit":
        cop_groups = _cop_groups(cop, _staged_pursuit())
    elif pose == "city":
        cop_groups = _cop_groups(cop, _staged_swarm())
    elif pose == "idle":
        cop_groups = (_cop_preview_group(cop),)
    else:
        cop_groups = ()

    renderer.render(
        view=view,
        proj=_projection(size),
        model=model,
        joint_matrices=joint_matrices(character.nodes, character_pose, character.skin),
        car_model=_car_model(vehicle),
        car_locals=_car_locals(car, vehicle),
        gun_model=gun_model,
        overlay_lines=overlay_lines,
        cop_groups=cop_groups,
    )
    pixels = fbo.read(components=3)
    image = Image.frombytes("RGB", size, pixels).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path)
    print(f"[ok] frame salvo em {out_path}")


def _character_pose(
    character: CharacterData,
    state: GameState,
    possession: PossessionState,
) -> Pose:
    match possession.mode:
        case PlayerMode.ON_FOOT:
            return animation_pose(character.clips, character.nodes, state.animation)
        case PlayerMode.ENTERING:
            return _clip_pose(
                character, ClipName.ENTERING_CAR, possession.timer, loop=False
            )
        case PlayerMode.DRIVING:
            return _clip_pose(character, ClipName.DRIVING, possession.timer, loop=True)
        case PlayerMode.EXITING:
            return _clip_pose(
                character, ClipName.EXITING_CAR, possession.timer, loop=False
            )


def run_window(
    character: CharacterData,
    car: CarData,
    gun: CarData,
    cop: CharacterData,
    city: CarData,
) -> None:
    window_cls = moderngl_window.get_window_cls(
        "moderngl_window.context.pygame2.Window"
    )
    window = window_cls(
        title=WINDOW_TITLE,
        gl_version=GL_VERSION,
        size=WINDOW_SIZE,
        resizable=False,
        vsync=True,
        cursor=False,
    )
    moderngl_window.activate_context(ctx=window.ctx)
    window.mouse_exclusivity = True
    renderer = SceneRenderer(window.ctx, character, car, gun, cop, city)
    renderer.set_city_instances(_city_instances(_CITY_PLACEMENTS))
    proj = _projection(window.size)
    keys = window.keys
    key_map = {
        keys.W: Key.FORWARD,
        keys.S: Key.BACKWARD,
        keys.A: Key.LEFT,
        keys.D: Key.RIGHT,
    }
    enter_duration = character.clips[ClipName.ENTERING_CAR].duration
    exit_duration = character.clips[ClipName.EXITING_CAR].duration
    cop_dying_duration = cop.clips[CopClipName.DYING].duration

    aim_node = node_index_by_name(character.nodes, GUN_AIM_NODE)

    # Estado mutável confinado à casca: teclas, câmera e estados puros correntes.
    pressed: set[Key] = set()
    interact_pending = False
    holster_pending = False
    fire_pending = False
    camera = OrbitCamera()
    state = INITIAL_STATE
    vehicle = INITIAL_VEHICLE_STATE
    possession = INITIAL_POSSESSION
    weapon = INITIAL_WEAPON_STATE
    force = INITIAL_POLICE_FORCE
    clock = 0.0
    tracers: list[tuple[float, Vec3, Vec3]] = []  # (expira_em, boca, fim)
    marks: list[Vec3] = []  # impactos no chão; os últimos _MARKS_MAX ficam

    def on_key(key: int, action: int, modifiers: object) -> None:
        nonlocal pressed, interact_pending, holster_pending, fire_pending
        if key == keys.ESCAPE:
            window.close()
            return
        if key == keys.E and action == keys.ACTION_PRESS:
            interact_pending = True
        if key == keys.F and action == keys.ACTION_PRESS:
            holster_pending = True
        if key == keys.SPACE and action == keys.ACTION_PRESS:
            fire_pending = True
        mapped = key_map.get(key)
        if mapped is not None:
            if action == keys.ACTION_PRESS:
                pressed.add(mapped)
            elif action == keys.ACTION_RELEASE:
                pressed.discard(mapped)
        shift = bool(getattr(modifiers, "shift", False))
        if shift:
            pressed.add(Key.RUN)
        else:
            pressed.discard(Key.RUN)

    def on_mouse(x: int, y: int, dx: int, dy: int) -> None:
        nonlocal camera
        camera = orbit(
            camera,
            -dx * CAMERA_ORBIT_SENSITIVITY,
            dy * CAMERA_ORBIT_SENSITIVITY,
        )

    window.key_event_func = on_key
    window.mouse_position_event_func = on_mouse

    last = time.perf_counter()
    while not window.is_closing:
        now = time.perf_counter()
        dt = min(now - last, 0.1)  # evita saltos após pausas da janela
        last = now

        interact = interact_pending
        interact_pending = False
        draw_toggle = holster_pending
        holster_pending = False
        fire = fire_pending
        fire_pending = False
        intent = intent_from_keys(pressed)

        possession = update_possession(
            possession,
            interact=interact,
            distance_to_door=distance_to_door(state.position, vehicle),
            vehicle_speed=vehicle.speed,
            enter_duration=enter_duration,
            exit_duration=exit_duration,
            dt=dt,
        )
        match possession.mode:
            case PlayerMode.ON_FOOT:
                previous = state.position
                state = update(state, intent, camera.yaw, dt)
                state = replace(
                    state,
                    position=resolve_movement(
                        previous,
                        state.position,
                        PLAYER_COLLISION_RADIUS,
                        _CITY_AABBS,
                    ),
                )
            case PlayerMode.ENTERING:
                position, heading = transition_pose(
                    vehicle, possession.timer / enter_duration, entering=True
                )
                state = replace(state, position=position, heading=heading)
            case PlayerMode.DRIVING:
                previous = vehicle.position
                vehicle = update_vehicle(vehicle, intent, dt)
                vehicle = replace(
                    vehicle,
                    position=resolve_movement(
                        previous,
                        vehicle.position,
                        CAR_COLLISION_RADIUS,
                        _CITY_AABBS,
                    ),
                )
                state = replace(
                    state,
                    position=seat_world_position(vehicle),
                    heading=vehicle.heading,
                )
            case PlayerMode.EXITING:
                position, heading = transition_pose(
                    vehicle, possession.timer / exit_duration, entering=False
                )
                state = replace(state, position=position, heading=heading)

        # Arma: eixo ortogonal à posse (D11) — no carro fica guardada.
        if possession.mode is not PlayerMode.ON_FOOT and weapon.armed:
            weapon = holster(weapon)
        elif draw_toggle and possession.mode is PlayerMode.ON_FOOT:
            weapon = toggle_holster(weapon)
        weapon = tick_weapon(weapon, dt)

        character_pose = _character_pose(character, state, possession)
        if weapon.aim > 0.0:
            character_pose = aim_overlay(
                character_pose, aim_node, weapon.aim, weapon.recoil
            )
        joints = joint_matrices(character.nodes, character_pose, character.skin)
        model = translation(state.position) @ rotation_y(state.heading)
        gun_model = (
            _gun_in_hand(character, character_pose, model)
            if weapon.armed or weapon.aim > 0.0
            else None
        )

        if fire and gun_model is not None:
            weapon, fired = try_fire(weapon)
            if fired:
                origin = muzzle_position(gun_model)
                direction = aim_direction(camera.yaw, camera.pitch)
                tracers.append(
                    (clock + SHOT_TRACER_SECONDS, origin, tracer_end(origin, direction))
                )
                hit = ground_hit(origin, direction)
                if hit is not None:
                    marks.append(hit)
                    del marks[:-_MARKS_MAX]
                # O primeiro tiro arma a perseguição (§4); acerto mata (Q20).
                force = player_fired(force, state.position, camera.yaw, POLICE_SEED)
                victim = hit_cop_index(origin, direction, force.cops)
                if victim is not None:
                    force = register_kill(
                        force, victim, state.position, camera.yaw, POLICE_SEED
                    )
                # Recém-nascidos vão para a via pública mais próxima (CITY-5).
                force = _snap_spawns_to_roads(force)

        force, cop_shots = update_force(force, state.position, cop_dying_duration, dt)
        for shot_origin in cop_shots:
            # Tiro do policial é visual, sem dano (§4): traçante até o torso.
            muzzle = (shot_origin[0], 1.4, shot_origin[2])
            target = (state.position[0], 1.0, state.position[2])
            tracers.append((clock + SHOT_TRACER_SECONDS, muzzle, target))

        clock += dt
        tracers = [t for t in tracers if t[0] > clock]
        mark_segments = [
            seg
            for point in marks
            for seg in shot_mark_lines(point, SHOT_MARK_HALF_SIZE)
        ]
        overlay_lines = (
            (segment_lines(mark_segments), MARK_COLOR),
            (segment_lines([(a, b) for _, a, b in tracers]), TRACER_COLOR),
        )

        if possession.mode is PlayerMode.ON_FOOT:
            camera = replace(camera, distance=CAMERA_DISTANCE)
            view = view_matrix(camera, state.position, CAMERA_HEIGHT_OFFSET)
        else:
            camera = replace(camera, distance=CAMERA_DRIVE_DISTANCE)
            view = view_matrix(camera, vehicle.position, CAMERA_DRIVE_HEIGHT_OFFSET)

        renderer.render(
            view=view,
            proj=proj,
            model=model,
            joint_matrices=joints,
            car_model=_car_model(vehicle),
            car_locals=_car_locals(car, vehicle),
            gun_model=gun_model,
            overlay_lines=overlay_lines,
            cop_groups=_cop_groups(cop, force),
        )
        # Nível de procurado no título (D12) — sem HUD gráfico.
        title = f"{WINDOW_TITLE} — ★ {force.wanted}" if force.active else WINDOW_TITLE
        if window.title != title:
            window.title = title
        window.swap_buffers()
    window.destroy()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="gta-base")
    parser.add_argument("--screenshot", type=Path, default=None)
    parser.add_argument(
        "--pose",
        choices=("idle", "driving", "shooting", "pursuit", "city"),
        default="idle",
    )
    args = parser.parse_args(argv)

    character = load_character(CHARACTER_GLB)
    car = load_car(CAR_GLB)
    gun = load_car(GUN_GLB)  # loader genérico de malha estática (Q16)
    cop = load_character(COP_GLB)  # mesma assinatura, GLB próprio (POL-2)
    city = load_car(CITY_GLB)  # kit da cidade: 15 nós estáticos (D15)
    if args.screenshot is not None:
        render_screenshot(character, car, gun, cop, city, args.screenshot, args.pose)
        return 0
    run_window(character, car, gun, cop, city)
    return 0


def run() -> None:
    raise SystemExit(main(sys.argv[1:]))

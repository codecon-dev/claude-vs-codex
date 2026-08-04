"""Única fonte de verdade para constantes do projeto (ver convenções §5)."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Final

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
CHARACTER_GLB: Final[Path] = REPO_ROOT / "assets" / "ryan_gomes.glb"
CAR_GLB: Final[Path] = REPO_ROOT / "assets" / "generic_car.glb"

GUN_GLB: Final[Path] = REPO_ROOT / "assets" / "colt1911.glb"

# Nó único gravado por tools/convert_gun.py (boca +Z, origem no cabo).
GUN_NODE: Final[str] = "colt1911"
# Dimensões reais de uma 1911 Government (comprimento, altura) em metros —
# Wikipedia en (216 mm), de (219x137 mm) e LiquiSearch (210x133 mm) convergem
# (prompt3.md §10); a conversão aplica fator ~0,5835 sobre o fonte de 0,3702 m.
GUN_DIMENSIONS: Final[tuple[float, float]] = (0.216, 0.135)

# Socket da arma na mão direita (decisions.md D12/Q15). A translação é o
# centroide dos 30 vértices skinnados dominados por `hand_right`, levado ao
# espaço do osso pela inverseBindMatrix (medido em 2026-07-23; eixo Y do osso
# aponta punho -> dedos). A rotação alinha a boca (+Z da arma) com a direção
# de aperto e é fixada por iteração de screenshot (Q15), em radianos XYZ.
GUN_HAND_NODE: Final[str] = "hand_right"
GUN_SOCKET_TRANSLATION: Final[tuple[float, float, float]] = (-0.022, 0.063, 0.043)
# Euler XYZ aplicados como Rz@Ry@Rx, resolvidos analiticamente (Q15, iteração
# 3): R = Bᵀ·D com B = eixos medidos do osso em idle t=1.0 e D = alvo no
# modelo (boca +Z com ~17° para baixo, topo +Y). math.pi de rz desvira a arma
# (o +Y do osso aponta punho->dedos: para baixo com o braço caído).
GUN_SOCKET_ROTATION: Final[tuple[float, float, float]] = (0.5754, 0.1770, 3.1313)

# Boca da arma no espaço local do GLB convertido: centroide dos 71 vértices
# da ponta (+Z), medido em 2026-07-23.
GUN_MUZZLE_OFFSET: Final[tuple[float, float, float]] = (0.0, 0.0726, 0.1555)
GUN_FIRE_COOLDOWN: Final[float] = 0.35  # s entre disparos (semi-auto; jogo)
GUN_SHOT_RANGE: Final[float] = 50.0  # m — alcance do hitscan (decisions.md Q14)

# Camada de mira (decisions.md Q12): rotação LOCAL constante de
# `upper_arm_right` que ergue o braço para a frente (+Z do modelo), resolvida
# analiticamente em 2026-07-23 (local = P⁻¹·Rx(-π/2)·P·L sobre a pose idle;
# recuo usa Rx(-π/2-0,3), chutando a boca ~17° para cima). Quats (x, y, z, w).
GUN_AIM_NODE: Final[str] = "upper_arm_right"
GUN_AIM_ROTATION: Final[tuple[float, float, float, float]] = (
    -0.0022,
    -0.0805,
    0.7671,
    0.6365,
)
GUN_RECOIL_ROTATION: Final[tuple[float, float, float, float]] = (
    0.0821,
    0.0434,
    0.7672,
    0.6347,
)
GUN_AIM_FADE_SECONDS: Final[float] = 0.15  # rampa sacar -> braço erguido
GUN_RECOIL_SECONDS: Final[float] = 0.12  # decaimento do recuo após o disparo

# Artefato observável do disparo (decisions.md Q14).
SHOT_TRACER_SECONDS: Final[float] = 0.08  # traçante visível por ~5 frames
SHOT_MARK_HALF_SIZE: Final[float] = 0.12  # "X" no chão, metade do traço (m)

# Nós de roda gravados por tools/convert_car.py (frente +Z, esquerda +X).
WHEEL_NODES: Final[tuple[str, str, str, str]] = (
    "wheel_fl",
    "wheel_fr",
    "wheel_rl",
    "wheel_rr",
)
# Dimensões do carro medidas no Car.obj (prompt2.md §2.1), em metros.
CAR_DIMENSIONS: Final[tuple[float, float, float]] = (2.179, 1.714, 4.509)

# Pose inicial do carro na cena (escolha de cena, sem fonte externa).
CAR_START_POSITION: Final[tuple[float, float, float]] = (-2.5, 0.0, -2.0)
CAR_START_HEADING: Final[float] = 0.5  # rad

# Modelo de condução — bicicleta cinemática (decisions.md Q8).
# Entre-eixos e raio de roda medidos no Car.obj (prompt2.md §2.1).
CAR_WHEELBASE: Final[float] = 2.842  # m
CAR_WHEEL_RADIUS: Final[float] = 0.364  # m
CAR_MAX_SPEED: Final[float] = 16.7  # m/s (60 km/h)
CAR_MAX_REVERSE_SPEED: Final[float] = 5.0  # m/s
CAR_ACCELERATION: Final[float] = 6.0  # m/s²
CAR_BRAKE_DECELERATION: Final[float] = 12.0  # m/s²
CAR_COAST_DECELERATION: Final[float] = 2.5  # m/s² (sem entrada, rumo a zero)
CAR_MAX_STEER: Final[float] = 0.60  # rad (~34°; raio mínimo L/tan ≈ 4,2 m)
CAR_STEER_RATE: Final[float] = 2.5  # rad/s (rampa do esterço; decisions.md Q8)
CAR_LATERAL_ACCEL_MAX: Final[float] = 4.0  # m/s² (~0,5·µ·g; Polack et al.)

# Âncoras no espaço do carro (frente +Z, esquerda +X). O asset não tem banco
# nem interior (prompt2.md §2.1); calibradas contra a pose `driving` skinned
# medida em t=1.0: y ∈ [0.08, 1.54], pés até z+0.96 — cabeça sob o teto (1.71)
# e pés atrás do para-brisa. Motorista à esquerda.
DRIVER_SEAT_OFFSET: Final[tuple[float, float, float]] = (0.35, 0.02, -0.35)
DRIVER_DOOR_OFFSET: Final[tuple[float, float, float]] = (1.55, 0.0, 0.35)

# Travas da máquina de posse (decisions.md D7).
INTERACT_RADIUS: Final[float] = 2.0  # m até o ponto da porta
EXIT_MAX_SPEED: Final[float] = 0.1  # m/s: "praticamente parado"

CAMERA_DRIVE_DISTANCE: Final[float] = 7.0  # câmera mais aberta no carro (Q11)
CAMERA_DRIVE_HEIGHT_OFFSET: Final[float] = 1.2

WINDOW_TITLE: Final[str] = "gta-base"
WINDOW_SIZE: Final[tuple[int, int]] = (1280, 720)
GL_VERSION: Final[tuple[int, int]] = (3, 3)

MAX_JOINTS: Final[int] = 100
CLIP_FADE_SECONDS: Final[float] = 0.2

# Velocidade natural medida do root motion dos clipes (decisions.md Q6):
# walking 1.983 m / 1.067 s; running 3.572 m / 0.733 s. Casar a translação
# no mundo com a cadência do clipe elimina o foot sliding.
WALK_SPEED: Final[float] = 1.86
RUN_SPEED: Final[float] = 4.87

CAMERA_DISTANCE: Final[float] = 4.0
CAMERA_HEIGHT_OFFSET: Final[float] = 1.4
CAMERA_ORBIT_SENSITIVITY: Final[float] = 0.005
CAMERA_PITCH_LIMIT: Final[float] = 1.2  # radianos

EXPECTED_HEIGHT_RANGE: Final[tuple[float, float]] = (1.5, 2.2)


COP_GLB: Final[Path] = REPO_ROOT / "assets" / "cop.glb"

# Fatos medidos dos FBX do policial (prompt4.md §2.1, bpy 4.5.4, 2026-07-23):
# 43 ossos (`metarig`), 397 vértices / 782 triângulos, ~1,75 m de altura.
COP_JOINT_COUNT: Final[int] = 43
COP_UNIQUE_VERTEX_COUNT: Final[int] = 397
COP_TRIANGLE_COUNT: Final[int] = 782


# Velocidades da cadência MEDIDA dos clipes do policial (prompt4.md §2.1:
# walking 1,597 m/1,033 s; running 2,927 m/0,700 s) — não são as do jogador.
COP_WALK_SPEED: Final[float] = 1.546  # m/s
COP_RUN_SPEED: Final[float] = 4.181  # m/s

# Comportamento (decisions.md Q19): seek + separation de Reynolds.
COP_SHOOT_RANGE: Final[float] = 8.0  # m — para e atira dentro deste raio
COP_SHOOT_COOLDOWN: Final[float] = 1.167  # s — duração do clipe shooting
COP_SEPARATION_RADIUS: Final[float] = 1.5  # m — vizinhança da repulsão
COP_SEPARATION_WEIGHT: Final[float] = 2.0  # peso da repulsão 1/r no seek

# Cápsula de acerto (decisions.md Q20), proporcional aos 1,75 m medidos.
COP_CAPSULE_RADIUS: Final[float] = 0.35  # m
COP_CAPSULE_BOTTOM: Final[float] = 0.2  # m acima do pé
COP_CAPSULE_TOP: Final[float] = 1.55  # m

# Regras do jogo (prompt4.md §4) e spawn (decisions.md Q21, semente D13).
COP_HITS_TO_KILL: Final[int] = 1
COP_MAX_ALIVE: Final[int] = 100
COP_SPAWN_PER_DEATH: Final[int] = 2
COP_INITIAL_SPAWN: Final[int] = 2  # ao armar a perseguição (escolha de cena)
COP_SPAWN_MIN_DISTANCE: Final[float] = 15.0  # m
COP_SPAWN_MAX_DISTANCE: Final[float] = 25.0  # m
COP_SPAWN_FOV_HALF_ANGLE: Final[float] = 1.05  # rad (~60°) fora do cone
POLICE_SEED: Final[int] = 20260723  # semente explícita (D13), data da etapa

# Pose pooling (decisions.md Q17): fases quantizadas por clipe — policiais no
# mesmo balde compartilham a amostragem de pose (o gargalo é a CPU).
COP_POSE_BUCKETS: Final[int] = 8


CITY_GLB: Final[Path] = REPO_ROOT / "assets" / "city_kit.glb"

# 1 tile do kit Kenney em metros (decisions.md Q25): âncora carro/tile do
# car_police do KayKit (4,509 m / 0,469 tile ≈ 9,6) convergindo com faixas
# urbanas de 3,0-3,4 m (NACTO) + calçadas dentro do tile 1x1 do kit.
CITY_TILE_SIZE: Final[float] = 9.6

# Layout procedural (decisions.md Q26): 12x12 quarteirões de 3x3 tiles com
# ruas de 1 tile -> 49x49 tiles ≈ 470 m de lado (~2.400 módulos, dentro do
# teto de ~8.000 medido na Q23) e ruas retas de 470 m >= 150 m (§1).
CITY_BLOCKS: Final[int] = 12
CITY_BLOCK_TILES: Final[int] = 3
CITY_SEED: Final[int] = 20260723  # semente injetada (D13/D16), data da etapa

# Céu e neblina (decisions.md Q28/D20): fundo limpo NA COR da neblina — a
# regra clássica que faz o horizonte desvanecer em vez de recortar; a neblina
# satura antes do far plane (mascara o clipping).
SKY_COLOR: Final[tuple[float, float, float]] = (0.62, 0.76, 0.90)
FOG_START: Final[float] = 60.0  # m — começo da rampa linear
FOG_END: Final[float] = 180.0  # m — visibilidade total (~19 tiles)

# Colisão contra prédios (decisions.md Q27/D19): círculo x AABB com empurrão.
# Raio do jogador = o da cápsula do policial; raio do carro = meia largura
# medida (2,179/2) + folga de espelho.
PLAYER_COLLISION_RADIUS: Final[float] = 0.35  # m
CAR_COLLISION_RADIUS: Final[float] = 1.1  # m

# Alturas dos prédios medidas no GLB convertido (tools/convert_city.py,
# 2026-07-23) — a variedade (>= 3 alturas, §1) é afirmada pelo portão CITY-3.
CITY_BUILDING_HEIGHTS: Final[dict[str, float]] = {
    "building-garage": 5.28,
    "building-small-a": 9.12,
    "building-small-b": 15.61,
    "building-small-c": 16.8,
    "building-small-d": 9.6,
}


class CityModule(StrEnum):
    """Módulos do kit (nós de assets/city_kit.glb, tools/convert_city.py).

    Nomes = stems dos 15 GLB do Starter-Kit-City-Builder (prompt5.md §2.2).
    """

    BUILDING_GARAGE = "building-garage"
    BUILDING_SMALL_A = "building-small-a"
    BUILDING_SMALL_B = "building-small-b"
    BUILDING_SMALL_C = "building-small-c"
    BUILDING_SMALL_D = "building-small-d"
    GRASS = "grass"
    GRASS_TREES = "grass-trees"
    GRASS_TREES_TALL = "grass-trees-tall"
    PAVEMENT = "pavement"
    PAVEMENT_FOUNTAIN = "pavement-fountain"
    ROAD_CORNER = "road-corner"
    ROAD_INTERSECTION = "road-intersection"
    ROAD_SPLIT = "road-split"
    ROAD_STRAIGHT = "road-straight"
    ROAD_STRAIGHT_LIGHTPOSTS = "road-straight-lightposts"


class CopClipName(StrEnum):
    """Clipes do GLB do policial (tools/convert_cop.py) — rig próprio de 43
    ossos, incompatível com `ClipName`/`ryan_gomes.glb` (prompt4.md §2.2)."""

    WALKING = "walking"
    RUNNING = "running"
    SHOOTING = "shooting"
    DYING = "dying"
    DEAD = "dead"


class ClipName(StrEnum):
    """Clipes disponíveis no GLB (nomes gravados por tools/convert_assets.py)."""

    DRIVING = "driving"
    ENTERING_CAR = "entering_car"
    EXITING_CAR = "exiting_car"
    JUMPING = "jumping"
    KICKING = "kicking"
    NEUTRAL_IDLE = "neutral_idle"
    PUNCHING = "punching"
    RUNNING = "running"
    TWIST_DANCE = "twist_dance"
    WALKING = "walking"

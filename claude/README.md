# gta-base

Base jogável 3D em terceira pessoa (Python 3.13 + pygame-ce + ModernGL):
uma **cidade procedural** montada do kit modular CC0 do Kenney (quarteirões,
ruas com postes, prédios de alturas distintas, praças e parques, céu com
neblina no horizonte), personagem `ryan gomes` texturizado e animado por
skinning em shader, câmera orbital, transições idle/walk/run, um carro
dirigível (entra, dirige, sai), uma Colt 1911 (saca, mira e atira — hitscan
com traçante e marca no chão) — e um sistema de polícia: o primeiro tiro arma
a perseguição, policiais correm até o jogador e atiram, cada morto vira dois
novos e o nível de procurado sobe no título da janela. Jogador e carro
colidem com os prédios.

![CITY-5 — perseguição em via pública](docs/evidence/city5-perseguicao.png)

## Rodar

```bash
uv run python -m gta_base
```

- **WASD** move (relativo à câmera), **Shift** corre, **mouse** orbita, **ESC** sai.
- **E** perto da porta do motorista: entra no carro (`entering_car`). Dentro,
  **W/S** aceleram/freiam-ré e **A/D** esterçam; **E** com o carro parado sai
  (`exiting_car`).
- **F** saca/guarda a Colt 1911 (o braço ergue em pose de mira); **ESPAÇO**
  dispara — hitscan na direção da câmera, com traçante e marca de impacto no
  chão. Dentro do carro a arma fica guardada.
- **O primeiro disparo arma a perseguição**: policiais nascem fora do campo de
  visão (15–25 m), correm até o jogador e atiram; um tiro certeiro derruba um
  policial (`dying` → `dead`), faz nascer **dois** novos (até 100 vivos) e
  sobe o nível de procurado, exibido no título da janela (`gta-base — ★ N`).
- O mundo é uma cidade de 12×12 quarteirões (~470 m de lado) gerada por
  semente; andar e dirigir **colidem com os prédios** (desliza na parede),
  ruas, praças e parques são atravessáveis, e a perseguição acontece em via
  pública.
- `uv run python -m gta_base --screenshot saida.png` renderiza um frame
  offscreen (sem janela) e sai; `--pose driving` gera o frame ao volante,
  `--pose shooting` o frame mirando com o artefato do disparo,
  `--pose pursuit` a cena de perseguição e `--pose city` a vista aérea com
  100 policiais.

## Testar

```bash
uv run pytest -q                                      # suíte padrão (sem GPU)
uv run pytest --cov=src --cov-report=term-missing     # cobertura (núcleo >= 80%)
uv run ruff check . && uv run ruff format --check .   # lint + formatação
uv run mypy src                                       # tipos (strict)
```

## Assets

`assets/ryan_gomes.glb` (personagem), `assets/generic_car.glb` (carro, com as
4 rodas como nós separados), `assets/colt1911.glb` (arma em tamanho real,
origem no cabo), `assets/cop.glb` (policial: 43 ossos, 5 clipes) e
`assets/city_kit.glb` (kit da cidade: 15 módulos do
[Starter-Kit-City-Builder](https://github.com/KenneyNL/Starter-Kit-City-Builder)
do Kenney, MIT/CC0, escalados para tiles de 9,6 m — licença em
`assets/city_kit.LICENSE.md`) são gerados a partir dos assets originais (não
versionados) por `tools/convert_assets.py`, `tools/convert_car.py`,
`tools/convert_gun.py`, `tools/convert_cop.py` e `tools/convert_city.py`
(Blender headless via `bpy` no PyPI; o download do kit é um passo documentado
com commit fixado). Comandos exatos e detalhes em
[docs/pipeline-assets.md](docs/pipeline-assets.md).

## Arquitetura

Núcleo funcional com fronteira explícita: `core/`, `animation/`, `camera/` e
`input/` são funções puras sobre dataclasses congeladas (testáveis sem janela);
`render/` e `app/` são a casca impura (GPU, relógio, eventos). Decisões
técnicas com fontes em [docs/decisions.md](docs/decisions.md).

```
src/gta_base/
  assets/      # leitura dos GLBs (personagem e carro) -> estruturas imutáveis
  render/      # ModernGL: shaders, VAOs, texturas (impuro)
  animation/   # amostragem de keyframes, pose, cross-fade (puro)
  camera/      # câmera orbital de 3ª pessoa (puro)
  input/       # teclas -> intenção (puro)
  vehicle/     # bicicleta cinemática, rodas, âncoras porta/banco (puro)
  weapon/      # socket da mão, estado/cadência, balística, mira (puro)
  police/      # máquina do policial, perseguição, spawn, wanted (puro)
  city/        # layout procedural por semente, AABBs, colisão (puro)
  core/        # matemática 3D + estado do jogo + posse do controle (puro)
  app/         # casca: janela pygame2, loop, wiring (impuro)
tools/         # conversão de assets -> GLB (bpy, fora do venv do projeto)
tests/         # espelha src/; testes de GPU ficariam atrás de -m gpu
```

A arma é um eixo ortogonal à posse (`weapon/model.py`): sacar/guardar e a
cadência vivem numa dataclass própria; a arma é anexada por socket derivado do
osso `hand_right` (`global(hand_right) @ SOCKET`, `docs/decisions.md` D12/Q15)
e o gesto de mira é uma camada procedural sobre a pose de locomoção (Q12). O
tiro é hitscan contra o plano do chão, com traçante e marca como evidência
visual (Q13/Q14).

Cada policial é uma máquina explícita `SPAWNING → CHASING → SHOOTING → DYING
→ DEAD` (`police/cop.py`) com steering de Reynolds (seek + separation) e
velocidades tiradas da cadência medida dos próprios clipes; spawn, teto de
100 vivos e nível de procurado (sem teto) vivem em `police/force.py`, com
aleatoriedade por semente explícita. O acerto do tiro é raio vs. cápsula
analítica (`police/hit.py`). Renderização de N policiais: um draw por
policial com *pose pooling* — poses quantizadas por clipe compartilham a
amostragem e o upload de juntas (medido: 100 policiais a ~7 ms/frame,
`docs/decisions.md` Q17).

A posse do controle é uma máquina explícita
`ON_FOOT → ENTERING → DRIVING → EXITING` (`core/possession.py`): só entra
dentro do raio da porta, só sai com o carro parado, e as transições duram
exatamente os clipes `entering_car`/`exiting_car` (in-place: o root motion dos
clipes é descartado e o código interpola porta → banco; `docs/decisions.md` Q7).

A cidade é dado puro: `city/layout.py` gera `(semente, dimensões) →
Placements` (grade de quarteirões com altura de prédio decaindo do centro,
praças e parques sorteados — `docs/decisions.md` Q26) e o renderer desenha
cada TIPO de módulo num único draw call instanciado
(`glDrawElementsInstanced`, ~2.400 módulos em 14 draws, Q23). O céu é o clear
color e a neblina linear até a cor do céu esconde o far plane (Q28); o grid
branco só aparece no modo sem cidade. A colisão é círculo × AABB por prédio
com empurrão e sub-passos anti-tunelamento (`city/collision.py`, Q27/D19),
aplicada pela casca ao jogador e ao carro.

Fora do escopo desta etapa: NPCs além dos policiais (pedestres, trânsito),
interior de prédio, iluminação dinâmica/sombra, som, HUD, minimapa, LOD,
streaming de mundo e pathfinding urbano (os policiais seguem seek +
separation). Os clipes extras (punching, kicking etc.) estão convertidos no
GLB, mas sem controles ligados.

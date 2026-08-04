# Pipeline de assets — FBX/GLB → GLB

Como reproduzir `assets/ryan_gomes.glb` (personagem), `assets/generic_car.glb`
(carro), `assets/colt1911.glb` (arma), `assets/cop.glb` (policial) e
`assets/city_kit.glb` (kit da cidade) do zero.

## Pré-requisitos

- `uv` (qualquer versão recente; testado com 0.11.31).
- Os FBX originais em `drive-download-20260723T220246Z-1-001/personagem/`
  (não versionados; vêm do zip `drive-download-20260723T220246Z-1-001.zip`).
- Os assets do carro em `carro/generic-car/source/02_ Car/` (`Car.fbx`,
  `Car.obj`, `Car.mtl`, `Textures/`).
- Rede na primeira execução: o `uv` baixa o wheel `bpy==4.5.4` (~221 MB,
  Blender headless oficial, exige Python 3.11 — ver `docs/decisions.md` Q5).

## Comando — personagem

```bash
uv run --no-project --python 3.11 --with bpy==4.5.4 \
    python tools/convert_assets.py \
    --personagem "drive-download-20260723T220246Z-1-001/personagem" \
    --out assets/ryan_gomes.glb
```

## O que o script faz

1. Importa `ryan gomes.fbx` (malha base em T-pose, skin + esqueleto de 39
   juntas, textura PNG 256×256 embutida).
2. Para cada um dos 10 FBX de animação: importa, captura a `Action`, renomeia
   para o nome do clipe (`Entering Car.fbx` → `entering_car`), empilha como
   NLA track (mutada) no armature base e **remove a malha duplicada** que o
   FBX de animação carrega.
3. Empacota as imagens e exporta um único GLB com
   `export_animation_mode="NLA_TRACKS"` — cada track vira uma animação nomeada.

Clipes resultantes: `driving`, `entering_car`, `exiting_car`, `jumping`,
`kicking`, `neutral_idle`, `punching`, `running`, `twist_dance`, `walking`.

## Comando — carro

```bash
uv run --no-project --python 3.11 --with bpy==4.5.4 \
    python tools/convert_car.py \
    --carro "carro/generic-car/source/02_ Car" \
    --out assets/generic_car.glb
```

O que o script faz (decisions.md D5, Q3):

1. Importa `Car.fbx` (fallback: `Car.obj` se a estrutura de 26 objetos não
   sobreviver ao import).
2. Normaliza uma única vez: frente para **+Z** (medida pelos faróis vs.
   lanternas — no asset original a frente aponta para −X), comprimento
   reescalado para os 4,509 m medidos no OBJ, base assentada em y=0 e centro
   em x=z=0.
3. Divide o objeto único `Wheel.001` (as 4 rodas fundidas) em **4 nós por
   quadrante** — `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` — com a origem
   de cada um no centro do próprio bounding box (eixo de rolagem = X).
   Separar por "loose parts" produziria ~7.700 pedaços.
4. Junta o restante num único nó `body` (10 primitivas, uma por material).
5. Garante o albedo no material `Car` (o MTL usa separador Windows
   `Textures\...`), marca vidros (`Glass`, `Cristal`) como translúcidos
   (alpha 0.45, alphaMode BLEND) e exporta GLB Y-up com texturas embutidas.

## Comando — arma

```bash
uv run --no-project --python 3.11 --with bpy==4.5.4 \
    python tools/convert_gun.py \
    --arma "arma/psx-old-colt-1911/source/PSX_Old_Colt1911.glb" \
    --out assets/colt1911.glb
```

O que o script faz (decisions.md D9):

1. Importa o GLB fonte (518 vértices, 1 nó, textura PSX 256×256 embutida,
   sampler NEAREST). Sem rotação: a boca já aponta para +Z no fonte e o par
   import Z-up / export Y-up preserva os eixos.
2. Escala uniforme para o comprimento real de uma 1911 Government (0,216 m;
   fator ~0,5835 — o fonte está ~1,7× maior que a arma real).
3. Translada a origem para o **centro do cabo** (centroide dos vértices da
   região traseira-baixa) — o fonte tem a origem no meio da malha, sem ponto
   de pega.
4. Renomeia o nó para `colt1911` e exporta GLB Y-up com a textura embutida.

Diferente dos outros GLBs, `assets/colt1911.glb` **é versionado** (D9): é
pequeno (~127 KB) e o script que o gera acompanha o commit.

## Comando — policial

```bash
uv run --no-project --python 3.11 --with bpy==4.5.4 \
    python tools/convert_cop.py \
    --cop "drive-download-20260723T220246Z-1-001/cop" \
    --out assets/cop.glb
```

O que o script faz (decisions.md Q18; script próprio — POL-1 proíbe alterar
`convert_assets.py`):

1. Importa `Walking.fbx` como **doador** de malha+skin (não existe FBX de
   malha base sem animação; os cinco carregam malha idêntica de 397 vértices
   e 43 ossos). A action do doador vira o clipe `walking`.
2. Para cada um dos outros 4 FBX: importa, captura a action, renomeia
   (`Dying.fbx` → `dying`), empilha como NLA track mutada e remove os objetos
   duplicados.
3. Remove a `alpha_texture` 0x0 sem dados que cada FBX carrega e exporta GLB
   Y-up com `export_animation_mode="NLA_TRACKS"` — 5 animações nomeadas
   (`walking`, `running`, `shooting`, `dying`, `dead`), 1 textura 256×256.

`assets/cop.glb` é **versionado** junto com o script (restrição POL-1).

## Comando — kit da cidade

O kit vem do GitHub (D14), com o commit FIXADO — o download é parte do
pipeline e roda do zero num clone limpo:

```bash
mkdir -p cidade && curl -sL \
    "https://github.com/KenneyNL/Starter-Kit-City-Builder/archive/4535092b740b378b700efd9df9e27a631815b84a.tar.gz" \
    | tar xz -C cidade

uv run --no-project --python 3.11 --with bpy==4.5.4 \
    python tools/convert_city.py \
    --kit "cidade/Starter-Kit-City-Builder-4535092b740b378b700efd9df9e27a631815b84a" \
    --out assets/city_kit.glb
```

O que o script faz (decisions.md D15/Q24/Q25):

1. Importa cada um dos 15 GLB de `models/` e renomeia o objeto para o stem do
   arquivo (`road-straight.glb` → nó `road-straight`). Os GLB fonte apontam a
   textura por URI externo (`models/Textures/colormap.png`); o import resolve
   o caminho relativo.
2. Escala 1 tile do kit → `CITY_TILE_SIZE = 9,6 m` (Q25), uma única vez na
   conversão. A base de todos os módulos já assenta em y=0 no fonte.
3. Deduplica os 15 materiais importados num único `colormap` (o kit inteiro
   usa um material, prompt5.md §2.2) e embute a textura 512×512.
4. Exporta um único GLB Y-up com os 15 módulos como nós nomeados, sem
   animação e sem skin.

`assets/city_kit.glb` é **versionado** junto com o script (restrição CITY-1)
e com a licença da fonte em `assets/city_kit.LICENSE.md` (MIT para o código
do kit; modelos CC0 declarados no README do kit).

## Verificação (portões das fases 2, 7, 13, POL-1 e CITY-1)

```bash
uv run pytest tests/assets -q
```

Arma: 1 nó `colt1911`, comprimento 0,216 m ± 5%, altura 0,135 m ± 5%, boca em
+Z (sem massa de cabo à frente), origem dentro da região do cabo e textura
embutida.

Personagem: os 10 nomes de clipe, skin com 39 juntas, textura embutida e altura
em metros (1.5–2.2; medida real: ~1.91 m). Carro: 4 nós de roda nomeados +
`body`, rodas dianteiras em z>0 e esquerdas em x>0, bbox 2,179 × 1,714 ×
4,509 m com base em y=0, e material `Car` com textura de albedo.

## Notas

- A escala saiu correta sem `transform_apply`: o FBX base (versão 7400) já
  importa em metros e os nós-raiz do GLB têm transformação identidade. O medo
  do fator 0.01 (docs/decisions.md Q3) não se materializou neste asset — o
  teste de altura existe exatamente para acusar regressão se os FBX mudarem.
- O caminho `/Users/codecon/Downloads/ps1 carinha.fbm/man_t256.png` referenciado
  dentro do FBX não existe; a textura usada é a embutida no próprio FBX
  (o Blender a importa como imagem empacotada).
- Os FBX do `cop/` e o cenário `chicken_gun_fruzer_-_city.glb` estão fora do
  escopo desta etapa e não são convertidos.

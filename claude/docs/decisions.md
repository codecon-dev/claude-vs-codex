# Registro de decisões técnicas — gta-base

Cada entrada: questão, opções consideradas, escolha, fonte (URL + data de acesso).

## D0 — Ambiente (2026-07-23)

- **Python 3.13.2** via `uv python pin 3.13` (Homebrew CPython). O `python3` do
  sistema é 3.9 e não é usado.
- Dependências (versões resolvidas em `uv.lock`): `pygame-ce 2.5.7`,
  `moderngl 5.12.0`, `moderngl-window 3.1.1`, `numpy 2.5.1`, `pygltflib 1.16.5`.
  Dev: `pytest 9.1.1`, `pytest-cov 7.1.0`, `ruff 0.16.0`, `mypy 2.3.0`.
- Portão fase 0 verificado: `uv run python -c "import pygame, moderngl"` OK
  (pygame-ce 2.5.7, SDL 2.32.10).

Decisões D1–D4 (pygame-ce; ModernGL como renderizador; conversão offline
FBX→GLB; uv/Python 3.13) foram tomadas na spec (`prompt.md`, seção 3) e não
são reabertas aqui. Fontes originais listadas na seção "Fontes" do prompt.

## Q1 — Skinning no loader glTF do moderngl-window (2026-07-23)

**Resposta: NÃO suporta.** O loader `gltf2.py` do moderngl-window lê malhas,
materiais, texturas e hierarquia de nós; `supported_extensions` cobre apenas
`KHR_draco_mesh_compression` e `KHR_materials_unlit`. Não há parsing de `skins`,
`animations` nem inverse bind matrices — `JOINTS_0`/`WEIGHTS_0` aparecem só no
mapa de nomes de atributos, sem infraestrutura de esqueleto.

**Escolha:** carregar o GLB inteiro com `pygltflib` (geometria, skin, clipes) e
montar VAOs/shaders manualmente — um único caminho de carregamento, em vez de
misturar o loader estático do moderngl-window com um parser próprio só para
animação.

**Skinning em shader:** matrizes de junta em **uniform array** `mat4[N]`, pose
computada no vertex shader como soma ponderada por `JOINTS_0`/`WEIGHTS_0`
(padrão LearnOpenGL, `MAX_BONES = 100`, até 4 influências por vértice).
Limite prático: uniform arrays dependem de `GL_MAX_VERTEX_UNIFORM_VECTORS`
(mínimo WebGL ~64 vec4 = 8 mat4; desktops modernos comportam centenas).
Esqueleto Mixamo (~65 juntas) cabe no OpenGL 4.1 do macOS; o código consulta o
limite do driver em runtime e falha com mensagem clara se exceder. Alternativa
documentada se um dia exceder: matrizes em textura (2048+ juntas).

Fontes:
- https://github.com/moderngl/moderngl-window/blob/master/moderngl_window/loaders/scene/gltf2.py
  (código-fonte do loader, lido em 2026-07-23) — oficial.
- https://learnopengl.com/Guest-Articles/2020/Skeletal-Animation (acessado 2026-07-23).
- https://webgl2fundamentals.org/webgl/lessons/webgl-skinning.html (acessado 2026-07-23)
  — limites de uniforms e técnica de bone-matrix texture.

## Q2 — Integração moderngl-window + pygame-ce com loop próprio (2026-07-23)

**Resposta:** instanciar a janela diretamente, sem `run_window_config`:

```python
window_cls = moderngl_window.get_window_cls("moderngl_window.context.pygame2.Window")
window = window_cls(title=..., gl_version=(3, 3), size=...)
moderngl_window.activate_context(ctx=window.ctx)
while not window.is_closing:
    window.clear()
    # render
    window.swap_buffers()  # também processa os eventos de entrada do frame
```

O loop fica sob nosso controle (testabilidade); `swap_buffers()` puxa os eventos
de entrada do próximo frame. Callbacks de teclado/mouse são registráveis nos
`*_event` hooks da janela.

Fonte (oficial): https://moderngl-window.readthedocs.io/en/stable/guide/window_guide.html
(acessado 2026-07-23). Exemplo de referência:
https://github.com/moderngl/moderngl-window/blob/master/examples/advanced/pygame2_simple.py

## Q3 — Eixos e escala na conversão FBX → glTF (2026-07-23)

**Resposta:** glTF define **+Y up, right-handed, frente +Z, unidades em metros**
(spec Khronos §3.4: "glTF uses a right-handed coordinate system. glTF defines
+Y as up […] The units for all linear distances are meters."). O exportador do
Blender converte para essa convenção automaticamente. O risco real é a
**escala**: FBX do Mixamo vem em centímetros e o importador FBX do Blender
aplica fator 0.01 no armature — combinações erradas de import/export produzem
modelo 100× menor ou maior (issue #828 do glTF-Blender-IO).

**Escolha:** correção **uma única vez, no script de conversão** — após importar
os FBX, aplicar `transform_apply(scale=True, rotation=True)` no rig antes do
export; o teste do portão da fase 2 valida a altura do personagem em metros
(entre 1.5 e 2.2). O runtime assume glTF canônico (Y-up, metros) e não corrige
nada.

Fontes:
- https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc
  (§ Coordinate System and Units, acessado 2026-07-23) — oficial.
- https://github.com/KhronosGroup/glTF-Blender-IO/issues/828 (acessado 2026-07-23).

## Q4 — Blending mínimo entre clipes idle/walk/run (2026-07-23)

**Resposta: cross-fade de dois clipes**, sem máquina de estados completa.
Estado de animação = `(clipe_atual, clipe_anterior, t_desde_troca)`; durante a
transição (~0.2 s), amostrar os dois clipes e combinar por junta com peso
α ∈ [0,1]: **lerp** para translação/escala, **slerp** para rotação (quatérnios)
— exatamente as interpolações que o glTF já usa entre keyframes. Soma dos pesos
= 1; ao fim do fade, só o clipe atual é amostrado.

Fontes:
- https://github.khronos.org/glTF-Tutorials/gltfTutorial/gltfTutorial_007_Animations.html
  (lerp para vetores, slerp para quatérnios, com pseudocódigo; acessado 2026-07-23) — oficial Khronos.
- https://docs.techsoft3d.com/hoops/luminate/book/subjects/bk_an/bk_an_sa/bk_skeletal_animation_blender.html
  (arquitetura blend weight + fade duration com soma de pesos = 1; acessado 2026-07-23).

## Q5 — Rota de execução do Blender headless para a fase 2 (2026-07-23)

Blender não está instalado na máquina. Descoberta relevante: o pacote **`bpy`
no PyPI** (Blender as a Python module, mantido pela Blender Foundation) tem
wheel `bpy-4.5.4-cp311-cp311-macosx_11_0_arm64.whl` (~221 MB) — cada release
do Blender suporta exatamente uma versão de Python; a série 4.5 exige 3.11.
Roda via `uv run --python 3.11 --with bpy==4.5.4 python tools/convert.py`,
ou seja, **dentro do uv**, sem instalação global e reprodutível por comando.
Inclui os add-ons de import FBX e export glTF.

Fontes:
- https://pypi.org/project/bpy/ (acessado 2026-07-23) — oficial.
- https://developer.blender.org/docs/handbook/building_blender/python_module/
  (acessado 2026-07-23) — oficial ("Each Blender release supports one Python version").

**Escolha (aprovada pelo usuário em 2026-07-23):** `bpy==4.5.4` via
`uv run --no-project --python 3.11 --with bpy==4.5.4`. As rotas Homebrew
(instalação global) e FBX2glTF (sem mesclagem de clipes) foram descartadas.

## Q6 — Root motion embutido nos clipes de locomoção (2026-07-23)

**Sintoma reportado pelo usuário:** a animação de andar parecia mais rápida do
que o deslocamento do personagem/câmera.

**Diagnóstico (medido no GLB com `gta_base.assets.loader`):** os clipes gravam
a progressão do nó raiz `rig` na própria animação — `walking` desloca
**1.983 m em 1.067 s (1.86 m/s)** e `running` **3.572 m em 0.733 s (4.87 m/s)**;
`neutral_idle` tem deslocamento líquido ~0. Como `core.state.update` também
translada `position`, o mesh andava duas vezes (animação + estado) e saltava de
volta ao fim de cada loop — o personagem visivelmente "corria na frente" da
câmera, que segue `state.position`.

**Decisão (duas partes):**
1. **Remover o root motion da pose em runtime** — `animation/rootmotion.py`
   (puro) subtrai da translação dos nós raiz a progressão linear
   `deslocamento x (t/duração)`, preservando o balanço lateral/vertical do
   ciclo. Aplicado em `animation_pose` aos dois clipes do cross-fade. A
   alternativa (reexportar o GLB sem os canais da raiz) foi descartada: perderia
   o balanço do ciclo e exigiria regenerar o asset a cada ajuste.
2. **Casar as velocidades do mundo com a cadência dos clipes** —
   `WALK_SPEED 1.8 -> 1.86`, `RUN_SPEED 5.0 -> 4.87` (valores medidos). Teste de
   regressão `test_world_speed_matches_clip_root_motion` acusa divergência > 2%
   se o asset for regenerado com outra cadência.

Fontes:
- Medição direta no asset (`assets/ryan_gomes.glb`, canais `(rig, translation)`
  dos clipes; script de medição executado em 2026-07-23) — fonte primária.
- https://docs.unity3d.com/Manual/RootMotion.html (acessado 2026-07-23) —
  conceito de root motion e a escolha de onde o deslocamento vive: na trajetória
  aplicada ao objeto ou "baked into pose" (na pose, sem mover o objeto) — a
  mesma dualidade resolvida aqui ao remover a progressão da pose.

## Q7 — Alinhamento das animações de entrar/sair do carro (2026-07-23)

Contexto: `entering_car` grava 1,997 m de root motion e `exiting_car` 2,222 m
(medidos no GLB); o runtime remove a progressão da raiz de todos os clipes (Q6).

**Opções:** (a) *motion warping* — reescalar a progressão da raiz para casar com
alvos (porta → banco), como o Motion Warping da Epic; (b) *in-place* — manter a
remoção uniforme do root motion e posicionar o personagem por código,
interpolando do ponto da porta até a âncora do banco ao longo da duração do
clipe.

**Escolha: (b) in-place.** É a recomendação da indústria para entrada/saída de
veículo ("Entry and exit animations should be in-place, with the root motion
handled by the gameplay code positioning the character relative to the vehicle
socket" — MoCap Online). Vantagem decisiva aqui: `rootmotion.py` continua
uniforme (nenhum `if` por clipe), e a exceção vive em um único lugar — a função
pura de pose da transição (`vehicle/`), que interpola posição/heading do
personagem entre porta e banco. Nota de implementação: `remove_root_motion` usa
`t % duration`; para clipes não-loop o instante é clampado a
`duration - ε` **no chamador**, para não reintroduzir o salto no último frame.

Fontes:
- https://mocaponline.com/blogs/mocap-news/vehicle-animation-games-guide
  (2026-03-17, acessado 2026-07-23) — in-place + anexar ao socket do banco,
  desligar colisão, loop sentado, desanexar na saída.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/pose-warping-in-unreal-engine
  (oficial Epic, acessado 2026-07-23) — a alternativa (a), descartada: exige
  janelas de warp e alvos por animação, infraestrutura que não temos e que só
  pagaria com variação de veículos.

## Q8 — Modelo de condução (2026-07-23)

**Opções:** bicicleta cinemática (esterço → curvatura, integração explícita
trivial, sem forças) vs. veículo raycast (chassi rígido + molas/amortecedores
por roda — exige integração de forças e estado de contato).

**Escolha: bicicleta cinemática.** Cabe exatamente em
`(estado, intenção, dt) -> estado`: `heading' = v/L * tan(δ)`,
`posição' = forward(heading) * v`, com `L = 2,842 m` (entre-eixos medido no
OBJ). O raycast só paga quando há terreno irregular/suspensão — fora do escopo
(plano `y = 0`).

Limite de validade (Polack et al.): o modelo cinemático diverge do dinâmico
quando a aceleração lateral passa de ~0,5·µ·g. Mitigação padrão de jogos de
ação (DigitalRune: "for very high speeds it is advisable to reduce the maximal
allowed steering angles"): saturar o esterço permitido por
`δ_max(v) = min(Δ_MAX, atan(L · a_lat_max / v²))`, com `a_lat_max = 4 m/s²`.
O esterço não muda instantaneamente: caminha ao alvo a `STEER_RATE` e retorna a
zero sem entrada (DigitalRune, seção Steering). Parâmetros em `config.py`,
justificados pela geometria: `Δ_MAX = 0,60 rad` (~34°, raio mínimo
`L/tan(Δ) ≈ 4,2 m`), `VMAX = 16,7 m/s` (60 km/h), ré `5 m/s`.

Fontes:
- https://thomasfermi.github.io/Algorithms-for-Automated-Driving/Control/BicycleModel.html
  (acessado 2026-07-23) — formulação do modelo (ICR, deriva nula).
- Polack, Altché, d'Andréa-Novel, de La Fortelle, *The kinematic bicycle model:
  a consistent model for planning feasible trajectories for autonomous
  vehicles?* (IV 2017; https://www.researchgate.net/publication/318810853,
  acessado 2026-07-23) — limite de ~0,5·µ·g de aceleração lateral.
- https://digitalrune.github.io/DigitalRune-Documentation/html/143af493-329d-408f-975d-e63625646f2f.htm
  (acessado 2026-07-23) — esterço com rampa e redução em alta velocidade.

## Q9 — Renderização da malha multi-material do carro (2026-07-23)

**Escolha: um draw call por primitiva glTF, trocando textura/cor entre draws.**
A spec glTF define primitiva exatamente como "the data required for GPU draw
calls"; o exportador do Blender já divide cada malha em uma primitiva por
material. O renderizador ganha um programa de malha estática (sem skinning) com
`u_base_color` (o `baseColorFactor`) e `u_use_texture` — materiais com
`baseColorTexture` (o material `Car`, com albedo) amostram a textura; os demais
(vidros, luzes) usam cor chapada. Iluminação: o mesmo lambert-wrap do shader do
personagem — **sem PBR** (normal/roughness/metallic/AO ficam de fora; ~35 draws
por frame é irrelevante aqui). Alternativas descartadas: atlas (reempacotar UVs
offline sem ganho perceptível a esta escala) e array textures (exige mesmas
dimensões por camada).

Fontes:
- https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc
  (§3.7.2 Meshes/primitives, oficial, acessado 2026-07-23).
- https://stackoverflow.com/questions/27345340/how-do-i-render-multiple-textures-in-modern-opengl
  (acessado 2026-07-23) — bind por unidade de textura entre draws vs. atlas vs.
  array textures, com os trade-offs de cada um.

## Q10 — Rodas (2026-07-23)

**Escolha: rodas giram.** Rolagem em todas: `ângulo += (v / r) · dt` com
`r = 0,364 m` (medido); esterço visual nas dianteiras = ângulo de esterço do
modelo Q8. Custa uma matriz local por roda por frame — os quatro nós já saem
separados do GLB (D5) e o renderizador já compõe `model @ local` por parte
(Q9), então o ganho visual é quase de graça. Fórmula e prática padrão:
`wheel.AngularVelocity = forwardVelocity / wheel.Radius` (DigitalRune).

Fontes:
- https://digitalrune.github.io/DigitalRune-Documentation/html/143af493-329d-408f-975d-e63625646f2f.htm
  (seções Wheel rotation e Steering, acessado 2026-07-23).
- Geometria medida no OBJ (raio 0,364 m) — fonte primária.

## Q11 — Câmera ao dirigir (2026-07-23)

**Escolha: reaproveitar `OrbitCamera`** com distância/altura maiores em modo
veículo (`CAMERA_DRIVE_DISTANCE`/`_HEIGHT`), alvo = posição do carro. Sem
chase-cam com mola/atraso nesta etapa: a própria referência que descreve a
spring-chase admite a câmera fixa/orbital como o arranjo básico funcional
(DigitalRune, seção Car camera), e a orbital já está testada. Fica registrado o
upgrade natural (lerp entre orientação do carro e direção de movimento) para
uma etapa futura.

Fonte:
- https://digitalrune.github.io/DigitalRune-Documentation/html/143af493-329d-408f-975d-e63625646f2f.htm
  (seção Car camera, acessado 2026-07-23).

## Q12 — Origem da animação de tiro (2026-07-23)

**Escolha: (c) camada procedural de corpo superior — sobrescrever a sub-árvore
do braço direito sobre a pose de locomoção, por código.** O GLB do jogador não
tem clipe de mira/tiro, e `cop/Shooting.fbx` é de outro esqueleto (43 ossos
`metarig` vs. 39 `rig` — retarget 43→39 com correção de pose de descanso é a
opção (d), custo alto e fora do pipeline atual). A prática padrão da indústria
para combinar locomoção com arma é exatamente separar corpo inferior
(locomoção) de corpo superior (arma) num ponto da coluna/ombro — "Layered Blend
Per Bone" na Epic, "upper/lower body separation" no guia TPS da MoCap Online.
Aqui a `Pose` é um `Mapping[int, LocalTransform]` puro, então a "camada" é uma
função pura que substitui a rotação dos nós da cadeia do braço direito
(`upper_arm_right` → mão) por uma pose de mira constante, mais um recuo de
disparo que decai no tempo. Custo declarado: coleta de sub-árvore por nome +
constantes de pose medidas por iteração de screenshot (Q15). Alternativas:
(a) sem gesto falha o critério da §1; (b) `punching` é clipe de corpo inteiro
(substituiria a locomoção, não a camada) — fica como fallback se a pose
procedural não convencer visualmente.

Fontes:
- https://dev.epicgames.com/documentation/unreal-engine/creating-an-aim-offset-in-unreal-engine
  (oficial Epic, acessado 2026-07-23) — poses de mira aditivas/mesh-space
  combinadas com locomoção; braço/tronco dirigidos por yaw/pitch.
- https://mocaponline.com/blogs/mocap-news/third-person-shooter-animation-guide
  (2026-03-17, acessado 2026-07-23) — separação upper/lower body como
  arquitetura fundamental de TPS; split na coluna (`spine_01`/`spine_02`).

## Q13 — Como se mira (2026-07-23)

**Escolha: o tiro sai da boca da arma na direção para onde a câmera olha
(yaw + pitch da `OrbitCamera`); sem retícula; o corpo do personagem não muda de
comportamento.** É a solução TPS canônica — a mira é dirigida pelo controle da
câmera (Epic: "aims a weapon in the direction of your mouse or controller";
prática comum de traçar na direção da câmera e desenhar o traço a partir da
boca). Apontar a câmera para baixo cruza o raio com o chão `y = 0` e produz o
artefato observável da Q14. Retícula é overlay 2D — HUD está fora do escopo
(§5). O corpo continua controlado só pela locomoção, então os testes existentes
não são tocados; a camada da Q12 dá o gesto visual.

Fontes:
- https://dev.epicgames.com/documentation/unreal-engine/creating-an-aim-offset-in-unreal-engine
  (oficial Epic, acessado 2026-07-23) — mira dirigida por yaw/pitch do controle.
- https://kalipress.fun/how-to-use-line-trace-raycast-for-shooting-in-ue5-fix-bullet-glitches/
  (2026-06-21, acessado 2026-07-23) — padrão "trace na direção da câmera,
  tracer visual a partir da boca da arma".

## Q14 — Resolução do tiro e artefato observável (2026-07-23)

**Escolha: hitscan (raio instantâneo) contra o plano do chão `y = 0`; evidência
visível = linha de traçante da boca até o fim do raio por alguns frames + marca
persistente no chão no ponto de impacto.** Hitscan é o padrão para pistola:
custo de um único cálculo, sem tunneling, sem estado por projétil — projétil
integrado só se justifica com balística visível (granada/foguete), fora de
escopo. A interseção raio×plano é analítica:
`t = -(origem·n + d) / (direção·n)`, válida se `direção·n ≠ 0` e `t ≥ 0`; para
o chão `n = (0,1,0)`, reduz a `t = -origem_y / direção_y`. Função pura
`(origem, direção) -> ponto | None` + alcance máximo `SHOT_RANGE`. O traçante
usa o shader flat de linhas que o grid já usa; a marca no chão é um "X" de
linhas no ponto de impacto.

Fontes:
- https://dev.epicgames.com/community/learning/tutorials/mXPM/hitscan-vs-projectile-explanation-and-implementation
  (Epic Developer Community, acessado 2026-07-23) — os dois modelos e quando
  cada um cabe.
- https://education.siggraph.org/static/HyperGraph/raytrace/rayplane_intersection.htm
  (SIGGRAPH Education, acessado 2026-07-23) — derivação e casos degenerados
  (raio paralelo, t < 0).
- https://gdbooks.gitbooks.io/3dcollisions/content/Chapter3/raycast_plane.html
  (acessado 2026-07-23) — mesma derivação com algoritmo e testes.

## Q15 — Medição do offset do socket sem editor 3D (2026-07-23)

**Escolha: derivar a translação do SOCKET dos vértices skinnados dominados por
`hand_right` e refinar rotação por iteração de screenshot.** Procedimento
reprodutível (cabe num script e num comentário de `config.py`): (1) na pose de
bind, selecionar os vértices cujo maior peso aponta para a junta `hand_right`;
(2) tirar o centro desse conjunto em espaço de modelo; (3) levar para o espaço
do osso multiplicando pela `inverseBindMatrix` da junta — que é exatamente a
transformação modelo→junta que a spec glTF define; o resultado é a translação
do socket, constante nos frames porque acompanha o osso. A rotação (alinhar o
+Z da arma com a direção da palma) não sai de medição — é fixada por inspeção
visual de screenshot em `neutral_idle`, no máximo 3 iterações. É o mesmo modelo
conceitual do socket da Epic: ponto de anexo filho do osso com transform
relativo, ajustado visualmente no editor — aqui o "editor" é o screenshot.

Fontes:
- https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#skins
  (oficial Khronos, acessado 2026-07-23) — semântica das inverse bind matrices
  (espaço de modelo → espaço da junta).
- https://dev.epicgames.com/documentation/unreal-engine/skeletal-mesh-sockets-in-unreal-engine
  (oficial Epic, acessado 2026-07-23) — socket como filho do osso com offset
  relativo ajustado visualmente.

## Q16 — Renderização da segunda malha estática (2026-07-23)

**Escolha: generalizar o caminho `_CarDraw` para "conjunto de draws estáticos
com model matrix por draw", em vez de duplicar.** O renderizador passa a montar
tuplas de `_StaticDraw` (VAO + cor + textura + local) tanto para o carro quanto
para a arma, compartilhando o mesmo `Program` estático — o padrão
material/mesh dos exemplos oficiais do ModernGL: um programa, vários VAOs,
uniforms (`model`, cor, textura) escritos por draw. Duplicar criaria dois
caminhos idênticos a manter em paralelo (dívida sem contrapartida). Fechada em
1 ciclo, como a §4 pede.

Fontes:
- https://github.com/moderngl/moderngl/blob/main/examples/11_multiple_programs.py
  (repositório oficial, acessado 2026-07-23) — `Material`/`Mesh` com um
  programa compartilhado e uniforms por draw.
- https://moderngl.readthedocs.io/en/latest/reference/vertex_array.html
  (docs oficiais, acessado 2026-07-23) — VAO referencia o Program; N VAOs por
  programa é o arranjo suportado.

## Q17 (Q-RENDER-N) — Desenhar N policiais skinned (2026-07-23)

**Escolha: manter o caminho de uniform array (100 mat4) com um draw por
policial, e atacar o gargalo real — a CPU — com *pose pooling*: policiais no
mesmo clipe compartilham a pose amostrada em fase quantizada.** Medido nesta
máquina (Apple M4, GL 4.1 Metal, contexto 3.3): `GL_MAX_VERTEX_UNIFORM_
COMPONENTS = 4096` — os 100 mat4 atuais usam 1600, cabem com folga (o mínimo
da spec GL 3.3 é 1024 components e o shader atual já roda aqui; UBO teria
64 KiB). O custo dominante NÃO é a GPU (78k triângulos para 100 policiais,
§2.1) nem o upload (100 × 6,4 KiB = 625 KiB/frame): é amostrar pose +
joint_matrices em NumPy — **0,377 ms por personagem, 37,7 ms para 100** —
mais de dois frames a 60 fps. Com fases quantizadas (ex.: 8 baldes por clipe),
o pior caso cai para ~40 poses únicas (~15 ms) e o caso típico (perseguição:
todos em `running`) para ~8 poses (~3 ms); draws agrupados por pose reescrevem
`u_joints` uma vez por grupo. Upgrade documentado e não implementado: paleta
de matrizes em textura + instancing (GPU Gems 3), que move tudo para a GPU —
só se justifica com ordens de grandeza mais personagens.

Fontes:
- Medição direta nesta máquina (limites GL via `moderngl` e timing NumPy,
  2026-07-23) — fonte primária.
- https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-2-animated-crowd-rendering
  (NVIDIA GPU Gems 3, acessado 2026-07-23) — skinned instancing com animação
  em textura; constantes/uniforms não escalam para multidões.
- https://www.rastergrid.com/blog/2010/01/uniform-buffers-vs-texture-buffers/
  (acessado 2026-07-23) — trade-offs uniform buffer (64 KiB, acesso coerente)
  vs. texture buffer (grande, acesso aleatório) para skinning.

## Q18 (Q-CONV) — Conversão dos cinco FBX do policial (2026-07-23)

**Escolha: script novo `tools/convert_cop.py` (POL-1 proíbe alterar
`convert_assets.py`), com `Walking.fbx` doando a malha** — os cinco FBX
carregam malha+skin idênticas (§2.1), então o doador é indiferente; Walking é
o primeiro em ordem alfabética de uso. As actions dos outros quatro FBX são
empilhadas como NLA tracks renomeadas (`walking`, `running`, `shooting`,
`dying`, `dead`) e exportadas com `export_animation_mode="NLA_TRACKS"` — o
manual do Blender confirma: cada track vira uma animação glTF nomeada com o
nome da track, exatamente o mecanismo já validado no pipeline do personagem
(decisions.md Q5). As imagens duplicadas (`police_tex_256.png.001`) e a
`alpha_texture` 0×0 sem dados são removidas antes do export (imagem sem
`has_data` não sobrevive ao `pack()`; deletar os datablocks evita que o
exportador tropece nelas). Os 43 ossos passam intactos — o export não renomeia
ossos, e o teste do portão afirma a contagem.

Fontes:
- https://docs.blender.org/manual/en/5.1/addons/import_export/scene_gltf2.html
  (manual oficial do Blender, seção Animations/NLA Tracks, acessado
  2026-07-23) — cada NLA track exporta como animação glTF independente com o
  nome da track.
- Inspeção direta dos cinco FBX com bpy 4.5.4 (prompt4.md §2.1, 2026-07-23) —
  malha/skin idênticas nos cinco; imagens duplicadas e alpha 0×0. Fonte
  primária.

## Q19 (Q-IA) — Comportamento do policial sem engine de física (2026-07-23)

**Escolha: máquina de estados (D11) + steering mínimo de Reynolds: `seek` ao
jogador enquanto CHASING e `separation` (peso 1/r) para não empilharem no
mesmo ponto.** É o par mínimo do repertório canônico de steering behaviors —
seek dá a perseguição, separation resolve exatamente o problema "todos
convergem ao mesmo alvo"; cohesion/alignment/pathfinding ficam fora (não há
obstáculos no plano). CHASING → SHOOTING ao entrar no raio de tiro; parado
para atirar (o repertório de clipes não tem "atirar andando", §2.1).
Velocidades fixadas pela cadência MEDIDA dos clipes do policial —
`COP_WALK_SPEED = 1.546 m/s`, `COP_RUN_SPEED = 4.181 m/s` (§2.1) — nunca
pelas do jogador. Integração explícita por `dt` no plano y=0, puro.

Fontes:
- https://www.red3d.com/cwr/papers/1999/gdc99steer.pdf (Reynolds, GDC 1999 —
  o paper canônico, acessado 2026-07-23) — seek (`desired = normalize(alvo -
  pos) * max_speed`) e separation (repulsão 1/r somada na vizinhança).
- Cadência dos clipes medida por fcurve com bpy 4.5.4 (prompt4.md §2.1,
  2026-07-23) — fonte primária das velocidades.

## Q20 (Q-TIRO) — Resolução do disparo sem colisor (2026-07-23)

**Escolha: hitscan raio × cápsula vertical analítica, nos dois sentidos.**
O teste é o clássico do Geometric Tools: o raio intersecta a cápsula sse a
distância mínima entre o raio e o segmento-eixo da cápsula é ≤ raio — reduz a
distância raio×segmento (Ericson, cap. 5), sem malha nem colisor. O policial
vira uma cápsula de eixo vertical (`pé+0,2 m` até `1,55 m`, raio 0,35 m,
proporcional aos 1,75 m medidos); o tiro do jogador testa contra todas as
cápsulas vivas e leva o acerto mais próximo (`COP_HITS_TO_KILL = 1`, §4).
O tiro do policial é visual (traçante reaproveitado da Q14) e não causa dano
(§4). Projétil integrado descartado pela mesma razão da Q14. Tolerância: a
cápsula é generosa por design — precisão fina não é critério desta etapa.

Fontes:
- https://www.geometrictools.com/GTE/Mathematics/IntrRay3Capsule3.h
  (Geometric Tools/Eberly, acessado 2026-07-23) — interseção sse
  `dist(raio, segmento) <= raio da cápsula`.
- Christer Ericson, *Real-Time Collision Detection*, cap. 5 (distância
  ponto/segmento e raio/segmento; ed. online consultada em 2026-07-23).

## Q21 (Q-SPAWN) — Onde e quando os policiais aparecem (2026-07-23)

**Escolha: anel de spawn a 15–25 m do jogador, fora do cone de visão da
câmera (ângulo > 60° do forward), reposição instantânea na morte, semente
injetada (D13).** "Nascer fora da vista, perto o bastante para importar" é a
regra dos AI Directors de referência: o Director do Left 4 Dead spawna
infectados fora da linha de visão dos sobreviventes; o do Warframe procura
pontos "ahead of the players and close to them, but out of sight" via
busca em anel. Sem cenário nem oclusores, o equivalente é o anel + exclusão
angular do cone da câmera. Reposição instantânea (morre 1 → nascem 2 no mesmo
tick) é a leitura mais literal da regra do usuário (§4) e a mais fácil de
testar deterministicamente. *Pool*: os recursos de GPU (VAO/textura) são um
conjunto único compartilhado — só o estado por policial cresce; policiais
DEAD permanecem (D11) e o teto de VIVOS é `COP_MAX_ALIVE`.

Fontes:
- https://www.gameaipro.com/GameAIProOnlineEdition2021/GameAIProOnlineEdition2021_Chapter07_Managing_Pacing_in_Procedural_Levels_in_Warframe.pdf
  (Game AI Pro 2021, acessado 2026-07-23) — spawn perto, à frente e fora da
  vista; busca por pontos válidos a partir do jogador.
- https://left4deadwiki.com/wiki/The_Director (acessado 2026-07-23) —
  "Infected are spawned out of sight from the Survivors".

## Q22 (Q-WANTED) — Escalada do nível de procurado (2026-07-23)

**Escolha: `wanted = número de mortes`, inteiro sem teto (contrato da §4),
exibido no título como `gta-base — ★ N` — estrela única + número, nunca N
ícones.** A referência do gênero (GTA) usa escala FINITA de 5–6 estrelas
porque cada estrela muda o comportamento da resposta policial; aqui as regras
do usuário pedem contagem infinita e sem novos comportamentos por nível, então
a representação certa é numérica — qualquer repetição de ícone estoura
(o título da janela não renderiza milhares de estrelas). A escalada de
dificuldade real já vem do próprio sistema: vivos crescem +1 por morte até
100 (§4), o que é a curva de pressão. Fechada em 1 ciclo, como pede a §6.

Fontes:
- https://www.grandtheftwiki.com/Wanted_Level_in_GTA_V (acessado 2026-07-23)
  — escala finita de 5 estrelas com comportamento por nível; o contraste que
  justifica a representação numérica no nosso caso sem teto.
- Regras do usuário fixadas em prompt4.md §4 — fonte primária do contrato.

## Q23 (Q-CIDADE-RENDER) — Centenas de módulos estáticos em GL 3.3 (2026-07-23)

**Escolha: instancing — `glDrawElementsInstanced` com a model matrix por
instância (4 atributos vec4 com divisor 1), um draw call por TIPO de módulo
(15 tipos), sem frustum culling.** Medido nesta máquina (Apple M4, GL 4.1
Metal, contexto 3.3), com a carga de fundo da cena real simulada (100
policiais skinned de 782 tris em 13 grupos de pose + carro em 14 draws) e
módulos sintéticos de 280 tris (média do kit, §2.2):

| Módulos | (a) 1 draw/módulo | (b) instancing | (c) merge estático |
|---|---|---|---|
| 500 | 0,60 ms | 0,36 ms | 0,34 ms |
| 1.000 | 1,02 ms | 0,44 ms | 0,45 ms |
| 2.000 | 1,97 ms | 0,66 ms | 0,67 ms |
| 4.000 | 3,77 ms | 1,09 ms | 1,09 ms |
| 8.000 | 7,50 ms | 1,96 ms | 1,96 ms |

O caminho atual (a) custa ~0,94 µs/módulo de CPU e escala linear — 7,5 ms só
de draws a 8.000 módulos. Instancing (b) e merge (c) EMPATAM (dominados por
processamento de vértice), mas o instancing usa 64 B por instância contra a
malha duplicada do merge (~27 MB a 8.000 módulos) e preserva o layout como
dado (D16) — reconstruir a cidade é reescrever um buffer de instâncias, não
refundir geometria. (d) Frustum culling NumPy sobre AABBs custa 0,03 ms
(1.000) a 0,34 ms (16.000) — barato, porém desnecessário no teto desta etapa;
fica documentado como upgrade. **Teto prático medido: ~8.000 módulos a
~2 ms de cidade + ~7 ms da cena existente (Q17) ≈ 9 ms/frame (~110 fps)** —
mais de 3× a cidade planejada na Q26 (~2.400 módulos, ~0,7 ms). Suporte é
core GL 3.3: `glVertexAttribDivisor`/`glDrawElementsInstanced` ("Core since
version 3.3", Khronos); no ModernGL o divisor é o sufixo `/i` do formato do
buffer. Ressalva declarada: benchmark com geometria sintética — o número real
com o kit é reportado no portão da CITY-2.

Fontes:
- Medição direta nesta máquina (moderngl standalone 3.3, timing com
  `ctx.finish()`, 120 frames por caso, 2026-07-23) — fonte primária.
- https://www.khronos.org/opengl/wiki/GLAPI/glVertexAttribDivisor (Khronos,
  acessado 2026-07-23) — instanced arrays core desde GL 3.3.
- https://moderngl.readthedocs.io/en/5.12.0/topics/buffer_format.html
  (ModernGL 5.12, acessado 2026-07-23) — usage `/i` por instância; exemplo
  oficial com offsets+orientação mat3 por instância.

## Q24 (Q-CIDADE-CONV) — Conversão do kit num GLB único (2026-07-23)

**Escolha: `bpy 4.5.4` (o pipeline existente), script novo
`tools/convert_city.py`: importar os 15 GLB do Kenney, nomear cada objeto com
o nome canônico do módulo (o stem do arquivo, ex.: `road-straight`), embutir a
textura e exportar um único `city_kit.glb`.** O manual oficial do Blender
fixa o mecanismo: no formato **glTF Binary (.glb) todas as imagens são
empacotadas automaticamente no binário** ("single .glb file with all mesh
data, image textures, and related information packed into a single binary
file") — os GLB do Kenney referenciam `Textures/colormap.png` por URI externo
(§2.2), então o download precisa preservar a pasta `Textures/` ao lado de
`models/` para o import resolver a imagem; o export re-embute. `pygltflib`
foi descartado: fundir 15 arquivos exigiria reescrever buffers/views/accessors
à mão — exatamente a classe de erro que o pipeline bpy já elimina (Q3/D5), e
desviar do pipeline exigiria justificativa que não existe. `TANGENT` não
sobrevive nem precisa: o shader estático atual só consome POSITION/NORMAL/
TEXCOORD_0 (o exportador do Blender só grava tangentes sob demanda). O
material único `colormap` dos 15 módulos (§2.2) vira 1 material no GLB final;
o teste do portão afirma `len(materials) == 1` e nenhum `image.uri`.

Fontes:
- https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html
  (manual oficial do Blender, File Format Variations, acessado 2026-07-23) —
  .glb empacota malha + texturas num único binário; o importador aceita todas
  as variações (inclusive URI externo).
- Inspeção direta dos 15 GLB do kit com parser glTF próprio (prompt5.md §2.2,
  2026-07-23) — 1 nó/1 primitiva/1 material por módulo; textura por URI
  externo. Fonte primária.

## Q25 (Q-CIDADE-ESCALA) — Quanto vale um tile em metros (2026-07-23)

**Escolha: `CITY_TILE_SIZE = 9.6 m`.** Duas âncoras independentes convergem:
(1) o `car_police` do KayKit mede 0,469 tile de comprimento (§2.3); se o
carro do projeto (4,509 m, `CAR_DIMENSIONS`) ocupa a mesma fração de via,
1 tile = 4,509/0,469 ≈ **9,6 m**; (2) manuais de via: NACTO recomenda faixas
urbanas de 10 ft (~3,0 m) e 11 ft (~3,4 m) para rotas de ônibus/caminhão, e o
AASHTO Green Book baliza 2,7–3,6 m — um tile de rua do Kenney (pista dupla +
calçadas dentro do 1×1, §2.2) com 9,6 m comporta 2 faixas de 3,0–3,4 m +
~1,5 m de calçada por lado, dentro das balizas. Verificações contra o jogo:
raio mínimo de curva do carro L/tan(0,60) ≈ 4,2 m < 9,6 m — a esquina fecha
com folga; prédio mais alto do Kenney = 1,75 tile = 16,8 m (~5 andares,
plausível); personagem de 1,75 m = 0,18 tile. O trecho reto exigido (≥150 m,
§1) vira ≥16 tiles contínuos de via.

Fontes:
- https://nacto.org/publication/urban-street-design-guide/street-design-elements/lane-width/
  (NACTO Urban Street Design Guide, acessado 2026-07-23) — 10 ft apropriado
  em área urbana; 11 ft para rotas de transporte; >11 ft desaconselhado.
- https://www.fhwa.dot.gov/environment/bicycle_pedestrian/publications/multimodal_networks/part01.cfm
  (FHWA, acessado 2026-07-23) — AASHTO Green Book: faixas de 9–12 ft
  (2,7–3,6 m) conforme velocidade e contexto.
- Medição do `car_police` do KayKit e do Car.obj do projeto (§2.3,
  2026-07-23) — fonte primária da âncora carro/tile.

## Q26 (Q-CIDADE-LAYOUT) — Layout de cidade grande, puro e testável (2026-07-23)

**Escolha: grid regular de quarteirões 3×3 tiles separados por ruas de
1 tile, 12×12 quarteirões (49×49 tiles ≈ 470×470 m, ~2.400 módulos), com
duas variações tiradas da literatura sem virar projeto próprio: altura por
distância do centro (prédios altos no miolo, baixos na borda — o análogo
discreto do mapa de densidade populacional do CityEngine) e praças
(quarteirões trocados por `pavement`/`pavement-fountain`/vegetação por
sorteio da semente).** Parish & Müller (SIGGRAPH 2001) geram malha viária por
L-systems dirigidos por mapas de densidade; o survey de Kelly & McCabe
registra o padrão em grade ("Manhattan") como o caso degenerado que dispensa
L-system — para um kit de tiles quadrados, a grade é a estrutura honesta, e
as duas variações (altura pelo centro, praças) são o que dá silhueta.
Dimensões justificadas: 49 tiles retos = 470 m ≥ 150 m de rua contínua (§1);
~2.400 módulos ≈ 0,7 ms no caminho da Q23 (teto medido ~8.000). Ruas de
1 tile: o Kenney não tem tile de avenida multi-faixa — `road-straight` já
embute calçada. `Placement = (módulo, tile_x, tile_z, rotação)` congelado,
gerado por função pura da semente (D13/D16).

Fontes:
- https://dl.acm.org/doi/10.1145/383259.383292 (Parish & Müller, "Procedural
  Modeling of Cities", SIGGRAPH 2001, acessado 2026-07-23) — malha viária por
  L-system dirigida por densidade; quarteirões subdivididos em lotes.
- http://www.citygen.net/files/Procedural_City_Generation_Survey.pdf (Kelly &
  McCabe, "A Survey of Procedural Techniques for City Generation", acessado
  2026-07-23) — panorama das técnicas; grades regulares como padrão viável
  para malhas urbanas sintéticas.

## Q27 (Q-CIDADE-COLISAO) — Colisão mínima contra prédios (2026-07-23)

**Escolha: teste discreto de posição — círculo (jogador r=0,35 m; carro
r=1,1 m, metade da largura) × AABB 2D do prédio, empurrão pelo ponto mais
próximo (Ericson cap. 5), com SUB-PASSOS quando o deslocamento do passo
excede o raio.** O empurrão pelo ponto mais próximo dá o deslizar ao longo da
parede de graça (só a componente normal é removida). Tunelamento, com
números: a `CAR_MAX_SPEED` (16,7 m/s) percorre 0,28 m em 1/60 s — menor que o
raio do círculo do carro e ordens de grandeza menor que o footprint de um
prédio (9,6 m) — o teste discreto basta no passo nominal, que é exatamente a
regra prática da literatura (Catto/GDC: discreto falha quando o deslocamento
por passo excede a espessura do obstáculo; Unity: "Discrete" é o default e
CCD é reservado a objetos rápidos). Para `dt` variável (janela arrastada,
hitch), a resolução pura subdivide o passo em `ceil(deslocamento/raio)`
sub-passos — varredura conservadora simples, sem TOI, sem física de impulso
(D19). A composição com a bicicleta cinemática é externa: `vehicle/` continua
integrando livre e a casca aplica `resolve(posição)` depois — `tests/vehicle/`
não muda.

Fontes:
- Christer Ericson, *Real-Time Collision Detection*, cap. 5 (ponto mais
  próximo em AABB e teste esfera/AABB; ed. consultada em 2026-07-23).
- https://box2d.org/files/ErinCatto_ContinuousCollision_GDC2013.pdf (Catto,
  GDC 2013, acessado 2026-07-23) — tunelamento como falha do passo discreto
  quando o deslocamento excede a espessura; TOI/sub-stepping como resposta.
- https://docs.unity3d.com/Manual/choose-collision-detection-mode.html
  (manual oficial da Unity, acessado 2026-07-23) — discreto como default;
  CCD reservado a objetos rápidos.

## Q28 (Q-CIDADE-CEU) — Céu e distância de visão (2026-07-23)

**Escolha: cor sólida de céu (`clear color`) + neblina linear POR DISTÂNCIA
no shader, com a cor da neblina IGUAL à cor do céu; `FAR` sobe de 200 para
400 m com a neblina saturando antes (início 60 m, fim 180 m).** Fechada em
1 ciclo, como pede a §5. A regra clássica (notas do curso avançado de OpenGL
da SIGGRAPH '99): com neblina, o fundo deve ser limpo para a própria cor da
neblina no infinito — céu e neblina idênticos fazem prédio distante
desvanecer no horizonte em vez de recortar contra o branco, e escondem o far
plane (o uso histórico de "fogging" para mascarar o clipping). A forma no
shader é o `mix(cor, cor_céu, fator)` com fator linear por distância ao olho
— a variante mais simples do repertório (Quílez); exponencial fica como
upgrade estético documentado. 180 m de visibilidade cobre ~19 tiles — a
cidade "se estende além do campo de visão" (§1) sem depender do far plane.

Fontes:
- https://www.opengl.org/archives/resources/code/samples/sig99/advanced99/notes/node334.html
  (SIGGRAPH '99 Advanced OpenGL, opengl.org, acessado 2026-07-23) — equação
  do fog, `C = f·Cin + (1-f)·Cfog`, e o clear color casado com a neblina.
- https://iquilezles.org/articles/fog/ (Quílez, acessado 2026-07-23) —
  `mix(col, fogColor, fogAmount)` por distância; variações exponenciais.
- https://en.wikipedia.org/wiki/Distance_fog (acessado 2026-07-23) — fogging
  para mascarar o recorte do far plane.

### Medição do portão CITY-2 (2026-07-23)

Números da cena real (`--pose city`: grade de teste 49x49, carro e 100
policiais em perseguição), medidos com o renderer do projeto em contexto
standalone 330, 120 frames com `ctx.finish()`:

- **Módulos em cena: 2.401** (14 tipos usados → **14 draw calls instanciados**).
- **Draw calls totais: 130** (cidade 14 + carro 14 + policiais 100 +
  personagem 1 + grid 1).
- **Tempo de frame: 4,20 ms (238 fps)**; triângulos da cidade: 553.014.
- Confirma a extrapolação sintética da Q23: a cidade custa ~0,7 ms sobre os
  ~3,5 ms da cena existente nesta configuração.

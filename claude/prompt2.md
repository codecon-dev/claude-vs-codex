# Carro dirigível — entrar, dirigir, sair

## 0. Como ler este documento

Esta é a **spec** da etapa; o prompt é descartável, os artefatos duram
(`docs/decisions.md`, `docs/pipeline-assets.md`, `README.md`, testes).

Duas regras de leitura, nesta ordem:

1. **Não reescreva o que o repositório já diz.** Convenções de código, paradigma
   funcional, layout de diretórios, toolchain e Definition of Done já estão em
   `prompt.md` (§6, §8), `CLAUDE.md` e `README.md`. Aqui só está o que é **novo
   ou não derivável** do repositório.
2. **Uma fase por vez.** As restrições da §7 são locais a cada fase. Não carregue
   as restrições de todas as fases ao mesmo tempo — a taxa de aderência a cada
   regra cai à medida que o número de regras simultâneas cresce (ManyIFEval;
   ver §10).

## 1. Intenção

O personagem `ryan gomes`, que hoje anda e corre num cenário branco, passa a
**entrar num carro, dirigi-lo e sair dele**. O carro vem de
`carro/generic-car/` (fornecido, não versionado como binário derivado).

O critério de sucesso é comportamental e observável em tela:
aproximar-se do carro → apertar uma tecla → o personagem executa a animação de
entrada e some no banco → WASD passa a dirigir o carro, com a câmera seguindo o
veículo → apertar a tecla de novo com o carro parado → o personagem sai e volta
a andar.

Continua **não** sendo o jogo. É mais uma camada da mesma fundação.

## 2. Fatos verificados do repositório

Auditados por inspeção direta em 2026-07-23 (fonte primária: filesystem, parser
de OBJ e `gta_base.assets.loader` sobre o GLB). Reconfirme qualquer linha antes
de escrever código que dependa dela.

### 2.1 Assets do carro

| Caminho | Conteúdo | Observação crítica |
|---|---|---|
| `carro/generic-car/source/02_ Car/Car.obj` | 9,2 MB, 26 objetos, 52.419 faces | Malha completa, sem transform por objeto |
| `carro/generic-car/source/02_ Car/Car.fbx` | 4,4 MB, Kaydara FBX Binary | **Sem mídia embutida** — referencia texturas por caminho relativo |
| `carro/generic-car/source/02_ Car/Car.mtl` | 10 materiais | Caminhos com separador Windows (`Textures\Car_albedo.jpg`) |
| `carro/generic-car/source/02_ Car/Textures/` | 5 mapas PBR do carro + `CirclesNormal.png` + `lightNormal.png` | `lightNormal.png` é referenciado no MTL **sem** o diretório, mas está aqui |
| `carro/generic-car/textures/` | Mesmos mapas com extensão `.jpeg` | Cópia **não referenciada** por MTL nem FBX — ignorar |

Geometria medida no OBJ (unidades já compatíveis com metros):

- Bounding box **4,509 (X) × 1,714 (Y) × 2,179 (Z)**, base em `y ≈ -0,021`.
- **A frente do carro aponta para −X**: faróis dianteiros (`front_la02…`) em
  `x ≈ -1,99`; lanternas traseiras (`rear_lan01…`) em `x ≈ +1,85`. O projeto usa
  a convenção glTF do `core/math3d.py` (frente **+Z**) — a correção de eixo é
  necessária e vale a decisão D5.
- **As quatro rodas estão num único objeto** `Wheel.001` (59.948 vértices).
  Os quatro cubos de roda estão em `x = -1,460` (dianteiro) e `x = +1,382`
  (traseiro), `z = ±0,79`; raio ≈ **0,364 m**; entre-eixos **2,842 m**; bitola
  ≈ **1,58 m**. Separar "por partes soltas" ingenuamente produz **7.700**
  componentes (apenas 20 com mais de 50 vértices) — agrupar por proximidade dos
  quatro centros, não por loose parts cru.
- Portas são objetos próprios (`door_lf_ok…`, `door_lr_ok…`), **mas o OBJ não
  guarda pivô**: todos os vértices estão em espaço de mundo. Animar a porta
  exige calcular o eixo da dobradiça à mão.
- **Não existe objeto de banco ou interior.** A âncora do motorista é uma
  constante do projeto, não um dado do asset.

### 2.2 O que o repositório já resolve (e que esta etapa não pode quebrar)

- `assets/ryan_gomes.glb` já traz os três clipes necessários, medidos:
  `driving` **5,033 s** (deslocamento de raiz ≈ 0), `entering_car` **5,500 s**
  (raiz desloca **1,997 m**), `exiting_car` **5,833 s** (**2,222 m**).
  Esqueleto: 39 juntas, nó raiz `rig`.
- `core/state.py` faz `(estado, intenção, yaw da câmera, dt) -> estado` com
  `Gait` ∈ {idle, walk, run} e cross-fade de dois clipes.
- `animation/rootmotion.py` **remove a progressão da raiz de qualquer clipe**
  (decisão Q6). Isto é correto para walk/run e **errado para entrar/sair**: ali,
  a progressão da raiz é exatamente o deslocamento que leva o personagem até o
  banco. Este conflito é o coração da questão Q7.
- `render/renderer.py` desenha **uma** malha skinned com **uma** textura
  (`NEAREST`) e um programa `flat` para o grid. O carro tem 10 materiais e
  mapas PBR — a lacuna é real e é a questão Q9.
- `WALK_SPEED`/`RUN_SPEED` estão casados com a cadência dos clipes; o teste
  `test_world_speed_matches_clip_root_motion` acusa divergência > 2%.

## 3. Decisões técnicas fechadas

Não gastar pesquisa reabrindo-as. D1–D4 (pygame-ce, ModernGL, conversão offline,
uv/Python 3.13) continuam valendo integralmente.

**D5 — O carro entra pelo mesmo pipeline offline dos assets de personagem.**
`tools/` converte `Car.fbx`/`Car.obj` em **um GLB versionado**
(`assets/generic_car.glb`) via `bpy 4.5.4` (`uv run --no-project --python 3.11
--with bpy==4.5.4`, decisions.md Q5). Correções de eixo e escala aplicadas
**uma única vez na conversão** (mesma regra da Q3); o runtime carrega só GLB e
não corrige nada. As quatro rodas saem como **nós nomeados separados**, com
origem no centro do cubo. Preferir `Car.fbx` como entrada se ele preservar
transform/pivô por objeto; cair para `Car.obj` se não preservar — e registrar
qual foi usado e por quê.

**D6 — Sem engine de física.** Nenhuma dependência nova (`pybullet`, `pymunk` e
similares estão fora). O carro roda num plano `y = 0` com um modelo **cinemático
puro e testável**, coerente com o núcleo funcional já existente. A escolha do
modelo é a Q8; o veto à engine de física não é.

**D7 — Uma máquina de estados explícita governa a posse do controle.**
`ON_FOOT → ENTERING → DRIVING → EXITING → ON_FOOT`. Em `DRIVING` o personagem é
**parentado ao carro** (transform do banco composto com o transform do veículo)
e a entrada WASD é roteada para o veículo, não para o pedestre. `ENTERING` e
`EXITING` são estados de duração fixa (a duração do clipe) durante os quais a
entrada de movimento é ignorada. É o padrão da indústria: anexar ao socket do
banco, desligar a colisão do personagem, tocar o loop sentado, e desanexar na
saída (ver fontes §10).

**D8 — Entrar/sair são clipes de alinhamento, não de locomoção livre.** O
personagem não "anda até a porta" sob controle do jogador durante a transição:
ao acionar, ele é levado a um ponto de aproximação conhecido e o clipe faz o
resto. Como conciliar isso com os ~2 m de root motion embutidos é a Q7.

## 4. Pesquisa obrigatória — apenas questões abertas

Numeração continua de onde `docs/decisions.md` parou (Q1–Q6 já registradas).
Cada questão fecha com **2 fontes independentes convergentes ou 1 fonte oficial**,
registrada com URL e data. Máximo 3 ciclos de busca por questão: se não fechar,
registrar como não resolvida e escolher a opção mais simples — não travar.

- **Q7 — Alinhamento da animação de entrada/saída. É a questão de maior risco.**
  O clipe `entering_car` carrega 1,997 m de root motion e o runtime hoje
  descarta essa progressão para todos os clipes. Duas famílias de solução:
  (a) *motion warping* — reescalar/redirecionar a progressão da raiz para casar
  com um alvo (ponto da porta, depois ponto do banco); (b) *in-place* — remover
  o root motion, como hoje, e posicionar o personagem por código, interpolando
  do ponto de aproximação até a âncora do banco. Decidir qual, e onde a exceção
  vive (`rootmotion.py` não pode virar um `if` por clipe espalhado). Ponto de
  partida: documentação oficial de Motion Warping da Epic e guias de animação de
  veículo (§10) — a recomendação usual da indústria é (b) para entrada/saída.
- **Q8 — Modelo de condução.** Bicicleta cinemática (esterço → curvatura, sem
  deriva, integração trivial, função pura) vs. suspensão por raycast + molas
  (exige contatos e integração de forças). Qual dá controle estável num plano e
  cabe numa função `(estado, intenção, dt) -> estado`? Determinar também os
  limites do modelo escolhido (o modelo cinemático perde validade em aceleração
  lateral alta) e fixar velocidade máxima, aceleração, frenagem, ré e ângulo
  máximo de esterço com valores justificados pela geometria medida
  (entre-eixos 2,842 m).
- **Q9 — Renderização de malha multi-material.** O carro tem 10 materiais e
  mapas separados de albedo/normal/roughness/metallic/AO. O que é o **mínimo
  viável** sem reescrever o renderizador: um draw call por primitiva com troca
  de textura, atlas, array texture, ou apenas albedo + cor plana por material?
  Considerar que o shader atual não tem iluminação PBR.
- **Q10 — Rodas.** Rotação proporcional à velocidade e esterço das dianteiras
  como nós filhos do carro — ou rodas estáticas nesta etapa? Custo × ganho
  visual; se ficarem estáticas, o GLB ainda deve sair com os nós separados
  (D5), para não exigir reconversão depois.
- **Q11 — Câmera.** Reaproveitar `OrbitCamera` com distância/altura maiores em
  `DRIVING`, ou introduzir uma câmera de veículo com atraso/look-ahead? Decidir
  rápido: é a questão de menor risco e não deve consumir três ciclos.

## 5. Escopo

**Dentro:**
- Conversão reprodutível dos assets do carro para um GLB único e versionado.
- Carro estático renderizado no cenário existente, com textura.
- Entrar / dirigir / sair, com os clipes `entering_car`, `driving`, `exiting_car`.
- Modelo de condução em plano, com ré e limite de esterço.
- Câmera terceira pessoa funcional nos dois modos.
- Travas de estado: só entra dentro de um raio da porta do motorista; só sai com
  o carro praticamente parado.

**Fora (não implementar, mesmo que pareça fácil):**
- Colisão entre carro e personagem, carro e cenário, ou câmera e mundo.
- Abertura animada das portas, faróis, interior, som, HUD, marcha manual,
  derrapagem, suspensão, dano.
- Cidade (`cenário/*.glb`), personagem `cop`, passageiros, mais de um veículo.
- Qualquer alteração em como o personagem anda e corre a pé. Os testes de
  regressão de locomoção continuam verdes sem edição.

## 6. Convenções

Valem as de `prompt.md` §6 e `CLAUDE.md`, sem exceção e sem repetição aqui.
Três pontos específicos desta etapa:

- Estado do veículo e estado de posse (`ON_FOOT`/`DRIVING`/…) vivem em
  `core/`, em `@dataclass(frozen=True, slots=True)`, atualizados por funções
  puras. Nada de `self`, relógio ou teclado no núcleo.
- Novo domínio `vehicle/` (modelo de condução, âncoras, transform do carro),
  espelhado em `tests/vehicle/`. Não sobrecarregar `core/state.py`.
- Constantes novas (âncoras do banco e da porta, velocidades, esterço, raio de
  interação) vão para `config.py`, com o valor medido ou a fonte no comentário —
  como já foi feito com `WALK_SPEED`.

## 7. Plano de execução com portões

Cada fase termina num portão **verificável por comando**. Não avançar com portão
vermelho. Antes de cada fase: reler os arquivos-fonte de que ela depende
(checkpoint pré-write do `anti-hallucination-file-ops`) e confirmar que os
caminhos citados existem. Depois de cada fase: rodar o portão **e** a suíte
completa, para provar que nada de locomoção regrediu.

| Fase | Entrega | Portão |
|---|---|---|
| 6 | Pesquisa Q7–Q11 registrada com fontes | `docs/decisions.md` tem 5 entradas novas, cada uma com URL e data |
| 7 | `tools/` converte os assets do carro em `assets/generic_car.glb` | Comando reprodutível documentado + teste que abre o GLB e afirma: 4 nós de roda nomeados, bbox ≈ 4,5 × 1,7 × 2,2 m, base em `y ≈ 0`, frente em **+Z** |
| 8 | Carro estático na cena, texturizado, com o personagem andando ao redor | Screenshot via `--screenshot` + suíte verde |
| 9 | Modelo de condução puro (`vehicle/`), ainda sem personagem | Testes puros: acelera e satura na velocidade máxima, curva com raio coerente com o entre-eixos, ré, esterço saturado, e `dt` variável não muda o resultado de forma grosseira |
| 10 | Máquina de estados de posse, pura | Testes puros das transições, incluindo as travas: entrar fora do raio não muda o estado; sair com o carro em movimento não muda o estado; `ENTERING`/`EXITING` duram exatamente a duração do clipe |
| 11 | Integração na casca: entrar, dirigir, sair, com câmera e animação | Rodar `uv run python -m gta_base`: o ciclo completo funciona; screenshot com o personagem sentado no carro versionado em `docs/evidence/` |

## 8. Definition of Done

Os comandos de `prompt.md` §8 (pytest, cobertura ≥ 80% do núcleo, ruff check,
ruff format, mypy strict, execução do módulo) valem sem alteração — o núcleo
puro passa a incluir `vehicle/`. Além deles:

- O comando de conversão do carro está em `docs/pipeline-assets.md` e roda do
  zero.
- Os testes de locomoção a pé passam **sem terem sido editados** (`git diff`
  sobre `tests/` não mostra alteração nos arquivos de walk/run/idle).

Se algum item falhar: corrigir. Não reportar "pronto com ressalvas" — reportar o
que quebrou e parar.

## 9. Limites

✅ **SEMPRE**
- Reler o arquivo-fonte imediatamente antes de gerar qualquer artefato derivado.
- Registrar decisão técnica com fonte e data em `docs/decisions.md`.
- Declarar explicitamente ferramenta indisponível, teste falhando ou etapa pulada.

⚠️ **PERGUNTAR ANTES**
- Adicionar qualquer dependência (em especial engine de física — ver D6).
- Alterar `WALK_SPEED`/`RUN_SPEED`, `rootmotion.py` ou qualquer comportamento a pé.
- Trocar qualquer decisão D1–D8.
- Regerar `assets/ryan_gomes.glb`.

🚫 **NUNCA**
- Carregar `.obj`, `.fbx` ou `.mtl` em runtime (D3/D5).
- Commitar GLB gerado sem o script que o gera.
- Escrever código de condução antes do portão da fase 7 estar verde.
- Reportar etapa concluída sem ter rodado os comandos da §8.

## 10. Fontes

Verificadas em 2026-07-23.

**Fatos dos assets (§2)** — inspeção direta: parser de OBJ com bounding box por
objeto e union-find sobre as faces de `Wheel.001`; `strings`/assinaturas binárias
sobre `Car.fbx`; `gta_base.assets.loader` sobre `assets/ryan_gomes.glb`. Fonte
primária, não claim de terceiro.

**Técnica de entrada/saída e posse (D7, Q7)**
- [Motion Warping / Pose Warping — documentação oficial da Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/pose-warping-in-unreal-engine):
  ajuste dinâmico do root motion para alinhar a animação a um alvo nomeado.
- [Vehicle Animation for Games — MoCap Online (2026-03-17)](https://mocaponline.com/blogs/mocap-news/vehicle-animation-games-guide):
  os quatro tempos da entrada, anexar o personagem ao socket do banco, desligar
  a colisão, tocar o loop sentado, desanexar na saída; recomenda entrada/saída
  **in-place** com o código posicionando o personagem.

**Modelo de condução (D6, Q8)**
- [Kinematic Bicycle Model — *Algorithms for Automated Driving*](https://thomasfermi.github.io/Algorithms-for-Automated-Driving/Control/BicycleModel.html):
  formulação com ângulo de deriva nulo e centro instantâneo de rotação.
- Polack, Altché, d'Andréa-Novel & de La Fortelle, *The kinematic bicycle model:
  a consistent model for planning feasible trajectories for autonomous
  vehicles?* ([ResearchGate 318810853](https://www.researchgate.net/publication/318810853)):
  limites de validade — o modelo cinemático diverge do dinâmico quando a
  aceleração lateral passa de ~0,5 µg.
- [SergeyMakeev/ArcadeCarPhysics](https://github.com/SergeyMakeev/ArcadeCarPhysics):
  alternativa raycast + molas, com bibliografia de referência do gênero.

**Estrutura deste documento**
- *Spec-Driven Development: From Code to Contract in the Age of AI Coding
  Assistants*, [arXiv:2602.00180](https://arxiv.org/abs/2602.00180) — a spec
  como fonte de verdade e "super-prompt" modularizado por fase.
- *Spec Kit Agents: Context-Grounded Agentic Workflows*,
  [arXiv:2604.05278](https://arxiv.org/abs/2604.05278) — *context blindness*:
  artefatos internamente coerentes mas incompatíveis com o repositório real
  (APIs e caminhos inexistentes). Daí os checkpoints de aterramento e validação
  em cada fronteira de fase (§7).
- *Curse of Instructions: LLMs Cannot Follow Multiple Instructions at Once*
  (ManyIFEval), [OpenReview R6q67CDBCH](https://openreview.net/forum?id=R6q67CDBCH)
  — a taxa de sucesso em *todas* as instruções cai como a taxa individual
  elevada ao número de instruções. Daí a §0.2 e o escopo por fase.
- *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding
  Agents?*, Gloaguen et al., ICLR 2026 Workshop
  ([arXiv:2602.11988](https://arxiv.org/abs/2602.11988)) — requisitos
  desnecessários em arquivos de contexto **pioram** a taxa de sucesso e custam
  mais de 20% a mais de inferência; contexto escrito por humano deve conter
  apenas o mínimo. Daí a §0.1: este documento não repete `prompt.md`,
  `CLAUDE.md` nem `README.md`.
  Contraponto registrado: *On the Impact of AGENTS.md Files on the Efficiency of
  AI Coding Agents* ([arXiv:2601.20404](https://arxiv.org/abs/2601.20404))
  mede runtime mediano 28,6% menor e 16,6% menos tokens de saída com
  `AGENTS.md` presente. As duas evidências convergem na mesma prática: contexto
  **enxuto e específico** ajuda; requisito supérfluo atrapalha.

# Arma na mão e tiro — Colt 1911

## 0. Como ler este documento

Esta é a **spec** da etapa. O prompt é descartável; os artefatos duram
(`docs/decisions.md`, `docs/pipeline-assets.md`, `README.md`, testes, evidências).

Quatro regras de leitura, nesta ordem:

1. **Não reescreva o que o repositório já diz.** Convenções de código, paradigma
   funcional, layout de diretórios, toolchain e Definition of Done já estão em
   `prompt.md` (§6, §8), `CLAUDE.md` e `README.md`. Aqui só está o que é **novo
   ou não derivável** do repositório.
2. **Uma fase por vez.** As restrições da §7 são locais a cada fase. Não carregue
   as restrições de todas as fases ao mesmo tempo — a taxa de aderência a cada
   regra cai à medida que o número de regras simultâneas cresce (ManyIFEval, §10).
3. **Toda fase tem estado terminal nomeado.** `DONE`, `BLOCKED` ou `DEGRADED`
   (§7.1). Terminar significa declarar qual dos três — não "acho que ficou bom".
4. **Conclusão se prova no workspace, não na mensagem final.** O que vale é o
   comando que roda e o arquivo que existe (§8).

## 1. Intenção

O personagem `ryan gomes`, que hoje anda, corre, entra num carro e dirige, passa
a **carregar uma Colt 1911 na mão e disparar**. A arma vem de
`arma/psx-old-colt-1911/` (fornecida, não versionada como binário derivado).

Critério de sucesso comportamental e observável em tela: apertar uma tecla → a
pistola aparece **na mão direita** e acompanha a animação sem deslizar; apertar
outra → o personagem executa o gesto de disparo e o tiro é resolvido no núcleo
puro, com evidência visível em tela; apertar a primeira de novo → a arma é
guardada e o personagem volta a andar desarmado.

Continua **não** sendo o jogo. É mais uma camada da mesma fundação.

## 2. Fatos verificados do repositório

Auditados por inspeção direta em 2026-07-23 — parser de GLB próprio sobre os
binários, `bpy 4.5.4` sobre os FBX, e execução da suíte. Fonte primária, não
claim de terceiro. Reconfirme qualquer linha antes de escrever código que
dependa dela.

### 2.1 O asset da arma

| Caminho | Conteúdo | Observação crítica |
|---|---|---|
| `arma/psx-old-colt-1911/source/PSX_Old_Colt1911.glb` | 127.132 B; **1 nó** `SM_Colt1911`, 1 malha `Cube.097`, **518 vértices / 316 triângulos** | Sem skin, sem animação, sem `TANGENT`. Atributos: `POSITION`, `NORMAL`, `TEXCOORD_0` |
| — material | `M_Colt1911`: `metallicFactor` 0, `roughnessFactor` 0.5, `doubleSided` | Compatível com o shader estático atual, que não tem PBR |
| — textura | PNG **256×256 embutido** no GLB; sampler `magFilter` = `NEAREST` (9728) | A estética PSX do asset já casa com o `NEAREST` do personagem |
| `arma/psx-old-colt-1911/textures/T_Old_Colt1911_0.png` | 94.850 B | **Não é byte-idêntico** ao PNG embutido (107.255 B). Cópia externa redundante — ignorar, como se fez com `carro/generic-car/textures/` |

Geometria medida no espaço local do GLB (metros, mesma escala do personagem):

- Bounding box **0,0335 (X) × 0,2332 (Y) × 0,3702 (Z)**;
  `min = (-0,0168, -0,1726, -0,1724)`, `max = (+0,0168, +0,0606, +0,1978)`.
- **A origem cai dentro da malha**, não no cabo: não existe ponto de pega pronto.
- **A boca aponta para +Z.** Medido por distribuição de vértices: a faixa
  `z ∈ [+0,10, +0,20)` tem 151 vértices confinados a `y ∈ [-0,011, +0,061]`,
  sem massa baixa — é cano/ferrolho. A faixa `z ∈ [-0,18, 0,00)` desce até
  `y = -0,173` — é o **cabo**, atrás e abaixo.
- **O modelo está ~1,7× maior que uma 1911 real.** Uma Government mede
  216–219 mm de comprimento e 133–137 mm de altura (§10); o modelo mede
  370 × 233 mm. As duas razões batem (216/370 = 0,584; 135/233 = 0,579), então é
  **escala uniforme**, não deformação: fator ≈ **0,58**.

### 2.2 O que falta no personagem — o fato de maior risco desta etapa

**`assets/ryan_gomes.glb` não tem nenhum clipe de mira, tiro ou recarga.** Os 10
clipes gravados são: `driving`, `entering_car`, `exiting_car`, `jumping`,
`kicking`, `neutral_idle`, `punching`, `running`, `twist_dance`, `walking`.

Existe `drive-download-.../cop/Shooting.fbx` (433.888 B), **mas é de outro
esqueleto**. Medido com `bpy 4.5.4`:

| | `ryan gomes` (base do GLB) | `cop/Shooting.fbx` |
|---|---|---|
| Ossos | 39 juntas, raiz `rig` | 43 ossos, armature `metarig` |
| Nomenclatura | `hand_right`, `pelvis`, `upper_arm_left`, `shin.L`, `f_middle.01.R` | `RightHand`, `hips`, `LeftArm`, `RightKnee`, `RightMiddleFinger1` (derivada de Mixamo) |
| Ação | — | `metarig\|mixamo.com\|Layer0`, frames 1–36 @ 30 fps ≈ **1,17 s** |

`tools/convert_assets.py` empilha a action importada **sobre o armature base, por
nome de osso**. Com nomes e contagem diferentes, **importar `Shooting.fbx` no
pipeline atual não funciona**: exige retarget explícito (mapeamento 43→39 +
correção de pose de descanso). Este é o coração da questão Q12.

### 2.3 O que o repositório já resolve (e que esta etapa não pode quebrar)

- `animation/pose.py::global_transforms` já devolve a **matriz de mundo de cada
  nó**. O socket da mão é o nó chamado `hand_right` — buscar **por nome** em
  `CharacterData.nodes` (`NodeData.name` existe); não fixar o índice.
- `render/shaders.py` já tem `STATIC_VERTEX`/`STATIC_FRAGMENT` (cor base +
  textura opcional) e `SceneRenderer` já desenha malha estática — mas o caminho
  é `_CarDraw`, e o construtor recebe `car: CarData | None`. Desenhar a arma
  exige generalizar ou duplicar esse caminho: é a Q16.
- `core/possession.py` é a máquina de modos `ON_FOOT/ENTERING/DRIVING/EXITING`,
  pura e testada. Estar armado **não** é um modo dela (ver D11).
- `input/intent.py` conhece 5 teclas (`W A S D shift`) e `MoveIntent` não tem
  campo de ação. Sacar/atirar exigem estender `Key` e a intenção.
- `animation/blend.py::blend_poses` funde **poses inteiras**, nó a nó. Não
  existe máscara por sub-árvore de ossos — uma camada aditiva só de tronco/braço
  é código novo, não configuração (entra no custo da Q12).
- **Baseline medido hoje: 96 testes passando, `ruff check` limpo.** Qualquer
  número diferente ao final é regressão e precisa ser explicado.

## 3. Decisões técnicas fechadas

Não gastar pesquisa reabrindo-as. D1–D8 (pygame-ce, ModernGL, conversão offline,
uv/Python 3.13, GLB único, sem engine de física, máquina de posse explícita)
continuam valendo integralmente.

**D9 — A arma entra pelo mesmo pipeline offline dos outros assets.**
`tools/convert_gun.py` produz **um GLB versionado** (`assets/colt1911.glb`) via
`bpy 4.5.4`, com a mesma invocação documentada em `docs/pipeline-assets.md`.
Correções aplicadas **uma única vez na conversão** (regra da Q3/D5):
escala uniforme para tamanho real, eixos na convenção do projeto (frente/boca
**+Z**), e **origem transladada para o ponto de pega no cabo**. O runtime carrega
só GLB e não corrige nada.

**D10 — Nenhuma dependência nova.** Sem engine de física, sem biblioteca de
colisão, sem áudio. O tiro é geometria de raio resolvida em função pura, coerente
com o núcleo existente. Que geometria exatamente é a Q14; o veto à dependência
não é.

**D11 — Estar armado é um eixo ortogonal à posse, não um modo novo.**
Adicionar `ARMED`/`AIMING` a `PlayerMode` multiplicaria a máquina já testada
(4 modos × 2 estados = 8 transições novas). O estado de arma vive em sua própria
`@dataclass(frozen=True, slots=True)` no núcleo, e a casca compõe os dois.
Atirar dirigindo está **fora de escopo** (§5) — em `DRIVING`, a arma é guardada.

**D12 — A arma é anexada por socket derivado de `hand_right`.** O transform final
da arma é `global(hand_right) @ SOCKET`, com `SOCKET` uma constante de
`config.py` (translação + rotação relativas ao osso), medida e comentada com a
sua origem — nunca chutada no meio do código. É o padrão da indústria: ponto de
anexo filho do osso da mão, com offset relativo (§10).

**D13 — Sem alvos, sem dano, sem IA.** O sucesso desta etapa é a arma na mão com
o transform correto, o gesto de disparo e o tiro resolvido e observável. Nada
recebe o tiro.

## 4. Pesquisa obrigatória — apenas questões abertas

Numeração continua de onde `docs/decisions.md` parou (Q1–Q11 registradas). Cada
questão fecha com **2 fontes independentes convergentes ou 1 fonte oficial**,
registrada com URL e data. **Máximo 3 ciclos de busca por questão**: se não
fechar, registrar como não resolvida, escolher a opção mais simples e declarar a
fase `DEGRADED` — não travar.

- **Q12 — De onde vem a animação de tiro. É a questão de maior risco.** O GLB não
  tem clipe (§2.2). Quatro famílias, em ordem crescente de custo:
  (a) **sem gesto** — a arma só aparece na mão, a locomoção segue igual;
  (b) **reaproveitar `punching`** como gesto substituto de disparo;
  (c) **camada aditiva/procedural** — rotacionar `chest`/`shoulder_right`/
  `upper_arm_right` por código sobre a pose de locomoção, o que exige máscara por
  sub-árvore que hoje não existe (§2.3);
  (d) **retarget de `cop/Shooting.fbx`** no Blender, mapeando 43→39 ossos e
  corrigindo pose de descanso, dentro de `tools/`.
  Decidir qual, com o custo declarado. Se (d), o mapeamento vai versionado como
  dado explícito, não espalhado em `if`s.
- **Q13 — Como se mira.** A `OrbitCamera` já dá o yaw. O tiro sai na direção da
  câmera, na direção do corpo, ou existe um modo de mira que aproxima a câmera e
  alinha o corpo ao yaw? Decidir também se há retícula. Interação obrigatória:
  o personagem não pode passar a girar de um jeito que quebre os testes de
  locomoção.
- **Q14 — Como o tiro é resolvido e como se vê que aconteceu.** Hitscan (raio
  instantâneo contra o plano `y = 0`) vs. projétil integrado por `dt`. Como não
  há alvos (D13), definir **o artefato observável**: marca no chão, segmento de
  reta desenhado por N frames, ou outro. Sem artefato observável não há portão
  para a fase 17.
- **Q15 — Como medir o offset do socket sem editor 3D.** Procedimento
  reprodutível para obter `SOCKET` (D12): derivar do bbox da mão em pose de
  descanso, iterar por screenshot, ou calcular a partir dos vértices com maior
  peso em `hand_right`. O que for escolhido tem que caber num comando e num
  comentário em `config.py`.
- **Q16 — Renderização da segunda malha estática.** Generalizar o caminho
  `_CarDraw` para "malha estática com model matrix arbitrária" ou duplicar para a
  arma. Custo × dívida técnica; é a questão de menor risco e não deve consumir
  três ciclos.

## 5. Escopo

**Dentro:**
- Conversão reprodutível de `PSX_Old_Colt1911.glb` para `assets/colt1911.glb`
  em tamanho real, com origem no cabo e boca em +Z.
- Arma renderizada, texturizada, presa à mão direita e acompanhando a animação.
- Sacar / guardar, com o estado de arma no núcleo puro.
- Gesto de disparo (o que a Q12 fechar) e resolução do tiro em função pura.
- Cadência: um intervalo mínimo entre disparos, puro e testável.
- Evidência visual do disparo, conforme a Q14.

**Fora (não implementar, mesmo que pareça fácil):**
- Alvos, dano, vida, IA, personagem `cop`, ragdoll.
- Munição, recarga, coldre visível, troca de arma, segunda arma.
- Muzzle flash, partículas, fumaça, som, HUD, contador de balas.
- Atirar dirigindo, atirar em movimento se a Q12 não cobrir, cobertura, agachar.
- Colisão de qualquer natureza (o raio contra o plano `y = 0` não é colisão).
- Qualquer alteração em como o personagem anda, corre, entra, dirige ou sai. Os
  testes dessas áreas continuam verdes **sem edição**.

## 6. Convenções

Valem as de `prompt.md` §6 e `CLAUDE.md`, sem exceção e sem repetição aqui.
Três pontos específicos desta etapa:

- Novo domínio `weapon/` (estado de arma, cadência, geometria do tiro),
  espelhado em `tests/weapon/`. Não sobrecarregar `core/possession.py` nem
  `core/state.py`.
- Todo estado novo em `@dataclass(frozen=True, slots=True)`, atualizado por
  função pura `(estado, intenção, dt) -> estado`. Nada de `self`, relógio ou
  teclado no núcleo.
- Constantes novas (socket da mão, escala aplicada, cadência, alcance, offset da
  boca) vão para `config.py`, cada uma com o valor medido ou a fonte no
  comentário — como já foi feito com `WALK_SPEED` e `CAR_WHEELBASE`.

## 7. Plano de execução com portões

Cada fase termina num portão **verificável por comando**. Não avançar com portão
vermelho. Antes de cada fase: reler os arquivos-fonte de que ela depende
(checkpoint pré-write do `anti-hallucination-file-ops`) e confirmar que os
caminhos citados existem. Depois de cada fase: rodar o portão **e** a suíte
completa, para provar que nada regrediu.

| Fase | Entrega | Portão |
|---|---|---|
| 12 | Pesquisa Q12–Q16 registrada com fontes | `docs/decisions.md` tem 5 entradas novas, cada uma com URL e data |
| 13 | `tools/convert_gun.py` → `assets/colt1911.glb` | Comando reprodutível em `docs/pipeline-assets.md` + teste que abre o GLB e afirma: 1 nó nomeado, comprimento **0,216 m ± 5%**, altura **0,135 m ± 5%**, boca em **+Z**, origem dentro da região do cabo, textura embutida |
| 14 | Arma estática na cena, texturizada | `--screenshot` mostra a arma no cenário + suíte verde |
| 15 | Arma na mão, seguindo a animação | Teste puro: para uma pose conhecida, o transform da arma é `global(hand_right) @ SOCKET`, com tolerância declarada; screenshot com a arma na mão em `neutral_idle` |
| 16 | Núcleo puro de arma e tiro (`weapon/`) | Testes puros: sacar/guardar alterna o estado; disparo negado quando desarmado; cadência satura (dois disparos no mesmo frame ⇒ um só); o raio parte da boca na direção esperada; `dt` variável não muda o resultado de forma grosseira |
| 17 | Integração na casca: sacar, mirar, atirar | `uv run python -m gta_base` executa o ciclo completo; screenshot com a arma na mão e o artefato de disparo da Q14 versionado em `docs/evidence/` |

### 7.1 Estados terminais

Toda fase termina declarando **exatamente um**:

- **`DONE`** — portão verde e suíte completa verde.
- **`BLOCKED`** — o portão continua vermelho após **duas** tentativas de
  correção. Parar, reportar o comando, a saída e a hipótese. Não seguir para a
  fase seguinte, não desativar teste, não afrouxar tolerância para passar.
- **`DEGRADED`** — só onde a §4 permite: questão que não fechou em 3 ciclos, com
  a opção mais simples escolhida e registrada. A entrega vale, a dívida fica
  escrita em `docs/decisions.md`.

Regra de parada global: qualquer edição em `tests/` de locomoção, direção ou
posse encerra a execução em `BLOCKED` — esses testes são o oráculo, não a
variável de ajuste.

## 8. Definition of Done

Os comandos de `prompt.md` §8 (pytest, cobertura ≥ 80% do núcleo, `ruff check`,
`ruff format`, `mypy --strict`, execução do módulo) valem sem alteração — o
núcleo puro passa a incluir `weapon/`. Além deles:

- O comando de conversão da arma está em `docs/pipeline-assets.md` e roda do zero.
- `git diff` sobre `tests/` **não** mostra alteração nos testes de locomoção,
  veículo ou posse.
- A contagem de testes é **≥ 96** e nenhum foi removido ou marcado `skip`.

**Pacote de evidências** (entregue junto, não depois):

1. Arquivos alterados/criados, um por linha.
2. Comandos executados e a saída real de cada um — inclusive as que falharam
   antes de serem corrigidas.
3. Limitações conhecidas e riscos residuais, nomeados.
4. Estado terminal de cada fase da §7.

Este pacote é pedido com o olho aberto: em estudo controlado, contratos de
delegação com pacote de evidências **melhoraram a revisabilidade** (+0,83 numa
escala de 5, p < 0,0001) **sem melhorar a corretude**, custando ~13% mais tokens
e ~38% mais tempo (§10). Ele existe para tornar o trabalho auditável, não para
substituir os portões da §7 — e itens como "limitações conhecidas" e "riscos
residuais" só aparecem quando explicitamente exigidos.

Se algum item falhar: corrigir. Não reportar "pronto com ressalvas" — reportar o
que quebrou e parar.

## 9. Limites

✅ **SEMPRE**
- Reler o arquivo-fonte imediatamente antes de gerar qualquer artefato derivado.
- Registrar decisão técnica com fonte e data em `docs/decisions.md`.
- Declarar explicitamente ferramenta indisponível, teste falhando ou etapa pulada.
- Buscar o nó da mão **por nome**, nunca por índice fixo.

⚠️ **PERGUNTAR ANTES**
- Adicionar qualquer dependência (ver D10).
- Alterar `rootmotion.py`, `blend.py`, `possession.py`, `WALK_SPEED`/`RUN_SPEED`
  ou qualquer comportamento já entregue.
- Trocar qualquer decisão D1–D13.
- Regerar `assets/ryan_gomes.glb` ou `assets/generic_car.glb`.

🚫 **NUNCA**
- Carregar `.fbx` ou `.png` solto da pasta `arma/` em runtime (D3/D9): runtime lê
  só `assets/colt1911.glb`.
- Commitar GLB gerado sem o script que o gera.
- Corrigir escala ou eixo da arma em runtime — isso é da conversão (D9).
- Escrever código de tiro antes do portão da fase 15 estar verde.
- Reportar etapa concluída sem ter rodado os comandos da §8.

## 10. Fontes

Verificadas em 2026-07-23.

**Fatos dos assets (§2)** — inspeção direta: parser de GLB próprio sobre
`PSX_Old_Colt1911.glb` e `ryan_gomes.glb` (nós, malhas, materiais, acessores,
bounding box e distribuição de vértices); `bpy 4.5.4` importando
`cop/Shooting.fbx` para listar ossos e a action; `uv run pytest -q` e
`uv run ruff check` para o baseline. Fonte primária.

**Dimensões reais da 1911 (§2.1)**
- [M1911 pistol — Wikipedia](https://en.wikipedia.org/wiki/M1911_pistol):
  comprimento 8,5 in (216 mm).
- [Colt M1911 — Wikipedia (de)](https://de.wikipedia.org/wiki/Colt_M1911):
  comprimento total 219 mm, altura total 137 mm.
- [M1911 Pistol — Specifications (LiquiSearch)](https://www.liquisearch.com/m1911_pistol/specifications):
  comprimento 8,25 in (210 mm), altura 5,25 in (133 mm).
  As três convergem na faixa 210–219 × 133–137 mm, o que basta para o fator 0,58.

**Anexo por socket (D12) e resolução do tiro (Q14)** — pontos de partida
- [Skeletal Mesh Sockets — documentação oficial da Epic](https://dev.epicgames.com/documentation/unreal-engine/skeletal-mesh-sockets-in-unreal-engine):
  ponto de anexo dedicado, filho do osso, com transform relativo — em vez de
  estimar o offset por operação matemática solta.
- [Hitscan vs. Projectile — Epic Developer Community](https://dev.epicgames.com/community/learning/tutorials/mXPM/hitscan-vs-projectile-explanation-and-implementation):
  os dois modelos de disparo e quando cada um cabe.

**Estrutura deste documento**
- *Spec-Driven Development: From Code to Contract in the Age of AI Coding
  Assistants*, [arXiv:2602.00180](https://arxiv.org/abs/2602.00180) — a spec
  como fonte de verdade, modularizada por fase.
- *Spec Kit Agents: Context-Grounded Agentic Workflows*,
  [arXiv:2604.05278](https://arxiv.org/abs/2604.05278) — *context blindness*:
  artefatos internamente coerentes mas incompatíveis com o repositório real
  (APIs e caminhos inexistentes). Daí a §2 medida e os checkpoints por fase.
- *Curse of Instructions* (ManyIFEval),
  [OpenReview R6q67CDBCH](https://openreview.net/forum?id=R6q67CDBCH) — a taxa de
  sucesso em *todas* as instruções cai como a taxa individual elevada ao número
  de instruções. Daí a §0.2 e o escopo por fase.
- *Evaluating AGENTS.md*, Gloaguen et al.
  ([arXiv:2602.11988](https://arxiv.org/abs/2602.11988)) — arquivos de contexto
  **não melhoram** a taxa de sucesso em geral e aumentam o custo de inferência em
  mais de 20%; as *instruções* são bem seguidas, mas *visões gerais do
  repositório* não ajudam. Daí a §0.1: este documento não repete `prompt.md` nem
  `CLAUDE.md`, e a §2 traz medição, não panorama.
  Contraponto: [arXiv:2601.20404](https://arxiv.org/abs/2601.20404) mede runtime
  mediano 28,6% menor e 16,6% menos tokens de saída com `AGENTS.md` presente.
  Convergem na mesma prática: contexto **enxuto e específico** ajuda; requisito
  supérfluo atrapalha.
- *Configuration Smells in AGENTS.md Files*,
  [arXiv:2606.15828](https://arxiv.org/abs/2606.15828) — em 100 repositórios
  populares, *Lint Leakage* aparece em 62% dos arquivos, *Context Bloat* em 42% e
  *Skill Leakage* em 35%, e esses três co-ocorrem. Daí não repetir aqui o que já
  está em `prompt.md` §6/§8 e `CLAUDE.md`.
- *Context Rot in AI-Assisted Software Development*,
  [arXiv:2606.09090](https://arxiv.org/abs/2606.09090) — contexto persistente
  envelhece: um verificador de consistência aplicado a 356 repositórios encontrou
  referências obsoletas a elementos de código em 23% deles. Daí a instrução, na
  abertura da §2, de reconfirmar cada linha antes de codificar contra ela.
- *ContextCov: Deriving and Enforcing Executable Constraints from Agent
  Instruction Files*, [arXiv:2603.00822](https://arxiv.org/abs/2603.00822) —
  instrução em linguagem natural é texto passivo, e agentes a violam por
  saturação de contexto; compilar a restrição em checagem executável leva a
  compliance de 88,3% contra 67,0% de prompt puro e 50,3% de auto-reflexão. Daí
  cada fase da §7 terminar num **comando**, não numa promessa.
- *Stop Hand-Holding Your Coding Agent: Engineering the Loops that Replace
  Step-by-Step Prompting*, [arXiv:2607.00038](https://arxiv.org/abs/2607.00038) —
  a unidade de trabalho é o *loop specification*: gatilho, objetivo, **passo de
  verificação**, **regra de parada** e memória; num corpus de 50 loops reais, 74%
  nomeiam seus estados terminais. Daí a §7.1 e a regra de parada global.
- *Software Delegation Contracts: Measuring Reviewability in AI Coding-Agent
  Work*, [arXiv:2606.17099](https://arxiv.org/abs/2606.17099) — contrato explícito
  com pacote de evidências melhora revisabilidade (+0,83/5, p < 0,0001,
  Cliff's δ = 0,66) **mas não a corretude**, ao custo de +13% tokens e +38% tempo;
  listas de arquivos alterados, limitações e riscos residuais só aparecem quando
  exigidos. Daí a §8 e a ressalva honesta que a acompanha.
- *Coding-agents can replicate scientific machine learning papers*,
  [arXiv:2607.02134](https://arxiv.org/abs/2607.02134) — a conclusão passa a
  depender de evidência no workspace e de checagens de validação, não da mensagem
  final do agente. Daí a §0.4 e os portões por comando.
- *When the Specification Emerges* (SLUMP),
  [arXiv:2603.17104](https://arxiv.org/abs/2603.17104) — especificação revelada aos
  poucos na conversa degrada a fidelidade da implementação frente à spec dada de
  uma vez; uma camada externa de estado do projeto recupera ~90% da perda. Daí
  esta spec vir inteira antes da primeira linha de código, com `decisions.md`
  como estado externo.
- *Beyond Resolution Rates: Behavioral Drivers of Coding Agent Success and
  Failure*, [arXiv:2604.02547](https://arxiv.org/abs/2604.02547) — agentes que
  **reúnem contexto antes de editar** e **investem em validação** acertam mais;
  o comprimento da trajetória é confundidor, não causa. Daí §2 antes de §7.
- *Context-Augmented Code Generation*,
  [arXiv:2605.08112](https://arxiv.org/abs/2605.08112) — o agente cumpre ~100% das
  decisões visíveis no código e **0–33% das que exigem contexto de produto**. Daí
  a §3 registrar explicitamente o que não é derivável do repositório.
- *Handoff Debt*, [arXiv:2606.02875](https://arxiv.org/abs/2606.02875) — notas
  estruturadas na passagem de bastão reduzem eventos do agente em 20–59% e tokens
  de prompt em 42–63% frente a receber só o repositório. Daí `docs/decisions.md`
  e o pacote de evidências serem entregáveis, não cortesia.

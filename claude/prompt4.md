# Sistema de polícia — perseguição, tiroteio e nível de procurado

## 0. Como ler este documento

Esta é a **spec** da etapa. O prompt é descartável; os artefatos duram
(`docs/decisions.md`, `docs/pipeline-assets.md`, `README.md`, testes).

Quatro regras de leitura, nesta ordem:

1. **Precedência de fontes.** Onde houver conflito, vale:
   `CLAUDE.md` > este documento > `prompt.md` / `README.md` > qualquer outra coisa.
   Modelos resolvem conflitos entre prompt, documentação de projeto e system
   prompt de forma **inconsistente e não declarada** (OctoBench, §12) — por isso
   a ordem está escrita, não implícita.
2. **Não reescreva o que o repositório já diz.** Convenções de código, paradigma
   funcional, layout de diretórios, toolchain e Definition of Done estão em
   `prompt.md` (§6, §8), `CLAUDE.md` e `README.md`. Aqui só está o que é **novo
   ou não derivável** do repositório. Restrição auto-evidente não é neutra: ela
   **piora** a resolução da tarefa (Qi et al., §12).
3. **Uma fase por vez, no máximo 6 restrições ativas.** A §9 dá a cada fase um
   bloco fechado de restrições. Não carregue as restrições de todas as fases ao
   mesmo tempo: a aderência simultânea decai exponencialmente com o número de
   restrições e quebra além de 5–6 (CSE; ManyIFEval, §12).
4. **Um contexto por fase.** Ao terminar uma fase, registre o resultado em
   `docs/decisions.md` e recomece a próxima relendo os arquivos-fonte. A
   aderência a instruções decai com o comprimento da interação (OctoBench,
   Finding 6; *context rot*, §12); o registro é o que permite retomar sem o
   histórico.

## 1. Intenção

O personagem `ryan gomes` — que hoje anda, corre, entra num carro, dirige e sai —
passa a ser **caçado pela polícia depois do primeiro tiro**. Os policiais vêm de
`drive-download-20260723T220246Z-1-001/cop/`.

Critério de sucesso, observável em tela e sem HUD gráfico:

> O jogador dispara → policiais aparecem, correm até ele e atiram → cada policial
> atingido cai (`dying` → `dead`) e é substituído por dois novos → o nível de
> procurado sobe a cada morte e aparece no título da janela → o número de
> policiais vivos cresce até o teto configurado.

Continua **não** sendo o jogo. É mais uma camada da mesma fundação.

## 2. Fatos verificados do repositório

Auditados por inspeção direta em 2026-07-23 (`bpy 4.5.4` sobre os cinco FBX;
parser de GLB sobre `assets/ryan_gomes.glb`; leitura dos módulos citados).
Reconfirme qualquer linha antes de escrever código que dependa dela.

### 2.1 Assets do policial

Os cinco arquivos estão em `drive-download-20260723T220246Z-1-001/cop/`.
**Cada um traz malha + skin + textura embutida**, não só a animação.

| Fato | Valor medido | Consequência |
|---|---|---|
| Esqueleto | armature `metarig`, **43 ossos**, raiz `hips` | Nomes `LeftArm`, `LeftElbow`, `RightHand`, … |
| Malha | `police`: **397 vértices, 782 triângulos**, 1 material `cop_mat` | 100 policiais = 78.200 triângulos — a GPU não é o gargalo |
| Textura | `police_tex_256.png`, **256×256**, embutida (packed) | Cabe no caminho de textura única já existente |
| Altura | ≈ **1,75 m** (bbox em pé) | Compatível com `EXPECTED_HEIGHT_RANGE` |

Clipes, a 30 fps, com o deslocamento medido na fcurve de `location` do objeto
armature (**o sinal e o eixo mudam na conversão para glTF — reconfirmar no GLB**):

| FBX | Frames | Duração | Deslocamento da raiz | Velocidade implícita |
|---|---|---|---|---|
| `Walking.fbx` | 32 | 1,033 s | 1,597 m | **1,546 m/s** |
| `Running.fbx` | 22 | 0,700 s | 2,927 m | **4,181 m/s** |
| `Shooting.fbx` | 36 | 1,167 s | ≈ 0 | — |
| `Dying.fbx` | 79 | 2,600 s | 0,08 / 0,13 / 0,17 m (resíduo) | — |
| `Dead.fbx` | 164 | 5,433 s | ≈ 0 | pose deitada, já no chão |

Três armadilhas reais, medidas e não deriváveis do código:

- **Não existe FBX de malha base sem animação.** `tools/convert_assets.py` exige
  `BASE_MESH_STEM` (`"ryan gomes"`) e levanta `FileNotFoundError` sem ele. Um dos
  cinco FBX tem de ser eleito doador da malha.
- **Cada FBX traz uma imagem duplicada** (`police_tex_256.png` e
  `police_tex_256.png.001`) **e uma `alpha_texture` com 0×0 pixels e sem dados**.
  `pack_images()` ignora imagem sem `has_data`; o export precisa lidar com isso.
- **Não há clipe de idle nem de aim.** O repertório é walking, running, shooting,
  dying, dead. Qualquer estado parado tem de ser resolvido com o que existe.

### 2.2 O rig do policial é incompatível com o do jogador

`assets/ryan_gomes.glb` tem skin `rig` com **39 juntas**, nomes no padrão
`hand_left`, `f_middle.01.L`, `thumb.02.L`. O policial tem **43 ossos** no padrão
`RightHand`, `RightThumb1`. **Não há clipe compartilhável entre os dois** e
retargeting está fora de escopo (§7). Cada um usa o seu próprio GLB.

### 2.3 O que o repositório já resolve — e a lacuna que esta etapa expõe

- `assets/loader.py::load_character` é genérico: lê malha + skin + clipes +
  textura de um GLB qualquer. Serve para o policial sem alteração de API.
- `core/possession.py` (`ON_FOOT → ENTERING → DRIVING → EXITING`) e
  `vehicle/` são funções puras sobre `@dataclass(frozen=True, slots=True)`.
  São o molde para a máquina de estados do policial.
- `animation/rootmotion.py` remove a progressão da raiz de **todos** os clipes
  (Q6). Para `walking`/`running` do policial isso é o comportamento desejado; a
  velocidade no mundo tem de casar com a cadência do clipe, como já foi feito com
  `WALK_SPEED`/`RUN_SPEED` (1,86 e 4,87 m/s — **valores do jogador, não do
  policial**; ver §2.1).
- **`render/renderer.py` desenha exatamente uma malha skinned.** Há um
  `_character_vao`, uma `_texture` e um uniform `u_joints` com `MAX_JOINTS = 100`
  mat4. Desenhar N policiais pelo caminho atual custa, por frame, N draw calls e
  N × 6.400 bytes de uniform (100 juntas × 64 B), mesmo com 43 juntas reais —
  **625 KiB por frame com 100 policiais**, além de N amostragens de pose em NumPy
  na CPU. Esta é a lacuna técnica central da etapa e é a questão `Q-RENDER-N`.

## 3. Pré-condição bloqueante

A regra 1 do usuário é *"ao dar o primeiro tiro"*. Hoje **não existe sistema de
tiro**: não há módulo de arma em `src/gta_base/`, `input/intent.py` não tem tecla
de disparo, e o GLB do jogador não tem clipe de mirar ou atirar.

**Antes da fase POL-1, verificar que o sistema de tiro do `prompt3.md` existe e
que um teste prova a emissão de um disparo.** Se não existir: parar, dizer isso
explicitamente e não improvisar um disparo temporário dentro desta etapa.

## 4. Regras do jogo

As três regras do usuário são a fonte de verdade. A leitura adotada está à
direita — a leitura está fixada aqui para não ser redecidida em cada fase.

| Regra do usuário | Leitura adotada |
|---|---|
| "Ao dar o primeiro tiro a polícia começa a aparecer" | O primeiro disparo do jogador arma a perseguição; ela **não desarma** nesta etapa |
| "A cada policial morto com apenas um tiro, dois policiais aparecem" | Um acerto mata (`COP_HITS_TO_KILL = 1`); cada morte gera **dois** novos |
| "…até ter 100 policiais" | Teto de **vivos simultâneos** (`COP_MAX_ALIVE = 100`) |
| "A cada policial morto uma nova estrela, de forma infinita" | `wanted = número de mortes`, inteiro **sem teto** |

Duas consequências aritméticas que valem registrar, porque contrariam a leitura
intuitiva de "dobrar":

- Morre 1, nascem 2 → o número de vivos cresce **+1 por morte**, não
  exponencialmente. O teto de 100 vivos é atingido por volta da 99ª morte.
- Logo `wanted` e o número de vivos andam praticamente juntos. Isso é coerente,
  não é bug, e **não deve ser "corrigido"** para uma curva mais agressiva sem
  perguntar.

Fora das regras do usuário e, portanto, **fora desta etapa**: dano ao jogador,
morte do jogador, prisão, e qualquer forma de perder a perseguição.

## 5. Decisões técnicas fechadas

D1–D8 continuam valendo integralmente. Não gastar pesquisa reabrindo-as.

**D9 — O policial entra pelo mesmo pipeline offline.** Um GLB versionado,
`assets/cop.glb`, gerado por `tools/` com `bpy 4.5.4`
(`uv run --no-project --python 3.11 --with bpy==4.5.4`, decisions.md Q5). Eixos e
escala corrigidos **uma única vez na conversão**; o runtime carrega só GLB. Os
cinco clipes saem nomeados `walking`, `running`, `shooting`, `dying`, `dead`.

**D10 — Sem engine de física, sem biblioteca de IA, sem ECS.** Nenhuma
dependência nova. Policiais andam num plano `y = 0`, com estado em
`@dataclass(frozen=True, slots=True)` e transições por função pura, como
`core/possession.py` já faz.

**D11 — Uma máquina de estados explícita por policial.**
`SPAWNING → CHASING → SHOOTING → DYING → DEAD`. `DYING` e `DEAD` têm duração fixa
(a do clipe). Um policial em `DEAD` não é removido da cena nem volta a agir.

**D12 — O nível de procurado é estado do mundo, não HUD.** Vive numa dataclass
pura e é exibido no **título da janela** (`gta-base — ★ 7`). HUD gráfico, ícones e
overlay 2D estão fora (§7).

**D13 — Aleatoriedade é injetada, nunca global.** Posição de spawn e cadência de
tiro recebem uma semente explícita como argumento. Nada de `random` de módulo,
para que todo teste seja determinístico.

## 6. Pesquisa obrigatória — apenas questões abertas

Registrar cada uma em `docs/decisions.md` **continuando a numeração a partir da
última entrada existente no arquivo**, com URL e data. Cada questão fecha com
**2 fontes independentes convergentes ou 1 fonte oficial**. Máximo 3 ciclos de
busca por questão: se não fechar, registrar como não resolvida, escolher a opção
mais simples e seguir — não travar.

- **`Q-RENDER-N` — Desenhar N personagens skinned. É a questão de maior risco.**
  O renderizador atual faz uma malha skinned com um array de uniforms de 100 mat4
  (§2.3). Comparar, para GL 3.3: uniform array por draw, **UBO**, *texture-based
  skinning palette*, e instancing. Determinar o limite real de componentes de
  uniform da versão-alvo e onde está o teto prático de policiais simultâneos
  nesta máquina. Considerar também o custo de **CPU**: amostrar N poses por frame
  em NumPy pode ser o gargalo antes da GPU — avaliar compartilhar a mesma pose
  entre policiais no mesmo clipe e na mesma fase (*animation LOD* / pose pooling).
- **`Q-CONV` — Conversão dos cinco FBX num GLB.** Qual FBX doa a malha; como
  tratar a `alpha_texture` sem dados e a imagem duplicada (§2.1); se os 43 ossos e
  seus nomes sobrevivem ao export com `export_animation_mode="NLA_TRACKS"`. Ponto
  de partida: `tools/convert_assets.py` e a documentação do exportador glTF do
  Blender.
- **`Q-IA` — Comportamento do policial sem engine de física.** Perseguir,
  parar a uma distância de tiro, atirar, reposicionar. Qual o mínimo puro e
  testável: *steering behaviors* (seek + separation para não empilharem no mesmo
  ponto) ou máquina de estados com alvo fixo por intervalo. Fixar velocidades
  a partir da cadência medida dos clipes (§2.1), não a partir das do jogador.
- **`Q-TIRO` — Resolução do disparo sem colisor.** *Hitscan* (raio × cápsula
  analítica) vs. projétil integrado por passo. O que o núcleo puro consegue
  decidir com uma função `(origem, direção, alvos) -> acerto` e qual a
  tolerância aceitável. Vale para os dois lados: o tiro do jogador que mata e o
  tiro do policial que hoje não causa dano (§4).
- **`Q-SPAWN` — Onde e quando aparecem.** Distância mínima e máxima do jogador,
  regra para não nascer dentro do campo de visão, e reaproveitamento de
  instâncias (*pool*) em vez de alocar 100 objetos. Cadência: instantânea na
  morte ou com atraso.
- **`Q-WANTED` — Escalada e ritmo.** Como a literatura de design de jogos trata
  escalada de dificuldade sem teto, e o que fazer quando `wanted` passa do número
  de ícones que qualquer representação suportaria. Questão de menor risco:
  fechar em um ciclo de busca.

## 7. Escopo

**Dentro:**
- Conversão reprodutível dos cinco FBX num `assets/cop.glb` versionado.
- Renderização de N policiais skinned e animados, com o teto justificado por
  `Q-RENDER-N`.
- Máquina de estados do policial (D11), pura e testada.
- Perseguição em plano, disparo do policial (visual) e morte por um acerto.
- Regra de spawn, teto de vivos e nível de procurado (§4), puros e testados.
- Nível de procurado no título da janela.

**Fora (não implementar, mesmo que pareça fácil):**
- Dano ao jogador, morte do jogador, prisão, perder a perseguição.
- Colisão entre policiais, com o carro ou com o cenário; *pathfinding*;
  *ragdoll*; sistema de cobertura.
- HUD gráfico, som, sirene, viatura, cidade (`cenário/*.glb`), retargeting de
  animação entre rigs.
- Qualquer alteração no andar, correr, dirigir ou atirar do jogador. Os testes
  de regressão dessas áreas continuam verdes **sem edição**.

## 8. Convenções

Valem as de `prompt.md` §6 e `CLAUDE.md`, sem exceção e sem repetição aqui.
Quatro pontos específicos desta etapa:

- Novo domínio `police/` (estado do policial, comportamento, spawn, nível de
  procurado), espelhado em `tests/police/`. Não sobrecarregar `core/state.py`
  nem `core/possession.py`.
- Constantes novas (`COP_HITS_TO_KILL`, `COP_MAX_ALIVE`, velocidades, alcance e
  cadência de tiro, raios de spawn) vão para `config.py`, com o valor medido ou a
  fonte no comentário — como já foi feito com `WALK_SPEED`.
- Toda função de spawn ou cadência recebe a semente como argumento (D13).
- O nome dos clipes do policial vira uma `StrEnum` própria em `config.py`, ao
  lado de `ClipName` — não estenda `ClipName`, que descreve outro GLB.

## 9. Plano de execução com portões

Cada fase termina num portão **verificável por comando**. Não avançar com portão
vermelho. Antes de cada fase: reler os arquivos-fonte de que ela depende
(checkpoint pré-write do `anti-hallucination-file-ops`) e confirmar que os
caminhos citados existem. Depois de cada fase: rodar o portão **e** a suíte
completa.

Cada fase lista **no máximo 6 restrições ativas**. Elas valem só dentro da fase.

---

### POL-0 — Pesquisa

**Entrega:** as seis questões da §6 registradas em `docs/decisions.md`.
**Portão:** `docs/decisions.md` ganha 6 entradas novas, cada uma com URL e data.
**Restrições:** (1) máximo 3 ciclos de busca por questão; (2) 2 fontes
independentes ou 1 oficial por questão; (3) questão não fechada é registrada como
não resolvida, não omitida; (4) nenhuma linha de código nesta fase.

### POL-1 — Conversão

**Entrega:** `tools/` converte os cinco FBX em `assets/cop.glb`; comando
documentado em `docs/pipeline-assets.md`.
**Portão:** um teste abre o GLB e afirma: **5 clipes nomeados**, skin com **43
juntas**, malha com **397 vértices**, **1 textura 256×256**, base em `y ≈ 0`.
**Restrições:** (1) só `bpy 4.5.4` fora do venv do projeto; (2) o comando roda do
zero num clone limpo; (3) correção de eixo e escala só na conversão; (4) não
alterar `tools/convert_assets.py` — arquivo novo; (5) o GLB gerado é commitado
junto com o script que o gera; (6) a pré-condição da §3 é verificada aqui e o
resultado é reportado.

### POL-2 — Um policial na cena

**Entrega:** um policial parado, texturizado, animado, ao lado do carro.
**Portão:** `uv run python -m gta_base --screenshot docs/evidence/pol2.png` gera
imagem com jogador **e** policial; suíte completa verde.
**Restrições:** (1) `load_character` usado sem alteração de assinatura;
(2) nenhuma regressão no desenho do jogador ou do carro; (3) a solução de
múltiplas malhas skinned é a decidida em `Q-RENDER-N`, não uma improvisada;
(4) sem lógica de comportamento ainda.

### POL-3 — Estado e comportamento, puros

**Entrega:** `police/` com a máquina de estados (D11) e o comportamento de
perseguição, sem tocar na casca.
**Portão:** testes puros provam: `SPAWNING → CHASING` ao existir alvo;
`CHASING → SHOOTING` dentro do alcance; um acerto leva a `DYING`; `DYING` dura
exatamente o clipe e vai a `DEAD`; `DEAD` é absorvente; `dt` variável não muda o
resultado de forma grosseira.
**Restrições:** (1) só funções puras sobre dataclasses congeladas; (2) semente
injetada (D13); (3) velocidades vindas da cadência medida dos clipes do policial;
(4) nenhum import de pygame, moderngl ou relógio dentro de `police/`;
(5) cobertura de `police/` ≥ 80%.

### POL-4 — Spawn e nível de procurado, puros

**Entrega:** regra de spawn, teto de vivos e nível de procurado (§4).
**Portão:** testes puros provam: sem disparo não há policial; um disparo arma a
perseguição; cada morte gera 2 e incrementa `wanted` em 1; o total de vivos
satura em `COP_MAX_ALIVE`; `wanted` não satura; o spawn respeita a distância
mínima do jogador.
**Restrições:** (1) as quatro leituras da §4 são o contrato — não "melhorar" a
curva; (2) semente injetada; (3) `COP_HITS_TO_KILL` e `COP_MAX_ALIVE` vêm de
`config.py`; (4) nenhum estado mutável global.

### POL-5 — Integração

**Entrega:** o ciclo completo em tela, com o nível de procurado no título.
**Portão:** `uv run python -m gta_base` roda o ciclo da §1; screenshot com
vários policiais e ao menos um caído, versionado em `docs/evidence/`; suíte
completa verde; a Definition of Done da §10 inteira executada.
**Restrições:** (1) a casca só orquestra — nenhuma regra nova nasce aqui;
(2) o teto de policiais é o justificado em `Q-RENDER-N`, com o número medido
reportado; (3) andar, correr, dirigir e atirar do jogador inalterados;
(4) se o frame rate cair abaixo do jogável, reportar o número medido em vez de
baixar o teto em silêncio.

---

## 10. Definition of Done

Os comandos de `prompt.md` §8 valem sem alteração — o núcleo puro passa a incluir
`police/`:

```bash
uv run pytest -q
uv run pytest --cov=src --cov-report=term-missing   # núcleo >= 80%
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run python -m gta_base
```

Além deles, três verificações que fecham buracos conhecidos:

- **Portão não se enfraquece.** `git diff` sobre `tests/` não mostra alteração
  nos arquivos de locomoção, carro e tiro. Passar um portão editando o teste que
  ele executa é falha, não conclusão (*specification gaming*, §12).
- **Escopo de arquivos.** `git diff --stat` só mostra os caminhos previstos pela
  fase corrente.
- **O comando de conversão do policial está em `docs/pipeline-assets.md` e roda
  do zero.**

Se algum item falhar: corrigir. Não reportar "pronto com ressalvas" — reportar o
que quebrou e parar.

## 11. Invariantes globais

São os **únicos** que atravessam todas as fases. Tudo o mais é local a uma fase.

✅ **SEMPRE**
- Reler o arquivo-fonte imediatamente antes de gerar qualquer artefato derivado.
- Registrar decisão técnica com fonte e data em `docs/decisions.md`.
- Declarar ferramenta indisponível, teste falhando ou etapa pulada.

⚠️ **PERGUNTAR ANTES**
- Adicionar qualquer dependência.
- Alterar comportamento existente do jogador (`rootmotion.py`, `WALK_SPEED`,
  `vehicle/`, sistema de tiro) ou qualquer decisão D1–D13.
- Mudar as leituras da §4.

🚫 **NUNCA**
- Carregar `.fbx` em runtime (D3/D9).
- Reportar etapa concluída sem ter rodado os comandos da §10.

## 12. Fontes

Verificadas em 2026-07-23.

**Fatos dos assets (§2)** — inspeção direta com `bpy 4.5.4` sobre os cinco FBX
(contagem de ossos, vértices, materiais, imagens, frames e deslocamento de raiz
por fcurve) e parser de GLB sobre `assets/ryan_gomes.glb`; leitura de
`render/renderer.py`, `assets/loader.py`, `core/possession.py` e `config.py`.
Fonte primária, não claim de terceiro.

**Estrutura deste documento**

- *OctoBench: Benchmarking Scaffold-Aware Instruction Following in
  Repository-Grounded Agentic Coding*, Ding et al., **ACL 2026** (long paper 269;
  [arXiv:2601.10343](https://arxiv.org/abs/2601.10343)) — 34 ambientes, 217
  tarefas, 7.098 checagens binárias. A conformidade **por checagem** fica em
  79,75–85,64%, mas a conformidade **da tarefa inteira** despenca para
  9,66–28,11%; a aderência cai conforme a interação cresce; e a resolução de
  conflitos entre prompt, documentação do projeto e system prompt varia por
  modelo. Daí a §0.1 (precedência escrita), a §0.4 (um contexto por fase) e o
  portão por comando em vez de autoavaliação.
- *Large Language Models Can Follow Instructions, But Not Many at Once*
  (Constraint Saturation Evaluation), Vasileva,
  [OpenReview](https://openreview.net/pdf/b2434bea311ddcbb1322e83bfdf0fab3eb9c7127)
  — o desempenho cai exponencialmente com o número de restrições simultâneas até
  um piso; as falhas são aproximadamente independentes (acumulação
  multiplicativa); restrições **relacionais** degradam 2,4× mais rápido que as
  lexicais; o limite prático fica em **5–6 restrições simultâneas**. Daí o
  orçamento de 6 por fase (§9) e a preferência por restrições verificáveis por
  comando. *Ressalva: venue não confirmado.*
- *Curse of Instructions: LLMs Cannot Follow Multiple Instructions at Once*
  (ManyIFEval), [OpenReview R6q67CDBCH](https://openreview.net/forum?id=R6q67CDBCH)
  — mesma conclusão por outro caminho: a taxa de sucesso em *todas* as instruções
  cai como a taxa individual elevada ao número de instruções.
- *On the Paradoxical Interference between Instruction-Following and Task
  Solving*, Qi et al., 2026-01-29
  ([arXiv:2601.22047](https://arxiv.org/abs/2601.22047)) — seguir instruções
  **interfere** em resolver a tarefa; até restrições auto-evidentes causam quedas
  substanciais, inclusive em modelos de fronteira, com atenção desproporcional
  alocada às restrições nos casos que falham. Daí a §0.2: este documento não
  repete `prompt.md`, `CLAUDE.md` nem `README.md`.
- *Compact Constraint Encoding for LLM Code Generation*, Tang, 2026-04
  ([arXiv:2604.07192](https://arxiv.org/abs/2604.07192)) — 11 modelos, 16 tarefas,
  830+ invocações: um cabeçalho compacto de restrições corta ~71% dos tokens da
  porção de restrições e 25–30% do prompt **sem diferença significativa de
  conformidade** (Cliff's δ < 0,01). E o achado que mais importa aqui: restrições
  **contrárias ao default do modelo falham de 10 a 100%**, enquanto as
  convencionais são obedecidas em 99%+. Daí as restrições anti-default desta
  etapa (sem engine de física, sem ECS, sem retargeting, não editar testes)
  aparecerem como **portão executável**, não como pedido em prosa.
- *Spec Kit Agents: Context-Grounded Agentic Workflows*, Taghavi & Bhavani,
  2026-04 ([arXiv:2604.05278](https://arxiv.org/abs/2604.05278)) — hooks de
  *grounding* antes de cada fase e de validação depois: +0,15 na nota
  LLM-as-judge, 99,7–100% de compatibilidade de testes do repositório e 58,2%
  Pass@1 no SWE-bench Lite. Combate a *context blindness* — artefatos coerentes
  entre si mas incompatíveis com o repositório real (APIs e caminhos
  inexistentes). Daí a §2 medida e os checkpoints em cada fronteira de fase.
- *Test-Driven AI Agent Definition (TDAD)*, Rehan, 2026-03
  ([arXiv:2603.08806](https://arxiv.org/abs/2603.08806)) — quando o teste vira o
  alvo da otimização, ele deixa de ser prova (*specification gaming*); as
  mitigações são separar testes visíveis dos de avaliação e medir mutação
  semântica. Daí a regra "portão não se enfraquece" da §10.
- *Project Prometheus: Bridging the Intent Gap in Agentic Program Repair via
  Reverse-Engineered Executable Specifications*, 2026-04
  ([arXiv:2604.17464](https://arxiv.org/abs/2604.17464)) — especificação
  executável validada **nos dois sentidos** (tem de falhar antes da correção e
  passar depois): 93,97% de patches corretos em 680 defeitos do Defects4J. Daí os
  portões da §9 serem afirmações executáveis sobre o comportamento, não prosa.
- *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding
  Agents?*, Gloaguen et al., ICLR 2026 Workshop
  ([arXiv:2602.11988](https://arxiv.org/abs/2602.11988)) — requisito desnecessário
  em arquivo de contexto **piora** a taxa de sucesso e custa >20% a mais de
  inferência. Contraponto registrado: *On the Impact of AGENTS.md Files*
  ([arXiv:2601.20404](https://arxiv.org/abs/2601.20404)) mede runtime mediano
  28,6% menor com o arquivo presente. As duas convergem na mesma prática:
  contexto **enxuto e específico** ajuda; requisito supérfluo atrapalha.
- *Diagnosing and Mitigating Context Rot in Long-horizon Search*, Xia, Wang,
  Huang & Liu, 2026-06 ([arXiv:2606.29718](https://arxiv.org/abs/2606.29718)) —
  contexto extenso faz o modelo desistir ou responder prematuramente; mitiga-se
  com gestão explícita de contexto. Daí a §0.4.
- *Beyond the Leaderboard: A Synthesis of Tool-Use, Planning, and Reasoning
  Failures in LLM Agents*, Albayaydh, Zhao & Flechais, 2026-07
  ([arXiv:2607.05775](https://arxiv.org/abs/2607.05775)) — síntese de 27 estudos:
  as falhas **compõem-se de forma não linear** com o comprimento da tarefa, e
  desempenho forte em subtarefas não prevê sucesso ponta a ponta. Daí as fases
  curtas com portão próprio em vez de uma entrega única.

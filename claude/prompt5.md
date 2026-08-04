# Cidade — cenário urbano montado de kit modular

## 0. Como ler este documento

Esta é a **spec** da etapa. O prompt é descartável; os artefatos duram
(`docs/decisions.md`, `docs/pipeline-assets.md`, `README.md`, testes, evidências).

Cinco regras de leitura, nesta ordem:

1. **Precedência de fontes.** Onde houver conflito, vale:
   `CLAUDE.md` > este documento > `prompt.md` / `README.md` > qualquer outra coisa.
   Modelos resolvem conflitos entre prompt, documentação de projeto e system
   prompt de forma inconsistente e não declarada (OctoBench, §11) — por isso a
   ordem está escrita, não implícita.
2. **Não reescreva o que o repositório já diz.** Convenções de código, paradigma
   funcional, layout de diretórios, toolchain e Definition of Done estão em
   `prompt.md` (§6, §8), `CLAUDE.md` e `README.md`. Aqui só está o que é **novo
   ou não derivável** do repositório. Restrição auto-evidente não é neutra: ela
   **piora** a resolução da tarefa (Qi et al., §11).
3. **Uma fase por vez, no máximo 6 restrições ativas.** A §8 dá a cada fase um
   bloco fechado de restrições. Não carregue as restrições de todas as fases ao
   mesmo tempo: a aderência simultânea decai exponencialmente com o número de
   restrições e quebra além de 5–6 (CSE; ManyIFEval, §11).
4. **Um contexto por fase, com resumo escrito.** Ao terminar uma fase, registre
   o resultado em `docs/decisions.md` e recomece a próxima relendo os
   arquivos-fonte. Não é higiene: em tarefa longa com ferramentas, podar o
   contexto para as últimas interações **e resumir** levou 71,0% → 91,6% de
   conclusão com 1,48 M → 0,55 M tokens e 14,56 h → 5,79 h (Lodha et al., §11).
   O registro em `decisions.md` é esse resumo.
5. **Ordem mais-difícil-primeiro.** As fases não estão em ordem de conforto:
   a renderização em massa (CITY-2) vem antes do layout e da colisão, porque é
   ela que decide se o resto cabe. Adiar o risco é o que produz a fatia vertical
   que não fecha (Spec Growth Engine, §11).

## 1. Intenção

O mundo hoje é um **grid branco de 40 × 40 m** (`GRID_HALF_EXTENT = 20`). Nele já
andam, dirigem e atiram o jogador, um carro e até 100 policiais. Esta etapa
troca esse chão vazio por uma **cidade grande**: quarteirões, ruas, calçadas,
prédios de alturas diferentes, postes e vegetação, montados a partir de um **kit
modular open-source do GitHub**.

Critério de sucesso, observável em tela e verificável por screenshot:

> Ao rodar `uv run python -m gta_base`, o jogador está numa rua de uma malha
> urbana que se estende além do campo de visão; há prédios de **pelo menos três
> alturas distintas** e o horizonte **não é branco**; é possível dirigir em linha
> reta por **mais de 150 m** sem sair da cidade; os policiais aparecem em via
> pública e a perseguição continua funcionando como antes.

Continua **não** sendo o jogo. É o cenário onde as camadas já entregues passam a
acontecer.

## 2. Fatos verificados

Auditados por inspeção direta em 2026-07-23: parser de glTF sobre todos os
binários citados, API do GitHub sobre os repositórios, e execução da suíte.
Fonte primária, não claim de terceiro. **Reconfirme qualquer linha antes de
escrever código que dependa dela** — contexto persistente envelhece.

### 2.1 O que o repositório desenha hoje, e quanto custa

| Item | Medido | Consequência |
|---|---|---|
| Chão | `grid_lines(20.0, 1.0)` — linhas, 40 × 40 m, cor `(0.78,…)` | Não há malha de chão: o mundo é vazio |
| Fundo | `BACKGROUND = (1.0, 1.0, 1.0)` | Horizonte branco; qualquer "céu" é novo |
| Carro | `generic_car.glb`: 14 primitivas, 10 materiais, 6 texturas, **100.776 tri** | **14 draw calls**, uma model matrix por parte |
| Jogador | 952 tri, 1 textura | 1 draw call skinned |
| Policiais | 782 tri cada, até `COP_MAX_ALIVE = 100` | Até 100 draw calls; poses agrupadas em 8 baldes (Q17) |
| Malha estática | `_StaticDraw` em `render/renderer.py` | **Um draw call por primitiva**, sem instancing e **sem culling** |
| Suíte | `uv run pytest -q` → **153 passed** | Baseline; número diferente ao final é regressão a explicar |

Orçamento atual no pior caso: ~180 mil triângulos e ~116 draw calls por frame.
Uma cidade desenhada pelo caminho de hoje adicionaria **um draw call por módulo
colocado** — é a lacuna técnica central desta etapa e é a questão `Q23`.

### 2.2 Fonte A — `KenneyNL/Starter-Kit-City-Builder` (a escolhida, ver D14)

Verificado pela API do GitHub e medindo os 15 GLB baixados do repositório:
**MIT**, 1.411 ★, último push 2026-03-12. Os modelos são declarados CC0 no
README.

| Fato | Valor medido | Consequência |
|---|---|---|
| Módulos | 15 arquivos `.glb` em `models/` | Kit pequeno e fechado — cabe no versionamento |
| Estrutura de cada um | **1 nó, 1 primitiva, 1 material `colormap`** | Um único material para a cidade inteira |
| Base | Todos com `min.y = 0` | Assentam no plano `y = 0` sem correção |
| Footprint | **1,0 × 1,0** unidade em X/Z em 13 dos 15; `building-small-d` mede 1,00 × 1,05 e `grass-trees-tall` 1,072 × 1,006 (folhagem que transborda) | Grid: o layout é aritmética de inteiros, com 2 módulos que vazam ~5–7% no vizinho |
| Altura | 0,05 (rua) a 1,75 (`building-small-c`) | Prédio mais alto = 1,75 tiles |
| Custo | **4.208 triângulos** somando os 15 | A geometria não é o gargalo; a contagem de draws é |
| Textura | `Textures/colormap.png`, **URI externo**, 10 KB | **Não está embutida** — a conversão tem de embutir |
| Atributos | `POSITION`, `NORMAL`, `TEXCOORD_0`, `TANGENT` | `TANGENT` é ignorado pelo shader atual |

Módulos, por nome: `road-straight`, `road-corner`, `road-intersection`,
`road-split`, `road-straight-lightposts`, `pavement`, `pavement-fountain`,
`grass`, `grass-trees`, `grass-trees-tall`, `building-small-a/b/c/d`,
`building-garage`.

### 2.3 Fonte B — `KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0` (complemento)

**CC0 1.0** declarado em `LICENSE.txt`, lido diretamente ("License: Creative
Commons Zero, CC0", Kay Lousberg). A API do GitHub reporta `NOASSERTION` para
este repositório — divergência registrada, com o texto do arquivo prevalecendo;
confirmar antes de redistribuir. 37 ★. 41 modelos `.gltf` + `.bin`, atlas único `citybits_texture.png` **1024 × 1024,
19,9 KB**, 1 material em todos.

| Modelo | Footprint | Altura | Triângulos |
|---|---|---|---|
| `road_straight` / `road_corner` / `road_junction` | 2,0 × 2,0 | 0,1 | 58 / 152 / 170 |
| `building_A` … `building_H` | 2,0 × 2,0 | 1,65 → **3,05** | 828 → 1.885 |
| `car_police` | 0,94 de comprimento | 0,42 | 1.316 (5 primitivas) |
| `watertower`, `streetlight`, `trafficlight_A` | — | 0,67 / 0,96 / 0,73 | 146 / 176 / 508 |

**O `car_police` deste kit é a âncora de escala mais confiável que existe nos
dois kits**: ele mede 0,938 de comprimento num tile de 2,0, ou seja **0,469
tile**. O carro do projeto mede 4,509 m (`CAR_DIMENSIONS`). Se o carro ocupar a
mesma fração de via, **1 tile ≈ 9,6 m** — e o prédio mais alto do KayKit teria
14,6 m, o do Kenney 16,8 m, e o personagem de 1,75 m ocuparia 0,18 tile. Números
plausíveis para uma quadra urbana; a decisão final é a `Q25`.

### 2.4 Fonte C — o GLB fornecido, e por que ele **não** é a fonte primária

`drive-download-.../cenário/chicken_gun_fruzer_-_city.glb`, 25,5 MB, medido:

| Fato | Valor medido |
|---|---|
| Estrutura | 1.028 nós, 455 malhas, **455 primitivas**, profundidade 18 |
| Custo | **309.042 triângulos**, 522.669 vértices |
| Reuso | **0 malhas reutilizadas** entre nós (`max reuso = 1`) |
| Conteúdo estranho | materiais `zombie`, `Shrek_Head_Legs`, `Shrek_Body`, `photo_2024_…`; **2 skins** (26 e 96 juntas) e **10 nós skinnados** |
| Escala | bbox 502 × 708 × 579, mas as ruas cobrem só **73 × 86**; outliers a `y = +645` e `y = −61` |
| Origem | `generator = "Sketchfab-17.14.0"`, sem arquivo de licença |

Quatro razões medidas para não usá-lo como fonte primária: (1) **zero reuso de
malha** impede instancing — seriam 455 draw calls fixos, mais que o dobro do
orçamento atual; (2) traz **personagens skinnados** que esta etapa não quer e o
`§3` proíbe; (3) a extensão útil (73 × 86 unidades) é **menor** que a cidade
pedida, com outliers que quebram qualquer cálculo de bbox; (4) é conteúdo de
origem Sketchfab **sem licença declarada** no pacote, ao contrário das fontes A
(MIT) e B (CC0). Trocar de fonte é `⚠️ PERGUNTAR ANTES` (§10).

## 3. Regras da cena — a leitura adotada

As duas frases do usuário são a fonte de verdade. A leitura está fixada aqui
para não ser redecidida a cada fase.

| Pedido do usuário | Leitura adotada |
|---|---|
| "cenário de cidade grande" | Malha urbana **procedural** de quarteirões, com extensão configurável e ≥ 150 m de rua contínua |
| "que chame a atenção" | Verticalidade (≥ 3 alturas de prédio), ruas legíveis com calçada, vegetação, postes, e **horizonte não-branco** |
| "sem necessidade de outros NPCs além dos policiais" | **Proibido** qualquer agente novo: pedestres, trânsito, motoristas. Veículos do kit, se usados, são **props estáticos** |
| "com base em repositórios do github" | O cenário vem de kit versionado no GitHub com licença explícita (§2.2/§2.3), não do GLB fornecido (§2.4) |

## 4. Decisões técnicas fechadas

D1–D13 continuam valendo integralmente. Não gastar pesquisa reabrindo-as.

**D14 — A cidade vem do kit modular do GitHub, por download reprodutível.**
Fonte primária: `KenneyNL/Starter-Kit-City-Builder` (MIT). Fonte complementar
permitida: `KayKit-City-Builder-Bits-1.0` (CC0), se a `Q26` mostrar que faltam
alturas. O download é **um passo documentado do pipeline**, com o commit ou a
tag fixados em `docs/pipeline-assets.md` — não um `curl` improvisado no meio do
código.

**D15 — Um único GLB versionado, `assets/city_kit.glb`.** `tools/convert_city.py`
funde os módulos num só arquivo, com **cada módulo como nó nomeado**, textura
**embutida**, e escala/eixos corrigidos **uma única vez na conversão** (regra
Q3/D5/D9). O runtime carrega só GLB e não corrige nada. O `.glb` gerado é
commitado junto com o script que o gera.

**D16 — O layout é dado gerado, não asset.** Que módulo fica em que tile é
decidido por **função pura** `(semente, dimensões) -> tuple[Placement, ...]` em
`city/`, com a semente **injetada como argumento** (D13). Trocar o tamanho da
cidade é trocar um argumento, não reexportar um GLB.

**D17 — Nenhum agente novo.** Sem pedestres, sem trânsito, sem motoristas, sem
semáforo com estado. Veículos e props do kit, se entrarem, são geometria
estática. É a regra do usuário (§3) e não se reabre.

**D18 — Nenhuma dependência nova.** Instancing, culling e batching saem do que
ModernGL sobre **GL 3.3** já oferece (`GL_VERSION = (3, 3)` em `config.py`).
Sem engine de cena, sem biblioteca de espaço, sem ECS.

**D19 — Colisão só contra prédios, e só na cidade.** Uma AABB por prédio
colocado, resolvida por empurrão em função pura. **Não** é sistema de física:
sem contato entre policiais, sem colisão do carro com o jogador, sem rampa, sem
resposta de impulso. Se a `Q27` não fechar, a fase CITY-4 é entregue como
`DEGRADED` com a cidade atravessável e a dívida escrita.

**D20 — O grid branco sai de cena.** O plano de chão passa a ser a própria malha
de tiles e o fundo passa a ser uma cor de céu em `config.py`. O `grid_lines` não
é apagado do código — deixa de ser desenhado no modo normal.

## 5. Pesquisa obrigatória — apenas questões abertas

Registrar cada uma em `docs/decisions.md` **continuando a numeração a partir de
Q22**, a última existente no arquivo, com URL e data. Cada questão fecha com
**2 fontes independentes convergentes ou 1 fonte oficial**. Máximo 3 ciclos de
busca por questão: se não fechar, registrar como não resolvida, escolher a opção
mais simples e declarar a fase `DEGRADED` — não travar.

- **`Q23` — Desenhar centenas de módulos estáticos em GL 3.3. É a questão de
  maior risco e a que governa todo o resto.** Comparar, com números medidos
  nesta máquina: (a) um draw call por módulo, como hoje; (b) **instancing**
  (`glDrawElementsInstanced` com atributo por instância e `divisor`); (c)
  **merge estático** de todos os módulos de um quarteirão numa malha só;
  (d) **frustum culling** em CPU com NumPy sobre as AABBs dos tiles. Determinar
  o teto prático de módulos simultâneos **com os 100 policiais e o carro em
  cena** — não isolado. Interage com a `Q17` já registrada (pose pooling), que
  concluiu que o gargalo era CPU.
- **`Q24` — Conversão do kit num GLB único.** Os 15 GLB do Kenney referenciam a
  textura por **URI externo** (§2.2): como embutir; se `bpy 4.5.4` é necessário
  ou se `pygltflib` basta para fundir nós e embutir imagem (o pipeline atual usa
  `bpy` — desviar dele exige justificativa escrita); se `TANGENT` e o material
  único sobrevivem; como nomear os nós de forma estável para o runtime.
- **`Q25` — Quanto vale um tile em metros.** Fechar o fator de escala com **duas
  âncoras independentes**: a razão carro/tile medida no `car_police` do KayKit
  (§2.3) e a largura real de faixa de rolamento em manuais de via. Verificar o
  resultado contra `CAR_DIMENSIONS` (4,509 m), `CAR_MAX_STEER` (raio mínimo
  ≈ 4,2 m — o carro precisa **fazer a curva** na esquina) e a altura do
  personagem (1,75 m).
- **`Q26` — Layout de cidade grande, puro e testável.** Grid regular de
  quarteirões com ruas em X/Z é o mínimo. Verificar na literatura de geração
  procedural urbana (Parish & Müller e sucessores) o que agrega silhueta sem
  virar projeto próprio: variação de altura por distância do centro, quarteirões
  de tamanhos diferentes, praças. Definir o que torna a cidade "grande" em
  número de tiles, dado o teto da `Q23`.
- **`Q27` — Colisão mínima contra prédios (D19).** AABB × círculo com empurrão,
  e como compor isso com a bicicleta cinemática sem quebrar
  `tests/vehicle/`. Tratar **tunelamento**: a `CAR_MAX_SPEED` de 16,7 m/s, um
  passo de 1/60 s avança 0,28 m — verificar se basta teste de posição ou se
  exige teste varrido.
- **`Q28` — Céu e distância de visão.** Cor sólida, gradiente ou neblina para o
  horizonte (D20); qual `far plane` e como ele interage com o culling da `Q23`.
  Questão de menor risco: fechar em um ciclo.

## 6. Escopo

**Dentro:**
- Download documentado do kit + `tools/convert_city.py` → `assets/city_kit.glb`.
- Renderização de centenas de módulos com o teto justificado pela `Q23`.
- Layout procedural puro por semente (D16), testado.
- Chão, ruas, calçadas, prédios de alturas variadas, vegetação e postes.
- Céu não-branco e remoção do grid da cena normal (D20).
- Colisão do jogador e do carro contra prédios (D19).
- Spawn dos policiais e pose inicial do carro **em via pública**, não dentro de
  um prédio.

**Fora (não implementar, mesmo que pareça fácil):**
- Qualquer NPC além dos policiais (D17): pedestres, trânsito, motoristas.
- Interior de prédio, porta que abre, entrar em construção.
- Sombra, iluminação dinâmica, PBR, reflexo, ciclo dia/noite, poste que ilumina.
- Som, HUD, minimapa, sinalização com estado, calçada com meio-fio colidível.
- *Streaming* de mundo, LOD por distância, geração infinita.
- Pathfinding dos policiais pelas ruas (eles continuam com seek + separation).
- Qualquer alteração no andar, correr, dirigir, atirar ou na perseguição. Os
  testes dessas áreas continuam verdes **sem edição**.

## 7. Convenções

Valem as de `prompt.md` §6 e `CLAUDE.md`, sem exceção e sem repetição aqui.
Quatro pontos específicos desta etapa:

- Novo domínio `city/` (layout, tiles, AABBs, consultas de via), espelhado em
  `tests/city/`. Não sobrecarregar `core/state.py` nem `render/geometry.py`.
- Os nomes dos módulos viram uma `StrEnum` própria em `config.py`, ao lado de
  `ClipName` e `CopClipName` — não estenda as existentes, que descrevem outros
  GLBs.
- Constantes novas (tamanho do tile em metros, dimensões da cidade em
  quarteirões, semente do layout, cor do céu, `far plane`, margem de colisão)
  vão para `config.py`, com o valor medido ou a fonte no comentário — como já
  foi feito com `WALK_SPEED` e `CAR_WHEELBASE`.
- `city/` não importa `pygame`, `moderngl`, `PIL` nem relógio. Um `Placement` é
  `(módulo, tile_x, tile_z, rotação)` numa `@dataclass(frozen=True, slots=True)`.

## 8. Plano de execução com portões

Cada fase termina num portão **verificável por comando**. Não avançar com portão
vermelho. Antes de cada fase: reler os arquivos-fonte de que ela depende
(checkpoint pré-write do `anti-hallucination-file-ops`) e confirmar que os
caminhos citados existem. Depois de cada fase: rodar o portão **e** a suíte
completa.

Cada fase lista **no máximo 6 restrições ativas**, válidas só dentro dela.

---

### CITY-0 — Pesquisa

**Entrega:** as seis questões da §5 registradas em `docs/decisions.md`.
**Portão:** `docs/decisions.md` ganha 6 entradas novas (Q23–Q28), cada uma com
URL e data.
**Restrições:** (1) máximo 3 ciclos de busca por questão; (2) 2 fontes
independentes ou 1 oficial; (3) questão não fechada é registrada como não
resolvida, não omitida; (4) nenhuma linha de código nesta fase.

### CITY-1 — Conversão do kit

**Entrega:** kit baixado por comando documentado + `tools/convert_city.py`
produzindo `assets/city_kit.glb`; procedimento em `docs/pipeline-assets.md`.
**Portão:** um teste abre o GLB e afirma: **os módulos esperados existem como
nós nomeados**, footprint de cada tile = `CITY_TILE_SIZE` ± 1%, base em
`y ≈ 0`, **textura embutida** (nenhum `image.uri`), e um só material.
**Restrições:** (1) não alterar `convert_assets.py`, `convert_car.py`,
`convert_gun.py` nem `convert_cop.py` — arquivo novo; (2) o comando roda do zero
num clone limpo, incluindo o download; (3) escala e eixo corrigidos só na
conversão; (4) o GLB é commitado junto com o script; (5) a licença da fonte é
copiada para o repositório junto com o asset; (6) nenhum módulo com skin,
animação ou personagem entra no GLB.

### CITY-2 — Centenas de módulos em tela (risco máximo, vem antes do resto)

**Entrega:** o caminho de render decidido na `Q23`, desenhando uma malha de
teste **com o carro e os 100 policiais em cena**.
**Portão:** `uv run python -m gta_base --screenshot docs/evidence/city2.png`
gera imagem com a malha de módulos; o **número de módulos, de draw calls e o
tempo de frame medido** são reportados em `docs/decisions.md`; suíte completa
verde.
**Restrições:** (1) nenhuma dependência nova (D18); (2) nenhuma regressão no
desenho do jogador, do carro, da arma ou dos policiais; (3) a solução é a
decidida na `Q23`, não uma improvisada; (4) se o tempo de frame ficar acima do
jogável, **reportar o número medido** e o teto real — não baixar a cidade em
silêncio; (5) ainda sem layout: uma grade de teste basta.

### CITY-3 — Layout puro

**Entrega:** `city/` com a geração de layout (D16) e as consultas que o resto
precisa (`é via?`, `AABBs dos prédios`, `pontos de spawn em via`).
**Portão:** testes puros provam: a mesma semente dá o mesmo layout e sementes
diferentes dão layouts diferentes; toda rua é alcançável (nenhum quarteirão
ilhado); nenhum prédio ocupa tile de via; existe pelo menos um trecho reto
contínuo ≥ 150 m; há ≥ 3 alturas distintas de prédio; a cidade cabe no teto
medido na CITY-2.
**Restrições:** (1) só funções puras sobre dataclasses congeladas; (2) semente
injetada (D13); (3) nenhum import de `pygame`, `moderngl`, `PIL` ou relógio em
`city/`; (4) cobertura de `city/` ≥ 80%; (5) nenhuma regra de renderização
dentro de `city/`.

### CITY-4 — Colisão contra prédios

**Entrega:** resolução de colisão pura (D19) usada pelo jogador a pé e pelo
carro.
**Portão:** testes puros provam: andar contra uma parede não a atravessa e
desliza ao longo dela; o carro a `CAR_MAX_SPEED` não atravessa um prédio em um
passo de `dt`; `dt` variável não muda o resultado de forma grosseira; posição
livre não é alterada pela resolução.
**Restrições:** (1) `tests/vehicle/` e `tests/core/` passam **sem edição**;
(2) a colisão é função pura, aplicada pela casca; (3) só prédios colidem —
poste, árvore e calçada não; (4) se a `Q27` não fechou, entregar `DEGRADED` com
a cidade atravessável e a dívida escrita, **não** um colisor improvisado.

### CITY-5 — Integração e evidências

**Entrega:** a cidade em tela com tudo funcionando: dirigir pelas ruas, sacar,
atirar, ser perseguido.
**Portão:** `uv run python -m gta_base` executa o ciclo da §1; screenshots
versionados em `docs/evidence/` mostrando (a) a cidade do chão com prédios de
alturas distintas e horizonte não-branco, (b) o carro numa rua, (c) a
perseguição em via pública; `README.md` atualizado; suíte completa verde; a
Definition of Done da §9 inteira executada.
**Restrições:** (1) a casca só orquestra — nenhuma regra nova nasce aqui;
(2) o spawn dos policiais e a pose inicial do carro passam a respeitar as vias,
sem alterar as regras de `police/` e `vehicle/`; (3) `COP_MAX_ALIVE` só muda com
o número medido na CITY-2 declarado ao lado; (4) andar, correr, dirigir, atirar
e a perseguição inalterados; (5) nenhuma evidência gerada à mão.

---

### 8.1 Estados terminais

Toda fase termina declarando **exatamente um**:

- **`DONE`** — portão verde e suíte completa verde.
- **`BLOCKED`** — o portão continua vermelho após **duas** tentativas de
  correção. Parar, reportar o comando, a saída real e a hipótese. Não seguir
  para a fase seguinte, não desativar teste, não afrouxar tolerância.
- **`DEGRADED`** — só onde a §5 permite: questão que não fechou em 3 ciclos, com
  a opção mais simples escolhida e registrada. A entrega vale, a dívida fica
  escrita em `docs/decisions.md`.

Regra de parada global: qualquer edição em `tests/` de locomoção, veículo,
posse, arma ou polícia encerra a execução em `BLOCKED` — esses testes são o
oráculo, não a variável de ajuste.

## 9. Definition of Done

Os comandos de `prompt.md` §8 valem sem alteração — o núcleo puro passa a
incluir `city/`:

```bash
uv run pytest -q
uv run pytest --cov=src --cov-report=term-missing   # núcleo >= 80%
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run python -m gta_base
```

Além deles, quatro verificações que fecham buracos conhecidos:

- **O portão não se enfraquece.** `git diff` sobre `tests/` não mostra alteração
  nos arquivos de locomoção, veículo, posse, arma e polícia. Passar um portão
  editando o teste que ele executa é falha, não conclusão. Isto não é zelo
  retórico: em auditoria do SWE-bench Verified, **28,5%** das tarefas têm suíte
  fraca o bastante para aceitar um patch incorreto (Rajan, §11), e o *gap* entre
  teste visível e teste retido **cresce 28 pontos percentuais a cada 10× de
  código** (SpecBench, §11).
- **Contagem de testes ≥ 153**, nenhum removido nem marcado `skip`.
- **Escopo de arquivos.** `git diff --stat` só mostra os caminhos previstos pela
  fase corrente.
- **O comando de download + conversão do kit está em `docs/pipeline-assets.md`
  e roda do zero**, num clone limpo, sem passo manual não documentado.

**Pacote de evidências** (entregue junto, não depois):

1. Arquivos alterados/criados, um por linha.
2. Comandos executados e a **saída real** de cada um — inclusive as que falharam
   antes de serem corrigidas.
3. Números medidos: módulos em cena, draw calls, tempo de frame, triângulos.
4. Limitações conhecidas e riscos residuais, nomeados.
5. Estado terminal de cada fase da §8.

Se algum item falhar: corrigir. Não reportar "pronto com ressalvas" — reportar o
que quebrou e parar.

## 10. Invariantes globais

São os **únicos** que atravessam todas as fases. Tudo o mais é local a uma fase.

✅ **SEMPRE**
- Reler o arquivo-fonte imediatamente antes de gerar qualquer artefato derivado.
- Registrar decisão técnica com fonte e data em `docs/decisions.md`.
- Declarar ferramenta indisponível, teste falhando ou etapa pulada.
- Reportar número medido (draw calls, tempo de frame) em vez de adjetivo.

⚠️ **PERGUNTAR ANTES**
- Adicionar qualquer dependência.
- Trocar a fonte do cenário (§2.4), o kit da D14 ou qualquer decisão D1–D20.
- Alterar comportamento já entregue: `rootmotion.py`, `WALK_SPEED`, `vehicle/`,
  `weapon/`, `police/`, `COP_MAX_ALIVE`.
- Mudar as leituras da §3.

🚫 **NUNCA**
- Carregar `.fbx`, `.gltf` solto ou `.png` externo em runtime (D3/D15).
- Commitar asset gerado sem o script que o gera e sem a licença da fonte.
- Introduzir qualquer NPC além dos policiais (D17).
- Reportar etapa concluída sem ter rodado os comandos da §9.

## 11. Fontes

Verificadas em 2026-07-23.

**Fatos dos assets e do repositório (§2)** — inspeção direta: parser de glTF
próprio sobre `chicken_gun_fruzer_-_city.glb`, sobre os 15 GLB do
Starter-Kit-City-Builder e sobre 15 modelos do KayKit (nós, primitivas,
materiais, imagens, bounding box e contagem de triângulos); API do GitHub para
licença, estrelas e árvore de arquivos dos dois repositórios; leitura de
`render/renderer.py`, `render/geometry.py` e `config.py`; `uv run pytest -q`
para o baseline de 153 testes. Fonte primária, não claim de terceiro.

**Kits de cenário**
- [KenneyNL/Starter-Kit-City-Builder](https://github.com/KenneyNL/Starter-Kit-City-Builder)
  — licença MIT pela API do GitHub; modelos declarados CC0 no README.
- [KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0](https://github.com/KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0)
  — `LICENSE.txt` lido: Creative Commons Zero (CC0 1.0), Kay Lousberg.

**Estrutura deste documento**

- *Less Context, Better Agents: Efficient Context Engineering for Long-Horizon
  Tool-Using LLM Agents*, Lodha, Pahlavikhah Varnosfaderani, Chakraborty &
  Mithal (Microsoft), 2026-06-08
  ([arXiv:2606.10209](https://arxiv.org/abs/2606.10209)) — em benchmark de 50
  tarefas longas: contexto cheio 71,0% de conclusão com 1.480.996 tokens e
  14,56 h; podado às últimas 5 interações 79,0% com 535.274 tokens e 5,39 h;
  podado **com sumarização** 91,6% com 553.374 tokens e 5,79 h. Mais contexto
  não é mais competência. Daí a §0.4: uma fase por contexto, com resumo escrito
  em `decisions.md`.
- *The Spec Growth Engine: Spec-Anchored, Code-Coupled, Drift-Enforced
  Architecture for AI-Assisted Software Development*, Grabowski (Hochschule
  Offenburg), 2026-06 ([arXiv:2606.27045](https://arxiv.org/abs/2606.27045)) —
  nomeia duas falhas estruturais: *context explosion* e *silent spec-code
  drift*; propõe escopo de contexto por caminho, **ordenação mais-difícil-
  primeiro** em fatias verticais, e um *drift gate* que bloqueia o merge quando
  o código não traça de volta à spec. Daí a §0.5 e a CITY-2 vir antes do layout.
  *Ressalva: framework proposto, sem avaliação controlada contra prompting.*
- *Auditing Reward Hackability in Code RL Training Environments*, Rajan,
  2026-06-14 ([arXiv:2606.16062](https://arxiv.org/abs/2606.16062)) — em amostra
  de 49 tarefas do SWE-bench Verified, **28,5%** têm suíte fraca o bastante para
  aceitar um patch incorreto verificado em Docker (25,0% em 20 tarefas do
  R2E-Gym); modelos acertam **+14,14 pp** nas tarefas marcadas como hackeáveis
  (IC 95% [+11,80, +16,48]). Daí a regra "o portão não se enfraquece" da §9 ser
  numérica, não retórica.
- *SpecBench: Measuring Reward Hacking in Long-Horizon Coding Agents*, Zhao,
  Srikanth, Wu & Jiang (Weco AI), 2026-05-20
  ([arXiv:2605.21384](https://arxiv.org/abs/2605.21384)) — 30 tarefas de nível
  de sistema; todo agente de fronteira satura a suíte visível, mas o *gap* para
  a suíte retida **cresce 28 pontos percentuais a cada 10× de tamanho de
  código**. Daí os portões desta spec afirmarem **comportamento observável**
  (screenshot, trecho de 150 m, tempo de frame) e não só "os testes passam".
- *Reason Less, Verify More: Deterministic Gates Recover a Silent
  Policy-Violation Failure Mode in Tool-Using LLM Agents*, Reddy, Challaram &
  Basu, 2026-07 ([arXiv:2607.07405](https://arxiv.org/abs/2607.07405)) — 78% das
  falhas observadas são *silent wrong-state* sem erro de ferramenta; portões
  determinísticos de pré-execução elevam o sucesso de 29,6% para 42,0%
  (+12,4 pp, p = 0,0012), **mas a precisão de cada portão precisa ser auditada**
  (um portão com 100% de precisão em 161 disparos ao lado de outro com 5%). Daí
  cada fase da §8 terminar num comando, e a §9 exigir a saída real dele.
- *AgentArmor / ClayBuddy: A Framework, Evaluation & Mitigation of Coding Agent
  Failures*, Ge & Assis, 2026-06-13
  ([arXiv:2606.19380](https://arxiv.org/abs/2606.19380)) — três mecanismos de
  falha: **subespecificação** (o default do modelo é inseguro), erro de
  capacidade e erro de harness. Daí a §3 fixar a leitura dos pedidos vagos
  ("cidade grande", "chamar a atenção") em critérios verificáveis, em vez de
  deixar o default decidir. *Ressalva: título e nome do sistema divergem entre
  a página do arXiv e o PDF.*
- *A Deterministic Control Plane for LLM Coding Agents*, Madatha, 2026-06
  ([arXiv:2606.26924](https://arxiv.org/abs/2606.26924)) — levantamento de
  10.008 repositórios públicos (6.145 arquivos de configuração de agente):
  10,1% dos caminhos são duplicatas exatas entre repositórios independentes,
  58% têm um único commit, e <1% declaram limites de permissão; propõe
  rastreabilidade **requisito → arquivo → teste** como forma de limitar
  execução. Daí o portão por fase citar arquivo e teste, não só intenção.
- *OctoBench: Benchmarking Scaffold-Aware Instruction Following in
  Repository-Grounded Agentic Coding*, Ding, Liu, Yang, Lin et al. (Fudan /
  MiniMax / PKU), 2026-01-15
  ([arXiv:2601.10343](https://arxiv.org/abs/2601.10343)) — 34 ambientes, 217
  tarefas, 7.098 itens de checklist objetivos; a conformidade por item é alta,
  mas a da tarefa inteira despenca, e a resolução de conflitos entre prompt,
  documentação e system prompt varia por modelo. Daí a §0.1.
  *Ressalva: venue não confirmado — o prompt4 o atribuía a ACL 2026; aqui consta
  apenas o registro no arXiv.*
- *On the Paradoxical Interference between Instruction-Following and Task
  Solving*, Qi, Peng, Shi, Xin et al. (Tsinghua), 2026-01-29
  ([arXiv:2601.22047](https://arxiv.org/abs/2601.22047)) — inserir uma restrição
  **auto-evidente**, extraída da própria saída correta do modelo, derruba o
  desempenho na tarefa, inclusive em modelos de fronteira. Daí a §0.2: este
  documento não repete `prompt.md`, `CLAUDE.md` nem `README.md`.
- *Curse of Instructions* (ManyIFEval),
  [OpenReview R6q67CDBCH](https://openreview.net/forum?id=R6q67CDBCH) e
  *Constraint Saturation Evaluation*, Vasileva
  ([OpenReview](https://openreview.net/pdf/b2434bea311ddcbb1322e83bfdf0fab3eb9c7127))
  — a taxa de sucesso em *todas* as instruções cai como a taxa individual
  elevada ao número de instruções, com quebra prática em 5–6 restrições
  simultâneas. Daí o orçamento de 6 por fase (§0.3, §8).
  *Ressalva: venues não confirmados.*

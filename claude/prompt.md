# Base jogável 3D em terceira pessoa — fan service GTA 6

## 1. Intenção

Construir a **fundação técnica** de um protótipo de jogo 3D em Python: um cenário
vazio branco (grid de referência) onde um personagem controlável, carregado a partir
dos modelos 3D fornecidos, se move com câmera em terceira pessoa.

Esta etapa **não** é o jogo. É o ambiente onde o jogo será desenvolvido depois: a
entrega é uma base rodável, testada e extensível — não conteúdo.

## 2. Fatos verificados do repositório

Inventário auditado em 2026-07-23 (não reinspecionar antes de começar, mas
reconfirmar qualquer detalhe antes de escrever código que dependa dele):

| Caminho | Conteúdo | Observação crítica |
|---|---|---|
| `drive-download-.../personagem/ryan gomes.fbx` | Malha base T-pose, 152 KB, FBX binário | Skin + esqueleto, **sem** `AnimationStack` |
| `drive-download-.../personagem/*.fbx` (10 arquivos) | Walking, Running, Jumping, Punching, Kicking, Driving, Entering/Exiting Car, Neutral Idle, Twist Dance | Cada um traz **1 `AnimationStack` + uma cópia completa da malha** |
| `drive-download-.../cop/*.fbx` (5 arquivos) | Dead, Dying, Running, Shooting, Walking | **Não há malha base T-pose separada** — extrair de qualquer um dos cinco |
| `drive-download-.../cenário/chicken_gun_fruzer_-_city.glb` | Cidade completa, 24 MB | Fora do escopo desta etapa |

Detalhes que mudam o pipeline:

- A textura do personagem é **um PNG 256×256 embutido no próprio FBX** (offset ~120 KB).
  Não existe `.png` solto no repositório. Qualquer conversão precisa preservar mídia
  embutida, ou o personagem sai sem material.
- O FBX referencia internamente o caminho `/Users/codecon/Downloads/ps1 carinha.fbm/man_t256.png`,
  que **não existe nesta máquina**. Ignorar o caminho — a textura embutida é a fonte válida.
- Os 10 FBX de animação carregam malhas duplicadas. Importá-los ingenuamente produz
  10 personagens sobrepostos na cena.

## 3. Decisões técnicas já tomadas

Estas decisões estão fechadas. Não gastar pesquisa reabrindo-as — a pesquisa da
seção 4 é para as questões que continuam abertas.

**D1 — `pygame-ce`, não `pygame`.** Fork mantido pelos contribuidores originais,
drop-in (`import pygame` idêntico), releases mais frequentes e suporte mais rápido
a versões novas de Python. É a recomendação padrão da comunidade para projetos
novos em 2026.

**D2 — PyGame não renderiza 3D. O renderizador é ModernGL.** PyGame é uma
biblioteca 2D de blitting de superfícies; não possui pipeline 3D, z-buffer nem
suporte a malhas. A composição suportada é `moderngl` (contexto OpenGL) +
`moderngl-window` 3.1.1, que expõe `pygame-ce` como extra e como backend de
janela sob o nome `pygame2`. PyGame fica responsável por janela, entrada e tempo;
ModernGL, por shaders e geometria.
**Se você chegar à conclusão de que dá para animar FBX com `pygame.draw`, você
entendeu errado — releia esta decisão.**

**D3 — FBX não é formato de runtime. Converter para glTF/GLB offline.**
O caminho determinístico é converter uma vez, versionar o resultado, e o jogo
carregar apenas GLB. Duas rotas, nesta ordem de preferência:

1. **Blender headless** (`blender --background --python script.py -- args`) —
   importa os FBX, remove as malhas duplicadas dos arquivos de animação, junta
   todas as `AnimationStack` como clipes nomeados sobre a malha base de
   `ryan gomes.fbx`, e exporta **um único GLB** com textura embutida.
   ⚠️ Blender **não está instalado** nesta máquina — instalar e registrar a versão
   usada antes de prosseguir.
2. **`FBX2glTF`** (facebookincubator) como alternativa CLI, se Blender for
   inviável. Converte 1:1, então a mesclagem de clipes fica por sua conta.

Carregamento em runtime do GLB: `moderngl-window` já traz loader nativo de
glTF 2.0 para geometria e materiais — usá-lo como primeira opção. **Não está
confirmado se esse loader cobre skinning/animação esquelética**; essa é a
questão Q1 da seção 4. Se não cobrir, ler os dados de animação com `pygltflib`
e aplicar o skinning em shader por conta própria.

**Rota de contingência** (só se D3 travar): `impasse` — fork ativo do PyAssimp em
cffi, com type hints, que lê FBX em runtime. É contingência porque o suporte a
animação esquelética FBX do Assimp tem inconsistências conhecidas e porque
converter offline mantém o custo fora do loop do jogo. Se recorrer a ela, registrar
o motivo em `docs/decisions.md`.

**D4 — Python 3.13 via `uv`.** O `python3` do sistema é 3.9 e não serve. Pinar com
`uv python pin 3.13` e usar `uv add` / `uv run` para tudo. Nunca `pip install` global.

## 4. Pesquisa obrigatória — apenas questões abertas

Não pesquisar "como usar PyGame" nem "boas práticas de jogos". Pesquisar as
lacunas concretas abaixo, cada uma com fonte citada em `docs/decisions.md`:

- **Q1.** O loader glTF 2.0 do `moderngl-window` suporta skinning/animação
  esquelética? Se não, como aplicar skinning de glTF em ModernGL: onde ficam as
  matrizes de junta (uniform buffer vs texture) e qual o limite prático de juntas
  por draw call. **Esta é a questão de maior risco do projeto** — resolvê-la
  primeiro, porque a resposta determina o desenho das fases 4 e 5.
- **Q2.** Qual API de `moderngl-window` integra com `pygame-ce` sem que a
  biblioteca assuma o controle do loop principal (precisamos do loop sob nosso
  controle para testabilidade).
- **Q3.** Convenção de eixos e escala: Mixamo/FBX exporta em centímetros com
  Y-up; confirmar o que o exportador glTF produz e onde aplicar a correção — uma
  vez, na conversão, e não espalhada pelo código.
- **Q4.** Blending entre clipes de animação (idle → walk → run): qual a abordagem
  mínima viável sem uma máquina de estados completa.

Regra de encerramento: 2 fontes independentes convergentes por questão, ou uma
fonte oficial. Se uma questão não fechar em 3 ciclos de busca, registrar como
não resolvida e escolher a opção mais simples — não travar.

## 5. Escopo

**Dentro:**
- Cenário branco com grid de referência e iluminação simples.
- **Um** personagem (`ryan gomes`) renderizado com textura.
- Movimentação: andar, correr, idle — com transição entre os clipes correspondentes.
- Câmera em terceira pessoa: segue o personagem, orbita com o mouse, com colisão
  de câmera **fora** do escopo.
- Pipeline de conversão de assets reprodutível por comando.

**Fora (não implementar, mesmo que pareça fácil):**
- Cenário `chicken_gun_fruzer_-_city.glb`, personagem `cop`, veículos.
- Combate, física de corpo rígido, IA, som, HUD, menus, rede.
- As animações Driving / Entering Car / Exiting Car / Punching / Kicking / Twist Dance
  devem ser **convertidas** (ficam disponíveis no GLB) mas **não** ligadas a controles.

## 6. Convenções de código

**Paradigma funcional, com a fronteira explícita.** Um jogo em tempo real tem
estado mutável e I/O por definição; "funcional" aqui significa uma regra concreta,
não um estilo:

- O núcleo é composto de **funções puras** `(estado, entrada, dt) -> estado`.
  Sem `self`, sem mutação in-place, sem leitura de relógio ou teclado lá dentro.
- Estado do jogo em `@dataclass(frozen=True, slots=True)`.
- **Efeitos colaterais vivem apenas na casca**: uma camada que lê entrada, chama o
  núcleo puro, e envia o estado resultante ao renderizador.
- Exceção declarada: buffers de GPU e arrays NumPy de vértices são mutados por
  performance. Isolar essas mutações em módulos marcados como impuros e documentar
  no topo do arquivo.

**Organização por domínio** (um diretório por responsabilidade, não por tipo de arquivo):

```
src/<projeto>/
  assets/      # conversão e carregamento de GLB
  render/      # ModernGL: contexto, shaders, malhas, skinning
  animation/   # clipes, amostragem de keyframes, blending
  camera/      # terceira pessoa
  input/       # mapeamento de teclado/mouse -> intenção
  core/        # estado do jogo + funções puras de update
  app/         # a casca: loop principal, wiring
tests/         # espelha a estrutura acima
tools/         # scripts de conversão (Blender headless)
```

**Testes com pytest**, escritos junto com o código, não depois:
- Toda função de `core/`, `animation/` e `camera/` é testável sem abrir janela.
- Testes de renderização, se existirem, ficam atrás de marcador `@pytest.mark.gpu`
  e não entram na suíte padrão.
- Cobertura mínima do núcleo puro: 80%.

## 7. Plano de execução com portões

Cada fase termina com um portão verificável. **Não avançar com portão vermelho.**

| Fase | Entrega | Portão |
|---|---|---|
| 0 | Ambiente `uv` + dependências + `docs/decisions.md` iniciado | `uv run python -c "import pygame, moderngl; print(pygame.version.ver)"` roda |
| 1 | Pesquisa Q1–Q4 registrada com fontes | `docs/decisions.md` tem 4 entradas com URL e data |
| 2 | Conversão FBX → GLB único, com clipes nomeados e textura embutida | comando de conversão reprodutível + GLB versionado + teste que abre o GLB e afirma nomes dos clipes |
| 3 | Janela + cenário branco + grid + malha estática em tela | screenshot ou frame capturado; testes verdes |
| 4 | Skinning: personagem em `Neutral Idle` animado | teste de amostragem de keyframe compara matrizes contra valores esperados |
| 5 | Entrada + câmera terceira pessoa + transição idle/walk/run | testes puros de câmera e de máquina de transição verdes |

## 8. Definition of Done

Executar e **todos** passarem antes de reportar concluído:

```bash
uv run pytest -q                       # zero falhas
uv run pytest --cov=src --cov-report=term-missing   # núcleo puro >= 80%
uv run ruff check .                    # zero erros
uv run ruff format --check .           # sem diff
uv run mypy src                        # zero erros
uv run python -m <projeto>             # abre janela, personagem animado, WASD move, mouse orbita
```

Se algum item falhar: corrigir. Não reportar "pronto com ressalvas" — reportar o
que quebrou e parar.

## 9. Limites

✅ **SEMPRE**
- Ler o arquivo-fonte imediatamente antes de gerar qualquer artefato derivado dele.
- Registrar toda decisão técnica com fonte em `docs/decisions.md`.
- Declarar explicitamente quando uma ferramenta não estiver disponível ou um teste falhar.

⚠️ **PERGUNTAR ANTES**
- Instalar qualquer coisa fora do `uv` (Blender, FBX2glTF, drivers).
- Trocar qualquer decisão D1–D4.
- Adicionar dependência não prevista.

🚫 **NUNCA**
- Commitar os `.fbx` originais convertidos como binários gerados sem o script que os gera.
- Escrever código de renderização antes do portão da fase 2 estar verde.
- Reportar uma etapa como concluída sem ter rodado os comandos da seção 8.

## 10. Artefatos persistentes

O prompt é descartável; os artefatos duram. Manter atualizados durante todo o
trabalho:

- `docs/decisions.md` — cada decisão técnica: questão, opções, escolha, fonte, data.
- `docs/pipeline-assets.md` — como reproduzir a conversão FBX → GLB do zero.
- `README.md` — como rodar e como testar, em comandos exatos.

---

## Fontes das decisões deste documento

Verificadas em 2026-07-23. As decisões D1–D4 derivam delas; contestá-las exige
apresentar fonte de autoridade equivalente ou superior.

- Inventário de assets (seção 2) — inspeção direta do filesystem: `du`, `strings`
  sobre os FBX binários, busca por assinatura PNG. Não é claim de terceiro.
- D1 (`pygame-ce`) — [pygame-community/pygame-ce](https://github.com/pygame-community/pygame-ce)
  e [Pygame vs. Pygame-CE API Differences](https://gist.github.com/davidpendergast/77e49f8028ce611ac478c38f77f9f72f).
- D2 (ModernGL + backend `pygame2`) — [moderngl-window 3.1.1, PyPI](https://pypi.org/project/moderngl-window/).
- D3 (FBX → glTF) — [facebookincubator/FBX2glTF](https://github.com/facebookincubator/FBX2glTF)
  e [Creating animated glTF characters with Mixamo and Blender (Don McCurdy)](https://www.donmccurdy.com/2017/11/06/creating-animated-gltf-characters-with-mixamo-and-blender/).
- Contingência (`impasse`) — [impasse no PyPI](https://pypi.org/project/impasse/).
- Estrutura deste prompt — *From Prompt to Process: a Process Taxonomy and
  Comparative Assessment of Frameworks Supporting AI Software Development Agents*,
  [arXiv:2606.04967](https://arxiv.org/abs/2606.04967) (taxonomia de seis dimensões:
  Specification, Context, Roles, Execution, Validation, Portability; achado central:
  *"the isolated prompt loses centrality"* — frameworks maduros apoiam-se em
  artefatos persistentes, contratos de trabalho e pontos de revisão humana);
  e [Spec-Driven Development with AI Coding Agents](https://zeroshot.ghost.io/spec-driven-development-with-ai-coding-agents/)
  (cinco componentes de uma spec: intenção, restrições, critérios de aceite,
  convenções, evidência).

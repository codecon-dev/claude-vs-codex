# claude-vs-codex

Comparação lado a lado de dois agentes de código construindo o mesmo tipo de jogo
a partir de prompts equivalentes.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `claude/` | Projeto construído com Claude Code — protótipo GTA-like em Python (pygame + OpenGL): locomoção, carro dirigível, arma, polícia e cidade. Veja [`claude/README.md`](claude/README.md). |
| `codex/` | Submodule apontando para [`thiagovictorino/cidade-5-linha-de-fuga`](https://github.com/thiagovictorino/cidade-5-linha-de-fuga) — projeto construído com Codex (JavaScript + Vite). |

## Clonando

A pasta `codex/` é um submodule Git, então clone com `--recurse-submodules`:

```bash
git clone --recurse-submodules https://github.com/codecon-dev/claude-vs-codex.git
```

Se já clonou sem a flag:

```bash
git submodule update --init --recursive
```

Para atualizar o `codex/` para o commit mais recente do repositório original:

```bash
git submodule update --remote codex
```

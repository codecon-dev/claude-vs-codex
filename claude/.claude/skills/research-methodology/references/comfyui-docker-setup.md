# ComfyUI Docker Setup — mmartial Pattern (Jun 2026)

> Preferência do usuário: `mmartial/comfyui-nvidia-docker`, NÃO ai-dock.
> Validado em 2026-06-14 — migração completa de ai-dock para mmartial.

## Por que mmartial, não ai-dock

| | ai-dock | mmartial |
|---|---|---|
| ComfyUI version | v0.2.2 (Set/2024, congelada) | Latest (clonada do GitHub a cada start) |
| CUDA | 12.1 | 12.9 (Ubuntu 24.04) |
| Python | 3.10 | 3.12 |
| Auth | Service Portal obrigatório (`WEB_ENABLE_AUTH=false`) | Sem auth, acesso direto |
| ComfyUI Manager | Não incluso | Built-in (auto-instala) |
| Package manager | pip | uv (mais rápido) |
| User isolation | root | UID/GID configurável (`WANTED_UID`, `WANTED_GID`) |
| Estrutura | Volume único | `run/` (código+venv) + `basedir/` (dados) |

## docker-compose.yml (padrão)

```yaml
comfyui:
  image: mmartial/comfyui-nvidia-docker:latest
  restart: always
  ports:
    - "8188:8188"
  volumes:
    - ./comfyui-run:/comfy/mnt        # código + venv (persiste)
    - ./comfyui-basedir:/basedir       # modelos + custom_nodes + output
  environment:
    - WANTED_UID=1000
    - WANTED_GID=1000
    - BASE_DIRECTORY=/basedir
    - SECURITY_LEVEL=normal
    - USE_UV=true
    - FORCE_CHOWN=yes                  # primeira execução: corrige permissões
  deploy:
    resources:
      reservations:
        devices:
          - capabilities: [gpu]
```

## Estrutura de diretórios

```
comfyui-run/          → /comfy/mnt (auto-gerenciado pelo init.bash)
  ├── ComfyUI/        (clone do GitHub)
  ├── venv/           (Python 3.12 + PyTorch + deps)
  └── HF/             (cache HuggingFace)

comfyui-basedir/      → /basedir (dados do usuário)
  ├── models/         (checkpoints, LoRAs, VAE, ControlNet, upscale)
  ├── custom_nodes/   (repositórios Git dos custom nodes)
  ├── input/          (imagens de entrada)
  ├── output/         (imagens geradas)
  └── user/           (workflows salvos, settings)
```

## Custom nodes — instalação de dependências

### Problema
O mmartial cria o venv em **runtime** (init.bash). Dependências Python dos custom nodes
(dlib, dill, matplotlib, gguf) precisam ser instaladas DENTRO do venv após sua criação.

### Solução: `/userscripts_dir/` Hook Nativo (mmartial init.bash linhas 921-928)

O init.bash do mmartial executa scripts de `/userscripts_dir/*.sh` após criar o venv
e instalar PyTorch+ComfyUI, mas ANTES de subir o ComfyUI. Este é o mecanismo correto
para instalar deps automáticas — sem entrypoint wrapper, sem permissões quebradas.

**Fluxo exato do init.bash (ordem):**
1. User switching (comfytoo → comfy)
2. Criação do venv (`/comfy/mnt/venv`)
3. Instalação de PyTorch + ComfyUI + Manager + HuggingFace Hub
4. **Execução de `/userscripts_dir/*.sh`** ← NOSSO HOOK
5. Execução de `/comfy/mnt/user_script.bash` (hook alternativo)
6. Início do ComfyUI

**Dockerfile (mínimo, sem entrypoint override):**
```dockerfile
FROM mmartial/comfyui-nvidia-docker:latest

# Dependência de sistema para compilar dlib
USER root
RUN apt-get update && apt-get install -y --no-install-recommends cmake \
    && rm -rf /var/lib/apt/lists/*
USER 1025
# Entrypoint NÃO sobrescrito — usamos o hook /userscripts_dir/ nativo
```

**docker-compose.yml (volume adicional):**
```yaml
volumes:
  - ./comfyui-run:/comfy/mnt
  - ./comfyui-basedir:/basedir
  - ./docker/userscripts:/userscripts_dir   # ← hook nativo do mmartial
```

**docker/userscripts/01-install-deps.sh:**
```bash
#!/bin/bash
set -e
echo "=== Instalando dependências dos custom nodes ==="
/comfy/mnt/venv/bin/pip install --no-cache-dir \
    dlib dill matplotlib gguf opencv-python scipy scikit-image
echo "=== Dependências concluídas ==="
```

### Pitfall: Entrypoint Wrapper NÃO funciona

A abordagem de sobrescrever o ENTRYPOINT com um wrapper (background init.bash + esperar
venv + pip install + wait) FALHA porque o init.bash faz user-switching:
1. O wrapper executa como `comfytoo` (UID 1025) ou outro usuário bootstrap
2. O init.bash faz `su comfy` para trocar de usuário
3. O wrapper perde o controle — não consegue esperar o venv porque está no usuário errado
4. `/bin/bash: /usr/local/bin/entrypoint-wrapper.sh: Permission denied` se o script
   não tiver permissão de execução para o usuário bootstrap

**NUNCA sobrescreva o entrypoint do mmartial.** Use o hook `/userscripts_dir/`.

### Pitfall: permissões do venv
Se os diretórios `comfyui-run/` e `comfyui-basedir/` foram criados com UID/GID diferente
do container, usar `FORCE_CHOWN=yes` na primeira execução. Remove depois de estabilizado.

### Pitfall: `apt-get` como non-root
A imagem mmartial roda como `comfytoo` (UID 1025). Para instalar pacotes de sistema
no Dockerfile, usar `USER root` antes do `RUN apt-get` e `USER 1025` depois.

### Pitfall: caminho do venv
O venv fica em `/comfy/mnt/venv`, NÃO em `/home/comfy/mnt/venv`.
O `COMFYUSER_DIR` é `/comfy` (não `/home/comfy`).

### Pitfall: scripts no `/userscripts_dir/` precisam de chmod +x
Scripts montados via volume precisam de permissão de execução no host. Após criar,
executar `chmod +x docker/userscripts/*.sh`. O init.bash faz `run_userscript`
que executa o script via bash — permissão de leitura basta se o script for
invocado como `bash script.sh`, mas o `chmod +x` previne surpresas.

## Troubleshooting

| Sintoma | Causa | Solução |
|---------|-------|---------|
| ComfyUI não sobe (timeout >5min) | Erro no init.bash | `docker logs` para ver o erro exato |
| "Permission denied" no venv | UID mismatch | `FORCE_CHOWN=yes` + recreate container |
| Custom nodes não aparecem | Deps faltando no venv | Verificar `docker exec -u 1000 ... /comfy/mnt/venv/bin/pip list` |
| "owned by unexpected user" | basedir/ com GID errado | `FORCE_CHOWN=yes` |
| Imagem não builda (apt-get lock) | `apt-get` sem `USER root` | Adicionar `USER root` antes do RUN |
| "Permission denied" no entrypoint wrapper | Wrapper incompatível com user-switching do init.bash | **Remover entrypoint override.** Usar hook `/userscripts_dir/` nativo |
| Script em `/userscripts_dir/` não executa | Falta `chmod +x` no host | `chmod +x docker/userscripts/*.sh` antes do build |
| `pip install` com Permission denied | `docker exec` roda como `comfytoo` (UID 1025) mas venv pertence a `comfy` (UID 1000) | Usar `docker exec -u 1000` para executar como usuário `comfy` |
| Custom nodes continuam com IMPORT FAILED após instalar deps | `SWITCHED_VENV=false` no restart → ComfyUI-Manager CLI fix é pulado | Deletar venv + `docker compose up -d --force-recreate` para forçar `SWITCHED_VENV=true` |
| `supervisorctl` não encontrado | mmartial NÃO usa supervisor — o init.bash inicia ComfyUI diretamente via `exec` | Para reiniciar: `docker exec -u 1000 ... kill $(pgrep -f "main.py")`. Docker restart policy (`restart: always`) traz o container de volta |

## Comportamento do init.bash em restarts

O init.bash do mmartial tem uma flag `SWITCHED_VENV` que controla se o ComfyUI-Manager
CLI fix é executado:

- **Primeiro start (venv novo):** `SWITCHED_VENV=true` → CLI fix roda → corrige custom nodes
- **Restart (venv reutilizado):** `SWITCHED_VENV=false` → CLI fix é PULADO → custom nodes
  que falharam no primeiro start (por deps ainda não instaladas) PERMANECEM quebrados

**Solução para forçar CLI fix:** deletar o venv antes do restart:
```bash
rm -rf comfyui-run/venv
docker compose up -d --force-recreate comfyui
```
Isso força `SWITCHED_VENV=true` e o CLI fix corrige todos os custom nodes.

### Como reiniciar o ComfyUI (sem parar o container)

O mmartial não usa supervisor. O init.bash inicia o ComfyUI como processo foreground.
Para reiniciar sem perder o container:

```bash
# Matar o processo Python do ComfyUI
docker exec -u 1000 <container> kill $(pgrep -f "main.py")
# O Docker restart policy (restart: always) reinicia o container
# O init.bash reutiliza o venv existente e sobe o ComfyUI novamente
```

**Pitfall:** `docker exec` sem `-u` roda como `comfytoo` (UID 1025).
Para operações que tocam o venv, usar `-u 1000` (usuário `comfy` dono do venv).

## Pitfall: `RealESRGAN_x2plus.pth` URL mudou

O release v0.2.2.4 não contém o arquivo (404, 9 bytes). URL correta:
```
https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth
```
Já `RealESRGAN_x4plus_anime_6B.pth` está disponível em v0.2.2.4 (18MB).

## Referências

- [mmartial/ComfyUI-Nvidia-Docker](https://github.com/mmartial/ComfyUI-Nvidia-Docker) — 1.7k★, Ubuntu 24.04 + CUDA 12.9
- [Kaouthia/ComfyUI-Docker](https://github.com/Kaouthia/ComfyUI-Docker) — abordagem alternativa com entrypoint.sh + REPOS array
- [OneUptime Guide (Fev 2026)](https://oneuptime.com/blog/post/2026-02-08-how-to-run-comfyui-in-docker-for-ai-image-generation/view) — exemplo com ai-dock

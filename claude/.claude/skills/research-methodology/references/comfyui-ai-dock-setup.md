# ai-dock ComfyUI Docker Setup

> Extracted from session 2026-06-14. Applies to ALL ai-dock images
> (ghcr.io/ai-dock/*) not just ComfyUI.

## Authentication Trap

ALL ai-dock images ship with `WEB_ENABLE_AUTH=true` by default.
This enables a Service Portal on port 1111 that wraps every web service
with a login page. Caddy reverse-proxies ALL HTTP requests to
`http://localhost:1111/login`.

If port 1111 is not exposed, the user is redirected to an unreachable
login page — effectively locking them out of the service.

### Fix

Add these environment variables:

```yaml
environment:
  - WEB_ENABLE_AUTH=false          # Disables Service Portal auth entirely
  - COMFYUI_PORT_HOST=8188         # Correct variable name (NOT COMFYUI_PORT)
```

**Credentials** (defaults, irrelevant when auth is disabled):
- `WEB_USER=user`
- `WEB_PASSWORD=password`

### Port Mapping

The ai-dock image uses Caddy internally. ComfyUI runs on an internal
port (often 18188) and Caddy proxies it to `COMFYUI_PORT_HOST` (default 8188).
Only the host port needs to be mapped:

```yaml
ports:
  - "8188:8188"
```

### Proxy Sidecar

If running a proxy container that calls ComfyUI, the proxy MUST have its
port explicitly mapped. `docker compose up -d` without `--force-recreate`
will NOT pick up new port mappings for already-running containers:

```yaml
comfyui-proxy:
  ports:
    - "5801:5801"
```

And force-recreate after adding ports:
```bash
docker compose up -d --force-recreate comfyui-proxy
```

## Environment Variables Reference

| Variable | Purpose | Default |
|----------|---------|---------|
| `WEB_ENABLE_AUTH` | Enable Service Portal auth | `true` |
| `WEB_USER` | Login username | `user` |
| `WEB_PASSWORD` | Login password | `password` |
| `COMFYUI_PORT_HOST` | ComfyUI web port | `8188` |
| `SERVICEPORTAL_PORT_HOST` | Service Portal port | `1111` |
| `COMFYUI_ARGS` | Extra ComfyUI CLI flags | — |
| `AUTO_UPDATE` | Auto-update ComfyUI on start | `false` |
| `HF_TOKEN` | HuggingFace token for gated models | — |

Source: `github.com/ai-dock/base-image/wiki/2.0-Environment-Variables`

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `302 → /login` on all endpoints | `WEB_ENABLE_AUTH=true` | Set `WEB_ENABLE_AUTH=false` |
| Port not accessible after compose up | Port not mapped or container not recreated | Add `ports:` block + `--force-recreate` |
| `COMFYUI_PORT` has no effect | Wrong variable name | Use `COMFYUI_PORT_HOST` |
| Internal port different from exposed | Caddy proxies internally | Expected; map only the host port |

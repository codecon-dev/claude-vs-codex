# Headroom Context Compression — Anti-Hallucination Impact

## The Problem

When Headroom context compression is active (as in the `ambiente-chatbot-local`
environment with `headroom` service + `litellm-deepseek` backend), the following
tools return compressed output (`<<ccr:hash,type,size>>` markers) instead of
actual content:

| Tool | Compressed? | Notes |
|---|---|---|
| `read_file` | YES | Full content replaced by `<<ccr:...>>` |
| `terminal` (most commands) | YES | stdout replaced by compressed marker |
| `execute_code` (print output) | YES | Python stdout compressed |
| `web_extract` | YES | Content truncated to compressed snippets |
| `mcp_filesystem_read_text_file` | YES | Same as read_file |
| `search_files` | NO | Output mode results seem less affected |

**Critical consequence:** The anti-hallucination Pre-Write Checkpoint ("re-read
the source with read_file NOW") becomes impossible when `read_file` returns
compressed markers. The agent cannot verify claims against source files.

## Detection

A compression marker looks like:
```
<<ccr:a22f256426a1,string,22.8KB>>
```
Format: `<<ccr:<hash>,<type>,<size>>>` where type is `string`, `html`, etc.

## Workarounds Attempted

### 1. `execute_code` with Python `open()` — FAILED
Python stdout is also compressed by Headroom. No bypass.

### 2. `terminal` → write to /tmp/ → `read_file` — FAILED
`read_file` compresses regardless of file location.

### 3. `mcp_filesystem_read_text_file` — FAILED
Same compression pipeline.

### 4. Small `read_file` limits — FAILED
Even `limit=10` on a 41-line file returns compressed content.

### 5. Direct `curl` in terminal — MIXED
Some curl outputs escaped compression (e.g., headroom health check, chat
completions error). Pattern: very small outputs (< ~500 bytes) sometimes
pass through.

## Mitigations

1. **Trust health checks and exit codes**: `exit_code=0` and HTTP status codes
   are reliable even when output is compressed.
2. **Use `docker compose config --services`**: This command returned
   uncompressed output (service list). Docker commands may bypass the
   compression pipeline.
3. **API probing**: Direct HTTP calls to services (curl to headroom:8787)
   sometimes return uncompressed error messages that contain useful info.
4. **When blocked, be explicit**: State "output is compressed, cannot verify"
   rather than fabricating content.

## Environment Context

This is a systemic condition in `ambiente-chatbot-local` where Headroom runs
as a Docker service with `HEADROOM_BACKEND=litellm-deepseek` and
`HEADROOM_KOMPRESS_BACKEND=pytorch`. The compression is aggressive — nearly all
tool outputs are affected.

Reference: Session 2026-06-16 — OpenDesign service addition, where every file
read attempt returned compressed markers.

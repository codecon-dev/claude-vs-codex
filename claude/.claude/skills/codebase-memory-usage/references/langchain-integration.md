# LangChain/LangGraph Integration for codebase-memory-mcp

How to compile codebase-memory-mcp from source and use it as an MCP server inside
LangChain/LangGraph applications via `langchain-mcp-adapters`.

## Prerequisites

- GCC or Clang with C11 support
- GNU Make
- Python 3.12+ with `uv` or pip

## 1. Clone and Build

```bash
git clone https://github.com/DeusData/codebase-memory-mcp
cd codebase-memory-mcp
make -f Makefile.cbm cbm
```

Binary lands at `build/c/codebase-memory-mcp` (~254 MB, contains 158 vendored tree-sitter
grammars). The build compiles ~140 `.c` grammar files, mimalloc, SQLite, LZ4, and Zstd.
Expect 2-5 minutes depending on CPU.

**Dependencies:** `gcc`, `make`. Optional: `libgit2` (auto-detected via pkg-config;
falls back to `git log` subprocess if absent).

**Clean build:** `make -f Makefile.cbm clean-c && make -f Makefile.cbm cbm`

## 2. Install Python Dependencies

```bash
uv add langchain-mcp-adapters mcp
# or: pip install langchain-mcp-adapters mcp
```

Key versions (June 2026): `langchain-mcp-adapters==0.3.0`, `mcp==1.28.0`.

## 3. Create the Adapter

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import Connection, StdioConnection

BIN = "/path/to/build/c/codebase-memory-mcp"

def build_config(repo_path: str, project: str = "my-project") -> dict[str, Connection]:
    conn: Connection = StdioConnection(
        transport="stdio",
        command=BIN,
        args=[],
        env={"CBM_PROJECT": project, "CBM_REPO_PATH": repo_path},
        cwd=repo_path,
    )
    return {"codebase-memory": conn}

async def get_tools(repo_path: str) -> list:
    config = build_config(repo_path)
    client = MultiServerMCPClient(config)
    return await client.get_tools()
```

### Critical Type Detail

The `connections` parameter of `MultiServerMCPClient.__init__` expects
`dict[str, Connection]`, where `Connection` is a union type:

```python
Connection = StdioConnection | SSEConnection | StreamableHttpConnection | WebsocketConnection
```

Using `StdioConnection` directly as the dict value type will fail type checking
because `dict` is invariant in its value type. Always annotate the dict as
`dict[str, Connection]` and use an explicit `Connection` variable:

```python
conn: Connection = StdioConnection(transport="stdio", ...)
return {"codebase-memory": conn}
```

### StdioConnection Required Fields

The `StdioConnection` TypedDict requires all of:
`transport`, `command`, `args`, `env`, `cwd`, `encoding`, `encoding_error_handler`, `session_kwargs`.

Only `transport` and `command` are functionally required; the others can be empty
dicts/lists/defaults.

## 4. Lifecycle Management

`MultiServerMCPClient` v0.3.0 does **not** support `async with` context manager.
The `__aexit__` method raises `NotImplementedError`. The MCP server process is
terminated when the client object is garbage-collected.

For explicit cleanup, use the lower-level session API:

```python
client = MultiServerMCPClient(config)
async with client.session("codebase-memory") as session:
    from langchain_mcp_adapters.tools import load_mcp_tools
    tools = await load_mcp_tools(session)
```

## 5. Smoke Test

```python
import asyncio
from pathlib import Path

async def test():
    repo = str(Path.cwd())
    tools = await get_tools(repo)
    names = [t.name for t in tools]
    assert len(tools) == 14, f"Expected 14 tools, got {len(tools)}: {names}"
    print(f"[V] {len(tools)} tools loaded: {names}")

asyncio.run(test())
```

Expected output: 14 tools including `index_repository`, `search_graph`,
`query_graph`, `trace_path`, `get_code_snippet`, `get_architecture`,
`search_code`, `list_projects`, `delete_project`, `index_status`,
`detect_changes`, `manage_adr`, `ingest_traces`, `get_graph_schema`.

## 6. Using with LangGraph

```python
from langgraph.prebuilt import create_react_agent
from langchain_openrouter import ChatOpenRouter

model = ChatOpenRouter(model="nex-agi/nex-n2-pro:free", temperature=0)
tools = await get_tools("/path/to/repo")
agent = create_react_agent(model, tools)
result = await agent.ainvoke({"messages": ["What functions call HandleTransaction?"]})
```

The server process starts on first tool invocation and stays alive for the
agent's lifetime.

## Pitfalls

1. **Binary path must be absolute.** `StdioConnection` does not resolve
   relative paths. Use `Path(...).resolve()`.

2. **`CBM_REPO_PATH` env var controls which repo the server indexes on
   startup.** Set it to the absolute path of the repo you want to query.

3. **First connection incurs indexing time.** The server indexes the repo
   on first tool use if not already indexed. Large repos can take minutes.
   Pre-index with `index_repository` tool or run a warmup query.

4. **Server process stays alive.** Each `MultiServerMCPClient` instance
   spawns a subprocess that stays alive until the client is GC'd. In
   long-running apps, reuse the client.

5. **`encoding_error_handler` key error.** The StdioConnection TypedDict
   requires `encoding_error_handler` as a key. Pass it even if empty string.

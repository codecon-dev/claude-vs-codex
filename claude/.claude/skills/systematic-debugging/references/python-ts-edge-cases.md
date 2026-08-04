# Python/TypeScript Runtime Edge Cases Catalog

Discovered during multi-pass audit of turbovec OpenCode tools (2026-05-28).
Each entry is a **verified** edge case — tested, not assumed.

---

## Python: fnmatch does NOT support `**` (globstar)

```python
from fnmatch import fnmatch
fnmatch("README.md", "**/*.py")   # False ← WRONG
fnmatch("main.py", "**/*.py")     # False ← WRONG
fnmatch("src/app.py", "**/*.py")  # True
fnmatch("main.py", "*.py")        # True (works without **)
```

**Fix:** Strip `**` prefix, match suffix against each path component manually.
**Impact:** Any file-discovery function using `fnmatch` with `**/*.ext` patterns
misses root-level files.

## Python: fnmatch only checks first path component for directory patterns

```python
fnmatch("src/dist/file.js", "dist")  # False ← only checks "src"
```

**Fix:** Iterate ALL path components, not just `parts[0]`.

## Python: isinstance(x, list) misses tuples

```python
scope = ("MyClass", "method")  # from in-memory dataclass
isinstance(scope, list)        # False ← tuple not list
isinstance(scope, (list, tuple))  # True
```

**Common scenario:** JSON serialization converts tuple→list, so save/load cycle
"fixes" the bug. In-memory operations lose the data silently.

**Fix:** Always use `isinstance(x, (list, tuple))` when accepting sequences.

## Python: tree-sitter decorated_definition ≠ function_definition

```python
# tree-sitter node types for Python:
# @decorator\ndef foo():  → node.type = "decorated_definition"
# def foo():             → node.type = "function_definition"
```

"decorated_definition" does NOT contain "function", so substring checks like
`"function" in node_type` fail. Must handle explicitly.

## Python: tree-sitter preamble off-by-one

```python
# AST children: import(L0), import(L1), function(L3-L4)
preamble_end = 1  # last non-chunk node's end_point[0] (0-indexed)

lines[:preamble_end]      # Only L0 — WRONG, misses L1
lines[:preamble_end + 1]  # L0 + L1 — CORRECT
```

`end_point[0]` is 0-indexed and INCLUSIVE. `lines[:N]` is exclusive.
Must use `preamble_end + 1` for slicing, and `end_line = preamble_end + 1`
for 1-indexed line numbers.

## Python: sentence-transformers embed_batch with empty list

```python
model.encode([], show_progress_bar=False).shape  # (0,) ← 1D, not 2D
model.encode(["test"]).shape                     # (1, 1024)
```

Empty list returns 1D array. Passing this to `add_with_ids(vectors, ids)`
would fail because shape doesn't match `(n, dim)`.

## Python: sentence-transformers get_sentence_embedding_dimension deprecated

```python
# Old (deprecated, emits FutureWarning):
model.get_sentence_embedding_dimension()  # 1024

# New:
model.get_embedding_dimension()  # 1024
```

**Fix:** Try new name first, fall back to old name, then encode(["test"]).

## Python: tree-sitter child.text can be None

```python
for child in node.children:
    child.text  # Can be None for error nodes
    child.text.decode("utf-8")  # Crashes if None
```

**Fix:** `raw = child.text; return raw.decode("utf-8") if raw is not None else None`

## Python: json.loads crashes on malformed lines

```python
json.loads("NOT JSON")  # JSONDecodeError
json.loads('{"file": "t.py"}').pop("id")  # KeyError
```

When loading JSONL line-by-line, wrap each line in try/except:
```python
try:
    entry = json.loads(line)
    id_val = int(entry.pop("id"))
except (json.JSONDecodeError, KeyError, ValueError):
    continue  # skip corrupted line
```

## Python: Non-atomic file writes

```python
# BAD — crash mid-write = partial file
with open(path, "w") as f:
    f.write(data)

# GOOD — atomic write
tmp = path.with_suffix(".tmp")
tmp.write_text(data)
tmp.rename(path)  # atomic on POSIX
```

## Python: tree-sitter Parser(Language) vs Parser().parse()

```python
# tree-sitter >= 0.22:
parser = Parser(Language(language_module.language()))
tree = parser.parse(source.encode("utf-8"))
```

The `Language()` wrapper is required. Passing the raw pointer fails silently.

## TypeScript: Bun.$ throws on non-zero exit

```typescript
// Bun.$ throws ShellError on non-zero exit code
// ShellError has: stderr, stdout, exitCode
try {
  const result = await Bun.$`python3.13 script.py`.text()
} catch (e: unknown) {
  const err = e as { stderr?: string; message?: string }
  return `Error: ${err.stderr || err.message || String(e)}`
}
```

Without try/catch, the tool crashes and returns an opaque error to the LLM.

## Python: k validation in vector search

```python
# turbovec passes k to C backend
index.search(query, k=-1)  # OverflowError: can't convert negative int to unsigned
index.search(query, k=0)   # Returns empty (OK but unexpected)
index.search(query, k=999) # Returns fewer results than k (OK)
```

**Fix:** Guard `if k <= 0: return empty` before calling search.

## Python: os.walk followlinks=False (default) prevents symlink loops

```python
# Default is safe — doesn't follow symlinks into loops
for dirpath, dirnames, filenames in os.walk(root):  # safe
    ...

# DANGEROUS — can infinite loop on symlink cycles
for dirpath, dirnames, filenames in os.walk(root, followlinks=True):  # risky
    ...
```

## Python: Level/mode default mismatch in CLI tools

```python
# BUG: level defaults to "chunk" even when mode is "file"
level = sys.argv[6] if len(sys.argv) > 6 else "chunk"

# FIX: level should match mode
level = sys.argv[6] if len(sys.argv) > 6 else ("file" if mode == "file" else "chunk")
```

When CLI tools have interdependent parameters, defaults must be consistent.

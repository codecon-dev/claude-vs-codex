# File Reorganization — Import Update Patterns (Jun 2026)

## When Reorganizing Python Modules

### Step 1: Create directory structure FIRST
```bash
mkdir -p package/{sub1,sub2}
touch package/sub1/__init__.py
```

### Step 2: Move files with git mv
```bash
git mv old_path.py package/sub/old_path.py
```

### Step 3: Update ALL imports with a script

Key pattern: the script must handle 5 import styles:
```python
MOVES = {"old.module": "new.module", ...}

# Style 1: from X import Y
# Style 2: from X.Y import Z  
# Style 3: import X.Y as Z
# Style 4: from X import Y as cfg (import alias)
# Style 5: __import__("module_name")
```

### Step 4: Fix special cases manually

- `from X import config as cfg` → `from X.core import config as cfg`
- `from X.config import Y` → `from X.core.config import Y`
- Auto-update scripts often miss these because they involve `import ... as` with partial paths

### Step 5: Verify

```bash
grep -rn "from projeto_glauco\.config import" src/  # should return nothing
uv run ruff check --fix src/  # auto-fix import sorting
uv run pytest tests/ -q      # verify nothing broke
```

### Common Failure Modes

1. **`pipeline_logger` not moved** — if a file stays flat while others move, regex may incorrectly prefix it
2. **Double-prefixing** — `projeto_glauco.core.core.config` from running update script twice
3. **`from collections.abc import Sequence`** — ruff UP037 prefers this over `from typing import Sequence`
4. **`pyproject.toml` per-file-ignores** — paths must use NEW file locations

# Sub-Section Numbering Verification Script

## When to Use

After any document edit that inserts, removes, or renumbers sections in a multi-section
markdown document. Particularly after multi-round CRITIC + Reflexion passes that add new
sections (triggering cascade renumbering). Use this to verify that all sub-section numbers
(`### N.M`) are consistent with their parent section numbers (`## N.`).

## The Script

```python
from hermes_tools import read_file

path = "<document-path>"
content = read_file(path, limit=2000)

lines = content['content'].split('\n')
issues = []

for i, line in enumerate(lines, 1):
    line_s = line.strip()
    # Only check ### sub-sections
    if line_s.startswith('### ') and not line_s.startswith('#### '):
        parts = line_s.split()
        if parts[1] and '.' in parts[1]:
            sub_num = parts[1]
            # Find parent section by walking backwards
            parent_num = None
            for j in range(i-1, 0, -1):
                pline = lines[j-1].strip()
                if pline.startswith('## ') and not pline.startswith('### '):
                    pnum = pline.split()[1].rstrip('.')
                    try:
                        int(pnum)
                        parent_num = pnum
                        break
                    except ValueError:
                        pass
            if parent_num:
                expected_prefix = f"{parent_num}."
                if not sub_num.startswith(expected_prefix):
                    issues.append(f"Line {i}: '{line_s[:60]}...' — sub-num {sub_num} should start with {expected_prefix}")

if issues:
    print(f"Found {len(issues)} sub-section numbering issues:")
    for iss in issues:
        print(f"  {iss}")
else:
    print("All sub-section numbers consistent with parent sections.")

print(f"\nTotal lines: {len(lines)}")
```

## Usage Pattern

Run via `execute_code` after any series of section insertions or renumberings. The script
traverses all lines, finds `### N.M` sub-sections, and compares `N` against the nearest
`## N.` parent section. Reports any mismatches with line numbers for targeted patching.

## Pitfall: Section Numbering Cascade

When inserting a new top-level section (e.g., between sections 2 and 3), ALL subsequent
sections AND their sub-sections must be renumbered. A single missed sub-section number
creates structural inconsistency that readers will notice. This script catches all
instances automatically.

## Validated In

Session 2026-06-15: Consulting document audit (v1.1→v2.1, 3 CRITIC+Reflexion rounds).
After inserting new Section 3 (Productization), sections 3→10 became 4→11, requiring
renumbering of 12 sub-sections across sections 5, 7, 8, and 9. Script found 0 remaining
issues after batch patching, confirming consistency.

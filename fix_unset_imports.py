#!/usr/bin/env python3
"""Add the ``Unset`` import that openapi-python-client leaves out of some generated modules.

Usage:
  python fix_unset_imports.py <package dir> [<package dir> ...]

e.g. ``python fix_unset_imports.py veeam_365/v8``. Run after every generation.

For an operation whose request body has more than one content type (``/token`` takes both
form data and JSON), the generator annotates ``body`` as ``... | Unset`` but imports only
``UNSET`` from ``types``. The annotation is evaluated when the module loads, so importing it
raises NameError. Already-fixed files are left alone, so it is safe to run repeatedly.
"""

import re
import sys
from pathlib import Path

TYPES_IMPORT = re.compile(r"^from (\.+)types import (.+)$", re.MULTILINE)
USES_UNSET = re.compile(r"\bUnset\b")


def fix_file(path: Path) -> bool:
    """Fix one module. Returns True if it changed."""
    text = path.read_text(encoding="utf-8")
    if not USES_UNSET.search(text):
        return False

    imports = TYPES_IMPORT.findall(text)
    if len(imports) != 1:
        raise RuntimeError(
            f"{path}: uses Unset but has {len(imports)} imports from types"
        )
    dots, names = imports[0]
    if "(" in names:
        raise RuntimeError(f"{path}: parenthesised types import is not handled")
    current = [name.strip() for name in names.split(",")]
    if "Unset" in current:
        return False

    # The generator's own order: constants first, then names, as in `UNSET, Response, Unset`.
    fixed = ", ".join(
        sorted([*current, "Unset"], key=lambda name: (not name.isupper(), name))
    )
    text = TYPES_IMPORT.sub(f"from {dots}types import {fixed}", text, count=1)
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    for arg in sys.argv[1:]:
        root = Path(arg)
        if not (root / "types.py").is_file():
            print(f"{root}: not a generated package (no types.py)")
            return 1
        changed = [
            p
            for p in sorted(root.rglob("*.py"))
            if p.name != "types.py" and fix_file(p)
        ]
        print(f"{root}: added Unset import to {len(changed)} module(s)")
        for path in changed:
            print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

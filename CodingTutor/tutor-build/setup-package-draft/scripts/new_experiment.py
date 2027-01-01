"""Make a new experiment folder in the Tutor workspace: the template plus the shipped board library.

Usage, from the Tutor workspace (the script finds the workspace from its own location: ``.tutor-support/scripts/`` is two levels
below it):

```
python3 .tutor-support/scripts/new_experiment.py <name> [--no-lib]
```

It copies ``projects/_new-experiment/`` to ``projects/<name>/`` and the shipped ``.tutor-support/board-lib/`` into
``projects/<name>/lib/``, so the folder is self-contained: copying its ``lib/`` and ``code.py`` to the board by hand runs it.
It never overwrites: an existing ``projects/<name>/`` ends the run. The settings file is not edited here: an experiment with its
own ``.py`` libraries needs its ``lib/`` added to ``python.analysis.extraPaths`` in ``.vscode/settings.json`` by hand.

Standard library only; Python 3.9 or later.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from typing import List, Optional

TEMPLATE_NAME = "_new-experiment"
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


def default_workspace() -> Path:
    """The workspace folder: two levels above this script's folder (``.tutor-support/scripts/``)."""
    return Path(__file__).resolve().parents[2]


def new_experiment(workspace: Path, name: str, with_lib: bool = True) -> Path:
    """Create ``projects/<name>/`` in ``workspace`` and return its path; raise ValueError for a bad name or a missing piece."""
    if not NAME_PATTERN.match(name):
        raise ValueError(f"not a usable experiment name: {name!r} (letters, digits, - and _; starting with a letter or digit)")
    template = workspace / "projects" / TEMPLATE_NAME
    board_lib = workspace / ".tutor-support" / "board-lib"
    if not template.is_dir():
        raise ValueError(f"template folder missing: projects/{TEMPLATE_NAME}/")
    if with_lib and not board_lib.is_dir():
        raise ValueError("shipped library missing: .tutor-support/board-lib/")
    target = workspace / "projects" / name
    if target.exists():
        raise ValueError(f"projects/{name}/ already exists; nothing was changed")
    ignore = shutil.ignore_patterns("__pycache__", ".DS_Store", "._*", "*.pyc")
    shutil.copytree(template, target, ignore=ignore)
    if with_lib:
        shutil.copytree(board_lib, target / "lib", ignore=ignore)
    return target


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point; returns the exit code."""
    parser = argparse.ArgumentParser(description="Make a new experiment folder from the template.")
    parser.add_argument("name", help="the new folder's name under projects/")
    parser.add_argument("--no-lib", action="store_true", help="do not copy the shipped board library into lib/")
    parser.add_argument("--workspace", type=Path, default=None, help="the Tutor workspace (default: found from this script's location)")
    args = parser.parse_args(argv)
    workspace = (args.workspace or default_workspace()).resolve()
    try:
        target = new_experiment(workspace, args.name, with_lib=not args.no_lib)
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    count = sum(1 for p in target.rglob("*") if p.is_file())
    print(f"made projects/{args.name}/ ({count} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

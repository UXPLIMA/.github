"""Write or check the files every UXPLIMA repository keeps identical to this one.

    python tools/sync.py --write [--plugin] <repo-root>
    python tools/sync.py --check [--plugin] <repo-root>

`--plugin` adds the files every plugin repository keeps identical: its AGENTS.md, CLAUDE.md and the shared pages
of its docs. `--check` prints each drifted path and exits 1 when any file differs or is missing.
"""

from __future__ import annotations

import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent

# Canonical path in this repository -> path in a synced repository.
SHARED: dict[str, str] = {
    "docs/internals/uxm-conventions.md": "docs/internals/uxm-conventions.md",
    "shared/.editorconfig": ".editorconfig",
    "shared/.gitattributes": ".gitattributes",
}

# The same in every plugin repository, on top of SHARED.
PLUGIN: dict[str, str] = {
    "shared/plugin/AGENTS.md": "AGENTS.md",
    "shared/plugin/CLAUDE.md": "CLAUDE.md",
    "shared/plugin/docs/README.md": "docs/README.md",
    "shared/plugin/docs/operations/development.md": "docs/operations/development.md",
}


def _files(plugin: bool) -> dict[str, str]:
    return {**SHARED, **PLUGIN} if plugin else dict(SHARED)


def write(target: Path, plugin: bool = False) -> None:
    for source, destination in _files(plugin).items():
        path = target / destination
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((SOURCE_ROOT / source).read_bytes())


def drifted(target: Path, plugin: bool = False) -> list[str]:
    return [
        destination
        for source, destination in _files(plugin).items()
        if not (target / destination).is_file()
        or (target / destination).read_bytes() != (SOURCE_ROOT / source).read_bytes()
    ]


def main(argv: list[str]) -> int:
    plugin = "--plugin" in argv
    args = [a for a in argv if a != "--plugin"]
    if len(args) != 2 or args[0] not in ("--write", "--check"):
        print("usage: sync.py --write|--check [--plugin] <repo-root>", file=sys.stderr)
        return 2
    target = Path(args[1])
    if args[0] == "--write":
        write(target, plugin)
        return 0
    paths = drifted(target, plugin)
    for path in paths:
        print(f"{path}: differs from UXPLIMA/.github")
    return 1 if paths else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

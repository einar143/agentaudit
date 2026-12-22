"""Read which packages a project's npm lockfile pins."""

from __future__ import annotations

import json
from pathlib import Path

from agentaudit.parsers import ParseError

# npm reads the shrinkwrap first when both files exist.
LOCKFILE_NAMES = ("npm-shrinkwrap.json", "package-lock.json")
EDITOR_DIRS = frozenset({".cursor", ".vscode"})
_PREFIX = "node_modules/"


def find_npm_lock(config: Path) -> Path | None:
    """Return the lockfile of the project a config belongs to, if there is one."""
    if config.name == "claude_desktop_config.json":
        return None  # user-level config, not tied to a project
    root = config.resolve().parent
    if root.name in EDITOR_DIRS:
        root = root.parent
    for name in LOCKFILE_NAMES:
        if (root / name).is_file():
            return root / name
    return None


def parse_npm_lock(path: Path) -> frozenset[str]:
    """Return the names of the top-level packages in a v2 or v3 lockfile."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError) as exc:
        raise ParseError(f"cannot read file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ParseError(f"invalid JSON at line {exc.lineno}: {exc.msg}") from exc

    packages = data.get("packages", {}) if isinstance(data, dict) else None
    if not isinstance(packages, dict):
        raise ParseError("not an npm lockfile")

    names = set()
    for key, entry in packages.items():
        name = key.removeprefix(_PREFIX)
        if name == key or _PREFIX in name or not isinstance(entry, dict):
            continue
        # An aliased install is stored under the alias; `name` holds the real package.
        names.add(str(entry.get("name", name)))
    return frozenset(names)

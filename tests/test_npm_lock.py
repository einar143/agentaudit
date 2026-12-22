import json
from pathlib import Path

import pytest

from agentaudit.engine import scan
from agentaudit.parsers import ParseError
from agentaudit.parsers.npm_lock import find_npm_lock, parse_npm_lock

FIXTURES = Path(__file__).parent / "fixtures" / "AA001"
BARE = {"mcpServers": {"s": {"command": "npx", "args": ["-y", "pkg"]}}}
LOCK = {"lockfileVersion": 3, "packages": {"node_modules/pkg": {"version": "1.0.0"}}}


def write(path: Path, data: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_bare_npx_name_pinned_by_the_lockfile_is_clean():
    result = scan(FIXTURES / "good-lockfile")
    assert not result.errors
    assert result.findings == []


def test_lockfile_does_not_excuse_launches_that_ignore_it():
    result = scan(FIXTURES / "bad-lockfile")
    assert sorted(f.location for f in result.findings) == [
        "mcpServers.dlx",
        "mcpServers.latest-tag",
        "mcpServers.nested-only",
        "mcpServers.not-in-lockfile",
    ]


def test_editor_config_uses_the_project_root_lockfile(tmp_path):
    write(tmp_path / ".cursor" / "mcp.json", BARE)
    write(tmp_path / "package-lock.json", LOCK)
    assert scan(tmp_path).findings == []


def test_desktop_config_ignores_a_neighbouring_lockfile(tmp_path):
    config = write(tmp_path / "claude_desktop_config.json", BARE)
    write(tmp_path / "package-lock.json", LOCK)
    assert find_npm_lock(config) is None
    assert len(scan(tmp_path).findings) == 1


def test_broken_lockfile_is_reported_and_excuses_nothing(tmp_path):
    write(tmp_path / ".mcp.json", BARE)
    (tmp_path / "package-lock.json").write_text("{not json", encoding="utf-8")
    result = scan(tmp_path)
    assert [e.file.name for e in result.errors] == ["package-lock.json"]
    assert len(result.findings) == 1


def test_shrinkwrap_wins_over_package_lock(tmp_path):
    config = write(tmp_path / ".mcp.json", BARE)
    write(tmp_path / "package-lock.json", LOCK)
    shrinkwrap = write(tmp_path / "npm-shrinkwrap.json", LOCK)
    assert find_npm_lock(config) == shrinkwrap.resolve()


def test_alias_is_recorded_under_its_real_name(tmp_path):
    lock = write(
        tmp_path / "package-lock.json",
        {"packages": {"node_modules/alias": {"name": "real", "version": "1.0.0"}}},
    )
    assert parse_npm_lock(lock) == {"real"}


@pytest.mark.parametrize("data", [[], {"packages": []}])
def test_wrong_shape_is_a_parse_error(tmp_path, data):
    with pytest.raises(ParseError):
        parse_npm_lock(write(tmp_path / "package-lock.json", data))

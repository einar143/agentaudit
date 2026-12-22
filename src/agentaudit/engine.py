"""Scan pipeline: discover -> parse -> run rules."""

from __future__ import annotations

from pathlib import Path

from agentaudit.discovery import discover_mcp_configs
from agentaudit.model import McpServer, ScanError, ScanResult, ScanTarget
from agentaudit.parsers import ParseError
from agentaudit.parsers.mcp_config import parse_mcp_config
from agentaudit.parsers.npm_lock import find_npm_lock, parse_npm_lock
from agentaudit.rules import all_rules


def scan(path: Path) -> ScanResult:
    target = ScanTarget()
    result = ScanResult()

    for config in discover_mcp_configs(path):
        result.files_scanned += 1
        try:
            servers = parse_mcp_config(config)
        except ParseError as exc:
            result.errors.append(ScanError(file=config, message=str(exc)))
            continue
        _attach_npm_lock(servers, config, result)
        target.servers.extend(servers)

    for rule in all_rules():
        result.findings.extend(rule.check(target))

    result.findings.sort(key=lambda f: (-f.severity.rank, str(f.file), f.location, f.rule_id))
    return result


def _attach_npm_lock(servers: list[McpServer], config: Path, result: ScanResult) -> None:
    """Record what the project's lockfile pins. A broken lockfile pins nothing."""
    lockfile = find_npm_lock(config)
    if lockfile is None:
        return
    try:
        packages = parse_npm_lock(lockfile)
    except ParseError as exc:
        result.errors.append(ScanError(file=lockfile, message=str(exc)))
        return
    for server in servers:
        server.project_npm_packages = packages

# agentaudit

Can the code your MCP servers run change without anyone editing the config?
agentaudit is a static scanner that answers that one question.

> Early skeleton. One rule so far.

## Why

An MCP config launches executables with your privileges. Many entries use `npx`
or `uvx`, which can download code at launch. You review the config once, but what
it runs can change later: a new release, a moved tag, or a new version of a
dependency several levels down.

Pinning `some-server@1.4.2` closes only the first of those gaps. The goal is to
tell three states apart:

| State | Meaning |
|---|---|
| floating | The server itself can change. |
| pinned | The server is fixed, but its dependencies can change. |
| locked | The server and its dependencies are fixed. |

Today agentaudit reports floating packages only. A clean scan does not yet mean
locked. Permissions, prompt injection, secrets and hooks are out of scope.

## Usage

```bash
uv sync
uv run agentaudit scan path/to/project
uv run agentaudit scan path/to/project --format json
uv run agentaudit rules
```

Exit codes: `0` clean, `1` findings, `2` a file could not be parsed.

## Rules

| ID | Severity | Detects |
|---|---|---|
| [AA001](docs/rules/AA001.md) | high | MCP server launched from an unpinned package |

## Development

```bash
uv run pytest
uv run ruff check .
```

See `CONTRIBUTING.md` for the architecture and the rule contract, and `BACKLOG.md`
for what is next.

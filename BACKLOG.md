# Backlog

One question decides what belongs here: **can the code an MCP server runs change
without anyone editing the config?**

Ordered. Each item is under an hour. A rule is done only when the contract in
`CONTRIBUTING.md` is met (detector, fixtures, tests, doc).

## Foundations

- [ ] **GitHub Actions CI.** Open a PR for the existing `ci/github-actions`
      branch. Done: `ruff` and `pytest` run on push and PR.
- [ ] **Launch state in the model.** Give each server a state: `floating`,
      `pinned`, `locked` or `unknown`. `pinned` means the dependencies were not
      shown to be fixed. Done: AA001 uses it and the JSON report includes it.
- [ ] **Show the state of every server in the terminal report,** including
      servers with no finding. Done: a pinned server no longer looks fully safe.

## Launch rules (AA0xx)

- [ ] **AA003 server launched from a remote script.** `curl | sh`, `iwr | iex`
      and similar in a server command.
- [ ] **AA004 server launched from a git URL without a commit pin.** A branch or
      tag can move; a full commit hash cannot.
- [ ] **AA005 container image without a digest.** `docker run image:tag` can
      change; `image@sha256:...` cannot.
- [ ] **AA002 plain-HTTP server URL.** Remote server over `http://` to a
      non-loopback host, where responses can be changed in transit.

## Lockfiles

- [ ] **Unwrap `sh -c "npx ..."`** so wrapped launches are checked too.
- [ ] **Read `pnpm-lock.yaml`, `yarn.lock` and `bun.lock`.** First confirm which
      runners use the installed copy, as was done for `npx`.
- [ ] **Recognize locked launches.** `uv run --frozen` with a `uv.lock`, and
      `node node_modules/...` with an npm lockfile.

## Proof (`--resolve`, opt-in network)

- [ ] **npm: list what can change.** Resolve a pinned package from registry
      metadata without installing it. Done: reports the number of dependencies
      and whether the package ships a shrinkwrap.
- [ ] **npm: list what has changed.** Compare today's resolution with the one at
      publish time. Done: prints each dependency's old and new version.
- [ ] **The same two reports for `uvx`.**

## Evidence

- [ ] **Corpus run.** Scan public repos with MCP configs, check every finding by
      hand, and publish the hit rate and false positives per rule.

## Reporting

- [ ] **Line numbers in findings.** Done: AA001 findings point at `file:line`.
- [ ] **SARIF reporter.** Done: output loads in GitHub code scanning.
- [ ] **Inline suppression with a reason.** Done: suppressed findings are counted
      but not reported.

## Out of scope

Dropped on 2026-12-22 because other tools already cover them: permission rules,
skills and prompt injection, hardcoded secrets, hooks, and toxic combinations.

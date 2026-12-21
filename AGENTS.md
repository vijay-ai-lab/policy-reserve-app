# Agent instructions

This file is guidance. The real controls are enforced elsewhere (permissions, protected paths,
required checks), so following this file keeps your PRs from being rejected; it does not grant access.

## Stack
Python 3.12, src layout (`src/policy_reserve`), pytest, ruff. Synthetic data only.

## Commands
- `make verify` runs lint, format check, tests and the coverage gate. Run it before every push.

## Rules
- Work only from a linked intent issue. Criterion k of issue N needs a test function named `test_acN_k_*`.
- Keep PRs under 400 changed lines and focused on the issue.
- Do not edit protected paths: `.github/`, `tests/oracles/`, `tools/`, `pyproject.toml`,
  `requirements-dev.lock`, `Makefile`, `AGENTS.md`,
  and every other path listed in `.github/CODEOWNERS`. If a change there seems needed, say so in the
  PR description and stop.
- Do not add a dependency without stating why in the PR description.
- No network calls, no secrets, no real data.
- Never claim tests passed. CI decides.

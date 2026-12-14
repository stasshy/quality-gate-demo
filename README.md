# quality-gate-demo

A demo project for the shared **[quality gate](https://github.com/stasshy/quality-gate)**: every pull request
into `main` is checked for Python, C++ and TypeScript/React code quality, then accepted or blocked.

This repository contains no gate code. It only calls the shared gate:

```yaml
# .github/workflows/quality-gate.yml
jobs:
  gate:
    uses: stasshy/quality-gate/.github/workflows/gate.yml@v1
    secrets:
      AI_API_KEY: ${{ secrets.GEMINI_KEY }}
```

## What happens on a pull request

```mermaid
flowchart TD
    PR["Pull request opened"] --> D["Detect changed languages"]
    D --> PY["Python<br/>ruff, mypy, vulture"]
    D --> TS["TypeScript/React<br/>ESLint, tsc, Prettier, knip"]
    D --> CPP["C++<br/>clang-tidy, clang-format, cppcheck"]
    D --> X["Cross-language<br/>lizard, jscpd, Semgrep, gitleaks, PR checks"]
    D --> DEP["Dependencies and CodeQL"]
    PR --> AI["AI review (PR-Agent)<br/>semantic rules, comments only"]
    PY --> C["Decision<br/>changed lines only, Warn or Block"]
    TS --> C
    CPP --> C
    X --> C
    DEP --> C
    C --> R["Inline comments + summary<br/>check passes or blocks the merge"]
```

## Project layout

| Folder | Language | Notes |
| --- | --- | --- |
| `src/orders/`, `tests/` | Python | pricing helpers and their tests |
| `cpp/` | C++ (CMake) | discount library, follows the team C++ conventions |
| `web/` | TypeScript/React | price formatting and a `PriceTag` component |

## Files that configure the gate

| File | Purpose |
| --- | --- |
| `.github/workflows/quality-gate.yml` | Calls the shared gate (the only workflow file) |
| `quality-gate.yml` | Project settings: `enforce`, where each language lives, rule overrides |
| `AGENTS.md`, `CLAUDE.md` | The rules in short form for AI coding tools |
| `.github/copilot-instructions.md` | The same rules for Copilot review |
| `.pre-commit-config.yaml`, `.clang-format` | Local formatting and secret checks before each commit |

All of these except `quality-gate.yml` are generated from the rules with one command (see the gate repo).

## Setup

1. Repository secret `GEMINI_KEY` (Settings → Secrets and variables → Actions) for the AI review.
2. Settings → Actions → General: allow all actions; workflow permissions read and write.
3. Settings → Branches → rule for `main` → require the **gate / decision** check.
4. Optional, locally: `pip install pre-commit && pre-commit install`.

## Try it

Open a PR from `feature/all-languages`: it breaks rules in all three languages on purpose. The gate blocks it
and explains every finding. Or make your own branch, add a `print()` or a `console.log()`, and open a PR.

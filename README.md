# quality-gate-demo

A working example of a two-layer PR quality gate in GitHub Actions.

| Layer | What it checks | Tools | Can block? |
| --- | --- | --- | --- |
| Static | line length (100), single quotes, formatting, naming, Google docstrings, complexity, parameters, exception handling, debug prints, TODOs, magic numbers, types, tests | ruff, mypy, pytest | Yes |
| Contextual | PR size, file length and legacy growth, source changed without tests, new dependencies | `tools/quality_gate/check_pr.py` | Yes |
| Semantic (AI) | meaningful names, single responsibility, wrong layer, docstring accuracy, duplicated helpers, Zen of Python | [PR-Agent](https://github.com/The-PR-Agent/pr-agent) with an LLM | No, warn only |

All rules and thresholds are listed in [`quality-gate.yml`](quality-gate.yml).

## Files

| File | Purpose |
| --- | --- |
| `quality-gate.yml` | Rule catalog: every rule, method, threshold, severity; `enforce` switch |
| `pyproject.toml` | ruff and mypy configuration for the static rules |
| `tools/quality_gate/check_pr.py` | Contextual checks against the PR diff |
| `.github/workflows/quality-gate.yml` | Runs static + contextual checks, then one `decision` job |
| `.github/workflows/pr-agent.yml` | Runs PR-Agent on every PR |
| `.pr_agent.toml` | Tells PR-Agent which semantic rules to review |

## Setup

1. Add the repository secret `ANTHROPIC_KEY` (Settings → Secrets and variables → Actions).
   To use OpenAI instead, add `OPENAI_KEY` and change `config.model` in `pr-agent.yml`.
2. To make the gate block merges: Settings → Branches → add a rule for `main` →
   *Require status checks to pass* → select **Quality gate / decision**.
3. Shadow mode: set `enforce: false` in `quality-gate.yml`. Everything still reports; nothing blocks.

## Overrides

A tech lead adds a label to the PR:

- `large-pr` allows a PR over 1000 changed lines
- `deps-approved` allows new packages in `requirements.txt`

## On a PR you can type

`/review`, `/improve`, `/describe`, or `/ask "question"` in a comment to run PR-Agent again.

## Run locally

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check . && mypy src && pytest -q
python tools/quality_gate/check_pr.py --base origin/main
```

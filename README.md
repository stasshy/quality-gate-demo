# quality-gate-demo

A working example of a **two-layer quality gate** for pull requests, running in GitHub Actions.

When someone opens a pull request (PR) into `main`, two checks run automatically:

1. **Rule checks** (no AI): tools check the coding conventions that have exact answers. These **can block** the merge.
2. **AI review**: [PR-Agent](https://github.com/The-PR-Agent/pr-agent) sends the changes to an LLM (Google Gemini), which reviews the rules that need judgment. These **only comment**; they never block.

## How it works

```mermaid
flowchart TD
    PR["Pull request opened<br/>feature branch into main"]
    PR --> QG
    PR --> PA
    subgraph QG["Quality gate workflow: rule checks, can block"]
        S["Static checks<br/>ruff, mypy, pytest"]
        C["Contextual checks<br/>check_pr.py"]
        D["Decision<br/>one pass or fail result"]
        S --> D
        C --> D
    end
    subgraph PA["PR Agent workflow: AI review, warns only"]
        A["PR-Agent<br/>diff + .pr_agent.toml"]
        G["Gemini model<br/>judges semantic rules"]
        R["Review comments<br/>findings + suggested fixes"]
        A --> G --> R
    end
    D --> P["PR page<br/>red or green check + AI comments"]
    R --> P
```

Step by step:

1. **Trigger.** Opening, updating or reopening a PR into `main` starts both workflows in `.github/workflows/`.
2. **Quality gate workflow** (`quality-gate.yml`), on a fresh GitHub-hosted Linux machine:
   - **Static checks** run on the changed Python files: Ruff (style rules), Ruff format (layout), mypy (types) and pytest (tests). Rules and limits come from `pyproject.toml`.
   - **Contextual checks** run `tools/quality_gate/check_pr.py`, which compares the PR with `main`: PR size, file length, source changed without tests, new dependencies. Limits come from `quality-gate.yml`.
   - **Decision** waits for both. If either failed and `enforce: true`, it fails. Make this check *required* so it blocks merging.
3. **PR Agent workflow** (`pr-agent.yml`) runs in parallel: PR-Agent collects the diff and the instructions in `.pr_agent.toml`, sends them to Gemini, and posts the answer as review comments, a summary and suggested fixes.
4. **Result.** The PR page shows the red or green checks and the AI comments.

## What is checked

| Layer | Rules | Tool | Can block? |
| --- | --- | --- | --- |
| Static | line length (100), single quotes, formatting, naming, Google docstrings, complexity (15), parameters (8), bare/broad `except`, `print`, TODO without ticket, magic numbers, type errors, tests pass | Ruff, mypy, pytest | Yes |
| Contextual | PR size (warn 400 / block 1000 lines), file length and legacy growth, source changed without tests, new dependencies | `check_pr.py` | Yes |
| Semantic (AI) | meaningful names, single responsibility, logic in the wrong layer, docstring accuracy, duplicated helpers, Zen of Python | PR-Agent + Gemini | No, warn only |

The full list, with every threshold and severity, is in [`quality-gate.yml`](quality-gate.yml).

## Files

| File | Purpose | Used by |
| --- | --- | --- |
| `quality-gate.yml` | Rule catalog: every rule, limit and severity; the `enforce` switch | `check_pr.py`, decision job, people |
| `pyproject.toml` | Ruff and mypy settings (line length, quote style, enabled rules) | Static checks |
| `tools/quality_gate/check_pr.py` | PR-wide rules: size, tests, dependencies | Contextual checks |
| `.github/workflows/quality-gate.yml` | Instructions for the rule-checking workflow | GitHub Actions |
| `.github/workflows/pr-agent.yml` | Instructions for the AI workflow, including model and key | GitHub Actions |
| `.pr_agent.toml` | Instructions for the AI: which rules to review and how to write comments | PR-Agent |
| `src/orders/`, `tests/` | Example project code and its tests | Checked by the gate |
| `requirements.txt`, `requirements-dev.txt` | Project and tool dependencies | Workflows |

## Where to change things

- **A rule's limit, or whether it blocks:** `quality-gate.yml` and `pyproject.toml`
- **What the AI looks for:** `.pr_agent.toml`
- **Which AI model is used:** `config.model` in `.github/workflows/pr-agent.yml` (any model PR-Agent supports, for example OpenAI, Anthropic or Groq, with the matching key)
- **Shadow mode** (everything reports, nothing blocks): set `enforce: false` in `quality-gate.yml`

## Setup

1. Add the repository secret `GEMINI_KEY` (Settings → Secrets and variables → Actions). Get a key at [Google AI Studio](https://aistudio.google.com/apikey).
2. Settings → Actions → General: allow all actions, and give workflows read and write permissions.
3. To block merges: Settings → Branches → add a rule for `main` → *Require status checks to pass* → select **Quality gate / decision**.

## Fixing findings

- **Rule findings:** many are fixed automatically by running `ruff check --fix .` and `ruff format .` locally.
- **AI findings:** comment `/improve` on the PR to get concrete suggested code changes.

## Commands on a PR

Write one of these as a PR comment to run PR-Agent again:

| Command | What it does |
| --- | --- |
| `/review` | Reviews the PR against the semantic rules |
| `/improve` | Suggests concrete code fixes |
| `/describe` | Writes a PR title and description |
| `/ask "question"` | Answers a question about the PR |

## Overrides

A tech lead adds a label to the PR:

- `large-pr` allows a PR over 1000 changed lines
- `deps-approved` allows new packages in `requirements.txt`

## Run the checks locally

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check . && mypy src && pytest -q
python tools/quality_gate/check_pr.py --base origin/main
```

## Demo

PR #1 (`feature/order-report`) adds `src/orders/report.py`, which breaks the rules on purpose. The rule checks block it (30 Ruff findings, missing tests, a new dependency) and the AI review flags the semantic problems (vague names, a function doing four jobs, an inaccurate docstring, wrong-layer I/O, deep nesting).quality-gate-demo

A working example of a two-layer quality gate for pull requests, running in GitHub Actions.

When someone opens a pull request (PR) into main, two checks run automatically:

Rule checks (no AI): tools check the coding conventions that have exact answers. These can block the merge.
AI review: PR-Agent sends the changes to an LLM (Google Gemini), which reviews the rules that need judgment. These only comment; they never block.
How it works
PR Agent workflow: AI review, warns only
Quality gate workflow: rule checks, can block
Pull request opened feature branch into main
Static checks ruff, mypy, pytest
Contextual checks check_pr.py
Decision one pass or fail result
PR-Agent diff + .pr_agent.toml
Gemini model judges semantic rules
Review comments findings + suggested fixes
PR page red or green check + AI comments

Step by step:

Trigger. Opening, updating or reopening a PR into main starts both workflows in .github/workflows/.
Quality gate workflow (quality-gate.yml), on a fresh GitHub-hosted Linux machine:
Static checks run on the changed Python files: Ruff (style rules), Ruff format (layout), mypy (types) and pytest (tests). Rules and limits come from pyproject.toml.
Contextual checks run tools/quality_gate/check_pr.py, which compares the PR with main: PR size, file length, source changed without tests, new dependencies. Limits come from quality-gate.yml.
Decision waits for both. If either failed and enforce: true, it fails. Make this check required so it blocks merging.
PR Agent workflow (pr-agent.yml) runs in parallel: PR-Agent collects the diff and the instructions in .pr_agent.toml, sends them to Gemini, and posts the answer as review comments, a summary and suggested fixes.
Result. The PR page shows the red or green checks and the AI comments.
What is checked
Layer	Rules	Tool	Can block?
Static	line length (100), single quotes, formatting, naming, Google docstrings, complexity (15), parameters (8), bare/broad except, print, TODO without ticket, magic numbers, type errors, tests pass	Ruff, mypy, pytest	Yes
Contextual	PR size (warn 400 / block 1000 lines), file length and legacy growth, source changed without tests, new dependencies	check_pr.py	Yes
Semantic (AI)	meaningful names, single responsibility, logic in the wrong layer, docstring accuracy, duplicated helpers, Zen of Python	PR-Agent + Gemini	No, warn only

The full list, with every threshold and severity, is in quality-gate.yml.

Files
File	Purpose	Used by
quality-gate.yml	Rule catalog: every rule, limit and severity; the enforce switch	check_pr.py, decision job, people
pyproject.toml	Ruff and mypy settings (line length, quote style, enabled rules)	Static checks
tools/quality_gate/check_pr.py	PR-wide rules: size, tests, dependencies	Contextual checks
.github/workflows/quality-gate.yml	Instructions for the rule-checking workflow	GitHub Actions
.github/workflows/pr-agent.yml	Instructions for the AI workflow, including model and key	GitHub Actions
.pr_agent.toml	Instructions for the AI: which rules to review and how to write comments	PR-Agent
src/orders/, tests/	Example project code and its tests	Checked by the gate
requirements.txt, requirements-dev.txt	Project and tool dependencies	Workflows
Where to change things
A rule's limit, or whether it blocks: quality-gate.yml and pyproject.toml
What the AI looks for: .pr_agent.toml
Which AI model is used: config.model in .github/workflows/pr-agent.yml (any model PR-Agent supports, for example OpenAI, Anthropic or Groq, with the matching key)
Shadow mode (everything reports, nothing blocks): set enforce: false in quality-gate.yml
Setup
Add the repository secret GEMINI_KEY (Settings → Secrets and variables → Actions). Get a key at Google AI Studio.
Settings → Actions → General: allow all actions, and give workflows read and write permissions.
To block merges: Settings → Branches → add a rule for main → Require status checks to pass → select Quality gate / decision.
Fixing findings
Rule findings: many are fixed automatically by running ruff check --fix . and ruff format . locally.
AI findings: comment /improve on the PR to get concrete suggested code changes.
Commands on a PR

Write one of these as a PR comment to run PR-Agent again:

Command	What it does
/review	Reviews the PR against the semantic rules
/improve	Suggests concrete code fixes
/describe	Writes a PR title and description
/ask "question"	Answers a question about the PR
Overrides

A tech lead adds a label to the PR:

large-pr allows a PR over 1000 changed lines
deps-approved allows new packages in requirements.txt
Run the checks locally
bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check . && mypy src && pytest -q
python tools/quality_gate/check_pr.py --base origin/main
Demo

PR #1 (feature/order-report) adds src/orders/report.py, which breaks the rules on purpose. The rule checks block it (30 Ruff findings, missing tests, a new dependency) and the AI review flags the semantic problems (vague names, a function doing four jobs, an inaccurate docstring, wrong-layer I/O, deep nesting).

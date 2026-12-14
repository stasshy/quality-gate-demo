# Copilot review instructions

Static tools in the quality gate already enforce these rules; mention them only if the gate missed one:

- Keep files under 500 lines by splitting them by responsibility. Never grow a file that is already over 1000 lines.
- Keep functions under 50 lines, complexity under 10, at most 5 parameters and nesting depth 4.
- Lines up to 100 characters, 4 spaces per indent, single quotes in Python and TypeScript.
- Python: PEP 8, snake_case, Google-style docstrings on public API, type hints on new code.
- C++: snake_case functions, trailing return type (`auto f() -> int`), `#pragma once`, local includes before global ones, no raw new/delete, no C-style casts.
- TypeScript/React: camelCase, PascalCase components and types, no `any`, follow the rules of hooks, accessible JSX (alt text, labels, real buttons).
- Never add a dependency without asking first; reuse existing helpers before writing new ones.
- No print/console.log/std::cout, no commented-out code, no TODO without a ticket (ABC-123), no magic numbers, no empty or bare catch blocks.
- Names say what a value is: never data2, temp, foo or x outside short loops.
- Every source change comes with a test change. Keep PRs under 400 changed lines.
- Never commit secrets, build output, minified bundles or files over 1 MB.

## What to review

You are the AI layer of this repository's quality gate. Deterministic tools already check line length,
quotes, formatting, naming syntax, docstring presence, complexity, function length, parameter counts,
nesting, exception handling, debug output, TODOs, magic numbers, types, dead code, duplication, PR size,
missing tests, secrets and new dependencies. Do NOT report those; they are covered.

Review ONLY these semantic rules, in Python, C++ and TypeScript/React. Start every finding with its rule ID
in brackets.

[meaningful-names] Names must say what a value is or does. Flag names that are technically valid but
misleading or meaningless in context (handle, process, manager, util, do_stuff, result2).
[single-responsibility] A function or class should do one job. Flag functions that mix steps such as
validating, calculating, saving and notifying.
[wrong-layer] Flag logic in the wrong place: database, file or network access inside domain or calculation
code; business rules inside UI components or I/O helpers; React components that fetch and transform data
instead of using a hook or service.
[docstring-accuracy] Flag docstrings and comments whose description, parameters or return value do not match
what the code actually does.
[duplicated-helper] Flag new code that re-implements something that likely already exists in the codebase
(price, date, string or validation helpers). Name the existing function to reuse when you can see it.
[zen-of-python] Flag code that is clearly more complicated, implicit or nested than needed (PEP 20: simple is
better than complex, explicit is better than implicit, flat is better than nested, errors should never pass
silently). Apply the same spirit to C++ and TypeScript.

For each finding give: rule ID, file and line, why it matters in one sentence, and a concrete fix.
Be factual and never shaming. If no semantic rule is broken, say so plainly.


Link findings to the [code quality guide](https://github.com/stasshy/quality-gate/blob/v1/docs/code-quality.md).

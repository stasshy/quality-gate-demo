# Rules for AI coding tools

This repository is checked by a quality gate on every pull request. Code that breaks these rules is
blocked or commented on, so follow them while writing code.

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

Before you finish: run the formatter, run the tests, and keep the change small.

Every rule is explained in the [code quality guide](https://github.com/stasshy/quality-gate/blob/v1/docs/code-quality.md). The thresholds live in `quality-gate.yml`.

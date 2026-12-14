"""Contextual PR checks for the quality gate.

Checks that depend on the PR diff rather than on single files:
PR size, file length (with the legacy-growth rule), source changed without
tests, and new dependencies. Thresholds come from quality-gate.yml.

Usage:
    python tools/quality_gate/check_pr.py --base origin/main

Exit code is 1 when a Block finding exists and `enforce` is true.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

SOURCE_DIRS = ('src/',)
TEST_DIRS = ('tests/',)


@dataclass
class Finding:
    """One result of a contextual check."""

    rule: str
    severity: str  # 'block' or 'warn'
    message: str
    file: str | None = None


def git(*args: str) -> str:
    """Run a git command and return its stdout."""
    return subprocess.run(['git', *args], check=True, capture_output=True, text=True).stdout


def changed_files(base: str) -> dict[str, tuple[int, int]]:
    """Return {path: (added, deleted)} for files changed against the merge base."""
    out = git('diff', '--numstat', f'{base}...HEAD')
    result = {}
    for row in out.splitlines():
        added, deleted, path = row.split('\t', 2)
        if added == '-':  # binary file
            continue
        result[path] = (int(added), int(deleted))
    return result


def line_count(ref: str | None, path: str) -> int | None:
    """Return the line count of a file at a git ref, or in the working tree if ref is None."""
    try:
        text = git('show', f'{ref}:{path}') if ref else Path(path).read_text()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    return len(text.splitlines())


def pr_labels() -> set[str]:
    """Return the labels on the PR from the GitHub event payload, if any."""
    event_path = os.environ.get('GITHUB_EVENT_PATH')
    if not event_path:
        return set()
    event = json.loads(Path(event_path).read_text())
    return {label['name'] for label in event.get('pull_request', {}).get('labels', [])}


def check_pr_size(files, rule, labels, label_name):
    """Warn or block on the total number of changed lines."""
    total = sum(a + d for a, d in files.values())
    if total > rule['block'] and label_name not in labels:
        return [
            Finding(
                'pr-size',
                'block',
                f'PR changes {total} lines (limit {rule["block"]}). Split it, or a tech '
                f'lead adds the `{label_name}` label.',
            )
        ]
    if total > rule['warn']:
        return [
            Finding(
                'pr-size',
                'warn',
                f'PR changes {total} lines (warn above {rule["warn"]}). Smaller PRs '
                'get better reviews.',
            )
        ]
    return []


def check_file_length(files, rule, base):
    """New files are checked against the limit; existing long files must not grow."""
    findings = []
    for path in files:
        if not path.endswith('.py'):
            continue
        new = line_count(None, path)
        if new is None:
            continue
        old = line_count(base, path)
        if old is None and new > rule['block']:
            findings.append(
                Finding(
                    'file-length',
                    'block',
                    f'New file has {new} lines (limit {rule["block"]}).',
                    path,
                )
            )
        elif old is not None and old > rule['block'] and new > old:
            findings.append(
                Finding(
                    'file-length',
                    'block',
                    f'Legacy file grew from {old} to {new} lines; it is already '
                    f'over {rule["block"]}. Split it instead.',
                    path,
                )
            )
        elif new > rule['warn']:
            findings.append(
                Finding(
                    'file-length',
                    'warn',
                    f'File has {new} lines (warn above {rule["warn"]}).',
                    path,
                )
            )
    return findings


def check_source_without_tests(files):
    """Block when source code changed but no test file changed."""
    src = [p for p in files if p.startswith(SOURCE_DIRS) and p.endswith('.py')]
    tests = [p for p in files if p.startswith(TEST_DIRS)]
    if src and not tests:
        return [
            Finding(
                'source-without-tests',
                'block',
                f'{len(src)} source file(s) changed but no test changed. Add or update '
                'tests under tests/.',
                src[0],
            )
        ]
    return []


def requirement_names(text: str) -> set[str]:
    """Return package names from requirements.txt-style text."""
    names = set()
    for row in text.splitlines():
        row = row.split('#', 1)[0].strip()
        if row:
            names.add(re.split(r'[<>=!~\[; ]', row, maxsplit=1)[0].lower())
    return names


def check_new_dependency(files, rule, base, labels, label_name):
    """Block new packages in requirements.txt unless the PR has the approval label."""
    findings = []
    for manifest in rule['manifests']:
        if manifest not in files or not manifest.endswith('.txt'):
            continue
        try:
            old = requirement_names(git('show', f'{base}:{manifest}'))
        except subprocess.CalledProcessError:
            old = set()
        added = requirement_names(Path(manifest).read_text()) - old
        if added and label_name not in labels:
            findings.append(
                Finding(
                    'new-dependency',
                    'block',
                    f'New dependency: {", ".join(sorted(added))}. Ask a tech lead '
                    f'to review it and add the `{label_name}` label.',
                    manifest,
                )
            )
    return findings


def report(findings: list[Finding], enforce: bool) -> None:
    """Print GitHub annotations and write the job summary."""
    for f in findings:
        level = 'error' if f.severity == 'block' else 'warning'
        loc = f' file={f.file}' if f.file else ''
        print(f'::{level}{loc} title={f.rule}::{f.message}')

    lines = ['## Contextual checks', '']
    if not findings:
        lines.append('All contextual checks passed.')
    else:
        lines += ['| Severity | Rule | File | Finding |', '| --- | --- | --- | --- |']
        for f in sorted(findings, key=lambda x: x.severity != 'block'):
            icon = 'Block' if f.severity == 'block' else 'Warn'
            lines.append(f'| {icon} | `{f.rule}` | {f.file or "-"} | {f.message} |')
    if not enforce:
        lines += ['', '_Shadow mode: `enforce` is false, so nothing blocks._']
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    text = '\n'.join(lines) + '\n'
    if summary:
        with open(summary, 'a') as fh:
            fh.write(text)
    else:
        print(text)


def main() -> int:
    """Run all contextual checks and return the exit code."""
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='origin/main')
    parser.add_argument('--config', default='quality-gate.yml')
    args = parser.parse_args()

    config = yaml.safe_load(Path(args.config).read_text())
    rules, label_names = config['rules'], config['labels']
    labels = pr_labels()
    files = changed_files(args.base)

    findings = [
        *check_pr_size(files, rules['pr-size'], labels, label_names['large_pr']),
        *check_file_length(files, rules['file-length'], args.base),
        *check_source_without_tests(files),
        *check_new_dependency(
            files, rules['new-dependency'], args.base, labels, label_names['deps_approved']
        ),
    ]
    enforce = bool(config.get('enforce', False))
    report(findings, enforce)
    blocked = any(f.severity == 'block' for f in findings)
    return 1 if blocked and enforce else 0


if __name__ == '__main__':
    sys.exit(main())

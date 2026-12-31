---
name: dead-code-cleaner
description: Finds and safely removes unused files, functions, imports and dependencies in small tested steps, and scans for security issues and secret leaks. Use when the user asks to remove dead code, clean up a codebase, find unused code or dependencies, reduce project size, or check for leaked secrets and security issues.
---

# Dead code cleaner

Default mode is **report**: change nothing until the user approves.

## 1. Prepare
- Require version control and a clean working tree. If either is missing, only report.
- Work on a new branch.
- Run the build and tests. Record the baseline, including existing failures.

## 2. Find candidates
- Detect the language and use a finder already installed (see `references/tools.md`). If a needed finder or security scanner is not installed, install it yourself first and then run it; fall back to manual search only if installation fails.
- Otherwise search by hand for definitions and their references.

## 2b. Security & secret leak check
- **Secret & credential leaks:** Run a secret scanner (e.g., `gitleaks` or `trufflehog`; install if missing) and check for hardcoded API keys, tokens, passwords, private keys, connection strings, and `.env` or credential files tracked by Git.
- **Vulnerable dependencies:** Run the ecosystem audit tool (`npm audit`, `pip-audit`, `cargo audit`) and flag unused dependencies that also have known vulnerabilities.
- **Risky patterns:** Flag dangerous sinks in dead or live code (e.g., `eval()`, `exec()`, `dangerouslySetInnerHTML`, disabled TLS verification).
- **Mask secrets:** Never print full secret values in reports—mask them (e.g., `sk_live_****1234`).

## 2c. Errors & warnings check
- Run the project's linter, typechecker, and build (e.g., `eslint`, `tsc --noEmit`, `ruff`, `mypy`, `cargo clippy`; install if missing).
- Collect all compiler errors, type errors, lint warnings, and deprecation warnings—not just dead code.

## 3. Verify each candidate
Search the whole repository, including tests, scripts, config, CI files, templates and docs. Treat as **in use or uncertain** if it may be reached by:
- reflection, dynamic import, or a name built from strings
- framework conventions (routes, hooks, decorators, plugins, dependency injection)
- public library exports or external callers
- serialization, database migrations, scheduled jobs, build flags or other platforms

## 4. Report
Group findings into three clear tables: **Dead Code**, **Security & Secret Leaks**, and **Errors & Warnings**.
Include columns: `item / issue`, `location`, `problem / impact` (what is wrong and why it matters), `severity / confidence` (`critical`, `high`, `medium`, `low`), `evidence`, and `recommended solution` (exact fix or remediation step).
Then ask the user which items to remove or fix.

## 5. Remove
- Only approved, high-confidence items unless the user names others.
- One small group at a time (about 5 items or one file).
- After each group run the build and tests. If a new failure appears, undo that group and mark it in use.
- Commit only if the user asked.

## 6. Summarize
List removed, kept and uncertain items, checks run, and checks not run.

## Never
- Delete or weaken tests to make a check pass.
- Remove migrations, generated code, vendored code or license files.
- Call something unused only because one tool said so.
- Claim it is safe if there are no tests. Say the removal is unverified.
- Print full secret or credential values in reports or summaries.

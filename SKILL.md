---
name: dead-code-cleaner
description: Finds and safely removes unused files, functions, imports and dependencies in small tested steps, and scans for security issues and secret leaks. Use when the user asks to remove dead code, clean up a codebase, find unused code or dependencies, reduce project size, or check for leaked secrets and security issues.
---

# Dead code cleaner

Default mode is **report**: change nothing until the user approves.

## 1. Prepare
- In report mode, do not edit files, create branches or install into the project. Ask before installing any tool. Create a branch only after removal is approved.
- For an untrusted repository, ask before running anything (builds, tests and config files execute code).
- Require version control and a clean working tree before making changes. If either is missing, only report.
- Run the build and tests. Record the baseline, including existing failures.

## 2. Find candidates
- **Structured first pass:** Run `python scripts/scan.py --json` (read-only, zero-dependency) to get machine-readable findings for secrets, browser tokens, and available ecosystem tools.
- **Language-agnostic & monorepo-ready:** Detect the project's language(s) (and scan each workspace separately in monorepos) and use the matching finder from `references/tools.md`. Ask before installing any missing tool; otherwise use zero-install fallbacks, compiler warnings, or manual search.
- **Ignore build & cache folders:** Skip `node_modules/`, `dist/`, `build/`, `.next/`, `__pycache__/`, `target/`, and `vendor/` unless explicitly asked.
- Include static assets (`public/`, `assets/`) as a candidate category for unused files.
- Exclude framework entrypoints from "unused file" flags (e.g., Next.js `app/**/page.tsx`, `layout.tsx`, `route.ts`, `middleware.ts`, `next.config.*`).
- Otherwise search by hand for definitions and their references.

## 2b. Security & secret leak check
- **Secret & credential leaks:** Run a secret scanner across all Git refs (e.g., `gitleaks git --redact --log-opts="--all"`, or `trufflehog --no-verification` unless the user agrees to live verification) and check for hardcoded API keys, tokens, passwords, private keys, connection strings, and `.env` or credential files tracked by Git.
- **Suppression & false-positive verification:** Respect `.gitleaksignore` / allowlists, and verify whether a match is a real secret vs. a placeholder, example, or test fixture before marking it `critical`.
- **Browser / client-side token exposure:** Check frontend/browser code for exposed secrets. Note that `NEXT_PUBLIC_` or `VITE_` variables are public by design and are only a leak if their value is secret; a token in `localStorage`/`sessionStorage` is a risk, but not automatically critical.
- **Dependency & lockfile consistency:** Verify lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `poetry.lock`, `Cargo.lock`, `go.sum`) are present and in sync with manifests, then run the ecosystem audit tool (`npm audit`, `pip-audit`, `cargo audit`).
- **Severity normalization:** Normalize all scanner outputs to `critical`, `high`, `medium`, `low` using the standardized finding format (`category`, `item`, `location`, `problem`, `severity`, `confidence`, `evidence`, `solution`).
- **Revoke / rotate:** Always tell the user to revoke or rotate a leaked key—deleting it from code is not enough.
- **Vulnerable dependencies:** Run the ecosystem audit tool (`npm audit`, `pip-audit`, `cargo audit`) and flag unused dependencies that also have known vulnerabilities.
- **Risky patterns:** Flag dangerous sinks in dead or live code (e.g., `eval()`, `exec()`, `dangerouslySetInnerHTML`, disabled TLS verification).
- **Mask secrets:** Never print full secret values in reports—mask them (e.g., `sk_live_****1234`).

## 2c. Errors & warnings check
- Run the project's linter, typechecker, and build (e.g., `eslint`, `tsc --noEmit`, `ruff`, `mypy`, `cargo clippy`; ask before installing if missing).
- Collect all compiler errors, type errors, lint warnings, and deprecation warnings—not just dead code.

## 3. Verify each candidate
Search the whole repository, including tests, scripts, config, CI files, templates and docs.
- Distinguish **dead code** (0 references anywhere) from **over-exported symbols** (used only within the same file, so the `export` keyword can be removed rather than deleting the symbol).
- Treat as **in use or uncertain** if it may be reached by:
- reflection, dynamic import, or a name built from strings
- framework conventions (routes, hooks, decorators, plugins, dependency injection)
- public library exports or external callers
- serialization, database migrations, scheduled jobs, build flags or other platforms

## 4. Report
Group findings into three clear tables: **Dead Code**, **Security & Secret Leaks**, and **Errors & Warnings**.
Include columns: `item / issue`, `location`, `problem / impact`, `severity` (`critical`, `high`, `medium`, `low`), `confidence` (`high`, `medium`, `low`), `status` (`remove`, `in use`, `uncertain`, `fix`), `evidence`, and `recommended solution`.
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

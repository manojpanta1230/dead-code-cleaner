---
name: dead-code-cleaner
description: Finds and safely removes unused files, functions, imports and dependencies in small tested steps. Use when the user asks to remove dead code, clean up a codebase, find unused code or dependencies, or reduce project size.
---

# Dead code cleaner

Default mode is **report**: change nothing until the user approves.

## 1. Prepare
- Require version control and a clean working tree. If either is missing, only report.
- Work on a new branch.
- Run the build and tests. Record the baseline, including existing failures.

## 2. Find candidates
- Detect the language and use a finder already installed (see `references/tools.md`). Ask before installing one.
- Otherwise search by hand for definitions and their references.

## 3. Verify each candidate
Search the whole repository, including tests, scripts, config, CI files, templates and docs. Treat as **in use or uncertain** if it may be reached by:
- reflection, dynamic import, or a name built from strings
- framework conventions (routes, hooks, decorators, plugins, dependency injection)
- public library exports or external callers
- serialization, database migrations, scheduled jobs, build flags or other platforms

## 4. Report
Table: item, location, type, evidence, confidence (high, medium, low). Then ask what to remove.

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

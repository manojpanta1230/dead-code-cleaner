<div align="center">

```ansi
[1;36m██████╗ ███████╗ █████╗ ██████╗ [0m     [1;35m██████╗ ██████╗ ██████╗ ███████╗[0m
[1;36m██╔══██╗██╔════╝██╔══██╗██╔══██╗[0m    [1;35m██╔════╝██╔═══██╗██╔══██╗██╔════╝[0m
[1;36m██║  ██║█████╗  ███████║██║  ██║[0m    [1;35m██║     ██║   ██║██║  ██║█████╗  [0m
[1;36m██║  ██║██╔══╝  ██╔══██║██║  ██║[0m    [1;35m██║     ██║   ██║██║  ██║██╔══╝  [0m
[1;36m██████╔╝███████╗██║  ██║██████╔╝[0m    [1;35m╚██████╗╚██████╔╝██████╔╝███████╗[0m
[1;36m╚═════╝ ╚══════╝╚═╝  ╚═╝╚═════╝ [0m     [1;35m╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝[0m

  [1;33m██████╗██╗     ███████╗ █████╗ ███╗   ██╗███████╗██████╗ [0m
 [1;33m██╔════╝██║     ██╔════╝██╔══██╗████╗  ██║██╔════╝██╔══██╗[0m
 [1;33m██║     ██║     █████╗  ███████║██╔██╗ ██║█████╗  ██████╔╝[0m
 [1;33m██║     ██║     ██╔══╝  ██╔══██║██║╚██╗██║██╔══╝  ██╔══██╗[0m
 [1;33m╚██████╗███████╗███████╗██║  ██║██║ ╚████║███████╗██║  ██║[0m
  [1;33m╚═════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝[0m
```

# Dead Code Cleaner (`dead-code-cleaner`)

**An AI agent skill by [manojpanta](https://github.com/manojpanta1230) that finds unused code, security & secret leaks, and errors/warnings—and removes dead code in small, tested steps.**  
*Reports first. Explains the problem & solution. Changes nothing until you approve.*

[![GitHub](https://img.shields.io/badge/GitHub-manojpanta1230-181717?logo=github)](https://github.com/manojpanta1230/dead-code-cleaner)
[![Portfolio](https://img.shields.io/badge/Portfolio-mpanta.com.np-blue)](https://mpanta.com.np)
[![License](https://img.shields.io/github/license/manojpanta1230/dead-code-cleaner)](LICENSE)

</div>

---

## What It Checks
- **Dead Code:** Unused files, functions, imports, dependencies, and static assets (`public/`, `assets/`), while excluding framework entrypoints (e.g., Next.js `app/**/page.tsx`, `layout.tsx`, `route.ts`, `middleware.ts`, `next.config.*`) and distinguishing dead code from over-exported symbols.
- **Security & Secret Leaks:** Hardcoded API keys, tokens, passwords, `.env` files tracked in Git, vulnerable dependencies, risky code patterns, and **browser/client-side token exposure** (`NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, `localStorage`) with `CRITICAL: High Penetration Risk` alerts.
- **Errors & Warnings:** Compiler errors, type errors, lint warnings, and deprecations—with a **problem / impact** explanation and **recommended solution** for every finding.

## Supported Languages
Works on **any programming language** (including monorepos):  
**JavaScript / TypeScript**, **Python**, **Go**, **Rust**, **Java / Kotlin**, **C / C++**, **C# / .NET**, **PHP**, **Ruby**, and **Dart / Flutter**.  
Missing finder or security tools are installed automatically, with zero-install fallbacks (see `references/tools.md`).

## Requirements
- An AI agent that supports [Agent Skills](https://agentskills.io) and can read files. Removal also needs file editing and a terminal.
- A project under Git. Tests are strongly recommended.

## Install
Copy this whole folder, keeping the name `dead-code-cleaner`:

- **Claude Code (all projects):** `~/.claude/skills/dead-code-cleaner/`
- **Claude Code (one project):** `.claude/skills/dead-code-cleaner/`
- **Other agents:** Use that tool's skills directory (see its documentation).

## Use
- `"Find dead code, leaked secrets, and errors in this project."` *(report only)*
- `"Check src/utils for unused functions."`
- `"Remove the high-confidence items from the report."`

## How It Works
`Prepare` → `Find & Scan (Dead Code + Security + Errors)` → `Verify` → `Report (with Problem & Solution)` → `Remove in small groups` → `Summarize`

See `examples/report.md` for sample output.

## Limitations
- No method can prove all code is unused, especially with reflection or external callers.
- Passing tests only cover what they test.
- Review the diff before merging.

## Test It
Make a small project containing: an unused function, a function called only by a string name, and a public export. A good run reports the first and does not remove the other two. Then run it on a real project and compare with and without the skill.

## Status
Version 0.1 — Actively evolving.

## Author & Contributing
Created and maintained by **manojpanta** ([GitHub @manojpanta1230](https://github.com/manojpanta1230) · [Portfolio](https://mpanta.com.np)).

Open an issue with the language, what was wrongly flagged or missed, and a small example.

# Dead Code Cleaner (`dead-code-cleaner`)

**Dead Code Cleaner** is an AI agent skill by **manojpanta** that finds unused code—including dead functions, unused files, unused imports, and unused dependencies—and scans for security issues and leaked secrets, removing dead code in small, tested steps. It reports first and changes nothing until you approve.

## Requirements
- An AI agent that supports [Agent Skills](https://agentskills.io) and can read files. Removal also needs file editing and a terminal.
- A project under Git. Tests are strongly recommended.
- Optional: a finder tool (see `references/tools.md`).

## Install
Copy this whole folder, keeping the name `dead-code-cleaner`:

- Claude Code, all projects: `~/.claude/skills/dead-code-cleaner/`
- Claude Code, one project: `.claude/skills/dead-code-cleaner/`
- Other agents: use that tool's skills directory (see its documentation).

## Use
- "Find dead code and leaked secrets in this project." (report only)
- "Check `src/utils` for unused functions."
- "Remove the high-confidence items from the report."

## How it works
Prepare → find → verify → report → remove in small groups → summarize.

See `examples/report.md` for sample output.

## Limitations
- No method can prove all code is unused, especially with reflection or external callers.
- Passing tests only cover what they test.
- Review the diff before merging.

## Test it
Make a small project containing: an unused function, a function called only by a string name, and a public export. A good run reports the first and does not remove the other two. Then run it on a real project and compare with and without the skill.

## Status
Version 0.1. Not yet tested on real projects.

## Author & Contributing
Created and maintained by **manojpanta** ([GitHub @manojpanta1230](https://github.com/manojpanta1230) · [Portfolio](https://mpanta.com.np)).

Open an issue with the language, what was wrongly flagged or missed, and a small example.

## License
MIT. See `LICENSE`.

# Complete Guide: How `dead-code-cleaner` Works & How to Use It

---

## Part 1: What Each File Does

| File | Purpose |
|---|---|
| `SKILL.md` | The main AI agent instructions (6-step workflow: Prepare → Find & Scan → Verify → Report → Remove → Summarize). |
| `scripts/scan.py` | Zero-dependency Python scanner that detects languages, scans for secrets/browser tokens, runs available tools (`vulture`, `tsc`, `npm audit`, `gitleaks`), and outputs JSON. |
| `references/tools.md` | Language-by-language reference table of dead-code and analyzer commands (JS/TS, Python, Go, Rust, Java/Kotlin, C/C++, C#, PHP, Ruby, Dart/Flutter). |
| `examples/report.md` | Sample 3-table report showing the exact columns (`Severity`, `Confidence`, `Status`, `Problem / Impact`, `Recommended Solution`). |
| `tests/test_scan.py` | Automated `unittest` suite using temporary fixture repos to verify secret detection, masking, false-positive prevention, and CI exit codes. |
| `.github/workflows/ci.yml` | GitHub Actions workflow that runs `tests/test_scan.py` on every push and pull request to `main`. |
| `.gitignore` | Excludes `__pycache__/`, `*.pyc`, and `.pytest_cache/` from Git. |

---

## Part 2: How `scripts/scan.py` Works (Step by Step)

1. **Ignore Build & Cache Folders (`IGNORE_DIRS`):**
   Skips `.git`, `node_modules`, `dist`, `build`, `.next`, `__pycache__`, `target`, `vendor`, `.venv`, and `venv` so scans stay fast.
2. **Detect Languages (`detect_languages`):**
   Checks for `package.json` (`js_ts`), `pyproject.toml`/`requirements.txt`/`*.py` (`python`), `go.mod` (`go`), and `Cargo.toml` (`rust`).
3. **Built-in Secret & Browser-Token Scan (`scan_secrets_and_browser`):**
   - Scans text files for **AWS keys** (`AKIA...`), **Private Keys**, **GitHub tokens** (`ghp_...`), **Stripe live keys** (`sk_live_...`), **Google API keys** (`AIza...`), **Slack tokens** (`xox...`), **OpenAI keys** (`sk-...` / `sk-proj-...`), **DB connection strings** with credentials, and **quoted secret assignments**.
   - Checks `.env` / `.env.*` files with `ENV_SECRET_PATTERN` for unquoted secrets (without flagging normal code like `password = get_password()`).
   - Masks all matched secrets (`mask_secret`) so full keys are never printed.
   - Flags `localStorage.setItem(...)` storing auth/JWT/tokens as a browser XSS risk.
4. **Run Available Ecosystem Tools (`scan_tools`):**
   - **Python (`vulture`):** Runs `vulture . --min-confidence 60` and marks results as `uncertain` until verified.
   - **TypeScript (`tsc`):** Runs `npx --no-install tsc --noEmit --noUnusedLocals --noUnusedParameters`.
   - **Dependencies (`npm audit`):** Runs `npm audit --json` when `package-lock.json` is present.
   - **Git History (`gitleaks`):** Runs `gitleaks git --redact --log-opts=--all` across all Git refs.
   - **Diagnostics:** Records `checks_run` and `checks_failed` (with exit code and `stderr`) so failed tools are never hidden.
5. **Output & CI Gate (`main`):**
   - Prints a human-readable summary by default, or machine-readable JSON with `--json`.
   - Exits with code `1` when `--fail-on-findings` is passed and findings exist.

---

## Part 3: Step-by-Step Usage

### Step 1: Install the Skill
Copy the `dead-code-cleaner` folder into your AI agent's skills directory:
- **Claude Code (all projects):** `~/.claude/skills/dead-code-cleaner/`
- **Claude Code (single project):** `.claude/skills/dead-code-cleaner/`

### Step 2: Run the Scanner Directly
```powershell
# Human-readable summary
python scripts/scan.py /path/to/your/project

# Machine-readable JSON
python scripts/scan.py /path/to/your/project --json

# CI gate (exits 1 if findings exist)
python scripts/scan.py /path/to/your/project --json --fail-on-findings
```

### Step 3: Use with Your AI Agent (Report Mode)
Ask your agent:
> *"Find dead code, leaked secrets, and errors in this project."*

The agent asks before running untrusted repos or installing missing tools, runs `scripts/scan.py --json` + language tools, verifies candidates, and presents the 3-table report without changing any files.

### Step 4: Approve & Remove Safely
Tell the agent which items to remove or fix. It creates a new branch, removes approved items in small groups (~5 items or 1 file), and runs your build and tests after each group—undoing any group that breaks tests.

### Step 5: Run Automated Tests
```powershell
python -m unittest discover -s tests -v
```

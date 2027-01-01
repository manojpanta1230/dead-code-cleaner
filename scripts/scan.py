#!/usr/bin/env python3
"""Dead Code Cleaner — structured, read-only scanner for dead code, security leaks, and errors.

Outputs machine-readable JSON findings so AI agents and CI pipelines get
deterministic results without guessing. Zero external Python dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    "__pycache__",
    "target",
    "vendor",
    ".venv",
    "venv",
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}"), "critical"),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "critical"),
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{36,}"), "critical"),
    ("Stripe Live Key", re.compile(r"sk_live_[0-9a-zA-Z]{24,}"), "critical"),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z\-_]{35}"), "high"),
    ("Slack Token", re.compile(r"xox[baprs]-[0-9A-Za-z\-]{10,}"), "critical"),
    ("OpenAI API Key", re.compile(r"sk-(?:proj-)?[A-Za-z0-9\-_]{20,}"), "critical"),
    ("DB Connection String", re.compile(r"(?:postgres|postgresql|mysql|mongodb(?:\+srv)?):\/\/[^:\s]+:[^@\s]+@[^\s]+"), "critical"),
    ("Generic Secret Assignment", re.compile(r"""(?i)(?:['"]?(?:api_key|secret_key|auth_token|access_token|password|passwd|secret)['"]?\s*[:=]\s*['"]([^'"]{8,})['"])"""), "high"),
]

ENV_SECRET_PATTERN = re.compile(r"""(?i)^(?:export\s+)?(?:api_key|secret_key|auth_token|access_token|password|passwd|secret)\s*=\s*['"]?([^\s'"#]{8,})['"]?$""")

BROWSER_TOKEN_PATTERN = re.compile(r"localStorage\.setItem\(\s*['\"](?:token|auth|jwt|access_token|secret)['\"]", re.I)


def mask_secret(value: str) -> str:
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}****{value[-4:]}"


def run_cmd(cmd: list[str], cwd: Path) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=120,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return 127, "", str(exc)


def detect_languages(root: Path) -> list[str]:
    langs: list[str] = []
    if (root / "package.json").exists():
        langs.append("js_ts")
    if (root / "pyproject.toml").exists() or (root / "requirements.txt").exists() or any(root.glob("*.py")):
        langs.append("python")
    if (root / "go.mod").exists():
        langs.append("go")
    if (root / "Cargo.toml").exists():
        langs.append("rust")
    return langs


def scan_secrets_and_browser(root: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            if fpath.suffix in {".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".pdf", ".zip"}:
                continue
            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            is_env_file = fname == ".env" or fname.startswith(".env.")
            for idx, line in enumerate(text.splitlines(), start=1):
                matched_secret = False
                for label, pattern, severity in SECRET_PATTERNS:
                    m = pattern.search(line)
                    if m:
                        matched_secret = True
                        findings.append({
                            "category": "security",
                            "item": f"{label} ({mask_secret(m.group(0))})",
                            "location": f"{rel}:{idx}",
                            "problem": "Potential hardcoded secret in source file.",
                            "severity": severity,
                            "confidence": "medium",
                            "status": "fix",
                            "evidence": f"Matched {label} pattern",
                            "solution": "Revoke/rotate the key immediately, remove from code & Git history, and use environment variables.",
                        })
                if is_env_file and not matched_secret and ENV_SECRET_PATTERN.search(line.strip()):
                    findings.append({
                        "category": "security",
                        "item": "Unquoted secret in .env file",
                        "location": f"{rel}:{idx}",
                        "problem": "Potential secret in .env config file.",
                        "severity": "high",
                        "confidence": "medium",
                        "status": "fix",
                        "evidence": "Matched .env secret assignment",
                        "solution": "Ensure .env is gitignored and never committed; rotate if exposed.",
                    })
                if BROWSER_TOKEN_PATTERN.search(line):
                    findings.append({
                        "category": "security",
                        "item": "Auth token stored in localStorage",
                        "location": f"{rel}:{idx}",
                        "problem": "Tokens in localStorage are accessible to XSS scripts in the browser.",
                        "severity": "medium",
                        "confidence": "high",
                        "status": "fix",
                        "evidence": "localStorage.setItem(...) with auth/token key",
                        "solution": "Prefer HttpOnly, Secure cookies for session tokens if feasible.",
                    })
    return findings


def scan_tools(root: Path, langs: list[str]) -> tuple[list[dict[str, Any]], list[str], list[dict[str, Any]]]:
    findings: list[dict[str, Any]] = []
    checks_run: list[str] = []
    checks_failed: list[dict[str, Any]] = []

    if "python" in langs and shutil.which("vulture"):
        code, out, err = run_cmd(["vulture", ".", "--min-confidence", "60"], root)
        if code == 127:
            checks_failed.append({"tool": "vulture", "exit_code": code, "stderr": err.strip()[:300]})
        else:
            checks_run.append("vulture . --min-confidence 60")
            for line in out.splitlines():
                if ":" in line:
                    loc, _, msg = line.partition(": ")
                    findings.append({
                        "category": "dead_code",
                        "item": msg.strip(),
                        "location": loc.strip(),
                        "problem": "Potentially unused Python symbol.",
                        "severity": "low",
                        "confidence": "medium",
                        "status": "uncertain",
                        "evidence": "vulture --min-confidence 60",
                        "solution": "Verify no dynamic/decorator usage, then remove if unused.",
                    })

    if "js_ts" in langs and shutil.which("npx"):
        code, out, err = run_cmd(["npx", "--no-install", "tsc", "--noEmit", "--noUnusedLocals", "--noUnusedParameters"], root)
        if code == 127 or ("error TS" not in out and code != 0 and err.strip()):
            checks_failed.append({"tool": "tsc", "exit_code": code, "stderr": err.strip()[:300]})
        else:
            checks_run.append("tsc --noEmit --noUnusedLocals --noUnusedParameters")
            for line in out.splitlines():
                if "error TS" in line:
                    findings.append({
                        "category": "errors_warnings",
                        "item": line.strip(),
                        "location": line.split("(")[0].strip() if "(" in line else "project",
                        "problem": "TypeScript compiler or unused-symbol error.",
                        "severity": "medium",
                        "confidence": "high",
                        "status": "fix",
                        "evidence": "tsc --noEmit",
                        "solution": "Fix the type error or remove the unused local/parameter.",
                    })

    if "js_ts" in langs and (root / "package-lock.json").exists() and shutil.which("npm"):
        code, out, err = run_cmd(["npm", "audit", "--json"], root)
        if code == 127 or not out.strip().startswith("{"):
            checks_failed.append({"tool": "npm audit", "exit_code": code, "stderr": err.strip()[:300]})
        else:
            checks_run.append("npm audit --json")
            try:
                audit_data = json.loads(out)
                for pkg, info in audit_data.get("vulnerabilities", {}).items():
                    sev = info.get("severity", "medium")
                    findings.append({
                        "category": "security",
                        "item": f"Vulnerable dependency: {pkg}",
                        "location": "package-lock.json",
                        "problem": f"Known {sev} vulnerability in {pkg}.",
                        "severity": sev if sev in {"critical", "high", "medium", "low"} else "medium",
                        "confidence": "high",
                        "status": "fix",
                        "evidence": "npm audit --json",
                        "solution": f"Update or remove {pkg} if unused.",
                    })
            except json.JSONDecodeError:
                pass

    if shutil.which("gitleaks"):
        code, out, err = run_cmd(["gitleaks", "git", "--redact", "--log-opts=--all", "--report-format", "json", "--report-path", "-"], root)
        if code == 127:
            checks_failed.append({"tool": "gitleaks", "exit_code": code, "stderr": err.strip()[:300]})
        else:
            checks_run.append("gitleaks git --redact --log-opts=--all")
            if out.strip().startswith("["):
                try:
                    for leak in json.loads(out):
                        findings.append({
                            "category": "security",
                            "item": leak.get("RuleID", "gitleaks-secret"),
                            "location": f"{leak.get('File', '?')}:{leak.get('StartLine', '?')}",
                            "problem": "Secret detected in Git history.",
                            "severity": "critical",
                            "confidence": "high",
                            "status": "fix",
                            "evidence": "gitleaks git --redact --log-opts=--all",
                            "solution": "Revoke/rotate the leaked key immediately and purge it from Git history.",
                        })
                except json.JSONDecodeError:
                    pass

    return findings, checks_run, checks_failed


def main() -> int:
    parser = argparse.ArgumentParser(description="Dead Code Cleaner structured scanner")
    parser.add_argument("path", nargs="?", default=".", help="Repository path to scan")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    parser.add_argument("--fail-on-findings", action="store_true", help="Exit with code 1 if any findings are reported")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    langs = detect_languages(root)
    findings = scan_secrets_and_browser(root)
    tool_findings, checks_run, checks_failed = scan_tools(root, langs)
    findings.extend(tool_findings)

    report = {
        "root": str(root),
        "languages_detected": langs,
        "checks_run": ["built-in secret & browser-token scan", *checks_run],
        "checks_failed": checks_failed,
        "total_findings": len(findings),
        "findings": findings,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Languages: {', '.join(langs) or 'generic'}")
        print(f"Checks run: {', '.join(report['checks_run'])}")
        if checks_failed:
            print(f"Checks failed: {len(checks_failed)}")
        print(f"Total findings: {len(findings)}")
        for f in findings:
            print(f"- [{f['category']}] ({f['severity']}/{f['confidence']}/{f['status']}) {f['location']}: {f['item']}")

    if args.fail_on_findings and findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

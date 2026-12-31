# Example report (illustrative)

## Dead Code

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Status | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|---|
| `formatOldDate` | `src/date.js` | Unused function increases bundle/maintenance size | low | high | remove | 0 references found across repo | Remove `formatOldDate` |
| `legacy.css` | `styles/` | Unused stylesheet may still be linked by server template | low | low | uncertain | Not imported in JS/TS | Verify server templates before removing |
| `send_report` | `jobs.py` | Flagged by static scan but active | low | high | in use | Named in scheduler config | Keep |

## Security & Secret Leaks

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Status | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|---|
| Hardcoded API key (`sk_live_****1234`) | `src/config.js` | Secret exposed in Git history | critical | high | fix | Found by `gitleaks git --redact` | **Revoke/rotate key immediately**, remove from code, and use env vars |
| Auth token in `localStorage` | `src/auth.js` | Accessible to XSS scripts in browser | medium | high | fix | `localStorage.setItem("token", ...)` | Prefer `HttpOnly` cookies if feasible |

## Errors & Warnings

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Status | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|---|
| Unused parameter `req` | `src/api.ts:14` | TypeScript `--noUnusedParameters` warning | low | high | fix | `tsc --noEmit` output | Prefix with `_req` or remove |

Remove `formatOldDate`? Nothing has been changed yet.

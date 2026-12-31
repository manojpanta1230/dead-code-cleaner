# Example report (illustrative)

## Dead Code

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|
| `formatOldDate` | `src/date.js` | Unused function increases bundle/maintenance size | low | high | 0 references found across repo | Remove `formatOldDate` |
| `legacy.css` | `styles/` | Unused stylesheet may still be linked by server template | low | low | Not imported in JS/TS | Verify server templates before removing |
| `send_report` | `jobs.py` | Flagged by static scan but active | low | in use | Named in scheduler config | Keep |

## Security & Secret Leaks

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|
| Hardcoded API key (`sk_live_****1234`) | `src/config.js` | Secret exposed in Git history | critical | high | Found by `gitleaks git --redact` | **Revoke/rotate key immediately**, remove from code, and use env vars |
| Auth token in `localStorage` | `src/auth.js` | Accessible to XSS scripts in browser | medium | high | `localStorage.setItem("token", ...)` | Prefer `HttpOnly` cookies if feasible |

## Errors & Warnings

| Item / Issue | Location | Problem / Impact | Severity | Confidence | Evidence | Recommended Solution |
|---|---|---|---|---|---|---|
| Unused parameter `req` | `src/api.ts:14` | TypeScript `--noUnusedParameters` warning | low | high | `tsc --noEmit` output | Prefix with `_req` or remove |

Remove `formatOldDate`? Nothing has been changed yet.

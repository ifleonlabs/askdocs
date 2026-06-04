# Security

## Reporting a vulnerability

Please report security issues privately via a [GitHub security advisory](https://github.com/ifleonlabs/askdocs/security/advisories/new) rather than a public issue.

## Notes

askdocs is a **single-user, local tool** with no authentication — run it on your own machine or behind your own access control. With that in mind:

- **Security headers** on every response: `Content-Security-Policy` (self + Google Fonts only), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Strict-Transport-Security`.
- **No secrets in the repo.** `.env` is gitignored; `.env.example` documents the variables. `ANTHROPIC_API_KEY` is read from the environment only.
- **Health endpoint** `/api/health` for container/orchestrator probes.

## Automated scanning (CI)

On every push/PR, GitHub Actions runs **pip-audit** + **bandit** (Python), **npm audit** (frontend), and **CodeQL** (Python + JS/TS). **Dependabot** opens dependency-update PRs.

## Deployment notes

- There is no auth — if you expose it beyond localhost, put it behind a reverse proxy with authentication and TLS (the HSTS header assumes HTTPS).
- The no-build HTML fallback is dev-only; production serves the CSP-clean React app.

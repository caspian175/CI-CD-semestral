# Semestral Ciberseguridad 5 — Pipeline OWASP + App vulnerable

Aplicación web mínima (Flask + SQLite) con una vulnerabilidad **OWASP A03:2021 (SQL Injection)**
demostrada y corregida, más un pipeline DevSecOps en GitHub Actions.

## Estructura
- `app-vulnerable/` — la aplicación (modos `vuln` / `seguro`), API con OpenAPI, Dockerfile.
- `app-vulnerable/evidencia/` — demo de la SQLi y reportes reales de escaneo con hashes SHA-256.
- `.github/workflows/scan-pasivo.yml` — análisis pasivo en cada PR (Semgrep, Gitleaks, ZAP baseline).
- `.github/workflows/scan-activo.yml` — análisis activo con aprobación humana (environment `staging`).

## Escáneres
Semgrep (SAST), Gitleaks (secretos), OWASP ZAP (DAST web + API).

_Pipeline de seguridad activado en este PR._

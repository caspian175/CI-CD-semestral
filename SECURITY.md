# Política de seguridad

Este repositorio es una demostración académica (OWASP A03:2021 — SQL Injection).

## Remediación aplicada
- Consultas parametrizadas en el modo seguro de la aplicación (`APP_MODE=seguro`).
- Cabeceras de seguridad en cada respuesta (CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy).

## Escaneo automatizado
- Pasivo en cada PR (Semgrep, Gitleaks, ZAP baseline).
- Activo con aprobación humana sobre staging (ZAP full + API scan).

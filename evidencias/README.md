# Evidencias de la PAI 4 (ST-7)

Logs completos descargados de GitHub Actions con la API (`gh api .../actions/jobs/<id>/logs`).

| Carpeta | Ejecución | Qué demuestra |
|---|---|---|
| `run-falla-gate/` | [46502408793](https://github.com/hugovrdm/juice-shop-pai4/actions/runs/46502408793) (push, enforce_gates=true) | El quality gate bloquea (SCA 29 y IaC 42 CRITICAL+HIGH), el deploy no se ejecuta y se abre un issue. Los informes se suben a DefectDojo. |
| `run-modo-aviso/` | [46505450811](https://github.com/hugovrdm/juice-shop-pai4/actions/runs/46505450811) (manual, enforce_gates=false) | Los gates solo avisan, el pipeline termina en verde y se ejecuta el deploy. DefectDojo marca como duplicados el 100 % de los hallazgos repetidos. |
| `triaje-listado/` | [46510584525](https://github.com/hugovrdm/juice-shop-pai4/actions/runs/46510584525) | Resumen de DefectDojo por herramienta y severidad y listado completo de hallazgos. |
| `triaje-falsos-positivos/` | [46510858527](https://github.com/hugovrdm/juice-shop-pai4/actions/runs/46510858527) | Hallazgos de `data/static/codefixes` marcados como falsos positivos con `scripts/mark_false_positive.py`. |
| `triaje-verificados/` | [46511069142](https://github.com/hugovrdm/juice-shop-pai4/actions/runs/46511069142) | Hallazgos reales (inyección SQL en login y búsqueda, CSP y CORS) marcados como verificados. |

`issues-quality-gate.json`: issues abiertos automáticamente cuando el gate falla.

Los informes JSON/XML/HTML de cada herramienta (artefactos `report-semgrep`, `report-trivy-sca`, `report-trivy-iac` y `report-zap`) se pueden descargar desde la página de cada ejecución en GitHub Actions, en la sección Artifacts.

## Capturas (capturas/)

| Fichero | Contenido |
|---|---|
| 01-dd-engagement-tests.png | Engagement CI-main en DefectDojo: 20 tests (4 por ejecución) con hallazgos, duplicados y mitigados |
| 02-dd-hallazgos-abiertos.png | Hallazgos abiertos ordenados por severidad; los SCA críticos aparecen como Active, Verified |
| 03-dd-falsos-positivos.png | Hallazgos cerrados: IaC de data/static/codefixes marcados Inactive, Mitigated, False Positive |
| 04-actions-run16-gate-falla.png | Ejecución devsecops #16: todos los jobs en verde salvo quality-gate; deploy omitido |
| 05-actions-dd-triage.png | Workflow dd-triage #4 marcando hallazgos verificados con el token en secrets |
| 06-issue-quality-gate.png | Issue creado automáticamente por el quality gate al bloquear el pipeline |

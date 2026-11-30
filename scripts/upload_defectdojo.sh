#!/usr/bin/env bash
# Sube los informes a DefectDojo por API. Credenciales SOLO por variables de entorno (secrets).
set -euo pipefail
DIR="${1:-reports}"
: "${DD_URL:?Falta el secret DD_URL (Settings > Secrets and variables > Actions)}"
: "${DD_TOKEN:?Falta el secret DD_TOKEN (Settings > Secrets and variables > Actions)}"
DD_URL="${DD_URL%/}"
PRODUCT="${DD_PRODUCT:-juice-shop-pai4}"
PRODUCT_TYPE="${DD_PRODUCT_TYPE:-PAI-4}"  # necesario para que auto_create_context pueda crear el producto
ENGAGEMENT="CI-${BRANCH:-local}"

upload() {  # fichero  tipo_escaner  titulo_test
  [ -f "$DIR/$1" ] || { echo "No existe $1, se omite"; return 0; }
  echo "Subiendo $1 como '$2'"
  curl -sS --fail-with-body -X POST "$DD_URL/api/v2/import-scan/" \
    -H "Authorization: Token $DD_TOKEN" \
    -F "scan_type=$2" -F "file=@$DIR/$1" \
    -F "product_type_name=$PRODUCT_TYPE" -F "product_name=$PRODUCT" -F "engagement_name=$ENGAGEMENT" \
    -F "auto_create_context=true" -F "deduplication_on_engagement=true" \
    -F "commit_hash=${COMMIT:-}" -F "branch_tag=${BRANCH:-}" \
    -F "test_title=${3:-$2}" -F "close_old_findings=false" >/dev/null
}
upload semgrep.json    "Semgrep JSON Report" "SAST Semgrep"
upload trivy-sca.json  "Trivy Scan"          "SCA Trivy"
upload trivy-iac.json  "Trivy Scan"          "IaC Trivy"
upload zap.xml         "ZAP Scan"            "DAST ZAP"

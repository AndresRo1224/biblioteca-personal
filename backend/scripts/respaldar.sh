#!/usr/bin/env bash
# Copia de seguridad de la base de datos con mongodump (MongoDB Database Tools).
# Uso: MONGODB_URI="mongodb+srv://..." ./scripts/respaldar.sh
set -euo pipefail
: "${MONGODB_URI:?Define MONGODB_URI con la cadena de conexión de Atlas}"
DESTINO="respaldos/$(date +%Y-%m-%d_%H%M)"
mongodump --uri="$MONGODB_URI" --db="${MONGODB_DB_NAME:-biblioteca}" --out="$DESTINO"
echo "Copia guardada en $DESTINO (no la subas al repositorio: contiene datos de los usuarios)."

#!/usr/bin/env bash
# Restaura una copia hecha con respaldar.sh. Reemplaza los datos actuales.
# Uso: MONGODB_URI="mongodb+srv://..." ./scripts/restaurar.sh respaldos/2026-12-05_1530
set -euo pipefail
: "${MONGODB_URI:?Define MONGODB_URI con la cadena de conexión de Atlas}"
ORIGEN="${1:?Indica la carpeta de la copia, por ejemplo respaldos/2026-12-05_1530}"
mongorestore --uri="$MONGODB_URI" --drop "$ORIGEN"

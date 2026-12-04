#!/usr/bin/env bash
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"

echo "=== Instalando Video Editor Viral ==="
if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi

./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt

if [[ -f "motion_graphics/package.json" ]]; then
  (cd motion_graphics && npm install)
fi

if [[ ! -f ".env" && -f ".env.example" ]]; then
  cp .env.example .env
fi

chmod +x edicion.sh
echo "✓ Instalación completada. Ejecuta ./edicion.sh comprobar para validar."

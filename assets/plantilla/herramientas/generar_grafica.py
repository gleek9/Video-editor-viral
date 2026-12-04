#!/usr/bin/env python3
"""Renderiza motion graphics transparentes (.mov ProRes 4444) usando Remotion."""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from comun import (
    DIR_GRAFICAS,
    DIR_MOTION,
    asegurar_carpetas,
    buscar_npx,
    configurar_utf8,
    entorno_node,
)

PLANTILLAS = (
    "LowerThird",
    "CalloutBadge",
    "SpecCard",
    "VersusCard",
    "ChapterTitle",
    "MinimalTitleCard",
    "MinimalCallout",
    "ParallaxStatGrid",
    "ParallaxSpecGrid",
    "ParallaxVersusGrid",
    "ParallaxChartGrid",
    "CalloutPointer",
    "TikTokSubtitles",
)


def renderizar_grafica(plantilla: str, props: dict, archivo_salida: str) -> Path:
    asegurar_carpetas()
    if plantilla not in PLANTILLAS:
        raise ValueError(f"Plantilla desconocida '{plantilla}'. Opciones: {', '.join(PLANTILLAS)}")

    salida = Path(archivo_salida)
    if not salida.is_absolute():
        salida = DIR_GRAFICAS / salida
    if salida.suffix.lower() != ".mov":
        salida = salida.with_suffix(".mov")
    salida.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", encoding="utf-8", delete=False
    ) as tmp:
        json.dump(props, tmp, ensure_ascii=False)
        props_file = Path(tmp.name)

    try:
        cmd = [
            buscar_npx(),
            "remotion",
            "render",
            "src/index.ts",
            plantilla,
            str(salida.resolve()),
            "--props",
            str(props_file.resolve()),
            "--codec=prores",
            "--prores-profile=4444",
            "--image-format=png",
            "--pixel-format=yuva444p10le",
            "--concurrency=50%",
            "--log=error",
        ]
        print(f"Renderizando gráfica {plantilla} -> {salida.name} (ProRes 4444 transparente)...")
        res = subprocess.run(cmd, cwd=DIR_MOTION, env=entorno_node())
        if res.returncode != 0 or not salida.exists():
            raise RuntimeError(f"Error al renderizar {plantilla} con Remotion.")
    finally:
        props_file.unlink(missing_ok=True)
    print(f"✓ Gráfica lista: {salida}")
    return salida


def main() -> None:
    configurar_utf8()
    parser = argparse.ArgumentParser(description="Genera motion graphics transparentes .mov para Premiere Pro.")
    parser.add_argument("plantilla", choices=PLANTILLAS, help="Nombre de la plantilla")
    parser.add_argument("props_json", help="Ruta a archivo .json o JSON en texto con las propiedades")
    parser.add_argument("salida", help="Nombre o ruta del .mov de salida (se guarda en 4_graficas/)")
    args = parser.parse_args()

    posible_ruta = Path(args.props_json)
    if posible_ruta.exists() and posible_ruta.is_file():
        props = json.loads(posible_ruta.read_text(encoding="utf-8"))
    else:
        props = json.loads(args.props_json)

    renderizar_grafica(args.plantilla, props, args.salida)


if __name__ == "__main__":
    main()

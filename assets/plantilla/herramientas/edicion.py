#!/usr/bin/env python3
"""Edición Premiere IA — CLI portable.

Comandos:
  edicion comprobar                                Verifica dependencias, GPU CUDA y claves API
  edicion analizar <video_o_carpeta>               Analiza videos de referencia para entrenar estilo
  edicion transcribir [ruta_mp4]                   Transcribe el video base (GPU CUDA + respaldo CPU)
  edicion catalogar [carpeta1 carpeta2 ...]        Cataloga clips propios y saca miniaturas
  edicion stock "consulta" [--solo-buscar]         Busca, previsualiza y descarga clips de stock
  edicion grafica <Plantilla> <props.json> <out>   Renderiza motion graphic .mov transparente
  edicion xml <plan_edicion.json> [salida.xml]     Genera proyecto .xml editable para Premiere Pro
"""
from __future__ import annotations

import subprocess
import sys

from comun import (
    DIR_MOTION,
    DIR_VIDEO_BASE,
    asegurar_carpetas,
    buscar_ffmpeg,
    buscar_npx,
    cargar_env,
    configurar_utf8,
    entorno_node,
)


def cmd_comprobar(_: list[str]) -> None:
    asegurar_carpetas()
    env = cargar_env()
    ok_total = True

    def linea(ok: bool, msg: str) -> None:
        nonlocal ok_total
        ok_total = ok_total and ok
        print(("  ✓ " if ok else "  ✗ ") + msg)

    print("Edición Premiere IA — Comprobación del sistema")
    try:
        ff = buscar_ffmpeg()
        linea(True, f"FFmpeg listo ({ff})")
    except Exception as exc:
        linea(False, str(exc))

    for mod, desc in (
        ("faster_whisper", "faster-whisper (transcripción con timestamps)"),
        ("av", "PyAV (lectura de resolución/FPS/duración)"),
    ):
        try:
            __import__(mod)
            linea(True, desc)
        except Exception:
            linea(False, f"Falta {desc}")

    try:
        import ctranslate2
        import transcribir

        transcribir._registrar_dlls_cuda()
        gpus = ctranslate2.get_cuda_device_count()
        print(
            f"  {'✓' if gpus > 0 else '·'} Aceleración GPU CUDA (Whisper): "
            + (f"{gpus} GPU detectada (respaldo automático en CPU)" if gpus > 0 else "no detectada, usando CPU")
        )
    except Exception:
        pass

    try:
        npx = buscar_npx()
        linea(True, f"Node / npx listo ({npx})")
    except Exception as exc:
        linea(False, str(exc))

    nm = DIR_MOTION / "node_modules" / "remotion"
    linea(nm.exists(), "Remotion disponible en motion_graphics/node_modules")

    if nm.exists():
        tsc = subprocess.run(
            [buscar_npx(), "tsc", "--noEmit", "-p", "."],
            cwd=DIR_MOTION,
            env=entorno_node(),
            capture_output=True,
            text=True,
        )
        linea(tsc.returncode == 0, "Plantillas TypeScript de motion_graphics compilan sin errores")

    tiene_pexels = bool(env.get("PEXELS_API_KEY", "").strip())
    tiene_pixabay = bool(env.get("PIXABAY_API_KEY", "").strip())
    print(f"  {'✓' if tiene_pexels else '·'} API Pexels (stock): {'configurada' if tiene_pexels else 'pendiente en .env'}")
    print(f"  {'✓' if tiene_pixabay else '·'} API Pixabay (stock): {'configurada' if tiene_pixabay else 'pendiente en .env'}")

    videos_base = list(DIR_VIDEO_BASE.glob("*.mp4")) + list(DIR_VIDEO_BASE.glob("*.mov"))
    print(f"  · Videos en 1_video_base/: {len(videos_base)}")

    sys.exit(0 if ok_total else 1)


def main() -> None:
    configurar_utf8()
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "ayuda"):
        print(__doc__)
        sys.exit(0)

    cmd = sys.argv[1].lower()
    resto = sys.argv[2:]

    if cmd == "comprobar":
        cmd_comprobar(resto)
    elif cmd == "analizar":
        import analizar_referencia

        sys.argv = ["analizar_referencia.py", *resto]
        analizar_referencia.main()
    elif cmd == "transcribir":
        import transcribir

        sys.argv = ["transcribir.py", *resto]
        transcribir.main()
    elif cmd == "catalogar":
        import catalogar_clips

        sys.argv = ["catalogar_clips.py", *resto]
        catalogar_clips.main()
    elif cmd == "stock":
        import buscar_stock

        sys.argv = ["buscar_stock.py", *resto]
        buscar_stock.main()
    elif cmd == "grafica":
        import generar_grafica

        sys.argv = ["generar_grafica.py", *resto]
        generar_grafica.main()
    elif cmd == "xml":
        import generar_xml_premiere

        sys.argv = ["generar_xml_premiere.py", *resto]
        generar_xml_premiere.main()
    else:
        print(f"Comando desconocido: {cmd}\n")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()

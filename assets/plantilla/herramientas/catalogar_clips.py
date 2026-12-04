#!/usr/bin/env python3
"""Escanea carpetas de clips propios, extrae metadatos y tiras de fotogramas de vista previa."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from comun import (
    DIR_CACHE_FRAMES,
    DIR_CLIPS_PROPIOS,
    DIR_SALIDA,
    EXTENSIONES_VIDEO,
    PROYECTO_PADRE,
    asegurar_carpetas,
    buscar_ffmpeg,
    configurar_utf8,
    info_media,
)


def detectar_orientacion(video: Path, ancho: int, alto: int) -> str:
    """Detecta vertical si alto > ancho o si alguna carpeta padre inicia con 'V ' o 'V'."""
    for parte in video.parts[:-1]:
        if parte == "V" or parte.startswith("V "):
            return "vertical"
    return "vertical" if alto > ancho else "horizontal"


def extraer_preview_strip(video: Path, duracion: float, ffmpeg_exe: str) -> str | None:
    """Genera una tira horizontal de 3 fotogramas (15%, 50%, 85%) en _cache_frames."""
    if duracion <= 0:
        return None
    clave = hashlib.sha1(f"{video.resolve()}|{video.stat().st_mtime}".encode("utf-8")).hexdigest()[:12]
    DIR_CACHE_FRAMES.mkdir(parents=True, exist_ok=True)
    strip_out = DIR_CACHE_FRAMES / f"{clave}_strip.jpg"
    if strip_out.exists():
        return str(strip_out.resolve())

    tiempos = [max(0.0, min(duracion - 0.1, duracion * p)) for p in (0.15, 0.50, 0.85)]
    cmd = [ffmpeg_exe, "-v", "error", "-y"]
    for t in tiempos:
        cmd.extend(["-ss", f"{t:.2f}", "-i", str(video)])
    cmd.extend(
        [
            "-filter_complex",
            "[0:v]scale=480:-2[v0];[1:v]scale=480:-2[v1];[2:v]scale=480:-2[v2];[v0][v1][v2]hstack=inputs=3",
            "-frames:v",
            "1",
            "-q:v",
            "4",
            str(strip_out),
        ]
    )
    subprocess.run(cmd, check=False)
    return str(strip_out.resolve()) if strip_out.exists() else None


def catalogar_carpetas(carpetas: list[Path], sin_frames: bool = False) -> Path:
    """Recorre recursivamente las carpetas dadas y genera catalogo_clips.json preservando descripciones."""
    asegurar_carpetas()
    ffmpeg_exe = buscar_ffmpeg()
    salida = DIR_SALIDA / "catalogo_clips.json"

    previos: dict[str, dict] = {}
    if salida.exists():
        try:
            data_prev = json.loads(salida.read_text(encoding="utf-8"))
            for item in data_prev.get("clips", []):
                previos[item.get("ruta", "")] = item
        except Exception:
            pass

    videos: list[Path] = []
    for carpeta in carpetas:
        if not carpeta.exists():
            print(f"⚠ Carpeta no encontrada (se omite): {carpeta}")
            continue
        for p in sorted(carpeta.rglob("*")):
            if p.is_file() and p.suffix.lower() in EXTENSIONES_VIDEO:
                videos.append(p)

    catalogo = []
    print(f"Catalogando {len(videos)} videos...")
    for idx, vid in enumerate(videos, start=1):
        try:
            meta = info_media(vid)
            orient = detectar_orientacion(vid, meta["ancho"], meta["alto"])
            strip = None if sin_frames else extraer_preview_strip(vid, meta["duracion"], ffmpeg_exe)
            prev = previos.get(meta["ruta"], {})

            rel_carpeta = str(vid.parent.relative_to(DIR_CLIPS_PROPIOS)) if DIR_CLIPS_PROPIOS in vid.parents else vid.parent.name
            meta["carpeta"] = rel_carpeta
            meta["orientacion"] = orient
            meta["preview_strip"] = strip
            for campo in ("nombre_descriptivo", "descripcion", "etiquetas", "tramos_utiles", "tramos_evitar"):
                if campo in prev:
                    meta[campo] = prev[campo]

            catalogo.append(meta)
            print(f"  [{idx}/{len(videos)}] {rel_carpeta}/{vid.name} ({meta['duracion']:.1f}s, {meta['ancho']}x{meta['alto']}, {orient})")
        except Exception as exc:
            print(f"  ✗ Error leyendo {vid.name}: {exc}")

    salida.write_text(json.dumps({"total": len(catalogo), "clips": catalogo}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ Catálogo guardado en {salida}")
    return salida


def main() -> None:
    configurar_utf8()
    parser = argparse.ArgumentParser(description="Cataloga clips propios de video y extrae tiras de vista previa.")
    parser.add_argument("carpetas", nargs="*", help="Carpetas a escanear (por defecto: 2_clips_propios)")
    parser.add_argument("--sin-frames", action="store_true", help="Solo leer metadatos sin extraer JPG")
    args = parser.parse_args()

    if args.carpetas:
        rutas = []
        for c in args.carpetas:
            p = Path(c)
            if not p.is_absolute() and not p.exists():
                alt = PROYECTO_PADRE / c
                if alt.exists():
                    p = alt
            rutas.append(p)
    else:
        rutas = [DIR_CLIPS_PROPIOS]

    catalogar_carpetas(rutas, sin_frames=args.sin_frames)


if __name__ == "__main__":
    main()

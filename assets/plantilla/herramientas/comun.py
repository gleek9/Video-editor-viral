#!/usr/bin/env python3
"""Utilidades compartidas portables (rutas, .env, FFmpeg, PyAV, rotación y XML)."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parents[1]
PROYECTO_PADRE = RAIZ.parent

DIR_VIDEO_BASE = RAIZ / "1_video_base"
DIR_CLIPS_PROPIOS = RAIZ / "2_clips_propios"
DIR_STOCK = RAIZ / "3_stock"
DIR_GRAFICAS = RAIZ / "4_graficas"
DIR_SALIDA = RAIZ / "5_salida_premiere"
DIR_CACHE_FRAMES = DIR_SALIDA / "_cache_frames"
DIR_MOTION = RAIZ / "motion_graphics"
DIR_MUSICA = RAIZ / "musica"
DIR_SFX = RAIZ / "sfx"
DIR_REFERENCIAS = RAIZ / "referencias"

EXTENSIONES_VIDEO = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
EXTENSIONES_AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac"}
WINDOWS = os.name == "nt"


def configurar_utf8() -> None:
    """Fuerza salida UTF-8 en consola."""
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except Exception:
            pass


def cargar_env() -> dict[str, str]:
    """Carga pares KEY=VALUE desde .env si existe."""
    env = dict(os.environ)
    ruta_env = RAIZ / ".env"
    if not ruta_env.exists():
        return env
    for linea in ruta_env.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v and k not in env:
            env[k] = v
    return env


def buscar_ffmpeg() -> str:
    """Devuelve la ruta al binario ffmpeg (sistema o imageio_ffmpeg)."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError(
            "No encuentro ffmpeg. Ejecuta instalar/instalar.ps1 (o instala ffmpeg en PATH)."
        ) from exc


def buscar_npx() -> str:
    """Devuelve la ruta a npx (PATH o carpeta local node/)."""
    local = RAIZ / "node" / ("npx.cmd" if WINDOWS else "bin/npx")
    if local.exists():
        return str(local)
    exe = shutil.which("npx.cmd" if WINDOWS else "npx") or shutil.which("npx")
    if not exe:
        raise RuntimeError("No encuentro Node/npx. Instala Node.js (v20+) y agrégalo al PATH.")
    return exe


def entorno_node() -> dict[str, str]:
    """Entorno con node local agregado al PATH si existe."""
    env = cargar_env()
    nodo = RAIZ / "node" / ("" if WINDOWS else "bin")
    if nodo.exists():
        env["PATH"] = str(nodo) + os.pathsep + env.get("PATH", "")
    return env


def _rotacion_video(ruta: Path) -> int:
    """Detecta rotación en metadatos displaymatrix (90, -90, 180, 270) usando ffmpeg."""
    try:
        ff = buscar_ffmpeg()
        res = subprocess.run(
            [ff, "-hide_banner", "-i", str(ruta)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=5,
        )
        m = re.search(r"rotation of (-?\d+(?:\.\d+)?) degrees", res.stderr)
        if m:
            return int(round(float(m.group(1))))
    except Exception:
        pass
    return 0


def info_media(ruta: Path) -> dict:
    """Lee metadatos de video/audio usando PyAV sin depender de ffprobe."""
    import av

    with av.open(str(ruta)) as cont:
        dur = float(cont.duration / 1_000_000) if cont.duration else 0.0
        v_stream = cont.streams.video[0] if cont.streams.video else None
        a_stream = cont.streams.audio[0] if cont.streams.audio else None

        ancho = int(v_stream.width) if v_stream else 0
        alto = int(v_stream.height) if v_stream else 0
        rotacion = 0
        if v_stream:
            rot_meta = v_stream.metadata.get("rotate")
            if rot_meta is not None:
                try:
                    rotacion = int(round(float(rot_meta)))
                except ValueError:
                    rotacion = 0
            if rotacion == 0 and ancho > alto and ruta.suffix.lower() in EXTENSIONES_VIDEO:
                rotacion = _rotacion_video(ruta)
            if abs(rotacion) % 180 == 90:
                ancho, alto = alto, ancho

        fps = 30.0
        if v_stream:
            rate = v_stream.average_rate or v_stream.base_rate
            if rate and float(rate) > 0:
                fps = float(rate)
            if dur <= 0 and v_stream.duration and v_stream.time_base:
                dur = float(v_stream.duration * v_stream.time_base)

        return {
            "ruta": str(ruta.resolve()),
            "nombre": ruta.name,
            "duracion": round(dur, 3),
            "ancho": int(ancho),
            "alto": int(alto),
            "rotacion": rotacion,
            "fps": round(fps, 3),
            "tiene_video": v_stream is not None,
            "tiene_audio": a_stream is not None,
            "canales_audio": int(a_stream.channels) if a_stream and a_stream.channels else 2,
            "sample_rate": int(a_stream.sample_rate) if a_stream and a_stream.sample_rate else 48000,
        }


def rate_xmeml(fps: float) -> tuple[int, str, float]:
    """Convierte FPS reales en (timebase_int, ntsc_str, fps_exacto) para FCP XML / Premiere."""
    conocidos = [
        (23.976, 24, "TRUE", 24000 / 1001),
        (24.0, 24, "FALSE", 24.0),
        (25.0, 25, "FALSE", 25.0),
        (29.97, 30, "TRUE", 30000 / 1001),
        (30.0, 30, "FALSE", 30.0),
        (47.952, 48, "TRUE", 48000 / 1001),
        (48.0, 48, "FALSE", 48.0),
        (50.0, 50, "FALSE", 50.0),
        (59.94, 60, "TRUE", 60000 / 1001),
        (60.0, 60, "FALSE", 60.0),
    ]
    mejor = min(conocidos, key=lambda item: abs(item[0] - fps))
    if abs(mejor[0] - fps) < 0.15:
        return mejor[1], mejor[2], mejor[3]
    tb = max(1, int(round(fps)))
    return tb, "FALSE", float(tb)


def path_to_premiere_url(ruta: Path) -> str:
    """Genera URL compatible con Adobe Premiere Pro."""
    posix = ruta.resolve().as_posix()
    if not posix.startswith("/"):
        posix = "/" + posix
    partes = posix.split("/")
    codificadas = [partes[0]]
    for idx, p in enumerate(partes[1:], start=1):
        if idx == 1 and len(p) == 2 and p[1] == ":":
            codificadas.append(p)
        else:
            codificadas.append(quote(p, safe=""))
    return "file://localhost" + "/".join(codificadas)


def segs_a_srt(segundos: float) -> str:
    """Convierte segundos a formato HH:MM:SS,mmm para SRT."""
    ms_tot = max(0, int(round(segundos * 1000)))
    h, rem = divmod(ms_tot, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def asegurar_carpetas() -> None:
    """Crea la estructura de carpetas del proyecto si no existe."""
    for d in (
        DIR_VIDEO_BASE,
        DIR_CLIPS_PROPIOS,
        DIR_STOCK,
        DIR_GRAFICAS,
        DIR_SALIDA,
        DIR_CACHE_FRAMES,
        DIR_MOTION,
        DIR_MUSICA,
        DIR_SFX,
        DIR_REFERENCIAS,
    ):
        d.mkdir(parents=True, exist_ok=True)

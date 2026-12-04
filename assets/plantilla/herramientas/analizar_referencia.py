#!/usr/bin/env python3
"""Analiza videos de referencia (.mp4/.mov) para entrenar estilo_canal.json:
mide resolución, orientación, FPS, cadencia de cortes visuales, WPM, gancho inicial
y extrae una hoja de contactos JPG para inspección visual.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

EXTENSIONES_VIDEO = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}


def _slug(texto: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", texto.strip().lower()).strip("_")
    return s[:48] or "referencia"


def _buscar_ffmpeg() -> str:
    import shutil

    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError("No se encontró FFmpeg en PATH ni en imageio_ffmpeg.") from exc


def _info_basica(video: Path, ff: str) -> dict:
    import av

    with av.open(str(video)) as cont:
        dur = float(cont.duration / 1_000_000) if cont.duration else 0.0
        vs = cont.streams.video[0] if cont.streams.video else None
        aus = cont.streams.audio[0] if cont.streams.audio else None
        ancho = int(vs.width) if vs else 0
        alto = int(vs.height) if vs else 0
        fps = float(vs.average_rate or vs.base_rate) if vs and (vs.average_rate or vs.base_rate) else 30.0
        if vs:
            r = subprocess.run([ff, "-hide_banner", "-i", str(video)], capture_output=True, text=True, errors="ignore")
            m = re.search(r"rotation of (-?\d+(?:\.\d+)?) degrees", r.stderr)
            if m and abs(int(round(float(m.group(1))))) % 180 == 90:
                ancho, alto = alto, ancho
        orient = "vertical" if alto > ancho else "horizontal"
        return {
            "archivo": str(video.resolve()),
            "nombre": video.name,
            "duracion_s": round(dur, 2),
            "ancho": ancho,
            "alto": alto,
            "orientacion": orient,
            "fps": round(fps, 2),
            "tiene_audio": aus is not None,
        }


def _detectar_cortes(video: Path, duracion: float, ff: str, umbral: float = 0.27) -> dict:
    """Detecta cambios de escena aproximados usando el filtro select(scene) de FFmpeg."""
    if duracion <= 0:
        return {"total_cortes": 0, "ritmo_promedio_corte_s": 0.0, "cortes_primeros_10s": 0, "marcas_s": []}
    cmd = [
        ff,
        "-hide_banner",
        "-i",
        str(video),
        "-vf",
        f"select='gt(scene,{umbral})',showinfo",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    tiempos: list[float] = []
    for m in re.finditer(r"pts_time:([\d.]+)", res.stderr):
        t = round(float(m.group(1)), 2)
        if not tiempos or (t - tiempos[-1]) >= 0.4:
            tiempos.append(t)

    n_cortes = len(tiempos) + 1
    ritmo = round(duracion / max(1, n_cortes), 2)
    primeros_10 = sum(1 for t in tiempos if t <= 10.0)
    return {
        "total_cortes": n_cortes,
        "ritmo_promedio_corte_s": ritmo,
        "cortes_primeros_10s": primeros_10,
        "marcas_s": tiempos[:60],
    }


def _extraer_hoja_contactos(video: Path, duracion: float, out_jpg: Path, ff: str) -> str | None:
    """Extrae 8 fotogramas (2x4) en una sola imagen JPG para inspección visual de estilo."""
    if duracion <= 0:
        return None
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    porcentajes = (0.02, 0.08, 0.16, 0.28, 0.42, 0.58, 0.74, 0.88)
    tiempos = [max(0.0, min(duracion - 0.1, duracion * p)) for p in porcentajes]
    cmd = [ff, "-v", "error", "-y"]
    for t in tiempos:
        cmd.extend(["-ss", f"{t:.2f}", "-i", str(video)])
    filtros = [f"[{i}:v]scale=360:-2[v{i}]" for i in range(8)]
    top = "".join(f"[v{i}]" for i in range(4)) + "hstack=inputs=4[r0]"
    bot = "".join(f"[v{i}]" for i in range(4, 8)) + "hstack=inputs=4[r1]"
    cmd.extend(["-filter_complex", ";".join([*filtros, top, bot, "[r0][r1]vstack=inputs=2"]), "-frames:v", "1", "-q:v", "4", str(out_jpg)])
    subprocess.run(cmd, check=False)
    return str(out_jpg.resolve()) if out_jpg.exists() else None


def _registrar_dlls_cuda() -> None:
    if os.name != "nt":
        return
    sp = Path(sysconfig.get_paths()["purelib"])
    nvidia_dir = sp / "nvidia"
    if not nvidia_dir.exists():
        return
    rutas_bin = [str(p) for p in nvidia_dir.glob("*/bin") if p.is_dir()]
    for rb in rutas_bin:
        try:
            os.add_dll_directory(rb)
        except Exception:
            pass
    if rutas_bin:
        os.environ["PATH"] = os.pathsep.join(rutas_bin) + os.pathsep + os.environ.get("PATH", "")


def _transcribir_muestra(video: Path, ff: str, modelo: str = "small", idioma: str | None = None) -> dict:
    try:
        _registrar_dlls_cuda()
        import ctranslate2
        from faster_whisper import WhisperModel
    except Exception:
        return {"wpm": 0, "gancho_5s": "", "segmentos": []}

    with tempfile.TemporaryDirectory() as tmpdir:
        wav = Path(tmpdir) / "ref_16k.wav"
        subprocess.run([ff, "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)], check=True)
        disp = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        ctype = "float16" if disp == "cuda" else "int8"
        try:
            wm = WhisperModel(modelo, device=disp, compute_type=ctype)
            segs, info = wm.transcribe(str(wav), language=idioma, word_timestamps=True)
            segs_list = list(segs)
        except Exception:
            wm = WhisperModel(modelo, device="cpu", compute_type="int8")
            segs, info = wm.transcribe(str(wav), language=idioma, word_timestamps=True)
            segs_list = list(segs)

        palabras_tot = 0
        gancho = []
        segmentos = []
        dur_habla = 0.0
        for s in segs_list:
            txt = s.text.strip()
            if not txt:
                continue
            palabras_tot += len(txt.split())
            dur_habla = max(dur_habla, float(s.end))
            if float(s.start) <= 5.5:
                gancho.append(txt)
            segmentos.append({"inicio": round(float(s.start), 2), "fin": round(float(s.end), 2), "texto": txt})

        wpm = round((palabras_tot / max(1.0, dur_habla)) * 60.0) if palabras_tot else 0
        return {
            "idioma_detectado": getattr(info, "language", "es"),
            "wpm": wpm,
            "gancho_5s": " ".join(gancho).strip(),
            "segmentos": segmentos[:30],
        }


def analizar_video_referencia(video: Path, out_dir: Path, umbral_corte: float = 0.27, sin_transcripcion: bool = False) -> Path:
    ff = _buscar_ffmpeg()
    slug = _slug(video.stem)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = _info_basica(video, ff)
    cortes = _detectar_cortes(video, meta["duracion_s"], ff, umbral=umbral_corte)
    preview = _extraer_hoja_contactos(video, meta["duracion_s"], out_dir / f"_preview_{slug}.jpg", ff)
    voz = _transcribir_muestra(video, ff) if (meta["tiene_audio"] and not sin_transcripcion) else {}

    resultado = {
        "meta": meta,
        "ritmo_visual": cortes,
        "voz_y_gancho": voz,
        "hoja_contactos_jpg": preview,
    }
    json_out = out_dir / f"{slug}_analisis.json"
    json_out.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"✓ Referencia analizada: {video.name}\n"
        f"  - Formato: {meta['ancho']}x{meta['alto']} ({meta['orientacion']}, {meta['fps']} fps, {meta['duracion_s']}s)\n"
        f"  - Ritmo: ~1 corte cada {cortes['ritmo_promedio_corte_s']}s ({cortes['cortes_primeros_10s']} cortes en los primeros 10s)\n"
        f"  - Voz: {voz.get('wpm', 0)} WPM | Gancho: {voz.get('gancho_5s', '')[:90]}\n"
        f"  - Hoja visual (abrir con read_file): {preview}\n"
        f"  - JSON completo: {json_out}"
    )
    return json_out


def main() -> None:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Analiza videos de referencia para entrenar el estilo del canal.")
    parser.add_argument("entrada", help="Ruta a un video .mp4/.mov o carpeta con videos de referencia")
    parser.add_argument("--salida", default="referencias", help="Carpeta donde guardar el análisis y la hoja visual")
    parser.add_argument("--umbral", type=float, default=0.27, help="Sensibilidad de detección de cortes (0.15-0.45)")
    parser.add_argument("--sin-transcripcion", action="store_true", help="Omitir transcripción Whisper")
    args = parser.parse_args()

    ruta = Path(args.entrada)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe la ruta: {ruta}")

    videos = (
        sorted(p for p in ruta.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONES_VIDEO)
        if ruta.is_dir()
        else [ruta]
    )
    if not videos:
        raise RuntimeError(f"No se encontraron videos en {ruta}")

    out_dir = Path(args.salida)
    for v in videos:
        analizar_video_referencia(v, out_dir, umbral_corte=args.umbral, sin_transcripcion=args.sin_transcripcion)


if __name__ == "__main__":
    main()

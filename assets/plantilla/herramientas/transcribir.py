#!/usr/bin/env python3
"""Transcribe el video base (sin silencios) con faster-whisper y guarda JSON, TXT y SRT."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sysconfig
import tempfile
from pathlib import Path

from comun import (
    DIR_SALIDA,
    DIR_VIDEO_BASE,
    EXTENSIONES_AUDIO,
    EXTENSIONES_VIDEO,
    asegurar_carpetas,
    buscar_ffmpeg,
    cargar_env,
    configurar_utf8,
    info_media,
    segs_a_srt,
)


def localizar_video_base(ruta_arg: str | None) -> Path:
    """Devuelve el archivo pasado por argumento o el más reciente en 1_video_base/."""
    if ruta_arg:
        p = Path(ruta_arg)
        if not p.exists():
            raise FileNotFoundError(f"No existe el archivo: {p}")
        return p.resolve()

    candidatos = [
        p
        for p in DIR_VIDEO_BASE.iterdir()
        if p.is_file() and p.suffix.lower() in (EXTENSIONES_VIDEO | EXTENSIONES_AUDIO)
    ]
    if not candidatos:
        raise FileNotFoundError(
            f"No hay ningún video o audio en {DIR_VIDEO_BASE}. "
            "Coloca ahí tu .mp4 limpio (sin silencios) o pasa la ruta como argumento."
        )
    return max(candidatos, key=lambda p: p.stat().st_mtime).resolve()


def _registrar_dlls_cuda() -> None:
    """Registra rutas bin/ de nvidia-cublas-cu12 y nvidia-cudnn-cu12 en Windows."""
    if os.name != "nt":
        return
    sp = Path(sysconfig.get_paths()["purelib"])
    nvidia_dir = sp / "nvidia"
    if not nvidia_dir.exists():
        return
    rutas_bin = [str(p) for p in nvidia_dir.glob("*/bin") if p.is_dir()]
    if not rutas_bin:
        return
    for rb in rutas_bin:
        try:
            os.add_dll_directory(rb)
        except Exception:
            pass
    os.environ["PATH"] = os.pathsep.join(rutas_bin) + os.pathsep + os.environ.get("PATH", "")


def _transcribir_con_respaldo(
    wav_path: Path,
    modelo_nombre: str,
    idioma: str,
    vad: bool,
    forzar_cpu: bool = False,
) -> tuple[list[dict], list[dict], list[str], list[str], str]:
    """Ejecuta faster-whisper en GPU CUDA (float16) con respaldo automático en CPU (int8)."""
    _registrar_dlls_cuda()
    import ctranslate2
    from faster_whisper import WhisperModel

    usar_cuda = (not forzar_cpu) and ctranslate2.get_cuda_device_count() > 0
    intentos = [("cuda", "float16"), ("cpu", "int8")] if usar_cuda else [("cpu", "int8")]

    ultimo_error: Exception | None = None
    for disp, ctype in intentos:
        try:
            etiqueta = "GPU CUDA (float16)" if disp == "cuda" else "CPU (int8)"
            print(f"  → Motor Whisper: {etiqueta}")
            modelo = WhisperModel(modelo_nombre, device=disp, compute_type=ctype)
            segs_iter, info = modelo.transcribe(
                str(wav_path),
                language=idioma,
                word_timestamps=True,
                vad_filter=vad,
                condition_on_previous_text=True,
            )

            segmentos = []
            palabras = []
            lineas_txt = []
            bloques_srt = []
            for idx, seg in enumerate(segs_iter, start=1):
                texto = seg.text.strip()
                if not texto:
                    continue
                ini = round(float(seg.start), 3)
                fin = round(float(seg.end), 3)
                pals_seg = []
                for w in seg.words or []:
                    pw = w.word.strip()
                    if not pw:
                        continue
                    item_w = {
                        "palabra": pw,
                        "inicio": round(float(w.start), 3),
                        "fin": round(float(w.end), 3),
                    }
                    pals_seg.append(item_w)
                    palabras.append(item_w)

                segmentos.append(
                    {
                        "id": idx,
                        "inicio": ini,
                        "fin": fin,
                        "texto": texto,
                        "palabras": pals_seg,
                    }
                )
                lineas_txt.append(f"[{ini:07.2f}s - {fin:07.2f}s] {texto}")
                bloques_srt.append(f"{idx}\n{segs_a_srt(ini)} --> {segs_a_srt(fin)}\n{texto}\n")

            return segmentos, palabras, lineas_txt, bloques_srt, info.language
        except Exception as exc:
            ultimo_error = exc
            if disp == "cuda":
                print(f"  ⚠ CUDA no disponible ({exc}); cambiando a respaldo CPU...")
            else:
                raise
    raise RuntimeError(f"No se pudo transcribir: {ultimo_error}")


def transcribir_archivo(
    archivo: Path,
    modelo_nombre: str = "small",
    idioma: str = "es",
    vad: bool = False,
) -> Path:
    """Extrae audio temporal, ejecuta faster-whisper y guarda JSON, TXT y SRT."""
    asegurar_carpetas()
    env = cargar_env()
    modelo_nombre = env.get("EDICION_WHISPER", modelo_nombre)
    forzar_cpu = env.get("EDICION_WHISPER_DEVICE", "").strip().lower() == "cpu"

    meta = info_media(archivo)
    if not meta["tiene_audio"]:
        raise RuntimeError(f"El archivo {archivo.name} no contiene pista de audio.")

    carpeta_out = DIR_SALIDA / archivo.stem
    carpeta_out.mkdir(parents=True, exist_ok=True)

    print(f"Transcribiendo «{archivo.name}» ({meta['duracion']:.1f}s) con modelo '{modelo_nombre}'...")
    ffmpeg_exe = buscar_ffmpeg()

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_tmp = Path(tmpdir) / "audio_16k.wav"
        subprocess.run(
            [
                ffmpeg_exe,
                "-v",
                "error",
                "-y",
                "-i",
                str(archivo),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(wav_tmp),
            ],
            check=True,
        )

        segmentos, palabras, lineas_txt, bloques_srt, lang = _transcribir_con_respaldo(
            wav_tmp,
            modelo_nombre=modelo_nombre,
            idioma=idioma,
            vad=vad,
            forzar_cpu=forzar_cpu,
        )

    datos = {
        "archivo": meta,
        "idioma": lang,
        "modelo": modelo_nombre,
        "segmentos": segmentos,
        "palabras": palabras,
    }

    ruta_json = carpeta_out / "transcripcion.json"
    ruta_txt = carpeta_out / "transcripcion.txt"
    ruta_srt = carpeta_out / "subtitulos.srt"

    ruta_json.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    ruta_txt.write_text("\n".join(lineas_txt) + "\n", encoding="utf-8")
    ruta_srt.write_text("\n".join(bloques_srt), encoding="utf-8")

    print(f"✓ Transcripción lista ({len(segmentos)} frases, {len(palabras)} palabras):")
    print(f"  - {ruta_json}")
    print(f"  - {ruta_txt}")
    print(f"  - {ruta_srt}")
    return carpeta_out


def main() -> None:
    configurar_utf8()
    parser = argparse.ArgumentParser(description="Transcribe el video base con marcas de tiempo.")
    parser.add_argument("video", nargs="?", help="Ruta al video/audio (opcional, usa 1_video_base/)")
    parser.add_argument("--modelo", default="small", help="Modelo Whisper (tiny, base, small, medium)")
    parser.add_argument("--idioma", default="es", help="Idioma (default: es)")
    parser.add_argument("--vad", action="store_true", help="Activar filtro VAD de silencios")
    args = parser.parse_args()

    archivo = localizar_video_base(args.video)
    transcribir_archivo(archivo, modelo_nombre=args.modelo, idioma=args.idioma, vad=args.vad)


if __name__ == "__main__":
    main()

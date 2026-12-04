#!/usr/bin/env python3
"""Genera un proyecto XML (FCP 7 / xmeml) importable nativamente en Adobe Premiere Pro."""
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

from comun import (
    DIR_SALIDA,
    asegurar_carpetas,
    configurar_utf8,
    info_media,
    path_to_premiere_url,
    rate_xmeml,
)


def _sub(parent: ET.Element, tag: str, text: str | int | float | None = None, **attrs: str) -> ET.Element:
    el = ET.SubElement(parent, tag, attrs)
    if text is not None:
        el.text = str(text)
    return el


def _add_rate(parent: ET.Element, timebase: int, ntsc: str) -> None:
    r = _sub(parent, "rate")
    _sub(r, "timebase", timebase)
    _sub(r, "ntsc", ntsc)


def _sec_a_frames(seg: float, fps_exacto: float) -> int:
    return max(0, int(round(seg * fps_exacto)))


def _definir_file(
    parent: ET.Element,
    file_id: str,
    meta: dict,
    ruta: Path,
    tb_seq: int,
    ntsc_seq: str,
    fps_seq: float,
    registrados: set[str],
) -> None:
    if file_id in registrados:
        _sub(parent, "file", id=file_id)
        return

    registrados.add(file_id)
    f = _sub(parent, "file", id=file_id)
    _sub(f, "name", ruta.name)
    _sub(f, "pathurl", path_to_premiere_url(ruta))
    tb_f, ntsc_f, fps_f = rate_xmeml(meta["fps"] or fps_seq)
    _add_rate(f, tb_f, ntsc_f)
    _sub(f, "duration", max(1, _sec_a_frames(meta["duracion"], fps_f)))

    media = _sub(f, "media")
    if meta["tiene_video"]:
        v = _sub(media, "video")
        sc = _sub(v, "samplecharacteristics")
        _add_rate(sc, tb_f, ntsc_f)
        _sub(sc, "width", meta["ancho"] or 1920)
        _sub(sc, "height", meta["alto"] or 1080)
        _sub(sc, "anamorphic", "FALSE")
        _sub(sc, "pixelaspectratio", "square")
        _sub(sc, "fielddominance", "none")
    if meta["tiene_audio"]:
        a = _sub(media, "audio")
        sc = _sub(a, "samplecharacteristics")
        _sub(sc, "depth", 16)
        _sub(sc, "samplerate", meta.get("sample_rate", 48000))
        _sub(a, "channelcount", min(2, meta.get("canales_audio", 2)))


def _agregar_escala_si_difiere(
    clipitem: ET.Element,
    w_clip: int,
    h_clip: int,
    w_seq: int,
    h_seq: int,
    zoom_suave: bool = False,
    in_f: int = 0,
    out_f: int = 0,
    zoom_factor: float = 1.06,
    escala_fija: float | None = None,
) -> None:
    difiere = w_clip > 0 and h_clip > 0 and (w_clip != w_seq or h_clip != h_seq)
    if escala_fija is None and not difiere and not zoom_suave:
        return
    if escala_fija is not None:
        escala_base = round(float(escala_fija), 2)
    else:
        escala_base = round(max(w_seq / w_clip, h_seq / h_clip) * 100.0, 2) if difiere else 100.0
    flt = _sub(clipitem, "filter")
    eff = _sub(flt, "effect")
    _sub(eff, "name", "Basic Motion")
    _sub(eff, "effectid", "basic")
    _sub(eff, "effectcategory", "motion")
    _sub(eff, "effecttype", "motion")
    _sub(eff, "mediatype", "video")
    param = _sub(eff, "parameter", authoringApp="PremierePro")
    _sub(param, "parameterid", "scale")
    _sub(param, "name", "Scale")
    _sub(param, "valuemin", 0)
    _sub(param, "valuemax", 1000)
    _sub(param, "value", escala_base)
    if zoom_suave and out_f > in_f:
        escala_fin = round(escala_base * zoom_factor, 2)
        for kf_when, kf_val in ((in_f, escala_base), (out_f, escala_fin)):
            kf = _sub(param, "keyframe")
            _sub(kf, "when", kf_when)
            _sub(kf, "value", kf_val)


def _agregar_gaussian_blur(clipitem: ET.Element, radio: float = 100.0) -> None:
    """Agrega filtro Gaussian Blur (compatible con FCP7 XML / Premiere Pro) para fondos verticales."""
    flt = _sub(clipitem, "filter")
    eff = _sub(flt, "effect")
    _sub(eff, "name", "Gaussian Blur")
    _sub(eff, "effectid", "Gaussian Blur")
    _sub(eff, "effectcategory", "Blur")
    _sub(eff, "effecttype", "filter")
    _sub(eff, "mediatype", "video")
    param = _sub(eff, "parameter")
    _sub(param, "parameterid", "radius")
    _sub(param, "name", "Radius")
    _sub(param, "valuemin", 0)
    _sub(param, "valuemax", 1000)
    _sub(param, "value", round(float(radio), 2))


def _agregar_nivel_audio(clipitem: ET.Element, ganancia: float) -> None:
    flt = _sub(clipitem, "filter")
    eff = _sub(flt, "effect")
    _sub(eff, "name", "Audio Levels")
    _sub(eff, "effectid", "audiolevels")
    _sub(eff, "effectcategory", "audiolevels")
    _sub(eff, "effecttype", "audiolevels")
    _sub(eff, "mediatype", "audio")
    param = _sub(eff, "parameter", authoringApp="PremierePro")
    _sub(param, "parameterid", "level")
    _sub(param, "name", "Level")
    _sub(param, "valuemin", 0)
    _sub(param, "valuemax", 3.98109)
    _sub(param, "value", round(ganancia, 4))


def construir_xml_desde_plan(plan_path: Path, salida_xml: Path | None = None) -> Path:
    asegurar_carpetas()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    base_path = Path(plan["video_base"]).resolve()
    if not base_path.exists():
        raise FileNotFoundError(f"No existe el video_base: {base_path}")

    cache_meta: dict[str, dict] = {}
    file_ids: dict[str, str] = {}
    registrados: set[str] = set()

    def obtener_media(ruta: Path) -> tuple[str, dict]:
        clave = str(ruta.resolve())
        if clave not in cache_meta:
            cache_meta[clave] = info_media(ruta)
            file_ids[clave] = f"file-{len(file_ids) + 1}"
        return file_ids[clave], cache_meta[clave]

    base_fid, base_meta = obtener_media(base_path)
    w_seq = int(plan.get("ancho") or base_meta["ancho"] or 1920)
    h_seq = int(plan.get("alto") or base_meta["alto"] or 1080)
    fps_input = float(plan.get("fps") or base_meta["fps"] or 30.0)
    tb, ntsc, fps_exacto = rate_xmeml(fps_input)

    dur_src_frames = max(1, _sec_a_frames(base_meta["duracion"], fps_exacto))
    tramos_raw = plan.get("tramos_video_base") or []
    if not tramos_raw and ("video_base_in" in plan or "video_base_duracion" in plan):
        in_u = float(plan.get("video_base_in", 0.0))
        dur_u = float(plan.get("video_base_duracion", max(0.1, base_meta["duracion"] - in_u)))
        tramos_raw = [{"in_clip": in_u, "duracion": dur_u}]

    tramos_base: list[dict] = []
    if tramos_raw:
        cursor_f = 0
        for idx, tr in enumerate(tramos_raw, start=1):
            in_s = max(0.0, float(tr.get("in_clip", 0.0)))
            dur_s = max(0.05, float(tr.get("duracion", 0.0)))
            in_f = min(_sec_a_frames(in_s, fps_exacto), max(0, dur_src_frames - 2))
            req_f = _sec_a_frames(dur_s, fps_exacto)
            used_f = max(1, min(req_f, dur_src_frames - in_f))
            tramos_base.append(
                {
                    "nombre": tr.get("etiqueta") or base_path.name,
                    "start_f": cursor_f,
                    "end_f": cursor_f + used_f,
                    "in_f": in_f,
                    "out_f": in_f + used_f,
                    "clipindex": idx,
                    "v1_id": "",
                    "a1_id": "",
                }
            )
            cursor_f += used_f
        dur_base_frames = max(1, cursor_f)
    else:
        tramos_base = [
            {
                "nombre": base_path.name,
                "start_f": 0,
                "end_f": dur_src_frames,
                "in_f": 0,
                "out_f": dur_src_frames,
                "clipindex": 1,
                "v1_id": "",
                "a1_id": "",
            }
        ]
        dur_base_frames = dur_src_frames

    dur_seq_seg = dur_base_frames / fps_exacto
    nombre_seq = plan.get("nombre_secuencia") or f"{base_path.stem}_Edicion_IA"

    root = ET.Element("xmeml", version="4")
    seq = _sub(root, "sequence", id="sequence-1")
    _sub(seq, "name", nombre_seq)
    _sub(seq, "duration", dur_base_frames)
    _add_rate(seq, tb, ntsc)

    media = _sub(seq, "media")
    video = _sub(media, "video")
    fmt = _sub(video, "format")
    sc = _sub(fmt, "samplecharacteristics")
    _add_rate(sc, tb, ntsc)
    _sub(sc, "width", w_seq)
    _sub(sc, "height", h_seq)
    _sub(sc, "anamorphic", "FALSE")
    _sub(sc, "pixelaspectratio", "square")
    _sub(sc, "fielddominance", "none")

    clip_counter = 0

    def next_clip_id() -> str:
        nonlocal clip_counter
        clip_counter += 1
        return f"clipitem-{clip_counter}"

    # Fondo desenfocado opcional (debajo del video principal cuando base es 16:9 y secuencia 9:16)
    fondo_blur = bool(plan.get("fondo_desenfocado_base", False))
    blur_radio = float(plan.get("desenfoque_fondo", 100.0))
    escala_base_cfg = plan.get("escala_base")
    escala_fija_base = float(escala_base_cfg) if escala_base_cfg is not None else None
    track_v_principal = 2 if fondo_blur else 1

    if fondo_blur:
        v_fondo = _sub(video, "track")
        for tr in tramos_base:
            ci_bg = _sub(v_fondo, "clipitem", id=next_clip_id())
            _sub(ci_bg, "name", f"{tr['nombre']} (Fondo Blur)")
            _sub(ci_bg, "enabled", "TRUE")
            _sub(ci_bg, "duration", dur_src_frames)
            _add_rate(ci_bg, tb, ntsc)
            _sub(ci_bg, "start", tr["start_f"])
            _sub(ci_bg, "end", tr["end_f"])
            _sub(ci_bg, "in", tr["in_f"])
            _sub(ci_bg, "out", tr["out_f"])
            _definir_file(ci_bg, base_fid, base_meta, base_path, tb, ntsc, fps_exacto, registrados)
            _agregar_escala_si_difiere(ci_bg, base_meta["ancho"], base_meta["alto"], w_seq, h_seq)
            _agregar_gaussian_blur(ci_bg, radio=blur_radio)

    # Pista V1 (o V2 si hay fondo blur): Video base limpio (completo o por tramos para Shorts)
    v1 = _sub(video, "track")
    escalar_base = plan.get("escalar_base", True)
    for tr in tramos_base:
        v1_id = next_clip_id()
        a1_id = next_clip_id() if base_meta["tiene_audio"] else None
        tr["v1_id"] = v1_id
        tr["a1_id"] = a1_id or ""

        ci_v1 = _sub(v1, "clipitem", id=v1_id)
        _sub(ci_v1, "name", tr["nombre"])
        _sub(ci_v1, "enabled", "TRUE")
        _sub(ci_v1, "duration", dur_src_frames)
        _add_rate(ci_v1, tb, ntsc)
        _sub(ci_v1, "start", tr["start_f"])
        _sub(ci_v1, "end", tr["end_f"])
        _sub(ci_v1, "in", tr["in_f"])
        _sub(ci_v1, "out", tr["out_f"])
        _definir_file(ci_v1, base_fid, base_meta, base_path, tb, ntsc, fps_exacto, registrados)
        if escalar_base or escala_fija_base is not None or tr.get("zoom_suave") or plan.get("zoom_suave_base"):
            _agregar_escala_si_difiere(
                ci_v1,
                base_meta["ancho"],
                base_meta["alto"],
                w_seq,
                h_seq,
                zoom_suave=bool(tr.get("zoom_suave", plan.get("zoom_suave_base", False))),
                in_f=tr["in_f"],
                out_f=tr["out_f"],
                escala_fija=escala_fija_base,
            )
        if a1_id:
            lnk = _sub(ci_v1, "link")
            _sub(lnk, "linkclipref", v1_id)
            _sub(lnk, "mediatype", "video")
            _sub(lnk, "trackindex", track_v_principal)
            _sub(lnk, "clipindex", tr["clipindex"])
            lnk2 = _sub(ci_v1, "link")
            _sub(lnk2, "linkclipref", a1_id)
            _sub(lnk2, "mediatype", "audio")
            _sub(lnk2, "trackindex", 1)
            _sub(lnk2, "clipindex", tr["clipindex"])

    # Pista V2: B-roll (clips propios + videos de stock), evitando micro-huecos (<1.2s) que generan parpadeos
    brolls = sorted(plan.get("brolls", []), key=lambda x: float(x["inicio_timeline"]))
    if brolls:
        v2 = _sub(video, "track")
        preparados: list[dict] = []
        for item in brolls:
            ruta = Path(item["archivo"]).resolve()
            if not ruta.exists():
                print(f"⚠ B-roll no encontrado (se omite): {ruta}")
                continue
            fid, meta = obtener_media(ruta)
            # Margen de seguridad de 3 frames antes del EOF para evitar frames negros/parpadeos en Premiere
            max_src_frames = max(1, _sec_a_frames(meta["duracion"], fps_exacto) - 3)

            ini_tl = max(0.0, float(item["inicio_timeline"]))
            dur = float(item["duracion"])
            in_s = max(0.0, float(item.get("in_clip", 0.0)))
            in_f = min(_sec_a_frames(in_s, fps_exacto), max(0, max_src_frames - 2))
            disp_frames = max(0, max_src_frames - in_f)

            start_f = _sec_a_frames(ini_tl, fps_exacto)
            req_frames = _sec_a_frames(dur, fps_exacto)
            used_frames = min(req_frames, disp_frames, max(0, dur_base_frames - start_f))
            end_f = start_f + used_frames
            if end_f <= start_f:
                continue

            preparados.append(
                {
                    "item": item,
                    "ruta": ruta,
                    "fid": fid,
                    "meta": meta,
                    "max_src_frames": max_src_frames,
                    "start_f": start_f,
                    "end_f": end_f,
                    "in_f": in_f,
                }
            )

        min_gap_frames = _sec_a_frames(1.2, fps_exacto)
        for idx in range(1, len(preparados)):
            prev = preparados[idx - 1]
            curr = preparados[idx]
            if curr["start_f"] < prev["end_f"]:
                # Evitar solapamiento en la misma pista V2
                curr["start_f"] = prev["end_f"]
            elif 0 < (curr["start_f"] - prev["end_f"]) < min_gap_frames:
                # Cerrar micro-hueco (<1.2s) extendiendo el clip anterior si tiene margen, o adelantando el siguiente
                gap = curr["start_f"] - prev["end_f"]
                prev_headroom = max(0, prev["max_src_frames"] - (prev["in_f"] + (prev["end_f"] - prev["start_f"])))
                ext = min(gap, prev_headroom)
                prev["end_f"] += ext
                if prev["end_f"] < curr["start_f"]:
                    curr["start_f"] = prev["end_f"]

        for p in preparados:
            if p["end_f"] <= p["start_f"]:
                continue
            item = p["item"]
            meta = p["meta"]
            out_f = p["in_f"] + (p["end_f"] - p["start_f"])

            ci = _sub(v2, "clipitem", id=next_clip_id())
            _sub(ci, "name", item.get("etiqueta") or p["ruta"].name)
            _sub(ci, "enabled", "TRUE")
            _sub(ci, "duration", max(1, _sec_a_frames(meta["duracion"], fps_exacto)))
            _add_rate(ci, tb, ntsc)
            _sub(ci, "start", p["start_f"])
            _sub(ci, "end", p["end_f"])
            _sub(ci, "in", p["in_f"])
            _sub(ci, "out", out_f)
            _definir_file(ci, p["fid"], meta, p["ruta"], tb, ntsc, fps_exacto, registrados)
            if item.get("escalar", True) or item.get("zoom_suave"):
                _agregar_escala_si_difiere(
                    ci,
                    meta["ancho"],
                    meta["alto"],
                    w_seq,
                    h_seq,
                    zoom_suave=bool(item.get("zoom_suave", False)),
                    in_f=p["in_f"],
                    out_f=out_f,
                )

    # Pista V3: Motion Graphics transparentes (.mov ProRes 4444)
    graficas = sorted(plan.get("graficas", []), key=lambda x: float(x["inicio_timeline"]))
    if graficas:
        v3 = _sub(video, "track")
        for item in graficas:
            ruta = Path(item["archivo"]).resolve()
            if not ruta.exists():
                print(f"⚠ Gráfica no encontrada (se omite): {ruta}")
                continue
            fid, meta = obtener_media(ruta)
            ini_tl = max(0.0, float(item["inicio_timeline"]))
            dur = float(item.get("duracion") or meta["duracion"])
            dur = min(dur, meta["duracion"])

            start_f = _sec_a_frames(ini_tl, fps_exacto)
            end_f = min(dur_base_frames, _sec_a_frames(ini_tl + dur, fps_exacto))
            max_g_frames = max(1, _sec_a_frames(meta["duracion"], fps_exacto))
            end_f = min(end_f, start_f + max_g_frames)
            if end_f <= start_f:
                continue

            ci = _sub(v3, "clipitem", id=next_clip_id())
            _sub(ci, "name", item.get("etiqueta") or ruta.name)
            _sub(ci, "enabled", "TRUE")
            _sub(ci, "duration", max_g_frames)
            _add_rate(ci, tb, ntsc)
            _sub(ci, "start", start_f)
            _sub(ci, "end", end_f)
            _sub(ci, "in", 0)
            _sub(ci, "out", end_f - start_f)
            _definir_file(ci, fid, meta, ruta, tb, ntsc, fps_exacto, registrados)
            if item.get("escalar", True):
                _agregar_escala_si_difiere(ci, meta["ancho"], meta["alto"], w_seq, h_seq)

    # Pista V4: Subtítulos llamativos estilo TikTok/Shorts (.mov ProRes 4444 transparente)
    sub_raw = plan.get("subtitulos")
    subtitulos_lista = sub_raw if isinstance(sub_raw, list) else ([sub_raw] if isinstance(sub_raw, dict) and sub_raw.get("archivo") else [])
    if subtitulos_lista:
        v4 = _sub(video, "track")
        for item in sorted(subtitulos_lista, key=lambda x: float(x.get("inicio_timeline", 0.0))):
            ruta = Path(item["archivo"]).resolve()
            if not ruta.exists():
                print(f"⚠ Subtítulos no encontrados (se omiten): {ruta}")
                continue
            fid, meta = obtener_media(ruta)
            ini_tl = max(0.0, float(item.get("inicio_timeline", 0.0)))
            dur = float(item.get("duracion") or meta["duracion"])
            dur = min(dur, meta["duracion"])

            start_f = _sec_a_frames(ini_tl, fps_exacto)
            end_f = min(dur_base_frames, _sec_a_frames(ini_tl + dur, fps_exacto))
            max_s_frames = max(1, _sec_a_frames(meta["duracion"], fps_exacto))
            end_f = min(end_f, start_f + max_s_frames)
            if end_f <= start_f:
                continue

            ci = _sub(v4, "clipitem", id=next_clip_id())
            _sub(ci, "name", item.get("etiqueta") or ruta.name)
            _sub(ci, "enabled", "TRUE")
            _sub(ci, "duration", max_s_frames)
            _add_rate(ci, tb, ntsc)
            _sub(ci, "start", start_f)
            _sub(ci, "end", end_f)
            _sub(ci, "in", 0)
            _sub(ci, "out", end_f - start_f)
            _definir_file(ci, fid, meta, ruta, tb, ntsc, fps_exacto, registrados)
            if item.get("escalar", True):
                _agregar_escala_si_difiere(ci, meta["ancho"], meta["alto"], w_seq, h_seq)

    # Pistas de Audio
    audio = _sub(media, "audio")
    _sub(audio, "numOutputChannels", 2)
    afmt = _sub(audio, "format")
    asc = _sub(afmt, "samplecharacteristics")
    _sub(asc, "depth", 16)
    _sub(asc, "samplerate", 48000)

    # A1: Audio principal del video base
    if base_meta["tiene_audio"]:
        a1 = _sub(audio, "track")
        for tr in tramos_base:
            a1_id = tr["a1_id"]
            v1_id = tr["v1_id"]
            ci_a1 = _sub(a1, "clipitem", id=a1_id)
            _sub(ci_a1, "name", tr["nombre"])
            _sub(ci_a1, "enabled", "TRUE")
            _sub(ci_a1, "duration", dur_src_frames)
            _add_rate(ci_a1, tb, ntsc)
            _sub(ci_a1, "start", tr["start_f"])
            _sub(ci_a1, "end", tr["end_f"])
            _sub(ci_a1, "in", tr["in_f"])
            _sub(ci_a1, "out", tr["out_f"])
            _definir_file(ci_a1, base_fid, base_meta, base_path, tb, ntsc, fps_exacto, registrados)
            lnk = _sub(ci_a1, "link")
            _sub(lnk, "linkclipref", v1_id)
            _sub(lnk, "mediatype", "video")
            _sub(lnk, "trackindex", track_v_principal)
            _sub(lnk, "clipindex", tr["clipindex"])
            lnk2 = _sub(ci_a1, "link")
            _sub(lnk2, "linkclipref", a1_id)
            _sub(lnk2, "mediatype", "audio")
            _sub(lnk2, "trackindex", 1)
            _sub(lnk2, "clipindex", tr["clipindex"])

    # A2: Música de fondo opcional (soporta "musicas": [...] con tiempos o "musica": {...} en bucle)
    musicas_lista = plan.get("musicas") or []
    musica_cfg = plan.get("musica")
    if musicas_lista or (musica_cfg and musica_cfg.get("archivo")):
        a2 = _sub(audio, "track")

        def _ganancia_musica(cfg: dict) -> float:
            if "volumen_db" in cfg and cfg["volumen_db"] is not None:
                return float(10 ** (float(cfg["volumen_db"]) / 20.0))
            return float(cfg.get("volumen_lineal", 10 ** (-31.5 / 20.0)))

        if musicas_lista:
            for item_m in sorted(musicas_lista, key=lambda x: float(x.get("inicio_timeline", 0.0))):
                m_path = Path(item_m["archivo"]).resolve()
                if not m_path.exists():
                    print(f"⚠ Música no encontrada (se omite): {m_path}")
                    continue
                mfid, mmeta = obtener_media(m_path)
                ganancia = _ganancia_musica(item_m)
                ini_tl = max(0.0, float(item_m.get("inicio_timeline", 0.0)))
                in_m = max(0.0, float(item_m.get("in_clip", 0.0)))
                dur_disp = max(0.1, mmeta["duracion"] - in_m)
                dur_m = min(float(item_m.get("duracion", dur_disp)), dur_disp, max(0.1, dur_seq_seg - ini_tl))
                st_f = _sec_a_frames(ini_tl, fps_exacto)
                en_f = _sec_a_frames(ini_tl + dur_m, fps_exacto)
                if en_f <= st_f:
                    continue
                in_f = _sec_a_frames(in_m, fps_exacto)
                ci_m = _sub(a2, "clipitem", id=next_clip_id())
                _sub(ci_m, "name", m_path.name)
                _sub(ci_m, "enabled", "TRUE")
                _sub(ci_m, "duration", max(1, _sec_a_frames(mmeta["duracion"], fps_exacto)))
                _add_rate(ci_m, tb, ntsc)
                _sub(ci_m, "start", st_f)
                _sub(ci_m, "end", en_f)
                _sub(ci_m, "in", in_f)
                _sub(ci_m, "out", in_f + (en_f - st_f))
                _definir_file(ci_m, mfid, mmeta, m_path, tb, ntsc, fps_exacto, registrados)
                _agregar_nivel_audio(ci_m, ganancia)
        elif musica_cfg and musica_cfg.get("archivo"):
            m_path = Path(musica_cfg["archivo"]).resolve()
            if m_path.exists():
                mfid, mmeta = obtener_media(m_path)
                ganancia = _ganancia_musica(musica_cfg)
                dur_musica_s = mmeta["duracion"]
                pos_tl = 0.0
                while pos_tl < dur_seq_seg - 0.1 and dur_musica_s > 0.2:
                    tramo = min(dur_musica_s, dur_seq_seg - pos_tl)
                    st_f = _sec_a_frames(pos_tl, fps_exacto)
                    en_f = _sec_a_frames(pos_tl + tramo, fps_exacto)
                    if en_f <= st_f:
                        break
                    ci_m = _sub(a2, "clipitem", id=next_clip_id())
                    _sub(ci_m, "name", m_path.name)
                    _sub(ci_m, "enabled", "TRUE")
                    _sub(ci_m, "duration", max(1, _sec_a_frames(dur_musica_s, fps_exacto)))
                    _add_rate(ci_m, tb, ntsc)
                    _sub(ci_m, "start", st_f)
                    _sub(ci_m, "end", en_f)
                    _sub(ci_m, "in", 0)
                    _sub(ci_m, "out", en_f - st_f)
                    _definir_file(ci_m, mfid, mmeta, m_path, tb, ntsc, fps_exacto, registrados)
                    _agregar_nivel_audio(ci_m, ganancia)
                    pos_tl += tramo

    # A3: Efectos de sonido (SFX) sincronizados con gráficas y transiciones
    sfx_lista = plan.get("sfx") or []
    if sfx_lista:
        a3 = _sub(audio, "track")
        for item_s in sorted(sfx_lista, key=lambda x: float(x.get("inicio_timeline", 0.0))):
            s_path = Path(item_s["archivo"]).resolve()
            if not s_path.exists():
                print(f"⚠ SFX no encontrado (se omite): {s_path}")
                continue
            sfid, smeta = obtener_media(s_path)
            if not smeta.get("tiene_audio"):
                continue
            if "volumen_db" in item_s and item_s["volumen_db"] is not None:
                gan_s = float(10 ** (float(item_s["volumen_db"]) / 20.0))
            else:
                gan_s = float(item_s.get("volumen_lineal", 10 ** (-18.0 / 20.0)))

            ini_tl = max(0.0, float(item_s.get("inicio_timeline", 0.0)))
            in_s = max(0.0, float(item_s.get("in_clip", 0.0)))
            dur_disp = max(0.05, smeta["duracion"] - in_s)
            dur_s = min(float(item_s.get("duracion") or dur_disp), dur_disp, max(0.05, dur_seq_seg - ini_tl))
            st_f = _sec_a_frames(ini_tl, fps_exacto)
            en_f = _sec_a_frames(ini_tl + dur_s, fps_exacto)
            if en_f <= st_f:
                continue
            in_f = _sec_a_frames(in_s, fps_exacto)
            ci_s = _sub(a3, "clipitem", id=next_clip_id())
            _sub(ci_s, "name", item_s.get("etiqueta") or s_path.name)
            _sub(ci_s, "enabled", "TRUE")
            _sub(ci_s, "duration", max(1, _sec_a_frames(smeta["duracion"], fps_exacto)))
            _add_rate(ci_s, tb, ntsc)
            _sub(ci_s, "start", st_f)
            _sub(ci_s, "end", en_f)
            _sub(ci_s, "in", in_f)
            _sub(ci_s, "out", in_f + (en_f - st_f))
            _definir_file(ci_s, sfid, smeta, s_path, tb, ntsc, fps_exacto, registrados)
            _agregar_nivel_audio(ci_s, gan_s)

    if salida_xml is None:
        salida_xml = plan_path.parent / f"{base_path.stem}_premiere.xml"

    xml_bruto = ET.tostring(root, encoding="utf-8")
    bonito = minidom.parseString(xml_bruto).toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")
    # Insertar DOCTYPE xmeml tras la declaración XML
    lineas = bonito.splitlines()
    if lineas and lineas[0].startswith("<?xml"):
        lineas.insert(1, "<!DOCTYPE xmeml>")
    salida_xml.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    print(f"✓ Proyecto XML para Premiere Pro generado en:\n  {salida_xml}")
    return salida_xml


def main() -> None:
    configurar_utf8()
    parser = argparse.ArgumentParser(description="Genera un .xml importable en Adobe Premiere Pro desde un plan JSON.")
    parser.add_argument("plan", help="Ruta a plan_edicion.json")
    parser.add_argument("salida", nargs="?", help="Ruta de salida .xml (opcional)")
    args = parser.parse_args()

    plan_path = Path(args.plan).resolve()
    salida = Path(args.salida).resolve() if args.salida else None
    construir_xml_desde_plan(plan_path, salida)


if __name__ == "__main__":
    main()

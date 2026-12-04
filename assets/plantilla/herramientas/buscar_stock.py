#!/usr/bin/env python3
"""Busca, previsualiza y descarga videos de stock gratuitos desde Pexels o Pixabay hacia 3_stock/."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from comun import DIR_CACHE_FRAMES, DIR_STOCK, asegurar_carpetas, buscar_ffmpeg, cargar_env, configurar_utf8, info_media


def _extraer_preview_stock(video: Path, duracion: float) -> str | None:
    """Genera una tira JPG de 3 fotogramas (15%, 50%, 85%) para validar visualmente el stock."""
    if duracion <= 0:
        return None
    DIR_CACHE_FRAMES.mkdir(parents=True, exist_ok=True)
    out = DIR_CACHE_FRAMES / f"{video.stem}_strip.jpg"
    if out.exists():
        return str(out.resolve())
    ff = buscar_ffmpeg()
    tiempos = [max(0.0, min(duracion - 0.1, duracion * p)) for p in (0.15, 0.50, 0.85)]
    cmd = [ff, "-v", "error", "-y"]
    for t in tiempos:
        cmd += ["-ss", f"{t:.2f}", "-i", str(video)]
    cmd += [
        "-filter_complex",
        "[0:v]scale=480:-2[v0];[1:v]scale=480:-2[v1];[2:v]scale=480:-2[v2];[v0][v1][v2]hstack=inputs=3",
        "-frames:v",
        "1",
        "-q:v",
        "4",
        str(out),
    ]
    subprocess.run(cmd, check=False)
    return str(out.resolve()) if out.exists() else None


def _descargar_miniatura(url: str | None, destino: Path) -> str | None:
    if not url:
        return None
    try:
        DIR_CACHE_FRAMES.mkdir(parents=True, exist_ok=True)
        if not destino.exists():
            _descargar(url, destino)
        return str(destino.resolve()) if destino.exists() else None
    except Exception:
        return None


def _slug(texto: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", texto.strip().lower()).strip("_")
    return s[:40] or "stock"


def _http_json(url: str, headers: dict[str, str] | None = None) -> dict:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "EdicionPremiereIA/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _descargar(url: str, destino: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "EdicionPremiereIA/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(destino, "wb") as f:
        while True:
            bloque = resp.read(1024 * 64)
            if not bloque:
                break
            f.write(bloque)


def _cumple_orientacion(w: int, h: int, orientacion: str) -> bool:
    if w <= 0 or h <= 0:
        return False
    if orientacion == "landscape":
        return w > h
    if orientacion == "portrait":
        return h > w
    return True


def _puntaje_resolucion(w: int, h: int, orientacion: str) -> tuple[int, int, int]:
    """Prioriza 1080p nativo (sin exceder 4K innecesariamente) y descarta 720p cuando haya >=1080p."""
    lado_corto = min(w, h)
    lado_largo = max(w, h)
    es_fhd_o_mas = 1 if lado_corto >= 1080 else 0
    no_es_gigante = 1 if lado_largo <= 2560 else 0
    return (es_fhd_o_mas, no_es_gigante, lado_corto * lado_largo)


def buscar_pexels(
    consulta: str,
    api_key: str,
    orientacion: str,
    cantidad: int,
    min_duracion: float = 3.0,
) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "query": consulta,
            "orientation": orientacion,
            "per_page": max(5, min(cantidad * 4, 25)),
        }
    )
    data = _http_json(
        f"https://api.pexels.com/videos/search?{params}",
        headers={"Authorization": api_key, "User-Agent": "EdicionPremiereIA/1.0"},
    )
    resultados = []
    for v in data.get("videos", []):
        dur = float(v.get("duration") or 0)
        if dur < min_duracion:
            continue
        archivos = [
            f
            for f in v.get("video_files", [])
            if f.get("file_type") == "video/mp4"
            and f.get("link")
            and _cumple_orientacion(int(f.get("width") or 0), int(f.get("height") or 0), orientacion)
        ]
        if not archivos:
            continue
        elegido = max(
            archivos,
            key=lambda f: _puntaje_resolucion(int(f.get("width") or 0), int(f.get("height") or 0), orientacion),
        )
        pics = v.get("video_pictures") or []
        thumb = v.get("image") or (pics[0].get("picture") if pics else "")
        resultados.append(
            {
                "fuente": "pexels",
                "id": str(v.get("id")),
                "url_pagina": v.get("url", ""),
                "autor": (v.get("user") or {}).get("name", ""),
                "url_descarga": elegido["link"],
                "url_miniatura": thumb,
                "ancho": int(elegido.get("width") or 0),
                "alto": int(elegido.get("height") or 0),
                "duracion": dur,
            }
        )
        if len(resultados) >= cantidad:
            break
    return resultados


def buscar_pixabay(
    consulta: str,
    api_key: str,
    orientacion: str,
    cantidad: int,
    min_duracion: float = 3.0,
) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "key": api_key,
            "q": consulta,
            "per_page": max(15, min(cantidad * 6, 50)),
            "safesearch": "true",
        }
    )
    data = _http_json(f"https://pixabay.com/api/videos/?{params}")
    resultados = []
    for h in data.get("hits", []):
        dur = float(h.get("duration") or 0)
        if dur < min_duracion:
            continue
        videos = h.get("videos") or {}
        # Prioriza large (1080p/4K) antes de medium (720p) para máxima nitidez
        candidatos = [
            v
            for v in (videos.get("large"), videos.get("medium"), videos.get("small"))
            if v and v.get("url") and _cumple_orientacion(int(v.get("width") or 0), int(v.get("height") or 0), orientacion)
        ]
        if not candidatos:
            continue
        elegido = max(
            candidatos,
            key=lambda v: _puntaje_resolucion(int(v.get("width") or 0), int(v.get("height") or 0), orientacion),
        )
        w = int(elegido.get("width") or 0)
        alto = int(elegido.get("height") or 0)
        resultados.append(
            {
                "fuente": "pixabay",
                "id": str(h.get("id")),
                "url_pagina": h.get("pageURL", ""),
                "autor": h.get("user", ""),
                "url_descarga": elegido["url"],
                "url_miniatura": elegido.get("thumbnail", ""),
                "tags": h.get("tags", ""),
                "ancho": w,
                "alto": alto,
                "duracion": dur,
            }
        )
        if len(resultados) >= cantidad:
            break
    return resultados


def buscar_en_catalogo_local(consulta: str, orientacion: str) -> list[dict]:
    """Busca coincidencias ya descargadas en 3_stock/catalogo_stock.json."""
    catalogo_path = DIR_STOCK / "catalogo_stock.json"
    if not catalogo_path.exists():
        return []
    catalogo = json.loads(catalogo_path.read_text(encoding="utf-8"))
    terminos = [t for t in re.split(r"\W+", consulta.lower()) if len(t) >= 3]
    coincidencias = []
    for item in catalogo:
        ruta = Path(item.get("archivo", ""))
        if not ruta.exists():
            continue
        w = int(item.get("ancho") or 0)
        h = int(item.get("alto") or 0)
        if not _cumple_orientacion(w, h, orientacion):
            continue
        texto_item = f"{item.get('consulta', '')} {item.get('tags', '')} {ruta.stem}".lower()
        if all(t in texto_item for t in terminos):
            coincidencias.append(item)
    return coincidencias


def ejecutar_busqueda(
    consulta: str,
    orientacion: str = "landscape",
    cantidad: int = 3,
    fuente: str = "auto",
    min_duracion: float = 3.0,
    solo_buscar: bool = False,
    ids_filtro: set[str] | None = None,
    reusar_cache: bool = True,
) -> list[dict]:
    asegurar_carpetas()
    env = cargar_env()
    pexels_key = env.get("PEXELS_API_KEY", "").strip()
    pixabay_key = env.get("PIXABAY_API_KEY", "").strip()

    if reusar_cache and not solo_buscar and not ids_filtro:
        locales = buscar_en_catalogo_local(consulta, orientacion)
        if len(locales) >= cantidad:
            print(f"✓ Reutilizando {cantidad} clips ya existentes en 3_stock/ para '{consulta}' ({orientacion}).")
            return locales[:cantidad]

    items: list[dict] = []
    if fuente == "auto":
        if not pexels_key and not pixabay_key:
            raise RuntimeError(
                "No hay clave de API configurada. Crea el archivo 'Edición IA\\.env' "
                "a partir de '.env.example' y pega PEXELS_API_KEY o PIXABAY_API_KEY."
            )
        if pexels_key:
            try:
                items.extend(buscar_pexels(consulta, pexels_key, orientacion, cantidad, min_duracion=min_duracion))
            except Exception as exc:
                print(f"⚠ Error consultando Pexels ({exc}); intentando respaldo Pixabay...")
        if len(items) < cantidad and pixabay_key:
            faltan = cantidad - len(items)
            items.extend(buscar_pixabay(consulta, pixabay_key, orientacion, faltan, min_duracion=min_duracion))
    elif fuente == "pexels":
        if not pexels_key:
            raise RuntimeError("Falta PEXELS_API_KEY en Edición IA\\.env")
        items = buscar_pexels(consulta, pexels_key, orientacion, cantidad, min_duracion=min_duracion)
    elif fuente == "pixabay":
        if not pixabay_key:
            raise RuntimeError("Falta PIXABAY_API_KEY en Edición IA\\.env")
        items = buscar_pixabay(consulta, pixabay_key, orientacion, cantidad, min_duracion=min_duracion)
    else:
        raise ValueError(f"Fuente no soportada: {fuente}")

    if ids_filtro:
        items = [it for it in items if str(it["id"]) in ids_filtro]

    if solo_buscar:
        prefijo = _slug(consulta)
        print(f"Vista previa ligera (sin descargar MP4) para '{consulta}' ({orientacion}):")
        for it in items:
            thumb_local = _descargar_miniatura(
                it.get("url_miniatura"),
                DIR_CACHE_FRAMES / f"thumb_{it['fuente']}_{prefijo}_{it['id']}.jpg",
            )
            it["miniatura_local"] = thumb_local
            print(
                f"  - [{it['fuente']}] id={it['id']} | {it['ancho']}x{it['alto']} | "
                f"{it['duracion']:.1f}s | tags={it.get('tags', '')} | thumb={thumb_local}"
            )
        return items

    catalogo_path = DIR_STOCK / "catalogo_stock.json"
    catalogo = json.loads(catalogo_path.read_text(encoding="utf-8")) if catalogo_path.exists() else []

    descargados = []
    prefijo = _slug(consulta)
    for item in items:
        nombre = f"{item['fuente']}_{prefijo}_{item['id']}.mp4"
        destino = DIR_STOCK / nombre
        if not destino.exists():
            print(f"Descargando {nombre} ({item['ancho']}x{item['alto']})...")
            _descargar(item["url_descarga"], destino)
        meta = info_media(destino)
        preview = _extraer_preview_stock(destino, meta["duracion"])
        registro = {**item, "consulta": consulta, "archivo": str(destino.resolve()), "preview_strip": preview, **meta}
        descargados.append(registro)
        if not any(x.get("archivo") == registro["archivo"] for x in catalogo):
            catalogo.append(registro)
        if preview:
            print(f"  ↳ Vista previa para validar contenido: {preview}")

    catalogo_path.write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ {len(descargados)} clips de stock listos en {DIR_STOCK}")
    return descargados


def main() -> None:
    configurar_utf8()
    parser = argparse.ArgumentParser(description="Busca, previsualiza y descarga clips de stock gratis (Pexels/Pixabay).")
    parser.add_argument("consulta", help="Texto de búsqueda en inglés o español (ej. 'gaming setup neon')")
    parser.add_argument("--orientacion", choices=("landscape", "portrait", "square"), default="landscape")
    parser.add_argument("--cantidad", type=int, default=3)
    parser.add_argument("--fuente", choices=("auto", "pexels", "pixabay"), default="auto")
    parser.add_argument("--min-duracion", type=float, default=3.0, help="Duración mínima del clip en segundos")
    parser.add_argument("--solo-buscar", action="store_true", help="Lista resultados y descarga solo miniaturas JPG sin bajar MP4")
    parser.add_argument("--ids", help="IDs separados por coma a descargar tras previsualizar")
    parser.add_argument("--sin-cache", action="store_true", help="Ignora coincidencias locales en catalogo_stock.json")
    args = parser.parse_args()

    ids_set = {x.strip() for x in args.ids.split(",") if x.strip()} if args.ids else None
    ejecutar_busqueda(
        args.consulta,
        orientacion=args.orientacion,
        cantidad=args.cantidad,
        fuente=args.fuente,
        min_duracion=args.min_duracion,
        solo_buscar=args.solo_buscar,
        ids_filtro=ids_set,
        reusar_cache=not args.sin_cache,
    )


if __name__ == "__main__":
    main()

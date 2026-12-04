# Arquitectura del Pipeline y XML para Adobe Premiere Pro

## 1. Estructura de carpetas del proyecto generado

- `1_video_base/` — Video base `.mp4`/`.mov` (el motor recorta silencios, pausas y retakes en `tramos_video_base`).
- `2_clips_propios/` — Tomas propias del creador. **Convención:** carpetas que inician con `V` (`V Verticales`, `V Producto`) se catalogan como **verticales (`9:16`)**; las demás como **horizontales (`16:9`)**.
- `3_stock/` — Videos/imágenes stock **100% libres de derechos** (Pexels, Pixabay, Mixkit) y `catalogo_stock.json`.
- `4_graficas/` — Motion Graphics y subtítulos renderizados en Remotion (`.mov` ProRes 4444 `yuva444p10le` con transparencia real).
- `5_salida_premiere/` — Transcripciones, `plan_edicion.json` y proyectos `*_premiere.xml`.
- `musica/` — Música **100% libre de derechos** (CC0 / Royalty-Free).
- `sfx/` — Efectos de sonido (`.wav`/`.mp3`) libres de derechos acordes al contenido.
- `referencias/` — Videos de prueba/referencia, hojas `_preview_*.jpg` y `estilo_canal.json`.

## 2. Pistas en `*_premiere.xml` (FCP7 XML / `xmeml`)

### Modo 16:9 o Short 9:16 con base vertical nativa
- **V1:** Video base recortado en `tramos_video_base` (con `zoom_suave` opcional).
- **V2:** B-roll propio y stock libre de derechos (cero micro-huecos `< 1.2 s`).
- **V3:** Motion Graphics `.mov` ProRes 4444 (`MinimalTitleCard`, `MinimalCallout`, `LowerThird`, `CalloutBadge`, `SpecCard`, `VersusCard`, `ChapterTitle`, `Parallax*Grid`, `CalloutPointer`).
- **V4:** Subtítulos `TikTokSubtitles` `.mov` (`estilo: "minimal" | "pill" | "contorno"`).
- **A1:** Voz principal del video base.
- **A2:** Música de fondo libre de derechos calibrada bajo la voz (`-30 dB` a `-34 dB`).
- **A3:** SFX libres de derechos (`-18 dB` a `-22 dB`) sincronizados con transiciones y entradas de gráficas.

### Modo Shorts (`9:16`) con base horizontal (`16:9`) + `fondo_desenfocado_base: true`
- **V1:** Copia del base escalada a pantalla completa vertical con **Gaussian Blur** (`desenfoque_fondo: 100.0`).
- **V2:** Video base nítido al centro (`escala_base`: `45` en 4K, `80` en 1080p, `84.38` en 720p) enlazado a **A1**.
- **V3 / V4 / V5:** B-roll vertical, Motion Graphics y `TikTokSubtitles`.
- **A1 / A2 / A3:** Voz, música libre de derechos y SFX.

# Política 100% Libre de Derechos + Búsqueda de Efectos, SFX y Transiciones

## 1. Regla estricta de licencias (Cero Copyright)
Todo recurso externo agregado al montaje debe estar **100% libre de derechos de autor y reclamos Content ID**:
- **Videos e imágenes stock (`3_stock/`):**
  - Usar únicamente **Pexels API**, **Pixabay API** (configurados en `.env` con `PEXELS_API_KEY` / `PIXABAY_API_KEY`), **Mixkit** o clips propios en `2_clips_propios/`.
  - Nunca descargar material de canales con copyright, películas, videoclips comerciales o bancos con marca de agua.
- **Música de fondo (`musica/`):**
  - Usar únicamente pistas **CC0 / Royalty-Free para uso comercial sin reclamos**:
    - **Mixkit Free Stock Music** (`mixkit.co/free-stock-music/` — minimal, ambient, corporate, tech, hip-hop).
    - **Pixabay Music** (`pixabay.com/music/`).
    - **YouTube Audio Library** (pistas marcadas sin atribución requerida).
    - **Wikimedia Commons / Freesound CC0**.
  - Medir siempre `mean_volume` (RMS) frente a la voz de `1_video_base/` para que la pista quede al menos **16–20 dB por debajo de la voz media** (`volumen_db` típicamente entre `-30.0` y `-34.0 dB`).

## 2. Búsqueda obligatoria de Efectos, Sonidos (SFX) y Transiciones según el contenido
Antes de cerrar `plan_edicion.json`, clasifica el video y busca/aplica los recursos acordes:

| Tipo de contenido | Música recomendada | SFX recomendados (pista A3, `-18` a `-22 dB`) | Efectos visuales y Transiciones |
|---|---|---|---|
| **Minimalista / Marca personal / Storytelling** | Ambient suave, piano/synth minimal (`-32` a `-34 dB`) | *Soft whoosh*, *subtle pop*, *page turn*, *soft click* | Placas limpias `MinimalTitleCard`, `MinimalCallout`, `zoom_suave` lento, cortes secos al habla |
| **Tech / Reviews / Tutoriales / Software** | Synthwave suave, lo-fi tech, corporate beat (`-30` a `-33 dB`) | *UI click*, *keyboard tap*, *digital swoosh*, *notification ding* | `ParallaxStatGrid`, `ParallaxSpecGrid`, `ParallaxChartGrid`, `CalloutPointer`, `SpecCard` |
| **Dinámico / Viral / Gancho rápido** | Beat rítmico moderno sin letra (`-30` a `-32 dB`) | *Fast whoosh*, *riser corto*, *sub-impact*, *camera shutter* | `TikTokSubtitles` (`pill` o `contorno`), cortes cada `1.5–3 s`, B-roll dinámico con `zoom_suave` |

### Fuentes libres para descargar SFX a `sfx/`
- **Mixkit Sound Effects** (`mixkit.co/free-sound-effects/` — *whoosh*, *pop*, *transition*, *click*, *notification*).
- **Pixabay Sound Effects** (`pixabay.com/sound-effects/`).
- **Freesound** filtrando estrictamente por licencia **CC0 (Public Domain)**.

# Video Editor Viral — Pre-montaje Dinámico para Adobe Premiere Pro

Este proyecto genera líneas de tiempo editables (`.xml` / Final Cut Pro 7 `xmeml`) para **Adobe Premiere Pro** con transcripción palabra por palabra (GPU CUDA / CPU), B-roll propio y stock **100% libre de derechos de autor**, Motion Graphics transparentes en Remotion (`.mov` ProRes 4444), subtítulos dinámicos (`minimal`, `pill` o `contorno`), efectos, transiciones y mezcla de música + SFX acordes al contenido.

## 0. Regla obligatoria: 5 Preguntas + Videos de Prueba (`estilo_canal.json`)

Antes de transcribir, descargar stock o generar cualquier `.xml`, verificar si existe `referencias/estilo_canal.json` (o `estilo_canal.json`).
- **Si NO existe** (o el usuario quiere cambiar estilo / agregar nuevos videos de prueba):
  1. **Obligatorio:** hacer al usuario las **5 preguntas clave** sobre formato (`16:9` vs `9:16`), estética/energía, subtítulos y tamaño (`minimal`/`pill`/`contorno`, estándar vs `+30%`), ritmo/clips propios, y ambiente musical/SFX/transiciones, y esperar sus respuestas.
  2. **Videos de prueba:** permitir que el usuario agregue **1 o más videos de prueba** en `referencias/` (o rutas/URLs), analizarlos con `edicion.cmd analizar <ruta>` e inspeccionar visualmente `_preview_*.jpg` con `read_file`.
  3. Guardar `referencias/estilo_canal.json` y `referencias/estilo_canal.md`.
- **Si YA existe:** leer `referencias/estilo_canal.json` al inicio y confirmar si se mantiene, si desea responder de nuevo las 5 preguntas o agregar más videos de prueba.

---

## 1. Propiedad Intelectual (100% Libre de Derechos de Autor)

- **Videos e imágenes stock (`3_stock/`):** únicamente de fuentes **100% libres de derechos de autor y uso comercial sin regalías** (Pexels API, Pixabay API, Mixkit o clips propios en `2_clips_propios/`).
- **Música y SFX (`musica/`, `sfx/`):** únicamente pistas y sonidos **100% libres de derechos de autor (CC0 / Royalty-Free sin reclamos Content ID)** desde Pixabay, Mixkit, YouTube Audio Library (sin atribución) o Freesound CC0. **Prohibido** usar audio comercial con copyright.

---

## 2. Efectos, Sonidos (SFX), Transiciones y Montaje

- **Búsqueda obligatoria acorde al contenido:** en cada proyecto, analizar el tema/tono de la transcripción y buscar/aplicar **efectos visuales** (`MinimalTitleCard`, `MinimalCallout`, `Parallax*Grid`, `zoom_suave`), **sonidos (SFX en A3)** y **transiciones** que encajen con ese contenido específico.
- **Sin tiempos muertos ni parpadeos:**
  - Eliminar pausas, silencios y tomas repetidas con precisión por palabra + `silencedetect`.
  - **Prohibidos los micro-huecos (`< 1.2 s`)** entre B-rolls consecutivos en la pista de B-roll.
  - Inspeccionar visualmente las miniaturas y tiras `_strip.jpg` antes de incluir cada clip en `plan_edicion.json`.
- **Convención de orientación (`2_clips_propios/`):**
  - Carpetas que **inician con `V`** (ej. `V Verticales`, `V Producto`) = **verticales (`9:16`)**.
  - Carpetas sin `V` inicial = **horizontales (`16:9`)**.
- **Shorts (`9:16`, 30–90 s):**
  - Si el video base es `16:9` y el Short es `9:16`, usar `escala_base` proporcional (`45` en 4K, `80` en 1080p, `84.38` en 720p), `fondo_desenfocado_base: true`, `desenfoque_fondo: 100`.
- **Audio:**
  - **A1:** Voz principal del video base.
  - **A2:** Música 100% libre de derechos calibrada bajo voz (`-30 dB` a `-34 dB`, al menos 16–20 dB debajo del RMS de la voz).
  - **A3:** SFX libres de derechos (`-18 dB` a `-22 dB`) sincronizados con transiciones y entradas de gráficas.

---

## 3. Equipo de agentes (`.agent/agents/`)

1. **`orquestador-edicion`** (`mainAgent: true`): Exige las 5 preguntas obligatorias + videos de prueba, audita cortes sin repeticiones, selecciona efectos/transiciones acordes al contenido y compila `plan_edicion.json` -> `.xml`.
2. **`agente-broll`**: Selecciona clips propios y busca stock **100% libre de derechos** validando `_strip.jpg`.
3. **`agente-motion-graphics`**: Renderiza plantillas Remotion `.mov` ProRes 4444 (incluyendo `MinimalTitleCard`, `MinimalCallout` y `TikTokSubtitles` en modo `minimal`/`pill`/`contorno`) acordes al contenido.
4. **`agente-musica`**: Busca/selecciona música y SFX **100% libres de derechos** acordes al contenido, mide RMS real y calibra **A2** y **A3**.

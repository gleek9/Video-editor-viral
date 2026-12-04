---
name: video-editor-viral
description: Automatiza el pre-montaje dinámico de videos largos (16:9) y Shorts/Reels (9:16, 30–90 s) para Adobe Premiere Pro (.xml / xmeml) con transcripción palabra por palabra (faster-whisper GPU CUDA/CPU), B-roll propio y stock 100% libre de derechos de autor, Motion Graphics transparentes en Remotion (.mov ProRes 4444), subtítulos dinámicos (minimalistas, pill o contorno), música sin copyright y búsqueda obligatoria de efectos, sonidos (SFX) y transiciones acordes al contenido. Antes de editar, exige responder 5 preguntas obligatorias y permite analizar videos de prueba/referencia.
---

# Video Editor Viral — Pre-montaje Dinámico para Adobe Premiere Pro

Esta skill convierte una grabación base (con silencios, pausas o tomas repetidas) en un proyecto editable **`.xml` (`xmeml`) para Adobe Premiere Pro**, tanto en formato **horizontal (`16:9`)** como **vertical Shorts/Reels (`9:16`, 30–90 s)**.

---

## REGLAS NO NEGOCIABLES (Leer antes de actuar)

1. **5 PREGUNTAS OBLIGATORIAS ANTES DE EDITAR:**
   **NUNCA** transcribas el video base para editar, descargues stock ni generes gráficas o `.xml` sin que el usuario haya respondido las **5 preguntas obligatorias de la Fase 1A** (o confirmado que desea reutilizar un `estilo_canal.json` ya configurado en el proyecto actual).
2. **CAPACIDAD DE AGREGAR VIDEOS DE PRUEBA / REFERENCIA:**
   El usuario siempre puede agregar **1 o más videos de prueba** (`.mp4`/`.mov` en `referencias/`, rutas locales o URLs) tanto al inicio como en cualquier momento para entrenar o afinar el estilo visual, ritmo de cortes y tipo de subtítulos.
3. **MÚSICA Y VIDEOS STOCK 100% LIBRES DE DERECHOS DE AUTOR:**
   - **PROHIBIDO** usar música comercial con copyright, audio con reclamos Content ID o clips extraídos de terceros sin licencia libre verificable.
   - **Videos e imágenes stock:** únicamente de bibliotecas **100% libres de derechos de autor y aptas para uso comercial sin regalías** (Pexels API, Pixabay API, Mixkit o material propio en `2_clips_propios/`), inspeccionando visualmente sus miniaturas/`_strip.jpg` antes de usarlos.
   - **Música de fondo:** únicamente pistas **100% libres de derechos de autor (CC0 / Royalty-Free sin reclamos)** desde Mixkit, Pixabay Music, YouTube Audio Library (sin atribución) o pistas propias con licencia libre guardadas en `musica/`.
4. **BUSCAR SIEMPRE EFECTOS, SONIDOS (SFX) Y TRANSICIONES ACORDES AL CONTENIDO:**
   En cada video, analiza el tema, nicho y emoción del contenido y busca/selecciona obligatoriamente:
   - **Efectos visuales y Motion Graphics** acordes al contenido (ej. `MinimalTitleCard` / `MinimalCallout` / `zoom_suave` para storytelling minimalista; `ParallaxStatGrid` / `ParallaxSpecGrid` / `ParallaxChartGrid` / `CalloutPointer` para datos, reviews o tech).
   - **Sonidos (SFX) en pista A3 (`-18 dB` a `-22 dB`)** 100% libres de derechos y acordes al contenido (*whoosh* suave, *pop*, *click UI*, *riser*, *impact*, *ding*), buscando en `sfx/` o descargando SFX CC0/Royalty-Free (ver `references/fuentes-libres-sfx-transiciones.md`).
   - **Transiciones acordes al contenido:** placas limpias de cambio de bloque, *cross-dissolve* / *dip*, cortes rítmicos sincronizados al habla y *whoosh* en cambios de escena o entradas de gráficas.

---

## Fase 1 (OBLIGATORIA): Entrevista de 5 Preguntas + Videos de Prueba

### Paso 1A — Las 5 preguntas obligatorias
Si no existe `referencias/estilo_canal.json` (o `estilo_canal.json` en la raíz) o el usuario pide un estilo nuevo, **detente y haz estas 5 preguntas** (usa `ask_question` o una lista numerada clara) y espera sus respuestas:

1. **Formato y objetivo:** ¿Qué formato vas a producir (**Shorts/Reels `9:16` de 30–90 s**, **video largo/horizontal `16:9`**, o **ambos**)?
2. **Estética y energía visual:** ¿Qué línea visual prefieres (**minimalista editorial** con placas claras y texto limpio, **tech dinámico** con cuadrículas 3D parallax, o **viral de alto impacto**)?
3. **Subtítulos y tamaño de texto:** ¿Qué estilo de subtítulos quieres (**minimalistas** discretos, **pill** con caja de color o **contorno** grueso) y qué tamaño (**estándar** o **grande / +30%**)?
4. **Ritmo de cortes y material propio:** ¿Qué cadencia buscas (`1.5–3.2 s` rápida o `4–6 s` pausada) y usarás **clips propios** en `2_clips_propios/` (recordando que las carpetas que inician con `V ` son verticales `9:16`) además de stock libre de derechos?
5. **Música, efectos de sonido y transiciones:** ¿Qué atmósfera musical y densidad de **efectos, SFX y transiciones** prefieres según tu contenido (ej. sutil/editorial bajo voz `-31 a -34 dB`, o enérgica con acentos frecuentes)?

*(Si ya existe `estilo_canal.json`, muéstrale un resumen breve y pregúntale si desea conservarlo, responder de nuevo las 5 preguntas o agregar nuevos videos de prueba.)*

### Paso 1B — Videos de prueba / referencia (Opcional pero recomendado)
Invita al usuario a agregar **1 a 3 videos de prueba** (archivos `.mp4`/`.mov` en `referencias/`, ruta local o enlaces):
1. Si agrega videos locales, ejecuta `scripts/analizar_referencia.py "<ruta_o_carpeta>"` (o `.\edicion.cmd analizar referencias --sin-transcripcion` si solo necesitas métricas visuales rápidas y hojas de contactos; el script también soporta Whisper CUDA con DLLs registradas).
2. **Obligatorio:** abre cada `referencias/_preview_<slug>.jpg` con `read_file` para inspeccionar encuadre, colores, tipografía, posición de subtítulos y densidad gráfica.
3. Si entregó URLs, usa `browser` o herramientas web (si hay bloqueo anti-bot, infórmalo y pídele capturas o clip local).
4. Consolida las **5 respuestas obligatorias + hallazgos de los videos de prueba** en **`referencias/estilo_canal.json`** y **`referencias/estilo_canal.md`** (y copia en raíz si hace falta) siguiendo `references/entrenamiento-referencias.md`.

---

## Fase 2: Preparación del Entorno Portable

Si el proyecto destino aún no tiene el motor (`herramientas/`, `motion_graphics/`, `edicion.cmd` / `edicion.sh`):
1. Copia todo el contenido de `assets/plantilla/` de esta skill a la raíz del proyecto destino.
2. Ejecuta el instalador:
   - **Windows:** `powershell -ExecutionPolicy Bypass -File .\instalar\instalar.ps1`
   - **Mac / Linux:** `bash ./instalar/instalar.sh`
3. Verifica con `.\edicion.cmd comprobar` (o `./edicion.sh comprobar`) que FFmpeg, `faster-whisper`, PyAV (`<17.0`), Node y Remotion compilen sin errores.
4. Crea `.env` a partir de `.env.example` para que el usuario coloque `PEXELS_API_KEY` y/o `PIXABAY_API_KEY` (ambas 100% libres de derechos).

---

## Fase 3: Producción del Montaje

Sigue el flujo coordinado de `.agent/agents/` (`orquestador-edicion`, `agente-broll`, `agente-motion-graphics`, `agente-musica`):

1. **Transcripción y limpieza exacta de tomas (`1_video_base/`):**
   - Ejecuta `.\edicion.cmd transcribir` (GPU CUDA `float16` con respaldo CPU `int8`).
   - Usa detección de silencios (`ffmpeg -vn -af silencedetect=...`) y auditoría de palabras para construir `tramos_video_base` **sin pausas muertas, sin repeticiones ni sílabas cortadas**.
   - Remapea los tiempos de palabra al timeline editado y corrige errores de ASR antes de renderizar subtítulos.
2. **B-Roll propio y Stock 100% libre de derechos (`2_clips_propios/` + `3_stock/`):**
   - Ejecuta `.\edicion.cmd catalogar` si hay material en `2_clips_propios/` (carpetas `V *` = verticales `9:16`).
   - Para stock, usa solo fuentes **100% libres de derechos** (`.\edicion.cmd stock "<query>" --orientacion <landscape|portrait> --solo-buscar`), inspecciona miniaturas con `read_file` y descarga solo los IDs ganadores (`--ids`), inspeccionando después cada `_strip.jpg`.
   - **Cero micro-huecos `< 1.2 s`** entre B-rolls consecutivos y `"zoom_suave": true` en tomas estáticas.
3. **Efectos, Motion Graphics y Subtítulos (`4_graficas/`):**
   - Selecciona efectos visuales, transiciones y plantillas Remotion acordes al contenido y a las 5 respuestas (`MinimalTitleCard`, `MinimalCallout`, `LowerThird`, `CalloutBadge`, `SpecCard`, `VersusCard`, `ChapterTitle`, `ParallaxStatGrid`, `ParallaxSpecGrid`, `ParallaxVersusGrid`, `ParallaxChartGrid`, `CalloutPointer`, `TikTokSubtitles` con estilo `"minimal"`, `"pill"` o `"contorno"`).
   - Renderiza con `.\edicion.cmd grafica <Plantilla> <props.json> <salida.mov>` (`.mov` ProRes 4444 transparente, respetando zonas seguras en `9:16`: top `190px`, bottom `290px`, derecha `110px`).
4. **Música 100% libre de derechos + SFX y Transiciones según contenido (`musica/` + `sfx/`):**
   - Verifica que música y SFX sean **100% libres de derechos de autor** (ver `references/fuentes-libres-sfx-transiciones.md`).
   - Mide duración real y RMS (`volumedetect`) frente a la voz base para que la música en **A2** quede sutil (`-30 dB` a `-34 dB`, nunca compitiendo con la voz).
   - Coloca SFX en **A3** (`-18 dB` a `-22 dB`) sincronizados con transiciones, placas y entradas de gráficas.
5. **Compilación y Validación del XML (`5_salida_premiere/`):**
   - Consolida `plan_edicion.json` (en Shorts `9:16` con base `16:9`, usa `fondo_desenfocado_base: true`, `desenfoque_fondo: 100` y `escala_base` proporcional: `45` en 4K, `80` en 1080p, `84.38` en 720p).
   - Ejecuta `.\edicion.cmd xml 5_salida_premiere\plan_edicion.json` y valida pistas, duraciones y capturas antes de entregar.

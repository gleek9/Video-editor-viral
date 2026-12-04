# Video Editor Viral — Skill de Pre-montaje Dinámico para Adobe Premiere Pro

Skill para automatizar el pre-montaje dinámico de **videos largos (`16:9`)** y **Shorts / Reels (`9:16`, 30–90 s)** generando un proyecto editable **`.xml` (`xmeml`) para Adobe Premiere Pro**.

Convierte una grabación base (con silencios, pausas o tomas repetidas) en una línea de tiempo lista para refinar en Premiere, combinando transcripción palabra por palabra, B-roll, Motion Graphics transparentes, subtítulos dinámicos, música y efectos de sonido (SFX).

---

## ¿Qué incluye esta skill?

- **Entrevista previa obligatoria (5 preguntas):** antes de editar, define formato, estética, estilo de subtítulos, ritmo de cortes y atmósfera musical/SFX (guardado en `referencias/estilo_canal.json`).
- **Análisis de videos de prueba / referencia:** permite analizar clips de referencia (`.mp4`/`.mov` o URLs) para extraer ritmo, encuadre y estilo visual mediante hojas de contacto (`_preview_*.jpg`).
- **Transcripción y limpieza automática:** usa `faster-whisper` (GPU CUDA o respaldo CPU) + detección de silencios de FFmpeg para eliminar pausas muertas y repeticiones.
- **B-Roll propio y stock 100% libre de derechos:** cataloga material propio en `2_clips_propios/` (carpetas que inician con `V` se tratan como `9:16`) y busca stock libre de derechos mediante Pexels API y Pixabay API.
- **Motion Graphics y subtítulos en Remotion:** renderiza gráficas `.mov` ProRes 4444 con fondo transparente (`MinimalTitleCard`, `MinimalCallout`, `LowerThird`, `ParallaxStatGrid`, `SpecCard`, `VersusCard`, `CalloutPointer`, etc.) y subtítulos `TikTokSubtitles` en modo `minimal`, `pill` o `contorno`.
- **Música y SFX libres de derechos:** selecciona música CC0 / Royalty-Free calibrada debajo de la voz en **A2** (`-30` a `-34 dB`) y efectos de sonido en **A3** (`-18` a `-22 dB`) sincronizados con transiciones y gráficas.
- **Exportación a Adobe Premiere Pro (`.xml`):** organiza pistas de video (`V1`–`V4` o `V5` en Shorts con fondo desenfocado) y audio (`A1`–`A3`) listas para importar en Premiere.

---

## Estructura del repositorio

```text
Video-editor-viral/
├── SKILL.md                    # Reglas y flujo principal de la skill
├── README.md                   # Esta guía
├── scripts/
│   └── analizar_referencia.py  # Análisis visual y de ritmo para videos de prueba
├── references/
│   ├── arquitectura-premiere-xml.md          # Estructura de carpetas y pistas XML
│   ├── entrenamiento-referencias.md          # Cómo consolidar estilo_canal.json
│   └── fuentes-libres-sfx-transiciones.md    # Fuentes CC0 / Royalty-Free para audio
└── assets/
    └── plantilla/              # Motor portable que se copia al proyecto destino
        ├── edicion.cmd         # CLI en Windows
        ├── edicion.sh          # CLI en macOS / Linux
        ├── requirements.txt    # Dependencias Python (faster-whisper, av, imageio-ffmpeg)
        ├── .env.example        # Variables de entorno (PEXELS_API_KEY, PIXABAY_API_KEY)
        ├── AGENTS.md           # Coordinación de agentes de edición
        ├── .agent/agents/      # Agentes especializados (orquestador, b-roll, gráficas, música)
        ├── herramientas/       # Scripts Python del pipeline (transcribir, stock, gráficas, xml)
        ├── instalar/           # Instaladores (instalar.ps1 / instalar.sh)
        └── motion_graphics/    # Proyecto Remotion + React + TypeScript
```

---

## Cómo usarla

### 1. Instalar la skill en tu agente

#### Opción A — Instalación por prompt (recomendada)
Copia y pega este prompt directamente en tu agente de programación (Antigravity, Gemini CLI, Claude Code, Cursor, etc.):

```text
Instala la skill "video-editor-viral" desde https://github.com/gleek9/Video-editor-viral en mi carpeta global de skills (o en .agent/skills/video-editor-viral/ si es solo para este proyecto), lee su SKILL.md para verificar la estructura y confírmame cuando quede lista para usarse.
```

#### Opción B — Instalación manual
Clona o copia esta carpeta en el directorio de skills de tu herramienta (por ejemplo, `~/.gemini/config/skills/video-editor-viral/` o `.agent/skills/video-editor-viral/` dentro de tu espacio de trabajo).

### 2. Requisitos del proyecto destino
Cuando la skill prepare un proyecto nuevo (copiando `assets/plantilla/`), necesitarás:
- **Python** (con entorno virtual `.venv` creado por el instalador)
- **Node.js y npm** (para compilar y renderizar con Remotion)
- **FFmpeg**
- **Opcional (recomendado):** claves gratuitas de [Pexels](https://www.pexels.com/api/) y/o [Pixabay](https://pixabay.com/api/docs/) en `.env` para descarga automática de B-roll stock libre de derechos.

### 3. Instalación y verificación del motor
En la raíz del proyecto destino:

- **Windows:**
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\instalar\instalar.ps1
  .\edicion.cmd comprobar
  ```
- **macOS / Linux:**
  ```bash
  bash ./instalar/instalar.sh
  ./edicion.sh comprobar
  ```

---

## Flujo de trabajo resumido

1. **Entrevista (5 preguntas) + Referencias:** defines formato (`16:9` o `9:16`), estética, subtítulos, ritmo de cortes y música/SFX, con opción de analizar videos de prueba en `referencias/`.
2. **Transcripción (`1_video_base/`):** `edicion.cmd transcribir` genera la transcripción palabra por palabra y limpia silencios/tomas repetidas.
3. **B-Roll (`2_clips_propios/` y `3_stock/`):** cataloga clips propios y busca stock libre de derechos validando tiras visuales (`_strip.jpg`).
4. **Gráficas y subtítulos (`4_graficas/`):** renderiza placas y `TikTokSubtitles` transparentes en `.mov` ProRes 4444.
5. **Audio (`musica/` y `sfx/`):** ajusta música y efectos libres de derechos frente al volumen real de la voz.
6. **Compilación (`5_salida_premiere/`):** `edicion.cmd xml 5_salida_premiere\plan_edicion.json` genera el archivo `.xml` listo para abrir en Adobe Premiere Pro.

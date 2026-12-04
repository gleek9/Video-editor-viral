# Entrenamiento: 5 Preguntas Obligatorias + Videos de Prueba (`estilo_canal.json`)

El perfil del canal combina **dos insumos**:
1. Las **5 preguntas obligatorias** respondidas por el creador.
2. Opcionalmente (y en cualquier momento), **1 o más videos de prueba/referencia** analizados técnica y visualmente.

## 1. Las 5 Preguntas Obligatorias
1. **Formato y duración:** ¿Shorts/Reels `9:16` (30–90 s), video largo `16:9` o ambos?
2. **Estética y energía:** ¿Minimalista editorial, tech dinámico con parallax 3D o viral de alto ritmo?
3. **Subtítulos y tamaño de texto:** ¿Estilo `minimal`, `pill` o `contorno`? ¿Tamaño estándar o grande (`+30%`)?
4. **Ritmo de cortes y material propio:** ¿Cada `1.5–3.2 s` o `4–6 s`? ¿Habrá clips propios en `2_clips_propios/` (`V *` = verticales)?
5. **Música, SFX y transiciones:** ¿Qué ambiente musical y qué nivel de efectos sonoros/transiciones van mejor con el contenido?

## 2. Análisis de Videos de Prueba / Referencia
Cuando el usuario agregue videos `.mp4`/`.mov` en `referencias/` (o indique su ruta):

```powershell
# Análisis completo (incluye Whisper CUDA/CPU)
.\.venv\Scripts\python.exe scripts\analizar_referencia.py "<ruta_o_carpeta>"

# Análisis visual y de ritmo ultrarrápido (si solo necesitas FPS, resolución, cortes y tira de fotogramas)
.\edicion.cmd analizar "<ruta_o_carpeta>" --sin-transcripcion
```

**Obligatorio:** abre `referencias/_preview_<slug>.jpg` con `read_file` para observar:
- Encuadre (`9:16` nativo vs `16:9` con fondo desenfocado).
- Tipo de Motion Graphics (placas claras minimalistas, texto flotante limpio, cuadrículas parallax).
- Subtítulos (`minimal`, `pill` o `contorno`, tamaño, color, posición `y`).
- Ritmo visual en los primeros `10 s` frente al desarrollo.

## 3. Esquema de `referencias/estilo_canal.json`

```json
{
  "nombre_perfil": "Mi Canal",
  "respuestas_obligatorias": {
    "formato": "16:9",
    "estetica": "Minimalista editorial",
    "subtitulos": "minimal +30%",
    "ritmo_y_material": "4-6s + stock libre",
    "audio_y_transiciones": "Ambient sutil -33dB + whoosh/pop suaves"
  },
  "videos_de_prueba": [
    {
      "fuente": "referencias/ejemplo.mp4",
      "orientacion": "horizontal",
      "duracion_s": 42.7,
      "ritmo_corte_promedio_s": 5.5,
      "cortes_primeros_10s": 3
    }
  ],
  "identidad": {
    "nicho": "Negocios y marca personal",
    "tono": "Cercano, directo y editorial",
    "estetica_graficas": "Minimalista limpio con placas claras y callouts sin cajas pesadas",
    "colores_acento": ["#fde047", "#f8fafc", "#111827"]
  },
  "reglas_edicion": {
    "cadencia_visual_seg": [4.5, 6.0],
    "micro_hueco_min_s": 1.2,
    "zoom_suave_estaticas": true,
    "subtitulos_estilo": "minimal",
    "subtitulos_tamano_px": 42
  },
  "audio": {
    "musica_volumen_db": [-31.0, -34.0],
    "sfx_volumen_db": [-18.0, -22.0],
    "solo_licencia_libre": true
  }
}
```

Guarda también un resumen legible en `referencias/estilo_canal.md`.
